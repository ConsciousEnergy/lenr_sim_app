"""Phase 5 predictions, falsifiers, coverage matrix, and thresholds."""
from __future__ import annotations

from app.data.citation_registry import registry_keys
from app.data.dataset_io import experiment_coverage, open_question_register, testable_predictions
from app.physics_engine.experiment_coverage import build_experiment_coverage
from app.physics_engine.prediction_arithmetic import (
    derived_rate_per_s_per_w,
    prediction_register_links_agree,
    recompute_prediction_rates,
)
from app.physics_engine.theory_falsifiers import REGISTERED_THEORY_IDS, falsifiers_for
from app.physics_engine.threshold_assessment import (
    residual_margin,
    scenario_range_assessment,
    tritium_atoms_per_bq,
)


def test_prediction_rates_recompute_from_stated_branches() -> None:
    preds = testable_predictions()["predictions"]
    rates = recompute_prediction_rates(preds)
    assert rates["PRED-03"] == derived_rate_per_s_per_w(branch=1e-11)
    assert rates["PRED-04"] == derived_rate_per_s_per_w(branch=1e-9)
    assert abs(rates["PRED-03"] - 2.63) < 1e-9
    assert abs(rates["PRED-04"] - 263.0) < 1e-9
    pred01 = next(row for row in preds if row["id"] == "PRED-01")
    assert "24" in pred01["observable"]
    assert "kasagi2026" not in pred01["citation_keys"]
    pred05 = next(row for row in preds if row["id"] == "PRED-05")
    assert "m3" in pred05["observable"] or "/m3" in pred05["observable"]


def test_prediction_register_links_agree_both_directions() -> None:
    prediction_register_links_agree(
        testable_predictions()["predictions"],
        open_question_register()["questions"],
    )
    questions = {row["id"]: row for row in open_question_register()["questions"]}
    assert questions["EQ-OPEN-MEV-01"]["status"] == "OPEN"
    assert questions["EQ-OPEN-RAD-01"]["status"] == "OPEN"
    assert questions["EQ-OPEN-RATE-01"]["status"] == "OPEN"
    assert questions["EQ-OPEN-EC-01"]["status"] == "OPEN"
    assert questions["EQ-OPEN-YIELD-01"]["status"] == "OPEN"


def test_every_registered_theory_has_a_falsifier_or_explicit_none() -> None:
    assert len(REGISTERED_THEORY_IDS) == 30
    for theory_id in REGISTERED_THEORY_IDS:
        rows = falsifiers_for(theory_id)
        assert rows, theory_id
        row = rows[0]
        for field in (
            "required_condition",
            "prediction",
            "contradicting_observation",
            "observable",
            "method",
            "coverage_row_id",
        ):
            assert row.get(field), f"{theory_id} missing {field}"


def test_coverage_completeness_and_honesty_locks() -> None:
    payload = build_experiment_coverage()
    assert payload["lenr_proved"] is False
    assert payload["closes_eq_open"] is False
    assert payload["k"] == 3
    assert payload["discovery_bar_sigma"] == 5
    report = payload["completeness"]
    assert report["complete"] is True, report
    known = registry_keys()
    for row in payload["rows"]:
        assert row["closes_eq_open"] is False
        assert row["assessment"]["review_status"] == "recommended_provisional"
        for key in (
            *(row.get("literature_supporting") or []),
            *(row.get("literature_contradicting") or []),
            *(row.get("literature_null") or []),
        ):
            assert key in known
        if row.get("lab_experiment"):
            rec = row["assessment"]["recommendation"]
            assert rec.get("threshold_value") is not None or rec.get("withheld_reason")
        if (row.get("assessment_inputs") or {}).get("kind") == "scenario_range":
            assert row["assessment"]["recommendation"]["threshold_value"] is None
            assert row["assessment"]["recommendation"]["scenario_sweep"]


def test_dataset_loader_reads_coverage_matrix() -> None:
    payload = experiment_coverage()
    assert payload["id"] == "experiment_coverage.v1"
    assert len(payload["rows"]) >= 30


def test_adopted_heat_helium_band_is_recomputed() -> None:
    payload = build_experiment_coverage()
    row = next(item for item in payload["rows"] if item["id"] == "COV-HEHEAT")
    assert row["assessment"]["recommendation"]["threshold_value"] == {"lo": 20.0, "hi": 28.0}
    assert payload["completeness"]["checks"]["numeric_thresholds_recomputable"] is True


def test_radiation_derived_rate_is_recomputed_and_threshold_withheld() -> None:
    payload = build_experiment_coverage()
    row = next(item for item in payload["rows"] if item["id"] == "COV-RAD")
    rec = row["assessment"]["recommendation"]
    assert rec["derived_model_rate_per_s_per_w"] == 2.63
    assert rec["threshold_value"] is None
    assert rec["withheld_reason"]


def test_t01_margin_and_scenario_withhold() -> None:
    cov = 0.5 * 0.08 * 0.06
    margin = residual_margin(u_obs=0.08, u_pred=0.06, covariance=cov, k=3)
    assert margin["state"] == "ok"
    withheld = scenario_range_assessment(prediction_range=[0.5, 1.5])
    assert withheld["state"] == "withheld"
    assert 5.5e8 < tritium_atoms_per_bq() < 5.7e8
