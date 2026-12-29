"""Channel-consistent event ledger for canonical nuclear heat and products.

Event rate = R * V * d. Deposited power = event rate * E.
R is the primary bare two-body rate. E is the selected-branch Q, treated as
the energy scale with recovery fraction 1 (same convention as the selected-
branch heat floor). Neutron escape is not modelled, so this is an upper-bound
scale, not a calorimeter prediction. The 23.8 MeV D+D→He4 account stays a
named deposition scenario. ``lenr_proved`` stays false.
"""
from __future__ import annotations

import math
from typing import Any, Dict, Mapping, Optional, Tuple

from scipy import constants as const

from app.physics_engine.quantity_results import (
    QUANTITY_UNITS,
    typed_quantity,
)
from app.physics_engine.unified_lenr_model.reaction_spec import (
    DEPOSITION_DD_HE4_Q_MEV,
    DEPOSITION_DD_HE4_SCENARIO,
)

# Selected branch → (He-4 per event, neutrons per event). A branch-specific
# rate already includes the branch choice.
_BRANCH_PRODUCTS: Dict[str, Tuple[float, float]] = {
    "D(d,n)He3": (0.0, 1.0),
    "D(d,p)T": (0.0, 0.0),
    "D(d,gamma)He4": (1.0, 0.0),
    "p(p,e+nu)d": (0.0, 0.0),
    "p(d,gamma)He3": (0.0, 0.0),
}

_UNSUPPORTED = frozenset({"unsupported_channel"})
_MISSING = frozenset({"population_unknown", "loaded_isotope_unknown", "missing_input"})


def _finite(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number):
        return None
    return number


def _from_log10(log10_value: float) -> Tuple[Optional[float], str]:
    if not math.isfinite(log10_value):
        return None, "numerical_failure"
    if log10_value < math.log10(2.2250738585072014e-308):
        return None, "underflow"
    linear = math.pow(10.0, log10_value)
    if linear == 0.0:
        return None, "underflow"
    if not math.isfinite(linear):
        return None, "numerical_failure"
    return linear, "finite"


def _unavailable(
    name: str,
    *,
    status: str,
    branch_id: str,
    domain: str,
    input_ref: str,
) -> Dict[str, Any]:
    return typed_quantity(
        value=None,
        log10_value=None,
        unit=QUANTITY_UNITS[name],
        status=status,
        model_id="event_ledger",
        branch_id=branch_id,
        domain=domain,
        source="event_ledger",
        input_ref=input_ref,
    )


def _scaled_quantity(
    name: str,
    *,
    rate_entry: Mapping[str, Any],
    scale: float,
    branch_id: str,
    domain: str,
    input_ref: str,
) -> Dict[str, Any]:
    if scale == 0.0:
        return typed_quantity(
            value=0.0,
            log10_value=None,
            unit=QUANTITY_UNITS[name],
            status="exact_zero",
            model_id="event_ledger",
            branch_id=branch_id,
            domain=domain,
            source="event_ledger",
            input_ref=input_ref,
        )
    status = str(rate_entry.get("status") or "")
    if status == "exact_zero":
        return typed_quantity(
            value=0.0,
            log10_value=None,
            unit=QUANTITY_UNITS[name],
            status="exact_zero",
            model_id="event_ledger",
            branch_id=branch_id,
            domain=domain,
            source="event_ledger",
            input_ref=input_ref,
        )
    log10_rate = _finite(rate_entry.get("log10_value"))
    if log10_rate is None and status == "finite":
        linear_rate = _finite(rate_entry.get("value"))
        if linear_rate is not None and linear_rate > 0.0:
            log10_rate = math.log10(linear_rate)
    if log10_rate is None or scale <= 0.0:
        return _unavailable(
            name, status="numerical_failure", branch_id=branch_id, domain=domain, input_ref=input_ref
        )
    log10_value = log10_rate + math.log10(scale)
    linear, scaled_status = _from_log10(log10_value)
    return typed_quantity(
        value=linear,
        log10_value=log10_value if scaled_status in {"finite", "underflow"} else None,
        unit=QUANTITY_UNITS[name],
        status=scaled_status,
        model_id="event_ledger",
        branch_id=branch_id,
        domain=domain,
        source="event_ledger",
        input_ref=input_ref,
    )


def _channel_block_status(reaction_spec: Mapping[str, Any], rate_entry: Mapping[str, Any]) -> Optional[str]:
    rate_status = str(reaction_spec.get("rate_status") or "")
    if rate_status in _UNSUPPORTED or str(rate_entry.get("status") or "") == "unsupported_channel":
        return "unsupported_channel"
    if rate_status in _MISSING:
        return "missing_input"
    rate_typed = str(rate_entry.get("status") or "")
    if rate_typed not in {"finite", "exact_zero", "underflow"}:
        return rate_typed or "unavailable"
    return None


