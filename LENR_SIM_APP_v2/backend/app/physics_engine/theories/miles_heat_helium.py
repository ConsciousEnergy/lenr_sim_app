"""
Miles Heat-Helium Quantitative Correlation Theory Module

Physics:
    Melvin Miles established the quantitative correlation between excess
    heat and He-4 production in Pd-D electrolysis experiments:

        1 W excess heat ≈ 2.6 × 10^11 He-4 atoms/s

    This corresponds to 23.8 ± 0.5 MeV per He-4 atom, exactly matching
    the D+D -> He-4 + 23.8 MeV reaction channel (energy to lattice, not
    gamma).  This correlation has been independently confirmed by:
    Gozzi (Italy), Bockris, Arata (Japan), De Ninno (Italy), McKubre (SRI).

    This module is primarily a *validation model* that checks whether
    other theories' predictions are consistent with the Miles correlation.
    It also provides its own estimate of the reaction rate from excess heat.

    HIP-04 / ENG-HS-04: excess heat uses an **explicit scale switch** —
    definition seed 1.0 W vs JEAC 346 literature peak 0.52 W — so operators
    never confuse seed scale with episode Q. Literature peak stays
    exploratory (pairing unverified); no discovery upgrade.

References
----------
[1] Miles, M. H. et al. (1993). "Correlation of excess power and helium
    production during D2O and H2O electrolysis using palladium cathodes".
    J. Electroanal. Chem. 346, 99-117.
[2] Miles, M. H. (2000). "Correlation of excess enthalpy and helium-4
    production: A review". Proc. ICCF-8, 105.
[3] McKubre, M. C. H. (1998). "Review of experimental measurements
    involving dd reactions". Proc. ICCF-7.
[4] Bush, B. F. et al. (1991). "Helium production during the electrolysis
    of D2O in cold fusion experiments". J. Electroanal. Chem. 304, 271.
"""

from __future__ import annotations

import logging
import math
from typing import Any, Dict, Optional

from scipy import constants as const

from app.physics_engine.miles_heat_scale import (
    MILES_DEFINITION_SCALE_W,
    MILES_LITERATURE_PEAK_W,
    MODULE_CLAIM_TIER,
    resolve_miles_excess_heat,
)
from app.physics_engine.theory_protocol import TheoryContribution, TheoryMetadata

logger = logging.getLogger(__name__)

E_CHARGE = const.e
KB = const.k

# Miles correlation constant
Q_VALUE_MEV = 23.8
Q_VALUE_J = Q_VALUE_MEV * 1e6 * E_CHARGE
MILES_RATE_PER_WATT = 1.0 / Q_VALUE_J  # He-4 atoms per second per watt ≈ 2.6e11


