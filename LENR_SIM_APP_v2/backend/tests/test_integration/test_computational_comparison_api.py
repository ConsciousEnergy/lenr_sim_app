"""Computational comparison route contract."""
import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.integration


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def test_computational_comparison_route_returns_grouped_table() -> None:
    resp = _client().get("/api/physics/computational-comparison")
    assert resp.status_code == 200
    body = resp.json()
    assert body["schema"] == "computational-comparison-table-v1"
    assert body["lenr_proved"] is False
    assert body["ranking"] is None
    assert body["kind"] == "model_comparison"
    copper = next(
        block for block in body["conditions"] if block["condition"]["id"] == "copper_control"
    )
    assert copper["rows"][0]["substitute_pd"] is False
    ambient = next(
        block for block in body["conditions"] if block["condition"]["id"] == "pd_d_ambient"
    )
    withheld = [
        row for row in ambient["rows"] if row.get("depends_on_solver_branch")
    ]
    assert withheld
    assert all(row["usable_for_comparison"] is False for row in withheld)
    assert all(row["ranked"] is False for row in withheld)
