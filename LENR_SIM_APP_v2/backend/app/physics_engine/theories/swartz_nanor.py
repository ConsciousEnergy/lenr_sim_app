"""
Swartz NANOR / LANR Optimal Operating Point Theory Module

Physics:
    Mitchell Swartz identified an Optimal Operating Point (OOP) in the
    2D parameter space of deuterium loading ratio vs. applied current
    density.  LANR (Lattice Assisted Nuclear Reactions) excess heat is
    maximised at a specific (loading, current) coordinate, and falls
    off rapidly when either parameter deviates.

    The NANOR device (ZrO2-PdD nanomaterial) demonstrated reproducible
    excess heat at MIT for extended periods when operated near the OOP.

    The model uses a 2D Gaussian response surface centred on the OOP,
    modulated by material quality and electrochemical parameters.

    Input power is current density times cell voltage times electrode
    area. Current density alone is a power density (W/cm²). COP uses
    that input power only when ``electrode_area_cm2`` is supplied.

References
----------
[1] Swartz, M. (2006). "Optimal Operating Point Characteristics".
    Proc. ICCF-11, 335-346.
[2] Swartz, M. & Hagelstein, P. L. (2015). "Demonstration of energy
    gain from a preloaded ZrO2-PdD nanostructured material".
    J. Condensed Matter Nucl. Sci. 15, 66.
[3] Swartz, M. (2021). "Excess heat from NANOR-type CF/LANR quantum
    electronic devices". J. Condensed Matter Nucl. Sci. 33, 1-26.
"""

from __future__ import annotations

import logging
import math
from typing import Any, Dict, Mapping, Optional

from app.physics_engine.theory_protocol import TheoryContribution, TheoryMetadata
from app.physics_engine.gamow_log import display_enhancement, stamp_observables

logger = logging.getLogger(__name__)

# Optimal Operating Point coordinates (from Swartz experimental data)
OOP_LOADING_DEFAULT = 0.90   # D/Pd ratio at OOP
OOP_CURRENT_DEFAULT = 50.0   # mA/cm² at OOP
# Model assumption: rough electrochemical cell voltage used for input power.
CELL_VOLTAGE_V_DEFAULT = 1.5


def _finite_number(value: Any) -> Optional[float]:
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number):
        return None
    return number


def _positive_area_cm2(conditions: Mapping[str, Any]) -> Optional[float]:
    area = _finite_number(conditions.get("electrode_area_cm2"))
    if area is None or area <= 0.0:
        return None
    return area


def _cell_voltage_V(conditions: Mapping[str, Any]) -> float:
    voltage = _finite_number(conditions.get("voltage_V"))
    if voltage is None:
        return CELL_VOLTAGE_V_DEFAULT
    return voltage


def input_power_accounting(
    *,
    current_density_mA_cm2: float,
    voltage_V: float,
    electrode_area_cm2: Optional[float],
    excess_power_W: float,
) -> Dict[str, Optional[float]]:
    """Convert current density to input power. Area is required for watts and COP."""
    density = current_density_mA_cm2 * 1e-3 * voltage_V
    if not math.isfinite(density):
        return {
            "input_power_density_W_cm2": None,
            "input_power_W": None,
            "cop": None,
        }
    input_power_W = None if electrode_area_cm2 is None else density * electrode_area_cm2
    cop = None
    if input_power_W is not None and input_power_W > 0.0:
        cop = (excess_power_W + input_power_W) / input_power_W
    return {
        "input_power_density_W_cm2": density,
        "input_power_W": input_power_W,
        "cop": cop,
    }


