"""Versioned enhancement pressure-choice option (Review 06 gap-check item 9).

The reporting proxy remains the default enhancement input. An explicit
``gas_law`` choice is opt-in and does not replace the proxy globally.
Neither law is rewritten here; this module only selects which already-
computed pressure feeds the enhancement product.
"""

from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Sequence

from app.physics_engine.pressure_trace import analytic_solver_gas_pressure_pa

PRESSURE_CHOICE_SCHEMA = "lenr-enhancement-pressure-choice-v1"
DEFAULT_ENHANCEMENT_PRESSURE_CHOICE = "reporting_proxy"
ENHANCEMENT_PRESSURE_CHOICES: Sequence[str] = (
    "reporting_proxy",
    "gas_law",
)

_CHOICE_NOTES = {
    "reporting_proxy": (
        "Legacy default. Enhancement, the 50-row timeline pressure_bar display "
        "path under this default, and max_pressure_bar consume the ambient-"
        "normalized reporting proxy. Archived comparisons stay on this input."
    ),
    "gas_law": (
        "Opt-in. Enhancement uses the solver polytropic gas-law pressure "
        "(surface tension + hard core). Displayed pressure_bar and "
        "max_pressure_bar stay the reporting proxy. Changing the default to "
        "this choice requires a per-PR fixture re-baseline."
    ),
}


def normalize_enhancement_pressure_choice(choice: Optional[str]) -> str:
    """Return a valid choice; unknown or empty values become the legacy default."""
    if choice is None:
        return DEFAULT_ENHANCEMENT_PRESSURE_CHOICE
    value = str(choice).strip().lower()
    if value in ENHANCEMENT_PRESSURE_CHOICES:
        return value
    return DEFAULT_ENHANCEMENT_PRESSURE_CHOICE


def resolve_enhancement_pressure_pa(
    model: Any,
    conditions: Mapping[str, Any],
    choice: Optional[str] = None,
) -> float:
    """Pick the enhancement pressure for one thermo sample.

    ``conditions["pressure"]`` stays the reporting proxy. The gas-law path
    recomputes the solver law at ``conditions["radius"]``; if that law is
    undefined, fall back to the proxy so the mechanism path still returns.
    """
    active = normalize_enhancement_pressure_choice(choice)
    proxy = conditions.get("pressure")
    proxy_pa = float(
        proxy
        if isinstance(proxy, (int, float)) and not isinstance(proxy, bool)
        else (
            float(model.bubble.ambient_pressure)
            * float(conditions["compression"]) ** (3.0 * float(model.bubble.polytropic_index))
        )
    )
    if active == "reporting_proxy":
        return proxy_pa

    radius = conditions.get("radius")
    if not isinstance(radius, (int, float)) or isinstance(radius, bool):
        return proxy_pa
    gas = analytic_solver_gas_pressure_pa(model, float(radius))
    if gas is None:
        return proxy_pa
    return float(gas)


def build_enhancement_pressure_choice(choice: Optional[str] = None) -> Dict[str, Any]:
    """Response provenance for the active enhancement pressure choice."""
    active = normalize_enhancement_pressure_choice(choice)
    return {
        "schema": PRESSURE_CHOICE_SCHEMA,
        "active": active,
        "default": DEFAULT_ENHANCEMENT_PRESSURE_CHOICE,
        "options": list(ENHANCEMENT_PRESSURE_CHOICES),
        "is_default": active == DEFAULT_ENHANCEMENT_PRESSURE_CHOICE,
        "note": _CHOICE_NOTES[active],
        "honesty": (
            "Both pressure definitions stay intact. The legacy reporting proxy "
            "remains the enhancement input unless an explicit versioned choice "
            "selects gas_law. Do not treat a gas_law run as a silent default "
            "change; re-baseline fixtures if the default ever moves."
        ),
    }


def apply_pressure_choice_to_basis(
    basis: Dict[str, Any],
    choice: Optional[str] = None,
) -> Dict[str, Any]:
    """Annotate an existing pressure_basis block with the active enhancement input."""
    if not basis:
        return basis
    active = normalize_enhancement_pressure_choice(choice)
    proxy_is_input = active == "reporting_proxy"
    gas_is_input = active == "gas_law"
    reporting = dict(basis.get("reporting_proxy") or {})
    reporting["enhancement_input"] = proxy_is_input
    reporting["note"] = (
        "This is the pressure currently consumed by enhancement, "
        "timeline pressure_bar, and max_pressure_bar. It is not the "
        "solver gas pressure."
        if proxy_is_input
        else (
            "Display and max_pressure_bar still use this reporting proxy. "
            "Enhancement for this run uses the solver gas-law pressure via "
            f"{PRESSURE_CHOICE_SCHEMA}."
        )
    )
    gas = dict(basis.get("gas_law") or {})
    gas["enhancement_input"] = gas_is_input
    gas["note"] = (
        "Solver polytropic gas law with surface tension and a hard core. "
        + (
            "Selected as the enhancement input for this run."
            if gas_is_input
            else "Not the enhancement input under the legacy default."
        )
    )
    updated = {
        **basis,
        "reporting_proxy": reporting,
        "gas_law": gas,
        "enhancement_pressure_choice": active,
        # pressure_trace series remain diagnostic; enhancement reads via the
        # versioned choice resolver, not by piping the trace arrays.
        "not_fed_to_enhancement": True,
    }
    return updated
