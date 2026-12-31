"""Contract tests: auto-persist simulation runs into SQL analytics tables."""

import uuid

from fastapi.testclient import TestClient

from app.services.simulation_persistence import DISCLAIMER, SOURCE_AUTO_PERSIST


def _client() -> TestClient:
    from app.main import app
    return TestClient(app)


def _base_payload() -> dict:
    return {
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "environmental": {"temperature": 320.0, "pressure": 101325.0},
        "lattice": {"loading_ratio": 0.9},
        "time_steps": 10,
        "total_time": 1.0,
        "persist_session_id": "test-persist-session",
        "persist_source": SOURCE_AUTO_PERSIST,
    }


def test_simulate_auto_persists_and_keeps_locked_contract() -> None:
    with _client() as client:
        resp = client.post("/api/unified/simulate", json=_base_payload())
        assert resp.status_code == 200
        data = resp.json()
        assert data["contract_version"].endswith("-science-gate-1")
        assert data["open_questions"]["lenr_proved"] is False
        persistence = (data.get("analytics_transparency") or {}).get("persistence") or {}
        assert persistence.get("experiment_id")
        assert persistence.get("is_model_output") is True
        assert persistence.get("source") == SOURCE_AUTO_PERSIST

        listed = client.get(
            "/api/analytics/experiments",
            params={"session_id": "other-session", "include_baseline": True, "limit": 50},
        )
        assert listed.status_code == 200
        experiments = listed.json()["experiments"]
        match = next(e for e in experiments if e["id"] == persistence["experiment_id"])
        assert match["source"] == SOURCE_AUTO_PERSIST
        assert match["results"]["is_model_output"] is True
        assert match["results"]["open_question_status"]["lenr_proved"] is False
        assert DISCLAIMER in (match.get("description") or "")

        stats = client.get(
            "/api/analytics/stats",
            params={"session_id": "other-session", "include_baseline": True},
        )
        assert stats.status_code == 200
        stats_body = stats.json()
        assert stats_body["totalSimulations"] >= 1
        assert stats_body["successRate"] == stats_body["completionRate"]
        assert "scientificPositiveRate" in stats_body
        assert match["results"]["scientific_outcome"] in {
            "positive",
            "null",
            "inapplicable",
            "failed",
            "unavailable",
        }
        stored = match["results"]
        assert stored.get("observables_provenance")
        assert stored.get("reaction_identity_records")
        typed = ((stored.get("quantity_results") or {}).get("quantities") or {}).get(
            "reaction_rate"
        ) or {}
        assert typed.get("model_id")
        assert typed.get("status")
        detail = client.get(f"/api/analytics/experiments/{persistence['experiment_id']}")
        assert detail.status_code == 200
        replay = detail.json()["results"]
        assert replay["quantity_results"] == stored["quantity_results"]
        assert replay["observables_provenance"] == stored["observables_provenance"]
        assert replay["reaction_identity_records"] == stored["reaction_identity_records"]


