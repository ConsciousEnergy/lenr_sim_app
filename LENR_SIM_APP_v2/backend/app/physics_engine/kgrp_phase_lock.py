"""Phase-lock evidence checks for the KG-RP diagnostic.

A discrete Fourier peak on a short radius trace is not a lock. These checks
record endpoint convention, trace length, nearby tones, forced periodic
motion, drifting phase, and zero-padding. Until a later lock policy is
chosen, every current record stays ``insufficient_evidence``. ``is_locked``
stays false. The peak bin remains a diagnostic.

This module does not change Rayleigh-Plesset or Keller-Miksis dynamics,
the 0.3 Mach switch, or the default pressure law. ``lenr_proved`` stays false.
"""
from __future__ import annotations

from typing import Any, Dict, Optional

import numpy as np

PHASE_LOCK_STATUS_INSUFFICIENT = "insufficient_evidence"
LOCK_POLICY = "unresolved_pending_owner_choice"
# Current product traces use 50 enhancement-timeline samples and 1-4 cycles.
SHORT_TRACE_SAMPLE_LIMIT = 50
SHORT_TRACE_CYCLE_LIMIT = 4.0
NEARBY_TONE_RELATIVE_HEIGHT = 0.5
PHASE_DRIFT_LIMIT_RAD = float(np.pi / 2.0)


def _peak_frequency_hz(signal: np.ndarray, dt: float) -> float:
    if signal.size < 4 or dt <= 0:
        return 0.0
    detrended = signal - np.mean(signal)
    spectrum = np.abs(np.fft.rfft(detrended))
    freqs = np.fft.rfftfreq(signal.size, d=dt)
    if spectrum.size <= 1:
        return 0.0
    peak = int(np.argmax(spectrum[1:]) + 1)
    return float(freqs[peak])


def _bin_spacing_hz(sample_count: int, dt: float) -> float:
    if sample_count < 2 or dt <= 0:
        return 0.0
    return float(1.0 / (sample_count * dt))


def _check(name: str, passed: bool, detail: str, **extra: Any) -> Dict[str, Any]:
    row = {"name": name, "passed": bool(passed), "detail": detail}
    row.update(extra)
    return row


def _endpoint_convention_check(
    time_series: np.ndarray, radius_series: np.ndarray, dt: float
) -> Dict[str, Any]:
    peak_both = _peak_frequency_hz(radius_series, dt)
    if radius_series.size < 5:
        return _check(
            "endpoint_conventions",
            False,
            "Too few samples to compare endpoint conventions.",
            peak_with_endpoints_hz=peak_both,
        )
    dt_drop = float(np.mean(np.diff(time_series[:-1])))
    peak_drop_last = _peak_frequency_hz(radius_series[:-1], dt_drop)
    endpoints_match = abs(float(radius_series[0]) - float(radius_series[-1])) <= (
        1e-9 * max(abs(float(radius_series[0])), 1e-30)
    )
    disagree = abs(peak_both - peak_drop_last) > max(_bin_spacing_hz(radius_series.size, dt), 1.0)
    return _check(
        "endpoint_conventions",
        not disagree,
        (
            "Endpoint convention is recorded as a diagnostic. Including or "
            "dropping an endpoint can move the peak bin. Agreement does "
            "not establish a lock."
        ),
        peak_with_endpoints_hz=peak_both,
        peak_without_last_sample_hz=peak_drop_last,
        first_and_last_radius_match=bool(endpoints_match),
        peak_moved_when_endpoint_dropped=bool(disagree),
    )


def _trace_length_check(
    sample_count: int, duration_s: float, drive_frequency_hz: float, dt: float,
    lock_tolerance: float,
) -> Dict[str, Any]:
    cycles = float(duration_s * drive_frequency_hz) if drive_frequency_hz > 0 else 0.0
    spacing = _bin_spacing_hz(sample_count, dt)
    required = float(lock_tolerance * max(drive_frequency_hz, 0.0))
    short = sample_count <= SHORT_TRACE_SAMPLE_LIMIT or cycles <= SHORT_TRACE_CYCLE_LIMIT
    unresolved = spacing > required if required > 0 else True
    return _check(
        "trace_length",
        (not short) and (not unresolved),
        (
            "Current 1-4 cycle and 50-sample traces cannot resolve detuning at "
            "the lock tolerance. A longer record is still unresolved until a "
            "lock policy is chosen."
        ),
        sample_count=int(sample_count),
        estimated_cycles=cycles,
        bin_spacing_hz=spacing,
        lock_tolerance_hz=required,
        short_record=bool(short),
        bin_spacing_exceeds_tolerance=bool(unresolved),
    )


def _nearby_tone_check(radius_series: np.ndarray, dt: float) -> Dict[str, Any]:
    if radius_series.size < 4 or dt <= 0:
        return _check("unresolved_nearby_tones", False, "Too few samples to rank tones.")
    detrended = radius_series - np.mean(radius_series)
    spectrum = np.abs(np.fft.rfft(detrended))
    if spectrum.size <= 2:
        return _check("unresolved_nearby_tones", False, "Spectrum has no competing tone.")
    ranked = np.argsort(spectrum[1:])[::-1] + 1
    peak = int(ranked[0])
    runner = int(ranked[1])
    peak_height = float(spectrum[peak])
    runner_height = float(spectrum[runner])
    relative = runner_height / peak_height if peak_height > 0 else 1.0
    unresolved = relative >= NEARBY_TONE_RELATIVE_HEIGHT
    freqs = np.fft.rfftfreq(radius_series.size, d=dt)
    return _check(
        "unresolved_nearby_tones",
        not unresolved,
        (
            "Nearby tones are recorded as a diagnostic. An unresolved neighbour "
            "cannot support a lock, and a separated peak still is not a lock."
        ),
        peak_bin_hz=float(freqs[peak]),
        nearby_bin_hz=float(freqs[runner]),
        nearby_relative_height=relative,
        nearby_tone_unresolved=bool(unresolved),
    )


