"""Forward and inverse experimental consistency calculator (Review 03 §4 / M07).

Forward: channel rate → deposited energy, product inventory, detector response,
residuals against optional observations.

Inverse: required event rate P / (ε Q) with an explicit deposited fraction
ε satisfying 0 < ε ≤ 1. ``decide-uq-default-and-epsilon`` is still open, so ε
has no default.

Outputs are conditional requirements, not predicted yields. ``lenr_proved``
stays false. This module is not imported by scoring, the decision oracle, or
EQ-OPEN discharge.
"""
from __future__ import annotations

import math
from typing import Dict, Mapping, Optional, Tuple

from .consistency_channels import (
    CHANNEL_DD_GAMMA_HE4,
    CHANNEL_DD_HE4_ACCOUNT,
    CHANNEL_DD_N_HE3,
    CHANNEL_DD_P_T,
    CHANNEL_TSC_4D,
    CONSISTENCY_CHANNELS,
    DD_HE4_ACCOUNT_Q_MEV,
    SECONDS_PER_DAY,
    ConsistencyChannel,
    list_consistency_channels,
    resolve_consistency_channel,
)

SCHEMA_VERSION = "consistency-calculator-v1"
OUTPUT_KIND = "conditional_requirement"

HONESTY_LOCKS: Dict[str, object] = {
    "lenr_proved": False,
    "eq_open_stay_open": True,
    "rh_theta_scoring": False,
    "predicted_yield": False,
    "output_kind": OUTPUT_KIND,
    "closes_eq_open": False,
}

#: Review 03 §4 assumed excess-heat rows. Full deposition is a named case,
#: not a calculator default.
SECTION4_POWERS_W: Tuple[float, ...] = (1e-3, 0.1, 1.0, 10.0)
SECTION4_FULL_DEPOSITION = 1.0


def _finite(name: str, value: float) -> float:
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{name} must be finite")
    return number


def require_deposited_fraction(deposited_fraction: Optional[float]) -> float:
    if deposited_fraction is None:
        raise ValueError("deposited_fraction (ε) is required; there is no default")
    epsilon = _finite("deposited_fraction", deposited_fraction)
    if not (0.0 < epsilon <= 1.0):
        raise ValueError("deposited_fraction must satisfy 0 < ε ≤ 1")
    return epsilon


def require_named_sink(energy_momentum_sink: Optional[str]) -> str:
    if energy_momentum_sink is None:
        raise ValueError("energy_momentum_sink is required")
    sink = str(energy_momentum_sink).strip()
    if not sink:
        raise ValueError("energy_momentum_sink must name the assumed momentum/energy sink")
    return sink


def _honesty(channel: ConsistencyChannel, sink: str, epsilon: float) -> Dict[str, object]:
    return {
        **HONESTY_LOCKS,
        "schema_version": SCHEMA_VERSION,
        "channel_id": channel.channel_id,
        "channel_label": channel.label,
        "q_MeV": channel.q_mev,
        "q_J": channel.q_joules,
        "q_basis": channel.q_basis,
        "neutron_branch": channel.neutron_branch,
        "he4_per_event": channel.he4_per_event,
        "claim_tier": channel.claim_tier,
        "deposited_fraction": epsilon,
        "energy_momentum_sink": sink,
        "recommended_sink": channel.recommended_sink,
        "product_kinetic_MeV": dict(channel.product_kinetic_mev),
        "notes": (
            "Conditional requirement for the named channel, deposition fraction "
            "and sink. Not a predicted yield and not a measurement."
        ),
    }


def inverse_required_rate(
    power_w: float,
    *,
    channel_id: str,
    deposited_fraction: float,
    energy_momentum_sink: str,
) -> Dict[str, object]:
    """Events/s needed to supply ``power_w``: P / (ε Q)."""
    channel = resolve_consistency_channel(channel_id)
    epsilon = require_deposited_fraction(deposited_fraction)
    sink = require_named_sink(energy_momentum_sink)
    power = _finite("power_W", power_w)
    if power < 0.0:
        raise ValueError("power_W must be ≥ 0")
    rate = power / (epsilon * channel.q_joules)
    he4_day = rate * channel.he4_per_event * SECONDS_PER_DAY
    return {
        **_honesty(channel, sink, epsilon),
        "mode": "inverse",
        "power_W": power,
        "required_event_rate_s": rate,
        "produced_he4_per_day": he4_day,
        "produced_per_day": {
            product: rate * multiplicity * SECONDS_PER_DAY
            for product, multiplicity in channel.products.items()
        },
    }


def _efficiency_map(
    products: Mapping[str, float], values: Optional[Mapping[str, float]], name: str
) -> Optional[Dict[str, float]]:
    if values is None:
        return None
    resolved: Dict[str, float] = {}
    for product in products:
        if product not in values:
            raise ValueError(f"{name} missing product {product!r}")
        eff = _finite(f"{name}[{product}]", values[product])
        if not (0.0 <= eff <= 1.0):
            raise ValueError(f"{name}[{product}] must satisfy 0 ≤ efficiency ≤ 1")
        resolved[product] = eff
    return resolved


