"""Separate pressure fields and phase feasibility for the bubble-lattice run.

Review 03 section 3 / M05: a single "pressure" number was easy to misread. Four
different quantities are reported side by side and are never summed:

* static absolute pressure   - the ambient the liquid sits at (Pa, absolute)
* acoustic amplitude         - peak of the oscillating drive, p_a * sin(2 pi f t)
* internal gas pressure      - the polytropic gas law inside the bubble
* vapor pressure             - saturation pressure of the solvent at the liquid T

Assumptions (explicit, per the review):

* Vapor pressure uses the IAPWS-IF97 region-4 saturation equation for **pure
  H2O** (273.15-647.096 K). It is not corrected for electrolyte activity and no
  D2O correlation is vendored here, so for a D2O or mixed solvent the field is
  ``None`` with a stated status; the H2O value is shown only as a labelled
  reference.
* The engine carries one ``ambient_temperature_k``. It seeds the adiabatic
  collapse-temperature scaling of the bubble gas and floors the rate-evaluation
  temperature; it is never applied to the host lattice separately. In this
  engine that scalar therefore refers to the liquid / bubble-gas side only.
* The solver's static pressure is the ``BubbleParameters.ambient_pressure``
  default (1 atm). It is *not* a user input, so a phase is classified only when
  the caller declares a static pressure and the temperature scope.

The module reads state; it does not change any solver number.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, Optional

PHASE_UNKNOWN = "unknown"
IAPWS_T_MIN_K = 273.15
IAPWS_T_MAX_K = 647.096
IAPWS_P_CRITICAL_PA = 22.064e6
TEMPERATURE_SCOPES = ("liquid", "host", "both")

# IAPWS-IF97 (2007) eq. 30, saturation pressure, coefficients n1..n10.
_N = (
    0.11670521452767e4,
    -0.72421316703206e6,
    -0.17073846940092e2,
    0.12020824702470e5,
    -0.32325550322333e7,
    0.14915108613530e2,
    -0.48232657361591e4,
    0.40511340542057e6,
    -0.23855557567849,
    0.65017534844798e3,
)


def water_saturation_pressure_pa(temperature_k: float) -> Optional[float]:
    """Pure-H2O saturation pressure in Pa, or ``None`` outside IAPWS validity."""
    if not math.isfinite(temperature_k): return None
    if temperature_k < IAPWS_T_MIN_K or temperature_k > IAPWS_T_MAX_K: return None
    n1, n2, n3, n4, n5, n6, n7, n8, n9, n10 = _N
    theta = temperature_k + n9 / (temperature_k - n10)
    a = theta**2 + n1 * theta + n2
    b = n3 * theta**2 + n4 * theta + n5
    c = n6 * theta**2 + n7 * theta + n8
    p_mpa = (2.0 * c / (-b + math.sqrt(b * b - 4.0 * a * c))) ** 4
    return p_mpa * 1e6


@dataclass(frozen=True)
class PressureFieldsInput:
    ambient_temperature_k: float
    acoustic_amplitude_pa: float
    solver_static_pressure_pa: float
    initial_gas_pressure_pa: float
    solvent_type: str = "unknown"
    electrolyte_molarity_mol_l: float = 0.0
    declared_static_pressure_pa: Optional[float] = None
    temperature_scope: Optional[str] = None
    fluid_density_kg_m3: Optional[float] = None
    dynamic_viscosity_pa_s: Optional[float] = None
    surface_tension_n_m: Optional[float] = None
    gas_type: Optional[str] = None


def _vapor_block(inp: PressureFieldsInput) -> Dict[str, Any]:
    solvent = (inp.solvent_type or "unknown").strip().lower()
    h2o_reference = water_saturation_pressure_pa(inp.ambient_temperature_k)
    block: Dict[str, Any] = {
        "value_pa": None,
        "h2o_pure_reference_pa": h2o_reference,
        "reference_source": "IAPWS-IF97 region 4 (pure H2O); NIST steam tables agree",
        "temperature_k": inp.ambient_temperature_k,
        "electrolyte_activity_applied": False,
        "electrolyte_molarity_mol_l": inp.electrolyte_molarity_mol_l,
    }
    if h2o_reference is None:
        block["status"] = "temperature_outside_iapws_range"
        return block
    if solvent != "h2o":
        block["status"] = f"solvent_isotope_not_modelled:{solvent}"
        return block
    block["value_pa"] = h2o_reference
    block["status"] = (
        "pure_solvent_reference_electrolyte_activity_not_applied"
        if inp.electrolyte_molarity_mol_l > 0.0
        else "pure_solvent"
    )
    return block


def _phase_block(inp: PressureFieldsInput, vapor: Dict[str, Any]) -> Dict[str, Any]:
    reasons = []
    if inp.temperature_scope not in TEMPERATURE_SCOPES:
        reasons.append("temperature_scope_not_declared")
    if inp.declared_static_pressure_pa is None:
        reasons.append("static_pressure_not_declared")
    if vapor["value_pa"] is None:
        reasons.append(f"vapor_pressure_unavailable:{vapor['status']}")
    if reasons:
        return {"classification": PHASE_UNKNOWN, "reasons": reasons}

    p_static = float(inp.declared_static_pressure_pa)
    p_sat = float(vapor["value_pa"])
    if p_static >= p_sat:
        classification = "liquid_above_saturation"
    else:
        classification = "liquid_would_boil_below_saturation"
    return {
        "classification": classification,
        "reasons": [],
        "static_minus_vapor_pa": p_static - p_sat,
        "scope": inp.temperature_scope,
        "scope_note": "classification describes the liquid only; the host phase is not modelled",
    }


def build_pressure_fields(inp: PressureFieldsInput) -> Dict[str, Any]:
    """Return the four separated pressure fields plus a phase verdict."""
    vapor = _vapor_block(inp)
    declared = inp.declared_static_pressure_pa
    notes = [
        "Static, acoustic, gas and vapor pressure are distinct quantities and are not summed here.",
        "A drive amplitude is not a static pressure: a 2 bar drive adds no static pressure.",
    ]
    if declared is not None and abs(declared - inp.solver_static_pressure_pa) > 1.0:
        notes.append("declared static pressure differs from the solver ambient; the solver number is unchanged")
    return {
        "static_absolute": {
            "solver_pa": inp.solver_static_pressure_pa,
            "solver_source": "BubbleParameters.ambient_pressure default (1 atm), not a user input",
            "declared_pa": declared,
        },
        "acoustic_amplitude": {"pa": inp.acoustic_amplitude_pa, "kind": "peak of oscillating drive"},
        "internal_gas": {
            "initial_pa": inp.initial_gas_pressure_pa,
            "law": "P0 + 2*sigma/R0 at R0, then van der Waals hard-core polytropic; vapor term not subtracted",
        },
        "vapor": vapor,
        "temperature_reference": {
            "value_k": inp.ambient_temperature_k,
            "engine_field": "bubble.ambient_temperature_k",
            "refers_to": "liquid / bubble-gas initial temperature (adiabatic scaling seed)",
            "host_temperature_modelled": False,
            "declared_scope": inp.temperature_scope,
        },
        "phase": _phase_block(inp, vapor),
        "fluid_properties_used": {
            "fluid_density_kg_m3": inp.fluid_density_kg_m3,
            "dynamic_viscosity_pa_s": inp.dynamic_viscosity_pa_s,
            "surface_tension_n_m": inp.surface_tension_n_m,
            "gas_type": inp.gas_type,
            "source": "BubbleParameters values consumed by the collapse ODE",
        },
        "host_phase": "unmodelled",
        "notes": notes,
    }


def phase_support_verdict(phase_block: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Reuse the solvent phase verdict. Host phase stays unmodelled."""
    block = dict(phase_block or {})
    classification = str(block.get("classification") or PHASE_UNKNOWN)
    return {
        "classification": classification,
        "host_phase": "unmodelled",
        "solvent_below_saturation": classification == "liquid_would_boil_below_saturation",
        "reasons": list(block.get("reasons") or []),
    }
