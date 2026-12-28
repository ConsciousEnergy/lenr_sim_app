"""Isolation helpers for older public physics routes (v0.4.4 D19).

These routes may still return inspectable legacy numbers. They are not
canonical saves, ranking inputs, or evidence. Displayed Assenbaum screening
uses the F07 accuracy license at the route's collision energy.
"""

from __future__ import annotations

import math
from typing import Any, Dict, Optional

from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR
from app.physics_engine.screening_kernel import (
    PHYSICAL_STATUS_COMPUTED,
    PHYSICAL_STATUS_OMITTED_NOT_LICENSED,
    PHYSICAL_STATUS_OMITTED_OVERFLOW,
    assenbaum_accuracy_licensed,
    sommerfeld_parameter,
    ue_over_e,
)

LEGACY_ROUTE_CLASS = "legacy"
CANONICAL_EXCLUSION = {
    "route_class": LEGACY_ROUTE_CLASS,
    "canonical": False,
    "excluded_from_canonical_saves": True,
    "excluded_from_ranking": True,
    "excluded_from_evidence": True,
}


def legacy_route_metadata(route_id: str) -> Dict[str, Any]:
    """Provenance block stamped on every isolated legacy physics response."""
    return {
        **CANONICAL_EXCLUSION,
        "legacy_route_id": route_id,
        "legacy_note": (
            "Legacy public physics route. Numbers are inspectable model output "
            "and are excluded from canonical saves, ranking, and evidence."
        ),
    }


def licensed_collision_screening(
    *,
    screening_ev: float,
    energy_kev: float,
    z1: int = 1,
    z2: int = 1,
    reduced_mass_amu: float = 1.007,
) -> Dict[str, Any]:
    """Assenbaum factor licensed at the supplied collision energy.

    Unlicensed or non-positive screening returns the identity multiplier.
    The presentation value is capped at ``MAX_ENHANCEMENT_FACTOR``.
    """
    energy_ev = float(energy_kev) * 1000.0
    u_e = float(screening_ev or 0.0)
    ratio = ue_over_e(u_e, energy_ev) if energy_ev > 0.0 else None
    licensed = bool(
        u_e > 0.0
        and energy_ev > 0.0
        and assenbaum_accuracy_licensed(u_e, energy_ev)
    )
    if not licensed:
        return {
            "applied_factor": 1.0,
            "accuracy_licensed": False,
            "physical_status": (
                PHYSICAL_STATUS_OMITTED_NOT_LICENSED if u_e > 0.0 else "not_requested"
            ),
            "ue_over_e": None if ratio is None else float(ratio),
            "screening_potential_ev": u_e,
            "collision_energy_ev": energy_ev,
            "accuracy_equation_id": "EQ-ASSEN-ACC-01",
            "omission_reason": (
                "screening_omitted_accuracy_license"
                if u_e > 0.0
                else "no_screening_potential"
            ),
        }

    eta = sommerfeld_parameter(
        energy_ev,
        z1=int(z1),
        z2=int(z2),
        reduced_mass_amu=float(reduced_mass_amu),
    )
    exponent = math.pi * eta * u_e / energy_ev
    if exponent > 700.0:
        return {
            "applied_factor": 1.0,
            "accuracy_licensed": True,
            "physical_status": PHYSICAL_STATUS_OMITTED_OVERFLOW,
            "physical_enhancement": None,
            "ue_over_e": None if ratio is None else float(ratio),
            "screening_potential_ev": u_e,
            "collision_energy_ev": energy_ev,
            "accuracy_equation_id": "EQ-ASSEN-ACC-01",
            "omission_reason": "screening_omitted_overflow",
        }
    physical = float(math.exp(exponent))
    applied = min(physical, float(MAX_ENHANCEMENT_FACTOR))
    return {
        "applied_factor": float(applied),
        "accuracy_licensed": True,
        "physical_status": PHYSICAL_STATUS_COMPUTED,
        "physical_enhancement": physical,
        "ue_over_e": None if ratio is None else float(ratio),
        "screening_potential_ev": u_e,
        "collision_energy_ev": energy_ev,
        "accuracy_equation_id": "EQ-ASSEN-ACC-01",
        "omission_reason": None,
        "presentation_ceiling": float(MAX_ENHANCEMENT_FACTOR),
    }


def stamp_legacy_mapping(payload: Optional[Dict[str, Any]], route_id: str) -> Dict[str, Any]:
    """Copy a mapping and attach legacy isolation metadata."""
    body = dict(payload or {})
    body.update(legacy_route_metadata(route_id))
    return body
