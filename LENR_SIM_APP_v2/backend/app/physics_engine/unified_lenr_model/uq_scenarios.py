"""Named uncertainty scenarios for the reaction-rate evaluator (Review 03 P0-01).

A scenario states which model it evaluates for a case (it inherits the point's
reaction and structure and may swap the two-body screening prescription and
factor set) and the priors it draws. Each prior carries its source, support
and units; each scenario carries correlations and extrapolation flags. None of
these priors is case-specific, so every scenario here is exploratory.

The pre-P0-01 broad scan (Pd 250–18,000 eV shift × 10^3–10^5 multiplier) is
kept by name. Its multiplier band is EQ-TUN-BAND-01, the total §2.8
enhancement, which includes screening, so with a screening shift it counts
screening twice and the rate-factor DAG rejects its model. Its two mechanisms
are available one at a time as the shift scan and the enhancement-band scan.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR

from .rate_evaluator import (
    DAG_REJECT,
    RATE_FACTORS,
    SCREENING_CONSTANT_SHIFT,
    SCREENING_NONE,
    RateModel,
    RatePoint,
)
from .reaction_rate_engine import RateMode
from .screening_data import get_screening_potential_range

# EQ-TUN-BAND-01 governance band (RR-001 / R2-08): scenario policy, not a physics
# bound, not a measured CI, and not the product of the §2.8 component ranges.
ENHANCEMENT_PRIOR_LO: float = 1e3
ENHANCEMENT_PRIOR_HI: float = float(MAX_ENHANCEMENT_FACTOR)

TWO_BODY_SHIFT_SCAN = "two_body_screening_shift_scan_v1"
TWO_BODY_BAND_SCAN = "two_body_enhancement_band_scan_v1"
TWO_BODY_BROAD_SCAN_LEGACY = "two_body_broad_scan_legacy_v1"
TRAPPED_STATE_SCAN = "trapped_state_exploratory_scan_v1"
THREE_BODY_SCAN = "three_body_exploratory_scan_v1"

# Used when a caller names no scenario. The API attaches the result to the point
# only when the scenario's model ID equals the point's.
EXPLORATORY_DEFAULT_SCENARIO: Dict[str, str] = {
    RateMode.TWO_BODY.value: TWO_BODY_SHIFT_SCAN,
    RateMode.TRAPPED_STATE.value: TRAPPED_STATE_SCAN,
    RateMode.THREE_BODY.value: THREE_BODY_SCAN,
}
# API default when ``uncertainty_scenario`` is omitted: no case-specific priors,
# so routes report ``no_case_specific_priors`` until the client names a scenario
# (exploratory scans stay opt-in via ``EXPLORATORY_DEFAULT_SCENARIO``).
ROUTE_DEFAULT_SCENARIO: Dict[str, Optional[str]] = {
    RateMode.TWO_BODY.value: None,
    RateMode.TRAPPED_STATE.value: None,
    RateMode.THREE_BODY.value: None,
}

UNIFORM = "uniform"
LOG_UNIFORM = "log_uniform"
POINT_MASS = "point_mass"


@dataclass(frozen=True)
class Prior:
    """One input distribution. ``bare_value`` is its value in the bare reference."""

    parameter: str
    distribution: str
    low: float
    high: float
    units: str
    source: str
    bare_value: Optional[float] = None

    def sample(self, unit: np.ndarray) -> np.ndarray:
        if self.distribution == POINT_MASS:
            return np.full(unit.shape, self.low, dtype=float)
        if self.distribution == UNIFORM:
            return self.low + unit * (self.high - self.low)
        log_lo, log_hi = np.log10(self.low), np.log10(self.high)
        return np.power(10.0, log_lo + unit * (log_hi - log_lo))

    def collapsed(self, value: float) -> "Prior":
        return replace(self, distribution=POINT_MASS, low=float(value), high=float(value))

    def as_dict(self) -> Dict[str, Any]:
        return {
            "parameter": self.parameter,
            "distribution": self.distribution,
            "support": [float(self.low), float(self.high)],
            "units": self.units,
            "source": self.source,
            "bare_value": self.bare_value,
        }


@dataclass(frozen=True)
class UQScenario:
    """Named prior set. ``screening`` / ``factor_ids`` of None inherit the point's."""

    scenario_id: str
    label: str
    rate_mode: str
    priors: Tuple[Prior, ...]
    correlations: Tuple[str, ...]
    extrapolation_flags: Tuple[str, ...]
    references: Tuple[str, ...]
    screening: Optional[str] = None
    factor_ids: Optional[Tuple[str, ...]] = None
    kind: str = "exploratory"
    claim_tier: str = "speculative_exploratory"

    def model_for(self, point: RatePoint) -> RateModel:
        """Model this scenario evaluates for ``point``'s case (may raise DuplicatedFactorError)."""
        if point.model.rate_mode != self.rate_mode:
            raise ValueError(f"{self.scenario_id} is a {self.rate_mode} scenario")
        screening = point.model.screening if self.screening is None else self.screening
        factors = (
            point.model.factors if self.factor_ids is None
            else tuple(RATE_FACTORS[f] for f in self.factor_ids)
        )
        return replace(point.model, screening=screening, factors=factors, dag_policy=DAG_REJECT)

    def collapsed_to(self, point: RatePoint) -> "UQScenario":
        """Every applicable prior collapsed to the point's value (or its bare value)."""
        names = set(self.model_for(point).parameter_names)
        priors = tuple(
            p.collapsed(held_value(p, point)) if p.parameter in names else p
            for p in self.priors
        )
        return replace(self, priors=priors)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "scenario_id": self.scenario_id,
            "label": self.label,
            "kind": self.kind,
            "rate_mode": self.rate_mode,
            "claim_tier": self.claim_tier,
            "screening": self.screening,
            "factor_ids": None if self.factor_ids is None else list(self.factor_ids),
            "priors": [p.as_dict() for p in self.priors],
            "correlations": list(self.correlations),
            "extrapolation_flags": list(self.extrapolation_flags),
            "references": list(self.references),
            "case_specific": False,
        }


