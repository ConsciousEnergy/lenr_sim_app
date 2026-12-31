"""Experiment coverage route contract."""
from fastapi.testclient import TestClient

pytestmark = __import__("pytest").mark.integration


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def test_experiment_coverage_route_is_read_only_and_honest() -> None:
    resp = _client().get("/api/physics/experiment-coverage")
    assert resp.status_code == 200
    body = resp.json()
    assert body["schema"] == "experiment-coverage-v1"
    assert body["lenr_proved"] is False
    assert body["closes_eq_open"] is False
    assert body["eq_open_status"] == "OPEN"
    assert body["label"] == "Recommended, provisional"
    assert body["completeness"]["complete"] is True
    assert body["record_template"]["frozen_before_observation"] is True
    assert any(row["id"] == "COV-HEHEAT" for row in body["rows"])