def test_theories_run_persists_theory_run_history() -> None:
    with _client() as client:
        resp = client.post(
            "/api/physics/theories/run",
            json={
                "conditions": {"temperature": 300.0, "loading_ratio": 0.9},
                "persist_session_id": "test-persist-session",
                "persist_source": SOURCE_AUTO_PERSIST,
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["contract_version"].endswith("-science-gate-1")
        persistence = (data.get("analytics_transparency") or {}).get("persistence") or {}
        assert persistence.get("experiment_id")
        assert persistence.get("theory_run_id")

        history = client.get("/api/analytics/theory-run-history")
        assert history.status_code == 200
        body = history.json()
        assert body["schema"] == "lenr-theory-run-history-v1"
        assert body["is_empirical_confidence"] is False
        assert body["curated_edge_strength_unchanged"] is True
        assert body["n_runs"] >= 1
        assert body["per_theory"]
        assert body["score_field"] == "final_score_preferred"
        listed = client.get(
            "/api/analytics/experiments",
            params={"session_id": "other-session", "include_baseline": True, "limit": 50},
        )
        match = next(
            row
            for row in listed.json()["experiments"]
            if row["id"] == persistence["experiment_id"]
        )
        scores = (match.get("results") or {}).get("pipeline_scores") or {}
        assert scores
        sample = next(iter(scores.values()))
        assert sample.get("final_score") is not None
        assert sample.get("score") is not None
        assert sample.get("score_formula") == "five_factor_gm_x_claim_tier"
        assert sample.get("parameter_sensitivity") == 0.5
        theory_id = next(iter(scores))
        overlay = body["per_theory"][theory_id]
        assert "mean_final_score" in overlay
        assert "mean_weighted_score" in overlay
        assert "ci_lo" in overlay
        assert "ci_hi" in overlay
        assert overlay["ci_method"] == "percentile_2.5_97.5"
        assert body["score_formula"] == "five_factor_gm_x_claim_tier"
        assert "by_source_class" in body
        assert body["skip_sensitivity_note"]


def test_coupled_run_persists_experiment_and_final_score() -> None:
    with _client() as client:
        resp = client.post(
            "/api/analytics/theories/run-coupled",
            json={
                "conditions": {"temperature": 300.0, "loading_ratio": 0.9},
                "enabled_theories": ["electron_screening"],
                "persist_session_id": "test-coupled-persist",
                "persist_source": SOURCE_AUTO_PERSIST,
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "contributions" in data
        assert "combined_enhancement" in data
        persistence = (data.get("analytics_transparency") or {}).get("persistence") or {}
        assert persistence.get("experiment_id")
        assert persistence.get("theory_run_id")

        listed = client.get(
            "/api/analytics/experiments",
            params={"session_id": "other-session", "include_baseline": True, "limit": 50},
        )
        match = next(
            row
            for row in listed.json()["experiments"]
            if row["id"] == persistence["experiment_id"]
        )
        scores = (match.get("results") or {}).get("pipeline_scores") or {}
        assert "electron_screening" in scores
        assert scores["electron_screening"].get("final_score") is not None
        assert scores["electron_screening"].get("score_formula") == "five_factor_gm_x_claim_tier"


def test_theory_graph_edges_unchanged_by_history() -> None:
    with _client() as client:
        graph = client.get("/api/analytics/theory-graph")
        history = client.get("/api/analytics/theory-run-history")
        assert graph.status_code == 200
        assert history.status_code == 200
        graph_body = graph.json()
        history_body = history.json()
        assert "edges" in graph_body
        assert history_body["curated_edge_strength_unchanged"] is True
        for edge in graph_body["edges"]:
            assert "strength" in edge


def test_simulate_persists_campaign_provenance_on_success() -> None:
    payload = _base_payload()
    payload.update(
        {
            "campaign_preset": "literature_grid",
            "campaign_tag": "literature:miles-1993",
            "literature_id": "miles-1993",
            "claim_tag": "EMP",
            "open_question_ids": ["EQ-OPEN-YIELD-01", "EQ-OPEN-RAD-01"],
        }
    )
    with _client() as client:
        resp = client.post("/api/unified/simulate", json=payload)
        assert resp.status_code == 200
        data = resp.json()
        assert data["contract_version"].endswith("-science-gate-1")
        assert data["open_questions"]["lenr_proved"] is False
        persistence = (data.get("analytics_transparency") or {}).get("persistence") or {}
        listed = client.get(
            "/api/analytics/experiments",
            params={"session_id": "other-session", "include_baseline": True, "limit": 100},
        )
        match = next(row for row in listed.json()["experiments"] if row["id"] == persistence["experiment_id"])
        assert match["name"] == "Campaign literature:miles-1993"
        params = match.get("parameters") or {}
        assert params["campaign_preset"] == "literature_grid"
        assert params["tag"] == "literature:miles-1993"
        assert params["literature_id"] == "miles-1993"
        assert params["claim_tag"] == "EMP"
        assert params["open_question_ids"] == ["EQ-OPEN-YIELD-01", "EQ-OPEN-RAD-01"]
        stats = client.get(
            "/api/analytics/stats",
            params={"session_id": "other-session", "include_baseline": True},
        )
        assert stats.status_code == 200
        counts = stats.json().get("openQuestionCounts") or {}
        assert counts.get("EQ-OPEN-YIELD-01", 0) >= 1
        assert counts.get("EQ-OPEN-RAD-01", 0) >= 1


def _experiment_by_id(client: TestClient, experiment_id: str) -> dict:
    detail = client.get(f"/api/analytics/experiments/{experiment_id}")
    assert detail.status_code == 200
    return detail.json()


def test_simulate_persist_keeps_missing_temperature_and_pressure_missing() -> None:
    session_id = f"missing-tp-{uuid.uuid4().hex}"
    payload = {
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "lattice": {"loading_ratio": 0.9},
        "time_steps": 10,
        "total_time": 1.0,
        "persist_session_id": session_id,
        "persist_source": SOURCE_AUTO_PERSIST,
    }
    with _client() as client:
        resp = client.post("/api/unified/simulate", json=payload)
        assert resp.status_code == 200
        persistence = (resp.json().get("analytics_transparency") or {}).get("persistence") or {}
        experiment_id = persistence.get("experiment_id")
        assert experiment_id
        try:
            stored = _experiment_by_id(client, experiment_id)
            assert stored["temperature_k"] is None
            assert stored["pressure_bar"] is None
            listed = client.get(
                "/api/analytics/experiments",
                params={"session_id": session_id, "include_baseline": False, "limit": 50},
            )
            row = next(item for item in listed.json()["experiments"] if item["id"] == experiment_id)
            assert row["temperature_k"] is None
            assert row["pressure_bar"] is None
        finally:
            client.delete(f"/api/analytics/experiments/{experiment_id}")


def test_simulate_persist_stores_supplied_temperature_and_pressure() -> None:
    session_id = f"supplied-tp-{uuid.uuid4().hex}"
    payload = _base_payload()
    payload["persist_session_id"] = session_id
    payload["environmental"] = {"temperature": 320.0, "pressure": 202650.0}
    with _client() as client:
        resp = client.post("/api/unified/simulate", json=payload)
        assert resp.status_code == 200
        persistence = (resp.json().get("analytics_transparency") or {}).get("persistence") or {}
        experiment_id = persistence.get("experiment_id")
        assert experiment_id
        try:
            stored = _experiment_by_id(client, experiment_id)
            assert stored["temperature_k"] == 320.0
            assert stored["pressure_bar"] == 2.0265
        finally:
            client.delete(f"/api/analytics/experiments/{experiment_id}")


def test_theory_pipeline_persist_keeps_missing_pressure_missing() -> None:
    session_id = f"theory-missing-p-{uuid.uuid4().hex}"
    with _client() as client:
        resp = client.post(
            "/api/physics/theories/run",
            json={
                "conditions": {"temperature": 300.0, "loading_ratio": 0.9},
                "persist_session_id": session_id,
                "persist_source": SOURCE_AUTO_PERSIST,
            },
        )
        assert resp.status_code == 200
        persistence = (resp.json().get("analytics_transparency") or {}).get("persistence") or {}
        experiment_id = persistence.get("experiment_id")
        assert experiment_id
        try:
            stored = _experiment_by_id(client, experiment_id)
            assert stored["temperature_k"] == 300.0
            assert stored["pressure_bar"] is None
        finally:
            client.delete(f"/api/analytics/experiments/{experiment_id}")


def test_analytics_create_keeps_omitted_temperature_and_pressure_missing() -> None:
    session_id = f"create-missing-tp-{uuid.uuid4().hex}"
    with _client() as client:
        created = client.post(
            "/api/analytics/experiments",
            json={
                "name": "stored run without conditions",
                "experiment_type": "unified_theory",
                "session_id": session_id,
                "material": "palladium",
            },
        )
        assert created.status_code == 201
        body = created.json()
        experiment_id = body["id"]
        try:
            assert body["temperature_k"] is None
            assert body["pressure_bar"] is None
            stored = _experiment_by_id(client, experiment_id)
            assert stored["temperature_k"] is None
            assert stored["pressure_bar"] is None
        finally:
            client.delete(f"/api/analytics/experiments/{experiment_id}")


def test_pack_import_keeps_missing_temperature_and_pressure_missing(tmp_path) -> None:
    import asyncio
    import json

    from app.core.database import db_manager
    from app.models.database_models import Experiment
    from app.services.reviewer_pack import import_pack_rows, write_pack

    session_id = f"pack-missing-tp-{uuid.uuid4().hex}"
    with _client() as client:
        created = client.post(
            "/api/analytics/experiments",
            json={
                "name": "pack row without conditions",
                "experiment_type": "unified_theory",
                "session_id": session_id,
                "material": "palladium",
                "temperature_k": None,
                "pressure_bar": None,
            },
        )
        assert created.status_code == 201
        experiment_id = created.json()["id"]
        copy_id = str(uuid.uuid4())
        try:
            async def _round_trip():
                async with db_manager.session() as session:
                    row = await session.get(Experiment, experiment_id)
                    write_pack(tmp_path / experiment_id, [row], [])
                pack = tmp_path / experiment_id
                line = json.loads((pack / "experiments.jsonl").read_text(encoding="utf-8"))
                assert line.get("temperature_k") is None
                assert line.get("pressure_bar") is None
                (pack / "experiments.jsonl").write_text(
                    json.dumps({**line, "id": copy_id}) + "\n",
                    encoding="utf-8",
                )
                async with db_manager.session() as session:
                    await import_pack_rows(session, pack)
                    restored = await session.get(Experiment, copy_id)
                    return restored.temperature_k, restored.pressure_bar

            temperature_k, pressure_bar = asyncio.run(_round_trip())
            assert temperature_k is None
            assert pressure_bar is None
        finally:
            client.delete(f"/api/analytics/experiments/{experiment_id}")
            client.delete(f"/api/analytics/experiments/{copy_id}")

