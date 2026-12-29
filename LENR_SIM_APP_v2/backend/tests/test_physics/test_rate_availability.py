"""Unavailable rates serialize as null. Justified zeros stay numeric."""

from __future__ import annotations

from app.physics_engine.rate_availability import (
    rate_availability,
    serialized_rate_per_m3_s,
)


def test_unsupported_channel_serializes_as_null() -> None:
    assert (
        serialized_rate_per_m3_s(
            {
                "rate_status": "unsupported_channel",
                "rate_per_m3_s": 0.0,
                "provenance": {"rate_value_status": "unsupported"},
            }
        )
        is None
    )


def test_underflow_zero_stays_numeric() -> None:
    assert (
        serialized_rate_per_m3_s(
            {
                "rate_status": "computed",
                "rate_per_m3_s": 0.0,
                "provenance": {
                    "rate_value_status": "underflow",
                    "log10_rate_per_m3_s": -400.0,
                },
            }
        )
        == 0.0
    )


def test_invalid_value_is_not_reported_as_computed() -> None:
    verdict = rate_availability(
        {
            "rate_status": "computed",
            "rate_per_m3_s": float("nan"),
            "provenance": {"rate_value_status": "finite"},
        }
    )
    assert verdict["available"] is False
    assert verdict["status"] != "computed"
    assert verdict["status"] == "invalid"
