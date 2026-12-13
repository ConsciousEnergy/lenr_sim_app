"""Review 03 first-principles reference values (P0 independent fixtures).

Computed only from CODATA constants shipped with scipy plus the labelled
literature inputs below. This module must never import from ``app``: it is the
independent side of every comparison in ``test_review03_implementation_gates``.
``test_review03_first_principles`` enforces that rule and checks each value
against the acceptance numbers quoted in the Review 03 development report
(2026-12-12, sections 1 and 4).

These are kinematic and bookkeeping references. They say nothing about
whether any LENR mechanism operates; ``lenr_proved`` stays false.
"""

from __future__ import annotations

import math
from typing import Tuple

from scipy import constants as const

M_P = const.m_p
M_N = const.m_n
M_E = const.m_e
M_D = const.physical_constants["deuteron mass"][0]

#: Literature input: ⁵⁸Ni atomic mass 57.935342 u (AME2020, Wang et al. 2021,
#: Chin. Phys. C 45, 030003, doi:10.1088/1674-1137/abddaf). Nuclear mass drops
#: 28 electron masses; electron binding (~keV) is below fixture precision.
M_NI58 = 57.935342 * const.u - 28 * M_E

#: Lattice constant used by the engine's Pd entry (3.89 Å; measured 3.8907 Å
#: at room temperature). The fixture checks the fcc arithmetic for this input.
PD_LATTICE_CONSTANT_M = 3.89e-10
#: Literature input: Pd standard atomic weight 106.42 g/mol (IUPAC 2021).
PD_MOLAR_MASS_KG_MOL = 106.42e-3
#: Literature input: Pd density 12.023 g/cm³ at 20 °C (CRC Handbook).
PD_DENSITY_KG_M3 = 12.023e3
#: Engine value at config.py Pd entry; used only to quote the Review 03 gap.
PD_ENGINE_ELECTRON_DENSITY_M3 = 6.8e28
PD_ATOMIC_NUMBER = 46

#: Assenbaum–Rolfs expansion-parameter ceiling named by Review 02 F07.
UE_OVER_E_CEILING = 0.1
#: Hypothetical D + D → ⁴He energy account (Review 03 §4), full deposition.
DD_HE4_Q_MEV = 23.85
SECONDS_PER_DAY = 86_400.0

# Review 03 acceptance numbers, as quoted.
ETA_AT_0266_EV = {"p+p": 217.0, "D+D": 307.0, "p+Ni58": 8500.0}
PD_FCC_SITE_DENSITY_M3 = 6.7953e28
ULM_THRESHOLD_RATIO = 2.53098857
REJECTED_THRESHOLD_RATIO = 3.53098857
LOG10_PENETRATION = {712.93: -1945.0, 306.57: -837.0}
TRUNCATION_PROBE = {"energy_ev": 100.0, "u_e_ev": 9.9, "value": 0.4011}
PD_DENSITY_GAP = {"density": 46.0, "n_squared": 2113.0}
DD_HE4_Q_J = 3.8212e-12
#: (excess heat W, required events/s, produced ⁴He atoms/day) at ε = 1.
SECTION4_ROWS: Tuple[Tuple[float, float, float], ...] = (
    (1e-3, 2.62e8, 2.26e13),
    (0.1, 2.62e10, 2.26e15),
    (1.0, 2.62e11, 2.26e16),
    (10.0, 2.62e12, 2.26e17),
)

#: (U_e eV, E eV) pairs whose float quotient lands exactly on 0, 0.099, the
#: 0.1 ceiling and just above it, at three energies (so three η per pair).
UE_E_BOUNDARY_SET: Tuple[Tuple[float, float], ...] = tuple(
    (u_e, energy)
    for energy in (10.0, 100.0, 1000.0)
    for u_e in (0.0, 0.099 * energy, 0.1 * energy, 0.1 * energy * (1.0 + 1e-9))
)


def reduced_mass_kg(m1_kg: float, m2_kg: float) -> float:
    """μ = m1 m2 / (m1 + m2)."""
    return m1_kg * m2_kg / (m1_kg + m2_kg)


def sommerfeld_eta(
    energy_ev: float, *, z1: int, z2: int, m1_kg: float, m2_kg: float
) -> float:
    """η = Z1 Z2 α sqrt(μc² / 2E) at centre-of-mass energy ``energy_ev``."""
    mu_c2_ev = reduced_mass_kg(m1_kg, m2_kg) * const.c**2 / const.e
    return z1 * z2 * const.alpha * math.sqrt(mu_c2_ev / (2.0 * energy_ev))


def pair_density(n1_m3: float, n2_m3: float, *, identical: bool) -> float:
    """Distinct-pair density n1 n2 / (1 + δ12)."""
    return n1_m3 * n2_m3 / (2.0 if identical else 1.0)


def fcc_site_density(lattice_constant_m: float) -> float:
    """Host atoms per m³ for an ideal conventional fcc cell: 4 / a³."""
    return 4.0 / lattice_constant_m**3


def molar_number_density(density_kg_m3: float, molar_mass_kg_mol: float) -> float:
    """Host atoms per m³ from bulk density: ρ N_A / M."""
    return density_kg_m3 * const.N_A / molar_mass_kg_mol


def ulm_threshold_ratio() -> float:
    """Total effective-mass threshold β₀ = (m_n − m_p) / m_e."""
    return (M_N - M_P) / M_E


def ulm_mass_sufficient(beta: float) -> bool:
    """Rest-energy bookkeeping β m_e + m_p ≥ m_n, as a ratio test on β."""
    return beta >= ulm_threshold_ratio()


def ue_over_e_licensed(u_e_ev: float, energy_ev: float) -> bool:
    """0 ≤ U_e/E ≤ ceiling with finite inputs and E > 0."""
    if not (math.isfinite(u_e_ev) and math.isfinite(energy_ev)):
        return False
    if energy_ev <= 0.0 or u_e_ev < 0.0:
        return False
    return u_e_ev / energy_ev <= UE_OVER_E_CEILING


def log_penetration_ratio_linear(eta: float, x: float) -> float:
    """First-order screened/bare log penetration ratio: π η x, x = U_e/E."""
    return math.pi * eta * x


def log_penetration_ratio_shifted(eta: float, x: float) -> float:
    """Exact log ratio for a constant shift of a bare barrier: 2πη[1 − (1+x)^−½]."""
    return 2.0 * math.pi * eta * (1.0 - (1.0 + x) ** -0.5)


def truncation_relative_difference(eta: float, x: float) -> float:
    """expm1(linear − shifted): truncation error of the linearized ratio."""
    return math.expm1(
        log_penetration_ratio_linear(eta, x) - log_penetration_ratio_shifted(eta, x)
    )


def log10_gamow_penetration(eta: float) -> float:
    """log10 P for P = exp(−2πη), kept in log space (no underflow clamp)."""
    return -2.0 * math.pi * eta / math.log(10.0)


def q_joules(q_mev: float) -> float:
    return q_mev * 1e6 * const.e


def required_event_rate(power_w: float, *, deposited_fraction: float, q_j: float) -> float:
    """Events/s needed to supply ``power_w``: P / (ε Q), with 0 < ε ≤ 1."""
    if not (0.0 < deposited_fraction <= 1.0):
        raise ValueError("deposited_fraction must satisfy 0 < ε ≤ 1")
    if q_j <= 0.0:
        raise ValueError("Q must be positive")
    return power_w / (deposited_fraction * q_j)
