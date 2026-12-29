"""
Takahashi Tetrahedral Symmetric Condensate (TSC) Theory Module — simulator surrogate

Hypothesis (Takahashi): four deuterons condense into a tetrahedral symmetric
condensate (TSC) at an interstitial site in a metal-deuterium lattice, and the
author's papers claim the end state fuses to two He-4 plus 47.6 MeV.  The
products are the hypothesis's claim, not an established fact: Takahashi (2014)
allows weak 1-10 keV electromagnetic transitions from the deformed Be-8* band,
and Takahashi (2009, ACS) states the final-state interaction of Be-8* is
complicated by unknown spin-parity and isospin states.

What this module is: a simulator surrogate.  It is NOT the published model.  The
papers compute multi-body barriers as exp(-n*Gamma) through EQPET potentials
(ICCF-10; JCMNS 1) and condensation dynamics by a Langevin code (ACS 2008/2009,
JCF14, JCF16).  The enhancement here comes from an E_G/(4*coherence) Gamow
energy scaling that appears in none of those papers; it is labelled a simulator
surrogate. Gamow probabilities are carried in log space (see ``gamow_exponent_*`` observables).

References
----------
[1] Takahashi, A. (2003). "Mechanism of Deuteron Cluster Fusion by EQPET Model".
    Proc. ICCF-10 (2003), pp. 809-818, doi:10.1142/9789812701510_0074.
    — takahashi2004 (key retains its legacy year suffix)
[2] Takahashi, A. (2007). "TSC-induced nuclear reactions and cold
    transmutations". J. Condensed Matter Nucl. Sci. 1, 86-96 (title and pages as
    previously cited; not re-verified). — takahashi2008 (key retains legacy year)
[3] Takahashi, A. (2007). "Fusion Rates of Bosonized Condensates".
    J. Condensed Matter Nucl. Sci. 1, 106-128, doi:10.70923/001c.72106.
    — takahashi2007bosonized
[4] Takahashi, A. & Yabuuchi, N. (2008). "Study on 4D/TSC Condensation Motion by
    Non-Linear Langevin Equation". ACS Symp. Ser. 998 (LENR Sourcebook vol. 1),
    ch. 4, pp. 57-83, doi:10.1021/bk-2008-0998.ch004. — takahashi2008langevin
[5] Takahashi, A. (2009). "The Basics of Deuteron-Cluster Dynamics as Shown by a
    Langevin Equation". ACS Symp. Ser. 1029 (LENR Sourcebook vol. 2), ch. 11,
    pp. 193-217, doi:10.1021/bk-2009-1029.ch011. — takahashi2009langevin
[6] Takahashi, A. (2013). "Nuclear Products of Cold Fusion by TSC Theory".
    J. Condensed Matter Nucl. Sci. 12, 26-34. — takahashi2013
[7] Takahashi, A. (2014). "Physics of Cold Fusion by TSC Theory".
    J. Condensed Matter Nucl. Sci. 13, 565-578, doi:10.70923/001c.72286.
    — takahashi2014
[8] Takahashi, A. & Rocha, D. (2014). "D(H)-Cluster Langevin Code and Some
    Calculated Results". Proc. JCF-14, pp. 113-140. — takahashirocha2014
[9] Takahashi, A. (2016). "Fundamental of Rate Theory for CMNS".
    J. Condensed Matter Nucl. Sci. 19, 298-315. — takahashi2016
[10] Takahashi, A. (2016). "Chaotic End-State Oscillation of 4H/TSC and WS
    Fusion". Proc. JCF16 (Kyoto, 11-12 Dec 2015), pp. 41-65. — takahashi2016jcf16
[11] Takahashi, A. (2026). "4HTSC WS Fusion Theory in brief view".
    ResearchGate 412949900. Weak-Strong (not Woods-Saxon) protium channel
    is literature context; this module remains the 4D surrogate and the 4H/TSC
    WS channel is not implemented.  The WS yield there is the author's
    estimate, conditional on an assumed end-state lifetime and an unresolved
    weak-capture threshold (272 keV in the decks vs 0.782 MeV for a free proton).
    — takahashi2026brief
"""

