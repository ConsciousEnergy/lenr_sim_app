"""Reviewer holdout status board: 19 typed rows, verdict insufficient_holdout_data."""

from __future__ import annotations

from app.data.dataset_io import literature_records
from app.data.holdout_split import (
    frozen_assignments,
    holdout_null_residual_report,
    partition_ids,
)
from app.data.holdout_status_board import (
    BOARD_SCHEMA,
    TYPED_RESIDUAL_STATUSES,
    holdout_status_board,
)


def test_status_board_covers_all_nineteen_baseline_rows() -> None:
    board = holdout_status_board()
    source_ids = [row["literature_id"] for row in literature_records()]
    assert board["schema"] == BOARD_SCHEMA
    assert board["n_rows"] == 19
    assert len(source_ids) == 19
    assert [row["literature_id"] for row in board["rows"]] == source_ids
    assert board["n_train"] + board["n_holdout"] + board["n_excluded"] == 19
    assert set(board["train_ids"]) == set(partition_ids("train"))
    assert set(board["holdout_ids"]) == set(partition_ids("holdout"))
    assert set(board["excluded_ids"]) == set(partition_ids("excluded"))


def test_status_board_partitions_match_frozen_split() -> None:
    board = holdout_status_board()
    assignments = frozen_assignments()
    for row in board["rows"]:
        frozen = assignments[row["literature_id"]]
        assert row["partition"] == frozen["partition"]
        assert row["lab_id"] == frozen["lab_id"]
        assert row["experiment_id"] == frozen["experiment_id"]
        assert row["excluded_by"] == frozen["excluded_by"]
        assert row["partition"] in {"train", "holdout", "excluded"}


def test_status_board_typed_residual_statuses_and_holdout_verdict() -> None:
    board = holdout_status_board()
    report = holdout_null_residual_report()
    assert board["verdict"] == "insufficient_holdout_data"
    assert board["n_computable_holdout"] == 0
    assert report["n_computable"] == 0
    assert report["verdict"] == board["verdict"]
    holdout_by_id = {row["literature_id"]: row for row in report["residuals"]}
    for row in board["rows"]:
        assert row["residual_status"] in TYPED_RESIDUAL_STATUSES
        if row["partition"] == "holdout":
            assert row["residual_status"] == holdout_by_id[row["literature_id"]]["status"]
            assert row["used_in_holdout_verdict"] is False
            assert row["z"] is None


def test_status_board_does_not_treat_seed_watts_as_measurements() -> None:
    board = {row["literature_id"]: row for row in holdout_status_board()["rows"]}
    fleischmann = board["fleischmann-pons-1989"]
    assert fleischmann["partition"] == "holdout"
    assert fleischmann["q_is_seed_scale"] is True
    assert fleischmann["residual_status"] == "seed_scale_q_not_a_measurement"
    berlinguette = board["berlinguette-arpa-e-2019"]
    assert berlinguette["partition"] == "holdout"
    assert berlinguette["q_obs_w"] == 0.0
    assert berlinguette["q_is_seed_scale"] is True
    assert berlinguette["residual_status"] == "seed_scale_q_not_a_measurement"


def test_status_board_holdout_missing_heat_stays_not_measured() -> None:
    board = {row["literature_id"]: row for row in holdout_status_board()["rows"]}
    for literature_id in (
        "spawar-cr39-2007",
        "spawar-dpf-2009",
        "taleyarkhan-sonofusion-2002",
    ):
        assert board[literature_id]["partition"] == "holdout"
        assert board[literature_id]["residual_status"] == "not_measured"
        assert board[literature_id]["q_obs_w"] is None


def test_status_board_does_not_invent_sigma_q_from_instrument_floors() -> None:
    board = {row["literature_id"]: row for row in holdout_status_board()["rows"]}
    mckubre = board["mckubre-sri-p13-p14-1992"]
    assert mckubre["partition"] == "train"
    assert mckubre["residual_status"] == "seed_scale_q_not_a_measurement"
    assert mckubre["sigma_q_w"] is None
    deninno = board["deninno-tid-1995"]
    assert deninno["residual_status"] == "seed_scale_q_not_a_measurement"
    assert deninno["q_is_seed_scale"] is True


def test_status_board_miles_train_row_stays_out_of_holdout_verdict() -> None:
    board = holdout_status_board()
    miles = next(row for row in board["rows"] if row["literature_id"] == "miles-1993")
    assert miles["partition"] == "train"
    assert miles["used_in_holdout_verdict"] is False
    assert miles["z"] is None
    assert board["n_computable_holdout"] == 0
    assert "miles-1993" not in board["holdout_ids"]


def test_status_board_honesty_locks() -> None:
    board = holdout_status_board()
    assert board["lenr_proved"] is False
    assert board["is_experimental_proof"] is False
    assert board["closes_eq_open"] is False
    assert set(board["eq_open_status"].values()) == {"OPEN"}
    assert board["assignments_sha256"] == (
        "3ca1037e5c8ad318bfe6c889761c4e451c416ff1974dedde7369dbf7572209f9"
    )
    honesty = board["honesty"]
    assert "not a null result about nature" in honesty
    assert "not a positive LENR result" in honesty
    assert "insufficient_holdout_data" in honesty
    train_labs = {row["lab_id"] for row in board["rows"] if row["partition"] == "train"}
    holdout_labs = {
        row["lab_id"] for row in board["rows"] if row["partition"] == "holdout"
    }
    assert train_labs.isdisjoint(holdout_labs)
