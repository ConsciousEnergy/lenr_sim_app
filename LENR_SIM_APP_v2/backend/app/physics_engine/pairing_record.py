"""Strict Q↔σ pairing: boolean flags only, no inferred same-envelope pairing."""

from __future__ import annotations

from typing import Any, Mapping, Optional, Sequence, Tuple


def strict_pairing_flag(value: Any) -> Optional[bool]:
    """Return True/False only for real booleans; any other type is rejected."""
    if value is True:
        return True
    if value is False:
        return False
    return None


def pairing_bags(record: Mapping[str, Any]) -> Tuple[Mapping[str, Any], ...]:
    bags = [record]
    for key in ("parameters", "results"):
        bag = record.get(key)
        if isinstance(bag, Mapping):
            bags.append(bag)
    return tuple(bags)


def collect_pairing_flags(record: Mapping[str, Any]) -> Sequence[Any]:
    flags = []
    for bag in pairing_bags(record):
        if "moe_sigma_q_pairing_verified" in bag:
            flags.append(bag.get("moe_sigma_q_pairing_verified"))
    return flags


def pairing_record_of(record: Mapping[str, Any]) -> Optional[Mapping[str, Any]]:
    for bag in pairing_bags(record):
        pairing = bag.get("pairing_record")
        if isinstance(pairing, Mapping):
            return pairing
    return None


def run_identity(record: Mapping[str, Any]) -> Optional[str]:
    """Return the stored run or experiment identity, if one is present."""
    for bag in pairing_bags(record):
        for key in ("run_id", "id"):
            value = bag.get(key)
            if value is not None and str(value).strip():
                return str(value).strip()
    return None


def is_explicit_pairing_verified(record: Mapping[str, Any]) -> bool:
    """Verified only when every present flag is the boolean True and a pairing record names the run."""
    flags = collect_pairing_flags(record)
    if not flags:
        return False
    parsed = [strict_pairing_flag(flag) for flag in flags]
    if any(item is None for item in parsed):
        return False
    if len(set(parsed)) != 1:
        return False
    if parsed[0] is not True:
        return False
    pairing = pairing_record_of(record)
    if pairing is None:
        return False
    condition = pairing.get("run_or_condition_id")
    return bool(str(condition).strip()) if condition is not None else False
