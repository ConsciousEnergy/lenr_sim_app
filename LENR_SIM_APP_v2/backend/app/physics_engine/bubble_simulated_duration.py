"""Physical bubble-drive duration from cycles and frequency.

``num_cycles`` is a cycle count. Simulated duration in seconds is
``num_cycles / frequency_hz``. Two cycles at 20 kHz last 100 µs, not 2 s.
"""
from __future__ import annotations

import math
from typing import Optional


def simulated_duration_s(num_cycles: float, frequency_hz: float) -> Optional[float]:
    """Return drive duration in seconds, or None when the inputs are unusable."""
    try:
        cycles = float(num_cycles)
        frequency = float(frequency_hz)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(cycles) or not math.isfinite(frequency):
        return None
    if cycles <= 0.0 or frequency <= 0.0:
        return None
    return cycles / frequency
