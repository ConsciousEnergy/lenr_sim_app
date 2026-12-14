"""Uncertainty quantification for the reaction-rate engine (Phase 5 / RR-006, Review 03 P0-01).

Every draw is evaluated by ``rate_evaluator.evaluate_rate``, the same function
that computes the point, so a point and its interval differ only in parameter
values. A named ``UQScenario`` (``uq_scenarios``) supplies the model for the
case and the priors; parameters it does not vary are held at the point's
values. Uses only numpy + scipy (scipy.stats.qmc Sobol sequence).

Two layers, both deterministic given a seed:
1. **Sobol propagation** over the scenario's free priors, giving the
   predictive distribution (linear and log10 quantiles) and a first-order
   sensitivity ranking.
2. **Optional Bayesian band update**: with an experimental rate band, samples
   are importance-weighted by a log-normal likelihood centred on the band,
   yielding a posterior credible interval (data-light, non-blocking).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.stats import qmc

from .config import SimulationConfig
from .rate_evaluator import (
    RatePoint,
    bare_reference_point,
    build_rate_point,
    evaluate_rate,
    normalize_rate_mode,
)
from .reaction_rate_engine import RateMode
from .uq_scenarios import (
    ENHANCEMENT_PRIOR_HI,
    ENHANCEMENT_PRIOR_LO,
    EXPLORATORY_DEFAULT_SCENARIO,
    UQScenario,
    get_scenario,
    held_value,
)

_QUANTILES = (("p05", 0.05), ("p25", 0.25), ("p50", 0.50), ("p75", 0.75), ("p95", 0.95))


@dataclass(frozen=True)
class UQResult:
    """Predictive / posterior summary for a reaction rate (per m^3 per s)."""

    mode: str
    claim_tier: str
    median: float
    mean: float
    credible_interval: Dict[str, float]  # keys: p05, p50, p95 (+ p25,p75)
    interval_kind: str  # "predictive" or "posterior_credible"
    n_samples: int
    seed: int
    sensitivity: Dict[str, float] = field(default_factory=dict)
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

    def as_dict(self) -> Dict[str, object]:
        return {
            "status": "computed",
            "mode": self.mode,
            "claim_tier": self.claim_tier,
            "median": float(self.median),
            "mean": float(self.mean),
            "credible_interval": {k: float(v) for k, v in self.credible_interval.items()},
            "log10_credible_interval": dict(self.log10_credible_interval),
            "interval_kind": self.interval_kind,
            "n_samples": int(self.n_samples),
            "seed": int(self.seed),
            "sensitivity": {k: float(v) for k, v in self.sensitivity.items()},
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
        }


@dataclass(frozen=True)
class ScenarioDraws:
    """Per-draw inputs and outputs of one scenario run (log10 is NaN for exact zeros)."""

    model_id: str
    varied: Tuple[str, ...]
    held: Dict[str, float]
    inapplicable: Tuple[str, ...]
    point_outside_support: Tuple[str, ...]
    unit: np.ndarray
    rates: np.ndarray
    log10_rates: np.ndarray


def _sample_unit(n_samples: int, n_dims: int, seed: int) -> np.ndarray:
    """Deterministic Sobol sample in the unit hypercube."""
    sampler = qmc.Sobol(d=n_dims, scramble=True, seed=seed)
    # Sobol is happiest with powers of two; round up then trim.
    m = int(np.ceil(np.log2(max(n_samples, 2))))
    pts = sampler.random_base2(m=m)
    return pts[:n_samples]


def sample_rate_scenario(
    config: SimulationConfig,
    point: RatePoint,
    scenario: UQScenario,
    *,
    n_samples: int,
    seed: int,
    vary: Optional[Sequence[str]] = None,
) -> ScenarioDraws:
    """Evaluate ``scenario`` for ``point``'s case with ``evaluate_rate`` at every draw."""
    model = scenario.model_for(point)
    names = set(model.parameter_names)
    applicable = [p for p in scenario.priors if p.parameter in names]
    if vary is not None:
        unknown = sorted(set(vary) - {p.parameter for p in applicable})
        if unknown:
            raise ValueError(f"cannot vary {unknown}: not a free prior of {scenario.scenario_id}")
    free = [p for p in applicable if vary is None or p.parameter in vary]
    base = {k: v for k, v in point.params.items() if k in names}
    held = {p.parameter: held_value(p, point) for p in applicable if p not in free}
    base.update(held)
    unit = _sample_unit(n_samples, len(free), seed) if free else np.zeros((n_samples, 0))
    columns = {p.parameter: p.sample(unit[:, i]) for i, p in enumerate(free)}
    rates = np.empty(n_samples, dtype=float)
    log10_rates = np.full(n_samples, np.nan)
    for i in range(n_samples):
        params = {**base, **{name: float(col[i]) for name, col in columns.items()}}
        result = evaluate_rate(config, model, params)
        rates[i] = result.rate_per_m3_s
        log10_value = result.provenance.get("log10_rate_per_m3_s")
        if log10_value is not None:
            log10_rates[i] = float(log10_value)
    inapplicable = tuple(p.parameter for p in scenario.priors if p.parameter not in names)
    # A same-model interval need not bracket the point when its value lies outside the prior.
    outside = tuple(
        p.parameter for p in free
        if p.parameter in point.params and not p.low <= float(point.params[p.parameter]) <= p.high
    )
    return ScenarioDraws(
        model.model_id, tuple(p.parameter for p in free), held, inapplicable, outside,
        unit, rates, log10_rates,
    )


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
) -> UQResult:
    """Propagate a named scenario's priors through the evaluator (RORO).

    ``point`` defaults to the bare reference (two-body) or the kernel defaults;
    ``scenario`` defaults to ``EXPLORATORY_DEFAULT_SCENARIO[mode]``; ``vary``
    restricts the free priors (the rest are held at the point). Raises
    ``DuplicatedFactorError`` for a scenario whose model the DAG rejects.

    experimental_band:
        Optional ``(low, high)`` reactions/m^3/s band. If given, samples are
        importance-weighted by a log-normal likelihood centred on the band's
        geometric mean to produce a posterior credible interval.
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

    # Keep zeros: a vanishing two-body cold rate is an honest, physical outcome.
    finite = np.isfinite(draws.rates)
    unit, rates, log10_rates = draws.unit[finite], draws.rates[finite], draws.log10_rates[finite]
    if rates.size == 0:
        rates, log10_rates, unit = np.array([0.0]), np.array([np.nan]), np.zeros((1, unit.shape[1]))

    weights = np.ones(rates.size)
    interval_kind = "predictive"
    if experimental_band is not None and rates.size > 1:
        lo, hi = experimental_band
        if lo > 0 and hi > 0:
            target = np.sqrt(lo * hi)
            sigma = max(np.log10(hi / lo) / 2.0, 0.1)
            log_resid = (np.log10(np.clip(rates, 1e-300, None)) - np.log10(target)) / sigma
            weights = np.exp(-0.5 * log_resid**2)
            if weights.sum() > 0:
                interval_kind = "posterior_credible"
            else:
                weights = np.ones(rates.size)

    summary = _weighted_summary(rates, weights)
    sensitivity = _first_order_sensitivity(unit, rates, draws.varied) if rates.size > 1 else {}
    return UQResult(
        mode=mode_value,
        claim_tier=scenario.claim_tier,
        median=summary["p50"],
        mean=summary["mean"],
        credible_interval={k: summary[k] for k, _ in _QUANTILES},
        interval_kind=interval_kind,
        n_samples=int(rates.size),
        seed=seed,
        sensitivity=sensitivity,
        references=list(scenario.references),
        notes=(
            f"Sobol propagation of the {scenario.kind} scenario {scenario.scenario_id} "
            "through the shared rate evaluator; "
            + ("posterior weighted to experimental band." if interval_kind ==
               "posterior_credible" else "prior-only predictive interval.")
        ),
        scenario=scenario.as_dict(),
        model_id=draws.model_id,
        point_model_id=point.model.model_id,
        varied_parameters=list(draws.varied),
        held_parameters=dict(draws.held),
        inapplicable_priors=list(draws.inapplicable),
        point_outside_prior_support=list(draws.point_outside_support),
        log10_credible_interval=_weighted_log10_quantiles(log10_rates, weights),
    )


def _weighted_summary(values: np.ndarray, weights: np.ndarray) -> Dict[str, float]:
    """Weighted percentiles + mean (log-stable for many-decade spreads)."""
    order = np.argsort(values)
    v = values[order]
    w = weights[order]
    cw = np.cumsum(w)
    if cw[-1] <= 0:
        cw = np.arange(1, len(v) + 1, dtype=float)
    cw = cw / cw[-1]

    def q(p: float) -> float:
        return float(np.interp(p, cw, v))

    mean = float(np.average(values, weights=weights)) if weights.sum() > 0 else float(np.mean(values))
    return {
        "p05": q(0.05), "p25": q(0.25), "p50": q(0.50),
        "p75": q(0.75), "p95": q(0.95), "mean": mean,
    }


def _weighted_log10_quantiles(log10_values: np.ndarray, weights: np.ndarray) -> Dict[str, Optional[float]]:
    """Inverse-CDF quantiles of log10 rate; exact zeros sort first and report None."""
    v = np.where(np.isnan(log10_values), -np.inf, log10_values)
    order = np.argsort(v, kind="stable")
    v, w = v[order], weights[order]
    cw = np.cumsum(w)
    cw = cw / cw[-1] if cw[-1] > 0 else np.arange(1, len(v) + 1, dtype=float) / len(v)
    out: Dict[str, Optional[float]] = {}
    for key, p in _QUANTILES:
        value = v[min(int(np.searchsorted(cw, p)), len(v) - 1)]
        out[key] = float(value) if np.isfinite(value) else None
    return out


def _first_order_sensitivity(
    unit: np.ndarray, rates: np.ndarray, names: Sequence[str]
) -> Dict[str, float]:
    """Cheap variance-based sensitivity: correlation of each varied input with log-rate."""
    log_rate = np.log10(np.clip(rates, 1e-300, None))
    out: Dict[str, float] = {}
    for i, name in enumerate(names):
        col = unit[:, i]
        if np.std(col) < 1e-12 or np.std(log_rate) < 1e-12:
            out[name] = 0.0
        else:
            out[name] = float(abs(np.corrcoef(col, log_rate)[0, 1]))
    total = sum(out.values()) or 1.0
    return {k: v / total for k, v in out.items()}


__all__ = [
    "UQResult",
    "ScenarioDraws",
    "sample_rate_scenario",
    "propagate_rate_uncertainty",
    "ENHANCEMENT_PRIOR_LO",
    "ENHANCEMENT_PRIOR_HI",
]
