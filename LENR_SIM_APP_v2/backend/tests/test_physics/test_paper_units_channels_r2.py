"""
MATH-R2-01 / MATH-R2-02 / MATH-R2-03 — independent paper-arithmetic fixtures
(Review 02 R2-01 / R2-05; channel typing docs covered in manuscript only).

These tests intentionally do **not** import application physics modules.
Gold values come from SciPy physical constants + the paper's stated inputs,
matching LENR-ARA Review 02 (2026-12-09) §9 independent numerical checks.

R2-01 / MATH-R2-01: zero-point amplitude u_zpf ≈ 0.397 Å at ω = 10^13 rad/s
    (deuteron mass); illustrative coupling energy g ≈ 0.397–3.97 eV for
    ∂V/∂u = 1–10 eV/Å (units of **energy**, not eV/Å); ℏω ≈ 6.582 meV.
R2-01 / MATH-R2-02: frequency_hz and angular_frequency_rad_s yield the same
    phonon energy when converted (h f == ℏ ω).
R2-05 / MATH-R2-03: normalized hydrogenic 1s comparator overlap
    P = gammainc(3, 2x) ≈ 1.125e-15 for r0=5 fm, a=10 a0; cubic proxy
    x³ exp(-2x) ≈ 8.435e-16 is order-of-magnitude only (ratio → 4/3).

No new rates. Channel / rate_mode honesty is manuscript + ledger only.
"""

from __future__ import annotations

import math

import pytest
from scipy.constants import e, h, hbar, physical_constants
from scipy.special import gammainc

pytestmark = [pytest.mark.physics, pytest.mark.unit]

# Paper-stated illustrative inputs (Review 02 §R2-01 / §R2-05 / §9).
OMEGA_RAD_S = 1.0e13
POTENTIAL_GRADIENT_EV_PER_A = (1.0, 10.0)
R0_M = 5.0e-15
A_ORBITAL_M = 10.0 * physical_constants["Bohr radius"][0]
DELTA_E_EV = 1.0e6  # illustrative 1 MeV gap

DEUTERON_MASS_KG = physical_constants["deuteron mass"][0]
REL_TOL = 1.0e-3


def independent_zero_point_amplitude_angstrom(
    *,
    mass_kg: float = DEUTERON_MASS_KG,
    omega_rad_s: float = OMEGA_RAD_S,
) -> float:
    """u_zpf = sqrt(ℏ/(2 M ω)) in Å."""
    return math.sqrt(hbar / (2.0 * mass_kg * omega_rad_s)) / 1.0e-10


def independent_phonon_energy_ev(
    *,
    omega_rad_s: float = OMEGA_RAD_S,
) -> float:
    """ℏω in eV for a stated angular frequency (rad/s)."""
    return (hbar * omega_rad_s) / e


def independent_phonon_energy_from_hz(frequency_hz: float) -> float:
    """h f in eV for ordinary frequency (Hz)."""
    return (h * frequency_hz) / e


def independent_normalized_1s_overlap(
    *,
    r0_m: float = R0_M,
    a_m: float = A_ORBITAL_M,
) -> float:
    """P = 1 - e^{-2x}(1+2x+2x²) = gammainc(3, 2x) for hydrogenic 1s comparator."""
    x = r0_m / a_m
    return float(gammainc(3, 2.0 * x))


def independent_cubic_proxy_overlap(
    *,
    r0_m: float = R0_M,
    a_m: float = A_ORBITAL_M,
) -> float:
    """Illustrative cubic small-radius proxy x³ e^{-2x} (order-of-magnitude only)."""
    x = r0_m / a_m
    return float((x**3) * math.exp(-2.0 * x))


