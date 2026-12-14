"""Independent Maxwellian ⟨σv⟩ reference for D + D (Review 03 P1-06).

This module must never import from ``app``; ``test_thermal_sigmav`` enforces
that rule. Everything below is recomputable by hand or in any CAS from the
formula and the labelled inputs.

Formula (non-relativistic Maxwell–Boltzmann pair, reduced mass μ):

    ⟨σv⟩ = sqrt(8/(πμ)) · (kT)^(−3/2) · ∫_0^∞ E · σ(E + U) · exp(−E/kT) dE

    σ(E) = S0/E · exp(−sqrt(E_G/E)),     E_G = 2μc²(παZ1Z2)²,  Z1 = Z2 = 1

U is the constant screening shift (U = 0 for the bare reference); the flux
factor keeps the kinetic energy E. For a constant σ0 the integral gives the
analytic mean relative speed: ⟨σv⟩ = σ0 · sqrt(8kT/(πμ)).

Inputs:

* μ = m(²H)/2 with the neutral-atom mass m(²H) = 2.01410177811 u (AME2020,
  Wang et al. 2021, Chin. Phys. C 45, 030003), the convention ReactionSpec
  declares (``neutral_atom_amu``). With the bare deuteron mass instead
  (CODATA, 2.7e-4 lower) E_G drops by 2.7e-4 and log10 ⟨σv⟩ at 300 K rises by
  about 0.025; ``NUCLEAR_MASS_KG`` lets a test quote that convention gap.
* S0 = 52.9 keV·b, the constant D(d,n)³He S-factor the engine tabulates. It is
  an engine input, not a fit: Bosch & Hale (1992), Nucl. Fusion 32, 611,
  doi:10.1088/0029-5515/32/4/I07, give A1 = 53.7 keV·b and a fit window of
  0.5–4900 keV (c.m.). The reference checks the integral, not the S-factor.
* 1 keV·b = 1e3 · e · 1e-28 J·m².

The integral is evaluated with ``mpmath.quad`` at 30 digits on intervals
centred on the integrand peak, with the integrand scaled by its peak value.
``saddle_point_log10_sigmav`` is the textbook Gamow-peak approximation
(Clayton 1968, eq. 4-54) with its first correction 1 + 5/(12τ).

These are numerical references for a thermonuclear reactivity. They say
nothing about any LENR mechanism; ``lenr_proved`` stays false.
"""

from __future__ import annotations

from typing import Dict, Tuple

import mpmath as mp
from scipy import constants as const

DPS = 30
S0_KEV_B = 52.9
DD_S_FACTOR_RANGE_KEV = (0.5, 4900.0)
KEV_BARN_TO_J_M2 = 1e3 * const.e * 1e-28
M_D_ATOM_KG = 2.01410177811 * const.u
NUCLEAR_MASS_KG = const.physical_constants["deuteron mass"][0]

#: log10 ⟨σv⟩ (m³/s) for bare and shifted D + D from ``reference_log10_sigmav``
#: at 30 digits, rounded to 10 decimals. Keys are (T in K, U in eV). The
#: shifts span the old Pd shift-scan range (250–18 000 eV).
REFERENCE_LOG10_SIGMAV: Dict[Tuple[float, float], float] = {
    (300.0, 0.0): -293.0958686166,
    (320.0, 0.0): -287.2344284851,
    (380.0, 0.0): -272.2299574494,
    (3000.0, 0.0): -145.7193254300,
    (1.0e5, 0.0): -58.3414658569,
    (1.0e7, 0.0): -28.4058735634,
    (1.16045e8, 0.0): -24.3120658444,
    (380.0, 250.0): -49.4944845548,
    (380.0, 800.0): -37.9748233176,
    (380.0, 18000.0): -27.2949156789,
}


def _mp(value: float) -> mp.mpf:
    return mp.mpf(repr(float(value)))


def _constants(mass_kg: float = M_D_ATOM_KG) -> Tuple[mp.mpf, mp.mpf]:
    mu = _mp(mass_kg) / 2
    e_gamow = 2 * mu * _mp(const.c) ** 2 * (mp.pi * _mp(const.alpha)) ** 2
    return mu, e_gamow


