"""Build the laboratory experiment coverage matrix and completeness report."""
from __future__ import annotations

from typing import Any, Dict, List, Set

from app.campaign.avenue_catalog import avenue_definitions
from app.data.citation_registry import registry_keys
from app.data.dataset_io import experiment_coverage, open_question_register, testable_predictions
from app.physics_engine.experiment_coverage_catalog import FAMILIES_6_2, NEXT_LAB_IDS
from app.physics_engine.joint_observation_ledger import hypothesis_design
from app.physics_engine.prediction_arithmetic import (
    prediction_register_links_agree,
    recompute_prediction_rates,
)
from app.physics_engine.theory_falsifiers import REGISTERED_THEORY_IDS, falsifiers_for
from app.physics_engine.threshold_assessment import DISCOVERY_BAR_SIGMA, DEFAULT_K, assess_row

SCHEMA = "experiment-coverage-v1"
COVERED_REQUIRED = (
    "id",
    "model_id",
    "observable",
    "unit",
    "method",
    "expected_outcome",
    "expected_source",
    "falsification_criterion",
    "controls",
    "null_comparison",
    "detectability",
    "literature_supporting",
    "status",
    "status_reason",
)


def _literature_keys(row: Dict[str, Any]) -> List[str]:
    keys: List[str] = []
    for field in (
        "literature_supporting",
        "literature_contradicting",
        "literature_null",
    ):
        keys.extend(str(k) for k in (row.get(field) or []))
    return keys


def _numeric_thresholds_recomputable(rows: List[Dict[str, Any]]) -> bool:
    """Each issued numeric threshold must match its stated inputs."""
    for row in rows:
        rec = (row.get("assessment") or {}).get("recommendation") or {}
        threshold = rec.get("threshold_value")
        inputs = row.get("assessment_inputs") or {}
        kind = inputs.get("kind")
        if kind == "derived_rate":
            rate = float(inputs["events_per_s_per_w"]) * float(inputs["branch"])
            stated = rec.get("derived_model_rate_per_s_per_w")
            if stated is None or abs(float(stated) - rate) > 1e-9 * max(abs(rate), 1.0):
                return False
            continue
        if threshold is None:
            continue
        if kind == "adopted_band":
            expected = {"lo": float(inputs["band_lo"]), "hi": float(inputs["band_hi"])}
            if threshold != expected:
                return False
            continue
        return False
    return True


