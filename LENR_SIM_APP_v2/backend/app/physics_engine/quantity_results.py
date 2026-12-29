"""Typed per-quantity results for unified simulate (quantity-results-v1).

The primary reaction rate is the bare two-body reference (D15). A failed or
missing engine leaves that quantity unavailable; the legacy observable is
never substituted. Underflow keeps a finite log10 and a null linear value.
Nuclear heat and product rates come from the event ledger. Pipeline watts
and the 23.8 MeV deposition account stay labelled scenarios.

RORO: callers pass mappings and receive one block dict.
"""
from __future__ import annotations

import math
import uuid
from typing import Any, Dict, List, Mapping, Optional

from app.physics_engine.rate_availability import rate_availability, typed_status_for_rate

SCHEMA = "quantity-results-v1"
SEMANTICS_REVISION = "v044-finalization-1"
AVAILABLE_STATUSES = frozenset({"finite", "exact_zero", "underflow"})

QUANTITY_UNITS = {
    "reaction_rate": "m^-3 s^-1",
    "nuclear_heat": "W",
    "helium4_rate": "s^-1",
    "neutron_rate": "s^-1",
}


def new_execution_id() -> str:
    return uuid.uuid4().hex


def _finite_float(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number):
        return None
    return number


def typed_quantity(
    *,
    value: Optional[float],
    log10_value: Optional[float],
    unit: str,
    status: str,
    model_id: str,
    branch_id: str,
    domain: str,
    source: str,
    input_ref: str,
) -> Dict[str, Any]:
    available = status in AVAILABLE_STATUSES
    return {
        "value": value if available and status != "underflow" else None,
        "log10_value": log10_value if status in {"finite", "underflow"} else None,
        "unit": unit,
        "status": status,
        "model_id": model_id,
        "branch_id": branch_id,
        "domain": domain,
        "source": source,
        "input_ref": input_ref,
        "eligible_for_comparison": available,
    }


def _unavailable_quantity(
    *,
    unit: str,
    status: str,
    model_id: str,
    branch_id: str,
    domain: str,
    source: str,
    input_ref: str,
) -> Dict[str, Any]:
    return typed_quantity(
        value=None,
        log10_value=None,
        unit=unit,
        status=status,
        model_id=model_id,
        branch_id=branch_id,
        domain=domain,
        source=source,
        input_ref=input_ref,
    )


def reaction_rate_quantity(
    rate_block: Optional[Mapping[str, Any]],
    *,
    branch_id: str,
    domain: str,
    input_ref: str,
) -> Dict[str, Any]:
    """Primary rate from ``bare_reference``. Missing engine → unavailable."""
    block = dict(rate_block or {})
    bare = block.get("bare_reference")
    source = "reaction_rate_engine.bare_reference"
    unit = QUANTITY_UNITS["reaction_rate"]
    if not isinstance(bare, Mapping) or not bare:
        return _unavailable_quantity(
            unit=unit,
            status="unavailable",
            model_id="reaction_rate_engine",
            branch_id=branch_id,
            domain=domain,
            source=source,
            input_ref=input_ref,
        )
    availability = rate_availability(bare)
    status = typed_status_for_rate(bare, availability)
    provenance = dict(bare.get("provenance") or {})
    model_id = str(bare.get("model_id") or "reaction_rate_engine.bare_reference")
    log10_value = _finite_float(provenance.get("log10_rate_per_m3_s"))
    if log10_value is None:
        log10_value = _finite_float(availability.get("log10_rate_per_m3_s"))
    linear = _finite_float(bare.get("rate_per_m3_s"))
    if status == "finite" and (linear is None or linear <= 0.0):
        status = "numerical_failure" if linear is None else "exact_zero"
    if status == "underflow":
        linear = None
    if status == "exact_zero":
        linear = 0.0
        log10_value = None
    if status not in AVAILABLE_STATUSES:
        return _unavailable_quantity(
            unit=unit,
            status=status,
            model_id=model_id,
            branch_id=branch_id,
            domain=domain,
            source=source,
            input_ref=input_ref,
        )
    return typed_quantity(
        value=linear,
        log10_value=log10_value,
        unit=unit,
        status=status,
        model_id=model_id,
        branch_id=branch_id,
        domain=domain,
        source=source,
        input_ref=input_ref,
    )


def _scenario(
    *,
    scenario_id: str,
    kind: str,
    value: Optional[float],
    unit: str,
    model_id: str,
    source: str,
    status: str,
    log10_value: Optional[float] = None,
) -> Dict[str, Any]:
    return {
        "scenario_id": scenario_id,
        "kind": kind,
        "value": value,
        "log10_value": log10_value,
        "unit": unit,
        "model_id": model_id,
        "source": source,
        "status": status,
    }


