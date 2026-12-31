"""Read-only before-fix snapshot for the v0.4.4-beta finalization.

Run from LENR_SIM_APP_v2/backend with PYTHONPATH=. and LENR_ENVIRONMENT=test:
    python ../docs/v0.4.4-beta/baseline-2026-12-28/before_fix_snapshot.py OUT.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, Iterable

from app.api.routes import unified_simulation
from app.data.dataset_io import curated_literature_corpus_records, datasets_root, testable_predictions
from app.data.holdout_split import holdout_null_residual_report
from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR, MILES_HEAT_HELIUM_RATE
from app.physics_engine.scientific_guardrails import build_falsification_conditions
from app.services.runtime_manifest import runtime_provenance_block
from tests.test_v044_acceptance.support import CONTRACT, REPO_ROOT, reference_request

COMPARISON_CONDITIONS = {
    "pd_d_ambient": ("palladium", "deuterium", 300.0, 0.9),
    "pd_d_warm": ("palladium", "deuterium", 380.0, 0.9),
    "ni_h": ("nickel", "hydrogen", 300.0, 0.9),
    "unloaded_control": ("palladium", "deuterium", 300.0, 0.0),
    "copper_control": ("copper", "hydrogen", 300.0, 0.9),
}


def _run(payload: Dict[str, Any]):
    response, model = unified_simulation._compute_unified_simulation(
        unified_simulation.SimulationRequest(**payload)
    )
    return response.model_dump(mode="json"), model


def _rate(block: Dict[str, Any]) -> Dict[str, Any]:
    provenance = block.get("provenance") or {}
    return {
        "rate_per_m3_s": block.get("rate_per_m3_s"),
        "log10_rate_per_m3_s": provenance.get("log10_rate_per_m3_s"),
        "rate_status": block.get("rate_status"),
        "rate_value_status": provenance.get("rate_value_status"),
        "enhancement": provenance.get("enhancement"),
        "screening_shift_eV": provenance.get("screening_shift_eV"),
    }


def _summary(body: Dict[str, Any]) -> Dict[str, Any]:
    engine = body.get("reaction_rate_engine") or {}
    questions = body.get("open_questions") or {}
    margins = (body.get("analytics_transparency") or {}).get("success_odds_margins") or {}
    return {
        "enhancement_total": body["enhancement"]["total"],
        "observables": body["observables"],
        "observable_rate_model_id": ((body.get("observables_provenance") or {}).get("reaction_rate") or {}).get("model_id"),
        "engine_rate": _rate(engine.get("rate") or {}),
        "bare_reference": _rate(engine.get("bare_reference") or {}),
        "reaction_id": body["reaction_spec"].get("reaction_id"),
        "rate_status": body["reaction_spec"].get("rate_status"),
        "host_material_used": body["reaction_spec"].get("host_material"),
        "host_densities": body["reaction_spec"].get("densities"),
        "detector_ul_log10": (questions.get("q_radiation") or {}).get("detector_ul_log10"),
        "determination_status": (questions.get("determination") or {}).get("status"),
        "occurrence_anchored": (questions.get("occurrence") or {}).get("anchored"),
        "margins_occurrence_anchored": (margins.get("oracle_separation") or {}).get("occurrence_anchored"),
        "discrimination_score": margins.get("discrimination_score"),
        "confidence": body["confidence"],
    }


def reference_cases() -> Dict[str, Any]:
    out = {}
    original = unified_simulation._compose_rate_block

    def fail(*_args, **_kwargs):
        raise RuntimeError("forced engine failure")

    for name, case in CONTRACT["reference_cases"].items():
        payload = reference_request(name)
        unified_simulation._compose_rate_block = fail if case.get("fault") else original
        try:
            body, _ = _run(payload)
        finally:
            unified_simulation._compose_rate_block = original
        out[name] = {"requested": payload, "fault": case.get("fault"), **_summary(body)}
    return out


def comparison_conditions() -> Dict[str, Any]:
    out = {}
    for name, (host, reactant, temperature, loading) in COMPARISON_CONDITIONS.items():
        payload = reference_request(
            "pd_d",
            material={"host_material": host, "reactant": reactant},
            environmental={"temperature": temperature, "pressure": 101325.0},
            lattice={"loading_ratio": loading},
        )
        legacy, _ = _run(payload)
        piped, model = _run({**payload, "use_theory_pipeline": True})
        result = getattr(model, "last_pipeline_result", None) or model._last_pipeline_result
        selected = {group["selected_theory"] for group in result.applied_groups}
        out[name] = {
            "requested": payload,
            "legacy": _summary(legacy),
            "pipeline": _summary(piped),
            "pipeline_watts": {
                c.theory_id: c.energy_output_watts
                for c in result.contributions
                if c.theory_id in selected and c.energy_output_watts
            },
            "modules_at_cap": sorted(
                c.theory_id for c in result.contributions
                if c.is_applicable and c.enhancement_factor >= MAX_ENHANCEMENT_FACTOR * (1 - 1e-9)
            ),
            "selected_theories": sorted(selected),
        }
    return out


def _numeric_fields(value: Any) -> Iterable[str]:
    for key, item in value.items():
        if isinstance(item, dict):
            yield from (f"{key}.{sub}" for sub in _numeric_fields(item))
        elif isinstance(item, (int, float)) and not isinstance(item, bool):
            yield key


def _citation_keys() -> set:
    keys = set()
    for path in (REPO_ROOT / "formalization/ir/equations").glob("*.yaml"):
        match = re.search(r"^citation_keys:\s*\n((?:\s*-.*\n)+)", path.read_text(encoding="utf-8"), re.M)
        if match:
            keys.update(line.strip()[1:].strip().strip("\"'") for line in match.group(1).splitlines())

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            for key, item in node.items():
                if key.endswith("citation_key") and isinstance(item, str):
                    keys.add(item)
                elif key.endswith("citation_keys") and isinstance(item, list):
                    keys.update(k for k in item if isinstance(k, str))
                walk(item)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    for path in datasets_root().glob("*.json"):
        walk(json.loads(path.read_text(encoding="utf-8")))
    return {k for k in keys if "assumption" not in k}


def data_baseline() -> Dict[str, Any]:
    rows = curated_literature_corpus_records()
    fields = [f for row in rows for f in _numeric_fields(row)]
    keys = _citation_keys()
    bibliography = (REPO_ROOT / "docs/A_Unified_Theoretical_Framework_for_LENR.md").read_text(encoding="utf-8")
    bibliography += (REPO_ROOT / "LENR_SIM_APP_v2/frontend/src/pages/theory-paper/ReferencesSection.jsx").read_text(encoding="utf-8")
    resolved = sorted(k for k in keys if k.lower() in bibliography.lower())
    holdout = holdout_null_residual_report()
    packs = {}
    for manifest in sorted((datasets_root() / "reviewer_packs").glob("*/manifest.json")):
        data = json.loads(manifest.read_text(encoding="utf-8"))
        packs[manifest.parent.name] = {"git_sha": data.get("git_sha"), "n_experiments": data.get("n_experiments")}
    return {
        "curated_rows": len(rows),
        "numeric_fields": len(fields),
        "fields_with_field_provenance": sum(len(row.get("field_provenance") or {}) for row in rows),
        "rows_with_import_source": sum("import_source" in row for row in rows),
        "rows_with_moe_provenance": sum(bool(row.get("moe_provenance")) for row in rows),
        "rows_with_doi": sum(bool(row.get("doi")) for row in rows),
        "rows_with_source_url": sum(bool(row.get("source_url")) for row in rows),
        "citation_keys": {"used": len(keys), "resolved": len(resolved),
                          "unresolved": sorted(keys - set(resolved)),
                          "method": "case-insensitive substring of the paper and ReferencesSection.jsx"},
        "reviewer_packs": packs,
        "holdout": {k: holdout[k] for k in ("n_computable", "min_computable_holdout_rows", "verdict", "assignments_sha256")},
    }


def experiment_baseline() -> Dict[str, Any]:
    _, model = _run(reference_request("pd_d", use_theory_pipeline=True))
    result = getattr(model, "last_pipeline_result", None) or model._last_pipeline_result
    generic = build_falsification_conditions("__none__")
    rows = result.to_dict()["per_theory"]
    specific = sorted(
        row["theory_id"] for row in rows
        if row["falsifiers"] or (row["falsification_conditions"] and row["falsification_conditions"] != generic)
    )
    predictions = {p["id"]: p for p in testable_predictions()["predictions"]}
    return {
        "theory_modules": len(rows),
        "modules_with_specific_falsifier": len(specific),
        "modules_with_structured_falsifier": sum(bool(row["falsifiers"]) for row in rows),
        "modules_without_specific_falsifier": sorted(c.theory_id for c in result.contributions if c.theory_id not in specific),
        "prediction_arithmetic": {
            "PRED-03": {"stated": predictions["PRED-03"]["observable"], "branch": 1e-11,
                        "recomputed_per_s_per_W": 1e-11 * MILES_HEAT_HELIUM_RATE},
            "PRED-04": {"stated": predictions["PRED-04"]["observable"],
                        "document_stated": "< 0.26 atoms/s at 1 W (docs/TESTABLE_PREDICTIONS.md)", "branch": 1e-9,
                        "recomputed_per_s_per_W": 1e-9 * MILES_HEAT_HELIUM_RATE},
        },
        "coverage_matrix_present": (datasets_root() / "experiment_coverage.v1.json").is_file(),
    }


def main(out_path: str) -> None:
    snapshot = {
        "schema": "lenr-v044-before-fix-snapshot-v1",
        "source_rev": CONTRACT["source_rev"],
        "runtime": runtime_provenance_block(),
        "reference_cases": reference_cases(),
        "comparison_conditions": comparison_conditions(),
        "data": data_baseline(),
        "experiments": experiment_baseline(),
        "lenr_proved": False,
    }
    Path(out_path).write_text(json.dumps(snapshot, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
