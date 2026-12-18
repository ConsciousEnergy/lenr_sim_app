"""Engine-only zero-drive initial-state diagnostic (Review 06 §01).

Separates three rest-state cases with acoustic amplitude ``Pa = 0``:

1. ``no_field`` — double-layer field off; Laplace-balanced gas cancels ambient
   and surface tension at ``R = R0``.
2. ``shipped_state`` — production ``BubbleParameters`` defaults
   (``E0 = 1e8 V/m``); the Maxwell stress term alone drives expansion.
3. ``rebalanced_gas_inventory`` — a hypothetical gas inventory that cancels
   net drive with the shipped field still on. Production defaults are not
   changed.

This module is a labelled diagnostic. It does not lower the public HTTP
``driving_pressure_bar`` floor (0.1 bar), does not alter enhancement inputs,
and does not change production KM/RP defaults.

Code assumptions (not measured pre-trigger data):

* Field scaling ``E = E0 (R0/R)^2``
* Sign of the electric term: ``+ ε0 E²/2`` added to the wall pressure balance
* Permittivity: vacuum ``ε0`` (``scipy.constants.epsilon_0``)
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from app.physics_engine.bubble_lattice_interaction import (
    BubbleLatticeInteraction,
    BubbleParameters,
    LatticeParameters,
)

DIAGNOSTIC_SCHEMA = "zero-drive-initial-state-v1"
HTTP_DRIVING_PRESSURE_FLOOR_BAR = 0.1
DEFAULT_INITIAL_RADIUS_M = 10e-6
DEFAULT_FREQUENCY_HZ = 20e3
DEFAULT_AMBIENT_TEMPERATURE_K = 300.0
# Review 06 hand-check fixture uses the shipped double-layer default.
SHIPPED_DOUBLE_LAYER_FIELD_V_M = 1e8

FIELD_ASSUMPTIONS = {
    "scaling": {
        "form": "E = E0 * (R0 / R)^2",
        "label": "code_assumption",
        "note": (
            "Double-layer field intensifies with compression. Not verified "
            "against pre-trigger laboratory onset data in this diagnostic."
        ),
    },
    "sign": {
        "form": "+ epsilon_0 * E^2 / 2 in Delta p",
        "label": "code_assumption",
        "note": (
            "The Maxwell stress contribution is added to the wall pressure "
            "balance (positive outward drive at rest). Sign is a model choice."
        ),
    },
    "permittivity": {
        "form": "epsilon_0 (vacuum permittivity)",
        "source": "scipy.constants.epsilon_0 via BubbleLatticeInteraction.EPS0",
        "label": "code_assumption",
        "note": (
            "Uses vacuum permittivity, not a measured liquid or interfacial "
            "effective permittivity."
        ),
    },
}

HONESTY_NOTE = (
    "Engine-only zero-drive diagnostic. Separates no field, the shipped "
    "initial state, and a hypothetical rebalanced gas inventory. Field "
    "scaling, sign, and permittivity are code assumptions. The HTTP "
    "driving_pressure_bar minimum remains 0.1 bar; Pa = 0 is not a public "
    "API default. Production bubble parameters and enhancement inputs are "
    "unchanged."
)


def _net_drive_pa(terms: Dict[str, float]) -> float:
    """Signed wall net drive matching RP/KM ``Δp`` (Pa)."""
    return (
        float(terms["P_gas"])
        - float(terms["P_infinity"])
        - float(terms["P_surface"])
        - float(terms["P_viscous"])
        + float(terms["P_electric"])
    )


def _rp_acceleration_m_s2(
    net_drive_pa: float,
    *,
    fluid_density_kg_m3: float,
    radius_m: float,
    wall_velocity_m_s: float = 0.0,
) -> float:
    """Rayleigh–Plesset wall acceleration at the given net drive."""
    return (
        float(net_drive_pa) / float(fluid_density_kg_m3)
        - 1.5 * float(wall_velocity_m_s) ** 2
    ) / float(radius_m)


def _term_snapshot(
    model: BubbleLatticeInteraction,
    *,
    radius_m: float,
    wall_velocity_m_s: float = 0.0,
    time_s: float = 0.0,
) -> Dict[str, float]:
    terms = model.pressure_terms(radius_m, wall_velocity_m_s, time_s)
    net = _net_drive_pa(terms)
    return {
        "P_gas_pa": float(terms["P_gas"]),
        "P_infinity_pa": float(terms["P_infinity"]),
        "P_surface_pa": float(terms["P_surface"]),
        "P_viscous_pa": float(terms["P_viscous"]),
        "P_electric_pa": float(terms["P_electric"]),
        "net_drive_pa": float(net),
        "rp_acceleration_m_s2": float(
            _rp_acceleration_m_s2(
                net,
                fluid_density_kg_m3=model.bubble.fluid_density,
                radius_m=radius_m,
                wall_velocity_m_s=wall_velocity_m_s,
            )
        ),
    }


def _shipped_rest_bubble(
    *,
    initial_radius_m: float = DEFAULT_INITIAL_RADIUS_M,
    ambient_temperature_k: float = DEFAULT_AMBIENT_TEMPERATURE_K,
    frequency_hz: float = DEFAULT_FREQUENCY_HZ,
    double_layer_field_v_m: float = SHIPPED_DOUBLE_LAYER_FIELD_V_M,
) -> BubbleParameters:
    """Rest-state bubble with ``Pa = 0`` and shipped field default."""
    return BubbleParameters(
        initial_radius=float(initial_radius_m),
        driving_pressure=0.0,
        frequency=float(frequency_hz),
        ambient_temperature=float(ambient_temperature_k),
        double_layer_field=float(double_layer_field_v_m),
    )


def evaluate_zero_drive_cases(
    *,
    initial_radius_m: float = DEFAULT_INITIAL_RADIUS_M,
    ambient_temperature_k: float = DEFAULT_AMBIENT_TEMPERATURE_K,
    frequency_hz: float = DEFAULT_FREQUENCY_HZ,
    host_material: str = "palladium",
    lattice: Optional[LatticeParameters] = None,
) -> Dict[str, Any]:
    """Return the three Review 06 zero-drive rest-state cases.

    Acoustic amplitude is forced to zero inside this diagnostic only. Callers
    that serve the public HTTP API must keep ``driving_pressure_bar >= 0.1``.
    """
    lattice_params = lattice or LatticeParameters.for_material(host_material)
    radius_m = float(initial_radius_m)

    shipped_bubble = _shipped_rest_bubble(
        initial_radius_m=radius_m,
        ambient_temperature_k=ambient_temperature_k,
        frequency_hz=frequency_hz,
    )
    shipped_model = BubbleLatticeInteraction(shipped_bubble, lattice_params)
    shipped = _term_snapshot(shipped_model, radius_m=radius_m)

    no_field_bubble = _shipped_rest_bubble(
        initial_radius_m=radius_m,
        ambient_temperature_k=ambient_temperature_k,
        frequency_hz=frequency_hz,
        double_layer_field_v_m=0.0,
    )
    no_field_model = BubbleLatticeInteraction(no_field_bubble, lattice_params)
    no_field = _term_snapshot(no_field_model, radius_m=radius_m)

    # Hypothetical inventory: reduce the rest gas pressure by P_electric so
    # net drive cancels with the shipped field still present. Production
    # `_gas_pressure` is not modified; this is a reported counterfactual.
    shipped_gas_pa = float(shipped["P_gas_pa"])
    electric_pa = float(shipped["P_electric_pa"])
    rebalanced_gas_pa = shipped_gas_pa - electric_pa
    inventory_scale = (
        rebalanced_gas_pa / shipped_gas_pa if abs(shipped_gas_pa) > 0.0 else 0.0
    )
    rebalanced_net = (
        rebalanced_gas_pa
        - float(shipped["P_infinity_pa"])
        - float(shipped["P_surface_pa"])
        - float(shipped["P_viscous_pa"])
        + electric_pa
    )
    rebalanced = {
        "P_gas_pa": float(rebalanced_gas_pa),
        "P_infinity_pa": float(shipped["P_infinity_pa"]),
        "P_surface_pa": float(shipped["P_surface_pa"]),
        "P_viscous_pa": float(shipped["P_viscous_pa"]),
        "P_electric_pa": float(electric_pa),
        "net_drive_pa": float(rebalanced_net),
        "rp_acceleration_m_s2": float(
            _rp_acceleration_m_s2(
                rebalanced_net,
                fluid_density_kg_m3=shipped_bubble.fluid_density,
                radius_m=radius_m,
            )
        ),
        "inventory_scale_vs_shipped": float(inventory_scale),
        "kind": "hypothetical_rebalanced_gas_inventory",
        "note": (
            "Counterfactual rest gas pressure P_g' = P_g_shipped - P_electric "
            "so net drive is zero with the shipped field on. Not a production "
            "default and not written into BubbleParameters."
        ),
    }

    return {
        "schema": DIAGNOSTIC_SCHEMA,
        "opt_in": True,
        "engine_only": True,
        "acoustic_amplitude_pa": 0.0,
        "http_driving_pressure_floor_bar": HTTP_DRIVING_PRESSURE_FLOOR_BAR,
        "http_floor_unchanged": True,
        "state": {
            "radius_m": radius_m,
            "wall_velocity_m_s": 0.0,
            "time_s": 0.0,
            "ambient_temperature_k": float(ambient_temperature_k),
            "frequency_hz": float(frequency_hz),
            "shipped_double_layer_field_v_m": SHIPPED_DOUBLE_LAYER_FIELD_V_M,
        },
        "cases": {
            "no_field": {
                **no_field,
                "double_layer_field_v_m": 0.0,
                "kind": "no_field",
            },
            "shipped_state": {
                **shipped,
                "double_layer_field_v_m": SHIPPED_DOUBLE_LAYER_FIELD_V_M,
                "kind": "shipped_initial_state",
            },
            "rebalanced_gas_inventory": rebalanced,
        },
        "field_assumptions": FIELD_ASSUMPTIONS,
        "note": HONESTY_NOTE,
    }


def run_zero_drive_diagnostic(
    bubble: Optional[BubbleParameters] = None,
    lattice: Optional[LatticeParameters] = None,
) -> Dict[str, Any]:
    """Convenience entry used by the opt-in API and engine tests.

    When ``bubble`` is supplied, only geometry / temperature / frequency are
    read. Acoustic amplitude is still forced to zero inside the diagnostic;
    the caller's production ``driving_pressure`` is not mutated.
    """
    if bubble is None:
        return evaluate_zero_drive_cases(lattice=lattice)
    return evaluate_zero_drive_cases(
        initial_radius_m=float(bubble.initial_radius),
        ambient_temperature_k=float(bubble.ambient_temperature),
        frequency_hz=float(bubble.frequency),
        lattice=lattice,
    )


__all__ = [
    "DIAGNOSTIC_SCHEMA",
    "FIELD_ASSUMPTIONS",
    "HONESTY_NOTE",
    "HTTP_DRIVING_PRESSURE_FLOOR_BAR",
    "evaluate_zero_drive_cases",
    "run_zero_drive_diagnostic",
]