def _legacy_scenarios(
    *,
    rate_block: Mapping[str, Any],
    observables: Mapping[str, Any],
    observables_provenance: Mapping[str, Any],
) -> List[Dict[str, Any]]:
    scenarios: List[Dict[str, Any]] = []
    enhanced = rate_block.get("rate") if isinstance(rate_block.get("rate"), Mapping) else None
    if isinstance(enhanced, Mapping):
        availability = rate_availability(enhanced)
        status = typed_status_for_rate(enhanced, availability)
        provenance = dict(enhanced.get("provenance") or {})
        value = _finite_float(enhanced.get("rate_per_m3_s")) if status == "finite" else (
            0.0 if status == "exact_zero" else None
        )
        scenarios.append(
            _scenario(
                scenario_id="enhanced_rate",
                kind="enhanced_rate",
                value=value,
                log10_value=_finite_float(provenance.get("log10_rate_per_m3_s")),
                unit=QUANTITY_UNITS["reaction_rate"],
                model_id=str(enhanced.get("model_id") or "reaction_rate_engine.rate"),
                source="reaction_rate_engine.rate",
                status=status,
            )
        )
    legacy_rate = _finite_float(observables.get("reaction_rate"))
    rate_prov = dict(observables_provenance.get("reaction_rate") or {})
    if legacy_rate is not None or rate_prov:
        raw_status = str(rate_prov.get("rate_value_status") or "")
        if raw_status in AVAILABLE_STATUSES:
            status = raw_status
        elif legacy_rate is None:
            status = "unavailable"
        elif legacy_rate == 0.0:
            status = "exact_zero"
        else:
            status = "finite"
        scenarios.append(
            _scenario(
                scenario_id="legacy_shift",
                kind="legacy_shift",
                value=legacy_rate if status in {"finite", "exact_zero"} else None,
                log10_value=_finite_float(rate_prov.get("log10_rate_per_m3_s")),
                unit=QUANTITY_UNITS["reaction_rate"],
                model_id=str(rate_prov.get("model_id") or "legacy_unified_model"),
                source="observables.reaction_rate",
                status=status,
            )
        )
    heat = _finite_float(observables.get("excess_heat_watts"))
    if heat is not None:
        scenarios.append(
            _scenario(
                scenario_id="legacy_excess_heat",
                kind="model_estimate",
                value=heat,
                unit=QUANTITY_UNITS["nuclear_heat"],
                model_id="legacy_unified_model",
                source="observables.excess_heat_watts",
                status="exact_zero" if heat == 0.0 else "finite",
            )
        )
    return scenarios


def _ledger_unavailable(
    name: str, *, branch_id: str, domain: str, input_ref: str
) -> Dict[str, Any]:
    return _unavailable_quantity(
        unit=QUANTITY_UNITS[name],
        status="unavailable",
        model_id="event_ledger",
        branch_id=branch_id,
        domain=domain,
        source="event_ledger",
        input_ref=input_ref,
    )


def build_quantity_results(
    *,
    rate_block: Optional[Mapping[str, Any]] = None,
    observables: Optional[Mapping[str, Any]] = None,
    observables_provenance: Optional[Mapping[str, Any]] = None,
    reaction_spec: Optional[Mapping[str, Any]] = None,
    execution_id: Optional[str] = None,
    host_material: Optional[str] = None,
    reactant: Optional[str] = None,
    temperature_k: Optional[float] = None,
    loading_ratio: Optional[float] = None,
    engine_failed: bool = False,
    active_volume_m3: Optional[float] = None,
    duty_fraction: Optional[float] = None,
    pipeline_contributions: Optional[Any] = None,
) -> Dict[str, Any]:
    """Build the additive ``quantity_results`` response block."""
    exec_id = execution_id or new_execution_id()
    spec = dict(reaction_spec or {})
    branch_id = str(spec.get("reaction_id") or "unknown")
    host = host_material or spec.get("host_material") or "unspecified"
    fuel = reactant or spec.get("requested_reactant") or spec.get("reactant_label") or "unspecified"
    temp = temperature_k if temperature_k is not None else "unspecified"
    loading = loading_ratio if loading_ratio is not None else "unspecified"
    domain = f"{host}/{fuel} T={temp} K loading={loading}"
    block = dict(rate_block or {})
    if engine_failed or not block.get("bare_reference"):
        rate_entry = _unavailable_quantity(
            unit=QUANTITY_UNITS["reaction_rate"],
            status="unavailable",
            model_id="reaction_rate_engine",
            branch_id=branch_id,
            domain=domain,
            source="reaction_rate_engine.bare_reference",
            input_ref=exec_id,
        )
    else:
        rate_entry = reaction_rate_quantity(
            block, branch_id=branch_id, domain=domain, input_ref=exec_id
        )
    from app.physics_engine.event_ledger import build_event_ledger
    from app.physics_engine.heat_component_kinds import heat_components_from_contributions

    ledger = build_event_ledger(
        rate_entry=rate_entry,
        reaction_spec=spec,
        active_volume_m3=active_volume_m3,
        duty_fraction=duty_fraction,
        branch_id=branch_id,
        domain=domain,
        input_ref=exec_id,
    )
    quantities = {"reaction_rate": rate_entry, **ledger["quantities"]}
    scenarios = _legacy_scenarios(
        rate_block=block,
        observables=dict(observables or {}),
        observables_provenance=dict(observables_provenance or {}),
    )
    if ledger.get("scenario"):
        scenarios.append(ledger["scenario"])
    for component in heat_components_from_contributions(pipeline_contributions):
        scenarios.append(
            _scenario(
                scenario_id=f"pipeline_{component['theory_id']}",
                kind=component["kind"],
                value=component["energy_output_watts"],
                unit=QUANTITY_UNITS["nuclear_heat"],
                model_id=component["theory_id"],
                source=f"theory_pipeline.{component['theory_id']}.energy_output_watts",
                status="exact_zero" if component["energy_output_watts"] == 0.0 else "finite",
            )
        )
    return {
        "schema": SCHEMA,
        "semantics_revision": SEMANTICS_REVISION,
        "execution_id": exec_id,
        "quantities": quantities,
        "scenarios": scenarios,
        "event_ledger": ledger["ledger"],
        "used_legacy_fallback": False,
    }