class TestMathR201PhononCouplingUnits:
    """MATH-R2-01: zero-point amplitude, coupling energy units, ℏω at stated ω."""

    def test_zero_point_amplitude_about_0_397_angstrom(self) -> None:
        u_a = independent_zero_point_amplitude_angstrom()
        assert u_a == pytest.approx(0.39711563, rel=REL_TOL)

    def test_phonon_energy_about_6_582_meV_not_50_meV(self) -> None:
        e_ev = independent_phonon_energy_ev()
        assert e_ev == pytest.approx(0.00658211957, rel=1.0e-4)
        # Guard against conflating the separate 50 meV accounting example.
        assert abs(e_ev - 0.050) / 0.050 > 0.8

    def test_coupling_energy_is_eV_not_eV_per_angstrom(self) -> None:
        u_a = independent_zero_point_amplitude_angstrom()
        g_lo = POTENTIAL_GRADIENT_EV_PER_A[0] * u_a
        g_hi = POTENTIAL_GRADIENT_EV_PER_A[1] * u_a
        assert g_lo == pytest.approx(0.39711563, rel=REL_TOL)
        assert g_hi == pytest.approx(3.9711563, rel=REL_TOL)
        # Superseded manuscript quoted 0.1–1 eV/Å for g itself.
        assert abs(g_lo - 0.1) / 0.1 > 0.5
        assert abs(g_hi - 1.0) / 1.0 > 0.5

    def test_one_meV_gap_quanta_at_stated_omega(self) -> None:
        n_quanta = DELTA_E_EV / independent_phonon_energy_ev()
        assert n_quanta == pytest.approx(1.51926745e8, rel=REL_TOL)
        # 50 meV example is a different frequency → N ≈ 2e7.
        assert abs(n_quanta - 2.0e7) / 2.0e7 > 0.5

    def test_zero_coupling_limit(self) -> None:
        assert 0.0 * independent_zero_point_amplitude_angstrom() == 0.0


class TestMathR202FrequencyConventions:
    """MATH-R2-02: Hz and rad/s conventions agree after conversion."""

    def test_hz_and_rad_s_yield_same_energy(self) -> None:
        e_w = independent_phonon_energy_ev(omega_rad_s=OMEGA_RAD_S)
        e_f = independent_phonon_energy_from_hz(OMEGA_RAD_S / (2.0 * math.pi))
        assert e_f == pytest.approx(e_w, rel=1.0e-12)

    def test_rejects_interchanging_hz_with_rad_s_without_conversion(self) -> None:
        # Treating the stated 10^13 rad/s numeral as Hz overcounts energy by 2π.
        wrong = independent_phonon_energy_from_hz(OMEGA_RAD_S)
        correct = independent_phonon_energy_ev(omega_rad_s=OMEGA_RAD_S)
        assert wrong == pytest.approx(correct * (2.0 * math.pi), rel=1.0e-12)
        assert abs(wrong - correct) / correct > 0.5


class TestMathR203OverlapNormalization:
    """MATH-R2-03: normalized 1s comparator vs cubic proxy."""

    def test_normalized_1s_overlap_about_1_125e_15(self) -> None:
        p = independent_normalized_1s_overlap()
        assert p == pytest.approx(1.12470648e-15, rel=REL_TOL)

    def test_cubic_proxy_is_order_of_magnitude_only(self) -> None:
        p_exact = independent_normalized_1s_overlap()
        p_proxy = independent_cubic_proxy_overlap()
        assert p_proxy == pytest.approx(8.43525873e-16, rel=REL_TOL)
        assert p_exact / p_proxy == pytest.approx(4.0 / 3.0, rel=1.0e-4)

    def test_zero_radius_overlap_is_zero(self) -> None:
        assert independent_normalized_1s_overlap(r0_m=0.0) == pytest.approx(0.0, abs=1e-30)
        assert independent_cubic_proxy_overlap(r0_m=0.0) == pytest.approx(0.0, abs=1e-30)

    def test_overlap_monotone_in_radius(self) -> None:
        p_small = independent_normalized_1s_overlap(r0_m=1.0e-15)
        p_large = independent_normalized_1s_overlap(r0_m=5.0e-15)
        assert 0.0 <= p_small < p_large < 1.0
