"""Cross section and reaction rate calculations for unified LENR model."""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from typing import Optional

import numpy as np
from scipy import constants as const

from app.physics.weak_interaction import ULM_FACTOR_EXACT_ZERO, ULM_FACTOR_UNDERFLOW

from .config import SimulationConfig
from .reaction_identity import ReactionIdentity, resolve_reaction_identity
from .thermal_sigmav import VALUE_INVALID, thermal_rate_terms, value_status_for_rate_status
from app.physics_engine.mhd.nuclear_force_coupling import compute_nuclear_cross_section

# Phenomenological enhancement hard cap (paper §2.8 / RR-001). Re-exported from
# the canonical definition rather than redeclared: a second literal here could
# drift from constants.py and silently change the governance ceiling on one path.
from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR

KB = const.k
E_CHARGE = const.e
C = const.c
ALPHA = const.alpha

__all__ = ["MAX_ENHANCEMENT_FACTOR", "TwoBodyRateTerms", "two_body_rate_terms"]


@dataclass(frozen=True)
class TwoBodyRateTerms:
    """One two-body evaluation: the linear rate plus its log10 and value status.

    ``rate_value_status`` is ``finite`` / ``underflow`` / ``exact_zero``, or
    ``unsupported`` / ``missing`` when the reaction identity is not computable
    (``thermal_sigmav.VALUE_STATUSES``). ``log10_rate_per_m3_s`` stays finite when the linear rate
    underflows, so a log-space comparison never collapses to 0.
    """

    rate_per_m3_s: float
    log10_rate_per_m3_s: Optional[float]
    rate_value_status: str
    enhancement: float
    screening_shift_keV: float
    e_cm_keV: float
    e_eff_keV: float
    sommerfeld_eta: float
    sigma_m2: float
    log10_sigma_m2: Optional[float]
    v_mean_m_s: float


def _log10_sigma_m2(s_factor_keV_b: float, eta: float, e_eff_kev: float) -> Optional[float]:
    """log10 σ for σ = S·exp(−2πη)/E_eff (barn → m²), without the −700 clamp."""
    if not (s_factor_keV_b > 0.0 and e_eff_kev > 0.0 and math.isfinite(eta)):
        return None
    return (
        math.log10(s_factor_keV_b)
        - 2.0 * math.pi * eta / math.log(10.0)
        - math.log10(e_eff_kev)
        - 28.0
    )


def two_body_rate_terms(
    identity: ReactionIdentity,
    temperature_k: float,
    *,
    enhancement: float,
    screening_shift_keV: float = 0.0,
) -> TwoBodyRateTerms:
    """Single-energy proxy R = n1 n2/(1+δ12) · σ(kT + ΔE) · v̄ · f.

    σ is evaluated at the one energy E_cm = kT, not averaged over the
    Maxwellian, so this is not ⟨σv⟩ (Review 03 P1-06). The two-body reference
    uses ``thermal_sigmav.thermal_rate_terms``; this proxy is kept for the
    ``single_energy_kT_proxy`` energy distribution and for comparison.
    ``enhancement`` is the Gamow-free multiplier f ≥ 0 (capped at
    ``MAX_ENHANCEMENT_FACTOR``); a negative or nonfinite f is ``invalid``, as in
    ``thermal_rate_terms``. ``screening_shift_keV`` is the constant
    energy-shift prescription ΔE = U_e.
    """
    f_raw = float(enhancement)
    f_enh = min(f_raw, MAX_ENHANCEMENT_FACTOR) if math.isfinite(f_raw) else f_raw
    shift_kev = float(screening_shift_keV)
    T = temperature_k
    e_cm_kev = max(KB * T / (1e3 * E_CHARGE), 1e-6)
    if not identity.is_rate_computable:
        return TwoBodyRateTerms(
            0.0, None, value_status_for_rate_status(identity.rate_status), f_enh, shift_kev,
            e_cm_kev, e_cm_kev + shift_kev, 0.0, 0.0, None, 0.0,
        )
    if not math.isfinite(f_raw) or f_raw < 0.0:
        return TwoBodyRateTerms(
            0.0, None, VALUE_INVALID, f_enh, shift_kev,
            e_cm_kev, e_cm_kev + shift_kev, 0.0, 0.0, None, 0.0,
        )
    spec = identity.spec
    v_thermal = np.sqrt(8 * KB * T / (np.pi * spec.reduced_mass_kg))
    cross_section = compute_nuclear_cross_section(
        E_keV=e_cm_kev,
        reaction=spec.branch,
        screening_energy_keV=shift_kev,
        z1=spec.z1,
        z2=spec.z2,
        mu_amu=spec.reduced_mass_amu,
    )
    sigma_nuclear = float(cross_section.cross_section_m2)
    if not np.isfinite(sigma_nuclear) or sigma_nuclear < 0.0:
        sigma_nuclear = 0.0
    pair_density = identity.pair_density_m3
    rate = float(pair_density * sigma_nuclear * v_thermal * f_enh)

    e_eff_kev = e_cm_kev + shift_kev
    eta = float(cross_section.sommerfeld_parameter)
    log10_sigma = _log10_sigma_m2(float(cross_section.S_factor_keV_b), eta, e_eff_kev)
    v_mean = float(v_thermal)
    log10_rate: Optional[float] = None
    if log10_sigma is not None and pair_density > 0.0 and v_mean > 0.0 and f_enh > 0.0:
        log10_rate = (
            math.log10(pair_density) + log10_sigma + math.log10(v_mean) + math.log10(f_enh)
        )
    if log10_rate is None:
        status = ULM_FACTOR_EXACT_ZERO
    elif rate < sys.float_info.min:
        status = ULM_FACTOR_UNDERFLOW
        rate = 0.0
    else:
        status = "finite"
    return TwoBodyRateTerms(
        rate, log10_rate, status, f_enh, shift_kev,
        e_cm_kev, e_eff_kev, eta, sigma_nuclear, log10_sigma, v_mean,
    )


