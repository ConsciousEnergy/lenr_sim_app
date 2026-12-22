"""Drive cycles convert to seconds before any consumer of simulation time."""
from __future__ import annotations

import pytest

from app.physics_engine.bubble_simulated_duration import simulated_duration_s


@pytest.mark.parametrize(
    "cycles,frequency_hz,seconds",
    [
        (1, 20_000.0, 5.0e-5),
        (2, 20_000.0, 1.0e-4),
        (2, 25_000.0, 8.0e-5),
    ],
)
def test_cycles_and_frequency_give_seconds(cycles, frequency_hz, seconds) -> None:
    assert simulated_duration_s(cycles, frequency_hz) == pytest.approx(seconds)


def test_two_cycles_at_20_khz_are_not_two_seconds() -> None:
    assert simulated_duration_s(2, 20_000.0) != 2.0
