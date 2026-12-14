"""Two-body kernel results for the rate evaluator (Review 03 P0-01, P1-06).

``maxwellian_sigmav`` is the thermal reference: R = n1 n2/(1+δ12)·⟨σv⟩·f with a
Maxwellian ⟨σv⟩ (``thermal_sigmav``). ``single_energy_kT_proxy`` is σ(kT)·v̄,
kept selectable and reported beside the Maxwellian value as a labelled proxy.
"""
from __future__ import annotations

from typing import Any, Dict

from .config import SimulationConfig
from .cross_sections import calculate_tunneling_probability, two_body_rate_terms
from .reaction_identity import resolve_reaction_identity
from .reaction_rate_engine import RateMode, ReactionRateResult
from .thermal_sigmav import ENERGY_MAXWELLIAN, ENERGY_SINGLE_KT_PROXY, thermal_rate_terms

TWO_BODY_ENERGY_DISTRIBUTIONS = (ENERGY_MAXWELLIAN, ENERGY_SINGLE_KT_PROXY)
_REFERENCES = ["gamow1928", "standard thermonuclear <sigma v>"]
_NOTES = {
    ENERGY_MAXWELLIAN: (
        "Free-particle two-body reference rate with a Maxwellian <sigma v> "
        "(Gamow-form S-factor cross section, log-space quadrature). The constant S0 "
        "is extrapolated wherever s_factor_range_status is not within_declared_range. "
        "Not a validated lattice-LENR mechanism; see paper §5A.3."
    ),
    ENERGY_SINGLE_KT_PROXY: (
        "Single-energy proxy sigma(E = kT)·v̄, not a Maxwellian <sigma v>. "
        "Not a validated lattice-LENR mechanism; see paper §5A.3."
    ),
}


def _proxy_provenance(proxy) -> Dict[str, Any]:
    return {
        "energy_distribution": ENERGY_SINGLE_KT_PROXY,
        "e_cm_keV": proxy.e_cm_keV,
        "e_eff_keV": proxy.e_eff_keV,
        "sommerfeld_eta": proxy.sommerfeld_eta,
        "cross_section_m2": proxy.sigma_m2,
        "log10_cross_section_m2": proxy.log10_sigma_m2,
        "v_mean_m_s": proxy.v_mean_m_s,
        "log10_rate_per_m3_s": proxy.log10_rate_per_m3_s,
        "rate_value_status": proxy.rate_value_status,
    }


def two_body_result(
    config: SimulationConfig,
    *,
    energy_distribution: str,
    enhancement: float,
    screening_shift_ev: float,
    is_reference_form: bool,
) -> ReactionRateResult:
    """Evaluate one two-body model; a Maxwellian result also carries the kT proxy under ``single_energy_proxy``."""
    identity = resolve_reaction_identity(config)
    proxy = two_body_rate_terms(
        identity, config.temperature, enhancement=enhancement, screening_shift_keV=screening_shift_ev / 1000.0,
    )
    shared = {
        "enhancement": proxy.enhancement,
        "tunneling_probability": calculate_tunneling_probability(config, proxy.enhancement),
        "screening_shift_eV": float(screening_shift_ev),
    }
    if energy_distribution == ENERGY_MAXWELLIAN:
        thermal = thermal_rate_terms(
            identity, config.temperature, enhancement=enhancement, screening_shift_ev=screening_shift_ev,
        )
        rate = thermal.rate_per_m3_s
        provenance = {**shared, **thermal.as_provenance(), "single_energy_proxy": _proxy_provenance(proxy)}
    else:
        rate = proxy.rate_per_m3_s
        provenance = {**shared, **_proxy_provenance(proxy)}
    notes = _NOTES[energy_distribution]
    if not identity.is_rate_computable:
        notes += f" Rate not computed for {identity.spec.reaction_id}: {identity.spec.status_reason}"
    return ReactionRateResult(
        rate_per_m3_s=rate,
        mode=RateMode.TWO_BODY.value,
        claim_tier="established_reference" if is_reference_form else "speculative_exploratory",
        collective_factor=1.0,
        references=list(_REFERENCES),
        provenance=provenance,
        notes=notes,
        rate_status=identity.rate_status,
        reaction=identity.as_dict(),
    )


__all__ = ["TWO_BODY_ENERGY_DISTRIBUTIONS", "two_body_result"]
