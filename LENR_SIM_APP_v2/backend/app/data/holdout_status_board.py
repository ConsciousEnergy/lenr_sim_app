"""Reviewer status board for the frozen 19-row literature holdout split.

Each ``literature_baselines.v1.json`` row is shown with its frozen partition
(train / holdout / excluded) and typed null-residual status. The board is a
read-only model-check surface: it does not invent ``sigma_Q``, does not treat
seed-scale watts as measurements, does not re-salt the split, and does not
reuse train labs as validation.

``insufficient_holdout_data`` is not a null result about nature and not a
positive LENR result. ``lenr_proved`` stays false; EQ-OPEN-* stay OPEN.
"""

from __future__ import annotations

from typing import Any, Dict, List

from app.campaign.avenue_catalog import OPEN_IDS
from app.data.dataset_io import literature_records
from app.data.holdout_split import (
    SCHEMA as SPLIT_SCHEMA,
    _source_records,
    assert_no_fit_validation_reuse,
    frozen_assignments,
    holdout_null_residual_report,
    holdout_split_manifest,
    null_residual,
    partition_ids,
)

BOARD_SCHEMA = "lenr-holdout-status-board-v1"
LIVE_ENDPOINT = "GET /api/analytics/holdout-status-board"
TYPED_RESIDUAL_STATUSES = (
    "not_measured",
    "seed_scale_q_not_a_measurement",
    "missing_sigma_q",
    "computed",
)
HONESTY = (
    "The frozen holdout currently has 0 computable residuals, so the verdict "
    "is insufficient_holdout_data. That status is not a null result about "
    "nature and not a positive LENR result. Seed-scale watts are not "
    "measurements. Missing sigma_Q is not filled from instrument floors. "
    "Train labs are not reused as validation. A later computable holdout "
    "residual would still be a model check on a frozen split. lenr_proved "
    "stays false; EQ-OPEN-* stay OPEN; claim tiers are unchanged."
)


def _row_board_entry(
    record: Dict[str, Any],
    assignment: Dict[str, Any],
    *,
    q_null_w: float,
    holdout_ids: set[str],
) -> Dict[str, Any]:
    residual = null_residual(record, q_null_w=q_null_w)
    literature_id = str(record["literature_id"])
    partition = str(assignment["partition"])
    status = str(residual["status"])
    if status not in TYPED_RESIDUAL_STATUSES:
        raise ValueError(f"{literature_id}: unexpected residual status {status!r}")
    used_in_holdout_verdict = literature_id in holdout_ids and status == "computed"
    return {
        "literature_id": literature_id,
        "name": record.get("name"),
        "lab_id": assignment.get("lab_id"),
        "experiment_id": assignment.get("experiment_id"),
        "partition": partition,
        "excluded_by": assignment.get("excluded_by"),
        "residual_status": status,
        "q_obs_w": residual["q_obs_w"],
        "q_source": residual["q_source"],
        "q_is_seed_scale": residual["q_is_seed_scale"],
        "sigma_q_w": residual["sigma_q_w"],
        "z": residual["z"] if used_in_holdout_verdict else None,
        "used_in_holdout_verdict": used_in_holdout_verdict,
    }


def holdout_status_board() -> Dict[str, Any]:
    """Return the 19-row train/holdout/excluded + typed residual board."""
    manifest = holdout_split_manifest()
    assignments = frozen_assignments()
    live_records = literature_records()
    if len(live_records) != 19:
        raise ValueError(
            f"literature_baselines.v1.json must keep 19 rows; got {len(live_records)}"
        )
    frozen_records = _source_records(manifest)
    records = []
    for live in live_records:
        literature_id = str(live["literature_id"])
        merged = dict(frozen_records[literature_id])
        merged["name"] = live.get("name")
        records.append(merged)

    train_ids = partition_ids("train")
    holdout_ids = partition_ids("holdout")
    excluded_ids = partition_ids("excluded")
    assert_no_fit_validation_reuse(train_ids, holdout_ids)

    report = holdout_null_residual_report(fit_ids=train_ids)
    holdout_id_set = set(holdout_ids)
    q_null_w = float(manifest["null_model"]["q_excess_null_w"])
    rows: List[Dict[str, Any]] = []
    for record in records:
        literature_id = str(record["literature_id"])
        assignment = assignments[literature_id]
        rows.append(
            _row_board_entry(
                dict(record),
                assignment,
                q_null_w=q_null_w,
                holdout_ids=holdout_id_set,
            )
        )

    return {
        "schema": BOARD_SCHEMA,
        "split_schema": SPLIT_SCHEMA,
        "source_dataset": manifest["source_dataset"],
        "split_dataset": "holdout_split.v1.json",
        "frozen_at": manifest.get("frozen_at"),
        "assignments_sha256": manifest["assignments_sha256"],
        "n_rows": len(rows),
        "n_train": len(train_ids),
        "n_holdout": len(holdout_ids),
        "n_excluded": len(excluded_ids),
        "n_computable_holdout": report["n_computable"],
        "n_holdout_studies": report["n_holdout_studies"],
        "holdout_study_ids": report["holdout_study_ids"],
        "min_computable_holdout_rows": report["min_computable_holdout_rows"],
        "verdict": report["verdict"],
        "holdout_ids": holdout_ids,
        "train_ids": train_ids,
        "excluded_ids": excluded_ids,
        "rows": rows,
        "is_experimental_proof": False,
        "lenr_proved": False,
        "closes_eq_open": False,
        "eq_open_status": {oid: "OPEN" for oid in OPEN_IDS},
        "honesty": HONESTY,
        "live_endpoint": LIVE_ENDPOINT,
    }


__all__ = [
    "BOARD_SCHEMA",
    "HONESTY",
    "LIVE_ENDPOINT",
    "TYPED_RESIDUAL_STATUSES",
    "holdout_status_board",
]
