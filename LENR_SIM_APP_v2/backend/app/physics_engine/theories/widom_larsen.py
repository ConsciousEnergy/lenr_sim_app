"""
Widom-Larsen Ultra-Low Momentum Neutron Theory Module

Physics:
    Collective surface plasmon polariton (SPP) modes on metal hydride
    surfaces can renormalize the electron mass upward.  When the
    effective mass exceeds the Q-value for inverse beta decay:

        e⁻ + p⁺ → n + ν_e

    ultra-low momentum (ULM) neutrons are produced.  These ULM neutrons
    have enormous capture cross-sections (1/v law) and are absorbed
    locally, producing transmutation products and heat without
    penetrating radiation escaping the lattice.

    Key prediction: transmutation products (not just He-4), tritium
    production via n + D → T, and characteristic X-ray signatures.

ARA P1 (widom_larsen_p1_v1):
    Author-faithful entrance-channel bookkeeping (β₀ mass threshold,
    Q-value, kinetic EC threshold distinction) with explicit free-param
    isolation of the uncited rate→enhancement bridge. Speculative tier
    retained; does not close EQ-OPEN-EC-01 or endorse the mechanism.

References
----------
[1] Widom, A. & Larsen, L. (2006). "Ultra low momentum neutron catalyzed
    nuclear reactions on metallic hydride surfaces". Eur. Phys. J. C 46,
    107-111. doi:10.1140/epjc/s2006-02479-8 — widomlarsen2006
[2] Widom, A. & Larsen, L. (2007). "Theoretical Standard Model rates
    of proton to neutron conversions near metallic hydride surfaces".
    arXiv:nucl-th/0608059v2 — widomlarsen2007
[3] Larsen, L. & Widom, A. (2008). "Nuclear abundances in metallic
    hydride electrodes of electrolytic chemical cells". arXiv:0709.3905
    — larsenwidom2008
[4] Tennfors, E. (2013). Eur. Phys. J. Plus 128, 15 [critique]
    doi:10.1140/epjp/i2013-13015-3 — tennfors2013
"""

from __future__ import annotations

import logging
import math
from typing import Any, Dict, Optional

from scipy import constants as const

from app.physics_engine.theory_protocol import TheoryContribution, TheoryMetadata
from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR
from app.physics_engine.workbench_enrichment import catalog_entry

from app.physics.weak_interaction import (
    ULM_MASS_THRESHOLD,
    WEAK_CROSS_SECTION_ENERGY_BASIS,
    WEAK_CROSS_SECTION_SCENARIO_ENERGY_EV,
    boltzmann_ec_factor,
    calculate_weak_interaction_cross_section,
    calculate_neutron_formation_rate,
    is_ulm_mass_sufficient,
    THRESHOLD_ELECTRON_MEV,
)

logger = logging.getLogger(__name__)

HBAR = const.hbar
E_CHARGE = const.e
KB = const.k
ME = const.m_e
MP = const.m_p
MN = const.m_n
C = const.c

# Inverse beta decay Q-value: Q = (m_n - m_p)c² ≈ 1.293 MeV (PDG / WL 2006).
Q_INVERSE_BETA_J = (MN - MP) * C**2
Q_INVERSE_BETA_MEV = Q_INVERSE_BETA_J / (1e6 * E_CHARGE)

# Widom & Larsen 2006 β₀: rest-mass renormalization threshold for
# e⁻ + p⁺ → n + ν_e with heavy electrons at rest.
# m*/m_e ≥ (m_n - m_p)/m_e ≈ 2.531 — widomlarsen2006. Shared with the
# reaction-rate engine through weak_interaction.ulm_mass_threshold.
BETA_0_WL_2006 = ULM_MASS_THRESHOLD.total_mass_ratio

# Kinetic EC threshold for rest-mass electrons: (m_n - m_p - m_e)c² ≈ 0.782 MeV.
# Distinct from β₀ rest-mass path; both stay labelled. Does not close EQ-OPEN-EC-01.
KINETIC_EC_THRESHOLD_MEV = float(THRESHOLD_ELECTRON_MEV)

