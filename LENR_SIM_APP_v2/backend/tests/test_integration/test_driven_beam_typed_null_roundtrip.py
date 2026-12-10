"""R2-03 roundtrip: seed/DB/API/CSV/analytics/zip preserve typed no-drive nulls."""

from __future__ import annotations

import asyncio
import csv
import io
import json
import zipfile
from pathlib import Path

from fastapi.testclient import TestClient

from app.data.dataset_io import datasets_root
from app.data.observation_typing import (
    is_not_measured_excess_heat,
    measured_excess_heat_values,
    measured_excess_heat_watts,
)
from app.services.reviewer_pack import PACK_SCHEMA, import_pack_rows, read_pack

PACK_ID = "driven_beam_metal_hydride_v1"
NULL_LIT_ID = "driven-beam-mh-no-drive-null"


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def test_committed_pack_disk_has_typed_null() -> None:
    pack = datasets_root() / "reviewer_packs" / PACK_ID
    manifest, experiments, _runs = read_pack(pack)
    assert manifest["schema"] == PACK_SCHEMA
    assert manifest["lenr_proved"] is False
    null = next(r for r in experiments if r.get("literature_id") == NULL_LIT_ID)
    assert null.get("excess_heat_watts") is None
    assert null.get("usable_for_empirical_likelihood") is False
    assert null.get("observation", {}).get("status") == "not_measured"
    assert null.get("observation", {}).get("value_W") is None
    assert null.get("model_expectation", {}).get("value_W") == 0.0
    assert measured_excess_heat_values(experiments) == []


def test_import_seed_db_api_csv_analytics_zip_roundtrip() -> None:
    from app.core.database import db_manager
    from app.models.database_models import Experiment
    from sqlalchemy import select

    pack = datasets_root() / "reviewer_packs" / PACK_ID

    with _client() as client:

        async def _import() -> Experiment:
            async with db_manager.session() as session:
                summary = await import_pack_rows(session, pack)
                assert summary["lenr_proved"] is False
                row = (
                    await session.execute(
                        select(Experiment).where(
                            Experiment.literature_id == NULL_LIT_ID
                        )
                    )
                ).scalar_one()
                return row

        imported = asyncio.run(_import())
        assert imported.excess_heat_watts is None
        results = imported.results_json or {}
        assert results.get("usable_for_empirical_likelihood") is False
        assert (results.get("observation") or {}).get("status") == "not_measured"
        assert is_not_measured_excess_heat(
            {
                "excess_heat_watts": imported.excess_heat_watts,
                "results": results,
            }
        )

        # REST API experiment fetch
        resp = client.get(f"/api/analytics/experiments/{imported.id}")
        assert resp.status_code == 200
        body = resp.json()
        assert body.get("excess_heat_watts") is None
        assert (body.get("results") or {}).get("observation", {}).get(
            "status"
        ) == "not_measured"
        assert (body.get("results") or {}).get(
            "usable_for_empirical_likelihood"
        ) is False

        # Analytics measured aggregates exclude the synthetic null.
        # session_id filters still include SHARED_SOURCES campaign rows, so assert
        # via typed helpers on the API payloads rather than absolute scoped counts.
        stats = client.get(
            "/api/analytics/stats",
            params={"include_baseline": True},
        )
        assert stats.status_code == 200
        stats_body = stats.json()
        assert "measuredExcessHeatCount" in stats_body
        assert "avgMeasuredExcessHeatWatts" in stats_body
        assert measured_excess_heat_watts(body) is None

        measured_create = client.post(
            "/api/analytics/experiments",
            json={
                "name": "r2-03 measured heat control",
                "experiment_type": "lenr",
                "session_id": f"r2-03-{imported.id[:8]}",
                "status": "completed",
                "material": "palladium",
                "temperature_k": 300.0,
                "excess_heat_watts": 2.0,
                "results": {"is_model_output": True},
            },
        )
        assert measured_create.status_code == 201
        measured_body = measured_create.json()
        assert measured_excess_heat_watts(measured_body) == 2.0
        assert measured_excess_heat_values([body, measured_body]) == [2.0]

        after = client.get(
            "/api/analytics/stats",
            params={"include_baseline": True},
        )
        assert after.status_code == 200
        after_body = after.json()
        assert after_body["measuredExcessHeatCount"] == stats_body[
            "measuredExcessHeatCount"
        ] + 1

        # CSV export: empty heat cell + not_measured status
        csv_resp = client.get(
            "/api/analytics/export/csv",
            params={"include_baseline": True},
        )
        assert csv_resp.status_code == 200
        reader = csv.DictReader(io.StringIO(csv_resp.text))
        rows = list(reader)
        by_id = [r for r in rows if r.get("id") == imported.id]
        assert by_id, "CSV missing imported no-drive experiment"
        null_row = by_id[0]
        assert null_row.get("excess_heat_watts", "") == ""
        assert null_row.get("observation_status") == "not_measured"
        assert null_row.get("usable_for_empirical_likelihood") == "false"

        # Reviewer campaign zip preserves typed null JSONL
        zip_resp = client.get(f"/api/docs/campaign-packs/{PACK_ID}/download")
        assert zip_resp.status_code == 200
        with zipfile.ZipFile(io.BytesIO(zip_resp.content)) as zf:
            names = zf.namelist()
            jsonl_name = next(n for n in names if n.endswith("experiments.jsonl"))
            lines = zf.read(jsonl_name).decode("utf-8").strip().splitlines()
            pack_rows = [json.loads(line) for line in lines if line.strip()]
        null_pack = next(r for r in pack_rows if r.get("literature_id") == NULL_LIT_ID)
        assert null_pack.get("excess_heat_watts") is None
        assert null_pack.get("usable_for_empirical_likelihood") is False
        assert null_pack.get("observation", {}).get("status") == "not_measured"
        assert Path(pack / "experiments.jsonl").is_file()