def _forced_periodic_check(
    time_series: np.ndarray, radius_series: np.ndarray, drive_frequency_hz: float
) -> Dict[str, Any]:
    if time_series.size < 4 or drive_frequency_hz <= 0:
        return _check(
            "forced_periodic_motion",
            False,
            "Forced-response null was not run.",
            forced_response_null="not_run",
        )
    drive = np.sin(2.0 * np.pi * drive_frequency_hz * time_series)
    radius = radius_series - np.mean(radius_series)
    denom = float(np.linalg.norm(radius) * np.linalg.norm(drive))
    corr = float(np.dot(radius, drive) / denom) if denom > 0 else 0.0
    return _check(
        "forced_periodic_motion",
        False,
        (
            "A driven bubble is expected to move periodically with the drive. "
            "A detuning sweep against a forced-response null is required before "
            "any lock claim. That sweep is not part of this diagnostic."
        ),
        drive_correlation=corr,
        forced_response_null="not_run",
    )


def _drifting_phase_check(
    time_series: np.ndarray, radius_series: np.ndarray, drive_frequency_hz: float
) -> Dict[str, Any]:
    if time_series.size < 8 or drive_frequency_hz <= 0:
        return _check("drifting_phase", False, "Too few samples to estimate relative phase.")
    radius = radius_series - np.mean(radius_series)
    analytic = np.fft.ifft(np.fft.fft(radius) * _hilbert_multiplier(radius.size))
    bubble_phase = np.unwrap(np.angle(analytic))
    drive_phase = 2.0 * np.pi * drive_frequency_hz * time_series
    relative = np.unwrap(bubble_phase - drive_phase)
    transient = max(int(0.25 * relative.size), 1)
    tail = relative[transient:]
    span = float(np.max(tail) - np.min(tail)) if tail.size else float("inf")
    drifting = span > PHASE_DRIFT_LIMIT_RAD
    return _check(
        "drifting_phase",
        not drifting,
        (
            "Relative phase after the leading transient is recorded. Bounded "
            "phase on one short record is not a lock. Reproducibility and a "
            "detuning sweep are still required."
        ),
        relative_phase_span_rad=span,
        relative_phase_drifting=bool(drifting),
    )


def _hilbert_multiplier(n: int) -> np.ndarray:
    weights = np.zeros(n)
    if n % 2 == 0:
        weights[0] = 1.0
        weights[n // 2] = 1.0
        weights[1 : n // 2] = 2.0
    else:
        weights[0] = 1.0
        weights[1 : (n + 1) // 2] = 2.0
    return weights


def _zero_pad_check(radius_series: np.ndarray, dt: float) -> Dict[str, Any]:
    peak = _peak_frequency_hz(radius_series, dt)
    padded = np.zeros(radius_series.size * 4)
    padded[: radius_series.size] = radius_series - np.mean(radius_series)
    padded_peak = _peak_frequency_hz(padded, dt)
    return _check(
        "zero_padded_fourier_display",
        False,
        (
            "A longer or zero-padded Fourier display can move the plotted peak. "
            "That display alone cannot establish a lock."
        ),
        peak_bin_hz=peak,
        zero_padded_peak_hz=padded_peak,
        zero_padding_establishes_lock=False,
    )


def assess_phase_lock_evidence(
    time_series: np.ndarray,
    radius_series: np.ndarray,
    drive_frequency_hz: float,
    *,
    lock_tolerance: float = 0.1,
    peak_frequency_hz: Optional[float] = None,
) -> Dict[str, Any]:
    """Return insufficient-evidence diagnostics. Never claims a lock."""
    t = np.asarray(time_series, dtype=float)
    r = np.asarray(radius_series, dtype=float)
    dt = float(np.mean(np.diff(t))) if t.size >= 2 else 0.0
    duration_s = float(t[-1] - t[0]) if t.size >= 2 else 0.0
    checks = {
        "endpoint_conventions": _endpoint_convention_check(t, r, dt),
        "trace_length": _trace_length_check(
            int(t.size), duration_s, float(drive_frequency_hz), dt, float(lock_tolerance)
        ),
        "unresolved_nearby_tones": _nearby_tone_check(r, dt),
        "forced_periodic_motion": _forced_periodic_check(t, r, float(drive_frequency_hz)),
        "drifting_phase": _drifting_phase_check(t, r, float(drive_frequency_hz)),
        "zero_padded_fourier_display": _zero_pad_check(r, dt),
    }
    peak = (
        float(peak_frequency_hz)
        if peak_frequency_hz is not None
        else _peak_frequency_hz(r, dt)
    )
    return {
        "phase_lock_status": PHASE_LOCK_STATUS_INSUFFICIENT,
        "is_locked": False,
        "peak_bin_is_diagnostic": True,
        "peak_bin_hz": peak,
        "lock_policy": LOCK_POLICY,
        "evidence_checks": checks,
        "claim_limit": (
            "Insufficient evidence for phase locking. The Fourier peak bin is a "
            "diagnostic only. This result cannot support a condensate, a coherent "
            "emission pathway, or weak-force involvement."
        ),
    }


__all__ = [
    "LOCK_POLICY",
    "PHASE_LOCK_STATUS_INSUFFICIENT",
    "assess_phase_lock_evidence",
]
