"""Review 03 M12 frozen train/holdout split by experiment and lab.

The split is frozen in ``holdout_split.v1.json`` before any fit or residual is
computed. The unit of the split is the lab: every row from one lab lands in
one partition, so correlated publications from one group cannot leak between
fitting and validation. Exclusions are predeclared rules on ``experiment_type``
and drive regime, never chosen after seeing residuals.

Holdout null residuals compare each row against the chemical/thermal null
(H0: no excess power beyond the calorimetric baseline). Consistency with or
departure from that null on holdout rows is a model check only. It is not
experimental proof, does not set ``lenr_proved`` and does not close EQ-OPEN-*.
"""

from __future__ import annotations

import hashlib
from functools import lru_cache
from typing import Any, Dict, Iterable, List, Mapping, Sequence, Set

from app.campaign.avenue_catalog import OPEN_IDS
from app.data.dataset_io import (
    literature_baselines_holdout_source,
    literature_records,
    load_dataset,
)
from app.data.driven_beam_benchmark import is_external_drive_regime, sha256_hex
from app.physics_engine.calorimetry_significance import (
    combine_sigma_q_w,
    moe_fields_from_record,
)

SCHEMA = "lenr-holdout-split-v1"
DATASET_NAME = "holdout_split.v1.json"
PARTITIONS = ("train", "holdout", "excluded")


class FitValidationLeakError(ValueError):
    """Fitting rows (or their labs) overlap the rows used for validation."""


@lru_cache(maxsize=4)
def holdout_split_manifest() -> Dict[str, Any]:
    payload = load_dataset(DATASET_NAME)
    if payload.get("schema") != SCHEMA:
        raise ValueError(f"{DATASET_NAME} must use schema {SCHEMA}")
    return payload


def assignment_payload(manifest: Mapping[str, Any]) -> Dict[str, Any]:
    """Subset of the manifest that the frozen assignment hash covers."""
    return {
        "source_dataset": manifest.get("source_dataset"),
        "split_unit": manifest.get("split_unit"),
        "partition_rule": manifest.get("partition_rule"),
        "exclusion_rules": manifest.get("exclusion_rules"),
        "null_model": manifest.get("null_model"),
        "acceptance": manifest.get("acceptance"),
        "experiments": manifest.get("experiments"),
    }


def verify_assignment_hash(manifest: Mapping[str, Any]) -> str:
    expected = str(manifest.get("assignments_sha256") or "")
    digest = sha256_hex(assignment_payload(manifest))
    if not expected or digest != expected:
        raise ValueError(
            f"{DATASET_NAME} assignments_sha256 mismatch: "
            f"file={expected!r} computed={digest!r}"
        )
    return digest


def lab_hash_fraction(lab_id: str, salt: str) -> float:
    digest = hashlib.sha256(f"{salt}:{lab_id}".encode("utf-8")).hexdigest()
    return int(digest[:8], 16) / float(2**32)


def exclusion_rule_for(
    record: Mapping[str, Any], rules: Sequence[Mapping[str, Any]]
) -> str | None:
    """Return the first predeclared exclusion rule id matching ``record``."""
    experiment_type = record.get("experiment_type")
    for rule in rules:
        if experiment_type in (rule.get("experiment_types") or []):
            return str(rule["rule_id"])
        if rule.get("external_drive_regime") and is_external_drive_regime(record):
            return str(rule["rule_id"])
    return None


SNAPSHOT_NAME = "literature_baselines.holdout_source.v1.json"
SNAPSHOT_SCHEMA = "lenr-holdout-source-snapshot-v1"


def _source_records(manifest: Mapping[str, Any]) -> Dict[str, Dict[str, Any]]:
    """Frozen holdout scoring inputs. Live literature rows must still match by id."""
    if manifest.get("source_dataset") != "literature_baselines.v1.json":
        raise ValueError("holdout split only supports literature_baselines.v1.json")
    snapshot = literature_baselines_holdout_source()
    if snapshot.get("schema") != SNAPSHOT_SCHEMA:
        raise ValueError(f"{SNAPSHOT_NAME} must use schema {SNAPSHOT_SCHEMA}")
    expected = str(manifest.get("source_snapshot_sha256") or "")
    if expected:
        from app.data.dataset_io import datasets_root

        digest = hashlib.sha256((datasets_root() / SNAPSHOT_NAME).read_bytes()).hexdigest()
        if digest != expected:
            raise ValueError(
                f"{SNAPSHOT_NAME} sha256 mismatch: file={expected!r} computed={digest!r}"
            )
    records = snapshot.get("records") or []
    if not isinstance(records, list):
        raise ValueError(f"{SNAPSHOT_NAME} records must be a list")
    frozen = {str(row["literature_id"]): dict(row) for row in records}
    live_ids = {str(row["literature_id"]) for row in literature_records()}
    if live_ids != set(frozen):
        missing = sorted(set(frozen) - live_ids)
        extra = sorted(live_ids - set(frozen))
        raise ValueError(
            f"live literature_baselines ids must match the frozen holdout snapshot: "
            f"missing={missing} extra={extra}"
        )
    return frozen


