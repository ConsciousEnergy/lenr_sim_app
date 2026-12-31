"""Order-independent composition-group selection for the theory pipeline.

Eligibility is applied before the score. Uncalibrated D17 scalings stay
inspectable on the contribution and do not enter the primary product.
A tied maximum is reported with every tied candidate; the group does not
pick the first array entry.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR
from app.physics_engine.gamow_log import linear_from_log10
from app.physics_engine.theory_protocol import TheoryContribution

UNCALIBRATED_SCALING_IDS = frozenset(
    {
        "iwamura_transmutation",
        "swartz_nanor",
        "hagelstein_phonon",
        "non_equilibrium_thermo",
    }
)

SELECTION_RULE = "max(enhancement_factor * max(confidence, 1e-6))"
_CONFIDENCE_FLOOR = 1e-6
_SCORE_RTOL = 1e-12
_SCORE_ATOL = 1e-15


def selection_score(contribution: TheoryContribution) -> float:
    return float(contribution.enhancement_factor) * max(
        float(contribution.confidence), _CONFIDENCE_FLOOR
    )


def is_composition_eligible(contribution: TheoryContribution) -> Tuple[bool, str]:
    if not contribution.is_applicable:
        return False, "not_applicable"
    if contribution.theory_id in UNCALIBRATED_SCALING_IDS:
        return False, "uncalibrated_scaling"
    provenance = contribution.provenance or {}
    if provenance.get("entered_product") is False:
        return False, str(provenance.get("omission_reason") or "omitted_before_selection")
    factor = float(contribution.enhancement_factor)
    if not math.isfinite(factor) or factor < 0.0:
        return False, "invalid_enhancement"
    return True, "eligible"


def _scores_tied(left: float, right: float) -> bool:
    scale = max(1.0, abs(left), abs(right))
    return abs(left - right) <= max(_SCORE_ATOL, _SCORE_RTOL * scale)


def select_group_winner(
    group_contributions: Sequence[TheoryContribution],
) -> Dict[str, Any]:
    """Pick the unique maximum score, or report an unresolved tie."""
    if not group_contributions:
        return {
            "selected": None,
            "is_tie": False,
            "tied": [],
            "score": None,
        }
    scored = [(selection_score(item), item) for item in group_contributions]
    best = max(score for score, _item in scored)
    tied = [item for score, item in scored if _scores_tied(score, best)]
    tied_sorted = sorted(tied, key=lambda item: item.theory_id)
    if len(tied_sorted) == 1:
        return {
            "selected": tied_sorted[0],
            "is_tie": False,
            "tied": tied_sorted,
            "score": best,
        }
    return {
        "selected": None,
        "is_tie": True,
        "tied": tied_sorted,
        "score": best,
    }


def _log10_raw(contribution: TheoryContribution) -> Optional[float]:
    observables = contribution.observables or {}
    raw = observables.get("log10_enhancement_raw")
    if isinstance(raw, (int, float)) and math.isfinite(float(raw)):
        return float(raw)
    factor = float(contribution.enhancement_factor)
    if math.isfinite(factor) and factor > 0.0:
        # Display-capped value with no uncapped log: residual is unavailable
        # once the factor sits on the ceiling.
        if factor >= MAX_ENHANCEMENT_FACTOR * (1.0 - 1e-9):
            return None
        return math.log10(factor)
    return None


def module_saturation_rows(
    contributions: Sequence[TheoryContribution],
) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    capped_ids: List[str] = []
    for contribution in contributions:
        if not contribution.is_applicable:
            continue
        factor = float(contribution.enhancement_factor)
        log10_raw = _log10_raw(contribution)
        saturated = math.isfinite(factor) and factor >= MAX_ENHANCEMENT_FACTOR * (1.0 - 1e-9)
        if saturated:
            capped_ids.append(contribution.theory_id)
        rows.append(
            {
                "theory_id": contribution.theory_id,
                "enhancement_factor": factor,
                "log10_enhancement_raw": log10_raw,
                "is_saturated": saturated,
                "uncalibrated_scaling": contribution.theory_id in UNCALIBRATED_SCALING_IDS,
            }
        )
    cap_tie = len(capped_ids) > 1
    for row in rows:
        row["cap_tie"] = bool(row["is_saturated"] and cap_tie)
    return rows


def combine_grouped_contributions(
    contributions: Sequence[TheoryContribution],
    *,
    group_of,
    ungrouped_fallback: str,
    combination_rule: str,
) -> Dict[str, Any]:
    grouped: Dict[str, List[TheoryContribution]] = {}
    ungrouped: List[str] = []
    excluded_theories: List[Dict[str, str]] = []

    for contribution in contributions:
        eligible, reason = is_composition_eligible(contribution)
        if not eligible:
            if contribution.is_applicable and reason != "not_applicable":
                group = group_of(contribution.theory_id) or ungrouped_fallback
                contribution.provenance = {
                    **(contribution.provenance or {}),
                    "composition_group": group,
                    "composition_status": f"excluded_{reason}",
                    "composition_exclusion_reason": reason,
                }
                excluded_theories.append(
                    {
                        "theory_id": contribution.theory_id,
                        "group": group,
                        "excluded_by": reason,
                    }
                )
            continue
        group = group_of(contribution.theory_id)
        if group is None:
            group = ungrouped_fallback
            ungrouped.append(contribution.theory_id)
        grouped.setdefault(group, []).append(contribution)

    combined_enhancement = 1.0
    combined_rate_modifier = 1.0
    total_energy = 0.0
    log10_raw_sum = 0.0
    raw_available = True
    applied_groups: List[Dict[str, Any]] = []
    unresolved_tie = False

    for group_name in grouped:
        group_contributions = grouped[group_name]
        outcome = select_group_winner(group_contributions)
        tied_ids = [item.theory_id for item in outcome["tied"]]
        selected = outcome["selected"]

        if outcome["is_tie"]:
            unresolved_tie = True
            for contribution in group_contributions:
                contribution.provenance = {
                    **(contribution.provenance or {}),
                    "composition_group": group_name,
                    "composition_status": "unresolved_tie",
                }
            applied_groups.append(
                {
                    "group": group_name,
                    "selected_theory": "",
                    "is_tie": True,
                    "tied_theories": tied_ids,
                    "rule": SELECTION_RULE,
                    "candidates": [item.theory_id for item in group_contributions],
                    "selection_score": outcome["score"],
                }
            )
            continue

        selected.provenance = {
            **(selected.provenance or {}),
            "composition_group": group_name,
            "composition_status": "applied",
        }
        for contribution in group_contributions:
            if contribution is selected:
                continue
            contribution.provenance = {
                **(contribution.provenance or {}),
                "composition_group": group_name,
                "composition_status": "excluded_overlap",
            }
            excluded_theories.append(
                {
                    "theory_id": contribution.theory_id,
                    "group": group_name,
                    "excluded_by": selected.theory_id,
                }
            )

        combined_enhancement *= float(selected.enhancement_factor)
        combined_rate_modifier *= float(selected.reaction_rate_modifier)
        total_energy += float(selected.energy_output_watts)
        selected_log = _log10_raw(selected)
        if selected_log is None:
            raw_available = False
        else:
            log10_raw_sum += selected_log
        applied_groups.append(
            {
                "group": group_name,
                "selected_theory": selected.theory_id,
                "is_tie": False,
                "tied_theories": [],
                "rule": SELECTION_RULE,
                "candidates": [item.theory_id for item in group_contributions],
                "selection_score": outcome["score"],
            }
        )

    displayed = min(combined_enhancement, MAX_ENHANCEMENT_FACTOR)
    log10_combined_raw = log10_raw_sum if raw_available and not unresolved_tie else None
    combined_saturated = displayed >= MAX_ENHANCEMENT_FACTOR * (1.0 - 1e-9)
    saturation_rows = module_saturation_rows(contributions)
    cap_tie_theories = [row["theory_id"] for row in saturation_rows if row.get("cap_tie")]

    return {
        "combined_enhancement": displayed,
        "combined_enhancement_raw": (
            None if log10_combined_raw is None else linear_from_log10(log10_combined_raw)
        ),
        "log10_combined_enhancement_raw": log10_combined_raw,
        "combined_is_saturated": combined_saturated,
        "combined_raw_status": (
            "unresolved_group_tie"
            if unresolved_tie
            else ("unavailable" if log10_combined_raw is None else "finite")
        ),
        "combined_reaction_rate_modifier": combined_rate_modifier,
        "total_energy_watts": total_energy,
        "applied_groups": applied_groups,
        "excluded_theories": excluded_theories,
        "combination_rule": combination_rule,
        "ungrouped_theories": sorted(ungrouped),
        "module_saturation": saturation_rows,
        "cap_tie_theories": cap_tie_theories,
        "multiplier_stack_warning": (
            "Multiple composition groups multiply into combined_enhancement; "
            "this can double-count related physics. Prefer single-mechanism "
            "runs for fidelity audits (LENR-ARA P0)."
            if len(applied_groups) > 1
            else ""
        ),
    }
