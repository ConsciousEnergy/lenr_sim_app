"""Opt-in literature likelihood blended into experimental agreement.

Default five-factor scoring is unchanged. This term never promotes claim_tier.
"""

from __future__ import annotations

from typing import Any, Dict, List

from app.data.dataset_io import literature_records
from app.data.driven_beam_benchmark import usable_for_ambient_heat_likelihood
from app.data.observation_typing import (
    measured_excess_heat_watts,
    usable_for_empirical_likelihood,
)
from app.physics_engine.theory_group_selection import UNCALIBRATED_SCALING_IDS
from app.physics_engine.theory_protocol import TheoryContribution

SCORE_MODE_FIVE_FACTOR = "five_factor"
SCORE_MODE_PLUS_LITERATURE = "five_factor_plus_literature"
VALID_SCORE_MODES = (SCORE_MODE_FIVE_FACTOR, SCORE_MODE_PLUS_LITERATURE)

PRODUCT_FRACTION_KEYS = ("product_He4", "product_neutrons", "product_gamma")
FRACTION_STATUS_DERIVED = "derived"
FRACTION_STATUS_ASSUMED = "assumed"
FRACTION_STATUS_UNKNOWN = "unknown"
_VALID_FRACTION_STATUSES = frozenset(
    {FRACTION_STATUS_DERIVED, FRACTION_STATUS_ASSUMED, FRACTION_STATUS_UNKNOWN}
)

# Approximate blend into experimental agreement only (Slice C A-C2).
# Must not promote claim_tier or invent lenr_proved.
LITERATURE_HEURISTIC_WEIGHT = 0.7
LITERATURE_CORPUS_WEIGHT = 0.3


def _explicit_fraction_status(contrib: TheoryContribution, key: str) -> str | None:
    observables = contrib.observables or {}
    raw = observables.get(f"{key}_status")
    if isinstance(raw, str) and raw in _VALID_FRACTION_STATUSES:
        return raw
    provenance = getattr(contrib, "provenance", None) or {}
    nested = provenance.get("product_fraction_status")
    if isinstance(nested, dict):
        stamped = nested.get(key)
        if isinstance(stamped, str) and stamped in _VALID_FRACTION_STATUSES:
            return stamped
    return None


def product_fraction_status(contrib: TheoryContribution, key: str) -> str:
    """Classify a product fraction as derived, assumed, or unknown.

    Missing keys are unknown. A present value without a derived stamp is
    assumed, including hardcoded module fractions. Only derived values
    may earn agreement credit.
    """
    observables = contrib.observables or {}
    explicit = _explicit_fraction_status(contrib, key)
    if explicit == FRACTION_STATUS_UNKNOWN:
        return FRACTION_STATUS_UNKNOWN
    if key not in observables or observables.get(key) is None:
        return FRACTION_STATUS_UNKNOWN
    if explicit == FRACTION_STATUS_DERIVED:
        return FRACTION_STATUS_DERIVED
    if explicit == FRACTION_STATUS_ASSUMED:
        return FRACTION_STATUS_ASSUMED
    return FRACTION_STATUS_ASSUMED


def is_uncalibrated_scaling(contrib: TheoryContribution) -> bool:
    """D17 free scalings stay inspectable and do not earn empirical score credit."""
    if getattr(contrib, "theory_id", None) in UNCALIBRATED_SCALING_IDS:
        return True
    observables = contrib.observables or {}
    if observables.get("uncalibrated_scaling") in (1, 1.0, True):
        return True
    provenance = getattr(contrib, "provenance", None) or {}
    return provenance.get("uncalibrated_scaling") is True


def derived_product_fraction(contrib: TheoryContribution, key: str) -> float | None:
    """Return the fraction only when its status is derived."""
    if product_fraction_status(contrib, key) != FRACTION_STATUS_DERIVED:
        return None
    try:
        value = float((contrib.observables or {}).get(key))
    except (TypeError, ValueError):
        return None
    return value


def _he4_fraction(contrib: TheoryContribution) -> float | None:
    return derived_product_fraction(contrib, "product_He4")


def _radiation_ok(contrib: TheoryContribution) -> bool:
    neutrons = derived_product_fraction(contrib, "product_neutrons")
    gamma = derived_product_fraction(contrib, "product_gamma")
    if neutrons is None or gamma is None:
        return False
    return neutrons < 0.05 and gamma < 0.1


def _ambient_heat_eligible(row: Dict[str, Any]) -> bool:
    """Ambient-heat likelihood only — external-drive / F08 rows are excluded."""
    return usable_for_empirical_likelihood(row) and usable_for_ambient_heat_likelihood(
        row
    )


def literature_likelihood_score(contrib: TheoryContribution) -> float:
    """Compare one contribution to tagged EMP/null literature rows.

    F08 external-drive / driven-beam rows never enter this ambient-heat path.
    """
    score = 0.5
    records: List[Dict[str, Any]] = literature_records()
    emp_heat = []
    for row in records:
        if row.get("claim_tag") != "EMP":
            continue
        if not _ambient_heat_eligible(row):
            continue
        heat = measured_excess_heat_watts(row)
        if heat is not None and heat > 0:
            emp_heat.append(row)
    null_rows = [
        row
        for row in records
        if row.get("claim_tag") == "null" and _ambient_heat_eligible(row)
    ]
    radiation_rows = [
        row for row in records
        if "EQ-OPEN-RAD-01" in (row.get("open_question_ids") or [])
        and row.get("claim_tag") == "EMP"
        and _ambient_heat_eligible(row)
    ]

    he4 = _he4_fraction(contrib)
    if emp_heat and he4 is not None and he4 > 0.5:
        score += 0.2
    if emp_heat and _radiation_ok(contrib):
        score += 0.15
    if radiation_rows and _radiation_ok(contrib):
        score += 0.05
    if null_rows and contrib.energy_output_watts > 10.0:
        score -= 0.1
    return max(0.0, min(1.0, score))


def blend_experimental_agreement(
    contrib: TheoryContribution,
    heuristic: float,
    score_mode: str,
) -> float:
    """Keep the Miles heuristic unless literature mode is opted in."""
    mode = score_mode or SCORE_MODE_FIVE_FACTOR
    if mode != SCORE_MODE_PLUS_LITERATURE:
        return heuristic
    literature = literature_likelihood_score(contrib)
    return max(
        0.0,
        min(
            1.0,
            LITERATURE_HEURISTIC_WEIGHT * heuristic
            + LITERATURE_CORPUS_WEIGHT * literature,
        ),
    )