@lru_cache(maxsize=4)
def frozen_assignments() -> Dict[str, Dict[str, Any]]:
    """Validate the frozen manifest and return literature_id → assignment row.

    Raises when the hash, coverage, exclusion rules, partition rule or
    lab/experiment disjointness disagree with the committed file.
    """
    manifest = holdout_split_manifest()
    verify_assignment_hash(manifest)
    records = _source_records(manifest)
    rule = manifest["partition_rule"]
    salt = str(rule["salt"])
    cutoff = float(rule["holdout_fraction_below"])
    exclusion_rules = list(manifest.get("exclusion_rules") or [])

    rows = list(manifest.get("experiments") or [])
    ids = [str(row["literature_id"]) for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("each literature_id must be assigned exactly once")
    if set(ids) != set(records):
        missing = sorted(set(records) - set(ids))
        extra = sorted(set(ids) - set(records))
        raise ValueError(
            f"holdout split must cover the source dataset exactly: "
            f"missing={missing} extra={extra}"
        )

    out: Dict[str, Dict[str, Any]] = {}
    lab_partitions: Dict[str, Set[str]] = {}
    experiment_partitions: Dict[str, Set[str]] = {}
    for row in rows:
        literature_id = str(row["literature_id"])
        lab_id = str(row["lab_id"])
        experiment_id = str(row["experiment_id"])
        excluded_by = exclusion_rule_for(records[literature_id], exclusion_rules)
        if excluded_by is not None:
            partition = "excluded"
        elif lab_hash_fraction(lab_id, salt) < cutoff:
            partition = "holdout"
        else:
            partition = "train"
        if row.get("partition") != partition:
            raise ValueError(
                f"{literature_id}: frozen partition {row.get('partition')!r} "
                f"disagrees with predeclared rule {partition!r}"
            )
        if row.get("excluded_by") != excluded_by:
            raise ValueError(
                f"{literature_id}: excluded_by {row.get('excluded_by')!r} "
                f"disagrees with predeclared rule {excluded_by!r}"
            )
        if partition != "excluded":
            lab_partitions.setdefault(lab_id, set()).add(partition)
            experiment_partitions.setdefault(experiment_id, set()).add(partition)
        out[literature_id] = dict(row)

    for label, groups in (("lab", lab_partitions), ("experiment", experiment_partitions)):
        split = sorted(key for key, parts in groups.items() if len(parts) > 1)
        if split:
            raise ValueError(f"{label} ids span train and holdout: {split}")
    return out


def partition_ids(partition: str) -> List[str]:
    if partition not in PARTITIONS:
        raise ValueError(f"unknown partition {partition!r}")
    return sorted(
        lid for lid, row in frozen_assignments().items() if row["partition"] == partition
    )


def _labs_of(literature_ids: Iterable[str]) -> Set[str]:
    assignments = frozen_assignments()
    unknown = sorted(set(literature_ids) - set(assignments))
    if unknown:
        raise KeyError(f"literature_ids not in frozen split: {unknown}")
    return {str(assignments[lid]["lab_id"]) for lid in literature_ids}


def assert_fit_rows_allowed(fit_ids: Iterable[str]) -> List[str]:
    """Fitting may use train rows only; holdout or excluded rows are refused."""
    ids = sorted(set(fit_ids))
    _labs_of(ids)
    allowed = set(partition_ids("train"))
    refused = [lid for lid in ids if lid not in allowed]
    if refused:
        raise FitValidationLeakError(
            f"fit rows must come from the train partition; refused={refused}"
        )
    return ids


def assert_no_fit_validation_reuse(
    fit_ids: Iterable[str], validation_ids: Iterable[str]
) -> None:
    """Refuse any validation set sharing a row or a lab with the fitting set."""
    fit = set(fit_ids)
    validation = set(validation_ids)
    shared_rows = sorted(fit & validation)
    if shared_rows:
        raise FitValidationLeakError(f"rows reused for validation: {shared_rows}")
    shared_labs = sorted(_labs_of(fit) & _labs_of(validation))
    if shared_labs:
        raise FitValidationLeakError(f"labs shared by fit and validation: {shared_labs}")


def null_residual(record: Mapping[str, Any], *, q_null_w: float) -> Dict[str, Any]:
    """Signed residual z = (Q_obs − Q_null) / σ_Q against the chemical/thermal null.

    Missing Q, seed-scale Q or missing σ_Q yields a typed status, never a
    fabricated residual.
    """
    fields = moe_fields_from_record(record)
    q_w = fields["excess_power_w"]
    sigma_w = combine_sigma_q_w(
        sigma_q_w=fields["sigma_q_w"],
        sigma_q_statistical_w=fields["sigma_q_statistical_w"],
        sigma_q_systematic_w=fields["sigma_q_systematic_w"],
    )
    base = {
        "literature_id": record.get("literature_id"),
        "q_obs_w": q_w,
        "q_source": fields["q_source"],
        "q_is_seed_scale": fields["q_is_seed_scale"],
        "q_null_w": q_null_w,
        "sigma_q_w": sigma_w,
        "z": None,
    }
    if q_w is None:
        return {**base, "status": "not_measured"}
    if fields["q_is_seed_scale"]:
        return {**base, "status": "seed_scale_q_not_a_measurement"}
    if sigma_w is None:
        return {**base, "status": "missing_sigma_q"}
    return {**base, "status": "computed", "z": (float(q_w) - q_null_w) / sigma_w}


def holdout_null_residual_report(fit_ids: Sequence[str] = ()) -> Dict[str, Any]:
    """Null residuals on the frozen holdout; refuses if ``fit_ids`` leak into it."""
    manifest = holdout_split_manifest()
    holdout = partition_ids("holdout")
    if fit_ids:
        assert_fit_rows_allowed(fit_ids)
        assert_no_fit_validation_reuse(fit_ids, holdout)

    records = _source_records(manifest)
    q_null_w = float(manifest["null_model"]["q_excess_null_w"])
    acceptance = manifest["acceptance"]
    threshold = float(acceptance["abs_z_threshold"])
    min_rows = int(acceptance["min_computable_holdout_rows"])

    residuals = [null_residual(records[lid], q_null_w=q_null_w) for lid in holdout]
    computed = [row for row in residuals if row["status"] == "computed"]
    departures = [row["literature_id"] for row in computed if abs(row["z"]) >= threshold]
    if len(computed) < min_rows:
        verdict = "insufficient_holdout_data"
    elif departures:
        verdict = "null_departure_on_holdout"
    else:
        verdict = "consistent_with_null_on_holdout"

    assignments = frozen_assignments()
    holdout_labs = sorted({str(assignments[lid]["lab_id"]) for lid in holdout})
    return {
        "schema": SCHEMA,
        "null_model_id": manifest["null_model"]["id"],
        "assignments_sha256": manifest["assignments_sha256"],
        "holdout_ids": holdout,
        "fit_ids": sorted(set(fit_ids)),
        "residuals": residuals,
        "n_computable": len(computed),
        "n_holdout_rows": len(holdout),
        "n_holdout_studies": len(holdout_labs),
        "holdout_study_ids": holdout_labs,
        "min_computable_holdout_rows": min_rows,
        "abs_z_threshold": threshold,
        "null_departure_ids": departures,
        "verdict": verdict,
        "is_experimental_proof": False,
        "lenr_proved": False,
        "eq_open_status": {oid: "OPEN" for oid in OPEN_IDS},
        "honesty": (
            "Holdout null residuals are a model check on a frozen split. A "
            "pass or a departure is not experimental proof, does not set "
            "lenr_proved, does not raise claim_tier and does not close EQ-OPEN-*."
        ),
    }


__all__ = [
    "DATASET_NAME",
    "FitValidationLeakError",
    "SCHEMA",
    "SNAPSHOT_NAME",
    "SNAPSHOT_SCHEMA",
    "assert_fit_rows_allowed",
    "assert_no_fit_validation_reuse",
    "assignment_payload",
    "exclusion_rule_for",
    "frozen_assignments",
    "holdout_null_residual_report",
    "holdout_split_manifest",
    "lab_hash_fraction",
    "null_residual",
    "partition_ids",
    "verify_assignment_hash",
]
