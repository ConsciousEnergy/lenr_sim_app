"""Review 02 R2-12 — public runtime manifest + export replay coherence."""

from __future__ import annotations

import json
import zipfile
from io import BytesIO

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.services.benchmark_pack import (
    DEFAULT_PACK_ID,
    build_benchmark_pack_zip,
    build_provenance,
)
from app.services.runtime_manifest import (
    ENGINE_SCHEMA,
    MANIFEST_SCHEMA,
    build_runtime_manifest,
    compute_dataset_manifest_hash,
    compute_equation_ir_hash,
    compute_paper_hash,
    contract_version_token,
    versions_match,
)


REQUIRED_KEYS = {
    "schema",
    "app_version",
    "git_sha",
    "contract_version",
    "engine_schema",
    "run_export_schema",
    "equation_ir_hash",
    "paper_hash",
    "dataset_manifest_hash",
    "frontend_artifact_id",
    "build_timestamp",
    "lenr_proved",
    "eq_open_status",
    "required_open_ids",
    "path_b_authorized",
    "secrets_exposed",
}


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


@pytest.mark.integration
def test_runtime_manifest_builder_honesty_and_hashes() -> None:
    manifest = build_runtime_manifest()
    assert REQUIRED_KEYS.issubset(manifest.keys())
    assert manifest["schema"] == MANIFEST_SCHEMA
    assert manifest["app_version"] == settings.APP_VERSION
    assert manifest["contract_version"] == contract_version_token()
    assert manifest["engine_schema"] == ENGINE_SCHEMA
    assert manifest["run_export_schema"] == "lenr-run-export-v1"
    assert manifest["lenr_proved"] is False
    assert manifest["eq_open_status"] == "all_five_OPEN"
    assert manifest["path_b_authorized"] is False
    assert manifest["secrets_exposed"] is False
    assert "EQ-OPEN-MEV-01" in manifest["required_open_ids"]
    assert isinstance(manifest["equation_ir_hash"], str) and len(manifest["equation_ir_hash"]) == 64
    assert isinstance(manifest["paper_hash"], str) and len(manifest["paper_hash"]) == 64
    assert isinstance(manifest["dataset_manifest_hash"], str) and len(
        manifest["dataset_manifest_hash"]
    ) == 64
    # Tree hashes are available in a full checkout (CI / local).
    live_eq = compute_equation_ir_hash()
    live_paper = compute_paper_hash()
    live_ds = compute_dataset_manifest_hash()
    if live_eq:
        assert manifest["equation_ir_hash"] == live_eq
    if live_paper:
        assert manifest["paper_hash"] == live_paper
    if live_ds:
        assert manifest["dataset_manifest_hash"] == live_ds


@pytest.mark.integration
def test_api_version_public_endpoints() -> None:
    client = _client()
    for path in ("/api/version", "/version"):
        resp = client.get(path)
        assert resp.status_code == 200, path
        body = resp.json()
        assert REQUIRED_KEYS.issubset(body.keys())
        assert body["app_version"] == settings.APP_VERSION
        assert body["lenr_proved"] is False
        assert body["path_b_authorized"] is False
        # Never leak secret-looking keys.
        blob = json.dumps(body).lower()
        for banned in ("password", "secret_key", "authorization", "private_key", "api_token"):
            assert banned not in blob


@pytest.mark.integration
def test_versions_match_helper() -> None:
    assert versions_match(
        frontend_version=settings.APP_VERSION,
        backend_version=settings.APP_VERSION,
    )
    assert not versions_match(
        frontend_version="0.4.2-beta",
        backend_version=settings.APP_VERSION,
    )
    assert not versions_match(frontend_version="", backend_version=settings.APP_VERSION)


@pytest.mark.integration
def test_benchmark_pack_replay_matches_runtime_manifest() -> None:
    """Release-gate style: pack provenance + export schema match /api/version."""
    manifest = build_runtime_manifest()
    provenance = build_provenance(pack_id=DEFAULT_PACK_ID)
    assert provenance["app_version_live"] == manifest["app_version"]
    runtime = provenance["runtime_manifest"]
    assert runtime["app_version"] == manifest["app_version"]
    assert runtime["contract_version"] == manifest["contract_version"]
    assert runtime["equation_ir_hash"] == manifest["equation_ir_hash"]
    assert runtime["paper_hash"] == manifest["paper_hash"]
    assert runtime["dataset_manifest_hash"] == manifest["dataset_manifest_hash"]
    assert runtime["lenr_proved"] is False

    raw = build_benchmark_pack_zip(pack_id=DEFAULT_PACK_ID)
    with zipfile.ZipFile(BytesIO(raw), "r") as zf:
        names = set(zf.namelist())
        provenance_path = next(n for n in names if n.endswith("/PROVENANCE.json") or n == "PROVENANCE.json")
        export_path = next(
            n
            for n in names
            if n.endswith("/json/lenr-run-export-v1_default.json")
            or n == "json/lenr-run-export-v1_default.json"
        )
        pack_prov = json.loads(zf.read(provenance_path))
        export_env = json.loads(zf.read(export_path))

    assert pack_prov["app_version_live"] == manifest["app_version"]
    assert pack_prov["runtime_manifest"]["git_sha"] == manifest["git_sha"] or (
        pack_prov["runtime_manifest"]["git_sha"] is None and manifest["git_sha"] is None
    )
    assert export_env["schema_version"] == "lenr-run-export-v1"
    assert export_env["provenance"]["model_version"] == settings.APP_VERSION
    assert export_env["provenance"]["run_export_schema"] == "lenr-run-export-v1"
    assert export_env["provenance"]["lenr_proved"] is False
    # Declared tolerance: exact identity match for version / schema tokens.
    assert export_env["provenance"]["contract_version"] == manifest["contract_version"]
    assert export_env["provenance"]["equation_ir_hash"] == manifest["equation_ir_hash"]


@pytest.mark.integration
def test_api_version_mismatch_is_detectable_for_frontend() -> None:
    """FE must warn on mixed markers — backend still reports its own truth."""
    body = _client().get("/api/version").json()
    stale_fe = "0.3.9-beta"
    assert body["app_version"] != stale_fe
    assert not versions_match(
        frontend_version=stale_fe,
        backend_version=body["app_version"],
    )
