"""Uncertainty quantification for the reaction-rate engine (Phase 5 / RR-006, Review 03 P0-01, P1-07).

Every draw is evaluated by ``rate_evaluator.evaluate_rate``, the same function
that computes the point, so a point and its interval differ only in parameter
values. A named ``UQScenario`` (``uq_scenarios``) supplies the model for the
case and the priors; parameters it does not vary are held at the point's
values. Uses only numpy + scipy (scipy.stats.qmc Sobol sequence).

Layers, all deterministic given a seed (sampling in ``uq_sampling``, audit helpers in ``uq_audit``):
1. **Sobol propagation** over the scenario's free priors: the prior predictive
   distribution (linear and log10 quantiles) with attempted / valid / excluded /
   out-of-domain counts. No valid draw → ``status="unavailable"``.
2. **Optional band likelihood**: Gaussian in log10 rate, normalized in log
   space, with effective sample size and an incompatible-data flag. Prior-only
   quantiles are always reported beside the weighted ones.
3. **Optional audits**: replicated first/total-order Sobol indices of log10 rate
   (``sobol_indices``) and quantile convergence across scrambled sequences.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

from .config import SimulationConfig
from .rate_evaluator import RatePoint, bare_reference_point, build_rate_point, normalize_rate_mode
from .reaction_rate_engine import RateMode
from .sobol_indices import sobol_indices
from .uq_audit import (
    LIKELIHOOD_FORM,
    LOG10_RATE_UNITS,
    QUANTILES,
    RATE_UNITS,
    draw_counts,
    log_rate_correlation,
    uncertainty_components,
)
from .uq_sampling import (
    ScenarioDraws,
    evaluate_unit,
    sample_rate_scenario,
    scenario_setup,
    summarize_draws,
)
from .uq_scenarios import (
    ENHANCEMENT_PRIOR_HI,
    ENHANCEMENT_PRIOR_LO,
    EXPLORATORY_DEFAULT_SCENARIO,
    UQScenario,
    get_scenario,
)

# Audit tolerance for quantile convergence across scrambles (model assumption).
CONVERGENCE_TOL_DEX = 0.1
_CONVERGENCE_KEYS = ("p05", "p50", "p95")


@dataclass(frozen=True)
class UQResult:
    """Predictive / posterior summary for a reaction rate (per m^3 per s)."""

    mode: str
    claim_tier: str
    median: float
    mean: float
    credible_interval: Dict[str, float]  # keys: p05, p50, p95 (+ p25,p75)
    interval_kind: str  # "predictive", "posterior_credible" or "unavailable"
    n_samples: int
    seed: int
    log_rate_correlation: Dict[str, Any] = field(default_factory=dict)
    references: List[str] = field(default_factory=list)
    notes: str = ""
    scenario: Dict[str, object] = field(default_factory=dict)
    model_id: str = ""
    point_model_id: str = ""
    varied_parameters: List[str] = field(default_factory=list)
    held_parameters: Dict[str, float] = field(default_factory=dict)
    inapplicable_priors: List[str] = field(default_factory=list)
    point_outside_prior_support: List[str] = field(default_factory=list)
    log10_credible_interval: Dict[str, Optional[float]] = field(default_factory=dict)
    status: str = "computed"
    reason: Optional[str] = None
    counts: Dict[str, Any] = field(default_factory=dict)
    prior_credible_interval: Dict[str, float] = field(default_factory=dict)
    prior_log10_credible_interval: Dict[str, Optional[float]] = field(default_factory=dict)
    likelihood: Dict[str, Any] = field(default_factory=dict)
    convergence: Dict[str, Any] = field(default_factory=dict)
    sobol: Dict[str, Any] = field(default_factory=dict)
    components: Dict[str, Any] = field(default_factory=dict)
    audit: Dict[str, Any] = field(default_factory=dict)

    @property
    def sensitivity(self) -> Dict[str, float]:
        """Deprecated alias of ``log_rate_correlation["scores"]`` (correlation shares, not Sobol indices)."""
        return dict(self.log_rate_correlation.get("scores", {}))

    def as_dict(self) -> Dict[str, object]:
        out: Dict[str, object] = {
            "status": self.status,
            "mode": self.mode,
            "claim_tier": self.claim_tier,
            "interval_kind": self.interval_kind,
            "n_samples": int(self.n_samples),
            "seed": int(self.seed),
            "counts": dict(self.counts),
            "references": list(self.references),
            "notes": self.notes,
            "scenario_id": self.scenario.get("scenario_id"),
            "scenario": dict(self.scenario),
            "model_id": self.model_id,
            "point_model_id": self.point_model_id,
            "model_matches_point": self.model_id == self.point_model_id,
            "varied_parameters": list(self.varied_parameters),
            "held_parameters": dict(self.held_parameters),
            "inapplicable_priors": list(self.inapplicable_priors),
            "point_outside_prior_support": list(self.point_outside_prior_support),
            "audit": dict(self.audit),
        }
        if self.status != "computed":
            return {**out, "reason": self.reason}
        return {
            **out,
            "median": float(self.median),
            "mean": float(self.mean),
            "credible_interval": {k: float(v) for k, v in self.credible_interval.items()},
            "log10_credible_interval": dict(self.log10_credible_interval),
            "prior_credible_interval": {k: float(v) for k, v in self.prior_credible_interval.items()},
            "prior_log10_credible_interval": dict(self.prior_log10_credible_interval),
            "likelihood": dict(self.likelihood),
            "log_rate_correlation": dict(self.log_rate_correlation),
            "sensitivity": self.sensitivity,
            "sensitivity_is": "deprecated alias of log_rate_correlation.scores; not Sobol indices",
            "sobol_indices": dict(self.sobol),
            "convergence": dict(self.convergence),
            "uncertainty_components": dict(self.components),
        }


def _spread(values: List[Optional[float]]) -> Optional[float]:
    if all(v is None for v in values):
        return 0.0
    if any(v is None for v in values):
        return None
    return float(max(values) - min(values))


def _convergence(config, point, scenario, *, n_samples, seed, vary, band, first, replicates) -> Dict[str, Any]:
    if replicates < 1:
        return {"status": "not_run", "detail": "pass convergence_replicates >= 1 to compare scrambled sequences"}
    seeds = [seed + r for r in range(replicates + 1)]
    summaries = [first] + [
        summarize_draws(sample_rate_scenario(config, point, scenario, n_samples=n_samples, seed=s, vary=vary), band)
        for s in seeds[1:]
    ]
    layers = ["prior"] + (["weighted"] if first["interval_kind"] == "posterior_credible" else [])
    spread = {
        layer: {k: _spread([s[f"{layer}_log10"][k] for s in summaries]) for k in _CONVERGENCE_KEYS}
        for layer in layers
    }
    worst = [v for layer in spread.values() for v in layer.values()]
    return {
        "status": "computed",
        "scramble_seeds": seeds,
        "tolerance_dex": CONVERGENCE_TOL_DEX,
        "log10_quantiles_by_seed": {
            str(s): {k: summ["prior_log10"][k] for k in _CONVERGENCE_KEYS} for s, summ in zip(seeds, summaries)
        },
        "spread_dex": spread,
        "converged": all(v is not None and v <= CONVERGENCE_TOL_DEX for v in worst),
    }


def _sobol(config, point, scenario, *, vary, n_base, replicates, seed) -> Dict[str, Any]:
    if replicates < 1:
        return {"status": "not_run", "detail": "pass sobol_replicates >= 1 for first- and total-order indices"}
    model, free, base, _, _ = scenario_setup(point, scenario, vary)

    def log10_rate(unit: np.ndarray) -> np.ndarray:
        return evaluate_unit(config, model, base, free, unit)[1]

    report = sobol_indices(log10_rate, [p.parameter for p in free], n_base=n_base, n_replicates=replicates, seed=seed)
    return {**report, "output": "log10_rate_per_m3_s", "units": LOG10_RATE_UNITS}


def propagate_rate_uncertainty(
    config: SimulationConfig,
    *,
    mode: RateMode | str = RateMode.TWO_BODY,
    n_samples: int = 512,
    seed: Optional[int] = None,
    experimental_band: Optional[Tuple[float, float]] = None,
    material_key: str = "palladium",
    point: Optional[RatePoint] = None,
    scenario: Optional[UQScenario | str] = None,
    vary: Optional[Sequence[str]] = None,
    convergence_replicates: int = 0,
    sobol_replicates: int = 0,
    sobol_base_samples: int = 256,
) -> UQResult:
    """Propagate a named scenario's priors through the evaluator (RORO).

    ``point`` defaults to the bare reference (two-body) or the kernel defaults;
    ``scenario`` defaults to ``EXPLORATORY_DEFAULT_SCENARIO[mode]``; ``vary``
    restricts the free priors (the rest are held at the point). Raises
    ``DuplicatedFactorError`` for a scenario whose model the DAG rejects.

    experimental_band:
        Optional ``(low, high)`` reactions/m^3/s band; importance weights from a
        Gaussian in log10 rate centred on its geometric mean (``uq_audit``).
    convergence_replicates / sobol_replicates:
        Opt-in audits; each costs ``n_samples`` or ``sobol_base_samples·(d+2)``
        evaluations per replicate.
    """
    seed = 12345 if seed is None else int(seed)
    mode_value = normalize_rate_mode(mode)
    if point is None:
        point = (
            bare_reference_point(config) if mode_value == RateMode.TWO_BODY.value
            else build_rate_point(config, mode=mode_value)
        )
    if scenario is None:
        scenario = EXPLORATORY_DEFAULT_SCENARIO[mode_value]
    if isinstance(scenario, str):
        scenario = get_scenario(scenario, material_key)
    draws = sample_rate_scenario(config, point, scenario, n_samples=n_samples, seed=seed, vary=vary)
    counts = draw_counts(draws.statuses)
    shared = dict(
        mode=mode_value,
        claim_tier=scenario.claim_tier,
        seed=seed,
        references=list(scenario.references),
        scenario=scenario.as_dict(),
        model_id=draws.model_id,
        point_model_id=point.model.model_id,
        varied_parameters=list(draws.varied),
        held_parameters=dict(draws.held),
        inapplicable_priors=list(draws.inapplicable),
        point_outside_prior_support=list(draws.point_outside_support),
        counts=counts,
        audit={
            "seed": seed,
            "sequence": "scipy.stats.qmc.Sobol(scramble=True)",
            "n_requested": int(n_samples),
            "n_drawn_power_of_two": int(draws.n_drawn),
            "balanced": int(draws.n_drawn) == int(n_samples),
            "priors": "scenario.priors (distribution, support, units, source)",
            "likelihood_form": LIKELIHOOD_FORM,
            "units": {"rate": RATE_UNITS, "log10_rate": LOG10_RATE_UNITS},
        },
    )
    if counts["valid"] == 0:
        return UQResult(
            median=float("nan"), mean=float("nan"), credible_interval={}, interval_kind="unavailable",
            n_samples=0, status="unavailable", reason="no_valid_draws",
            notes=f"No valid draw of {scenario.scenario_id}: no interval is reported.", **shared,
        )

    summary = summarize_draws(draws, experimental_band)
    valid = draws.valid
    convergence = _convergence(
        config, point, scenario, n_samples=n_samples, seed=seed, vary=vary, band=experimental_band,
        first=summary, replicates=int(convergence_replicates),
    )
    deltas = [s.log10_step_halving_delta for s in draws.statuses if s.log10_step_halving_delta is not None]
    weighted = summary["weighted"]
    return UQResult(
        median=weighted["p50"],
        mean=weighted["mean"],
        credible_interval={k: weighted[k] for k, _ in QUANTILES},
        interval_kind=summary["interval_kind"],
        n_samples=int(valid.sum()),
        log_rate_correlation=log_rate_correlation(draws.unit[valid], draws.log10_rates[valid], draws.varied),
        notes=(
            f"Sobol propagation of the {scenario.kind} scenario {scenario.scenario_id} "
            "through the shared rate evaluator; "
            + ("posterior weighted to experimental band." if summary["interval_kind"] ==
               "posterior_credible" else "prior-only predictive interval.")
        ),
        log10_credible_interval=summary["weighted_log10"],
        prior_credible_interval={k: summary["prior"][k] for k, _ in QUANTILES},
        prior_log10_credible_interval=summary["prior_log10"],
        likelihood=summary["likelihood"],
        convergence=convergence,
        sobol=_sobol(config, point, scenario, vary=vary, n_base=int(sobol_base_samples),
                     replicates=int(sobol_replicates), seed=seed),
        components=uncertainty_components(
            varied=draws.varied, held=draws.held, likelihood=summary["likelihood"], convergence=convergence,
            quadrature_delta_max=max(deltas) if deltas else None, model_id=draws.model_id,
            extrapolation_flags=scenario.extrapolation_flags,
        ),
        **shared,
    )


__all__ = [
    "CONVERGENCE_TOL_DEX",
    "UQResult",
    "ScenarioDraws",
    "sample_rate_scenario",
    "propagate_rate_uncertainty",
    "ENHANCEMENT_PRIOR_LO",
    "ENHANCEMENT_PRIOR_HI",
]
