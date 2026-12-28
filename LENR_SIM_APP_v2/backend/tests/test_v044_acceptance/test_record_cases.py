"""X01–X03: templates, round trips, and solver-switch stability."""
from __future__ import annotations

import asyncio
import copy
import csv
import io
import json
import math
import uuid

import pytest

from tests.test_v044_acceptance.support import (
    CONTRACT,
    QUANTITY_KEY,
    expect,
    given,
    known_gap,
    planned,
    quantity,
    reference_request,
    simulate,
)

pytestmark = pytest.mark.integration


@known_gap("X01", "p2-persistence-export")
def test_x01_unexecuted_benchmark_is_a_template() -> None:
    from app.services.benchmark_pack import _default_export_envelope

    envelope = _default_export_envelope()
    assert envelope.get("record_kind") == "template"
    results = envelope.get("results") or {}
    assert not results.get("observables")
    assert not results.get(QUANTITY_KEY)
    assert not envelope.get("claim_tiers_present")


def _typed_block(value, status: str, execution_id: str) -> dict:
    spec = CONTRACT["quantity_results"]
    entry = {
        "value": value,
        "log10_value": math.log10(value) if value else None,
        "unit": spec["quantities"]["reaction_rate"]["unit"],
        "status": status,
        "model_id": "acceptance-model",
        "branch_id": "D(d,n)He3",
        "domain": "acceptance",
        "source": "reaction_rate_engine.bare_reference",
        "input_ref": "acceptance",
        "eligible_for_comparison": status in spec["available_statuses"],
    }
    return {"schema": spec["schema"], "semantics_revision": spec["semantics_revision"],
            "execution_id": execution_id, "quantities": {"reaction_rate": entry}, "scenarios": []}


def _assert_round_trip(row: dict, block: dict) -> None:
    stored = (row.get("results") or {}).get(QUANTITY_KEY)
    assert stored == block
    assert row.get("fusion_rate") == block["quantities"]["reaction_rate"]["value"]


@known_gap("X02", "p2-persistence-export")
def test_x02_values_and_status_survive_every_surface(tmp_path) -> None:
    from fastapi.testclient import TestClient

    from app.api.routes.unified_simulation import SimulationRequest
    from app.core.database import db_manager
    from app.main import app
    from app.models.database_models import Experiment
    from app.services.persist_runs import persist_unified_simulation
    from app.services.reviewer_pack import import_pack_rows, write_pack

    inputs = given("X02")
    payload = reference_request("pd_d")
    body = simulate(payload)
    quantity(body, "reaction_rate")
    session_id = f"x02-{uuid.uuid4().hex[:8]}"

    with TestClient(app) as client:
        for value, status in zip(inputs["input_values"], inputs["states"]):
            block = _typed_block(value, status, uuid.uuid4().hex)
            response = copy.deepcopy(body)
            response[QUANTITY_KEY] = block
            response["observables"].pop("reaction_rate", None)
            if value is not None:
                response["observables"]["reaction_rate"] = value
            saved = asyncio.run(persist_unified_simulation(
                SimulationRequest(**payload), response, session_id=session_id))
            experiment_id = saved["experiment_id"]

            async def load_and_pack():
                async with db_manager.session() as session:
                    row = await session.get(Experiment, experiment_id)
                    stored = row.to_dict()
                    write_pack(tmp_path / experiment_id, [row], [])
                    return stored

            _assert_round_trip(asyncio.run(load_and_pack()), block)
            _assert_round_trip(client.get(f"/api/analytics/experiments/{experiment_id}").json(), block)

            params = {"session_id": session_id, "include_baseline": False}
            exported = client.get("/api/analytics/export/json", params=params).json()
            _assert_round_trip(next(r for r in exported if r["id"] == experiment_id), block)

            text = client.get("/api/analytics/export/csv", params=params).text
            cell = next(r for r in csv.DictReader(io.StringIO(text)) if r["id"] == experiment_id)
            columns = CONTRACT["planned_interfaces"]["csv_export"]["columns"]
            assert set(columns) <= set(cell)
            restored = None if cell["fusion_rate"] == "" else float(cell["fusion_rate"])
            assert restored == value
            assert cell["fusion_rate_status"] == status
            assert cell["fusion_rate_unit"] == block["quantities"]["reaction_rate"]["unit"]
            assert cell["fusion_rate_model_id"] == "acceptance-model"
            assert cell["execution_id"] == block["execution_id"]

            pack = tmp_path / experiment_id
            copy_id = str(uuid.uuid4())
            line = json.loads((pack / "experiments.jsonl").read_text(encoding="utf-8"))
            (pack / "experiments.jsonl").write_text(json.dumps({**line, "id": copy_id}) + "\n", encoding="utf-8")

            async def reimport():
                async with db_manager.session() as session:
                    await import_pack_rows(session, pack)
                    return (await session.get(Experiment, copy_id)).to_dict()

            _assert_round_trip(asyncio.run(reimport()), block)


@known_gap("X03", "p1-result-contract")
def test_x03_unstable_mach_switch_withholds_comparison() -> None:
    assess = planned("app.physics_engine.solver_switch_stability", "assess_solver_switch")
    inputs, outputs = given("X03"), expect("X03")
    result = assess(sampled_mach=inputs["sampled_Mach"], refined_mach=inputs["refined_Mach"])
    assert result["branch_stable"] is outputs["branch_stable"]
    assert result["unqualified_comparison_allowed"] is outputs["unqualified_comparison_allowed"]
    assert result["sampled_mach"] == inputs["sampled_Mach"]
    assert result["refined_mach"] == inputs["refined_Mach"]
    stable = assess(sampled_mach=0.1, refined_mach=0.12)
    assert stable["branch_stable"] is True
