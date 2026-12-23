"""Typed measured-residual calorimetry for the excess-power route.

P_res = P_out - P_in - P_chem. A positive residual is a quantity to
investigate. It does not identify a source. Negative residuals are kept.
``lenr_proved`` stays false.
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class MeasuredExcessPowerResult(BaseModel):
    """Steady measured residual and optional standardized residual."""

    excess_power_W: float = Field(description="P_out - P_in - P_chem (W)")
    input_power_W: float = Field(description="Electrical input power (W)")
    output_power_W: float = Field(description="Measured thermal output (W)")
    chemical_power_W: float = Field(description="Chemical contribution (W)")
    measurement_uncertainty_W: float = Field(description="Stated residual uncertainty (W)")
    statistical_significance: Optional[float] = Field(
        default=None,
        description=(
            "excess / uncertainty only when the stated uncertainty is the "
            "full combined standard uncertainty and is positive"
        ),
    )
    cop: Optional[float] = Field(default=None, description="P_out / P_in when P_in > 0")
    metadata: Dict[str, Any] = Field(default_factory=dict)


def measured_excess_power(
    *,
    measured_output_W: float,
    electrical_input_W: float,
    chemical_power_W: float = 0.0,
    measurement_uncertainty_W: float = 0.0,
) -> MeasuredExcessPowerResult:
    """Return the measured residual. Does not infer a nuclear source."""
    output_w = float(measured_output_W)
    input_w = float(electrical_input_W)
    chemical_w = float(chemical_power_W)
    uncertainty_w = float(measurement_uncertainty_W)
    excess_w = output_w - input_w - chemical_w
    significance: Optional[float] = None
    if uncertainty_w > 0.0:
        significance = excess_w / uncertainty_w
    cop: Optional[float] = (output_w / input_w) if input_w > 0.0 else None
    return MeasuredExcessPowerResult(
        excess_power_W=excess_w,
        input_power_W=input_w,
        output_power_W=output_w,
        chemical_power_W=chemical_w,
        measurement_uncertainty_W=uncertainty_w,
        statistical_significance=significance,
        cop=cop,
        metadata={
            "model_output": True,
            "basis": (
                "Measured residual P_out - P_in - P_chem. Not a source "
                "identification and not a laboratory LENR claim."
            ),
            "lenr_proved": False,
            "not_discovery_claim": True,
        },
    )