# Dimensional bridge from (neutron production rate × capture cross-section)
# to the pipeline's dimensionless rate modifier. Model assumption (uncited):
# the WL papers derive no such conversion, so this scale only sets where the
# ULM chain saturates against the governance MAX_ENHANCEMENT_FACTOR ceiling.
ULM_CHAIN_RATE_TO_ENHANCEMENT = 1e10  # model assumption (free / simulator)

# Mean capture heat release used only for display bookkeeping — not a cited
# WL rate law. Typical neutron-capture Q is O(MeV); scalar is free.
CAPTURE_ENERGY_MEV_MODEL = 6.0  # model assumption

_PRIMARY_SOURCES = [
    "Widom A. & Larsen L. (2006) Eur. Phys. J. C 46, 107 "
    "— widomlarsen2006 — doi:10.1140/epjc/s2006-02479-8",
    "Widom A. & Larsen L. (2007) arXiv:nucl-th/0608059v2 — widomlarsen2007",
]

_REFERENCES = [
    "Widom A. & Larsen L. (2006) Eur. Phys. J. C 46, 107 "
    "— widomlarsen2006 — doi:10.1140/epjc/s2006-02479-8",
    "Widom A. & Larsen L. (2007) arXiv:nucl-th/0608059v2 — widomlarsen2007",
    "Larsen L. & Widom A. (2008) arXiv:0709.3905 — larsenwidom2008",
    # Contested: principal critique cited per RR-008 / citation policy.
    "Tennfors E. (2013) Eur. Phys. J. Plus 128, 15 [critique] "
    "— tennfors2013 — doi:10.1140/epjp/i2013-13015-3",
]

_FALSIFICATION_CONDITIONS = [
    "ULM neutron production must turn off when mass-renormalization "
    f"threshold β₀≈{BETA_0_WL_2006:.3f} is unmet (widomlarsen2006).",
    "Product pattern should resemble a neutron-capture network, not D-D branching.",
    "If condensed-matter mass enhancement remains ≪1% as Tennfors (2013) "
    "estimates from Pd neutron scattering, the heavy-electron entrance "
    "channel does not open (tennfors2013).",
]


def electroweak_sequence_stages(
    *,
    mass_sufficient: bool,
    neutron_rate: float,
    capture_rate: float,
) -> Dict[str, Any]:
    """ARA P1: expose WL entrance sequence as observational bookkeeping.

    Stages do not close EQ-OPEN-EC-01 or endorse the mechanism.
    """
    return {
        "spp_mass_renormalization": "evaluated",
        "inverse_beta_threshold_met": bool(mass_sufficient),
        "ulm_neutron_production": float(neutron_rate),
        "local_capture": float(capture_rate),
        "beta_0_threshold": float(BETA_0_WL_2006),
        "q_inverse_beta_MeV": float(Q_INVERSE_BETA_MEV),
        "kinetic_ec_threshold_MeV": float(KINETIC_EC_THRESHOLD_MEV),
        "p1_rebuild_status": "fidelity_partial",
    }


