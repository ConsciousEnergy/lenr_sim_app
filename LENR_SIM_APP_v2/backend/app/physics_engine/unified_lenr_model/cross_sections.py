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
from app.physics_engine.mhd.nuclear_force_coupling import compute_nuclear_cross_section

# Phenomenological enhancement hard cap (paper §2.8 / RR-001). Re-exported from
# the canonical definition rather than redeclared: a second literal here could
# drift from constants.py and silently change the governance ceiling on one path.
from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR

KB = const.k
E_CHARGE = const.e
C = const.c
ALPHA = const.alpha

RATE_VALUE_NOT_COMPUTED = "not_computed"

__all__ = ["MAX_ENHANCEMENT_FACTOR", "TwoBodyRateTerms", "two_body_rate_terms"]


@dataclass(frozen=True)
class TwoBodyRateTerms:
    """One two-body evaluation: the linear rate plus its log10 and value status.

    ``rate_value_status`` uses the P0-04 vocabulary (``finite`` / ``underflow`` /
    ``exact_zero``), or ``not_computed`` when the reaction identity is not
    computable. ``log10_rate_per_m3_s`` stays finite when the linear rate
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
    """R = n1 n2/(1+δ12) · σ(E_cm + ΔE) · v̄ · f at the single energy E_cm = kT.

    ``enhancement`` is the Gamow-free multiplier f (capped at
    ``MAX_ENHANCEMENT_FACTOR``); ``screening_shift_keV`` is the constant
    energy-shift prescription ΔE = U_e. This is a single-energy proxy, not a
    Maxwellian ⟨σv⟩.
    """
    f_enh = float(min(max(float(enhancement), 0.0), MAX_ENHANCEMENT_FACTOR))
    shift_kev = float(screening_shift_keV)
    T = temperature_k
    e_cm_kev = max(KB * T / (1e3 * E_CHARGE), 1e-6)
    if not identity.is_rate_computable:
        return TwoBodyRateTerms(
            0.0, None, RATE_VALUE_NOT_COMPUTED, f_enh, shift_kev,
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
    else:
        status = "finite"
    return TwoBodyRateTerms(
        rate, log10_rate, status, f_enh, shift_kev,
        e_cm_kev, e_eff_kev, eta, sigma_nuclear, log10_sigma, v_mean,
    )


def _get_reduced_mass_kg(config: SimulationConfig) -> float:
    return resolve_reaction_identity(config).spec.reduced_mass_kg


def _bare_gamow_factor(config: SimulationConfig) -> float:
    """Thermal Gamow penetration P = exp(-2πη) at E = kT (diagnostic only).

    Uses the same thermal-energy convention as ``calculate_reaction_rate``'s
    S-factor evaluation so diagnostic P and σ(E) stay consistent.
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

    For volumetric rates use ``calculate_reaction_rate`` with an enhancement
    factor; do **not** multiply this probability onto an S-factor σ that already
    contains Gamow penetration (that double-counts e^{-2πη}).
    """
    p_gamow = _bare_gamow_factor(config)
    p_enhanced = p_gamow * max(float(enhancement), 0.0)
    return float(min(p_enhanced, 1.0))


def _resolve_enhancement_factor(config: SimulationConfig, tunneling_prob: float) -> float:
    """Map legacy ``tunneling_prob`` argument to a Gamow-free enhancement factor.

    Call conventions:
    - ``tunneling_prob >= 1``: treat as phenomenological enhancement f (UQ / tests).
    - ``0 < tunneling_prob < 1``: legacy ``P_gamow × f`` from
      ``calculate_tunneling_probability``; recover ``f = tunneling_prob / P_gamow``.
    """
    tp = float(tunneling_prob)
    if not np.isfinite(tp) or tp <= 0.0:
        return 0.0
    if tp >= 1.0:
        return float(min(tp, MAX_ENHANCEMENT_FACTOR))
    p_bare = _bare_gamow_factor(config)
    if p_bare <= 0.0:
        return 0.0
    return float(min(tp / p_bare, MAX_ENHANCEMENT_FACTOR))


def calculate_reaction_rate(
    config: SimulationConfig,
    tunneling_prob: float,
    *,
    screening_energy_keV: float = 0.0,
) -> float:
    """Volumetric fusion rate R_V = n1 n2/(1+δ12) σ(E) v × f_enh [reactions m^{-3} s^{-1}].

    The channel, μ, Z1 Z2 and pair density come from the run's ``ReactionSpec``
    (Review 03 P0-02); the populations are occupied-interstitial densities from
    ``config.host_densities()`` (P0-03), not electron density / Z. ``σ(E)`` from the astrophysical S-factor already includes
    **one** Gamow factor. ``tunneling_prob`` is interpreted as a Gamow-free
    enhancement (or legacy P_gamow×f — see ``_resolve_enhancement_factor``).
    No artificial σ floor.

    Returns ``0.0`` when ``resolve_reaction_identity(config).rate_status`` is not
    ``"computed"`` (unsupported channel or unknown population). That value means
    *not computed*; callers report the status beside it.
    """
    identity = resolve_reaction_identity(config)
    if not identity.is_rate_computable:
        return 0.0
    return two_body_rate_terms(
        identity,
        config.temperature,
        enhancement=_resolve_enhancement_factor(config, tunneling_prob),
        screening_shift_keV=float(screening_energy_keV),
    ).rate_per_m3_s
