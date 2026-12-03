"""Palladium liquid-phase TheoryModule (Phase B physics Prefer-merge).

Pd-host only — never blend with Ni. Three locked heating source terms
(``P_joule`` / ``P_resistive`` / ``P_photonic``), solid-phase electromigration +
Richardson–Dushman thermionic helpers, and GAP refuse for liquid-surface
``W_f`` and H/D liquid ``Z*``.

No invented nuclear rate law, no fabricated ``σ_Q``, EQ-OPEN-* stay OPEN,
``lenr_proved`` false. ``energy_output_watts`` = 0.0 until cite-gated MoE.

References:
    Michaelson (1977), J. Appl. Phys. 48, 4729 — michaelson1977
    DuBridge & Roehr (1932), Phys. Rev. 39, 99 — dubridge1932
    Cagran & Pottlacher (2006), Platinum Metals Rev. 50, 144 — cagran2006
    Verbruggen et al. (1984), Phys. Rev. Lett. 52, 1625 — verbruggen1984
    ADR_LIQUID_PHASE_PD_NI — adr_liquid_phase_pd_ni
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from scipy import constants as const

from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR
from app.physics_engine import liquid_phase_governance as lpg
from app.physics_engine.liquid_phase_helpers import (
    LETTS_CLASS_LASER_MW_CEILING,
    active_power,
    as_float,
    exploratory_enhancement,
    is_pd_host,
    mode_to_source_term,
    normalize_host,
    phase_fraction_liquid_pd,
    resolve_mode,
    resolve_powers,
    richardson_j_a_cm2,
    truthy,
)
from app.physics_engine.theory_protocol import TheoryContribution, TheoryMetadata

logger = logging.getLogger(__name__)

E_CHARGE = const.e
_PD = lpg.HOST_ANCHORS["pd"]
T_M_PD_K = float(_PD["melting_point_k"])
W_F_PD_EV = float(_PD["work_function_eV"])
RICHARDSON_A_PD = float(_PD["richardson_A_A_cm2_K2"])
# Verbruggen PRL 1984 Hall supports a direct-force contribution; total
# electromigration Z* ≈ 1 is a model assumption (not a total-Z* measurement).
Z_STAR_SOLID_H_PD = 1.0  # model assumption

_PRIMARY = [
    "Michaelson (1977), J. Appl. Phys. 48, 4729 — michaelson1977",
    "DuBridge & Roehr (1932), Phys. Rev. 39, 99 — dubridge1932",
    "Cagran & Pottlacher (2006), Platinum Metals Rev. 50, 144 — cagran2006",
    "Verbruggen et al. (1984), Phys. Rev. Lett. 52, 1625 — verbruggen1984",
]
_REFS = _PRIMARY + [
    "ADR_LIQUID_PHASE_PD_NI (Phase B) — adr_liquid_phase_pd_ni",
]


class LiquidPhasePdTheory:
    """Pd liquid-phase / heating-mode TheoryModule (materials helpers; no nuclear rate)."""

    @property
    def theory_id(self) -> str:
        return "liquid_phase_pd"

    @property
    def theory_name(self) -> str:
        return "Liquid-phase Pd (joule / resistive / photonic)"

    @property
    def description(self) -> str:
        return (
            "Palladium-host heating-mode + melt-fraction helpers: electrolytic "
            "P_joule, gaseous P_resistive, laser P_photonic; solid EM + thermionic "
            "with GAP refuse for liquid Wf / H-D Z*. Speculative exploratory; "
            "no invented nuclear rate or σ_Q."
        )

    @property
    def configurable_parameters(self) -> Dict[str, Any]:
        return {
            "host_material": {
                "default": "palladium",
                "description": "Must resolve to Pd (never Ni / blended)",
            },
            "heating_mode": {
                "default": "joule",
                "description": "joule | resistive | photonic (radiant≠photonic)",
            },
            "P_joule": {"default": 0.0, "description": "Electrolytic joule power (W)"},
            "P_resistive": {
                "default": 0.0,
                "description": "Separate heater / filament power (W)",
            },
            "P_photonic": {
                "default": 0.0,
                "description": "Absorbed laser power (W); Letts mW ≠ melt",
            },
            "cite_gated_melt": {
                "default": False,
                "description": "Arm local f_L only with cite-gated melt evidence",
            },
            "phase_fraction_liquid": {
                "default": None,
                "description": "Optional engine-supplied local film fraction [0,1]",
            },
            "e_field_V_m": {
                "default": 0.0,
                "description": "Electric field for solid EM drift (V/m)",
            },
        }

    def is_applicable(self, conditions: Dict[str, float]) -> bool:
        token = normalize_host(conditions, {})
        if is_pd_host(token):
            return True
        if token:
            return False
        return truthy(conditions.get("liquid_phase_pd")) or truthy(
            conditions.get("enable_liquid_phase_pd")
        )

    def calculate(
        self,
        conditions: Dict[str, float],
        config: Optional[Dict[str, Any]] = None,
    ) -> TheoryContribution:
        config = config or {}
        host = normalize_host(conditions, config)
        bag = {**conditions}
        if host:
            bag["host_material"] = host
        if not self.is_applicable(bag):
            return self._neutral("Pd host required (liquid_phase_pd never blends Ni)")
        if not host:
            host = "palladium"

        temperature_k = as_float(
            conditions.get("temperature", config.get("temperature")), 300.0
        )
        mode = resolve_mode(conditions, config)
        powers = resolve_powers(conditions, config, mode)
        p_in = active_power(powers, mode)
        source_term = mode_to_source_term(mode)

        f_l, f_l_source = phase_fraction_liquid_pd(
            temperature_k,
            conditions,
            config,
            mode=mode,
            p_photonic_w=powers["P_photonic"],
        )

        j_thermionic = richardson_j_a_cm2(
            temperature_k,
            work_function_eV=W_F_PD_EV,
            richardson_a=RICHARDSON_A_PD,
        )
        liquid_wf_gap = None
        j_note = "solid_polycrystal_wf"
        if f_l > 0.0:
            liquid_wf_gap = lpg.refuse_gap("liquid_surface_work_function_pd")
            j_note = "solid_wf_used_liquid_surface_wf_gap"

        e_field = as_float(conditions.get("e_field_V_m", config.get("e_field_V_m")), 0.0)
        if f_l > 0.0:
            em_status: Dict[str, Any] = lpg.refuse_gap("z_star_h_liquid_pd")
            z_star = None
        else:
            z_star = Z_STAR_SOLID_H_PD
            em_status = {
                "status": "SOLID_OK",
                "gap": False,
                "z_star": z_star,
                "force_N": z_star * E_CHARGE * e_field,
                "cite": "verbruggen1984",
                "label": "model assumption",
                "note": (
                    "solid_pd_h_zstar_model_assumption_while_f_L_zero;"
                    "verbruggen_hall_direct_force_not_total_zstar_measurement"
                ),
            }

        enhancement = exploratory_enhancement(
            f_l=f_l, temperature_k=temperature_k, j_thermionic=j_thermionic
        )
        sigma_q_refuse = lpg.refuse_gap("literature_reported_sigma_q_from_melt_helpers")
        letts_refuse = None
        if mode == "photonic" and powers["P_photonic"] * 1e3 <= LETTS_CLASS_LASER_MW_CEILING:
            letts_refuse = lpg.refuse_gap("letts_mw_as_pd_melt_validation")

        return TheoryContribution(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            enhancement_factor=enhancement,
            reaction_rate_modifier=1.0,
            energy_output_watts=0.0,
            observables={
                "product_He4": 0.0,
                "product_neutrons": 0.0,
                "product_gamma": 0.0,
                "phase_fraction_liquid": f_l,
                "melting_point_k": T_M_PD_K,
                "temperature_k": temperature_k,
                "P_joule": powers["P_joule"],
                "P_resistive": powers["P_resistive"],
                "P_photonic": powers["P_photonic"],
                "P_in": p_in,
                "thermionic_J_A_cm2": j_thermionic,
                "work_function_eV": W_F_PD_EV,
                "richardson_A_A_cm2_K2": RICHARDSON_A_PD,
                "z_star_solid_h": float(z_star) if z_star is not None else 0.0,
                "e_field_V_m": e_field,
                "phenomenological_only": 1.0,
                "nuclear_rate_law": 0.0,
            },
            parameters_used={
                "host_material": host,
                "heating_mode": mode,
                "source_term": source_term,
                "temperature": temperature_k,
                "phase_fraction_liquid": f_l,
                "phase_fraction_source": f_l_source,
                "P_joule": powers["P_joule"],
                "P_resistive": powers["P_resistive"],
                "P_photonic": powers["P_photonic"],
                "cite_gated_melt": bool(
                    truthy(conditions.get("cite_gated_melt", config.get("cite_gated_melt")))
                ),
            },
            is_applicable=True,
            confidence=0.25,
            claim_tier=lpg.CLAIM_TIER,
            evidence_class="exploratory",
            reproducibility_tier="exploratory",
            references=list(_REFS),
            primary_sources=list(_PRIMARY),
            theory_model_version="liquid_phase_pd_v1",
            author_equations_vs_simulator_approximations={
                "nuclear_rate_law": "not_implemented_materials_helper_only",
                "energy_output_watts": "stub_zero_until_cite_gated_calorimetry",
                "liquid_surface_work_function": "GAP_refuse_invent",
                "z_star_h_liquid_pd": "GAP_refuse_invent",
                "phase_fraction_liquid": f_l_source,
                "thermionic": j_note,
            },
            source_domain_limits=[
                "Pd host only — never blend Ni coefficients.",
                "Three heating knobs remain distinct (no collapsed heat_power).",
                "Solid Wf / Z* only; liquid Wf and liquid H/D Z* are GAP.",
                "Letts-class ≤30 mW photonic is not Pd melt validation.",
                "Local f_L default — not bulk cathode liquefaction.",
            ],
            model_fidelity="phenomenological",
            empirical_support="speculative",
            taxonomy_kind="named_theory",
            falsification_conditions=[
                "Bulk electrolytic Pd melt while aqueous electrolyte remains intact at ~1 atm → over-predicted bulk T.",
                "Thermionic current at F&P bath T comparable to electrolytic current → Wf/regime misuse.",
                "Using solid Pd–H Z* unchanged for fully liquid film without GAP label → dishonest EM.",
                "Treating Letts ≤30 mW as Pd melt-pool evidence → false photonic regime.",
                "Porting Ni liquid κ/Z*/experiment classes into this module → host-blend violation.",
                "Closing EQ-OPEN-* or setting lenr_proved from melt/EM/thermionic helpers → governance violate.",
            ],
            predicted_signatures=[
                {
                    "id": "phase_fraction_liquid",
                    "polarity": "local_film_optional",
                    "regime": "cite_gated_high_T_or_engine_supplied",
                },
                {
                    "id": "product_He4",
                    "polarity": "absent",
                    "regime": "materials_helper_no_nuclear_rate",
                },
            ],
            provenance={
                "source": "adr_liquid_phase_pd_ni",
                "validation_status": "unvalidated",
                "model_version": "liquid_phase_pd_v1",
                "implementation_role": "materials_heating_helper",
                "no_invented_rate_law": True,
                "no_fabricated_sigma_q": True,
                "host_material": host,
                "heating_mode": mode,
                "source_term": source_term,
                "lenr_proved": False,
                "eq_open_closed": False,
                "discovery_moe": False,
                "em_status": em_status,
                "liquid_wf_gap": liquid_wf_gap,
                "sigma_q_refuse": sigma_q_refuse,
                "letts_melt_refuse": letts_refuse,
                "max_enhancement_factor": float(MAX_ENHANCEMENT_FACTOR),
            },
        )

    def get_metadata(self) -> TheoryMetadata:
        return TheoryMetadata(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            description=self.description,
            configurable_parameters=self.configurable_parameters,
            references=list(_REFS),
            category="mechanism",
            primary_sources=list(_PRIMARY),
            theory_model_version="liquid_phase_pd_v1",
            model_fidelity="phenomenological",
            empirical_support="speculative",
            taxonomy_kind="named_theory",
            display_model_version="Liquid-phase Pd v1 (materials helper)",
            identifiability_warnings=[
                "No nuclear wattage; do not fit contested excess heat from this module.",
                "Liquid Wf and liquid H/D Z* remain GAP — refuse invent.",
            ],
        )

    def _neutral(self, reason: str) -> TheoryContribution:
        logger.debug("liquid_phase_pd not applicable: %s", reason)
        return TheoryContribution(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            enhancement_factor=1.0,
            reaction_rate_modifier=1.0,
            energy_output_watts=0.0,
            observables={
                "product_He4": 0.0,
                "product_neutrons": 0.0,
                "product_gamma": 0.0,
                "phase_fraction_liquid": 0.0,
                "phenomenological_only": 1.0,
            },
            parameters_used={},
            is_applicable=False,
            confidence=0.0,
            claim_tier=lpg.CLAIM_TIER,
            evidence_class="exploratory",
            reproducibility_tier="exploratory",
            references=list(_REFS),
            primary_sources=list(_PRIMARY),
            theory_model_version="liquid_phase_pd_v1",
            model_fidelity="phenomenological",
            empirical_support="speculative",
            provenance={
                "source": "adr_liquid_phase_pd_ni",
                "validation_status": "unvalidated",
                "model_version": "liquid_phase_pd_v1",
                "implementation_role": "materials_heating_helper",
                "no_invented_rate_law": True,
                "lenr_proved": False,
                "eq_open_closed": False,
                "discovery_moe": False,
                "reason": reason,
            },
        )
