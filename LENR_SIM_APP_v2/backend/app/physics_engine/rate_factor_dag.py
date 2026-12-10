"""Review 02 R2-08 / F12 — rate-factor DAG for the §2.8 enhancement stack.

Builds a named dependency / shared-latent factorisation so correlated paper
factors are not silently multiplied as independent causes. Sensitivity floor
and cap are **scenario policy** (governance band), not a physics upper bound
or measured confidence interval.

Honesty locks (binding):
- ``lenr_proved`` remains false
- all ``EQ-OPEN-*`` remain OPEN
- no RH / theta scoring
- no new unconstrained enhancement rates that inflate claims
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR

SCHEMA_VERSION = "rate-factor-dag-v1"

# Paper §2.8 bookkeeping factor log10 ranges (illustrative phenomenological
# bands). Endpoint products of these ranges are ~10^2.5–10^5.5, which is
# *not* identical to the adopted scenario band 10^3–10^5 (R2-08).
PAPER_FACTOR_LOG10_RANGES: Dict[str, Tuple[float, float]] = {
    "screening": (1.0, 2.0),      # ~10^1–10^2
    "field": (0.5, 1.0),          # ~10^0.5–10^1
    "coherence": (1.0, 2.0),      # ~10^1–10^2
    "phonon": (0.0, 0.5),         # ~10^0–10^0.5
}

# Adopted sensitivity band — deliberate scenario policy / governance ceiling.
# Do not present as a mathematical consequence of PAPER_FACTOR_LOG10_RANGES.
SCENARIO_POLICY_FLOOR: float = 1.0e3
SCENARIO_POLICY_CAP: float = float(MAX_ENHANCEMENT_FACTOR)  # 1e5

# DAG layers (Review 02 R2-08 generative model sketch).
DAG_LAYERS: Tuple[str, ...] = (
    "controlled_inputs",
    "measured_material_state",
    "model_specific_interaction",
    "named_reaction_kernel",
    "shared_observation_operators",
)

# Shared latents (material-state nodes). Factors that share a latent must not
# both fully multiply that cause.
SHARED_LATENTS: Dict[str, Tuple[str, ...]] = {
    "electron_density": ("screening",),
    "interface_field": ("screening", "field"),
    "lattice_order": ("coherence",),
    "phonon_occupation": ("coherence", "phonon"),
}

# Grouped composition for the paper four-factor stack: max within a shared-
# cause group, multiply across groups (mirrors theory/bubble contracts).
PAPER_FACTOR_GROUPS: Dict[str, Tuple[str, ...]] = {
    "electronic_interface": ("screening", "field"),
    "lattice_collective": ("coherence", "phonon"),
}

HONESTY_LOCKS: Dict[str, Any] = {
    "lenr_proved": False,
    "eq_open_stay_open": True,
    "rh_theta_scoring": False,
    "closes_eq_open": False,
    "sensitivity_band_kind": "scenario_policy",
    "sensitivity_band_is_physics_bound": False,
    "sensitivity_band_is_confidence_interval": False,
    "notes": (
        "R2-08/F12 rate-factor DAG: named shared latents; scenario floor/cap "
        "disclosed as policy not physics; naive four-factor product retained "
        "only for pedagogy / endpoint arithmetic disclosure."
    ),
}


def _safe_log10(value: float) -> float:
    if not math.isfinite(value) or value <= 0.0:
        return 0.0
    return math.log10(float(value))


def _safe_pow10(log10_value: float) -> float:
    if not math.isfinite(log10_value):
        return math.inf
    if log10_value >= 300.0:
        return math.inf
    return 10.0 ** float(log10_value)


def paper_endpoint_products() -> Dict[str, float]:
    """Unconstrained endpoint products of the four §2.8 log10 ranges.

    Returns linear factors for the component-range corners (~316 … ~3.16e5),
    which are **not** identical to the adopted 10^3–10^5 scenario band.
    """
    lo = sum(bounds[0] for bounds in PAPER_FACTOR_LOG10_RANGES.values())
    hi = sum(bounds[1] for bounds in PAPER_FACTOR_LOG10_RANGES.values())
    return {
        "log10_lo": float(lo),
        "log10_hi": float(hi),
        "linear_lo": _safe_pow10(lo),
        "linear_hi": _safe_pow10(hi),
        "adopted_scenario_floor": SCENARIO_POLICY_FLOOR,
        "adopted_scenario_cap": SCENARIO_POLICY_CAP,
        "endpoint_equals_adopted_band": False,
        "disclosure": (
            "Component-range endpoint products ≈10^2.5–10^5.5; adopted "
            "10^3–10^5 band is deliberate scenario policy / governance "
            "floor+cap, not a derived physical bound."
        ),
    }


def scenario_policy_metadata() -> Dict[str, Any]:
    """Disclose sensitivity floor/cap as scenario policy (R2-08)."""
    return {
        "kind": "scenario_policy",
        "floor": SCENARIO_POLICY_FLOOR,
        "cap": SCENARIO_POLICY_CAP,
        "is_physics_bound": False,
        "is_confidence_interval": False,
        "is_measured_interval": False,
        "sampling": "joint_log_uniform_within_policy_band_or_factor_ranges",
        "lean_theorems": ["EQ-COMP-01", "EQ-TUN-BAND-01"],
        "review_ids": ["R2-08", "F12"],
    }


def dag_structure() -> Dict[str, Any]:
    """Named generative DAG for the enhancement stack."""
    return {
        "schema": SCHEMA_VERSION,
        "layers": list(DAG_LAYERS),
        "shared_latents": {
            name: {"claimed_by_factors": list(factors)}
            for name, factors in SHARED_LATENTS.items()
        },
        "paper_factor_groups": {
            name: list(members) for name, members in PAPER_FACTOR_GROUPS.items()
        },
        "composition_rule": "shared_latent_grouped_max_product",
        "allow_factor_only_if_mechanism_not_already_accounted": True,
        "honesty": dict(HONESTY_LOCKS),
    }


def _normalize_factors(factors: Mapping[str, float]) -> Dict[str, float]:
    out: Dict[str, float] = {}
    for key in PAPER_FACTOR_LOG10_RANGES:
        raw = factors.get(key, 1.0)
        try:
            value = float(raw)
        except (TypeError, ValueError):
            value = 1.0
        if not math.isfinite(value) or value <= 0.0:
            value = 1.0
        out[key] = value
    return out


def naive_product(factors: Mapping[str, float]) -> float:
    """Phenomenological four-factor product (may double-count shared causes)."""
    values = _normalize_factors(factors)
    log10_total = sum(_safe_log10(v) for v in values.values())
    return _safe_pow10(log10_total)


def dag_governed_product(
    factors: Mapping[str, float],
) -> Tuple[float, List[Dict[str, Any]]]:
    """Max within shared-cause groups; multiply across groups.

    Factors that describe the same latent (e.g. screening+field both claim
    interface_field) contribute once via ``max``, not via a silent product.
    """
    values = _normalize_factors(factors)
    log10_total = 0.0
    groups: List[Dict[str, Any]] = []

    for group_name, members in PAPER_FACTOR_GROUPS.items():
        candidates = [
            {
                "id": member,
                "value": values[member],
                "log10_value": _safe_log10(values[member]),
            }
            for member in members
        ]
        selected = max(candidates, key=lambda row: row["value"])
        excluded = [c["id"] for c in candidates if c["id"] != selected["id"]]
        log10_total += selected["log10_value"]
        groups.append(
            {
                "group": group_name,
                "rule": "max" if len(candidates) > 1 else "pass_through",
                "selected": selected["id"],
                "selected_value": selected["value"],
                "excluded_overlap": excluded,
                "candidates": candidates,
                "shared_latents": [
                    latent
                    for latent, claimed in SHARED_LATENTS.items()
                    if set(claimed) & set(members)
                ],
            }
        )

    return _safe_pow10(log10_total), groups


def apply_scenario_policy(
    value: float,
    *,
    floor: float = SCENARIO_POLICY_FLOOR,
    cap: float = SCENARIO_POLICY_CAP,
    apply_floor: bool = False,
    apply_cap: bool = True,
) -> Dict[str, Any]:
    """Disclose scenario-policy floor/cap; optionally clamp.

    Claim-bearing totals **cap** at the governance ceiling (never inflate).
    The sensitivity **floor** is for band / prior bookkeeping only — applying
    it to computed mechanism products would invent enhancement (forbidden).
    """
    raw = float(value) if math.isfinite(value) else math.inf
    clipped = raw
    below_floor = math.isfinite(raw) and raw < floor
    above_cap = (not math.isfinite(raw)) or raw > cap
    hit_floor = False
    hit_cap = False
    if apply_floor and below_floor:
        clipped = floor
        hit_floor = True
    if apply_cap and above_cap:
        clipped = cap
        hit_cap = True
    return {
        "value_raw": raw,
        "value_policy": float(clipped) if math.isfinite(clipped) else float(cap),
        "below_floor": below_floor,
        "above_cap": above_cap,
        "hit_floor": hit_floor,
        "hit_cap": hit_cap,
        "apply_floor": bool(apply_floor),
        "apply_cap": bool(apply_cap),
        "policy": scenario_policy_metadata(),
    }


@dataclass(frozen=True)
class RateFactorDagResult:
    """Composable enhancement under the rate-factor DAG."""

    factors: Dict[str, float]
    naive_product: float
    dag_product_raw: float
    dag_product_policy: float
    below_floor: bool
    above_cap: bool
    hit_floor: bool
    hit_cap: bool
    groups: List[Dict[str, Any]] = field(default_factory=list)
    endpoint_products: Dict[str, float] = field(default_factory=dict)
    provenance: Dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "schema": SCHEMA_VERSION,
            "factors": {k: float(v) for k, v in self.factors.items()},
            "naive_product": float(self.naive_product),
            "dag_product_raw": float(self.dag_product_raw),
            "dag_product_policy": float(self.dag_product_policy),
            "below_floor": bool(self.below_floor),
            "above_cap": bool(self.above_cap),
            "hit_floor": bool(self.hit_floor),
            "hit_cap": bool(self.hit_cap),
            "groups": list(self.groups),
            "endpoint_products": dict(self.endpoint_products),
            "provenance": dict(self.provenance),
            "honesty": dict(HONESTY_LOCKS),
            "dag": dag_structure(),
        }


def compose_rate_factors(
    factors: Mapping[str, float],
    *,
    apply_cap: bool = True,
    apply_floor: bool = False,
) -> RateFactorDagResult:
    """Compose paper-stack factors with shared-latent de-duplication.

    Claim-bearing total = DAG-governed product, **capped** at the governance
    ceiling. Floor is **not** applied by default — lifting small mechanism
    products to 10^3 would invent enhancement (R2-08 honesty). The naive
    multiplicative stack is disclosure-only when shared latents overlap.
    """
    values = _normalize_factors(factors)
    naive = naive_product(values)
    dag_raw, groups = dag_governed_product(values)
    policy = apply_scenario_policy(
        dag_raw,
        apply_floor=apply_floor,
        apply_cap=apply_cap,
    )
    claim_total = float(policy["value_policy"])

    return RateFactorDagResult(
        factors=values,
        naive_product=float(naive) if math.isfinite(naive) else math.inf,
        dag_product_raw=float(dag_raw) if math.isfinite(dag_raw) else math.inf,
        dag_product_policy=float(claim_total),
        below_floor=bool(policy["below_floor"]),
        above_cap=bool(policy["above_cap"]),
        hit_floor=bool(policy["hit_floor"]),
        hit_cap=bool(policy["hit_cap"]),
        groups=groups,
        endpoint_products=paper_endpoint_products(),
        provenance={
            "composition_rule": "shared_latent_grouped_max_product",
            "naive_product_role": "pedagogy_and_endpoint_disclosure_only",
            "claim_bearing_total": "dag_product_policy",
            "floor_applied_to_claim_total": bool(apply_floor),
            "cap_applied_to_claim_total": bool(apply_cap),
            "policy": scenario_policy_metadata(),
            "review_ids": ["R2-08", "F12"],
            "inflates_claims": False,
        },
    )


def monte_carlo_policy_hit_fraction(
    n_samples: int = 2000,
    *,
    seed: int = 42,
    joint: bool = True,
) -> Dict[str, Any]:
    """Sample factors jointly; report fraction outside the scenario band.

    Factors are drawn log-uniform within each paper range (joint independent
    uniforms in log10 space when ``joint=True``). Fractions count how often
    the **DAG-governed raw** product lies below the policy floor or above the
    policy cap — bookkeeping for the adopted sensitivity band, **not**
    evidence of a physical maximum (R2-08).
    """
    if n_samples <= 0:
        raise ValueError("n_samples must be positive")

    # Deterministic LCG — avoid numpy dependency for this honesty helper.
    state = seed & 0xFFFFFFFF

    def _unit() -> float:
        nonlocal state
        state = (1664525 * state + 1013904223) & 0xFFFFFFFF
        return state / 4294967296.0

    below_floor = 0
    above_cap = 0
    for _ in range(n_samples):
        factors: Dict[str, float] = {}
        for name, (lo, hi) in PAPER_FACTOR_LOG10_RANGES.items():
            u = _unit() if joint else _unit()
            log10_v = lo + (hi - lo) * u
            factors[name] = _safe_pow10(log10_v)
        # Cap-only claim compose; band membership uses raw DAG product.
        result = compose_rate_factors(factors, apply_cap=True, apply_floor=False)
        if result.below_floor:
            below_floor += 1
        if result.above_cap:
            above_cap += 1

    return {
        "n_samples": int(n_samples),
        "seed": int(seed),
        "joint_sampling": bool(joint),
        "fraction_below_floor": below_floor / float(n_samples),
        "fraction_above_cap": above_cap / float(n_samples),
        # Aliases retained for callers that say "hit".
        "fraction_hit_floor": below_floor / float(n_samples),
        "fraction_hit_cap": above_cap / float(n_samples),
        "policy": scenario_policy_metadata(),
        "note": (
            "Below-floor / above-cap fractions are scenario-policy "
            "bookkeeping for the adopted 10^3–10^5 band, not independent "
            "evidence of a physical bound (R2-08)."
        ),
    }


def factor_dag_summary_for_open_questions(
    factors: Optional[Mapping[str, float]] = None,
) -> Dict[str, Any]:
    """Compact block for the open_questions composition surface."""
    sample = factors or {
        "screening": 10.0,
        "field": 10.0 ** 0.5,
        "coherence": 10.0,
        "phonon": 1.0,
    }
    composed = compose_rate_factors(sample)
    return {
        "schema": SCHEMA_VERSION,
        "review_ids": ["R2-08", "F12"],
        "endpoint_products": paper_endpoint_products(),
        "policy": scenario_policy_metadata(),
        "dag_layers": list(DAG_LAYERS),
        "shared_latents": {
            name: list(claimed) for name, claimed in SHARED_LATENTS.items()
        },
        "composition_rule": "shared_latent_grouped_max_product",
        "example_compose": {
            "factors": composed.factors,
            "naive_product": composed.naive_product,
            "dag_product_raw": composed.dag_product_raw,
            "dag_product_policy": composed.dag_product_policy,
            "below_floor": composed.below_floor,
            "above_cap": composed.above_cap,
            "hit_floor": composed.hit_floor,
            "hit_cap": composed.hit_cap,
        },
        "honesty": dict(HONESTY_LOCKS),
    }


__all__ = [
    "SCHEMA_VERSION",
    "PAPER_FACTOR_LOG10_RANGES",
    "SCENARIO_POLICY_FLOOR",
    "SCENARIO_POLICY_CAP",
    "DAG_LAYERS",
    "SHARED_LATENTS",
    "PAPER_FACTOR_GROUPS",
    "HONESTY_LOCKS",
    "RateFactorDagResult",
    "paper_endpoint_products",
    "scenario_policy_metadata",
    "dag_structure",
    "naive_product",
    "dag_governed_product",
    "apply_scenario_policy",
    "compose_rate_factors",
    "monte_carlo_policy_hit_fraction",
    "factor_dag_summary_for_open_questions",
]
