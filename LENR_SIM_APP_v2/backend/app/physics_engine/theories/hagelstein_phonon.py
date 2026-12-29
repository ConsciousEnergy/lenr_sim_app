"""
Hagelstein Phonon-Nuclear Coupling Theory Module

Physics:
    Coherent energy transfer between nuclear and phonon degrees of freedom.
    Author hypothesis: the 23.8 MeV from D+D → He-4 is not released as a
    single gamma quantum, but transferred coherently to ~10^8–10^9 phonons
    via anharmonic / off-shell coupling with the host lattice.

ARA P1 (hagelstein_phonon_p1_v1):
    Author-faithful energy accounting (Q, ℏω, N=Q/ℏω at 10 THz) with
    explicit free-param isolation of coupling_strength and the uncited
    branching→enhancement bridge. Does **not** invent rates from the
    energy-equivalent phonon count (scientific-review lock). Speculative
    tier retained; does not close EQ-OPEN-MEV-01 or endorse the mechanism.

References
----------
[1] Hagelstein, P. L. (2010). "Lattice-induced nuclear excitation and
    energy release". Naturwissenschaften 97, 345-352 — hagelstein2010
[2] Hagelstein, P. L. (2012). "Phonon-nuclear coupling". J. Condensed
    Matter Nucl. Sci. 12, 18-40 — hagelstein2012
[3] Hagelstein, P. L. & Chaudhary, I. U. (2015). "Phonon-nuclear
    coupling for anomalies in condensed matter nuclear science".
    J. Condensed Matter Nucl. Sci. 16, 46-63 — hagelstein2015
[4] Hagelstein, P. L. (2025). Relativistic phonon–nuclear coupling /
    lossy spin-boson reviews — hagelstein2025
[5] Guffey et al. (2016). JCMNS 20 [dual-laser heat non-replication;
    contested phonon-stimulation claims] — guffey2016
"""

from __future__ import annotations

import logging
import math
from typing import Any, Dict, Optional

from scipy import constants as const

from app.physics_engine.theory_protocol import TheoryContribution, TheoryMetadata
from app.physics_engine.gamow_log import display_enhancement, stamp_observables
from app.physics_engine.workbench_enrichment import catalog_entry

logger = logging.getLogger(__name__)

HBAR = const.hbar
E_CHARGE = const.e
KB = const.k
C = const.c

# D+D → He-4 Q-value used in Hagelstein phonon-coupling context (~23.8 MeV).
Q_VALUE_DD_HE4_MEV = 23.8
Q_VALUE_DD_HE4_J = Q_VALUE_DD_HE4_MEV * 1e6 * E_CHARGE

# Characteristic optical-phonon scale (~10 THz) used in author/WH energy
# accounting (N = Q / ℏω ≈ 5.75×10^8). Bookkeeping only — not a rate law.
DEFAULT_PHONON_FREQUENCY_HZ = 1e13
N_PHONONS_AT_10THZ = Q_VALUE_DD_HE4_J / (HBAR * 2.0 * math.pi * DEFAULT_PHONON_FREQUENCY_HZ)

# Pd Debye temperature (material constant; host-lattice spectral scale).
DEBYE_TEMPERATURE_PD_K = 274.0

# Default dimensionless coupling. Free simulator parameter — not a cited
# paper matrix element. Relativistic / lossy spin-boson rebuild remains open.
DEFAULT_COUPLING_STRENGTH = 1e-4  # model assumption (free / simulator)

# Dimensional bridge from phonon-vs-gamma branching ratio to the pipeline's
# dimensionless enhancement. Model assumption (uncited): author papers do not
# supply this conversion; energy-equivalent N_phonons must not be used as a
# rate source (ARA / independent-review lock).
BRANCHING_TO_ENHANCEMENT = 1.0  # model assumption (free / simulator)

_PRIMARY_SOURCES = [
    "Hagelstein P.L. (2012) J. Condensed Matter Nucl. Sci. 12, 18 "
    "— hagelstein2012",
    "Hagelstein P.L. & Chaudhary I.U. (2015) JCMNS 16, 46 "
    "— hagelstein2015",
]

_REFERENCES = [
    "Hagelstein P.L. (2010) Naturwissenschaften 97, 345 — hagelstein2010",
    "Hagelstein P.L. (2012) J. Condensed Matter Nucl. Sci. 12, 18 "
    "— hagelstein2012",
    "Hagelstein P.L. & Chaudhary I.U. (2015) JCMNS 16, 46 "
    "— hagelstein2015",
    "Hagelstein P.L. (2025) Relativistic phonon–nuclear / lossy spin-boson "
    "reviews — hagelstein2025",
    # Contested dual-laser / phonon-stimulation heat claims: non-replication.
    "Guffey et al. (2016) JCMNS 20 [dual-laser heat non-replication] "
    "— guffey2016",
]

