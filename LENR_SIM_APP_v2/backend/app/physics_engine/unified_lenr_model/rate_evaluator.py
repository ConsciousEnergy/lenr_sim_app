"""One pure reaction-rate evaluator for the point and uncertainty paths (Review 03 P0-01).

A ``RateModel`` names what fixes the functional form of a rate: rate mode,
reaction, energy distribution, screening prescription, multiplicative factors,
mode structure and units. Its ``model_id`` is derived from those fields only.
The numbers that fill a model are a separate ``params`` mapping, so the point
and every uncertainty draw call ``evaluate_rate`` with the same model and differ
only in values. A model whose screening prescription and factors claim the same
mechanism, or mechanisms sharing a latent, in the #595 rate-factor DAG is
rejected when it is constructed.

The bare two-body reference is the model with no shift and no factor (zero
shift, unity multiplier).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from typing import Any, Dict, List, Mapping, Optional, Tuple

from app.physics_engine.rate_factor_dag import PAPER_FACTOR_LOG10_RANGES, SHARED_LATENTS

from .config import SimulationConfig
from .cross_sections import (
    RATE_VALUE_NOT_COMPUTED,
    calculate_tunneling_probability,
    two_body_rate_terms,
)
from .reaction_identity import ReactionIdentity, resolve_reaction_identity
from .reaction_rate_engine import (
    DEFAULT_CLUSTER_LIFETIME_S,
    DEFAULT_COMPRESSION_RATIO,
    DEFAULT_MASS_RENORMALIZATION,
    DEFAULT_PROTON_FRACTION,
    DEFAULT_THREE_BODY_CONVERSION,
    DEFAULT_TRAP_SEPARATION_M,
    GeometryMode,
    RateMode,
    ReactionRateResult,
    compute_three_body_rate,
    compute_trapped_state_rate,
)

RATE_MODEL_SCHEMA = "rate-model-v1"
RATE_UNITS = "reactions_per_m3_per_s"

ENERGY_SINGLE_KT_PROXY = "single_energy_kT_proxy"
ENERGY_TRAP_WKB = "localized_trap_wkb"
ENERGY_FIXED_WEAK_SCENARIO = "fixed_1MeV_weak_scenario"
_ENERGY_BY_MODE = {
    RateMode.TWO_BODY.value: ENERGY_SINGLE_KT_PROXY,
    RateMode.TRAPPED_STATE.value: ENERGY_TRAP_WKB,
    RateMode.THREE_BODY.value: ENERGY_FIXED_WEAK_SCENARIO,
}
THREE_BODY_CHAIN = "p+e->n+nu_e;n+d->products"

SCREENING_NONE = "none"
SCREENING_CONSTANT_SHIFT = "constant_energy_shift"
_SCREENING_CLAIMS: Dict[str, Tuple[str, ...]] = {
    SCREENING_NONE: (),
    SCREENING_CONSTANT_SHIFT: ("screening",),
}

SCENARIO_CLASS_BARE = "bare_reference"
SCENARIO_CLASS_ENHANCED = "enhanced_scenario"
SCENARIO_CLASS_SPECULATIVE = "speculative_mode"

SEPARATION_EXPLICIT = "explicit"
_NAMED_GEOMETRIES = {GeometryMode.FCC_TETRAHEDRAL.value, GeometryMode.TRAP_25PM.value}
P_OCC_UNITY_DEFAULT = "unity_default"
P_OCC_SUPPLIED = "supplied"

_POSITIVE_PARAMS = {"cluster_lifetime_s", "trap_separation_m"}


class DuplicatedFactorError(ValueError):
    """A screening prescription and factors claim the same DAG mechanism or latent."""

    def __init__(self, duplicates: List[Dict[str, Any]]):
        self.duplicates = duplicates
        super().__init__(f"duplicated rate factors: {duplicates}")


class RateInputError(ValueError):
    """Parameters do not fit the model (missing, unexpected, or out of domain)."""


@dataclass(frozen=True)
class RateFactor:
    """A multiplicative factor and the DAG mechanisms it may contain."""

    factor_id: str
    parameter: str
    claims: Tuple[str, ...]
    source: str

    def as_dict(self) -> Dict[str, Any]:
        return {
            "factor_id": self.factor_id,
            "parameter": self.parameter,
            "claims": list(self.claims),
            "source": self.source,
        }


COMPOSED_ENHANCEMENT = RateFactor(
    factor_id="composed_enhancement",
    parameter="enhancement",
    claims=tuple(PAPER_FACTOR_LOG10_RANGES),
    source=(
        "Composed §2.8 phenomenological enhancement f (EQ-TUN-BAND-01; capped at "
        "MAX_ENHANCEMENT_FACTOR). May contain screening, field, coherence and phonon."
    ),
)
RATE_FACTORS: Dict[str, RateFactor] = {COMPOSED_ENHANCEMENT.factor_id: COMPOSED_ENHANCEMENT}


def dag_duplicates(screening: str, factors: Tuple[RateFactor, ...]) -> List[Dict[str, Any]]:
    """Mechanisms or shared latents claimed by more than one term of a model."""
    terms: List[Tuple[str, Tuple[str, ...]]] = []
    if _SCREENING_CLAIMS.get(screening):
        terms.append((f"screening:{screening}", _SCREENING_CLAIMS[screening]))
    terms.extend((f"factor:{f.factor_id}", f.claims) for f in factors)
    duplicates: List[Dict[str, Any]] = []
    ids = [term_id for term_id, _ in terms]
    for term_id in sorted({i for i in ids if ids.count(i) > 1}):
        duplicates.append({"kind": "repeated_term", "name": term_id, "claimed_by": [term_id] * ids.count(term_id)})
    for mechanism in PAPER_FACTOR_LOG10_RANGES:
        claimants = [term_id for term_id, claims in terms if mechanism in claims]
        if len(claimants) > 1:
            duplicates.append({"kind": "mechanism", "name": mechanism, "claimed_by": claimants})
    for latent, mechanisms in SHARED_LATENTS.items():
        claimants = sorted({t for t, claims in terms if set(claims) & set(mechanisms)})
        if len(claimants) > 1:
            duplicates.append({"kind": "shared_latent", "name": latent, "claimed_by": claimants})
    return duplicates


@dataclass(frozen=True)
class RateModel:
    """Functional form of one rate; ``model_id`` changes when any field changes."""

    rate_mode: str
    reaction: str
    energy_distribution: str
    screening: str = SCREENING_NONE
    factors: Tuple[RateFactor, ...] = ()
    structure: Tuple[Tuple[str, str], ...] = ()
    units: str = RATE_UNITS

    def __post_init__(self) -> None:
        if self.rate_mode not in _ENERGY_BY_MODE:
            raise ValueError(f"unknown rate_mode {self.rate_mode!r}")
        if self.screening not in _SCREENING_CLAIMS:
            raise ValueError(f"unknown screening prescription {self.screening!r}")
        is_two_body = self.rate_mode == RateMode.TWO_BODY.value
        if not is_two_body and (self.screening != SCREENING_NONE or self.factors):
            raise ValueError("screening prescriptions and factors apply to the two-body kernel only")
        duplicates = dag_duplicates(self.screening, self.factors)
        if duplicates:
            raise DuplicatedFactorError(duplicates)

    @property
    def model_id(self) -> str:
        factor_ids = "+".join(f.factor_id for f in self.factors) or "none"
        structure = ";".join(f"{k}={v}" for k, v in self.structure) or "none"
        return (
            f"{RATE_MODEL_SCHEMA}|{self.rate_mode}|{self.reaction}|{self.energy_distribution}"
            f"|screening={self.screening}|factors={factor_ids}|structure={structure}|units={self.units}"
        )

    @property
    def scenario_class(self) -> str:
        if self.rate_mode != RateMode.TWO_BODY.value:
            return SCENARIO_CLASS_SPECULATIVE
        if self.screening == SCREENING_NONE and not self.factors:
            return SCENARIO_CLASS_BARE
        return SCENARIO_CLASS_ENHANCED

    @property
    def parameter_names(self) -> Tuple[str, ...]:
        structure = dict(self.structure)
        if self.rate_mode == RateMode.TRAPPED_STATE.value:
            names = ["cluster_lifetime_s", "fusion_probability", "n_coherent"]
            if structure.get("separation") == SEPARATION_EXPLICIT:
                names.append("trap_separation_m")
            if structure.get("p_occ") == P_OCC_SUPPLIED:
                names.append("p4_occupation")
            return tuple(names)
        if self.rate_mode == RateMode.THREE_BODY.value:
            return ("compression_ratio", "proton_fraction", "conversion_probability",
                    "mass_renormalization", "n_coherent")
        names = ["screening_shift_ev"] if self.screening == SCREENING_CONSTANT_SHIFT else []
        return tuple(names + [f.parameter for f in self.factors])

    def as_dict(self) -> Dict[str, Any]:
        return {
            "schema": RATE_MODEL_SCHEMA,
            "model_id": self.model_id,
            "rate_mode": self.rate_mode,
            "reaction": self.reaction,
            "energy_distribution": self.energy_distribution,
            "screening": self.screening,
            "factors": [f.as_dict() for f in self.factors],
            "structure": dict(self.structure),
            "units": self.units,
            "scenario_class": self.scenario_class,
            "parameters": list(self.parameter_names),
        }


@dataclass(frozen=True)
class RatePoint:
    """A model plus the case values that fill it."""

    model: RateModel
    params: Dict[str, float] = field(default_factory=dict)


def normalize_rate_mode(mode: Any) -> str:
    value = mode.value if isinstance(mode, RateMode) else str(mode or "").strip().lower()
    return value if value in _ENERGY_BY_MODE else RateMode.TWO_BODY.value


def _reaction_label(mode: str, identity: ReactionIdentity) -> str:
    if mode == RateMode.TWO_BODY.value:
        return identity.spec.reaction_id
    if mode == RateMode.TRAPPED_STATE.value:
        return f"like_pair:{identity.loaded_isotope}"
    return THREE_BODY_CHAIN


def _model(config: SimulationConfig, mode: str, **fields: Any) -> RateModel:
    identity = resolve_reaction_identity(config)
    return RateModel(mode, _reaction_label(mode, identity), _ENERGY_BY_MODE[mode], **fields)


def bare_reference_point(config: SimulationConfig) -> RatePoint:
    """Two-body rate with zero screening shift and unity multiplier."""
    return RatePoint(_model(config, RateMode.TWO_BODY.value))


def build_rate_point(
    config: SimulationConfig,
    *,
    mode: Any = RateMode.TWO_BODY,
    enhancement: float = 1.0,
    geometry_mode: Optional[str] = None,
    p4_occupation: Optional[float] = None,
    n_coherent: float = 1.0,
) -> RatePoint:
    """The point model for a run: the composed enhancement for two-body, case inputs otherwise."""
    mode_value = normalize_rate_mode(mode)
    if mode_value == RateMode.TWO_BODY.value:
        model = _model(config, mode_value, factors=(COMPOSED_ENHANCEMENT,))
        return RatePoint(model, {"enhancement": float(enhancement)})
    if mode_value == RateMode.THREE_BODY.value:
        return RatePoint(_model(config, mode_value), {
            "compression_ratio": DEFAULT_COMPRESSION_RATIO,
            "proton_fraction": DEFAULT_PROTON_FRACTION,
            "conversion_probability": DEFAULT_THREE_BODY_CONVERSION,
            "mass_renormalization": DEFAULT_MASS_RENORMALIZATION,
            "n_coherent": float(n_coherent),
        })
    separation = geometry_mode if geometry_mode in _NAMED_GEOMETRIES else SEPARATION_EXPLICIT
    p_occ = P_OCC_UNITY_DEFAULT if p4_occupation is None else P_OCC_SUPPLIED
    params = {
        "cluster_lifetime_s": DEFAULT_CLUSTER_LIFETIME_S,
        "fusion_probability": 1.0,
        "n_coherent": float(n_coherent),
    }
    if separation == SEPARATION_EXPLICIT:
        params["trap_separation_m"] = DEFAULT_TRAP_SEPARATION_M
    if p4_occupation is not None:
        params["p4_occupation"] = float(p4_occupation)
    model = _model(config, mode_value, structure=(("separation", separation), ("p_occ", p_occ)))
    return RatePoint(model, params)


def _validated_params(model: RateModel, params: Mapping[str, float]) -> Dict[str, float]:
    expected = set(model.parameter_names)
    missing = sorted(expected - set(params))
    unexpected = sorted(set(params) - expected)
    if missing or unexpected:
        raise RateInputError(f"{model.model_id}: missing={missing} unexpected={unexpected}")
    values: Dict[str, float] = {}
    for name in model.parameter_names:
        value = float(params[name])
        if not math.isfinite(value) or value < 0.0:
            raise RateInputError(f"{name} must be finite and non-negative, got {value!r}")
        if name in _POSITIVE_PARAMS and value <= 0.0:
            raise RateInputError(f"{name} must be positive, got {value!r}")
        values[name] = value
    return values


def _two_body_result(config: SimulationConfig, model: RateModel, values: Dict[str, float]) -> ReactionRateResult:
    identity = resolve_reaction_identity(config)
    shift_ev = values.get("screening_shift_ev", 0.0)
    terms = two_body_rate_terms(
        identity,
        config.temperature,
        enhancement=values.get("enhancement", 1.0),
        screening_shift_keV=shift_ev / 1000.0,
    )
    notes = (
        "Free-particle two-body reference rate at the single energy E = kT "
        "(σ(E)·v̄ proxy, not a Maxwellian ⟨σv⟩). Not a validated lattice-LENR "
        "mechanism; see paper §5A.3."
    )
    if not identity.is_rate_computable:
        notes += f" Rate not computed for {identity.spec.reaction_id}: {identity.spec.status_reason}"
    is_reference_form = model.screening == SCREENING_NONE
    return ReactionRateResult(
        rate_per_m3_s=terms.rate_per_m3_s,
        mode=RateMode.TWO_BODY.value,
        claim_tier="established_reference" if is_reference_form else "speculative_exploratory",
        collective_factor=1.0,
        references=["gamow1928", "standard thermonuclear <sigma v>"],
        provenance={
            "enhancement": terms.enhancement,
            "tunneling_probability": calculate_tunneling_probability(config, terms.enhancement),
            "screening_shift_eV": float(shift_ev),
            "e_cm_keV": terms.e_cm_keV,
            "e_eff_keV": terms.e_eff_keV,
            "sommerfeld_eta": terms.sommerfeld_eta,
            "cross_section_m2": terms.sigma_m2,
            "log10_cross_section_m2": terms.log10_sigma_m2,
            "v_mean_m_s": terms.v_mean_m_s,
            "log10_rate_per_m3_s": terms.log10_rate_per_m3_s,
            "rate_value_status": terms.rate_value_status,
        },
        notes=notes,
        rate_status=identity.rate_status,
        reaction=identity.as_dict(),
    )


def _with_log10(result: ReactionRateResult) -> ReactionRateResult:
    if "log10_rate_per_m3_s" in result.provenance and result.rate_status == "computed":
        return result
    rate = float(result.rate_per_m3_s)
    if result.rate_status != "computed":
        log10_rate, status = None, RATE_VALUE_NOT_COMPUTED
    elif rate > 0.0 and math.isfinite(rate):
        log10_rate, status = math.log10(rate), "finite"
    else:
        log10_rate, status = None, "exact_zero"
    provenance = {**result.provenance, "log10_rate_per_m3_s": log10_rate, "rate_value_status": status}
    return replace(result, provenance=provenance)


def evaluate_rate(config: SimulationConfig, model: RateModel, params: Mapping[str, float]) -> ReactionRateResult:
    """Evaluate ``model`` for the case in ``config`` with ``params`` (pure, deterministic)."""
    expected_reaction = _reaction_label(model.rate_mode, resolve_reaction_identity(config))
    if model.reaction != expected_reaction:
        raise RateInputError(
            f"model reaction {model.reaction!r} does not match the case reaction {expected_reaction!r}"
        )
    values = _validated_params(model, params)
    if model.rate_mode == RateMode.TWO_BODY.value:
        result = _two_body_result(config, model, values)
    elif model.rate_mode == RateMode.TRAPPED_STATE.value:
        separation = dict(model.structure).get("separation", SEPARATION_EXPLICIT)
        result = compute_trapped_state_rate(
            config,
            trap_separation_m=values.get("trap_separation_m", DEFAULT_TRAP_SEPARATION_M),
            geometry_mode=None if separation == SEPARATION_EXPLICIT else separation,
            cluster_lifetime_s=values["cluster_lifetime_s"],
            n_coherent=values["n_coherent"],
            fusion_probability=values["fusion_probability"],
            p4_occupation=values.get("p4_occupation"),
        )
    else:
        result = compute_three_body_rate(config, **values)
    return replace(_with_log10(result), model=model.as_dict())


def evaluate_point(config: SimulationConfig, point: RatePoint) -> ReactionRateResult:
    return evaluate_rate(config, point.model, point.params)


__all__ = [
    "RATE_MODEL_SCHEMA",
    "SCREENING_NONE",
    "SCREENING_CONSTANT_SHIFT",
    "SCENARIO_CLASS_BARE",
    "SCENARIO_CLASS_ENHANCED",
    "SCENARIO_CLASS_SPECULATIVE",
    "COMPOSED_ENHANCEMENT",
    "RATE_FACTORS",
    "DuplicatedFactorError",
    "RateInputError",
    "RateFactor",
    "RateModel",
    "RatePoint",
    "dag_duplicates",
    "normalize_rate_mode",
    "bare_reference_point",
    "build_rate_point",
    "evaluate_rate",
    "evaluate_point",
]
