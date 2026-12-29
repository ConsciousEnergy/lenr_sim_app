"""Field-level provenance, citation registry, pairing, and defect_density units."""

from __future__ import annotations

import ast
import hashlib
from pathlib import Path

import pytest

from app.data.baseline_experiments import get_baseline_experiments
from app.data.citation_registry import (
    citation_registry,
    reference_is_resolvable,
    unresolved_keys,
)
from app.data.dataset_io import (
    curated_literature_corpus_records,
    datasets_root,
    literature_records,
)
from app.data.field_provenance import validate_field_provenance
from app.data.holdout_split import holdout_null_residual_report, holdout_split_manifest
from app.data.literature_heat_comparison import literature_heat_comparison_board
from app.physics_engine.calorimetry_significance import is_sigma_q_pairing_verified

pytestmark = pytest.mark.unit

THEORY_DIR = Path(__file__).resolve().parents[2] / "app" / "physics_engine" / "theories"


def test_curated_rows_carry_study_id_and_classified_numeric_fields() -> None:
    rows = curated_literature_corpus_records()
    assert len(rows) == 26
    for row in rows:
        assert row.get("study_id")
        assert row.get("import_source")
        validate_field_provenance(row)


def test_defect_density_catalog_fractions_are_unusable_and_not_seeded() -> None:
    flagged = [
        row
        for row in literature_records()
        if row.get("defect_density") in (0.05, 0.08)
    ]
    assert flagged
    for row in flagged:
        entry = row["field_provenance"]["defect_density"]
        assert entry["unit"] == "1"
        assert entry["import_source"] == "Unknown"
        assert entry["usable_for"] == []
    seeded = {
        row["literature_id"]: row.get("defect_density")
        for row in get_baseline_experiments()
        if row["literature_id"] in {item["literature_id"] for item in flagged}
    }
    assert seeded
    assert all(value is None for value in seeded.values())


def test_holdout_snapshot_stays_pinned_and_reports_study_counts() -> None:
    manifest = holdout_split_manifest()
    snapshot = datasets_root() / "literature_baselines.holdout_source.v1.json"
    digest = hashlib.sha256(snapshot.read_bytes()).hexdigest()
    assert digest == manifest["source_snapshot_sha256"]
    assert manifest["assignments_sha256"] == (
        "3ca1037e5c8ad318bfe6c889761c4e451c416ff1974dedde7369dbf7572209f9"
    )
    report = holdout_null_residual_report()
    assert report["n_holdout_rows"] == 5
    assert report["n_holdout_studies"] == 4
    assert report["verdict"] == "insufficient_holdout_data"
    assert report["n_computable"] == 0


def test_used_citation_keys_resolve_in_registry_and_both_bibliographies() -> None:
    registry = citation_registry()
    assert registry["entries"]
    keys = set(registry["entries"])
    assert unresolved_keys(keys) == []
    for row in literature_records():
        assert row["citation_key"] in keys


def test_theory_module_references_carry_a_resolvable_token() -> None:
    missing = []
    for path in sorted(THEORY_DIR.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            lists = []
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.List):
                names = [target.id for target in node.targets if isinstance(target, ast.Name)]
                if any(
                    name in {"_REFERENCES", "_PRIMARY_SOURCES", "_PRIMARY", "_REFS"}
                    for name in names
                ):
                    lists.append(node.value)
            if isinstance(node, ast.Call):
                for keyword in node.keywords:
                    if keyword.arg in {"references", "primary_sources"} and isinstance(
                        keyword.value, ast.List
                    ):
                        lists.append(keyword.value)
            for group in lists:
                for element in group.elts:
                    if isinstance(element, ast.Constant) and isinstance(element.value, str):
                        if not reference_is_resolvable(element.value):
                            missing.append(f"{path.name}: {element.value}")
    assert missing == []


def test_mismatched_catalog_citations_were_checked_without_invented_replacements() -> None:
    by_id = {row["literature_id"]: row for row in literature_records()}
    assert by_id["mckubre-high-loading-1998"]["citation_key"] == "mckubre1998"
    assert by_id["mckubre-sri-p13-p14-1992"]["citation_key"] == "mckubre2008"
    assert by_id["spawar-dpf-2009"]["citation_key"] == "mosierboss2009"
    assert by_id["iwamura-sr-mo-2006"]["citation_key"] == "iwamura2002"
    assert by_id["hagelstein-phonon-2010"]["citation_key"] == "hagelstein2025"
    registry = citation_registry()["entries"]
    assert "hagelstein2010a" in registry
    assert "72119" in registry["hagelstein2010a"]["citation"]


def test_out_of_range_catalog_inputs_record_source_checks() -> None:
    by_id = {row["literature_id"]: row for row in curated_literature_corpus_records()}
    deninno = by_id["deninno-tid-1995"]
    czerski = by_id["czerski-thermal-spike-zr-2024"]
    safire = by_id["safire-plasma-2020"]
    assert deninno["loading_ratio"] == 1.5
    assert deninno["engine_representability"]["loading_ratio_representable"] is True
    assert czerski["loading_ratio"] == 1.8
    assert czerski["engine_representability"]["loading_ratio_representable"] is True
    assert safire["temperature_k"] == 5000.0
    assert safire["engine_representability"]["temperature_representable"] is False


def test_kasagi_rows_share_one_study_and_keep_historical_pairing() -> None:
    board = literature_heat_comparison_board()
    assert board["kasagi_study_count"] == 1
    assert board["historical_discovery_pair_ids"] == [
        "kasagi-ni-radiant-2026",
        "kasagi-nicu-radiant-2026",
    ]
    rows = {row["literature_id"]: row for row in board["rows"]}
    for literature_id in board["historical_discovery_pair_ids"]:
        assert rows[literature_id]["study_id"] == "10.70923/001c.163335"
        assert rows[literature_id]["historical_discovery_pair"] is True
        assert rows[literature_id]["discovery_grade_eligible"] is True


def test_same_results_envelope_does_not_infer_pairing() -> None:
    record = {
        "results": {"q_ex_w": 1.1, "sigma_Q_W": 0.08},
        "sigma_Q_W": 0.08,
    }
    assert is_sigma_q_pairing_verified(record, q_source="results.q_ex_w") is False
