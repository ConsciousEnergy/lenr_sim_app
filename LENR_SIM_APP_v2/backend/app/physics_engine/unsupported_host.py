"""Withheld unified-simulate payload for an unsupported host or combination.

The request completes. Typed rates stay unavailable. Legacy float keys are
zeros marked withheld, not a palladium proxy and not a computed zero.
The event ledger is built from the unavailable rate, so heat and products
stay unavailable. ``lenr_proved`` stays false.
"""
from __future__ import annotations

from typing import Any, Dict, Tuple

from app.physics_engine.event_ledger import build_event_ledger
from app.physics_engine.quantity_results import build_quantity_results
from app.physics_engine.unified_lenr_model.host_support import assess_support


def support_for_request(request: Any, *, model: str) -> Dict[str, Any]:
    material = getattr(request, "material", None)
    environmental = getattr(request, "environmental", None)
    return assess_support(
        host_material=getattr(material, "host_material", None),
        reactant=getattr(material, "reactant", None),
        pressure_quantity=getattr(environmental, "pressure_quantity", None),
        model=model,
    )


def withheld_quantity_results(request: Any, support: Dict[str, Any]) -> Dict[str, Any]:
    material = getattr(request, "material", None)
    lattice = getattr(request, "lattice", None)
    environmental = getattr(request, "environmental", None)
    block = build_quantity_results(
        rate_block={},
        observables={},
        observables_provenance={},
        reaction_spec={
            "reaction_id": "unsupported_host",
            "host_material": getattr(material, "host_material", None),
            "requested_reactant": getattr(material, "reactant", None),
        },
        host_material=getattr(material, "host_material", None),
        reactant=getattr(material, "reactant", None),
        temperature_k=getattr(environmental, "temperature", None),
        loading_ratio=getattr(lattice, "loading_ratio", None),
        engine_failed=True,
        active_volume_m3=getattr(request, "active_volume_m3", None),
        duty_fraction=getattr(request, "duty_fraction", None),
    )
    quantities = dict(block.get("quantities") or {})
    rate = dict(quantities.get("reaction_rate") or {})
    rate["status"] = "unsupported_channel"
    rate["value"] = None
    rate["log10_value"] = None
    rate["eligible_for_comparison"] = False
    rate["eligible_for_ranking"] = False
    quantities["reaction_rate"] = rate
    # Rebuild heat and products from the withheld rate so the event ledger
    # stays bound to the same unsupported_channel status.
    ledger = build_event_ledger(
        rate_entry=rate,
        reaction_spec={
            "reaction_id": "unsupported_host",
            "rate_status": "unsupported_channel",
            "host_material": getattr(material, "host_material", None),
            "requested_reactant": getattr(material, "reactant", None),
        },
        active_volume_m3=getattr(request, "active_volume_m3", None),
        duty_fraction=getattr(request, "duty_fraction", None),
        branch_id="unsupported_host",
        domain=str(rate.get("domain") or "unsupported_host"),
        input_ref=str(rate.get("input_ref") or block.get("execution_id") or "withheld"),
    )
    quantities.update(ledger["quantities"])
    block["quantities"] = quantities
    block["event_ledger"] = ledger["ledger"]
    block["eligible_for_ranking"] = False
    block["host_support"] = support
    block["scenarios"] = []
    return block


def withheld_simulate_fields(request: Any, support: Dict[str, Any]) -> Dict[str, Any]:
    quantity_results = withheld_quantity_results(request, support)
    zeros = {
        "excess_heat_watts": 0.0,
        "tunneling_probability": 0.0,
        "reaction_rate": 0.0,
        "helium4_rate": 0.0,
        "neutron_rate": 0.0,
    }
    withheld_note = {
        "withheld": True,
        "reason": "unsupported_host",
        "substitute_pd": False,
        "legacy_zero_is_not_a_computed_rate": True,
    }
    return {
        "success": True,
        "enhancement": {"total": 0.0, "breakdown": {}, "withheld": True},
        "observables": zeros,
        "observables_provenance": {
            "reaction_rate": withheld_note,
            "excess_heat_watts": withheld_note,
        },
        "thresholds": {},
        "time_series": {"time": [], "heat_output": [], "enhancement": []},
        "confidence": 0.0,
        "validation": {
            "route_mode": "unsupported_host_withheld",
            "host_support": support,
            "eligible_for_ranking": False,
        },
        "analytics_transparency": {
            "is_model_output": True,
            "lenr_proved": False,
            "host_support": support,
            "eligible_for_ranking": False,
        },
        "uncertainty_interval": {},
        "falsification_conditions": [
            "Unsupported host: physical rate and ranking are withheld."
        ],
        "observables_bridge": {"host_support": support},
        "computation_time": 0.0,
        "quantity_results": quantity_results,
    }


def maybe_withhold_simulate(request: Any) -> Tuple[bool, Dict[str, Any]]:
    support = support_for_request(request, model="unified_simulate")
    if support["supported"]:
        return False, support
    return True, support