class SwartzNanorTheory:
    """LANR Optimal Operating Point model for NANOR/ZrO2-PdD systems."""

    @property
    def theory_id(self) -> str:
        return "swartz_nanor"

    @property
    def theory_name(self) -> str:
        return "Swartz NANOR/LANR Optimal Operating Point"

    @property
    def description(self) -> str:
        return (
            "Lattice Assisted Nuclear Reactions exhibit a sharp Optimal Operating "
            "Point (OOP) in the loading-current parameter space. The NANOR device "
            "(ZrO2-PdD nanostructure) shows reproducible excess heat at the OOP "
            "with a Gaussian falloff when parameters deviate."
        )

    @property
    def configurable_parameters(self) -> Dict[str, Any]:
        return {
            "oop_loading_target": {
                "default": OOP_LOADING_DEFAULT,
                "description": "Optimal loading ratio D/Pd at OOP",
            },
            "oop_current_target": {
                "default": OOP_CURRENT_DEFAULT,
                "description": "Optimal current density mA/cm² at OOP",
            },
            "loading_sigma": {
                "default": 0.05,
                "description": "Width of Gaussian in loading dimension",
            },
            "current_sigma": {
                "default": 15.0,
                "description": "Width of Gaussian in current dimension (mA/cm²)",
            },
            "max_excess_power_W": {
                "default": 0.08,
                "description": "Peak excess power at OOP in watts (NANOR scale)",
            },
        }

    def is_applicable(self, conditions: Dict[str, float]) -> bool:
        loading = conditions.get("loading_ratio", 0)
        return loading > 0

    def calculate(
        self,
        conditions: Dict[str, float],
        config: Optional[Dict[str, Any]] = None,
    ) -> TheoryContribution:
        config = config or {}
        T = conditions.get("temperature", 300.0)
        loading = conditions.get("loading_ratio", 0.9)
        current_density = conditions.get("current_density_mA_cm2", 50.0)

        if not self.is_applicable(conditions):
            return self._neutral("Loading ratio is zero")

        oop_L = config.get("oop_loading_target", OOP_LOADING_DEFAULT)
        oop_J = config.get("oop_current_target", OOP_CURRENT_DEFAULT)
        sigma_L = config.get("loading_sigma", 0.05)
        sigma_J = config.get("current_sigma", 15.0)
        P_max = config.get("max_excess_power_W", 0.08)

        # 2D Gaussian response surface: OOP model
        # P_excess = P_max × exp(-((L-L0)/(2σL))² - ((J-J0)/(2σJ))²)
        dL = (loading - oop_L) / max(sigma_L, 1e-10)
        dJ = (current_density - oop_J) / max(sigma_J, 1e-10)
        oop_response = math.exp(-0.5 * (dL**2 + dJ**2))

        excess_power_W = P_max * oop_response

        # D17: 1 + oop_response * 100 is an uncalibrated model assumption.
        raw_enhancement = max(1.0, 1.0 + oop_response * 100.0)
        cap = display_enhancement(raw_enhancement)
        enhancement = cap["enhancement_factor"]

        voltage_V = _cell_voltage_V(conditions)
        area_cm2 = _positive_area_cm2(conditions)
        power = input_power_accounting(
            current_density_mA_cm2=current_density,
            voltage_V=voltage_V,
            electrode_area_cm2=area_cm2,
            excess_power_W=excess_power_W,
        )

        # Confidence: based on OOP proximity and loading quality
        oop_proximity = oop_response
        loading_quality = min(loading / oop_L, 1.0)
        confidence = 0.8 * oop_proximity * loading_quality  # 0.8 = well-replicated model

        parameters_used: Dict[str, Any] = {
            "temperature": T,
            "loading_ratio": loading,
            "current_density_mA_cm2": current_density,
            "voltage_V": voltage_V,
            "oop_loading_target": oop_L,
            "oop_current_target": oop_J,
        }
        if area_cm2 is not None:
            parameters_used["electrode_area_cm2"] = area_cm2

        return TheoryContribution(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            enhancement_factor=enhancement,
            reaction_rate_modifier=enhancement,
            energy_output_watts=excess_power_W,
            observables=stamp_observables({
                "oop_response": oop_response,
                "uncalibrated_scaling": 1.0,
                "scaling_is_model_assumption": 1.0,
                "excess_power_W": excess_power_W,
                "distance_from_oop_loading": abs(loading - oop_L),
                "distance_from_oop_current": abs(current_density - oop_J),
                "input_power_density_W_cm2": power["input_power_density_W_cm2"],
                "input_power_W": power["input_power_W"],
                "cop": power["cop"],
                "oop_loading_target": oop_L,
                "oop_current_target": oop_J,
                # NANOR/LANR produces He-4 (Swartz & Hagelstein 2015)
                "product_He4": 1.0,
                "product_neutrons": 0.0,
                "product_gamma": 0.0,
            }, cap),
            parameters_used=parameters_used,
            is_applicable=True,
            confidence=confidence,
            references=[
                "Swartz M. (2006) Proc. ICCF-11, 335 — swartz2006",
                "Swartz M. & Hagelstein P.L. (2015) JCMNS 15, 66 — swartz2015",
                "Swartz M. (2021) JCMNS 33, 1 — swartz2021",
            ],
            provenance={
                "uncalibrated_scaling": True,
                "scaling_kind": "model_assumption",
                "scaling_rule": "1 + oop_response * 100",
                "primary_composition": False,
            },
        )

    def get_metadata(self) -> TheoryMetadata:
        return TheoryMetadata(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            description=self.description,
            configurable_parameters=self.configurable_parameters,
            references=[
                "Swartz M. (2006) Proc. ICCF-11, 335 — swartz2006",
                "Swartz M. & Hagelstein P.L. (2015) JCMNS 15, 66 — swartz2015",
            ],
            category="engineering",
        )

    def _neutral(self, reason: str) -> TheoryContribution:
        logger.debug("SwartzNanor not applicable: %s", reason)
        return TheoryContribution(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            is_applicable=False,
            confidence=0.0,
        )
