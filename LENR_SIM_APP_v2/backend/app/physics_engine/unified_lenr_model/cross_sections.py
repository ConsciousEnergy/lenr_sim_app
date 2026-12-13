"""Cross section and reaction rate calculations for unified LENR model."""
from __future__ import annotations

import numpy as np
from scipy import constants as const

from .config import SimulationConfig
from .reaction_identity import resolve_reaction_identity
from app.physics_engine.mhd.nuclear_force_coupling import compute_nuclear_cross_section

# Phenomenological enhancement hard cap (paper §2.8 / RR-001). Re-exported from
# the canonical definition rather than redeclared: a second literal here could
# drift from constants.py and silently change the governance ceiling on one path.
from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR

KB = const.k
E_CHARGE = const.e
C = const.c
ALPHA = const.alpha

__all__ = ["MAX_ENHANCEMENT_FACTOR"]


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
    spec = identity.spec
    T = config.temperature
    v_thermal = np.sqrt(8 * KB * T / (np.pi * spec.reduced_mass_kg))
    e_cm_kev = max(KB * T / (1e3 * E_CHARGE), 1e-6)
    cross_section = compute_nuclear_cross_section(
        E_keV=e_cm_kev,
        reaction=spec.branch,
        screening_energy_keV=float(screening_energy_keV),
        z1=spec.z1,
        z2=spec.z2,
        mu_amu=spec.reduced_mass_amu,
    )
    sigma_nuclear = float(cross_section.cross_section_m2)
    if not np.isfinite(sigma_nuclear) or sigma_nuclear < 0.0:
        sigma_nuclear = 0.0
    f_enh = _resolve_enhancement_factor(config, tunneling_prob)
    return float(identity.pair_density_m3 * sigma_nuclear * v_thermal * f_enh)
