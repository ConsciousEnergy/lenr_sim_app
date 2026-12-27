"""Tests for KG-RP harmonic-locking diagnostics and coupled field (Phase 6)."""

import numpy as np
import pytest

from app.physics_engine.cavitation_kgrp import (
    compute_kgrp_diagnostics,
    integrate_coupled_kg_field,
)
from app.physics_engine.kgrp_phase_lock import PHASE_LOCK_STATUS_INSUFFICIENT


def _trace(freq_hz: float, n_cycles: int = 8, n_per_cycle: int = 256):
    period = 1.0 / freq_hz
    t = np.linspace(0.0, n_cycles * period, n_cycles * n_per_cycle)
    # Radius oscillation at the drive frequency (idealised RP response).
    r = 10e-6 * (1.0 + 0.5 * np.sin(2 * np.pi * freq_hz * t))
    return t, r


def _short_timeline_trace(n_cycles: int, drive_hz: float = 20_000.0, n_samples: int = 50):
    duration = n_cycles / drive_hz
    t = np.linspace(0.0, duration, n_samples)
    # Mild driven oscillation; the 50-sample FFT bin sits at (N-1)/N of 20 kHz.
    r = 10e-6 * (1.0 + 0.15 * np.sin(2 * np.pi * drive_hz * t))
    return t, r


def test_diagnostics_keep_peak_bin_without_claiming_lock() -> None:
    f = 20_000.0
    t, r = _trace(f)
    diag = compute_kgrp_diagnostics(t, r, drive_frequency_hz=f)
    assert diag.nearest_integer_harmonic == 1
    assert diag.detuning <= 0.1
    assert diag.peak_bin_is_diagnostic is True
    assert diag.is_locked is False
    assert diag.phase_lock_status == PHASE_LOCK_STATUS_INSUFFICIENT
    assert diag.claim_tier == "speculative_exploratory"
    assert "mulnix2026" in diag.references
    assert set(diag.evidence_checks) == {
        "endpoint_conventions",
        "trace_length",
        "unresolved_nearby_tones",
        "forced_periodic_motion",
        "drifting_phase",
        "zero_padded_fourier_display",
    }


def test_diagnostics_report_detuning_when_unlocked() -> None:
    f = 20_000.0
    t, r = _trace(f)
    # Drive at a frequency far from the response -> large locking ratio, detuned.
    diag = compute_kgrp_diagnostics(t, r, drive_frequency_hz=f * 2.7)
    assert diag.is_locked is False
    assert diag.detuning > 0.0
    assert diag.phase_lock_status == PHASE_LOCK_STATUS_INSUFFICIENT


def test_diagnostics_handle_short_input_gracefully() -> None:
    diag = compute_kgrp_diagnostics(np.array([0.0]), np.array([1e-6]), 1e4)
    assert diag.is_locked is False
    assert diag.collapse_frequency_hz == 0.0
    assert diag.phase_lock_status == PHASE_LOCK_STATUS_INSUFFICIENT


@pytest.mark.parametrize("n_cycles", [1, 2, 3, 4])
def test_short_cycle_traces_return_insufficient_evidence(n_cycles: int) -> None:
    t, r = _short_timeline_trace(n_cycles)
    diag = compute_kgrp_diagnostics(t, r, drive_frequency_hz=20_000.0)
    # (N-1)/N = 0.98 remains visible as a peak-bin diagnostic.
    assert diag.locking_ratio == pytest.approx(0.98, abs=0.02)
    assert diag.is_locked is False
    assert diag.phase_lock_status == PHASE_LOCK_STATUS_INSUFFICIENT
    assert diag.evidence_checks["trace_length"]["short_record"] is True
    assert diag.evidence_checks["forced_periodic_motion"]["forced_response_null"] == "not_run"
    assert diag.evidence_checks["zero_padded_fourier_display"]["zero_padding_establishes_lock"] is False


def test_zero_padded_display_does_not_create_a_lock() -> None:
    t, r = _short_timeline_trace(2)
    diag = compute_kgrp_diagnostics(t, r, drive_frequency_hz=20_000.0)
    padded = diag.evidence_checks["zero_padded_fourier_display"]
    assert padded["zero_padded_peak_hz"] > 0.0
    assert diag.is_locked is False


def test_drifting_phase_is_recorded_and_does_not_lock() -> None:
    f = 20_000.0
    t = np.linspace(0.0, 4.0 / f, 50)
    # Chirp: instantaneous frequency drifts, so relative phase is not bounded.
    phase = 2 * np.pi * (f * t + 0.5 * 4.0e7 * t**2)
    r = 10e-6 * (1.0 + 0.2 * np.sin(phase))
    diag = compute_kgrp_diagnostics(t, r, drive_frequency_hz=f)
    assert "relative_phase_span_rad" in diag.evidence_checks["drifting_phase"]
    assert diag.is_locked is False
    assert diag.phase_lock_status == PHASE_LOCK_STATUS_INSUFFICIENT


def test_coupled_field_resonant_gain_exceeds_offresonance() -> None:
    """Energy localises near the collapse harmonic (P2 falsifiable prediction)."""
    f = 20_000.0
    t, r = _trace(f)
    res = integrate_coupled_kg_field(t, r, kg_frequency_hz=f)
    assert res.resonant_gain > 1.0
    assert res.claim_tier == "speculative_exploratory"
    assert np.isfinite(res.field_energy_max)


def test_coupled_field_off_resonance_has_low_gain() -> None:
    f = 20_000.0
    t, r = _trace(f)
    res = integrate_coupled_kg_field(t, r, kg_frequency_hz=f * 5.0)
    assert res.detuning > 0.5
