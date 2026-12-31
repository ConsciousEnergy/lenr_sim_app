"""Computational comparison table across existing simulation engines.

Recomputes the Phase 4 condition set on the current code. Dependent engines
are grouped. Disagreements and open tests stay visible. A withheld
solver-switch result is never scored or ranked as a usable comparison.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Any, Dict, List, Mapping

from app.physics_engine.computational_comparison_conditions import (
    COMPARISON_CONDITIONS,
    HONESTY_LOCKS,
    KNOWN_OPEN_TESTS,
    SCHEMA,
)
from app.physics_engine.computational_comparison_hydro import hydro_block
from app.physics_engine.computational_comparison_pipeline import (
    grouped_assessment_block,
    grouped_pipeline_block,
)
from app.physics_engine.computational_comparison_rates import (
    consistency_block,
    frequency_null_block,
    paper_benchmark_block,
    rate_block,
)
from app.physics_engine.computational_comparison_withhold import withhold_unsupported_host
from app.physics_engine.unified_lenr_model.host_support import assess_support
from app.utils.json_safe import to_json_safe


def _unsupported_condition(condition: Mapping[str, Any], support: Mapping[str, Any]) -> Dict[str, Any]:
    row = withhold_unsupported_host(
        {
            "question": "Can this host enter a physical rate or ranking comparison?",
            "shared_assumptions": "Unknown hosts are not palladium. Copper has no supported property mapping.",
            "observable": "host_support",
            "unit": "status",
            "decision_criterion": "Unsupported hosts are withheld before computation.",
            "result": dict(support),
        },
        host_material=str(condition["host_material"]),
    )
    return {
        "condition": dict(condition),
        "host_support": dict(support),
        "eligible_for_ranking": False,
        "rows": [row],
        "hydro": None,
        "pipeline": None,
        "assessment": None,
        "rates": None,
        "frequency_null": None,
    }


def _condition_block(condition: Mapping[str, Any]) -> Dict[str, Any]:
    support = assess_support(
        host_material=str(condition["host_material"]),
        reactant=str(condition["reactant"]),
        pressure_quantity="unspecified_ambient",
        model="computational_comparison",
    )
    if not support["supported"]:
        return _unsupported_condition(condition, support)
    hydro = hydro_block(condition)
    production_solver = hydro["production_solver_used"]
    compression = (
        hydro["dynamics_comparison"]["models"][production_solver]["engine_reported"]["compression_ratio"]
    )
    stability = hydro["solver_switch_stability"]
    pipeline = grouped_pipeline_block(condition)
    assessment = grouped_assessment_block(condition)
    rates = rate_block(condition, compression_ratio=compression)
    frequency = frequency_null_block(condition, stability)
    rows: List[Dict[str, Any]] = list(hydro["rows"])
    rows.append(hydro["gas_fill_diagnostic"])
    rows.append(frequency)
    rows.append(
        {
            "question": "What two-body thermal rate does this condition compute?",
            "shared_assumptions": "Maxwellian two-body rate at the stated ambient temperature. Screening shift 0.",
            "observable": "two_body_rate",
            "unit": "m^-3 s^-1",
            "decision_criterion": "Compare only the same channel and unit. Unsupported is not a computed zero.",
            "depends_on_solver_branch": False,
            "agreement_status": rates["thermal_sigmav"]["rate_status"],
            "result": rates["thermal_sigmav"],
            "usable_for_comparison": rates["thermal_sigmav"]["rate_status"] == "computed",
            "scored": False,
            "ranked": False,
        }
    )
    rows.append(
        {
            "question": "Do the grouped theory modules agree on enhancement?",
            "shared_assumptions": "Members of a THEORY_COMPOSITION_GROUPS group count once.",
            "observable": "grouped_enhancement",
            "unit": "1",
            "decision_criterion": "Keep group spans and cap ties visible. Do not pick one module.",
            "depends_on_solver_branch": False,
            "agreement_status": "disagree" if _groups_disagree(pipeline) else "agree",
            "result": {
                "groups": [
                    {
                        "group": item["group"],
                        "member_count": item["member_count"],
                        "enhancement_span": item["enhancement_span"],
                    }
                    for item in pipeline["groups"]
                ],
                "cap_tie_theories": pipeline["cap_tie_theories"],
                "null_recombination": pipeline["null_recombination"],
            },
            "usable_for_comparison": True,
            "scored": False,
            "ranked": False,
        }
    )
    return {
        "condition": dict(condition),
        "host_support": support,
        "eligible_for_ranking": False,
        "solver_switch_stability": stability,
        "hydro": hydro,
        "pipeline": pipeline,
        "assessment": assessment,
        "rates": rates,
        "frequency_null": frequency,
        "rows": rows,
    }


def _groups_disagree(pipeline: Mapping[str, Any]) -> bool:
    spans = [
        group["enhancement_span"]
        for group in pipeline.get("groups") or []
        if group.get("enhancement_span")
    ]
    if len(spans) < 2:
        return False
    maxima = [span["max"] for span in spans]
    return max(maxima) != min(maxima)


def _usable_rows(table_conditions: List[Mapping[str, Any]]) -> List[Mapping[str, Any]]:
    usable = []
    for block in table_conditions:
        for row in block.get("rows") or []:
            if row.get("usable_for_comparison") and not row.get("comparison_withheld"):
                usable.append(row)
    return usable


@lru_cache(maxsize=1)
def build_computational_comparison_table() -> Dict[str, Any]:
    conditions = [_condition_block(condition) for condition in COMPARISON_CONDITIONS]
    usable = _usable_rows(conditions)
    withheld = [
        row
        for block in conditions
        for row in block.get("rows") or []
        if row.get("comparison_withheld")
    ]
    payload = {
        "schema": SCHEMA,
        **HONESTY_LOCKS,
        "conditions": conditions,
        "consistency": consistency_block(),
        "paper_benchmarks": paper_benchmark_block(),
        "open_tests": list(KNOWN_OPEN_TESTS),
        "ranking": None,
        "usable_comparison_count": len(usable),
        "withheld_comparison_count": len(withheld),
        "note": (
            "This table compares model engines on a fixed condition set. "
            "It is not a posterior and does not change claim tiers. "
            "When solver-switch stability withholds a branch-dependent result, "
            "that value stays visible and is not scored or ranked."
        ),
    }
    return to_json_safe(payload)


def clear_comparison_table_cache() -> None:
    build_computational_comparison_table.cache_clear()