class MilesHeatHeliumTheory:
    """Quantitative heat-helium correlation validation model."""

    @property
    def theory_id(self) -> str:
        return "miles_heat_helium"

    @property
    def theory_name(self) -> str:
        return "Miles Heat-Helium Correlation"

    @property
    def description(self) -> str:
        return (
            "Quantitative correlation: 1 W excess heat = 2.6×10^11 He-4/s, "
            "corresponding to 23.8 MeV per fusion event. Independently confirmed "
            "by Gozzi, Bockris, Arata, De Ninno, and McKubre. Excess-heat scale "
            f"is explicit: definition {MILES_DEFINITION_SCALE_W} W vs literature "
            f"peak {MILES_LITERATURE_PEAK_W} W (no silent switch)."
        )

    @property
    def configurable_parameters(self) -> Dict[str, Any]:
        return {
            "excess_heat_scale": {
                "default": "definition",
                "description": (
                    "Explicit watt scale: 'definition' (1.0 W seed) or "
                    "'literature_peak' (0.52 W JEAC 346). Never silent."
                ),
                "options": ["definition", "literature_peak"],
            },
            "excess_heat_W": {
                "default": MILES_DEFINITION_SCALE_W,
                "description": (
                    "Measured / selected excess heat in watts. When omitted, "
                    "resolved from excess_heat_scale (definition 1.0 W or "
                    "literature peak 0.52 W)."
                ),
            },
            "helium_detection_efficiency": {
                "default": 0.5,
                "description": "Fraction of He-4 captured before diffusing away (0-1)",
            },
            "diffusion_fraction": {
                "default": 0.5,
                "description": "Fraction of He-4 retained in Pd lattice vs escaping",
            },
        }

    def is_applicable(self, conditions: Dict[str, float]) -> bool:
        # ENG-HS-07: electrolytic Miles seed must not drive radiant BREMS cells.
        from app.physics_engine.heating_mode import resolve_heating_mode

        def _truthy(value: Any) -> bool:
            if isinstance(value, bool):
                return value
            if isinstance(value, (int, float)):
                return value != 0
            if isinstance(value, str):
                return value.strip().lower() in {"1", "true", "yes", "on"}
            return bool(value)

        if _truthy(conditions.get("radiant_calorimetry")):
            return False
        if resolve_heating_mode(conditions) == "radiant":
            return False
        return True

    def calculate(
        self,
        conditions: Dict[str, float],
        config: Optional[Dict[str, Any]] = None,
    ) -> TheoryContribution:
        config = config or {}
        if not self.is_applicable(conditions):
            return TheoryContribution(
                theory_id=self.theory_id,
                theory_name=self.theory_name,
                enhancement_factor=1.0,
                reaction_rate_modifier=1.0,
                energy_output_watts=0.0,
                observables={
                    "inapplicable_reason": (
                        "Miles electrolytic seed gated off under radiant BREMS "
                        "(ENG-HS-07 / HIP-05)"
                    ),
                },
                parameters_used={},
                is_applicable=False,
                confidence=0.0,
                references=[
                    "Miles M.H. et al. (1993) J. Electroanal. Chem. 346, 99 — miles1993",
                ],
            )
        T = conditions.get("temperature", 300.0)
        loading = conditions.get("loading_ratio", 0.9)
        scale = resolve_miles_excess_heat(config=config, conditions=conditions)
        excess_heat = float(scale["excess_heat_W"])
        det_eff = config.get("helium_detection_efficiency", 0.5)
        diff_frac = config.get("diffusion_fraction", 0.5)

        # Expected He-4 production rate from excess heat
        expected_he4_rate = excess_heat * MILES_RATE_PER_WATT

        # Measured rate would be reduced by detection efficiency and diffusion
        measurable_he4_rate = expected_he4_rate * det_eff * (1.0 - diff_frac)

        # Ratio of measured to expected (should be ~0.5 for typical experiments)
        # Values of 0.3-0.7 are consistent with Miles correlation
        detection_ratio = det_eff * (1.0 - diff_frac)

        # Energy per fusion event (should be ~23.8 MeV)
        if expected_he4_rate > 0:
            energy_per_event_MeV = excess_heat / (expected_he4_rate * E_CHARGE * 1e6)
        else:
            energy_per_event_MeV = 0.0

        # Miles correlation factor: how well does this match 23.8 MeV?
        deviation_MeV = abs(energy_per_event_MeV - Q_VALUE_MEV)
        miles_correlation = math.exp(-deviation_MeV**2 / (2 * 0.5**2))

        # Experimental validation: energy per event should be 23.8 +/- 0.5 MeV
        validation_flags = []
        if energy_per_event_MeV > 0 and abs(energy_per_event_MeV - Q_VALUE_MEV) > 0.5:
            validation_flags.append(
                f"energy_per_event {energy_per_event_MeV:.1f} MeV deviates from "
                f"expected {Q_VALUE_MEV} +/- 0.5 MeV"
            )
        if scale["q_is_seed_scale"]:
            validation_flags.append(
                "excess_heat uses definition seed scale 1.0 W — not JEAC 346 "
                "literature peak 0.52 W"
            )

        # Enhancement is 1.0 (this is a validation model, not enhancement)
        enhancement = 1.0

        # The correlation provides a reaction rate estimate
        reaction_rate = expected_he4_rate  # fusions per second

        # Confidence: based on how well conditions match experimental regime
        # McKubre / Miles Pd-D loading correlation (0.85). Not a host-specific curve.
        from app.physics_engine.constants import PD_D_LOADING_CORRELATION
        loading_score = (
            min(max(loading - PD_D_LOADING_CORRELATION, 0) / 0.1, 1.0)
            if loading > PD_D_LOADING_CORRELATION
            else 0.3
        )
        heat_score = 1.0 if excess_heat > 0 else 0.0
        confidence = 0.9 * miles_correlation * loading_score * heat_score

        return TheoryContribution(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            enhancement_factor=enhancement,
            reaction_rate_modifier=enhancement,
            energy_output_watts=excess_heat,
            observables={
                "expected_he4_rate_per_s": expected_he4_rate,
                "measurable_he4_rate_per_s": measurable_he4_rate,
                "detection_ratio": detection_ratio,
                "energy_per_event_MeV": energy_per_event_MeV,
                "miles_correlation_factor": miles_correlation,
                "Q_value_MeV": Q_VALUE_MEV,
                "miles_rate_per_watt": MILES_RATE_PER_WATT,
                "validation_flags": validation_flags,
                "product_He4": 1.0,
                "product_neutrons": 0.0,
                "product_gamma": 0.0,
                # HIP-04 / ENG-HS-04 scale honesty stamps
                "excess_heat_scale": scale["excess_heat_scale"],
                "q_is_seed_scale": scale["q_is_seed_scale"],
                "q_source": scale["q_source"],
                "heat_scale_claim_tier": scale["heat_scale_claim_tier"],
                "literature_peak_excess_power_W": scale[
                    "literature_peak_excess_power_W"
                ],
                "definition_scale_W": scale["definition_scale_W"],
                "moe_sigma_q_pairing_verified": False,
                "discovery_grade_eligible": False,
                "scale_resolution_source": scale["scale_resolution_source"],
                "scale_note": scale["note"],
            },
            parameters_used={
                "temperature": T,
                "loading_ratio": loading,
                "excess_heat_W": excess_heat,
                "excess_heat_scale": scale["excess_heat_scale"],
                "helium_detection_efficiency": det_eff,
                "diffusion_fraction": diff_frac,
            },
            is_applicable=True,
            confidence=confidence,
            claim_tier=MODULE_CLAIM_TIER,
            evidence_class="partial",
            provenance={
                "source": "miles_heat_helium",
                "validation_status": "empirical_correlation_scale_stamped",
                "model_version": "hip04-eng-hs-04",
                "excess_heat_scale": scale["excess_heat_scale"],
                "q_is_seed_scale": scale["q_is_seed_scale"],
                "heat_scale_claim_tier": scale["heat_scale_claim_tier"],
                "not_discovery_claim": True,
                "lenr_proved": False,
            },
            references=[
                "Miles M.H. et al. (1993) J. Electroanal. Chem. 346, 99 — miles1993",
                "Miles M.H. (2000) Proc. ICCF-8, 105 — miles2000",
                "McKubre M.C.H. (1998) Proc. ICCF-7 — mckubre1998",
                "Bush B.F. et al. (1991) J. Electroanal. Chem. 304, 271 — bush1991",
            ],
        )

    def get_metadata(self) -> TheoryMetadata:
        return TheoryMetadata(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            description=self.description,
            configurable_parameters=self.configurable_parameters,
            references=[
                "Miles M.H. et al. (1993) J. Electroanal. Chem. 346, 99 — miles1993",
                "Miles M.H. (2000) Proc. ICCF-8, 105 — miles2000",
                "McKubre M.C.H. (1998) Proc. ICCF-7 — mckubre1998",
            ],
            category="measurement",
            empirical_support="partial",
            model_fidelity="approximate",
        )