def held_value(prior: Prior, point: RatePoint) -> float:
    """Value a prior is held at when it is not varied."""
    if prior.parameter in point.params:
        return float(point.params[prior.parameter])
    if prior.bare_value is not None:
        return float(prior.bare_value)
    raise ValueError(f"point has no value for {prior.parameter} and the prior has no bare value")


def _shift_prior(material_key: str) -> Tuple[Prior, Tuple[str, ...]]:
    scr = get_screening_potential_range(material_key)
    citations = tuple(scr.citations)
    requested = (material_key or "").strip().lower()
    fallback = "" if requested == scr.material else f" (requested {requested!r}, resolved by alias or Pd fallback)"
    prior = Prior(
        parameter="screening_shift_ev",
        distribution=UNIFORM,
        low=float(scr.minimum),
        high=float(scr.maximum),
        units="eV",
        source=(
            f"screening_data cited U_e range for {scr.material}{fallback} "
            f"({', '.join(citations) or 'uncited'}); beam-target measurements"
        ),
        bare_value=0.0,
    )
    return prior, citations


_BAND_PRIOR = Prior(
    parameter="enhancement",
    distribution=LOG_UNIFORM,
    low=ENHANCEMENT_PRIOR_LO,
    high=ENHANCEMENT_PRIOR_HI,
    units="dimensionless",
    source="EQ-TUN-BAND-01 governance band (RR-001 / R2-08 scenario policy); not a physics bound or a measured interval",
    bare_value=1.0,
)
# The two-body point is a Maxwellian ⟨σv⟩ (Review 03 P1-06); with a constant S0
# its integrand sits below the declared S-factor range at lattice temperatures.
# Each draw reports s_factor_range_status.
_S_EXTRAPOLATION_FLAG = "constant_s_factor_may_be_extrapolated_below_declared_range"
_SHIFT_FLAG = "beam_target_shift_applied_to_thermal_collisions"
_BAND_FLAG = "governance_band_not_physics_bound"


def _two_body_scenarios(material_key: str) -> List[UQScenario]:
    shift, citations = _shift_prior(material_key)
    refs = ("gamow1928",) + citations
    return [
        UQScenario(
            scenario_id=TWO_BODY_SHIFT_SCAN,
            label="Exploratory screening-shift scan: Maxwellian ⟨σv⟩ with σ(E + U_e) over the cited U_e range, no multiplier",
            rate_mode=RateMode.TWO_BODY.value,
            priors=(shift,),
            correlations=("single prior",),
            extrapolation_flags=(_SHIFT_FLAG, _S_EXTRAPOLATION_FLAG, "uniform_over_cited_range_not_a_measured_distribution"),
            references=refs,
            screening=SCREENING_CONSTANT_SHIFT,
            factor_ids=(),
        ),
        UQScenario(
            scenario_id=TWO_BODY_BAND_SCAN,
            label="Exploratory enhancement-band scan: composed f over 10^3–10^5, no shift",
            rate_mode=RateMode.TWO_BODY.value,
            priors=(_BAND_PRIOR,),
            correlations=("single prior",),
            extrapolation_flags=(_BAND_FLAG, "not_centred_on_case_enhancement", _S_EXTRAPOLATION_FLAG),
            references=("gamow1928", "model_assumption_RR001"),
            screening=SCREENING_NONE,
            factor_ids=("composed_enhancement",),
        ),
        UQScenario(
            scenario_id=TWO_BODY_BROAD_SCAN_LEGACY,
            label="Pre-P0-01 broad scan: U_e shift × 10^3–10^5 multiplier (rejected: screening counted twice)",
            rate_mode=RateMode.TWO_BODY.value,
            priors=(shift, _BAND_PRIOR),
            correlations=(
                "screening_shift_ev and enhancement both claim screening: EQ-TUN-BAND-01 is the total "
                "§2.8 enhancement, which includes screening. They were sampled independently before P0-01.",
            ),
            extrapolation_flags=(_SHIFT_FLAG, _BAND_FLAG, _S_EXTRAPOLATION_FLAG, "screening_counted_twice"),
            references=refs + ("model_assumption_RR001",),
            screening=SCREENING_CONSTANT_SHIFT,
            factor_ids=("composed_enhancement",),
        ),
    ]