def build_event_ledger(
    *,
    rate_entry: Mapping[str, Any],
    reaction_spec: Optional[Mapping[str, Any]] = None,
    active_volume_m3: Optional[float] = None,
    duty_fraction: Optional[float] = None,
    branch_id: str,
    domain: str,
    input_ref: str,
) -> Dict[str, Any]:
    """Return typed nuclear heat, He-4, neutrons, and ledger metadata."""
    spec = dict(reaction_spec or {})
    nested = dict(spec.get("spec") or {})
    blocked = _channel_block_status(spec, rate_entry)
    duty_defaulted = duty_fraction is None
    duty = 1.0 if duty_defaulted else _finite(duty_fraction)
    volume = _finite(active_volume_m3)
    q_mev = _finite(nested.get("q_value_mev") if nested else spec.get("q_value_mev"))
    names = ("nuclear_heat", "helium4_rate", "neutron_rate")

    def blocked_quantities(status: str) -> Dict[str, Any]:
        return {
            name: _unavailable(
                name, status=status, branch_id=branch_id, domain=domain, input_ref=input_ref
            )
            for name in names
        }

    meta = {
        "volume_m3": volume,
        "duty_fraction": duty,
        "duty_defaulted": duty_defaulted,
        "q_mev": q_mev,
        "energy_basis": "selected_branch_q_recovery_1",
        "duty_applied_once": True,
        "lenr_proved": False,
    }
    if blocked:
        return {"quantities": blocked_quantities(blocked), "ledger": meta, "scenario": None}
    if volume is None or volume <= 0.0:
        return {"quantities": blocked_quantities("missing_input"), "ledger": meta, "scenario": None}
    if duty is None or duty < 0.0 or duty > 1.0:
        return {"quantities": blocked_quantities("missing_input"), "ledger": meta, "scenario": None}
    if q_mev is None or q_mev <= 0.0:
        quantities = blocked_quantities("unavailable")
        # Products do not need Q. Recompute them below only when heat can be formed.
        return {"quantities": quantities, "ledger": meta, "scenario": None}

    products = _BRANCH_PRODUCTS.get(branch_id, (0.0, 0.0))
    energy_j = q_mev * 1e6 * float(const.e)
    exposure = volume * duty
    quantities = {
        "nuclear_heat": _scaled_quantity(
            "nuclear_heat",
            rate_entry=rate_entry,
            scale=0.0 if duty == 0.0 else exposure * energy_j,
            branch_id=branch_id,
            domain=domain,
            input_ref=input_ref,
        ),
        "helium4_rate": _scaled_quantity(
            "helium4_rate",
            rate_entry=rate_entry,
            scale=0.0 if duty == 0.0 else exposure * products[0],
            branch_id=branch_id,
            domain=domain,
            input_ref=input_ref,
        ),
        "neutron_rate": _scaled_quantity(
            "neutron_rate",
            rate_entry=rate_entry,
            scale=0.0 if duty == 0.0 else exposure * products[1],
            branch_id=branch_id,
            domain=domain,
            input_ref=input_ref,
        ),
    }
    scenario = None
    deposition_q = _finite(nested.get("deposition_q_value_mev"))
    deposition_model = str(nested.get("deposition_model") or spec.get("deposition_model") or "")
    if deposition_model == DEPOSITION_DD_HE4_SCENARIO or deposition_q == DEPOSITION_DD_HE4_Q_MEV:
        scenario_q = deposition_q if deposition_q is not None else DEPOSITION_DD_HE4_Q_MEV
        scenario_energy = scenario_q * 1e6 * float(const.e)
        scenario_heat = _scaled_quantity(
            "nuclear_heat",
            rate_entry=rate_entry,
            scale=0.0 if duty == 0.0 else exposure * scenario_energy,
            branch_id=branch_id,
            domain=domain,
            input_ref=input_ref,
        )
        scenario = {
            "scenario_id": DEPOSITION_DD_HE4_SCENARIO,
            "kind": "deposition_scenario",
            "value": scenario_heat.get("value"),
            "log10_value": scenario_heat.get("log10_value"),
            "unit": "W",
            "model_id": DEPOSITION_DD_HE4_SCENARIO,
            "source": "event_ledger.deposition_scenario",
            "status": scenario_heat.get("status"),
            "q_mev": scenario_q,
            "branch_id": branch_id,
            "same_channel": False,
        }
    return {"quantities": quantities, "ledger": meta, "scenario": scenario}
