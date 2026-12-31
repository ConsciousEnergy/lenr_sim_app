"""UMLENR benchmark pack + campaign zip download contract tests."""

from __future__ import annotations

import io
import json
import zipfile

import pytest
from fastapi.testclient import TestClient

from app.services.benchmark_pack import (
    DEFAULT_PACK_ID,
    PACK_SCHEMA_ID,
    PROVENANCE_SCHEMA_ID,
    REQUIRED_OPEN_IDS,
    build_benchmark_pack_zip,
    build_provenance,
    list_benchmark_packs,
)


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def test_list_benchmark_packs_honesty() -> None:
    payload = list_benchmark_packs()
    assert payload["lenr_proved"] is False
    assert payload["eq_open_status"] == "all_five_OPEN"
    assert set(payload["required_open_ids"]) == set(REQUIRED_OPEN_IDS)
    assert payload["n_packs"] == 1
    pack = payload["packs"][0]
    assert pack["pack_id"] == DEFAULT_PACK_ID
    assert pack["schema_id"] == PACK_SCHEMA_ID
    assert pack["lenr_proved"] is False


def test_provenance_inventory_has_no_delivered_without_files() -> None:
    prov = build_provenance()
    assert prov["schema_id"] == PROVENANCE_SCHEMA_ID
    assert prov["lenr_proved"] is False
    assert prov["eq_open_status"] == "all_five_OPEN"
    for row in prov["inventory"]:
        assert row["status"] in {"delivered", "partial", "unavailable"}
        assert row.get("files")
        if row["status"] == "delivered":
            assert "unavailable" not in row["files"]


def test_build_zip_locks_honesty_and_export_schema() -> None:
    raw = build_benchmark_pack_zip(pack_id=DEFAULT_PACK_ID)
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        names = set(zf.namelist())
        assert f"{DEFAULT_PACK_ID}/PROVENANCE.json" in names
        assert f"{DEFAULT_PACK_ID}/json/lenr-run-export-v1_default.json" in names
        assert f"{DEFAULT_PACK_ID}/json/unavailable_bao_2023.json" in names
        assert f"{DEFAULT_PACK_ID}/json/unavailable_kasagi_2002_raw.json" in names
        prov = json.loads(zf.read(f"{DEFAULT_PACK_ID}/PROVENANCE.json"))
        assert prov["lenr_proved"] is False
        export_env = json.loads(
            zf.read(f"{DEFAULT_PACK_ID}/json/lenr-run-export-v1_default.json")
        )
        assert export_env["schema_version"] == "lenr-run-export-v1"
        assert export_env["record_kind"] == "template"
        assert not (export_env.get("results") or {}).get("observables")
        assert not export_env.get("claim_tiers_present")
        bao = json.loads(zf.read(f"{DEFAULT_PACK_ID}/json/unavailable_bao_2023.json"))
        assert bao["status"] == "unavailable"
        assert bao["numerics"] is None


def test_benchmark_pack_api_index_and_download() -> None:
    with _client() as client:
        idx = client.get("/api/benchmark-packs")
        assert idx.status_code == 200
        body = idx.json()
        assert body["lenr_proved"] is False
        assert body["packs"][0]["pack_id"] == DEFAULT_PACK_ID

        resp = client.get(f"/api/benchmark-packs/{DEFAULT_PACK_ID}/download")
        assert resp.status_code == 200
        assert resp.headers["content-type"].startswith("application/zip")
        assert resp.headers.get("X-LENR-Proved") == "false"
        with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
            prov = json.loads(zf.read(f"{DEFAULT_PACK_ID}/PROVENANCE.json"))
            assert prov["pack_schema_id"] == PACK_SCHEMA_ID


def test_unknown_benchmark_pack_404() -> None:
    with _client() as client:
        resp = client.get("/api/benchmark-packs/not-a-real-pack/download")
        assert resp.status_code == 404


def test_campaign_pack_zip_download_smoke() -> None:
    with _client() as client:
        resp = client.get("/api/docs/campaign-packs/smoke/download")
        assert resp.status_code == 200
        assert resp.headers["content-type"].startswith("application/zip")
        with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
            names = zf.namelist()
            assert any(n.endswith("manifest.json") for n in names)
            assert "smoke/DOWNLOAD_PROVENANCE.json" in names
            honesty = json.loads(zf.read("smoke/DOWNLOAD_PROVENANCE.json"))
            assert honesty["lenr_proved"] is False


@pytest.mark.parametrize(
    "pack_id",
    ["high_prob_association_v1", "driven_beam_metal_hydride_v1", "iccf27_hydration"],
)
def test_campaign_pack_zip_download_open_review_packs(pack_id: str) -> None:
    with _client() as client:
        resp = client.get(f"/api/docs/campaign-packs/{pack_id}/download")
        assert resp.status_code == 200
        assert resp.headers.get("X-LENR-Proved") == "false"
        assert resp.headers.get("X-EQ-Open-Status") == "OPEN"
        with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
            manifest = json.loads(zf.read(f"{pack_id}/manifest.json"))
            assert manifest["lenr_proved"] is False
            assert set(manifest["open_ids"]) >= {
                "EQ-OPEN-MEV-01",
                "EQ-OPEN-RAD-01",
                "EQ-OPEN-RATE-01",
                "EQ-OPEN-EC-01",
                "EQ-OPEN-YIELD-01",
            }
            honesty = json.loads(zf.read(f"{pack_id}/DOWNLOAD_PROVENANCE.json"))
            assert honesty["lenr_proved"] is False


def test_campaign_pack_zip_unknown_404() -> None:
    with _client() as client:
        resp = client.get("/api/docs/campaign-packs/definitely-missing/download")
        assert resp.status_code == 404


def test_unified_export_envelope_still_locked() -> None:
    """Regression: SPA now depends on this contract for JSON export."""
    payload = {
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "environmental": {"temperature": 320.0, "pressure": 101325.0},
        "lattice": {"loading_ratio": 0.9},
        "time_steps": 10,
        "total_time": 1.0,
        "include_uncertainty": True,
        "uncertainty_samples": 32,
        "random_seed": 5,
    }
    with _client() as client:
        resp = client.post("/api/unified/export", json=payload)
        assert resp.status_code == 200
        env = resp.json()
        assert env["schema_version"] == "lenr-run-export-v1"
        assert env["reproducibility"]["seed"] == 5
        assert env["reproducibility"]["deterministic"] is True
        assert isinstance(env["citations"], list)
        assert "runtime_manifest_schema" in env["provenance"]
        assert env.get("execution_id")
        input_hash = env["provenance"].get("input_hash_run_id")
        if input_hash:
            assert env["execution_id"] != input_hash
        parent_resp = client.post(
            "/api/unified/export",
            json={**payload, "parent_execution_id": env["execution_id"]},
        )
        assert parent_resp.status_code == 200
        parent_env = parent_resp.json()
        assert parent_env["parent_execution_id"] == env["execution_id"]
        assert parent_env["execution_id"] != env["execution_id"]
        uq_resp = client.post(
            "/api/unified/export",
            json={**payload, "random_seed": None},
        )
        assert uq_resp.status_code == 200
        uq_env = uq_resp.json()
        assert uq_env["reproducibility"]["seed"] == 12345
        assert uq_env["provenance"]["seed_used"] == 12345
