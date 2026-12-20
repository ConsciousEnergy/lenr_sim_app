"""Additive labels for the solver that ran, its validity band, and model gas fill.

These labels do not change production extrema, solver selection, ``gas_type``,
default drive, or enhancement pressure. ``compressibility_regime`` stays the
RP-style 0.01 / 0.1 bookkeeping field. Solver-specific bands match the RP/KM
comparison. Gas fill is a model label, not a laboratory bubble measurement.
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from app.physics_engine.collapse_extrema_readout import validity_at_peak_mach

GAS_FILL_NOTE = (
    "Bubble fill is a model gas label, not a laboratory measurement. Unified "
    "named-case BubbleParameters keep the deuterium default (gamma 1.399) even "
    "when the reactant is hydrogen. Switching gas_type is a physics re-baseline "
    "and is not done here."
)
SOLVER_VALIDITY_NOTE = (
    "Validity band applies to the solver that ran, using that solver's Mach "
    "bands. This is model bookkeeping, not a laboratory bubble measurement."
)
COMPRESSIBILITY_REGIME_NOTE = (
    "compressibility_regime still uses the RP-style Mach bands 0.01 / 0.1 for "
    "whichever solver ran. Use solver_validity for the band that applies to "
    "that solver."
)


def attach_solver_gas_labels(
    report: Optional[Dict[str, Any]],
    bubble_params: Any,
    solver_mode: Optional[str],
) -> Dict[str, Any]:
    """Return bubble_dynamics with additive solver and gas-fill labels."""
    labelled = dict(report or {})
    try:
        mode = str(
            solver_mode or labelled.get("bounds_solver_used") or labelled.get("mode")
            or "rayleigh_plesset"
        ).lower()
        peak_mach = float(labelled.get("peak_mach") or 0.0)
        gas_type = str(getattr(bubble_params, "gas_type", "deuterium") or "deuterium")
        gamma = float(getattr(bubble_params, "polytropic_index", 1.399))
        labelled["solver_that_ran"] = mode
        labelled["solver_validity"] = validity_at_peak_mach(mode, peak_mach)
        labelled["solver_validity"]["kind"] = "model_label"
        labelled["solver_validity"]["laboratory_measurement"] = False
        labelled["solver_validity"]["note"] = SOLVER_VALIDITY_NOTE
        labelled["gas_type"] = gas_type
        labelled["polytropic_index"] = gamma
        labelled["gas_fill"] = {
            "gas_type": gas_type,
            "polytropic_index": gamma,
            "kind": "model_label",
            "laboratory_measurement": False,
            "note": GAS_FILL_NOTE,
        }
        labelled["compressibility_regime_note"] = COMPRESSIBILITY_REGIME_NOTE
    except (TypeError, ValueError, AttributeError):
        return dict(report or {})
    return labelled


__all__ = [
    "COMPRESSIBILITY_REGIME_NOTE",
    "GAS_FILL_NOTE",
    "SOLVER_VALIDITY_NOTE",
    "attach_solver_gas_labels",
]
