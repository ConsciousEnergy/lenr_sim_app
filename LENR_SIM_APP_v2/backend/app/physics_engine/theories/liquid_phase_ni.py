"""Nickel liquid-phase TheoryModule (Phase B physics Prefer-merge).

Ni-host only — never blend with Pd / Constantan. Three locked heating source
terms (``P_joule`` / ``P_resistive`` / ``P_photonic``), solid-phase EM +
Richardson–Dushman thermionic helpers, and GAP refuse for liquid-surface
``W_f`` and H/D liquid ``Z*``.

No invented nuclear rate law, no fabricated ``σ_Q``, EQ-OPEN-* stay OPEN,
``lenr_proved`` false. ``energy_output_watts`` = 0.0 until cite-gated MoE.

References:
    Michaelson (1977), J. Appl. Phys. 48, 4729 — michaelson1977
    Fox & Bowie (1933), Phys. Rev. 44, 345 — fox1933
    Ishikawa, Paradis & Saita (2004), J. Jpn. Inst. Met. 68, 781–786 — ishikawa2004
    RSC Periodic Table Ni — rsc_ni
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
    is_ni_host,
    mode_to_source_term,
    normalize_host,
    phase_fraction_liquid_ni,
    resolve_mode,
    resolve_powers,
    richardson_j_a_cm2,
    truthy,
)
from app.physics_engine.theory_protocol import TheoryContribution, TheoryMetadata

logger = logging.getLogger(__name__)

E_CHARGE = const.e
_NI = lpg.HOST_ANCHORS["ni"]
T_M_NI_K = float(_NI["melting_point_k"])
W_F_NI_EV = float(_NI["work_function_eV"])
RICHARDSON_A_NI = float(_NI["richardson_A_A_cm2_K2"])
# Order-of-magnitude solid interstitial wind placeholder (Lodder-class);
# NOT a Verbruggen-style Hall measurement for Ni–H. Total Z* ≈ 1 is a
# model assumption (not a measured total electromigration Z*).
Z_STAR_SOLID_H_NI = 1.0  # model assumption

_PRIMARY = [
    "Michaelson (1977), J. Appl. Phys. 48, 4729 — michaelson1977",
    "Fox & Bowie (1933), Phys. Rev. 44, 345 — fox1933",
    "Ishikawa, Paradis & Saita (2004), J. Jpn. Inst. Met. 68, 781–786 — ishikawa2004",
    "RSC Periodic Table Ni Tm=1728 K — rsc_ni",
]
_REFS = _PRIMARY + [
    "ADR_LIQUID_PHASE_PD_NI (Phase B) — adr_liquid_phase_pd_ni",
]


class LiquidPhaseNiTheory:
    """Ni liquid-phase / heating-mode TheoryModule (materials helpers; no nuclear rate)."""

    @property
    def theory_id(self) -> str:
        return "liquid_phase_ni"

    @property
    def theory_name(self) -> str:
        return "Liquid-phase Ni (joule / resistive / photonic)"

    @property
    def description(self) -> str:
        return (
            "Nickel-host heating-mode + melt-fraction helpers: electrolytic "
            "P_joule, gaseous P_resistive, laser P_photonic; solid EM + thermionic "
            "with GAP refuse for liquid Wf / H-D Z*. Speculative exploratory; "
            "never blends Pd or Constantan; no invented nuclear rate or σ_Q."
        )

    @property
    def configurable_parameters(self) -> Dict[str, Any]:
        return {
            "host_material": {
                "default": "nickel",
                "description": "Must resolve to pure Ni (never Pd / Constantan / blended)",
            },
            "heating_mode": {
                "default": "resistive",
                "description": "joule | resistive | photonic (radiant≠photonic)",
            },
            "P_joule": {"default": 0.0, "description": "Electrolytic joule power (W)"},
            "P_resistive": {
                "default": 0.0,
                "description": "Separate heater / filament power (W)",
            },
            "P_photonic": {
                "default": 0.0,
                "description": "Absorbed laser power (W); mW-class ≠ Ni melt",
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
        if is_ni_host(token):
            return True
        if token:
            return False
        return truthy(conditions.get("liquid_phase_ni")) or truthy(
            conditions.get("enable_liquid_phase_ni")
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
            return self._neutral(
                "Ni host required (liquid_phase_ni never blends Pd / Constantan)"
            )
        if not host:
            host = "nickel"

        temperature_k = as_float(
            conditions.get("temperature", config.get("temperature")), 300.0
        )
        # Ni gaseous-class default is resistive when no mode/arm is selected.
        # Do not inject configurable_parameters heating_mode into resolve_mode —
        # that would override photonic / P_joule inference.
        mode = resolve_mode(
            conditions, config, no_selection_fallback="resistive"
        )
        powers = resolve_powers(conditions, config, mode)
        p_in = active_power(powers, mode)
        source_term = mode_to_source_term(mode)

        f_l, f_l_source = phase_fraction_liquid_ni(
            temperature_k,
            conditions,
            config,
            mode=mode,
            p_photonic_w=powers["P_photonic"],
        )

        j_thermionic = richardson_j_a_cm2(
            temperature_k,
            work_function_eV=W_F_NI_EV,
            richardson_a=RICHARDSON_A_NI,
        )
        liquid_wf_gap = None
        j_note = "solid_polycrystal_wf"
        if f_l > 0.0:
            liquid_wf_gap = lpg.refuse_gap("liquid_surface_work_function_ni")
            j_note = "solid_wf_used_liquid_surface_wf_gap"

        e_field = as_float(conditions.get("e_field_V_m", config.get("e_field_V_m")), 0.0)
        if f_l > 0.0:
            em_status: Dict[str, Any] = lpg.refuse_gap("z_star_h_liquid_ni")
            z_star = None
        else:
            z_star = Z_STAR_SOLID_H_NI
            em_status = {
                "status": "SOLID_OK",
                "gap": False,
                "z_star": z_star,
                "force_N": z_star * E_CHARGE * e_field,
                "cite": "lodder_class_order_of_magnitude",
                "label": "model assumption",
                "note": (
                    "solid_ni_h_zstar_model_assumption_while_f_L_zero;"
                    "lodder_class_placeholder_not_total_zstar_measurement"
                ),
            }

        enhancement = exploratory_enhancement(
            f_l=f_l, temperature_k=temperature_k, j_thermionic=j_thermionic
        )
        sigma_q_refuse = lpg.refuse_gap("literature_reported_sigma_q_from_melt_helpers")
        photonic_refuse = None
        if mode == "photonic" and powers["P_photonic"] * 1e3 <= LETTS_CLASS_LASER_MW_CEILING:
            photonic_refuse = lpg.refuse_gap("mw_laser_as_ni_melt_validation")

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
                "melting_point_k": T_M_NI_K,
                "temperature_k": temperature_k,
                "P_joule": powers["P_joule"],
                "P_resistive": powers["P_resistive"],
                "P_photonic": powers["P_photonic"],
                "P_in": p_in,
                "thermionic_J_A_cm2": j_thermionic,
                "work_function_eV": W_F_NI_EV,
                "richardson_A_A_cm2_K2": RICHARDSON_A_NI,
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
            theory_model_version="liquid_phase_ni_v1",
            author_equations_vs_simulator_approximations={
                "nuclear_rate_law": "not_implemented_materials_helper_only",
                "energy_output_watts": "stub_zero_until_cite_gated_calorimetry",
                "liquid_surface_work_function": "GAP_refuse_invent",
                "z_star_h_liquid_ni": "GAP_refuse_invent",
                "phase_fraction_liquid": f_l_source,
                "thermionic": j_note,
            },
            source_domain_limits=[
                "Ni host only — never blend Pd coefficients or Constantan Tm/Wf.",
                "Three heating knobs remain distinct (no collapsed heat_power).",
                "Solid Wf / Z* only; liquid Wf and liquid H/D Z* are GAP.",
                "mW-class photonic is not Ni melt validation (need MS-LASER fluence cites).",
                "Local f_L default — not bulk cathode liquefaction.",
            ],
            model_fidelity="phenomenological",
            empirical_support="speculative",
            taxonomy_kind="named_theory",
            falsification_conditions=[
                "Bulk aqueous Ni electrolysis melt while electrolyte remains intact at ~1 atm → over-predicted bulk T.",
                "Thermionic current at Piantelli/Celani bath T comparable to heater current → Wf/regime misuse.",
                "Using solid Ni–H Z* unchanged for fully liquid film without GAP label → dishonest EM.",
                "Treating mW laser as Ni melt-pool evidence without MS-LASER fluence cites → false photonic regime.",
                "Porting Pd liquid κ/Z*/DuBridge A into this module → host-blend violation.",
                "Substituting Constantan Tm/Wf for pure Ni → alloy-host violation.",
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
                "model_version": "liquid_phase_ni_v1",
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
                "photonic_melt_refuse": photonic_refuse,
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
            theory_model_version="liquid_phase_ni_v1",
            model_fidelity="phenomenological",
            empirical_support="speculative",
            taxonomy_kind="named_theory",
            display_model_version="Liquid-phase Ni v1 (materials helper)",
            identifiability_warnings=[
                "No nuclear wattage; do not fit contested excess heat from this module.",
                "Liquid Wf and liquid H/D Z* remain GAP — refuse invent.",
                "Constantan / Cu–Ni experiment classes are not pure-Ni liquid sims.",
            ],
        )

    def _neutral(self, reason: str) -> TheoryContribution:
        logger.debug("liquid_phase_ni not applicable: %s", reason)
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
            theory_model_version="liquid_phase_ni_v1",
            model_fidelity="phenomenological",
            empirical_support="speculative",
            provenance={
                "source": "adr_liquid_phase_pd_ni",
                "validation_status": "unvalidated",
                "model_version": "liquid_phase_ni_v1",
                "implementation_role": "materials_heating_helper",
                "no_invented_rate_law": True,
                "lenr_proved": False,
                "eq_open_closed": False,
                "discovery_moe": False,
                "reason": reason,
            },
        )