_TRAPPED_SCAN = UQScenario(
    scenario_id=TRAPPED_STATE_SCAN,
    label="Exploratory trapped-state scan: separation, cluster lifetime and nuclear probability",
    rate_mode=RateMode.TRAPPED_STATE.value,
    priors=(
        Prior("trap_separation_m", LOG_UNIFORM, 1e-12, 1e-10, "m",
              "Scenario span 1–100 pm around the 25 pm simulator assumption (RR-006); not Takahashi's ≈25 fm TSC minimum. Applies only to an explicit separation."),
        Prior("cluster_lifetime_s", LOG_UNIFORM, 1e-21, 1e-19, "s",
              "Scenario span around the 1e-20 s collapse-timescale assumption (RR-006)"),
        Prior("fusion_probability", LOG_UNIFORM, 1e-6, 1.0, "dimensionless",
              "Unresolved MeV-gap / nuclear matrix element; scenario span"),
    ),
    correlations=("assumed independent; no source constrains their joint behaviour",),
    extrapolation_flags=("trap_separation_is_simulator_assumption", "fusion_probability_unconstrained",
                         "independent_priors_assumed"),
    references=("takahashi2016", "floquetwkb2026"),
)

_THREE_BODY_SCAN = UQScenario(
    scenario_id=THREE_BODY_SCAN,
    label="Exploratory three-body scan: compression, chain efficiency, proton fraction and m*/m_e",
    rate_mode=RateMode.THREE_BODY.value,
    priors=(
        Prior("compression_ratio", LOG_UNIFORM, 1.0, 1e3, "dimensionless", "Cavitation compression scenario span"),
        Prior("conversion_probability", LOG_UNIFORM, 1e-12, 1e-2, "dimensionless",
              "Unresolved chain / MeV-gap efficiency (default 1e-6); scenario span"),
        Prior("proton_fraction", UNIFORM, 0.0, 1.0, "dimensionless", "Full support of the H/D mix"),
        Prior("mass_renormalization", UNIFORM, 2.0, 8.0, "m*/m_e",
              "Widom–Larsen scenario span around β₀ ≈ 2.531; unmeasured (Tennfors 2013 critique)"),
    ),
    correlations=("assumed independent; no source constrains their joint behaviour",),
    extrapolation_flags=("weak_sigma_fixed_1MeV_scenario_point", "ulm_mass_renormalization_unmeasured",
                         "independent_priors_assumed"),
    references=("widomlarsen2006", "tennfors2013", "steinetz2020exp", "miles1993"),
)


def scenario_registry(material_key: str = "palladium") -> Dict[str, UQScenario]:
    scenarios = _two_body_scenarios(material_key) + [_TRAPPED_SCAN, _THREE_BODY_SCAN]
    return {s.scenario_id: s for s in scenarios}


def get_scenario(scenario_id: str, material_key: str = "palladium") -> UQScenario:
    registry = scenario_registry(material_key)
    if scenario_id not in registry:
        raise KeyError(f"unknown uncertainty scenario {scenario_id!r}")
    return registry[scenario_id]


def scenarios_for_mode(mode: str, material_key: str = "palladium") -> List[str]:
    return [s.scenario_id for s in scenario_registry(material_key).values() if s.rate_mode == mode]


__all__ = [
    "ENHANCEMENT_PRIOR_LO",
    "ENHANCEMENT_PRIOR_HI",
    "TWO_BODY_SHIFT_SCAN",
    "TWO_BODY_BAND_SCAN",
    "TWO_BODY_BROAD_SCAN_LEGACY",
    "TRAPPED_STATE_SCAN",
    "THREE_BODY_SCAN",
    "EXPLORATORY_DEFAULT_SCENARIO",
    "ROUTE_DEFAULT_SCENARIO",
    "Prior",
    "UQScenario",
    "held_value",
    "scenario_registry",
    "get_scenario",
    "scenarios_for_mode",
]