from __future__ import annotations

import logging
import math
from typing import Any, Dict, List, Optional

from scipy import constants as const

from app.physics_engine.theory_protocol import TheoryContribution, TheoryMetadata
from app.physics_engine.gamow_log import (
    display_enhancement_from_log10,
    linear_from_log10,
    linear_gamow_probability,
    log10_gamow_probability,
    log10_gamow_ratio,
    log10_product,
    stamp_observables,
)
from app.physics_engine.many_body.fgr_model import (
    TETRAHEDRAL_SITE_FRACTION,
    bernoulli_p4,
    fcc_d_dd_m,
)

logger = logging.getLogger(__name__)

# Physical constants
HBAR = const.hbar
E_CHARGE = const.e
KB = const.k
EPS0 = const.epsilon_0
MP = const.m_p
MN = const.m_n
MD = MP + MN  # deuteron mass (approx)
ALPHA = const.alpha
C = const.c

# TSC specific constants
Q_VALUE_4D_MEV = 47.6  # 4D -> 2He4 Q-value in MeV
Q_VALUE_4D_J = Q_VALUE_4D_MEV * 1e6 * E_CHARGE

# Simulator conventions (not taken from Takahashi's papers).
TSC_SITES_PER_CELL_ASSUMED = 4  # FCC has 8 tetrahedral + 4 octahedral sites per cell
REFERENCE_VOLUME_M3 = 1e-6  # 1 cm^3 (not 1 mm^3)
TSC_MODEL_MATURITY_WEIGHT = 0.85  # simulator heuristic confidence weight; no paper source

TSC_REFERENCES: List[str] = [
    "Takahashi A. (2003) Mechanism of Deuteron Cluster Fusion by EQPET Model, Proc. ICCF-10, 809-818, doi:10.1142/9789812701510_0074 — takahashi2004",
    "Takahashi A. (2007) J. Condensed Matter Nucl. Sci. 1, 86 — takahashi2008",
    "Takahashi A. (2007) Fusion Rates of Bosonized Condensates, JCMNS 1, 106-128, doi:10.70923/001c.72106 — takahashi2007bosonized",
    "Takahashi A. & Yabuuchi N. (2008) Study on 4D/TSC Condensation Motion by Non-Linear Langevin Equation, ACS Symp. Ser. 998, ch. 4, doi:10.1021/bk-2008-0998.ch004 — takahashi2008langevin",
    "Takahashi A. (2009) The Basics of Deuteron-Cluster Dynamics as Shown by a Langevin Equation, ACS Symp. Ser. 1029, ch. 11, doi:10.1021/bk-2009-1029.ch011 — takahashi2009langevin",
    "Takahashi A. (2013) J. Condensed Matter Nucl. Sci. 12, 26 — takahashi2013",
    "Takahashi A. (2014) Physics of Cold Fusion by TSC Theory, JCMNS 13, 565-578, doi:10.70923/001c.72286 — takahashi2014",
    "Takahashi A. & Rocha D. (2014) D(H)-Cluster Langevin Code and Some Calculated Results, Proc. JCF-14, 113-140 — takahashirocha2014",
    "Takahashi A. (2016) JCMNS 19, 298 — takahashi2016",
    "Takahashi A. (2016) Chaotic End-State Oscillation of 4H/TSC and WS Fusion, Proc. JCF16, 41-65 — takahashi2016jcf16",
    "Takahashi A. (2026) 4HTSC WS Fusion Theory in brief view — takahashi2026brief",
]


