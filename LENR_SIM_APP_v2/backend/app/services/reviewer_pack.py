"""Export and import persisted experiments and theory_runs as a reviewer pack.

Model outputs only. Does not prove LENR or close EQ-OPEN-*.
"""

from __future__ import annotations

import json
import subprocess
import uuid
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database_models import Experiment, TheoryRun
from app.services.analytics_service import classify_source_class
from app.services.simulation_persistence import DISCLAIMER

PACK_SCHEMA = "lenr-reviewer-pack-v1"


def _repo_root() -> Path:
    """Walk up from this file to the git/docs root, or /app in the backend image."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "formalization" / "predictions" / "campaign_invariants.json").is_file():
            return parent
        if (parent / ".git").exists() and (parent / "LENR_SIM_APP_v2").is_dir():
            return parent
    # Docker image: /app/app/services/this.py → /app (datasets live at /app/datasets).
    return Path("/app") if Path("/app/datasets").is_dir() else here.parents[min(2, len(here.parents) - 1)]


INVARIANTS_PATH = (
    _repo_root() / "formalization" / "predictions" / "campaign_invariants.json"
)


def _git_sha() -> Optional[str]:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=_repo_root(),
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip() or None
    except Exception:
        return None


def _load_invariants() -> Dict[str, Any]:
    if not INVARIANTS_PATH.is_file():
        return {"schema": "lenr-campaign-predictions-v1", "lenr_proved": False}
    with INVARIANTS_PATH.open(encoding="utf-8") as handle:
        return json.load(handle)


def _claim_tiers(experiments: List[Experiment], runs: List[TheoryRun]) -> Dict[str, int]:
    counts: Counter[str] = Counter()
    for run in runs:
        for rec in (run.theory_scores or {}).values():
            if isinstance(rec, dict) and rec.get("claim_tier"):
                counts[str(rec["claim_tier"])] += 1
    for exp in experiments:
        results = exp.results_json or {}
        scores = results.get("pipeline_scores") or {}
        if isinstance(scores, dict):
            for rec in scores.values():
                if isinstance(rec, dict) and rec.get("claim_tier"):
                    counts[str(rec["claim_tier"])] += 1
    return dict(counts)


def build_manifest(
    experiments: List[Experiment],
    runs: List[TheoryRun],
    *,
    preset: Optional[str] = None,
) -> Dict[str, Any]:
    source_counts: Counter[str] = Counter()
    for exp in experiments:
        source_counts[
            classify_source_class(is_baseline=bool(exp.is_baseline), source=exp.source)
        ] += 1
    invariants = _load_invariants()
    return {
        "schema": PACK_SCHEMA,
        "disclaimer": DISCLAIMER,
        "lenr_proved": False,
        "empirical_claim_tiers_raised": False,
        "git_sha": _git_sha(),
        "preset": preset,
        "n_experiments": len(experiments),
        "n_theory_runs": len(runs),
        "claim_tier_histogram": _claim_tiers(experiments, runs),
        "source_class_counts": dict(source_counts),
        "open_ids": [
            "EQ-OPEN-MEV-01",
            "EQ-OPEN-RAD-01",
            "EQ-OPEN-RATE-01",
            "EQ-OPEN-EC-01",
            "EQ-OPEN-YIELD-01",
        ],
        "campaign_invariants": invariants,
        "score_formula": "five_factor_gm_x_claim_tier",
        "skip_sensitivity_note": (
            "Persisted parameter_sensitivity is 0.5 unless live scores are computed."
        ),
    }


async def collect_pack_rows(
    session: AsyncSession,
) -> tuple[List[Experiment], List[TheoryRun]]:
    experiments = list((await session.execute(select(Experiment))).scalars().all())
    runs = list((await session.execute(select(TheoryRun))).scalars().all())
    return experiments, runs


def write_pack(
    out_dir: Path,
    experiments: List[Experiment],
    runs: List[TheoryRun],
    *,
    preset: Optional[str] = None,
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = build_manifest(experiments, runs, preset=preset)
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    with (out_dir / "experiments.jsonl").open("w", encoding="utf-8") as handle:
        for exp in experiments:
            row = exp.to_dict()
            row["sourceClass"] = classify_source_class(
                is_baseline=bool(exp.is_baseline), source=exp.source
            )
            handle.write(json.dumps(row) + "\n")
    with (out_dir / "theory_runs.jsonl").open("w", encoding="utf-8") as handle:
        for run in runs:
            handle.write(json.dumps(run.to_dict()) + "\n")
    return out_dir / "manifest.json"


class PackImportError(ValueError):
    """Raised when a reviewer pack is missing, malformed, or claims proof."""


def _read_jsonl(path: Path) -> List[Dict[str, Any]]:
    if not path.is_file():
        return []
    rows: List[Dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if not text:
            continue
        payload = json.loads(text)
        if isinstance(payload, dict):
            rows.append(payload)
    return rows


def read_pack(pack_dir: Path) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Load manifest + JSONL from a reviewer-pack directory."""
    pack_dir = Path(pack_dir)
    manifest_path = pack_dir / "manifest.json"
    if not manifest_path.is_file():
        raise PackImportError(f"missing manifest.json in {pack_dir}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict):
        raise PackImportError("manifest.json must be a JSON object")
    if manifest.get("schema") != PACK_SCHEMA:
        raise PackImportError(
            f"unsupported pack schema {manifest.get('schema')!r}; expected {PACK_SCHEMA}"
        )
    if manifest.get("lenr_proved") is True:
        raise PackImportError("refusing pack with lenr_proved=true")
    experiments = _read_jsonl(pack_dir / "experiments.jsonl")
    runs = _read_jsonl(pack_dir / "theory_runs.jsonl")
    return manifest, experiments, runs


def _parse_dt(value: Any) -> Optional[datetime]:
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value
    text = str(value).replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        return None


def _stamp_model_output(parameters: Dict[str, Any], results: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    params = dict(parameters or {})
    params["imported_from_pack"] = True
    payload = dict(results or {})
    payload["is_model_output"] = True
    payload["lenr_proved"] = False
    return params, payload


def _experiment_fields(row: Dict[str, Any]) -> Dict[str, Any]:
    from app.services.literature_moe_persistence import (
        literature_moe_columns_from_record,
        merge_bayesian_into_results,
    )

    parameters, results = _stamp_model_output(
        row.get("parameters") if isinstance(row.get("parameters"), dict) else {},
        row.get("results") if isinstance(row.get("results"), dict) else {},
    )
    overlay = row.get("literature_overlay")
    if not isinstance(overlay, dict):
        overlay = results.get("literature_overlay") if isinstance(results.get("literature_overlay"), dict) else None
    if isinstance(overlay, dict):
        results["literature_overlay"] = dict(overlay)
        if overlay.get("pairing_record") is not None:
            parameters.setdefault("pairing_record", overlay.get("pairing_record"))
            results.setdefault("pairing_record", overlay.get("pairing_record"))
        # Overlay calorimetry stays beside the simulation prediction.
        moe_source = {**row, "parameters": parameters, "results": results}
        for key in (
            "sigma_Q_W",
            "moe_provenance",
            "moe_citation_keys",
            "moe_notes",
            "moe_sigma_q_pairing_verified",
            "s_heat",
            "pairing_record",
        ):
            if overlay.get(key) is not None and moe_source.get(key) is None:
                moe_source[key] = overlay.get(key)
        row = {**row, **{k: moe_source[k] for k in moe_source if k not in {"parameters", "results"}}}
    moe_record = {
        **row,
        "parameters": parameters,
        "results": results,
    }
    if isinstance(overlay, dict) and overlay.get("excess_heat_watts") is not None:
        # Score literature Q against sigma without rewriting the simulation watt.
        moe_record["excess_heat_watts"] = overlay.get("excess_heat_watts")
    moe_columns = literature_moe_columns_from_record(moe_record)
    results = merge_bayesian_into_results(results, moe_columns)
    # Pack imports are model outputs — never discovery of LENR.
    results["lenr_proved"] = False
    moe_columns = dict(moe_columns)
    moe_columns["discovery_grade_eligible"] = False
    if isinstance(moe_columns.get("bayesian_summary"), dict):
        from app.physics_engine.discovery_grade_gap import (
            attach_discovery_grade_envelopes,
        )

        summary = dict(moe_columns["bayesian_summary"])
        summary["discovery_grade_eligible"] = False
        summary["lenr_proved"] = False
        # Recompute gap after forcing non-discovery on pack cells.
        summary = attach_discovery_grade_envelopes(summary)
        moe_columns["bayesian_summary"] = summary
        moe_columns["discovery_grade_gap"] = summary.get("discovery_grade_gap")
        moe_columns["honest_closure"] = summary.get("honest_closure")
        results["bayesian_summary"] = summary
        results["discovery_grade_eligible"] = False
        results["discovery_grade_gap"] = summary.get("discovery_grade_gap")
        results["honest_closure"] = summary.get("honest_closure")

    fields: Dict[str, Any] = {
        "name": row.get("name") or "Imported pack row",
        "description": row.get("description"),
        "experiment_type": row.get("type") or row.get("experiment_type") or "unified_theory",
        "status": row.get("status") or "completed",
        "session_id": row.get("session_id"),
        "is_baseline": bool(row.get("is_baseline")),
        "source": row.get("source"),
        "source_url": row.get("source_url"),
        "material": row.get("material") or "palladium",
        "temperature_k": (
            None if row.get("temperature_k") is None else float(row.get("temperature_k"))
        ),
        "pressure_bar": (
            None if row.get("pressure_bar") is None else float(row.get("pressure_bar"))
        ),
        "loading_ratio": row.get("loading_ratio"),
        "defect_density": row.get("defect_density"),
        "driving_frequency_khz": row.get("driving_frequency_khz"),
        "parameters_json": parameters,
        "enhancement_factor": row.get("enhancement_factor"),
        "fusion_rate": row.get("fusion_rate"),
        "energy_output_kev": row.get("energy_output_kev"),
        "excess_heat_watts": row.get("excess_heat_watts"),
        "duration_seconds": row.get("duration_seconds"),
        "results_json": results,
        "literature_id": moe_columns.get("literature_id") or row.get("literature_id"),
        "claim_tag": moe_columns.get("claim_tag") or row.get("claim_tag"),
        "citation_key": moe_columns.get("citation_key") or row.get("citation_key"),
        "doi": moe_columns.get("doi") or row.get("doi"),
        "open_question_ids": moe_columns.get("open_question_ids"),
        "sigma_q_w": moe_columns.get("sigma_q_w"),
        "sigma_q_statistical_w": moe_columns.get("sigma_q_statistical_w"),
        "sigma_q_systematic_w": moe_columns.get("sigma_q_systematic_w"),
        "sigma_q_instrument_floor_w": moe_columns.get(
            "sigma_q_instrument_floor_w"
        ),
        "sigma_q_relative_fraction": moe_columns.get(
            "sigma_q_relative_fraction"
        ),
        "moe_provenance": moe_columns.get("moe_provenance"),
        "moe_citation_keys": moe_columns.get("moe_citation_keys"),
        "moe_notes": moe_columns.get("moe_notes"),
        "moe_sigma_q_pairing_verified": moe_columns.get(
            "moe_sigma_q_pairing_verified"
        ),
        "s_heat": moe_columns.get("s_heat"),
        "discovery_grade_eligible": False,
        "bayesian_summary": moe_columns.get("bayesian_summary"),
    }
    created_at = _parse_dt(row.get("created_at"))
    updated_at = _parse_dt(row.get("updated_at"))
    if created_at is not None:
        fields["created_at"] = created_at
    if updated_at is not None:
        fields["updated_at"] = updated_at
    return fields


def _theory_run_fields(row: Dict[str, Any]) -> Dict[str, Any]:
    fields: Dict[str, Any] = {
        "session_id": row.get("session_id"),
        "temperature_k": (
            None if row.get("temperature_k") is None else float(row.get("temperature_k"))
        ),
        "loading_ratio": float(row.get("loading_ratio") or 0.9),
        "pressure_pa": (
            None if row.get("pressure_pa") is None else float(row.get("pressure_pa"))
        ),
        "electron_density": float(row.get("electron_density") or 6.8e28),
        "conditions": row.get("conditions") if isinstance(row.get("conditions"), dict) else {},
        "enabled_theories": row.get("enabled_theories") if isinstance(row.get("enabled_theories"), list) else [],
        "theory_scores": row.get("theory_scores") if isinstance(row.get("theory_scores"), dict) else {},
        "combined_enhancement": (
            None if row.get("combined_enhancement") is None else float(row.get("combined_enhancement"))
        ),
        "total_energy_watts": (
            None if row.get("total_energy_watts") is None else float(row.get("total_energy_watts"))
        ),
        "top_theory_id": row.get("top_theory_id"),
        "top_theory_score": (
            None if row.get("top_theory_score") is None else float(row.get("top_theory_score"))
        ),
        "validation_summary": row.get("validation_summary") if isinstance(row.get("validation_summary"), dict) else {},
    }
    created_at = _parse_dt(row.get("created_at"))
    if created_at is not None:
        fields["created_at"] = created_at
    return fields


async def _upsert(session: AsyncSession, model, row_id: str, fields: Dict[str, Any]) -> str:
    existing = await session.get(model, row_id)
    if existing is None:
        session.add(model(id=row_id, **fields))
        return "inserted"
    for key, value in fields.items():
        setattr(existing, key, value)
    return "updated"


async def import_pack_rows(
    session: AsyncSession,
    pack_dir: Path,
) -> Dict[str, Any]:
    """Upsert pack JSONL into SQL. Idempotent on row id. Does not prove LENR."""
    manifest, experiments, runs = read_pack(pack_dir)
    inserted = 0
    updated = 0
    for row in experiments:
        row_id = str(row.get("id") or uuid.uuid4())
        action = await _upsert(session, Experiment, row_id, _experiment_fields(row))
        if action == "inserted":
            inserted += 1
        else:
            updated += 1
    run_inserted = 0
    run_updated = 0
    for row in runs:
        row_id = str(row.get("id") or uuid.uuid4())
        action = await _upsert(session, TheoryRun, row_id, _theory_run_fields(row))
        if action == "inserted":
            run_inserted += 1
        else:
            run_updated += 1
    await session.commit()
    return {
        "schema": PACK_SCHEMA,
        "lenr_proved": False,
        "pack": str(Path(pack_dir)),
        "n_experiments": len(experiments),
        "n_theory_runs": len(runs),
        "experiments_inserted": inserted,
        "experiments_updated": updated,
        "theory_runs_inserted": run_inserted,
        "theory_runs_updated": run_updated,
        "preset": manifest.get("preset"),
        "disclaimer": DISCLAIMER,
    }
