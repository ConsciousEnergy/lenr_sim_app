"""Host, isotope, phase, and pressure-quantity support (D18 / R07).

Unknown hosts are never palladium. An unsupported combination is withheld
before a physical rate or ranking is produced. An unsupported channel is
never remapped onto a different reaction. ``lenr_proved`` stays false.
"""
from __future__ import annotations

from typing import Any, Dict, Mapping, Optional

SUPPORTED_RATE_HOSTS = frozenset({
    "palladium", "nickel", "titanium", "lithium", "graphite",
    "silicon_carbide", "zirconium", "constantan",
})
HOST_ALIASES = {
    "carbon": "graphite",
    "sic": "silicon_carbide",
    "zr": "zirconium",
    "zrd2": "zirconium",
    "constantan_cu55ni44mn1": "constantan",
    "cu55ni44mn1": "constantan",
    "pd": "palladium",
    "ni": "nickel",
    "ti": "titanium",
    "li": "lithium",
}
SCREENING_ONLY_HOSTS = frozenset({"erbium", "iridium"})
LATTICE_GAPS = {
    "platinum": (
        "LatticeParameters lists platinum, but there is no MaterialProperties "
        "factory and no screening-prior row. Platinum is not a supported rate host."
    ),
}
SCREENING_ALIASES = {
    "constantan": "nickel",
    "constantan_cu55ni44mn1": "nickel",
    "cu55ni44mn1": "nickel",
}
SUPPORTED_ISOTOPES = frozenset({"deuterium", "hydrogen", "proton", "d", "h", "d2", "h2"})
ACOUSTIC_QUANTITIES = frozenset({"acoustic_amplitude", "acoustic_drive_amplitude"})
GAS_QUANTITIES = frozenset({
    "h2_partial_pressure", "h2_absorb_pressure", "gas_partial_pressure",
    "literature_pressure_bar",
})
STATIC_QUANTITIES = frozenset({
    "static_absolute", "unspecified_ambient", "ambient", "",
})
HOST_SPECIFIC_MODULES = {
    "piantelli_ni_h": frozenset({"nickel"}),
    "liquid_phase_ni": frozenset({"nickel"}),
    "liquid_phase_pd": frozenset({"palladium"}),
}
NI_H_SYSTEM_TOKENS = frozenset({
    "ni_h", "nickel_hydrogen", "nickel_h", "nih",
})
STATIC_AMBIENT_PA = 101325.0


def normalize_host(name: Optional[str]) -> str:
    key = (name or "").strip().lower().replace(" ", "_").replace("-", "_")
    return HOST_ALIASES.get(key, key)


def host_is_supported(name: Optional[str]) -> bool:
    key = normalize_host(name)
    return (not key) or key in SUPPORTED_RATE_HOSTS


def require_supported_host(name: Optional[str]) -> str:
    """Return the canonical supported host key, or raise ValueError."""
    key = normalize_host(name) or "palladium"
    if key in SUPPORTED_RATE_HOSTS:
        return key
    gap = LATTICE_GAPS.get(key)
    detail = gap or f"Host {name!r} has no supported property mapping."
    raise ValueError(detail)


def isotope_is_supported(reactant: Optional[str]) -> bool:
    key = (reactant or "").strip().lower()
    return (not key) or key in SUPPORTED_ISOTOPES


def material_system_token(host: Optional[str], reactant: Optional[str]) -> str:
    host_key = normalize_host(host) or "palladium"
    fuel = (reactant or "deuterium").strip().lower() or "deuterium"
    return f"{host_key}_{fuel}"


def is_ni_h_system(material_system: Optional[str]) -> bool:
    """Exact Ni-H tokens only. ``titanium_deuterium`` is not Ni-H."""
    key = (material_system or "").strip().lower().replace("-", "_").replace(" ", "_")
    if key in NI_H_SYSTEM_TOKENS:
        return True
    return key.startswith("nickel_")


def pressure_quantity_kind(quantity: Optional[str]) -> str:
    key = (quantity or "").strip().lower()
    if key in ACOUSTIC_QUANTITIES:
        return "acoustic"
    if key in GAS_QUANTITIES:
        return "gas"
    if key in STATIC_QUANTITIES or key == "unspecified":
        return "static_or_unspecified"
    return "unknown"