_FALSIFICATION_CONDITIONS = [
    "Naive multi-phonon transfer at weak coupling "
    f"(g ≪ 1, N≈{N_PHONONS_AT_10THZ:.2e} at 10 THz) must be ruled out "
    "(hagelstein2012 / hagelstein2015 energy-fractionation context).",
    "If the phonon–nuclear coupling matrix element vanishes, the phonon "
    "energy-transfer pathway must turn off (enhancement stays 1).",
    "Hard gamma spectrum matching conventional nuclear de-excitation with "
    "no phonon-coupling dependence contradicts the fractionation claim.",
    "Dual-laser beat-frequency excess-heat claims remain contested "
    "(guffey2016 non-replication); do not treat as empirical closure.",
]


def phonon_energy_accounting(
    *,
    omega_ph_hz: float,
    coupling_nonzero: bool,
) -> Dict[str, Any]:
    """ARA P1: expose phonon energy bookkeeping as observational stages.

    N = Q/ℏω is energy accounting only — not a rate or branching source.
    Stages do not close EQ-OPEN-MEV-01 or endorse the mechanism.
    """
    e_phonon = HBAR * 2.0 * math.pi * max(omega_ph_hz, 1e-30)
    n_phonons = Q_VALUE_DD_HE4_J / max(e_phonon, 1e-30)
    return {
        "q_dd_he4_MeV": float(Q_VALUE_DD_HE4_MEV),
        "phonon_frequency_Hz": float(omega_ph_hz),
        "energy_per_phonon_eV": float(e_phonon / E_CHARGE),
        "N_phonons_energy_accounting": float(n_phonons),
        "N_phonons_at_10THz_benchmark": float(N_PHONONS_AT_10THZ),
        "coupling_matrix_nonzero": bool(coupling_nonzero),
        "rate_from_N_phonons": False,
        "p1_rebuild_status": "fidelity_partial",
    }