def _get_reduced_mass_kg(config: SimulationConfig) -> float:
    return resolve_reaction_identity(config).spec.reduced_mass_kg


def _bare_gamow_factor(config: SimulationConfig) -> float:
    """Gamow penetration P = exp(-2πη) at the single energy E = kT (diagnostic only).

    Same energy as the single-energy proxy ``two_body_rate_terms``; the thermal
    rate weights energies near the Gamow peak instead. Clamped to 0 below
    exp(−700); the rate path never reads it.
    """
    spec = resolve_reaction_identity(config).spec
    E = KB * config.temperature
    if E <= 0 or not spec.has_kinematics:
        return 0.0
    eta = spec.sommerfeld_parameter(E / E_CHARGE)
    exponent = float(-2.0 * np.pi * eta)
    if exponent < -700.0:
        return 0.0
    return float(np.exp(exponent))


def calculate_tunneling_probability(config: SimulationConfig, enhancement: float) -> float:
    """Diagnostic enhanced tunneling probability P_gamow × f (capped at 1).

    For volumetric rates use ``calculate_reaction_rate`` with the enhancement
    factor itself; do **not** pass this probability as f or multiply it onto an
    S-factor σ that already contains Gamow penetration (that double-counts
    e^{-2πη}).
    """
    p_gamow = _bare_gamow_factor(config)
    p_enhanced = p_gamow * max(float(enhancement), 0.0)
    return float(min(p_enhanced, 1.0))


def calculate_reaction_rate(
    config: SimulationConfig,
    enhancement: float,
    *,
    screening_energy_keV: float = 0.0,
) -> float:
    """Volumetric fusion rate R_V = n1 n2/(1+δ12) ⟨σv⟩ × f [reactions m^{-3} s^{-1}].

    ⟨σv⟩ is the Maxwellian average of the S-factor cross section
    (``thermal_sigmav``, Review 03 P1-06), with σ(E + U_e) when
    ``screening_energy_keV`` is set. The channel, μ, Z1 Z2 and pair density come
    from the run's ``ReactionSpec`` (P0-02) and ``config.host_densities()``
    (P0-03). σ already contains **one** Gamow factor.

    ``enhancement`` is always the Gamow-free multiplier f ≥ 0; f < 1 lowers the
    rate. It is never read as a probability.

    Returns ``0.0`` when the rate is not computed or underflows; the evaluator
    (``rate_evaluator.evaluate_rate``) reports the log10 rate and its status.
    """
    identity = resolve_reaction_identity(config)
    if not identity.is_rate_computable:
        return 0.0
    return thermal_rate_terms(
        identity,
        config.temperature,
        enhancement=float(enhancement),
        screening_shift_ev=1000.0 * float(screening_energy_keV),
    ).rate_per_m3_s
