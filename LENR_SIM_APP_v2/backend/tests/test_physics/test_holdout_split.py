"""Review 03 M12: frozen train/holdout split by experiment and lab."""

from __future__ import annotations

import copy

import pytest

from app.data.dataset_io import literature_records
from app.data.holdout_split import (
    SCHEMA,
    FitValidationLeakError,
    assert_fit_rows_allowed,
    assert_no_fit_validation_reuse,
    exclusion_rule_for,
    frozen_assignments,
    holdout_null_residual_report,
    holdout_split_manifest,
    lab_hash_fraction,
    null_residual,
    partition_ids,
    verify_assignment_hash,
)


def test_manifest_schema_and_honesty_locks() -> None:
    manifest = holdout_split_manifest()
    assert manifest["schema"] == SCHEMA
    assert manifest["review_finding"] == "Review03-M12"
    assert manifest["split_unit"] == "lab"
    assert manifest["lenr_proved"] is False
    assert manifest["is_experimental_proof"] is False
    assert manifest["null_model"]["q_excess_null_w"] == 0.0


def test_assignment_hash_is_frozen() -> None:
    manifest = holdout_split_manifest()
    assert verify_assignment_hash(manifest) == manifest["assignments_sha256"]


def test_tampered_assignment_fails_hash() -> None:
    manifest = copy.deepcopy(holdout_split_manifest())
    manifest["experiments"][0]["partition"] = "train"
    with pytest.raises(ValueError, match="assignments_sha256 mismatch"):
        verify_assignment_hash(manifest)


def test_split_covers_source_dataset_exactly_once() -> None:
    assignments = frozen_assignments()
    source_ids = {row["literature_id"] for row in literature_records()}
    assert set(assignments) == source_ids
    every = partition_ids("train") + partition_ids("holdout") + partition_ids("excluded")
    assert sorted(every) == sorted(source_ids)


def test_partitions_follow_predeclared_rule() -> None:
    manifest = holdout_split_manifest()
    rule = manifest["partition_rule"]
    records = {row["literature_id"]: row for row in literature_records()}
    for lid, row in frozen_assignments().items():
        excluded_by = exclusion_rule_for(records[lid], manifest["exclusion_rules"])
        if excluded_by:
            assert row["partition"] == "excluded"
            continue
        fraction = lab_hash_fraction(row["lab_id"], rule["salt"])
        expected = "holdout" if fraction < rule["holdout_fraction_below"] else "train"
        assert row["partition"] == expected


def test_no_lab_or_experiment_spans_train_and_holdout() -> None:
    assignments = frozen_assignments()
    for key in ("lab_id", "experiment_id"):
        seen: dict[str, set[str]] = {}
        for row in assignments.values():
            if row["partition"] != "excluded":
                seen.setdefault(row[key], set()).add(row["partition"])
        assert all(len(parts) == 1 for parts in seen.values()), key


def test_correlated_lab_rows_share_a_partition() -> None:
    assignments = frozen_assignments()
    for pair in (
        ("mckubre-sri-p13-p14-1992", "mckubre-high-loading-1998"),
        ("iwamura-cs-pr-2002", "iwamura-sr-mo-2006"),
        ("spawar-cr39-2007", "spawar-dpf-2009"),
    ):
        assert len({assignments[lid]["partition"] for lid in pair}) == 1


def test_predeclared_exclusions() -> None:
    excluded = set(partition_ids("excluded"))
    assert excluded == {
        "chubb-lattice-tunneling-2004",
        "hagelstein-phonon-2010",
        "pyyhtia-cr39-cavitation-2026",
    }
    rules = holdout_split_manifest()["exclusion_rules"]
    external = {"literature_id": "x", "parameters": {"drive_regime": "external_beam"}}
    assert exclusion_rule_for(external, rules) == "external_drive_regime"


def test_both_partitions_non_empty() -> None:
    assert partition_ids("train")
    assert partition_ids("holdout")


def test_fit_on_holdout_row_is_refused() -> None:
    holdout = partition_ids("holdout")
    with pytest.raises(FitValidationLeakError, match="train partition"):
        assert_fit_rows_allowed([holdout[0]])
    with pytest.raises(FitValidationLeakError, match="train partition"):
        assert_fit_rows_allowed([partition_ids("excluded")[0]])


def test_fit_rows_never_reused_as_validation() -> None:
    train = partition_ids("train")
    with pytest.raises(FitValidationLeakError, match="rows reused"):
        assert_no_fit_validation_reuse(train[:2], train[1:3])


def test_shared_lab_between_fit_and_validation_is_refused() -> None:
    with pytest.raises(FitValidationLeakError, match="labs shared"):
        assert_no_fit_validation_reuse(
            ["mckubre-sri-p13-p14-1992"], ["mckubre-high-loading-1998"]
        )


def test_unknown_rows_are_refused() -> None:
    with pytest.raises(KeyError):
        assert_no_fit_validation_reuse(["not-a-row"], partition_ids("holdout"))


def test_report_refuses_leaky_fit() -> None:
    with pytest.raises(FitValidationLeakError):
        holdout_null_residual_report(fit_ids=[partition_ids("holdout")[0]])


def test_null_residual_typed_statuses() -> None:
    assert null_residual({"literature_id": "a"}, q_null_w=0.0)["status"] == "not_measured"
    seed = {"literature_id": "b", "excess_heat_watts": 5.0, "sigma_Q_W": 0.5}
    assert null_residual(seed, q_null_w=0.0)["status"] == "seed_scale_q_not_a_measurement"
    no_sigma = {"literature_id": "c", "measured_excess_power_W": 2.0}
    row = null_residual(no_sigma, q_null_w=0.0)
    assert row["status"] == "missing_sigma_q"
    assert row["z"] is None


def test_null_residual_value() -> None:
    record = {
        "literature_id": "d",
        "measured_excess_power_W": 1.5,
        "sigma_Q_W": 0.5,
        "moe_provenance": "model_assumption",
    }
    row = null_residual(record, q_null_w=0.0)
    assert row["status"] == "computed"
    assert row["z"] == pytest.approx(3.0)


def test_holdout_report_is_not_experimental_proof() -> None:
    report = holdout_null_residual_report(fit_ids=partition_ids("train"))
    assert report["holdout_ids"] == partition_ids("holdout")
    assert report["is_experimental_proof"] is False
    assert report["lenr_proved"] is False
    assert set(report["eq_open_status"].values()) == {"OPEN"}
    assert "not experimental proof" in report["honesty"]
    assert report["verdict"] in {
        "insufficient_holdout_data",
        "null_departure_on_holdout",
        "consistent_with_null_on_holdout",
    }


def test_current_holdout_has_no_fabricated_residuals() -> None:
    report = holdout_null_residual_report()
    assert report["n_computable"] == 0
    assert report["verdict"] == "insufficient_holdout_data"
    assert all(row["z"] is None for row in report["residuals"])