def completeness_report(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    families = {str(row.get("family")) for row in rows}
    theory_ids: Set[str] = set()
    pred_ids: Set[str] = set()
    eq_ids: Set[str] = set()
    for row in rows:
        theory_ids.update(str(t) for t in (row.get("theory_ids") or []))
        pred_ids.update(str(p) for p in (row.get("pred_ids") or []))
        eq_ids.update(str(e) for e in (row.get("eq_open_ids") or []))
    known = registry_keys()
    missing_keys = sorted(
        {key for row in rows for key in _literature_keys(row) if key not in known}
    )
    covered_incomplete = [
        row["id"]
        for row in rows
        if row.get("status") == "covered"
        and any(row.get(field) in (None, "", []) for field in COVERED_REQUIRED)
    ]
    gap_partial_unnamed = [
        row["id"]
        for row in rows
        if row.get("status") in ("gap", "partial")
        and (not row.get("missing") or not row.get("missing_who"))
    ]
    lab_rows = [row for row in rows if row.get("lab_experiment")]
    assessments_ok = all(
        row.get("assessment")
        and row["assessment"].get("review_status") == "recommended_provisional"
        and (
            row["assessment"].get("recommendation", {}).get("threshold_value") is not None
            or row["assessment"].get("recommendation", {}).get("withheld_reason")
        )
        for row in lab_rows
    )
    preds = [p["id"] for p in testable_predictions()["predictions"]]
    opens = [q["id"] for q in open_question_register()["questions"]]
    checks = {
        "families_and_modules": set(FAMILIES_6_2) <= families
        and set(REGISTERED_THEORY_IDS) <= theory_ids,
        "eq_open_and_pred": set(opens) <= eq_ids and set(preds) <= pred_ids,
        "status_and_covered_fields": all(row.get("status") for row in rows)
        and not covered_incomplete,
        "numeric_thresholds_recomputable": _numeric_thresholds_recomputable(rows),
        "literature_keys_resolve": not missing_keys,
        "literature_search_recorded": all(row.get("literature_search") for row in rows),
        "gap_partial_named": not gap_partial_unnamed,
        "lab_assessments": assessments_ok,
        "recommended_provisional": all(
            (row.get("assessment") or {}).get("review_status") == "recommended_provisional"
            for row in lab_rows
        ),
    }
    return {
        "complete": all(checks.values()),
        "checks": checks,
        "missing_literature_keys": missing_keys,
        "covered_incomplete": covered_incomplete,
        "gap_partial_unnamed": gap_partial_unnamed,
        "n_rows": len(rows),
        "external_signoff_required": False,
        "note": (
            "Completeness means the space of tests is enumerated. "
            "It does not mean the tests have been run or passed."
        ),
    }


def build_experiment_coverage() -> Dict[str, Any]:
    payload = experiment_coverage()
    rows_in = list(payload.get("rows") or [])
    rows: List[Dict[str, Any]] = []
    for raw in rows_in:
        row = dict(raw)
        row["assessment"] = assess_row(row)
        row["closes_eq_open"] = False
        rec = row["assessment"]["recommendation"]
        if rec.get("threshold_value") is not None and row["assessment"].get("state") == "recommended_provisional":
            inputs = row.get("assessment_inputs") or {}
            if inputs.get("kind") == "adopted_band":
                lo = float(inputs["band_lo"])
                hi = float(inputs["band_hi"])
                assert rec["threshold_value"] == {"lo": lo, "hi": hi}
        rows.append(row)
    predictions = testable_predictions()
    questions = open_question_register()["questions"]
    recompute_prediction_rates(predictions["predictions"])
    prediction_register_links_agree(predictions["predictions"], questions)
    avenues = [item["id"] for item in avenue_definitions()]
    return {
        "schema": SCHEMA,
        "kind": "laboratory_experiment_coverage",
        "label": "Recommended, provisional",
        "lenr_proved": False,
        "closes_eq_open": False,
        "eq_open_status": "OPEN",
        "k": DEFAULT_K,
        "discovery_bar_sigma": DISCOVERY_BAR_SIGMA,
        "d4_kasagi_eligibility": "unchanged_pending",
        "d21_threshold_coverage": "pending_follow_review_withhold_scenario_only",
        "d12_screening_panel": "deferred",
        "comparison_table_role": (
            "Computational comparison is context only. A group winner is not the result. "
            "Disagreements stay visible. Unstable solver-switch comparisons stay withheld."
        ),
        "hypothesis_design": hypothesis_design(),
        "next_lab_ids": list(NEXT_LAB_IDS),
        "avenue_ids": avenues,
        "predictions": predictions,
        "falsifiers": {tid: falsifiers_for(tid) for tid in REGISTERED_THEORY_IDS},
        "rows": rows,
        "completeness": completeness_report(rows),
        "record_template": {
            "schema": "lab-protocol-freeze-v1",
            "model_commit": None,
            "inputs": None,
            "observable": None,
            "exclusions": None,
            "uncertainty": None,
            "chosen_thresholds": None,
            "frozen_before_observation": True,
            "note": (
                "Researchers freeze this record before viewing outcomes. "
                "The app does not collect or wait for sign-off."
            ),
        },
        "disclaimer": (
            "Model outputs are not laboratory measurements. "
            "A met lab ask does not close an EQ-OPEN row. "
            "Thresholds are recommended_provisional."
        ),
    }
