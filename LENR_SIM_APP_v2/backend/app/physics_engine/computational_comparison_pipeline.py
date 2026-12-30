"""Grouped theory-pipeline, validation, and scoring rows for the comparison table.

Members of a ``THEORY_COMPOSITION_GROUPS`` group count once. A group winner,
a combined enhancement, or a scoring rank is never the table result.
``null_recombination`` stays visible as the control.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, List, Mapping

from app.physics_engine.heat_component_kinds import watt_component_kind
from app.physics_engine.host_conditions import apply_host_electron_density
from app.physics_engine.theory_pipeline import THEORY_COMPOSITION_GROUPS, get_default_pipeline
from app.physics_engine.theory_scoring import compute_theory_scores
from app.physics_engine.theory_validation import validate_all_theories
from app.physics_engine.unified_lenr_model.host_support import module_allowed_on_host


def pipeline_conditions(condition: Mapping[str, Any]) -> Dict[str, Any]:
    conditions: Dict[str, Any] = {
        "temperature": float(condition["temperature_k"]),
        "pressure": 101325.0,
        "pressure_quantity": "unspecified_ambient",
        "electric_field": 1e6,
        "loading_ratio": float(condition["loading_ratio"]),
        "surface_roughness": 5e-9,
        "material_system": condition["material_system"],
        "host_material": condition["host_material"],
        "electrolyte_family": condition.get("electrolyte_family") or "li",
    }
    return apply_host_electron_density(conditions)


def _enabled_ids(host_material: str) -> List[str]:
    pipeline = get_default_pipeline()
    return [
        theory_id
        for theory_id in pipeline.registered_ids
        if module_allowed_on_host(theory_id, host_material)
    ]


def _group_of(theory_id: str) -> str:
    return THEORY_COMPOSITION_GROUPS.get(theory_id, "ungrouped")


def grouped_pipeline_block(condition: Mapping[str, Any]) -> Dict[str, Any]:
    """Run the pipeline and keep every grouped member visible."""
    conditions = pipeline_conditions(condition)
    enabled = _enabled_ids(str(condition["host_material"]))
    result = get_default_pipeline().run(conditions=conditions, enabled_theories=enabled)
    members: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    watts: List[Dict[str, Any]] = []
    null_control = None
    for contrib in result.contributions:
        group = _group_of(contrib.theory_id)
        row = {
            "theory_id": contrib.theory_id,
            "group": group,
            "enhancement_factor": float(contrib.enhancement_factor),
            "energy_output_watts": float(contrib.energy_output_watts),
            "watt_kind": watt_component_kind(contrib.theory_id),
            "is_applicable": bool(contrib.is_applicable),
            "claim_tier": contrib.claim_tier,
            "control_role": str((contrib.provenance or {}).get("control_role") or ""),
        }
        members[group].append(row)
        if contrib.energy_output_watts:
            watts.append(
                {
                    "theory_id": contrib.theory_id,
                    "watts": float(contrib.energy_output_watts),
                    "watt_kind": watt_component_kind(contrib.theory_id),
                }
            )
        if contrib.theory_id == "null_recombination":
            null_control = row
    groups = []
    for group, items in sorted(members.items()):
        applicable = [item for item in items if item["is_applicable"]]
        factors = [item["enhancement_factor"] for item in applicable]
        groups.append(
            {
                "group": group,
                "member_count": len(items),
                "counts_once": True,
                "members": items,
                "enhancement_span": (
                    {"min": min(factors), "max": max(factors)} if factors else None
                ),
            }
        )
    cap_ties = list(result.cap_tie_theories or [])
    return {
        "groups": groups,
        "cap_tie_theories": cap_ties,
        "cap_ties_shown_as_ties": True,
        "null_recombination": null_control,
        "watt_components": watts,
        "watt_kinds_are_not_one_quantity": True,
        "combined_enhancement_bookkeeping": float(result.combined_enhancement),
        "combined_enhancement_is_not_the_result": True,
        "applied_groups": result.applied_groups,
        "enabled_theories": enabled,
    }


def grouped_assessment_block(condition: Mapping[str, Any]) -> Dict[str, Any]:
    """Validation and scoring share pipeline contributions; they count as one family."""
    conditions = pipeline_conditions(condition)
    enabled = _enabled_ids(str(condition["host_material"]))
    reports = validate_all_theories(conditions, enabled_theories=enabled)
    scores = compute_theory_scores(
        conditions, enabled_theories=enabled, skip_sensitivity=True
    )
    by_group: Dict[str, Dict[str, Any]] = {}
    for report in reports:
        group = _group_of(report.theory_id)
        bucket = by_group.setdefault(
            group, {"group": group, "validation": [], "scores": []}
        )
        bucket["validation"].append(
            {
                "theory_id": report.theory_id,
                "overall_pass_rate": float(report.overall_pass_rate),
            }
        )
    for theory_id, score in scores.items():
        group = _group_of(theory_id)
        bucket = by_group.setdefault(
            group, {"group": group, "validation": [], "scores": []}
        )
        bucket["scores"].append(
            {
                "theory_id": theory_id,
                "final_score": float(score.get("final_score") or 0.0),
                "scoring_status": score.get("scoring_status"),
            }
        )
    return {
        "family": "pipeline_assessment",
        "counts_once": True,
        "groups": [by_group[key] for key in sorted(by_group)],
        "ranking": None,
        "note": (
            "Validation pass rates and scoring values are model bookkeeping. "
            "They are grouped and are not a theory ranking or a posterior."
        ),
    }