class TakahashiTSCTheory:
    """Tetrahedral Symmetric Condensate (TSC) multi-body fusion model."""

    @property
    def theory_id(self) -> str:
        return "takahashi_tsc"

    @property
    def theory_name(self) -> str:
        return "Takahashi TSC (Tetrahedral Symmetric Condensate)"

    @property
    def description(self) -> str:
        return (
            "Simulator surrogate for Takahashi's hypothesis that four deuterons "
            "condense into a tetrahedral symmetric condensate (TSC) at an "
            "interstitial site of the metal lattice. The hypothesis claims the "
            "end state fuses to 2 He-4 + 47.6 MeV without neutrons or primary "
            "gamma rays; this is the hypothesis's claim, not an established "
            "result (Takahashi 2014 allows weak 1-10 keV electromagnetic "
            "transitions, and the Be-8* spin-parity is unresolved). The rate "
            "here is a surrogate, not the published EQPET/Langevin model."
        )

    @property
    def configurable_parameters(self) -> Dict[str, Any]:
        return {
            "site_type": {
                "default": "tetrahedral",
                "description": "Interstitial site type (tetrahedral or octahedral)",
            },
            "coherence_factor": {
                "default": 1.0,
                "description": "Coherence quality 0-1 (1 = perfect 4-body coherence)",
            },
            "lattice_constant_A": {
                "default": 3.89,
                "description": "Host lattice constant in Angstroms (3.89 for Pd)",
            },
        }

    def is_applicable(self, conditions: Dict[str, float]) -> bool:
        T = conditions.get("temperature", 0)
        loading = conditions.get("loading_ratio", 0)
        return T > 0 and loading > 0.8  # TSC requires high D loading

    def calculate(
        self,
        conditions: Dict[str, float],
        config: Optional[Dict[str, Any]] = None,
    ) -> TheoryContribution:
        config = config or {}
        T = conditions.get("temperature", 300.0)
        loading = conditions.get("loading_ratio", 0.9)
        pressure = conditions.get("pressure", 101325.0)
        n_ion = conditions.get("electron_density", 6.8e28)

        if not self.is_applicable(conditions):
            return self._neutral("Loading ratio < 0.8 or temperature <= 0")

        site_type = config.get("site_type", "tetrahedral")
        coherence = config.get("coherence_factor", 1.0)
        if "lattice_constant_A" in config:
            a_lattice = config.get("lattice_constant_A", 3.89) * 1e-10
        elif conditions.get("host_lattice_constant_m") is not None:
            a_lattice = float(conditions.get("host_lattice_constant_m"))
        else:
            a_lattice = 3.89e-10  # Pd default when the host lattice is not supplied

        # Tetrahedral site geometry via shared FGR library (EQ-TSC-GEOM-01).
        d_DD = fcc_d_dd_m(a_lattice)

        site_fraction = TETRAHEDRAL_SITE_FRACTION if site_type == "tetrahedral" else 0.5
        p_4_occupation = bernoulli_p4(loading, site_fraction)

        # Simulator surrogate barrier (not Takahashi's model): the published
        # multi-body barrier is exp(-n*Gamma) through EQPET potentials and gets
        # harder with n.  Here the 2-body Gamow energy is divided by
        # 4*coherence as a labelled stand-in for deep screening.
        # Standard 2-body Gamow: E_G = 2μc²(πZ₁Z₂α)²
        mu_2body = MD / 2.0  # reduced mass for D-D
        E_thermal_J = 1.5 * KB * T
        E_thermal_keV = E_thermal_J / (1e3 * E_CHARGE)

        # Standard 2-body Gamow energy
        E_gamow_2body = 2.0 * mu_2body * C**2 * (math.pi * ALPHA)**2

        # Simulator surrogate: E_G/(4*coherence).  This rule appears in none of
        # the Takahashi papers reviewed; it is not "Takahashi's key insight".
        coherence_reduction = 1.0 / (4.0 * max(coherence, 0.01))
        E_gamow_tsc = E_gamow_2body * coherence_reduction

        # Tunnelling probability: P ∝ exp(-π√(E_G/E)). Exponents stay unclamped.
        if E_thermal_J > 0:
            gamow_exponent_tsc_raw = math.pi * math.sqrt(E_gamow_tsc / max(E_thermal_J, 1e-30))
        else:
            gamow_exponent_tsc_raw = 0.0
        P_tunnel_tsc, status_tsc = linear_gamow_probability(gamow_exponent_tsc_raw)

        # Standard 2-body for comparison
        gamow_exp_2body_raw = math.pi * math.sqrt(E_gamow_2body / max(E_thermal_J, 1e-30))
        P_tunnel_2body, status_2body = linear_gamow_probability(gamow_exp_2body_raw)

        log10_ratio = log10_gamow_ratio(gamow_exponent_tsc_raw, gamow_exp_2body_raw)
        extra = log10_product(max(p_4_occupation, 1e-300))
        log10_raw = None if log10_ratio is None or extra is None else log10_ratio + extra
        cap = display_enhancement_from_log10(log10_raw)
        enhancement = cap["enhancement_factor"]

        # Reaction rate estimate (per site per second)
        # Rate = n_sites × P_4_occupation × tunnelling_rate × nuclear_S_factor
        # Site count is a simulator assumption: an FCC cell has 8 tetrahedral and
        # 4 octahedral interstitial sites; 4 sites per cell is the count used here.
        n_sites_per_m3 = TSC_SITES_PER_CELL_ASSUMED / a_lattice**3
        attempt_frequency = KB * T / HBAR  # thermal attempt frequency
        log10_p_tsc = log10_gamow_probability(gamow_exponent_tsc_raw)
        log10_rate = log10_product(n_sites_per_m3, max(p_4_occupation, 1e-300), attempt_frequency)
        if log10_rate is not None and log10_p_tsc is not None:
            log10_rate += log10_p_tsc
        rate_per_m3 = linear_from_log10(log10_rate) if log10_rate is not None else 0.0

        # Energy output
        energy_per_reaction = Q_VALUE_4D_J
        volume_m3 = REFERENCE_VOLUME_M3  # reference 1 cm³ (1e-6 m³)
        power_W = rate_per_m3 * energy_per_reaction * volume_m3

        # Confidence: based on loading quality and coherence
        loading_score = min((loading - 0.8) / 0.15, 1.0) if loading > 0.8 else 0.0
        coherence_score = coherence
        confidence = loading_score * coherence_score * TSC_MODEL_MATURITY_WEIGHT

        return TheoryContribution(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            enhancement_factor=enhancement,
            reaction_rate_modifier=enhancement,
            energy_output_watts=power_W,
            observables=stamp_observables({
                "d_DD_separation_pm": d_DD * 1e12,
                "p_4_occupation": p_4_occupation,
                "P_tunnel_tsc": P_tunnel_tsc,
                "P_tunnel_2body": P_tunnel_2body,
                "log10_P_tunnel_tsc": log10_gamow_probability(gamow_exponent_tsc_raw),
                "log10_P_tunnel_2body": log10_gamow_probability(gamow_exp_2body_raw),
                "P_tunnel_tsc_status": status_tsc,
                "P_tunnel_2body_status": status_2body,
                "gamow_energy_tsc_keV": E_gamow_tsc / (1e3 * E_CHARGE),
                "gamow_energy_2body_keV": E_gamow_2body / (1e3 * E_CHARGE),
                "reaction_rate_per_m3_s": rate_per_m3,
                "log10_reaction_rate_per_m3_s": log10_rate,
                "gamow_exponent_tsc_unclamped": gamow_exponent_tsc_raw,
                "gamow_exponent_2body_unclamped": gamow_exp_2body_raw,
                "gamow_exponent_tsc_clamped": 0.0,
                "gamow_exponent_2body_clamped": 0.0,
                "Q_value_MeV": Q_VALUE_4D_MEV,
                "power_density_W_m3": rate_per_m3 * energy_per_reaction,
                "product_He4": 1.0,
                "product_neutrons": 0.0,
                "product_gamma": 0.0,
            }, cap),
            parameters_used={
                "temperature": T,
                "loading_ratio": loading,
                "site_type": 1.0 if site_type == "tetrahedral" else 0.0,
                "coherence_factor": coherence,
                "lattice_constant_A": a_lattice * 1e10,
            },
            is_applicable=True,
            confidence=confidence,
            references=list(TSC_REFERENCES),
            primary_sources=[
                "Takahashi A. (2011) JCMNS 4 — Progress in Condensed Cluster Fusion Theory — takahashi2011",
                "Takahashi A. (2016) JCMNS 19, 298 — takahashi2016",
                "Takahashi A. (2026) 4HTSC WS Fusion Theory in brief view — takahashi2026",
            ],
            theory_model_version="takahashi_tsc_p0_approx_rate_v1",
            author_equations_vs_simulator_approximations={
                "tetrahedral_4D_geometry": "author_hypothesis",
                "barrier_rule_E_G_over_4_coherence": "simulator_surrogate_not_in_Takahashi_papers",
                "sites_per_cell_4": "simulator_assumption_FCC_has_8_tetrahedral_4_octahedral",
                "model_maturity_weight_0_85": "simulator_heuristic_no_paper_source",
                "products_He4_47_6_MeV_no_n_no_gamma": "author_hypothesis_claim_not_established",
                "rate_path": "simulator_approximation_not_full_Langevin",
                "not_generic_BEC_rate": "taxonomy_guard",
            },
            free_or_fitted_parameters=[
                {"name": "cluster_parameters", "kind": "mixed", "source": "module"},
            ],
            source_domain_limits=[
                "P0 uses approximate TSC rate path; full Langevin condensation dynamics = 0.3.9 P1.",
                "Gamow exponents are unclamped; linear P underflows at 300-2056 K while "
                "log10 P and the enhancement ratio stay finite. See log10_P_tunnel_* observables.",
                "4H/TSC WS (protium) channel is literature context only and is not implemented; its WS "
                "yield is the author's estimate, conditional on an assumed end-state lifetime and an "
                "unresolved weak-capture threshold (272 keV in the decks vs 0.782 MeV free).",
                "Not a generic Gibbs BEC condensate rate (see kim_bec for Kim BECNF).",
            ],
            model_fidelity="approximate",
            empirical_support="speculative",
            falsification_conditions=[
                "Failure to form the tetrahedral TSC state must suppress the claimed 4D pathway.",
            ],
            provenance={
                "geometry": "tetrahedral_4D_TSC",
                "dynamics_status": "approximate_rate_pending_Langevin_p1",
                "not_generic_bec": True,
                "surrogate_barrier_rule": "E_G/(4*coherence) — simulator surrogate, not from Takahashi papers",
                "gamow_exponent_clamped": False,
                "sites_per_cell_assumed": TSC_SITES_PER_CELL_ASSUMED,
                "reference_volume_m3": REFERENCE_VOLUME_M3,
                "model_maturity_weight": TSC_MODEL_MATURITY_WEIGHT,
                "products_status": "hypothesis_claim_not_established",
                "implementation_role": "equation_driven_approximate",
                "p1_rebuild_status": "started_scaffold",
                "p1_rebuild_targets": [
                    "langevin_tsc_condensation_trajectory",
                    "4D_geometry_observables",
                ],
            },
        )

    def get_metadata(self) -> TheoryMetadata:
        from app.physics_engine.workbench_enrichment import catalog_entry

        wb = catalog_entry("takahashi_tsc")
        return TheoryMetadata(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            description=self.description,
            configurable_parameters=self.configurable_parameters,
            references=list(TSC_REFERENCES),
            category="mechanism",
            primary_sources=[
                "Takahashi A. (2016) JCMNS 19, 298 — takahashi2016",
                "Takahashi A. (2026) 4HTSC WS Fusion Theory in brief view — takahashi2026",
            ],
            theory_model_version="takahashi_tsc_p0_approx_rate_v1",
            model_fidelity="approximate",
            empirical_support="speculative",
            taxonomy_kind="named_theory",
            display_model_version=str(wb.get("display_model_version", "")),
            historical_parents=list(wb.get("historical_parents", [])),
            predicted_signatures=list(wb.get("predicted_signatures", [])),
            falsifiers=list(wb.get("falsifiers", [])),
            equation_citations=list(wb.get("equation_citations", [])),
            identifiability_warnings=list(wb.get("identifiability_warnings", [])),
        )

    def _neutral(self, reason: str) -> TheoryContribution:
        logger.debug("TakahashiTSC not applicable: %s", reason)
        return TheoryContribution(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            is_applicable=False,
            confidence=0.0,
        )