def route_pressure_conditions(conditions: Mapping[str, Any]) -> Dict[str, Any]:
    """Keep the quantity label. Gas modules never inherit an acoustic amplitude."""
    routed = dict(conditions)
    quantity = routed.get("pressure_quantity")
    kind = pressure_quantity_kind(quantity if isinstance(quantity, str) else None)
    routed["pressure_quantity_kind"] = kind
    if not quantity:
        routed["pressure_quantity"] = "unspecified_ambient"
    if kind != "acoustic":
        if kind == "gas" and routed.get("h2_absorb_pressure_pa") is None:
            routed["h2_absorb_pressure_pa"] = routed.get("pressure")
        return routed
    amplitude = routed.get("pressure")
    if amplitude is not None:
        routed["acoustic_amplitude_pa"] = amplitude
    static = routed.get("static_pressure_pa")
    routed["pressure"] = float(static) if static is not None else STATIC_AMBIENT_PA
    routed["pressure_is_gas_partial"] = False
    return routed


def module_inputs() -> Dict[str, Dict[str, str]]:
    """Pressure and host quantities each listed module actually models."""
    return {
        "piantelli_ni_h": {
            "host": "nickel",
            "pressure": "H2 partial pressure (h2_absorb_pressure_pa or gas quantity)",
        },
        "kasagi_radiant": {
            "host": "any supported host",
            "pressure": "H2 absorb pressure; acoustic amplitude is not a fallback",
        },
        "nae_model": {
            "host": "material_system exact token; Ni-H is not a substring match",
            "pressure": "unused",
        },
        "takahashi_tsc": {
            "host": "host_lattice_constant_m when supplied",
            "pressure": "labelled ambient or static; unused as gas fill",
        },
        "hagelstein_phonon": {
            "host": "host_debye_temperature_k when supplied",
            "pressure": "unused",
        },
        "bubble_lattice": {
            "host": "supported rate host only",
            "pressure": "static, acoustic, gas, and vapor stay separate",
        },
    }


def assess_support(
    *,
    host_material: Optional[str],
    reactant: Optional[str] = None,
    phase_classification: Optional[str] = None,
    pressure_quantity: Optional[str] = None,
    model: str = "unified_simulate",
) -> Dict[str, Any]:
    """Declare whether this host/isotope/phase/pressure/model combination is supported."""
    reasons = []
    host_key = normalize_host(host_material)
    host_ok = host_is_supported(host_material)
    if host_material and not host_ok:
        reasons.append(LATTICE_GAPS.get(host_key) or f"unsupported_host:{host_material}")
    isotope_ok = isotope_is_supported(reactant)
    if reactant and not isotope_ok:
        reasons.append(f"unsupported_isotope:{reactant}")
    phase = (phase_classification or "unknown").strip().lower() or "unknown"
    phase_ok = phase != "liquid_would_boil_below_saturation"
    if not phase_ok:
        reasons.append("solvent_phase_below_saturation")
    quantity_kind = pressure_quantity_kind(pressure_quantity)
    quantity_ok = quantity_kind != "unknown"
    if pressure_quantity and not quantity_ok:
        reasons.append(f"unsupported_pressure_quantity:{pressure_quantity}")
    supported = host_ok and isotope_ok and phase_ok and quantity_ok
    return {
        "supported": supported,
        "eligible_for_ranking": supported,
        "host_material": host_key or None,
        "host_supported": host_ok,
        "isotope_supported": isotope_ok,
        "phase_classification": phase,
        "host_phase": "unmodelled",
        "phase_supported": phase_ok,
        "pressure_quantity": pressure_quantity or "unspecified_ambient",
        "pressure_quantity_kind": quantity_kind,
        "pressure_quantity_supported": quantity_ok,
        "model": model,
        "reasons": reasons,
        "substitute_pd": False,
        "channel_remapped": False,
        "module_inputs": module_inputs(),
        "gaps": dict(LATTICE_GAPS),
        "screening_only_hosts": sorted(SCREENING_ONLY_HOSTS),
        "screening_aliases": dict(SCREENING_ALIASES),
    }


def module_allowed_on_host(theory_id: str, host_material: Optional[str]) -> bool:
    allowed = HOST_SPECIFIC_MODULES.get(theory_id)
    if allowed is None:
        return True
    key = normalize_host(host_material)
    if not key:
        return True
    return key in allowed
