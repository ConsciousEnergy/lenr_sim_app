"""Review 03 L03: paper benchmark stays separate from active expected events."""
from __future__ import annotations

import pytest

from app.physics_engine.decision_oracle import (
    TWO_BODY_LOG10_N_EVENTS,
    evaluate_determination,
)
from app.physics_engine.open_questions import build_open_questions
from app.physics_engine.paper_benchmark_budget import (
    PAPER_BENCHMARK_LABEL,
    PAPER_BENCHMARK_LOG10_N_EVENTS,
    active_expected_events,
    paper_benchmark_log10_from_terms,
    paper_benchmark_payload,
)


def test_paper_terms_specialize_to_minus_forty() -> None:
    assert paper_benchmark_log10_from_terms() == -40.0
    assert PAPER_BENCHMARK_LOG10_N_EVENTS == TWO_BODY_LOG10_N_EVENTS == -40.0
    payload = paper_benchmark_payload()
    assert payload["label"] == PAPER_BENCHMARK_LABEL
    assert payload["compact_sum"] == "23+12+5-80"
    assert payload["is_active_run"] is False
    assert payload["closes_eq_open_rate_01"] is False
    assert payload["lenr_proved"] is False


def test_raising_any_log_term_cannot_decrease_the_budget() -> None:
    base = paper_benchmark_log10_from_terms()
    for key in ("n_atoms", "attempt_hz", "time_s", "enhancement", "p_bare"):
        raised = paper_benchmark_log10_from_terms(
            {**paper_benchmark_payload()["log_terms"], key: (
                paper_benchmark_payload()["log_terms"][key] + 1
            )}
        )
        assert raised == base + 1.0


def test_active_events_require_volume_exposure_and_time() -> None:
    withheld = active_expected_events(
        rate_per_m3_s=1.0e6,
        volume_m3=None,
        time_s=10.0,
        duty_fraction=None,
    )
    assert withheld["status"] == "basis_not_supplied"
    assert withheld["n_events"] is None
    assert "volume" in withheld["missing"]
    assert "exposure" in withheld["missing"]

    computed = active_expected_events(
        rate_per_m3_s=2.0,
        volume_m3=3.0,
        time_s=4.0,
        duty_fraction=0.5,
    )
    assert computed["status"] == "computed"
    assert computed["n_events"] == pytest.approx(12.0)
    assert computed["log10_n_events"] == pytest.approx(__import__("math").log10(12.0))
    assert computed["is_paper_benchmark"] is False


def test_unsupported_rate_does_not_become_exact_zero() -> None:
    withheld = active_expected_events(
        rate_per_m3_s=0.0,
        volume_m3=1.0e-6,
        time_s=1.0e-4,
        duty_fraction=0.5,
        rate_status="unsupported_channel",
        rate_value_status="unsupported",
    )
    assert withheld["n_events"] is None
    assert withheld["log10_n_events"] is None
    assert withheld["status"] == "unsupported_channel"


def test_underflow_retains_log_count() -> None:
    computed = active_expected_events(
        rate_per_m3_s=0.0,
        volume_m3=1.0e-6,
        time_s=1.0e-4,
        duty_fraction=0.5,
        rate_status="computed",
        rate_value_status="underflow",
        log10_rate_per_m3_s=-400.0,
    )
    assert computed["status"] == "computed"
    assert computed["n_events"] is None
    assert computed["log10_n_events"] == pytest.approx(
        -400.0 + __import__("math").log10(1.0e-6)
        + __import__("math").log10(1.0e-4)
        + __import__("math").log10(0.5)
    )


def test_cycle_averaged_rate_already_includes_duty() -> None:
    computed = active_expected_events(
        rate_per_m3_s=2.0,
        volume_m3=3.0,
        time_s=4.0,
        duty_fraction=None,
        cycle_averaged=True,
    )
    assert computed["status"] == "computed"
    assert computed["n_events"] == pytest.approx(24.0)
    assert computed["exposure_kind"] == "cycle_averaged_rate_includes_duty"


def test_open_questions_keeps_paper_benchmark_beside_withheld_active_n() -> None:
    block = build_open_questions(
        route_mode="legacy_unified_model",
        rate_mode="two_body",
        rate_block={"rate": {"rate_per_m3_s": 1.0e6, "mode": "two_body"}},
        total_time=10.0,
    )
    assert block["q_statistical"]["n_events_log10_two_body"] == -40.0
    assert block["q_statistical"]["paper_benchmark_label"] == "Paper benchmark"
    assert block["when"]["two_body_reference_log10_n"] == -40.0
    assert block["when"]["active_mode_log10_n"] is None
    assert block["when"]["active_expected_events"]["status"] == "basis_not_supplied"
    assert block["determination"]["oracle_a"]["log10_n_events_two_body"] == -40.0
    assert block["determination"]["oracle_a"]["active_mode_log10_n"] is None
    assert block["q_statistical"]["id"] == "EQ-OPEN-RATE-01"
    assert "EQ-OPEN-RATE-01" in block["open_ids"]
    assert block["q_statistical"]["status"] != "CLOSED"
    assert block["lenr_proved"] is False


def test_supplied_basis_computes_active_n_without_replacing_paper_value() -> None:
    block = build_open_questions(
        route_mode="legacy_unified_model",
        rate_mode="two_body",
        rate_block={"rate": {"rate_per_m3_s": 2.0, "mode": "two_body"}},
        total_time=4.0,
        duty_fraction=0.5,
        active_volume_m3=3.0,
        time_basis_supplied=True,
    )
    events = block["when"]["active_expected_events"]
    assert events["status"] == "computed"
    assert events["n_events"] == pytest.approx(12.0)
    assert block["when"]["active_mode_log10_n"] == pytest.approx(__import__("math").log10(12.0))
    assert block["q_statistical"]["n_events_log10_two_body"] == -40.0
    assert block["determination"]["oracle_a"]["paper_benchmark_label"] == "Paper benchmark"
    assert block["determination"]["oracle_a"]["log10_n_events_two_body"] == -40.0
    assert block["lenr_proved"] is False


def test_oracle_paper_label_does_not_use_active_count() -> None:
    det = evaluate_determination(
        rate_mode="two_body",
        active_mode_log10_n=3.0,
    )
    oracle = det["oracle_a"]
    assert oracle["paper_benchmark_label"] == "Paper benchmark"
    assert oracle["log10_n_events_two_body"] == -40.0
    assert oracle["active_mode_log10_n"] == 3.0
    assert oracle["paper_benchmark"]["is_active_run"] is False