def _ln_integrand_x(x, kt, shift, e_gamow):
    """ln[x · σ(x·kT + U) · exp(−x)] with σ in m²; x = E/kT, so E dE = kT² x dx."""
    e_eff = x * kt + shift
    s0 = _mp(S0_KEV_B) * _mp(KEV_BARN_TO_J_M2)
    return mp.log(x) + mp.log(s0) - mp.log(e_eff) - mp.sqrt(e_gamow / e_eff) - x


def _peak_and_width(kt, shift, e_gamow):
    """Peak x and Gaussian width of the integrand (log-grid scan, then Newton on the derivative)."""
    phi = lambda x: _ln_integrand_x(x, kt, shift, e_gamow)  # noqa: E731
    grid = [mp.mpf(10) ** (mp.mpf(k) / 200) for k in range(-1200, 1001)]
    start = max(grid, key=phi)
    peak = mp.findroot(lambda x: mp.diff(phi, x), start)
    return peak, 1 / mp.sqrt(-mp.diff(phi, peak, 2))


def reference_ln_sigmav(temperature_k: float, shift_ev: float = 0.0, mass_kg: float = M_D_ATOM_KG) -> mp.mpf:
    """ln ⟨σv⟩ (m³/s) from the formula in the module docstring."""
    with mp.workdps(DPS):
        mu, e_gamow = _constants(mass_kg)
        kt = _mp(const.k) * _mp(temperature_k)
        shift = _mp(shift_ev) * _mp(const.e)
        peak, width = _peak_and_width(kt, shift, e_gamow)
        ln_peak = _ln_integrand_x(peak, kt, shift, e_gamow)
        scaled = lambda x: mp.exp(_ln_integrand_x(x, kt, shift, e_gamow) - ln_peak)  # noqa: E731
        points = [mp.mpf(0)] + [peak + k * width / 2 for k in range(-80, 81) if peak + k * width / 2 > 0]
        points.append(mp.inf)
        integral = mp.quad(scaled, points)
        prefactor = mp.sqrt(8 / (mp.pi * mu)) * kt ** mp.mpf(-1.5) * kt**2
        return mp.log(prefactor) + ln_peak + mp.log(integral)


def reference_log10_sigmav(temperature_k: float, shift_ev: float = 0.0, mass_kg: float = M_D_ATOM_KG) -> float:
    with mp.workdps(DPS):
        return float(reference_ln_sigmav(temperature_k, shift_ev, mass_kg) / mp.log(10))


def gamow_energy_kev() -> float:
    with mp.workdps(DPS):
        return float(_constants()[1] / (_mp(const.e) * 1000))


def gamow_peak_kev(temperature_k: float) -> float:
    """E0 = (sqrt(E_G)·kT/2)^(2/3)."""
    with mp.workdps(DPS):
        kt = _mp(const.k) * _mp(temperature_k)
        e0 = (mp.sqrt(_constants()[1]) * kt / 2) ** (mp.mpf(2) / 3)
        return float(e0 / (_mp(const.e) * 1000))


def saddle_point_log10_sigmav(temperature_k: float) -> float:
    """sqrt(2/μ)·Δ·(kT)^(−3/2)·S0·e^(−τ)·(1 + 5/(12τ)), Δ = 4·sqrt(E0·kT/3), τ = 3E0/kT."""
    with mp.workdps(DPS):
        mu, e_gamow = _constants()
        kt = _mp(const.k) * _mp(temperature_k)
        e0 = (mp.sqrt(e_gamow) * kt / 2) ** (mp.mpf(2) / 3)
        tau = 3 * e0 / kt
        delta = 4 * mp.sqrt(e0 * kt / 3)
        s0 = _mp(S0_KEV_B) * _mp(KEV_BARN_TO_J_M2)
        value = mp.sqrt(2 / mu) * delta * kt ** mp.mpf(-1.5) * s0 * mp.exp(-tau) * (1 + 5 / (12 * tau))
        return float(mp.log10(value))


def constant_sigma_mean_speed(temperature_k: float) -> float:
    """Analytic mean relative speed sqrt(8kT/(πμ)) in m/s."""
    with mp.workdps(DPS):
        mu = _mp(M_D_ATOM_KG) / 2
        return float(mp.sqrt(8 * _mp(const.k) * _mp(temperature_k) / (mp.pi * mu)))
