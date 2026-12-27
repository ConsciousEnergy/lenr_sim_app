"""Name the observation window behind a reported collapse-peak rate.

Startup maximum, per-cycle statistic, and integrated count stay separate.
Cycle count changes the window; a longer search can select a different peak.
Amplitude sensitivity of a negligible extrapolated rate is numerical, not
detectable production.
"""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Sequence


def _finite(value: Any) -> Optional[float]:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if number != number:  # NaN
        return None
    return number


def _cycle_peaks(
    timeline: Sequence[Mapping[str, Any]], num_cycles: int
) -> List[Dict[str, Any]]:
    cycles = max(int(num_cycles), 1)
    buckets: List[List[float]] = [[] for _ in range(cycles)]
    for point in timeline:
        enhancement = _finite(point.get("enhancement"))
        if enhancement is None:
            continue
        normalized = _finite(point.get("normalized_time"))
        if normalized is None:
            continue
        index = min(int(normalized * cycles), cycles - 1)
        if normalized >= 1.0:
            index = cycles - 1
        buckets[index].append(enhancement)
    peaks: List[Dict[str, Any]] = []
    for cycle_index, values in enumerate(buckets, start=1):
        peaks.append(
            {
                "cycle": cycle_index,
                "peak_enhancement": max(values) if values else None,
                "sample_count": len(values),
            }
        )
    return peaks


def build_rate_observation_window(
    *,
    num_cycles: int,
    simulated_duration_s: float,
    timeline: Sequence[Mapping[str, Any]],
    peak_enhancement: Optional[float],
    rate_block: Optional[Mapping[str, Any]] = None,
    open_questions: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    rate = dict((rate_block or {}).get("rate") or {})
    rate_value = _finite(rate.get("rate_per_m3_s"))
    log10_rate = _finite((rate.get("provenance") or {}).get("log10_rate_per_m3_s"))
    cycle_peaks = _cycle_peaks(timeline, num_cycles)
    startup = cycle_peaks[0] if cycle_peaks else {"cycle": 1, "peak_enhancement": None}
    later = [row["peak_enhancement"] for row in cycle_peaks if row["peak_enhancement"] is not None]
    events = dict(((open_questions or {}).get("when") or {}).get("active_expected_events") or {})
    integrated_status = events.get("status") or "unavailable"
    negligible = False
    if log10_rate is not None:
        negligible = log10_rate < -20.0
    elif rate_value is not None:
        negligible = abs(rate_value) < 1e-20

    return {
        "num_cycles": int(num_cycles),
        "simulated_duration_s": float(simulated_duration_s),
        "evaluated_at": "collapse_peak",
        "selected_peak": {
            "kind": "global_peak_over_observation_window",
            "enhancement_factor": _finite(peak_enhancement),
            "rate_per_m3_s": rate_value,
            "log10_rate_per_m3_s": log10_rate,
            "rate_status": rate.get("rate_status"),
        },
        "startup_maximum": {
            "kind": "first_cycle_timeline_peak_enhancement",
            "cycle": startup.get("cycle", 1),
            "peak_enhancement": startup.get("peak_enhancement"),
            "note": "Startup maximum is the first-cycle timeline peak, not an integrated count.",
        },
        "per_cycle_statistic": {
            "kind": "per_cycle_timeline_peak_enhancement",
            "cycles": cycle_peaks,
            "max_of_cycle_peaks": max(later) if later else None,
        },
        "integrated_count": {
            "kind": "expected_events",
            "status": integrated_status,
            "n_events": events.get("n_events"),
            "log10_n_events": events.get("log10_n_events"),
            "note": (
                "Integrated count needs active volume, duty, and the named "
                "window. It is not the peak rate."
            ),
        },
        "negligible_extrapolated_rate": negligible,
        "amplitude_sensitivity_note": (
            "A +/-1% drive-amplitude change can move a negligible extrapolated "
            "software-scenario rate by orders of magnitude. That ratio is "
            "numerical sensitivity, not detectable production."
        ),
        "cycle_count_note": (
            "Changing acoustic cycles changes the observation window. The "
            "selected global peak is not comparable across windows unless the "
            "window is named."
        ),
    }