class WidomLarsenTheory:
    """Ultra-low momentum neutron production via weak interaction on surfaces."""

    @property
    def theory_id(self) -> str:
        return "widom_larsen"

    @property
    def theory_name(self) -> str:
        return "Widom-Larsen ULM Neutrons"

    @property
    def description(self) -> str:
        return (
            "Collective surface plasmon oscillations renormalize the electron mass, "
            "enabling inverse beta decay (e⁻ + p⁺ → n + ν_e) on metal hydride "
            "surfaces. The resulting ultra-low momentum neutrons have enormous "
            "capture cross-sections, producing transmutations and heat. "
            "Speculative/contested (Tennfors 2013 cited); ARA P1 entrance fidelity "
            "does not close EQ-OPEN-EC-01."
        )

    @property
    def configurable_parameters(self) -> Dict[str, Any]:
        return {
            "surface_plasmon_energy_eV": {
                "default": 10.0,
                "description": "Surface plasmon polariton energy in eV",
            },
            "electron_mass_renormalization": {
                "default": 4.0,
                "description": (
                    f"Ratio m*/m_e (WL 2006 β₀ threshold ≈ {BETA_0_WL_2006:.3f})"
                ),
            },
            "neutron_capture_cross_section_barn": {
                "default": 1e6,
                "description": "ULM neutron capture cross-section in barns (1/v enhanced)",
            },
            "m_e_star_over_m_e": {
                "default": 4.0,
                "description": "Alias for electron_mass_renormalization (m*/m_e)",
            },
        }

    def is_applicable(self, conditions: Dict[str, float]) -> bool:
        T = conditions.get("temperature", 0)
        n_e = conditions.get("electron_density", 0)
        return T > 0 and n_e > 0

    def calculate(
        self,
        conditions: Dict[str, float],
        config: Optional[Dict[str, Any]] = None,
    ) -> TheoryContribution:
        config = config or {}
        T = conditions.get("temperature", 300.0)
        n_e = conditions.get("electron_density", 6.8e28)
        loading = conditions.get("loading_ratio", 0.9)

        if not self.is_applicable(conditions):
            return self._neutral("Temperature or electron density is zero")

        E_spp = config.get("surface_plasmon_energy_eV", 10.0) * E_CHARGE
        mass_ratio = config.get(
            "electron_mass_renormalization",
            config.get("m_e_star_over_m_e", 4.0),
        )
        sigma_capture_barn = config.get("neutron_capture_cross_section_barn", 1e6)

        # Mass renormalization condition (Widom & Larsen 2006, β₀ ≈ 2.531):
        # energy conservation for e⁻ + p⁺ → n + ν_e requires
        # m* + m_p ≥ m_n, i.e. m* ≥ (m_n - m_p) ≈ 2.531 m_e.
        mass_sufficient = is_ulm_mass_sufficient(mass_ratio)
        # Weak cross-section (fixed 1 MeV scenario point) and Boltzmann
        # suppression kept in log space (for observables).
        sigma_weak = calculate_weak_interaction_cross_section(
            WEAK_CROSS_SECTION_SCENARIO_ENERGY_EV
        )
        boltzmann = boltzmann_ec_factor(T)

        if not mass_sufficient:
            enhancement = 1.0
            n_production_rate = 0.0
            sigma_ulm = 0.0
        else:
            # Kinetic energy of produced neutron: E_n = (m* - (m_n - m_p)) c²
            # For ULM neutrons: E_n → 0 (ultra-low momentum)
            excess_mass_energy = (mass_ratio * ME - (MN - MP)) * C**2
            E_neutron = max(excess_mass_energy, 0.0)

            v_neutron = math.sqrt(2.0 * max(E_neutron, 1e-30) / MN)

            # Neutron capture cross-section: σ ∝ 1/v for thermal/ULM neutrons
            sigma_capture_m2 = sigma_capture_barn * 1e-28
            v_thermal = math.sqrt(2.0 * KB * T / MN)
            if v_neutron > 0:
                sigma_ulm = sigma_capture_m2 * v_thermal / v_neutron
            else:
                sigma_ulm = sigma_capture_m2 * 1e6  # effectively infinite

            n_surface = n_e * loading
            n_production_rate = calculate_neutron_formation_rate(
                n_surface, n_e, T, sigma=sigma_weak
            )

            # Enhancement through neutron capture chain.
            # ULM_CHAIN_RATE_TO_ENHANCEMENT is an uncited free simulator scale —
            # not a Widom–Larsen paper conversion.
            enhancement = max(
                1.0,
                min(
                    n_production_rate * sigma_ulm * ULM_CHAIN_RATE_TO_ENHANCEMENT,
                    MAX_ENHANCEMENT_FACTOR,
                ),
            )

        transmutation_fraction = 0.7 if mass_sufficient else 0.0
        tritium_fraction = 0.2 if mass_sufficient else 0.0

        mass_score = min(mass_ratio / BETA_0_WL_2006, 1.0) if mass_sufficient else 0.3
        loading_score = min(loading, 1.0)
        confidence = 0.5 * mass_score * loading_score  # 0.5 = theoretical model

        wb = catalog_entry("widom_larsen")
        sequence = electroweak_sequence_stages(
            mass_sufficient=mass_sufficient,
            neutron_rate=n_production_rate,
            capture_rate=n_production_rate if mass_sufficient else 0.0,
        )

        return TheoryContribution(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            enhancement_factor=enhancement,
            reaction_rate_modifier=enhancement,
            energy_output_watts=0.0,
            observables={
                "mass_renormalization_ratio": mass_ratio,
                "mass_threshold_ratio": BETA_0_WL_2006,
                "beta_0_wl_2006": BETA_0_WL_2006,
                "mass_sufficient": 1.0 if mass_sufficient else 0.0,
                "Q_inverse_beta_MeV": Q_INVERSE_BETA_MEV,
                "kinetic_ec_threshold_MeV": KINETIC_EC_THRESHOLD_MEV,
                "weak_cross_section_m2": sigma_weak,
                "weak_cross_section_energy_eV": WEAK_CROSS_SECTION_SCENARIO_ENERGY_EV,
                "boltzmann_suppression": boltzmann.value,
                "log10_boltzmann_suppression": boltzmann.log10_value,
                "mass_threshold_added_ratio": ULM_MASS_THRESHOLD.added_mass_ratio,
                "threshold_MeV": KINETIC_EC_THRESHOLD_MEV,
                "neutron_production_rate": n_production_rate,
                "ulm_capture_cross_section_m2": float(sigma_ulm) if mass_sufficient else 0.0,
                "capture_energy_MeV_model": CAPTURE_ENERGY_MEV_MODEL,
                "transmutation_fraction": transmutation_fraction,
                "tritium_fraction": tritium_fraction,
                "product_He4": 0.1,  # secondary
                "product_neutrons": 0.0,  # ULM neutrons absorbed locally
                "product_gamma": 0.0,  # gamma shielded by heavy electrons
                "product_transmutation": transmutation_fraction,
                "electroweak_inverse_beta_met": 1.0 if mass_sufficient else 0.0,
            },
            parameters_used={
                "temperature": T,
                "electron_density": n_e,
                "loading_ratio": loading,
                "surface_plasmon_energy_eV": E_spp / E_CHARGE,
                "electron_mass_renormalization": mass_ratio,
            },
            is_applicable=True,
            confidence=confidence,
            references=list(_REFERENCES),
            primary_sources=list(_PRIMARY_SOURCES),
            theory_model_version="widom_larsen_p1_v1",
            author_equations_vs_simulator_approximations={
                "entrance_channel_beta_0": "author_hypothesis_electroweak_ULM",
                "Q_inverse_beta_MeV": "author_pdg_aligned",
                "kinetic_ec_threshold_MeV": "pdg_rest_mass_electron_path",
                "ULM_CHAIN_RATE_TO_ENHANCEMENT": "simulator_approximation_free",
                "capture_energy_MeV_model": "simulator_assumption",
                "weak_cross_section_energy_eV": WEAK_CROSS_SECTION_ENERGY_BASIS,
                "not_dd_tunneling": "author_claim",
            },
            free_or_fitted_parameters=[
                {
                    "name": "ULM_CHAIN_RATE_TO_ENHANCEMENT",
                    "kind": "free",
                    "source": "simulator",
                    "value": ULM_CHAIN_RATE_TO_ENHANCEMENT,
                    "note": (
                        "Uncited dimensional bridge; not from Widom–Larsen papers. "
                        "Isolated free param — no invented paper conversion."
                    ),
                },
                {
                    "name": "capture_energy_MeV_model",
                    "kind": "free",
                    "source": "simulator",
                    "value": CAPTURE_ENERGY_MEV_MODEL,
                    "note": "Display bookkeeping only; not a cited WL rate law",
                },
                {
                    "name": "weak_cross_section_energy_eV",
                    "kind": "free",
                    "source": "simulator_scenario_assumption",
                    "value": WEAK_CROSS_SECTION_SCENARIO_ENERGY_EV,
                    "note": (
                        "σ_weak is evaluated at one fixed 1 MeV point; no electron "
                        "or neutrino spectrum is modelled."
                    ),
                },
                {
                    "name": "electron_mass_renormalization",
                    "kind": "free",
                    "source": "simulator_default_above_beta_0",
                    "note": (
                        f"Default 4.0 > β₀≈{BETA_0_WL_2006:.3f}; not measured. "
                        "Tennfors 2013 argues condensed-matter m* enhancement ≪1%."
                    ),
                },
            ],
            source_domain_limits=[
                "Requires collective surface plasmon / heavy-electron threshold "
                f"(β₀≈{BETA_0_WL_2006:.3f}) for e⁻+p→n+ν.",
                "Do not recast as enhanced D-D Coulomb tunneling.",
                "Rate→enhancement bridge is free; do not treat as empirical rate.",
                "EQ-OPEN-EC-01 remains OPEN; ARA P1 fidelity ≠ closure.",
            ],
            model_fidelity="approximate",
            empirical_support="speculative",
            claim_tier="speculative_exploratory",
            falsification_conditions=list(_FALSIFICATION_CONDITIONS),
            provenance={
                "entrance_channel": "electroweak_ulm_neutron",
                "not_dd_tunneling": True,
                "implementation_role": "equation_driven_with_simulator_scale",
                "p1_rebuild_status": "fidelity_partial",
                "p1_rebuild_targets_done": [
                    "beta_0_threshold_constant",
                    "q_value_benchmark",
                    "kinetic_ec_threshold_distinction",
                    "free_param_isolation_rate_to_enhancement",
                    "tennfors_falsifier_visible",
                    "author_year_citations",
                ],
                "p1_rebuild_targets_remaining": [
                    "cited_rate_conversion_if_literature_supports",
                    "full_standard_model_rate_rebuild_from_widomlarsen2007",
                ],
                "electroweak_sequence": sequence,
                "mass_threshold": ULM_MASS_THRESHOLD.as_dict(),
                "boltzmann_suppression_status": boltzmann.status,
                "eq_open_ec_01": "OPEN",
                "lenr_proved": False,
            },
            taxonomy_kind="named_theory",
            display_model_version=str(
                wb.get(
                    "display_model_version",
                    "widom_larsen_p1_v1 (electroweak entrance fidelity)",
                )
            ),
            historical_parents=list(
                wb.get("historical_parents", ["widom_larsen_2006"])
            ),
            predicted_signatures=list(wb.get("predicted_signatures", [])),
            falsifiers=list(wb.get("falsifiers", [])),
            equation_citations=list(wb.get("equation_citations", [])),
            identifiability_warnings=list(wb.get("identifiability_warnings", [])),
        )

    def get_metadata(self) -> TheoryMetadata:
        wb = catalog_entry("widom_larsen")
        return TheoryMetadata(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            description=self.description,
            configurable_parameters=self.configurable_parameters,
            references=list(_REFERENCES),
            category="mechanism",
            primary_sources=list(_PRIMARY_SOURCES),
            theory_model_version="widom_larsen_p1_v1",
            model_fidelity="approximate",
            empirical_support="speculative",
            taxonomy_kind="named_theory",
            display_model_version=str(
                wb.get(
                    "display_model_version",
                    "widom_larsen_p1_v1 (electroweak entrance fidelity)",
                )
            ),
            historical_parents=list(
                wb.get("historical_parents", ["widom_larsen_2006"])
            ),
            predicted_signatures=list(wb.get("predicted_signatures", [])),
            falsifiers=list(wb.get("falsifiers", [])),
            equation_citations=list(wb.get("equation_citations", [])),
            identifiability_warnings=list(wb.get("identifiability_warnings", [])),
        )

    def _neutral(self, reason: str) -> TheoryContribution:
        logger.debug("WidomLarsen not applicable: %s", reason)
        return TheoryContribution(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            is_applicable=False,
            confidence=0.0,
            theory_model_version="widom_larsen_p1_v1",
            model_fidelity="approximate",
            empirical_support="speculative",
            claim_tier="speculative_exploratory",
            provenance={
                "p1_rebuild_status": "fidelity_partial",
                "eq_open_ec_01": "OPEN",
                "lenr_proved": False,
            },
        )
