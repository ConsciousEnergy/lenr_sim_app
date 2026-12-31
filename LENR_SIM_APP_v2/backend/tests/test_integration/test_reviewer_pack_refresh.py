"""Refreshed v0.4.4 reviewer packs sit beside frozen packs.

Frozen pack bytes stay read-only. Model output only. Does not prove LENR.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from app.data.dataset_io import datasets_root
from app.physics_engine.sigma_distance import literature_corpus_moe_coverage
from app.scripts.build_iccf27_hydration_pack import apply_corpus_moe_overlay
from app.services.pack_refresh import (
    FROZEN_PACK_IDS,
    REFRESHED_PACK_IDS,
    SEMANTICS_REVISION,
    evaluate_pack_invariants,
    withheld_cell_contract,
)
from app.services.reviewer_pack import PACK_SCHEMA, import_pack_rows, read_pack
from app.services.runtime_manifest_hashes import dataset_manifest_hash

OPEN_IDS = {
    "EQ-OPEN-MEV-01",
    "EQ-OPEN-RAD-01",
    "EQ-OPEN-RATE-01",
    "EQ-OPEN-EC-01",
    "EQ-OPEN-YIELD-01",
}

FROZEN_SHA256 = {
    "cavitation_collapse_campaign/manifest.json": "4860b174db0bd0f6b2cf5c4d43a3d1b8d1b8417d5fcf1244a1af150dff3b7430",
    "cavitation_collapse_campaign/experiments.jsonl": "c15486de3433f2057d939728da6691056db1ebe5da7e143497e5b0b4fb004cc0",
    "cavitation_collapse_campaign/theory_runs.jsonl": "09b4d1f08ac2cb1827196277dac50210236bbb6717835c7dde5514f294b87cb8",
    "iccf27_hydration/manifest.json": "9e4d0364c2ac19b4f989867cc6d2ce668af64c347ce3fbfc0fa98f119d30c2a9",
    "iccf27_hydration/experiments.jsonl": "819b7201ecbd5884a1504fb1122737f7d1a4f5ef914b064ba1e0478f215af6a6",
    "iccf27_hydration/theory_runs.jsonl": "63048a540f4b07177d190fb277d8141e14cad4b45775f09821962ab24a6bd51c",
    "detector_weak_screen/manifest.json": "f05496bd380f23c5a382f5a9945af148f59cb0f62d5c66fd15299ed073089671",
    "detector_weak_screen/experiments.jsonl": "886374a82f10db1e280f3744bd92389d93ae2d6b87720d41f68bda063543a393",
    "detector_weak_screen/theory_runs.jsonl": "1aea33717e13e48a099fbb2584d761667f1d2de568b4bbef5bc7aaa508fb9d18",
    "high_prob_association_v1/manifest.json": "4146e79f7f9cae42099c7e5d9363fd55e4035951e4aa73e7dcbe9550189b8c16",
    "high_prob_association_v1/experiments.jsonl": "f371f98206bb969905647b2486e62dad855436914f24bebd738c6d4645968577",
    "high_prob_association_v1/theory_runs.jsonl": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "q_campaign_demo/manifest.json": "5062b78c2513d24c6686e42f92e45bcc14e1e74dad138cc52e4bf509927c0efb",
    "q_campaign_demo/experiments.jsonl": "4e44356d1986b4bdedd60b4c78c0cb40bf74ac960e343bca4b1fd84cab9c48ef",
    "q_campaign_demo/theory_runs.jsonl": "a16ea30c103b5e00e3efdc88a14857a84db6d27f7263b9fbf52171a63662a2dd",
}

CONTRACT_KEYS = (
    "reaction_identity",
    "rate_status",
    "simulated_duration_s",
    "physical_status",
    "interval_contract",
    "requested_versus_used",
    "heat_source",
    "git_sha",
)


def _pack_root() -> Path:
    return datasets_root() / "reviewer_packs"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_jsonl(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def test_frozen_packs_stay_byte_identical() -> None:
    root = _pack_root()
    for rel, expected in FROZEN_SHA256.items():
        assert _sha256(root / rel) == expected


def test_q_campaign_demo_size_lock_stays_on_frozen_pack() -> None:
    manifest = json.loads((_pack_root() / "q_campaign_demo" / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["n_experiments"] == 150
    assert manifest["n_theory_runs"] == 132


def test_refreshed_packs_carry_cell_contract() -> None:
    for frozen_id in FROZEN_PACK_IDS:
        pack_id = REFRESHED_PACK_IDS[frozen_id]
        root = _pack_root() / pack_id
        manifest, experiments, runs = read_pack(root)
        assert manifest["schema"] == PACK_SCHEMA
        assert manifest["lenr_proved"] is False
        assert manifest["semantics_revision"] == SEMANTICS_REVISION
        assert manifest["pack_revision"] == "v044"
        assert manifest["campaign_invariant_evaluation"]["passed"] is True
        assert set(manifest["open_ids"]) == OPEN_IDS
        assert experiments
        for row in experiments:
            for key in CONTRACT_KEYS:
                assert key in row, f"{pack_id} {row.get('id')} missing {key}"
            assert row.get("results", {}).get("lenr_proved") is False
            if row.get("rate_status") not in {"not_a_simulation", "unsupported_channel"}:
                assert row.get("git_sha")
        if frozen_id == "cavitation_collapse_campaign":
            assert runs
            scored = [
                run
                for run in runs
                if any(
                    isinstance(rec, dict) and rec.get("final_score") is not None
                    for rec in (run.get("theory_scores") or {}).values()
                )
            ]
            assert scored, "cavitation theory rows must be scored"
        if frozen_id != "high_prob_association_v1":
            assert all("-v044-" in str(row.get("id")) for row in experiments)


def test_frozen_iccf_pairing_boolean_has_no_pairing_record() -> None:
    experiments = _load_jsonl(_pack_root() / "iccf27_hydration" / "experiments.jsonl")
    kasagi = [row for row in experiments if str(row.get("literature_id") or "").startswith("kasagi-")]
    assert kasagi
    for row in kasagi:
        assert row.get("moe_sigma_q_pairing_verified") is True
        assert "pairing_record" not in row
        assert "pairing_record" not in (row.get("results") or {})


def test_refreshed_iccf_pairing_record_is_on_new_pack_only() -> None:
    experiments = _load_jsonl(_pack_root() / "iccf27_hydration.v044" / "experiments.jsonl")
    kasagi = [row for row in experiments if str(row.get("literature_id") or "").startswith("kasagi-")]
    assert len(kasagi) == 2
    for row in kasagi:
        overlay = row.get("literature_overlay") or (row.get("results") or {}).get("literature_overlay")
        assert isinstance(overlay, dict)
        assert overlay.get("import_source") == "literature_iccf27.v1"
        assert isinstance(overlay.get("pairing_record"), dict)
        assert overlay["pairing_record"].get("run_or_condition_id")
        assert row.get("excess_heat_watts") != overlay.get("excess_heat_watts") or row.get("excess_heat_watts") is None


def test_overlay_change_cannot_change_simulation_prediction() -> None:
    thin = {
        "id": "iccf27-hyd-v044-09",
        "literature_id": "kasagi-nicu-radiant-2026",
        "excess_heat_watts": 0.012,
        "enhancement_factor": 3.5,
        "fusion_rate": 1.2e-10,
        "results": {"is_model_output": True, "lenr_proved": False},
    }
    first = apply_corpus_moe_overlay(thin)
    overlay = dict(first["literature_overlay"])
    overlay["excess_heat_watts"] = 99.0
    overlay["sigma_Q_W"] = 0.5
    mutated = dict(first)
    mutated["literature_overlay"] = overlay
    results = dict(mutated.get("results") or {})
    results["literature_overlay"] = overlay
    mutated["results"] = results
    assert first["excess_heat_watts"] == 0.012
    assert first["enhancement_factor"] == 3.5
    assert first["fusion_rate"] == 1.2e-10
    assert mutated["excess_heat_watts"] == 0.012
    assert mutated["results"]["simulation_prediction"]["excess_heat_watts"] == 0.012
    assert first["literature_overlay"]["excess_heat_watts"] == 1.1


def test_dataset_manifest_hash_includes_curated_json() -> None:
    root = Path(__file__).resolve().parents[4]
    hashed = dataset_manifest_hash(root)
    assert isinstance(hashed, str) and len(hashed) == 64
    datasets = datasets_root()
    assert (datasets / "literature_baselines.v1.json").is_file()


def test_spa_fallback_coverage_matches_backend() -> None:
    coverage = literature_corpus_moe_coverage()
    evidence = (
        Path(__file__).resolve().parents[3]
        / "frontend"
        / "src"
        / "config"
        / "unifiedTheoryScienceEvidence.js"
    )
    text = evidence.read_text(encoding="utf-8")
    assert f"n_records: {coverage['n_records']}" in text
    assert f"discovery_grade_eligible_count: {coverage['discovery_grade_eligible_count']}" in text
    assert coverage["n_records"] == 26
    assert coverage["discovery_grade_eligible_count"] == 2
    assert coverage["lenr_proved"] is False


CAVITATION_V044_WITHHELD_IDS = {
    "cav-collapse-v044-05",
    "cav-collapse-v044-10",
    "cav-collapse-v044-11",
    "cav-collapse-v044-13",
    "cav-collapse-v044-21",
}


def test_cavitation_v044_withheld_cells_and_invariant_counts() -> None:
    pack = _pack_root() / "cavitation_collapse_campaign.v044"
    manifest, experiments, _runs = read_pack(pack)
    unsupported = [
        row for row in experiments if row.get("rate_status") == "unsupported_channel"
    ]
    assert {row["id"] for row in unsupported} == CAVITATION_V044_WITHHELD_IDS
    for row in unsupported:
        results = row.get("results") or {}
        assert results.get("withheld") is True, f"{row['id']} missing results.withheld"
        assert row.get("enhancement_factor") is None
        assert row.get("excess_heat_watts") is None
    copper = next(row for row in experiments if row["id"] == "cav-collapse-v044-10")
    assert "palladium is not substituted" in str(
        (copper.get("results") or {}).get("withheld_reason") or ""
    )
    evaluation = manifest["campaign_invariant_evaluation"]
    assert evaluation["passed"] is True
    assert evaluation["n_withheld"] == len(unsupported)
    assert evaluation["n_runs"] == len(experiments) - len(unsupported)
    assert manifest["lenr_proved"] is False


def test_withheld_cell_contract_sets_results_withheld() -> None:
    contract = withheld_cell_contract(
        "Unsupported host; bubble-lattice rate is withheld and palladium is not substituted."
    )
    assert contract["withheld"] is True
    assert contract["rate_status"] == "unsupported_channel"
    assert contract["lenr_proved"] is False


def test_pack_invariants_count_bubble_lattice_unsupported_and_http_withheld() -> None:
    computed = {
        "contract_version": "v0.4.4-beta-science-gate-1",
        "open_questions": {
            "lenr_proved": False,
            "open_ids": list(OPEN_IDS),
            "q_electron_capture": {"status": "OPEN", "occurrence_claimed": False},
            "q_integrated_yield": {"status": "OPEN", "occurrence_claimed": False},
            "q_mev_gap": {"status": "OPEN"},
            "q_radiation": {"status": "OPEN"},
            "rate_mode": "two_body",
            "q_statistical": {
                "n_events_log10_two_body": -40.0,
                "status": "BUDGET_DOES_NOT_CLOSE",
            },
            "composition": {"not_combinable": True},
        },
        "reaction_identity_records": {
            "selected_rate_branch": {"rate_status": "computed"},
        },
    }
    unsupported = {
        **computed,
        "reaction_identity_records": {
            "selected_rate_branch": {"rate_status": "unsupported_channel"},
        },
        "rate_observation_window": {
            "selected_peak": {"rate_status": "unsupported_channel"},
        },
    }
    http_withheld = {
        "withheld": True,
        "rate_status": "unsupported_channel",
        "physical_status": "unsupported_channel",
        "lenr_proved": False,
    }
    result = evaluate_pack_invariants([computed, unsupported, http_withheld])
    assert result["passed"] is True
    assert result["n_runs"] == 1
    assert result["n_withheld"] == 2


def test_seed_baselines_carry_field_provenance() -> None:
    from app.data.baseline_experiments import get_baseline_experiments

    miles = next(row for row in get_baseline_experiments() if row["literature_id"] == "miles-1993")
    assert isinstance(miles["parameters"].get("field_provenance"), dict)
    assert miles["parameters"]["field_provenance"]


def test_refreshed_iccf_import_persists_pairing_record() -> None:
    import asyncio

    from sqlalchemy import select

    from app.core.database import db_manager
    from app.models.database_models import Experiment

    pack = _pack_root() / "iccf27_hydration.v044"

    async def _import_and_read() -> list[Experiment]:
        async with db_manager.session() as session:
            await import_pack_rows(session, pack)
            rows = (
                await session.execute(
                    select(Experiment).where(Experiment.id.like("iccf27-hyd-v044-%"))
                )
            ).scalars().all()
            return [row for row in rows if str(row.literature_id or "").startswith("kasagi-")]

    from fastapi.testclient import TestClient
    from app.main import app

    with TestClient(app):
        rows = asyncio.run(_import_and_read())
    assert rows
    for row in rows:
        params = row.parameters_json or {}
        results = row.results_json or {}
        overlay = results.get("literature_overlay") or {}
        record = params.get("pairing_record") or results.get("pairing_record") or overlay.get("pairing_record")
        assert isinstance(record, dict)
        assert record.get("run_or_condition_id")
        assert results.get("lenr_proved") is False
        assert row.discovery_grade_eligible is False
        assert row.excess_heat_watts != overlay.get("excess_heat_watts") or row.excess_heat_watts is None