def _apply_efficiency(
    counts: Mapping[str, float], efficiency: Optional[Mapping[str, float]]
) -> Dict[str, Optional[float]]:
    if efficiency is None:
        return {product: None for product in counts}
    return {product: float(counts[product]) * float(efficiency[product]) for product in counts}


def forward_consistency(
    event_rate_s: float,
    *,
    channel_id: str,
    deposited_fraction: float,
    energy_momentum_sink: str,
    duration_s: float,
    recovery_efficiency: Optional[Mapping[str, float]] = None,
    detection_efficiency: Optional[Mapping[str, float]] = None,
    observed_power_W: Optional[float] = None,
    observed_counts: Optional[Mapping[str, float]] = None,
) -> Dict[str, object]:
    """Channel rate → deposited energy, inventories, detector response, residuals."""
    channel = resolve_consistency_channel(channel_id)
    epsilon = require_deposited_fraction(deposited_fraction)
    sink = require_named_sink(energy_momentum_sink)
    rate = _finite("event_rate_s", event_rate_s)
    duration = _finite("duration_s", duration_s)
    if rate < 0.0:
        raise ValueError("event_rate_s must be ≥ 0")
    if duration <= 0.0:
        raise ValueError("duration_s must be > 0")

    deposited_power = rate * epsilon * channel.q_joules
    deposited_energy = deposited_power * duration
    produced = {
        product: rate * multiplicity * duration
        for product, multiplicity in channel.products.items()
    }
    recovery = _efficiency_map(channel.products, recovery_efficiency, "recovery_efficiency")
    detection = _efficiency_map(channel.products, detection_efficiency, "detection_efficiency")
    recovered = _apply_efficiency(produced, recovery)
    recovered_for_detect = {
        product: (recovered[product] if recovered[product] is not None else None)
        for product in produced
    }
    if detection is None or any(value is None for value in recovered_for_detect.values()):
        detected = {product: None for product in produced}
        detected_status = "not_supplied"
    else:
        detected = {
            product: float(recovered_for_detect[product]) * float(detection[product])
            for product in produced
        }
        detected_status = "computed"

    detector_response = {}
    for product in produced:
        rec = recovered[product]
        det = detected[product]
        if rec is None or det is None or rec == 0.0:
            detector_response[product] = None
        else:
            detector_response[product] = float(det) / float(rec)

    heat_residual = None
    if observed_power_W is not None:
        heat_residual = _finite("observed_power_W", observed_power_W) - deposited_power

    count_residuals: Dict[str, Optional[float]] = {product: None for product in produced}
    if observed_counts is not None:
        for product in produced:
            if product not in observed_counts:
                continue
            observed = _finite(f"observed_counts[{product}]", observed_counts[product])
            reference = detected[product]
            count_residuals[product] = None if reference is None else observed - float(reference)

    return {
        **_honesty(channel, sink, epsilon),
        "mode": "forward",
        "event_rate_s": rate,
        "duration_s": duration,
        "deposited_power_W": deposited_power,
        "deposited_energy_J": deposited_energy,
        "inventory": {
            "produced": produced,
            "recovered": recovered,
            "detected": detected,
            "produced_status": "computed",
            "recovered_status": "computed" if recovery is not None else "not_supplied",
            "detected_status": detected_status,
        },
        "detector_response": detector_response,
        "residuals": {"heat_W": heat_residual, "counts": count_residuals},
    }


def reproduce_section4_table() -> Tuple[Dict[str, object], ...]:
    """Review 03 §4 rows at the named full-deposition case ε = 1."""
    rows = []
    for power in SECTION4_POWERS_W:
        row = inverse_required_rate(
            power,
            channel_id=CHANNEL_DD_HE4_ACCOUNT,
            deposited_fraction=SECTION4_FULL_DEPOSITION,
            energy_momentum_sink="lattice_or_third_body",
        )
        rows.append(row)
    return tuple(rows)


def section4_payload() -> Dict[str, object]:
    return {
        **HONESTY_LOCKS,
        "schema_version": SCHEMA_VERSION,
        "channel_id": CHANNEL_DD_HE4_ACCOUNT,
        "q_MeV": DD_HE4_ACCOUNT_Q_MEV,
        "deposited_fraction": SECTION4_FULL_DEPOSITION,
        "deposited_fraction_label": (
            "Named full-deposition case for reproducing Review 03 §4; "
            "not a calculator default."
        ),
        "energy_momentum_sink": "lattice_or_third_body",
        "rows": list(reproduce_section4_table()),
        "channels": list(list_consistency_channels()),
    }


__all__ = [
    "CHANNEL_DD_GAMMA_HE4",
    "CHANNEL_DD_HE4_ACCOUNT",
    "CHANNEL_DD_N_HE3",
    "CHANNEL_DD_P_T",
    "CHANNEL_TSC_4D",
    "CONSISTENCY_CHANNELS",
    "HONESTY_LOCKS",
    "OUTPUT_KIND",
    "SCHEMA_VERSION",
    "forward_consistency",
    "inverse_required_rate",
    "reproduce_section4_table",
    "require_deposited_fraction",
    "require_named_sink",
    "section4_payload",
]
