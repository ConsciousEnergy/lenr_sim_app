"""
Weak interaction cross-section for neutron formation (p + e- -> n + nu_e).

Electron-capture threshold for rest-mass electrons: 0.782 MeV = (m_n - m_p - m_e)c².
The heavy-electron (Widom–Larsen) threshold on the total effective mass is
m*/m_e ≥ (m_n - m_p)/m_e ≈ 2.531; ``ulm_mass_threshold`` is the single source.
Cross-section follows Fermi theory: sigma ~ G_F^2 * E_nu^2 / (pi * (hbar*c)^4) in SI (G_F in GeV^-2, conversion to m^2 via (hbar*c)^2).

References:
    - Weak interaction, inverse beta decay
    - 0.782 MeV threshold for p + e- -> n + nu_e
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from typing import Any, Dict, Optional

from scipy import constants as const

# Physical constants (SI)
HBAR = const.hbar
C = const.c
KB = const.k
E_CHARGE = const.e
M_E = const.m_e
M_P = const.m_p
M_N = const.m_n

# Fermi constant in GeV^-2 (PDG)
G_F_GEV_INV2 = 1.166e-5

# p + e- -> n + nu_e threshold: Q = (m_n - m_p - m_e)*c^2 = 0.782 MeV.
# Rounded to keV because Lean WeakInteraction.threshold_eV pins 782000 eV.
THRESHOLD_ELECTRON_MEV = 0.782

# hbar*c in GeV*m for conversion (0.197 GeV*fm = 1.97e-16 GeV*m)
HBAR_C_GEV_M = 1.973269804e-16  # GeV*m

#: Energy at which the speculative ULM paths evaluate the Fermi sigma.
#: Scenario assumption: no electron or neutrino spectrum is modelled, so one
#: fixed 1 MeV point stands in for it (Review 03 P0-04).
WEAK_CROSS_SECTION_SCENARIO_ENERGY_EV = 1e6
WEAK_CROSS_SECTION_ENERGY_BASIS = "scenario_assumption_fixed_1_MeV"

ULM_FACTOR_THRESHOLD_MET = "threshold_met"
ULM_FACTOR_BOLTZMANN_SUPPRESSED = "boltzmann_suppressed"
ULM_FACTOR_UNDERFLOW = "underflow"
ULM_FACTOR_EXACT_ZERO = "exact_zero"


@dataclass(frozen=True)
class UlmMassThreshold:
    """Rest-energy bookkeeping for e⁻(m*) + p → n + ν_e with the electron at rest.

    The reaction is open when m* + m_p ≥ m_n. Compared with the *total*
    effective mass m*/m_e the threshold is (m_n − m_p)/m_e ≈ 2.531; compared
    with the *added* mass (m* − m_e)/m_e it is (m_n − m_p − m_e)/m_e ≈ 1.531.
    Adding m_e to the total-mass ratio (≈ 3.531) counts the electron twice.
    """

    total_mass_ratio: float
    added_mass_ratio: float
    rest_energy_deficit_mev: float
    source: str = "scipy.constants CODATA masses"

    def as_dict(self) -> Dict[str, Any]:
        return {
            "total_mass_ratio": float(self.total_mass_ratio),
            "added_mass_ratio": float(self.added_mass_ratio),
            "rest_energy_deficit_mev": float(self.rest_energy_deficit_mev),
            "source": self.source,
        }


def ulm_mass_threshold() -> UlmMassThreshold:
    """β₀ = (m_n − m_p)/m_e from CODATA masses (widomlarsen2006)."""
    deficit_kg = M_N - M_P - M_E
    return UlmMassThreshold(
        total_mass_ratio=(M_N - M_P) / M_E,
        added_mass_ratio=deficit_kg / M_E,
        rest_energy_deficit_mev=deficit_kg * C**2 / (1e6 * E_CHARGE),
    )


ULM_MASS_THRESHOLD = ulm_mass_threshold()


def is_ulm_mass_sufficient(mass_ratio: float) -> bool:
    """True when the total effective mass m*/m_e reaches β₀ (m* + m_p ≥ m_n)."""
    return float(mass_ratio) >= ULM_MASS_THRESHOLD.total_mass_ratio


@dataclass(frozen=True)
class UlmChannelFactor:
    """Electron-capture channel factor kept in log space.

    ``log_value`` is the natural log of the factor and stays finite when
    ``value`` underflows float64; it is ``None`` only for an exact zero (T ≤ 0).
    """

    log_value: Optional[float]
    value: float
    status: str

    @property
    def log10_value(self) -> Optional[float]:
        return None if self.log_value is None else self.log_value / math.log(10.0)


def boltzmann_ec_factor(temperature_k: float) -> UlmChannelFactor:
    """exp(−0.782 MeV / kT) for rest-mass electrons, without an underflow clamp."""
    T = float(temperature_k)
    if not T > 0.0:
        return UlmChannelFactor(log_value=None, value=0.0, status=ULM_FACTOR_EXACT_ZERO)
    log_value = -THRESHOLD_ELECTRON_MEV * 1e6 * E_CHARGE / (KB * T)
    value = math.exp(log_value)
    status = (
        ULM_FACTOR_UNDERFLOW if value < sys.float_info.min else ULM_FACTOR_BOLTZMANN_SUPPRESSED
    )
    return UlmChannelFactor(log_value=log_value, value=value, status=status)


def ulm_channel_factor(mass_ratio: float, temperature_k: float) -> UlmChannelFactor:
    """1 when m*/m_e ≥ β₀ (speculative ULM channel), else the Boltzmann factor."""
    if is_ulm_mass_sufficient(mass_ratio):
        return UlmChannelFactor(log_value=0.0, value=1.0, status=ULM_FACTOR_THRESHOLD_MET)
    return boltzmann_ec_factor(temperature_k)


def calculate_weak_interaction_cross_section(E_nu_eV: float) -> float:
    """
    Weak interaction cross-section for inverse beta decay.

    sigma ~ G_F^2 * E_nu^2 / (pi * (hbar*c)^2) in SI.
    G_F = 1.166e-5 GeV^-2. Returns sigma in m^2 (~10^-47 at ~1 MeV).

    Args:
        E_nu_eV: Neutrino (or equivalent) energy in eV.

    Returns:
        Cross-section in m^2.
    """
    E_nu_GeV = E_nu_eV / 1e9  # eV -> GeV (1 GeV = 1e9 eV)
    sigma_GeV_inv2 = (G_F_GEV_INV2**2) * (E_nu_GeV**2) / math.pi
    # Convert GeV^-2 to m^2: 1 GeV^-2 = (hbar*c)^2 in GeV^2*m^2
    sigma_m2 = sigma_GeV_inv2 * (HBAR_C_GEV_M**2)
    return sigma_m2


def calculate_neutron_formation_rate(
    n_p: float,
    n_e: float,
    T: float,
    sigma: float | None = None,
) -> float:
    """
    Neutron formation rate via p + e- -> n + nu_e.

    Uses Boltzmann suppression exp(-0.782e6*e/(k_B*T)), multiplies by n_p*n_e*sigma*v_th.
    If sigma is None, uses calculate_weak_interaction_cross_section at E_nu ~ 1 MeV.

    Args:
        n_p: Proton number density (m^-3).
        n_e: Electron number density (m^-3).
        T: Temperature (K).
        sigma: Cross-section (m^2). If None, computed at ~1 MeV.

    Returns:
        Formation rate per unit volume (m^-3 s^-1).
    """
    if sigma is None:
        sigma = calculate_weak_interaction_cross_section(WEAK_CROSS_SECTION_SCENARIO_ENERGY_EV)
    # Boltzmann suppression: exp(-E_threshold / (k_B*T))
    E_threshold_J = THRESHOLD_ELECTRON_MEV * 1e6 * E_CHARGE
    boltzmann = math.exp(-E_threshold_J / (KB * T)) if T > 0 else 0.0
    # Thermal velocity for electron-proton relative motion (reduced mass ~ m_e)
    v_th = math.sqrt(2.0 * KB * T / M_E) if T > 0 else 0.0
    rate = n_p * n_e * sigma * v_th * boltzmann
    return rate
