"""Scenario sampling and per-run summaries for reaction-rate UQ (Review 03 P0-01, P1-07).

Draws a scrambled Sobol design over a scenario's free priors, evaluates every
draw with ``rate_evaluator.evaluate_rate``, classifies it (``uq_audit``) and
summarizes the valid draws as prior-only and, with a band, weighted quantiles.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional, Sequence, Tuple

import numpy as np
from scipy.stats import qmc

from .config import SimulationConfig
from .rate_evaluator import RateModel, RatePoint, evaluate_rate
from .uq_audit import (
    LIKELIHOOD_FORM,
    DrawStatus,
    band_likelihood,
    classify_draw,
    invalid_band_reason,
    weighted_log10_quantiles,
    weighted_summary,
)
from .uq_scenarios import Prior, UQScenario, held_value


@dataclass(frozen=True)
class ScenarioDraws:
    """Per-draw inputs and outputs of one scenario run (log10 is NaN for exact zeros and excluded draws)."""

    model_id: str
    varied: Tuple[str, ...]
    held: Dict[str, float]
    inapplicable: Tuple[str, ...]
    point_outside_support: Tuple[str, ...]
    unit: np.ndarray
    rates: np.ndarray
    log10_rates: np.ndarray
    statuses: Tuple[DrawStatus, ...] = ()
    n_drawn: int = 0

    @property
    def valid(self) -> np.ndarray:
        return np.array([s.valid for s in self.statuses], dtype=bool)


def sample_unit(n_samples: int, n_dims: int, seed: int) -> Tuple[np.ndarray, int]:
    """Deterministic Sobol sample in the unit hypercube and the power-of-two size it was trimmed from."""
    sampler = qmc.Sobol(d=n_dims, scramble=True, seed=seed)
    # Sobol is happiest with powers of two; round up then trim.
    m = int(np.ceil(np.log2(max(n_samples, 2))))
    pts = sampler.random_base2(m=m)
    return pts[:n_samples], 2**m


def scenario_setup(point: RatePoint, scenario: UQScenario, vary: Optional[Sequence[str]]):
    """Model, free priors, base parameters, held values and model parameter names for a run."""
    model = scenario.model_for(point)
    names = set(model.parameter_names)
    applicable = [p for p in scenario.priors if p.parameter in names]
    if vary is not None:
        unknown = sorted(set(vary) - {p.parameter for p in applicable})
        if unknown:
            raise ValueError(f"cannot vary {unknown}: not a free prior of {scenario.scenario_id}")
    free = [p for p in applicable if vary is None or p.parameter in vary]
    held = {p.parameter: held_value(p, point) for p in applicable if p not in free}
    base = {**{k: v for k, v in point.params.items() if k in names}, **held}
    return model, free, base, held, names


def evaluate_unit(config: SimulationConfig, model: RateModel, base: Dict[str, float],
                  free: Sequence[Prior], unit: np.ndarray):
    """Rates, log10 rates (NaN unless valid and positive) and draw statuses for unit-cube rows."""
    columns = {p.parameter: p.sample(unit[:, i]) for i, p in enumerate(free)}
    n = unit.shape[0]
    rates, log10_rates, statuses = np.empty(n, dtype=float), np.full(n, np.nan), []
    for i in range(n):
        params = {**base, **{name: float(col[i]) for name, col in columns.items()}}
        result = evaluate_rate(config, model, params)
        rates[i] = result.rate_per_m3_s
        status = classify_draw(rates[i], result.rate_status, result.provenance)
        statuses.append(status)
        log10_value = result.provenance.get("log10_rate_per_m3_s")
        if status.valid and log10_value is not None:
            log10_rates[i] = float(log10_value)
    return rates, log10_rates, tuple(statuses)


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
    model, free, base, held, names = scenario_setup(point, scenario, vary)
    unit, n_drawn = sample_unit(n_samples, len(free), seed) if free else (np.zeros((n_samples, 0)), n_samples)
    rates, log10_rates, statuses = evaluate_unit(config, model, base, free, unit)
    inapplicable = tuple(p.parameter for p in scenario.priors if p.parameter not in names)
    # A same-model interval need not bracket the point when its value lies outside the prior.
    outside = tuple(
        p.parameter for p in free
        if p.parameter in point.params and not p.low <= float(point.params[p.parameter]) <= p.high
    )
    return ScenarioDraws(
        model.model_id, tuple(p.parameter for p in free), held, inapplicable, outside,
        unit, rates, log10_rates, statuses, n_drawn,
    )


def summarize_draws(draws: ScenarioDraws, band: Optional[Tuple[float, float]]) -> Dict[str, Any]:
    """Prior-only and (with a valid, compatible band) weighted summaries of the valid draws."""
    valid = draws.valid
    rates, log10_rates = draws.rates[valid], draws.log10_rates[valid]
    uniform = np.ones(rates.size)
    prior = weighted_summary(rates, uniform)
    prior_log10 = weighted_log10_quantiles(log10_rates, uniform)
    likelihood: Dict[str, Any] = {"status": "not_supplied", "form": LIKELIHOOD_FORM}
    weighted, weighted_log10, interval_kind = prior, prior_log10, "predictive"
    reason = invalid_band_reason(band) if band is not None else None
    if reason is not None:
        likelihood = {"status": "invalid_band", "reason": reason, "band": [float(b) for b in band]}
    elif band is not None:
        weights, likelihood = band_likelihood(log10_rates, band)
        if weights.sum() > 0:
            likelihood["weighted_credible_interval"] = weighted_summary(rates, weights)
            likelihood["weighted_log10_credible_interval"] = weighted_log10_quantiles(log10_rates, weights)
        if not likelihood["incompatible_data"]:
            weighted = likelihood["weighted_credible_interval"]
            weighted_log10 = likelihood["weighted_log10_credible_interval"]
            interval_kind = "posterior_credible"
    return {
        "prior": prior, "prior_log10": prior_log10, "weighted": weighted, "weighted_log10": weighted_log10,
        "likelihood": likelihood, "interval_kind": interval_kind,
    }


__all__ = [
    "ScenarioDraws",
    "sample_unit",
    "scenario_setup",
    "evaluate_unit",
    "sample_rate_scenario",
    "summarize_draws",
]
