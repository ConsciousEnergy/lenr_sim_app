"""Typed quantity_results block: unavailable, zero, underflow, and lineage."""
from __future__ import annotations

import math

from app.physics_engine.open_questions import observations_from_obj
from app.physics_engine.quantity_results import (
    SCHEMA,
    SEMANTICS_REVISION,
    build_quantity_results,
)
from app.physics_engine.rate_availability import rates_equal_in_log_space, typed_status_for_rate


def _bare(*, rate, log10, value_status, rate_status="computed"):
    return {
        "rate_status": rate_status,
        "rate_per_m3_s": rate,
        "model_id": "bare-model",
        "provenance": {
            "log10_rate_per_m3_s": log10,
            "rate_value_status": value_status,
        },
    }


def test_missing_engine_is_unavailable_without_legacy_fallback() -> None:
    block = build_quantity_results(
        rate_block={},
        observables={"reaction_rate": 1.23e-10},
        engine_failed=True,
        execution_id="exec-r01",
    )
    rate = block["quantities"]["reaction_rate"]
    assert block["schema"] == SCHEMA
    assert block["semantics_revision"] == SEMANTICS_REVISION
    assert rate["value"] is None
    assert rate["log10_value"] is None
    assert rate["status"] == "unavailable"
    assert rate["eligible_for_comparison"] is False
    assert block["used_legacy_fallback"] is False


def test_tiny_finite_rate_keeps_log10() -> None:
    rate = 3.162277660168379e-236
    log10 = math.log10(rate)
    block = build_quantity_results(
        rate_block={"bare_reference": _bare(rate=rate, log10=log10, value_status="finite")},
        execution_id="exec-r02",
    )
    entry = block["quantities"]["reaction_rate"]
    assert entry["status"] == "finite"
    assert entry["value"] == rate
    assert rates_equal_in_log_space(entry["log10_value"], log10)


def test_underflow_keeps_finite_log_and_null_value() -> None:
    block = build_quantity_results(
        rate_block={
            "bare_reference": _bare(rate=0.0, log10=-400.0, value_status="underflow")
        },
        execution_id="exec-r03",
    )
    entry = block["quantities"]["reaction_rate"]
    assert entry["status"] == "underflow"
    assert entry["value"] is None
    assert entry["log10_value"] == -400.0
    assert entry["eligible_for_comparison"] is True


def test_exact_zero_stays_zero() -> None:
    block = build_quantity_results(
        rate_block={
            "bare_reference": _bare(rate=0.0, log10=None, value_status="exact_zero")
        },
        execution_id="exec-zero",
    )
    entry = block["quantities"]["reaction_rate"]
    assert entry["status"] == "exact_zero"
    assert entry["value"] == 0.0
    assert typed_status_for_rate(
        _bare(rate=0.0, log10=None, value_status="exact_zero")
    ) == "exact_zero"


def test_observation_lineage_survives_obs_keys() -> None:
    lineage = {
        "excess_power_W": {"import_source": "Simulated", "source_id": "run-1"},
    }
    pulled = observations_from_obj({"excess_power_W": 1.0, "observation_lineage": lineage})
    assert pulled["observation_lineage"] == lineage