class HagelsteinPhononTheory:
    """Phonon-nuclear coupling model for radiationless LENR energy transfer."""

    @property
    def theory_id(self) -> str:
        return "hagelstein_phonon"

    @property
    def theory_name(self) -> str:
        return "Hagelstein Phonon-Nuclear Coupling"

    @property
    def description(self) -> str:
        return (
            "Coherent energy transfer from nuclear reactions to lattice phonons "
            "via anharmonic / off-shell coupling. Author energy accounting uses "
            f"Q≈{Q_VALUE_DD_HE4_MEV} MeV → N≈{N_PHONONS_AT_10THZ:.2e} phonons at "
            "10 THz. Speculative; ARA P1 fidelity does not close EQ-OPEN-MEV-01 "
            "and does not invent rates from the phonon count."
        )

    @property
    def configurable_parameters(self) -> Dict[str, Any]:
        return {
            "phonon_frequency_Hz": {
                "default": DEFAULT_PHONON_FREQUENCY_HZ,
                "description": "Characteristic phonon frequency in Hz (~10 THz for Pd)",
            },
            "coupling_strength": {
                "default": DEFAULT_COUPLING_STRENGTH,
                "description": (
                    "Dimensionless phonon-nuclear coupling strength "
                    "(free simulator param; not a cited matrix element)"
                ),
            },
            "n_phonon_modes": {
                "default": 1e8,
                "description": "Number of phonon modes participating in energy transfer",
            },
            "debye_temperature_K": {
                "default": DEBYE_TEMPERATURE_PD_K,
                "description": "Debye temperature of host lattice (274 K for Pd)",
            },
            "mechanism": {
                "default": "coherent_raman",
                "description": "Multi-phonon mechanism",
                "options": [
                    "naive",
                    "stimulated_cascade",
                    "coherent_raman",
                    "phonon_polariton_bec",
                ],
            },
        }

    def is_applicable(self, conditions: Dict[str, float]) -> bool:
        T = conditions.get("temperature", 0)
        loading = conditions.get("loading_ratio", 0)
        return T > 0 and loading > 0

    def calculate(
        self,
        conditions: Dict[str, float],
        config: Optional[Dict[str, Any]] = None,
    ) -> TheoryContribution:
        config = config or {}
        T = conditions.get("temperature", 300.0)
        loading = conditions.get("loading_ratio", 0.9)
        n_e = conditions.get("electron_density", 6.8e28)

        if not self.is_applicable(conditions):
            return self._neutral("Temperature or loading is zero")

        omega_ph = config.get("phonon_frequency_Hz", DEFAULT_PHONON_FREQUENCY_HZ)
        g_coupling = config.get("coupling_strength", DEFAULT_COUPLING_STRENGTH)
        n_modes = config.get("n_phonon_modes", 1e8)
        if "debye_temperature_K" in config:
            T_debye = config.get("debye_temperature_K", DEBYE_TEMPERATURE_PD_K)
        elif conditions.get("host_debye_temperature_k") is not None:
            T_debye = float(conditions.get("host_debye_temperature_k"))
        elif conditions.get("debye_temperature") is not None:
            T_debye = float(conditions.get("debye_temperature"))
        else:
            T_debye = DEBYE_TEMPERATURE_PD_K
        mechanism = config.get("mechanism", "coherent_raman")

        E_phonon = HBAR * 2.0 * math.pi * omega_ph
        N_phonons = Q_VALUE_DD_HE4_J / max(E_phonon, 1e-30)
        n_phonons_needed = N_phonons

        # Naive multi-phonon probability bookkeeping (falsifier path).
        g_over_hbar_omega = min(max(g_coupling, 1e-300), 1.0 - 1e-15)
        if N_phonons < 1e6:
            P_naive = g_over_hbar_omega ** N_phonons
        else:
            log_P = N_phonons * math.log(g_over_hbar_omega)
            P_naive = math.exp(log_P) if log_P > -700 else 0.0

        naive_ruled_out = (g_over_hbar_omega < 0.1) or (P_naive < 1e-100)
        coupling_nonzero = g_coupling > 0.0

        # Simulator coupling matrix element (approximate — not author 2025
        # relativistic rebuild). V ~ g × E_phonon × √n_modes
        V_coupling = g_coupling * E_phonon * math.sqrt(n_modes)

        E_debye = KB * T_debye
        if E_phonon < E_debye:
            rho_phonon = 3.0 * n_e * (E_phonon / E_debye) ** 2 / E_debye
        else:
            rho_phonon = 3.0 * n_e / E_debye

        gamma_transfer = (2.0 * math.pi / HBAR) * V_coupling**2 * rho_phonon

        x = E_phonon / (KB * T) if T > 0 else 1e300
        if 0 < x < 50:
            n_bose = 1.0 / (math.exp(x) - 1.0)
        else:
            n_bose = 0.0

        n_ph = 1.0 + n_bose
        gamma_gamma = (const.alpha / math.pi) * (Q_VALUE_DD_HE4_J / (HBAR * C)) ** 3 * HBAR

        log_stim_uncapped = None
        log_N_fac_uncapped = None
        if mechanism == "naive":
            enhancement = 1e-50 if naive_ruled_out else min(P_naive, 1e-20)
            branching_ratio = 0.0
        elif mechanism == "stimulated_cascade":
            if N_phonons < 500:
                stim_cascade = (
                    (n_ph ** min(N_phonons, 500))
                    / max(math.factorial(min(int(N_phonons), 170)), 1e-300)
                )
            else:
                # Uncapped log of the stimulated cascade. Linear stim_cascade
                # still uses a 1e4 model-assumption ceiling for overflow safety.
                n_used = min(N_phonons, 1e4)
                log_stim = n_used * math.log(max(n_ph, 1e-300))
                log_N_fac = (
                    n_used * math.log(max(N_phonons, 1))
                    - n_used
                )
                stim_cascade = (
                    math.exp(log_stim - log_N_fac)
                    if (log_stim - log_N_fac) > -700
                    else 0.0
                )
                log_stim_uncapped = N_phonons * math.log(max(n_ph, 1e-300))
                log_N_fac_uncapped = N_phonons * math.log(max(N_phonons, 1.0)) - N_phonons
            branching_ratio = (
                (gamma_transfer / max(gamma_gamma, 1e-100)) * max(stim_cascade, 1e-20)
            )
            branching_ratio = min(branching_ratio, 1e20)
            enhancement = max(
                1.0,
                math.sqrt(branching_ratio) * loading * BRANCHING_TO_ENHANCEMENT,
            )
        elif mechanism == "phonon_polariton_bec":
            collective_factor = math.sqrt(n_modes) / 1e4
            stimulated_factor = (
                (1.0 + n_bose) ** min(math.log10(max(n_modes, 1)), 10)
                * collective_factor
            )
            branching_ratio = (
                (gamma_transfer / max(gamma_gamma, 1e-100)) * stimulated_factor
            )
            branching_ratio = min(branching_ratio, 1e20)
            enhancement = max(
                1.0,
                math.sqrt(branching_ratio) * loading * BRANCHING_TO_ENHANCEMENT,
            )
        else:
            # coherent_raman (default): FGR branching is a simulator scale;
            # enhancement bridge is free and must not be read as N→rate.
            branching_ratio = gamma_transfer / max(gamma_gamma, 1e-100)
            branching_ratio = min(branching_ratio, 1e20)
            enhancement = max(
                1.0,
                math.sqrt(branching_ratio) * loading * BRANCHING_TO_ENHANCEMENT,
            )

        if not coupling_nonzero:
            enhancement = 1.0
            branching_ratio = 0.0

        # D17: BRANCHING_TO_ENHANCEMENT is an uncalibrated model assumption.
        raw_enhancement = float(enhancement)
        cap = display_enhancement(raw_enhancement, floor=0.0 if raw_enhancement < 1.0 else 1.0)
        enhancement = cap["enhancement_factor"]

        phonon_fraction = (
            branching_ratio / (1.0 + branching_ratio) if branching_ratio > 0 else 0.0
        )
        energy_per_phonon_eV = E_phonon / E_CHARGE

        coupling_score = min(g_coupling / DEFAULT_COUPLING_STRENGTH, 1.0)
        thermal_score = min(T / T_debye, 1.0) if T_debye > 0 else 0.0
        confidence = 0.5 * coupling_score * thermal_score * min(loading, 1.0)

        wb = catalog_entry("hagelstein_phonon")
        accounting = phonon_energy_accounting(
            omega_ph_hz=float(omega_ph),
            coupling_nonzero=coupling_nonzero,
        )

        return TheoryContribution(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            enhancement_factor=enhancement,
            reaction_rate_modifier=enhancement,
            energy_output_watts=0.0,  # coupling model, not absolute rate
            observables=stamp_observables({
                "Q_value_MeV": Q_VALUE_DD_HE4_MEV,
                "uncalibrated_scaling": 1.0,
                "scaling_is_model_assumption": 1.0,
                "n_phonons_linear_cap": 1.0e4,
                "naive_multi_phonon_probability": P_naive,
                "naive_ruled_out": naive_ruled_out,
                "N_phonons_needed": N_phonons,
                "N_phonons_at_10THz": N_PHONONS_AT_10THZ,
                "mechanism": mechanism,
                "n_phonons_needed": n_phonons_needed,
                "energy_per_phonon_eV": energy_per_phonon_eV,
                "coupling_matrix_element_J": V_coupling,
                "gamma_transfer_s": gamma_transfer,
                "phonon_occupation_n_bose": n_bose,
                "branching_phonon_vs_gamma": branching_ratio,
                "phonon_fraction": phonon_fraction,
                "debye_temperature_K": T_debye,
                "rate_from_N_phonons": 0.0,
                "product_He4": 1.0,
                "product_neutrons": 0.0,
                "product_gamma": 1.0 - phonon_fraction,
                "log_stimulated_cascade_uncapped": log_stim_uncapped,
                "log_n_factorial_uncapped": log_N_fac_uncapped,
            }, cap),
            parameters_used={
                "temperature": T,
                "loading_ratio": loading,
                "phonon_frequency_Hz": omega_ph,
                "coupling_strength": g_coupling,
                "n_phonon_modes": n_modes,
                "mechanism": mechanism,
            },
            is_applicable=True,
            confidence=confidence,
            references=list(_REFERENCES),
            primary_sources=list(_PRIMARY_SOURCES),
            theory_model_version="hagelstein_phonon_p1_v1",
            author_equations_vs_simulator_approximations={
                "Q_dd_he4_MeV": "author_pdg_aligned_energy_accounting",
                "N_phonons_energy_accounting": "author_aligned_bookkeeping_not_rate",
                "coupling_matrix_element": "simulator_approximation",
                "BRANCHING_TO_ENHANCEMENT": "simulator_approximation_free",
                "relativistic_matrix_2025": "deferred_remaining_p1",
                "full_excitation_transfer": "deferred_remaining_p1",
            },
            free_or_fitted_parameters=[
                {
                    "name": "coupling_strength",
                    "kind": "free",
                    "source": "simulator",
                    "value": DEFAULT_COUPLING_STRENGTH,
                    "note": (
                        "Uncited dimensionless coupling; not a measured or "
                        "author-derived matrix element. Relativistic rebuild "
                        "remains open (hagelstein2025 path)."
                    ),
                },
                {
                    "name": "BRANCHING_TO_ENHANCEMENT",
                    "kind": "free",
                    "source": "simulator",
                    "value": BRANCHING_TO_ENHANCEMENT,
                    "note": (
                        "Uncited branching→enhancement bridge; not from "
                        "Hagelstein papers. N=Q/ℏω must not be used as a rate "
                        "source — isolated free param."
                    ),
                },
                {
                    "name": "n_phonon_modes",
                    "kind": "free",
                    "source": "simulator",
                    "value": 1e8,
                    "note": "Participating-mode count is a free simulator scale",
                },
            ],
            source_domain_limits=[
                "Energy accounting N=Q/ℏω is bookkeeping only — not a rate.",
                "Coupling matrix element is approximate pending relativistic "
                "P1 remainder (hagelstein2025).",
                "EQ-OPEN-MEV-01 remains OPEN; ARA P1 fidelity ≠ closure.",
                "Dual-laser / phonon-stimulation heat claims stay contested "
                "(guffey2016).",
            ],
            model_fidelity="approximate",
            empirical_support="speculative",
            claim_tier="speculative_exploratory",
            falsification_conditions=list(_FALSIFICATION_CONDITIONS),
            provenance={
                "uncalibrated_scaling": True,
                "scaling_kind": "model_assumption",
                "scaling_rule": "BRANCHING_TO_ENHANCEMENT and N_phonons cap",
                "primary_composition": False,
                "coupling_matrix_status": "approximate_pending_relativistic_rebuild",
                "excitation_transfer": "partial_energy_accounting",
                "implementation_role": "equation_driven_with_simulator_scale",
                "p1_rebuild_status": "fidelity_partial",
                "p1_rebuild_targets_done": [
                    "q_value_energy_accounting",
                    "n_phonons_at_10thz_benchmark",
                    "free_param_isolation_coupling_and_branching_bridge",
                    "naive_multiphonon_falsifier",
                    "zero_coupling_falsifier",
                    "author_year_citations",
                    "guffey_critique_visible",
                ],
                "p1_rebuild_targets_remaining": [
                    "cited_relativistic_matrix_element_from_hagelstein2025",
                    "full_excitation_transfer_expansion",
                ],
                "phonon_energy_accounting": accounting,
                "eq_open_mev_01": "OPEN",
                "lenr_proved": False,
            },
            taxonomy_kind="named_theory",
            display_model_version=str(
                wb.get(
                    "display_model_version",
                    "hagelstein_phonon_p1_v1 (energy accounting fidelity)",
                )
            ),
            historical_parents=list(
                wb.get("historical_parents", ["phonon_nuclear_coupling_pre_2025"])
            ),
            predicted_signatures=list(wb.get("predicted_signatures", [])),
            falsifiers=list(wb.get("falsifiers", [])),
            equation_citations=list(wb.get("equation_citations", [])),
            identifiability_warnings=list(wb.get("identifiability_warnings", [])),
        )

    def get_metadata(self) -> TheoryMetadata:
        wb = catalog_entry("hagelstein_phonon")
        return TheoryMetadata(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            description=self.description,
            configurable_parameters=self.configurable_parameters,
            references=list(_REFERENCES),
            category="mechanism",
            primary_sources=list(_PRIMARY_SOURCES),
            theory_model_version="hagelstein_phonon_p1_v1",
            model_fidelity="approximate",
            empirical_support="speculative",
            taxonomy_kind="named_theory",
            display_model_version=str(
                wb.get(
                    "display_model_version",
                    "hagelstein_phonon_p1_v1 (energy accounting fidelity)",
                )
            ),
            historical_parents=list(
                wb.get("historical_parents", ["phonon_nuclear_coupling_pre_2025"])
            ),
            predicted_signatures=list(wb.get("predicted_signatures", [])),
            falsifiers=list(wb.get("falsifiers", [])),
            equation_citations=list(wb.get("equation_citations", [])),
            identifiability_warnings=list(wb.get("identifiability_warnings", [])),
        )

    def _neutral(self, reason: str) -> TheoryContribution:
        logger.debug("HagelsteinPhonon not applicable: %s", reason)
        return TheoryContribution(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            is_applicable=False,
            confidence=0.0,
            theory_model_version="hagelstein_phonon_p1_v1",
            model_fidelity="approximate",
            empirical_support="speculative",
            claim_tier="speculative_exploratory",
            provenance={
                "p1_rebuild_status": "fidelity_partial",
                "eq_open_mev_01": "OPEN",
                "lenr_proved": False,
            },
        )
