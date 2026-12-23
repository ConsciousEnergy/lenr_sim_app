"""Reaction-rate engine with selectable physical formalisms (Phase 5 / RR-006).

Provides *explicitly labelled* rate modes so the conservative baseline and the
speculative CMNS formalisms never silently replace one another:

- ``two_body`` -- textbook free-particle thermonuclear rate
  ``n^2/(1+δ) <sigma v> f`` with a Maxwellian ``<sigma v>`` (Review 03 P1-06).
  Claim tier: ``established_reference``.
- ``trapped_state`` -- Fermi's-golden-rule / TSC-style rate at sub-pm
  separation (Takahashi 2016). Claim tier: ``speculative_exploratory``.
- ``three_body`` -- cavitation-localized multi-species chain
  ``p + e⁻ → n + ν_e`` then ``n + d → products`` (Widom–Larsen class +
  Oppenheimer–Phillips / NASA LCF capture). Claim tier:
  ``speculative_exploratory``. Models the abundance of protons, electrons,
  and deuterons under extreme localized compression — not a validated LENR
  mechanism.

A bounded ``collective_factor`` models coherent participation as a **linear**
clamp ``min(N, MAX_COLLECTIVE_FACTOR)`` (not N² Dicke scaling). Documented model
assumption; hard-capped so it cannot dominate without bound.

Design rules honoured:
- RORO: functions receive a ``SimulationConfig`` (+ scalars) and return a
  ``ReactionRateResult`` object.
- Backward compatible: default remains ``two_body``.
- Every result carries its claim tier and citation keys for provenance/export.
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple

import numpy as np
from scipy import constants as const

from app.physics_engine.rate_availability import serialized_rate_per_m3_s
from app.physics.weak_interaction import (
    ULM_FACTOR_EXACT_ZERO,
    ULM_FACTOR_UNDERFLOW,
    ULM_MASS_THRESHOLD,
    WEAK_CROSS_SECTION_ENERGY_BASIS,
    WEAK_CROSS_SECTION_SCENARIO_ENERGY_EV,
    calculate_weak_interaction_cross_section,
    is_ulm_mass_sufficient,
    ulm_channel_factor,
)

from .config import SimulationConfig
from .cross_sections import calculate_reaction_rate as _two_body_rate
from .cross_sections import calculate_tunneling_probability
from .power_q_channel import (
    DEFAULT_POWER_Q_CHANNEL,
    power_falsifier_provenance,
    resolve_power_q_channel,
)
from .reaction_identity import resolve_reaction_identity
from .reaction_spec import CHANNEL_POPULATION_UNKNOWN, RATE_COMPUTED
from .tsc_formation_yield import (
    FORMATION_LEGACY,
    RATE_NOT_COMPUTABLE,
    YIELD_LEGACY_WKB,
    assemble_trapped_state_decomposition,
    author_speculation_documentation,
    formation_provenance_scalars,
    normalize_formation_model,
    normalize_yield_model,
)
from app.physics_engine.many_body.fgr_model import (
    GeometryMode,
    MAX_COLLECTIVE_FACTOR,
    collective_linear,
    compute_fgr_volumetric_rate,
    fcc_d_dd_m,
    resolve_p_occ,
    trap_separation_m as fgr_trap_separation_m,
)

KB = const.k
E_CHARGE = const.e
C = const.c
ALPHA = const.alpha
HBAR = const.hbar

# Hard cap on the coherent many-body enhancement (model assumption, RR-006).
# Defined in many_body.fgr_model; re-exported for backward compatibility.
DEFAULT_TRAP_SEPARATION_M: float = 25e-12   # simulator assumption RR-006 (25 pm); not Takahashi's TSC minimum (~25 fm)
DEFAULT_CLUSTER_LIFETIME_S: float = 1e-20   # collapse timescale
DEFAULT_TRAP_NUCLEAR_RADIUS_M: float = 5e-15
# Calorimetry-scale ceiling for volumetric power (≈1 kW/cm³); governance falsifier.
MAX_PHYSICAL_POWER_DENSITY_W_M3: float = 1e9
# Default proton fraction among loaded hydrogen isotopes (cavitation H/D mix).
DEFAULT_PROTON_FRACTION: float = 0.1
# Default cavitation compression (density scale factor on n_e, n_p, n_d).
DEFAULT_COMPRESSION_RATIO: float = 10.0
# Unresolved chain / MeV-gap efficiency (default << 1 — do not silently assume 1).
DEFAULT_THREE_BODY_CONVERSION: float = 1e-6
# Widom–Larsen electron mass renormalization m*/m_e; scenario input above
# β₀ = (m_n − m_p)/m_e ≈ 2.531, not a measured value (Tennfors 2013).
DEFAULT_MASS_RENORMALIZATION: float = 4.0


class RateMode(str, Enum):
    """Selectable reaction-rate formalism."""

    TWO_BODY = "two_body"
    TRAPPED_STATE = "trapped_state"
    THREE_BODY = "three_body"


@dataclass(frozen=True)
class ReactionRateResult:
    """Structured reaction-rate output (reactions per m^3 per s)."""

    rate_per_m3_s: float
    mode: str
    claim_tier: str
    collective_factor: float
    references: List[str] = field(default_factory=list)
    provenance: Dict[str, float] = field(default_factory=dict)
    notes: str = ""
    # "computed", or the ReactionSpec status explaining why the kernel keeps a
    # placeholder 0.0. JSON serialization emits null for an unavailable rate.
    rate_status: str = RATE_COMPUTED
    reaction: Dict[str, object] = field(default_factory=dict)
    # Set by rate_evaluator.evaluate_rate (Review 03 P0-01); empty for direct kernel calls.
    model: Dict[str, object] = field(default_factory=dict)

    def as_dict(self) -> Dict[str, object]:
        out: Dict[str, object] = {
            "rate_per_m3_s": float(self.rate_per_m3_s),
            "mode": self.mode,
            "claim_tier": self.claim_tier,
            "collective_factor": float(self.collective_factor),
            "references": list(self.references),
            "provenance": dict(self.provenance),
            "notes": self.notes,
            "rate_status": self.rate_status,
            "reaction": dict(self.reaction),
        }
        out["rate_per_m3_s"] = serialized_rate_per_m3_s(out)
        if self.model:
            out["model_id"] = self.model.get("model_id")
            out["model"] = dict(self.model)
        return out


def _reactant_number_density(config: SimulationConfig) -> Optional[float]:
    """Occupied-interstitial (loaded-isotope) density in m^-3 (Review 03 P0-03).

    ``loading_ratio`` x ``active_fraction`` x host-site density from the crystal
    structure; independent of the mobile-electron density. ``None`` if unknown.
    """
    return config.host_densities().occupied_interstitial_density_m3


def _population_unknown_result(
    mode: RateMode, references: List[str], notes: str
) -> ReactionRateResult:
    return ReactionRateResult(
        rate_per_m3_s=0.0,
        mode=mode.value,
        claim_tier="speculative_exploratory",
        collective_factor=1.0,
        references=references,
        notes=f"{notes} Rate not computed: host-site density unknown.",
        rate_status=CHANNEL_POPULATION_UNKNOWN,
    )


def _gamow_penetration(config: SimulationConfig, separation_m: float) -> float:
    """WKB barrier penetration for two like nuclei brought to ``separation_m``.

    Uses the screened-Coulomb Gamow form evaluated at the *trapped-state*
    separation. For sub-picometre separation this is vastly larger than the
    thermal two-body value, which is the crux of the trapped-state hypothesis.

    Sub-nuclear separations are clamped to the nuclear radius so the path never
    silently returns ``p_barrier = 1.0`` (perfect conversion / MeV-gap blow-up).
    """
    z1 = z2 = config.reactant.atomic_number
    sep = max(float(separation_m), DEFAULT_TRAP_NUCLEAR_RADIUS_M)
    m_reduced = 0.5 * config.reactant.atomic_mass * const.u
    # Coulomb barrier height at the trapped separation (J).
    v_coulomb = (z1 * z2 * E_CHARGE**2) / (
        4.0 * np.pi * const.epsilon_0 * sep
    )
    # WKB width: at least one nuclear radius so penetration stays strictly < 1.
    width = max(sep - DEFAULT_TRAP_NUCLEAR_RADIUS_M, DEFAULT_TRAP_NUCLEAR_RADIUS_M)
    kappa = np.sqrt(max(2.0 * m_reduced * v_coulomb, 0.0)) / HBAR
    exponent = float(np.clip(-2.0 * kappa * width, -700.0, 0.0))
    return float(np.exp(exponent))


def _log10_product(factors: Tuple[float, ...], log10_tail: Optional[float]) -> Optional[float]:
    """log10 of ∏ factors · 10^log10_tail; None when the product is an exact zero."""
    if log10_tail is None or any(not f > 0.0 for f in factors):
        return None
    return float(sum(math.log10(f) for f in factors) + log10_tail)


def _rate_value_status(rate: float, log10_rate: Optional[float]) -> str:
    if log10_rate is None:
        return ULM_FACTOR_EXACT_ZERO
    return ULM_FACTOR_UNDERFLOW if rate < sys.float_info.min else "finite"


def _collective_factor(n_coherent: float) -> float:
    """Bounded coherent participation factor (delegates to FGR library)."""
    return collective_linear(n_coherent)


def _resolve_trap_separation_m(
    trap_separation_m: float,
    geometry_mode: Optional[str],
) -> float:
    if geometry_mode in {GeometryMode.FCC_TETRAHEDRAL.value, GeometryMode.TRAP_25PM.value}:
        return fgr_trap_separation_m(geometry_mode)
    return float(trap_separation_m)


def compute_two_body_rate(
    config: SimulationConfig, enhancement: float
) -> ReactionRateResult:
    """Conservative baseline rate with a Maxwellian <sigma v>; ``enhancement`` is the multiplier f."""
    identity = resolve_reaction_identity(config)
    rate = _two_body_rate(config, enhancement)
    notes = (
        "Free-particle two-body reference rate with a Maxwellian <sigma v>. "
        "Not a validated lattice-LENR mechanism; see paper §5A.3."
    )
    if not identity.is_rate_computable:
        notes += f" Rate not computed for {identity.spec.reaction_id}: {identity.spec.status_reason}"
    return ReactionRateResult(
        rate_per_m3_s=float(rate),
        mode=RateMode.TWO_BODY.value,
        claim_tier="established_reference",
        collective_factor=1.0,
        references=["gamow1928", "standard thermonuclear <sigma v>"],
        provenance={
            "enhancement": float(enhancement),
            "tunneling_probability": calculate_tunneling_probability(config, enhancement),
        },
        notes=notes,
        rate_status=identity.rate_status,
        reaction=identity.as_dict(),
    )


def compute_trapped_state_rate(
    config: SimulationConfig,
    *,
    trap_separation_m: float = DEFAULT_TRAP_SEPARATION_M,
    geometry_mode: Optional[str] = None,
    cluster_lifetime_s: float = DEFAULT_CLUSTER_LIFETIME_S,
    n_coherent: float = 1.0,
    fusion_probability: float = 1.0,
    p4_occupation: Optional[float] = None,
    power_q_channel: str = DEFAULT_POWER_Q_CHANNEL,
    formation_model: str = FORMATION_LEGACY,
    q_tsc_m3_s: Optional[float] = None,
    yield_model: str = YIELD_LEGACY_WKB,
) -> ReactionRateResult:
    """Trapped-state (TSC / Fermi-golden-rule) rate. Speculative claim tier.

    Formation × yield split (Review 03 p1-tsc-formation-yield-split):

    - ``formation_model=legacy_n_sites_p_occ_inv_tau`` (default): the named
      legacy volumetric formula; provenance reports the implied
      ``Q_tsc = n_sites · P_occ / τ``.
    - ``formation_model=q_tsc_times_eta``: ``R = Q_tsc · η``. ``Q_tsc`` has no
      default; status is ``not_computable`` until ``q_tsc_m3_s`` is supplied.

    ``η`` comes from ``yield_model`` (legacy WKB rectangle bookkeeping, or the
    paper unit-yield estimate). Never feeds scoring, EQ-OPEN, claim tiers or
    ``lenr_proved``.
    """
    formation = normalize_formation_model(formation_model)
    yield_id = normalize_yield_model(yield_model)
    q_channel = resolve_power_q_channel(power_q_channel)
    n_reactant = _reactant_number_density(config)
    if n_reactant is None:
        return _population_unknown_result(
            RateMode.TRAPPED_STATE, ["takahashi2016", "floquetwkb2026"], "Trapped-state FGR rate."
        )
    n_sites = 0.5 * n_reactant
    sep = _resolve_trap_separation_m(trap_separation_m, geometry_mode)
    if p4_occupation is not None:
        p_occ, p_occ_model = resolve_p_occ(
            config.loading_ratio, p4_occupation=p4_occupation
        )
    else:
        p_occ, p_occ_model = 1.0, "unity_default"
    p_barrier = _gamow_penetration(config, sep)
    fgr = compute_fgr_volumetric_rate(
        n_sites=n_sites,
        p_occ=p_occ,
        gamma_tun=p_barrier,
        f_nuc=fusion_probability,
        cluster_lifetime_s=cluster_lifetime_s,
        n_coherent=n_coherent,
    )
    collective = fgr["C_lin"]
    split = assemble_trapped_state_decomposition(
        formation_model=formation,
        yield_model=yield_id,
        n_sites_m3=fgr["n_sites"],
        p_occ=fgr["P_occ"],
        cluster_lifetime_s=fgr["cluster_lifetime_s"],
        gamma_tun=fgr["Gamma_tun"],
        f_nuc=fgr["f_nuc"],
        c_lin=collective,
        q_tsc_m3_s=q_tsc_m3_s,
    )
    rate = float(split["rate_per_m3_s"])
    rate_status = str(split["rate_status"])
    power = power_falsifier_provenance(rate, q_channel, MAX_PHYSICAL_POWER_DENSITY_W_M3)
    speculation = author_speculation_documentation()
    notes = (
        "Trapped-state rate with explicit formation × yield bookkeeping "
        "(EQ-NBODY-FGR-01; Review 03 p1-tsc-formation-yield-split). Speculative: "
        "magnitude depends on trap geometry, occupation and Q_tsc. "
        "fusion_probability defaults to 1.0 (MeV-gap / nuclear matrix element "
        "unresolved). P_occ defaults to 1.0 for backward compatibility. "
        f"formation_model={formation}; yield_model={yield_id}."
    )
    if rate_status == RATE_NOT_COMPUTABLE:
        notes += " Rate not computable: Q_tsc was not supplied."
    return ReactionRateResult(
        rate_per_m3_s=rate,
        mode=RateMode.TRAPPED_STATE.value,
        claim_tier="speculative_exploratory",
        collective_factor=collective,
        references=["takahashi2016", "floquetwkb2026"],
        provenance={
            "trap_separation_m": float(sep),
            "geometry_mode": geometry_mode or "trap_25pm_default",
            "cluster_lifetime_s": float(fgr["cluster_lifetime_s"]),
            "barrier_penetration": float(p_barrier),
            "fusion_probability": fgr["f_nuc"],
            "P_occ": fgr["P_occ"],
            "P_occ_model": 1.0 if p_occ_model == "unity_default" else 0.0,
            "p_occ_model_id": p_occ_model,
            "n_sites_m3": fgr["n_sites"],
            "occupied_interstitial_density_m3": float(n_reactant),
            "n_coherent": float(n_coherent),
            "formation_model_id": formation,
            "yield_model_id": yield_id,
            "q_tsc_source_id": str(split.get("q_tsc_source") or "missing"),
            "eta_basis": str(split.get("eta_basis") or ""),
            "paper_decomposition": str(split.get("paper_decomposition") or ""),
            "legacy_decomposition": str(split.get("legacy_decomposition") or ""),
            "author_speculation_scenario_id": str(speculation["scenario_id"]),
            "author_speculation_source": str(speculation["source"]),
            "not_computable_reason": str(split.get("not_computable_reason") or ""),
            **formation_provenance_scalars(split),
            **power,
            "fgr_Gamma_tun": fgr["Gamma_tun"],
            "fgr_C_lin": fgr["C_lin"],
        },
        notes=notes,
        rate_status=RATE_COMPUTED if rate_status == "computed" else rate_status,
    )


def compute_three_body_rate(
    config: SimulationConfig,
    *,
    compression_ratio: float = DEFAULT_COMPRESSION_RATIO,
    proton_fraction: float = DEFAULT_PROTON_FRACTION,
    conversion_probability: float = DEFAULT_THREE_BODY_CONVERSION,
    n_coherent: float = 1.0,
    mass_renormalization: float = DEFAULT_MASS_RENORMALIZATION,
    power_q_channel: str = DEFAULT_POWER_Q_CHANNEL,
) -> ReactionRateResult:
    """Cavitation-localized three-species chain (p + e⁻ + d). Speculative.

    Bookkeeping model for the multi-species environment under extreme localized
    compression (bubble collapse / NAE hotspots):

    1. ``p + e⁻ → n + ν_e`` — weak / ULM capture. Opens when the total
       effective mass ``m*/m_e`` reaches β₀ = (m_n − m_p)/m_e ≈ 2.531
       (``weak_interaction.ulm_mass_threshold``); otherwise the free-particle
       Boltzmann factor ``exp(-0.782 MeV / kT)`` applies, carried in log10
       with a status instead of a clamp (Review 03 P0-04). Tennfors (2013)
       critiques the ULM assumptions — they remain visible in provenance.
    2. ``n + d → products`` — barrier-free capture follow-on (OP / NASA LCF);
       efficiency folded into ``conversion_probability`` (default 1e-6).

    Volumetric neutron production uses ``n_p n_e σ_weak v_th`` (compressed
    densities; σ_weak at a fixed 1 MeV scenario point), then
    ``R_3 = R_n · f_capture · η_conv · C``.

    Claim tier: ``speculative_exploratory``. Does not replace ``two_body``.
    """
    q_channel = resolve_power_q_channel(power_q_channel)
    compress = max(float(compression_ratio), 1.0)
    f_p = float(np.clip(proton_fraction, 0.0, 1.0))
    eta = float(np.clip(conversion_probability, 0.0, 1.0))
    mass_ratio = max(float(mass_renormalization), 0.0)

    n_interstitial = _reactant_number_density(config)
    if n_interstitial is None:
        return _population_unknown_result(
            RateMode.THREE_BODY, ["widomlarsen2006", "tennfors2013"], "Three-body cavitation chain."
        )
    n_loaded = n_interstitial * compress
    n_d = n_loaded * (1.0 - f_p)
    n_p = n_loaded * f_p
    n_e = float(config.host_material.electron_density) * compress

    T = float(config.temperature)
    channel = ulm_channel_factor(mass_ratio, T)
    sigma = float(calculate_weak_interaction_cross_section(WEAK_CROSS_SECTION_SCENARIO_ENERGY_EV))
    v_th = float(np.sqrt(2.0 * KB * T / const.m_e)) if T > 0 else 0.0

    r_neutron = n_p * n_e * sigma * v_th * channel.value
    f_capture = float(n_d / (n_d + n_p + 1.0)) if (n_d + n_p) > 0 else 0.0
    collective = _collective_factor(n_coherent)
    rate = r_neutron * f_capture * eta * collective
    log10_rate = _log10_product(
        (n_p, n_e, sigma, v_th, f_capture, eta, collective), channel.log10_value
    )

    power = power_falsifier_provenance(rate, q_channel, MAX_PHYSICAL_POWER_DENSITY_W_M3)

    return ReactionRateResult(
        rate_per_m3_s=float(rate),
        mode=RateMode.THREE_BODY.value,
        claim_tier="speculative_exploratory",
        collective_factor=collective,
        references=[
            "widomlarsen2006",
            "tennfors2013",
            "steinetz2020exp",
            "pines2020theory",
            "miles1993",
        ],
        provenance={
            "compression_ratio": compress,
            "proton_fraction": f_p,
            "n_p_m3": float(n_p),
            "n_d_m3": float(n_d),
            "n_e_m3": float(n_e),
            "mass_renormalization": mass_ratio,
            "mass_threshold_ratio": float(ULM_MASS_THRESHOLD.total_mass_ratio),
            "mass_threshold_added_ratio": float(ULM_MASS_THRESHOLD.added_mass_ratio),
            "mass_sufficient": 1.0 if is_ulm_mass_sufficient(mass_ratio) else 0.0,
            "channel_factor": float(channel.value),
            "log10_channel_factor": channel.log10_value,
            "channel_factor_status": channel.status,
            "weak_cross_section_m2": sigma,
            "weak_cross_section_energy_eV": WEAK_CROSS_SECTION_SCENARIO_ENERGY_EV,
            "weak_cross_section_energy_basis": WEAK_CROSS_SECTION_ENERGY_BASIS,
            "neutron_production_m3_s": float(r_neutron),
            "nd_capture_fraction": f_capture,
            "conversion_probability": eta,
            "n_coherent": float(n_coherent),
            "log10_rate_per_m3_s": log10_rate,
            "rate_value_status": _rate_value_status(rate, log10_rate),
            **power,
        },
        notes=(
            "Three-body cavitation chain: p+e⁻→n then n+d→products. "
            "Speculative (Widom–Larsen mass renormalization + OP/NASA LCF). "
            "conversion_probability defaults to 1e-6. "
            "m*/m_e is a scenario input; σ_weak uses a fixed 1 MeV scenario point. "
            "Tennfors (2013) critiques of ULM assumptions apply. "
            "Does not replace the two_body baseline."
        ),
    )


def compute_reaction_rate(
    config: SimulationConfig,
    enhancement: float,
    *,
    mode: RateMode | str = RateMode.TWO_BODY,
    n_coherent: float = 1.0,
    trap_separation_m: float = DEFAULT_TRAP_SEPARATION_M,
    geometry_mode: Optional[str] = None,
    cluster_lifetime_s: float = DEFAULT_CLUSTER_LIFETIME_S,
    fusion_probability: float = 1.0,
    p4_occupation: Optional[float] = None,
    compression_ratio: float = DEFAULT_COMPRESSION_RATIO,
    proton_fraction: float = DEFAULT_PROTON_FRACTION,
    conversion_probability: float = DEFAULT_THREE_BODY_CONVERSION,
    mass_renormalization: float = DEFAULT_MASS_RENORMALIZATION,
    power_q_channel: str = DEFAULT_POWER_Q_CHANNEL,
    formation_model: str = FORMATION_LEGACY,
    q_tsc_m3_s: Optional[float] = None,
    yield_model: str = YIELD_LEGACY_WKB,
) -> ReactionRateResult:
    """Dispatch to the requested rate formalism (RORO).

    Defaults to the conservative ``two_body`` mode for backward compatibility.
    ``enhancement`` is the two-body multiplier f (never a probability).
    ``power_q_channel`` applies to the two speculative modes only.
    """
    mode_value = mode.value if isinstance(mode, RateMode) else str(mode).lower()
    if mode_value == RateMode.TRAPPED_STATE.value:
        return compute_trapped_state_rate(
            config,
            trap_separation_m=trap_separation_m,
            geometry_mode=geometry_mode,
            cluster_lifetime_s=cluster_lifetime_s,
            n_coherent=n_coherent,
            fusion_probability=fusion_probability,
            p4_occupation=p4_occupation,
            power_q_channel=power_q_channel,
            formation_model=formation_model,
            q_tsc_m3_s=q_tsc_m3_s,
            yield_model=yield_model,
        )
    if mode_value == RateMode.THREE_BODY.value:
        return compute_three_body_rate(
            config,
            compression_ratio=compression_ratio,
            proton_fraction=proton_fraction,
            conversion_probability=conversion_probability,
            n_coherent=n_coherent,
            mass_renormalization=mass_renormalization,
            power_q_channel=power_q_channel,
        )
    return compute_two_body_rate(config, enhancement)


__all__ = [
    "RateMode",
    "ReactionRateResult",
    "compute_reaction_rate",
    "compute_two_body_rate",
    "compute_trapped_state_rate",
    "compute_three_body_rate",
    "MAX_COLLECTIVE_FACTOR",
    "fcc_d_dd_m",
    "GeometryMode",
]
