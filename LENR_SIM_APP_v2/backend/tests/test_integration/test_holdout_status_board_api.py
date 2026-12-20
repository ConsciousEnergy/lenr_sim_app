"""Contract: holdout status board endpoint keeps honesty locks."""

from fastapi.testclient import TestClient


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def test_holdout_status_board_endpoint_fields() -> None:
    with _client() as client:
        response = client.get("/api/analytics/holdout-status-board")
    assert response.status_code == 200
    body = response.json()
    assert body["schema"] == "lenr-holdout-status-board-v1"
    assert body["n_rows"] == 19
    assert len(body["rows"]) == 19
    assert body["n_computable_holdout"] == 0
    assert body["verdict"] == "insufficient_holdout_data"
    assert body["lenr_proved"] is False
    assert body["closes_eq_open"] is False
    assert body["is_experimental_proof"] is False
    assert all(v == "OPEN" for v in body["eq_open_status"].values())
    assert body["live_endpoint"] == "GET /api/analytics/holdout-status-board"
    partitions = {row["partition"] for row in body["rows"]}
    assert partitions == {"train", "holdout", "excluded"}
    statuses = {row["residual_status"] for row in body["rows"]}
    assert statuses <= {
        "not_measured",
        "seed_scale_q_not_a_measurement",
        "missing_sigma_q",
        "computed",
    }
    holdout_ids = {
        "fleischmann-pons-1989",
        "spawar-cr39-2007",
        "spawar-dpf-2009",
        "taleyarkhan-sonofusion-2002",
        "berlinguette-arpa-e-2019",
    }
    shown_holdout = {
        row["literature_id"] for row in body["rows"] if row["partition"] == "holdout"
    }
    assert shown_holdout == holdout_ids
    assert all(row["z"] is None for row in body["rows"] if row["partition"] == "holdout")
    assert "not a null result about nature" in body["honesty"]
    assert "not a positive LENR result" in body["honesty"]
