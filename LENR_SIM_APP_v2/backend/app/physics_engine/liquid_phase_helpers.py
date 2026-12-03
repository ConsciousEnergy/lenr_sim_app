"""Shared liquid-phase heating / phase-fraction / thermionic helpers.

Host coefficients are injected by TheoryModules — never blend Pd/Ni here.
"""

from __future__ import annotations

import math
from typing import Any, Dict, Mapping, Optional, Tuple

from scipy import constants as const

from app.physics_engine.heating_mode import resolve_heating_mode
from app.physics_engine import liquid_phase_governance as lpg

KB = const.k
E_CHARGE = const.e
LETTS_CLASS_LASER_MW_CEILING = 30.0

_PD_HOST_TOKENS = frozenset(
    {
        "pd",
        "palladium",
        "pd-d",
        "pdd",
        "palladium_deuteride",
        "pd_d2o",
        "pd-d2o",
    }
)

_NI_HOST_TOKENS = frozenset(
    {
        "ni",
        "nickel",
        "ni-h",
        "nih",
        "nickel_hydride",
        "ni_h2",
        "ni-h2",
    }
)

# Alloys / plated hosts are related experiment classes — not pure-Ni liquid sims.
_NI_REJECT_TOKENS = frozenset(
    {
        "constantan",
        "cu_ni",
        "cu-ni",
        "cunimn",
        "ni_plated",
        "ni-plated",
        "nickel_plated",
        "nickel-plated",
        "plated_ni",
        "plated-ni",
        "plated_nickel",
        "plated-nickel",
        "pd_ni",
        "pd-ni",
        "ni_pd",
        "ni-pd",
    }
)


def truthy(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "on"}
    return bool(value)


def as_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def normalize_host(conditions: Mapping[str, Any], config: Mapping[str, Any]) -> str:
    raw = (
        conditions.get("host_material")
        or conditions.get("electrode_material")
        or config.get("host_material")
        or ""
    )
    return str(raw).strip().lower().replace(" ", "_")


def is_pd_host(token: str) -> bool:
    if not token:
        return False
    if token in _PD_HOST_TOKENS:
        return True
    if "ni" in token or "nickel" in token:
        return False
    return "palladium" in token or token.startswith("pd")


def is_ni_host(token: str) -> bool:
    """Pure Ni host only — never Constantan / Cu–Ni / Pd blend / plated Ni."""
    if not token:
        return False
    if token in _NI_REJECT_TOKENS:
        return False
    if "plated" in token:
        return False
    if "constantan" in token or "cu_ni" in token or "cu-ni" in token:
        return False
    if "pd" in token or "palladium" in token:
        return False
    if token in _NI_HOST_TOKENS:
        return True
    return "nickel" in token or token == "ni" or token.startswith("ni_")


def mode_to_source_term(mode: str) -> str:
    if mode == "photonic":
        return "P_photonic"
    if mode == "resistive":
        return "P_resistive"
    return "P_joule"


_HEATING_BAG_KEYS = (
    "heating_mode",
    "stimulation_mode",
    "letts_laser",
    "laser_stimulation",
    "photonic_heating",
    "P_photonic",
    "p_photonic",
    "resistive_heater",
    "P_resistive",
    "p_resistive",
    "radiant_calorimetry",
    "P_joule",
    "p_joule",
    # Electrolytic electrode I×V — joule selection, not heater I²R.
    "current_A",
    "voltage_V",
)


def _heating_mode_bag(
    conditions: Mapping[str, Any], config: Mapping[str, Any]
) -> Dict[str, Any]:
    """Merge config heating arms under conditions (conditions win on key clash)."""
    bag: Dict[str, Any] = {}
    for key in _HEATING_BAG_KEYS:
        if key in config:
            bag[key] = config[key]
    for key in _HEATING_BAG_KEYS:
        if key in conditions:
            bag[key] = conditions[key]
    return bag


def _has_heating_mode_selection(bag: Mapping[str, Any]) -> bool:
    """True when an explicit mode or stimulation arm selected a heating class."""
    if bag.get("heating_mode") is not None or bag.get("stimulation_mode") is not None:
        return True
    if (
        truthy(bag.get("letts_laser"))
        or truthy(bag.get("laser_stimulation"))
        or truthy(bag.get("photonic_heating"))
        or as_float(bag.get("P_photonic", bag.get("p_photonic")), 0.0) > 0.0
    ):
        return True
    if (
        truthy(bag.get("resistive_heater"))
        or as_float(bag.get("P_resistive", bag.get("p_resistive")), 0.0) > 0.0
    ):
        return True
    if truthy(bag.get("radiant_calorimetry")):
        return True
    if as_float(bag.get("P_joule", bag.get("p_joule")), 0.0) > 0.0:
        return True
    # Valid electrode current + voltage is electrolytic joule selection.
    # Heater-only (heater_current_A / heater_resistance_ohm) stays unselected
    # so Ni no_selection_fallback can still default to resistive I²R.
    if (
        as_float(bag.get("current_A"), 0.0) > 0.0
        and as_float(bag.get("voltage_V"), 0.0) > 0.0
    ):
        return True
    return False


def resolve_mode(
    conditions: Mapping[str, Any],
    config: Mapping[str, Any],
    *,
    no_selection_fallback: Optional[str] = None,
) -> str:
    """Resolve heating mode.

    Config and conditions are merged once (conditions win). When
    ``no_selection_fallback`` is set (Ni resistive default), it applies only on
    the shared joule fallthrough — never by stuffing a metadata
    ``heating_mode`` default that would override photonic / P_joule inference.
    """
    bag = _heating_mode_bag(conditions, config)
    mode = resolve_heating_mode(bag)
    if no_selection_fallback and mode == "joule" and not _has_heating_mode_selection(bag):
        return no_selection_fallback
    return mode


def _power_from_bag(bag: Mapping[str, Any], canonical: str, alias: str) -> float:
    """Read watts from the merged heating bag (canonical key before lowercase).

    Matches ``resolve_heating_mode`` precedence: same-key condition overrides
    land in the bag first via ``_heating_mode_bag``; then ``P_*`` beats ``p_*``.
    """
    if canonical in bag:
        return as_float(bag[canonical], 0.0)
    if alias in bag:
        return as_float(bag[alias], 0.0)
    return 0.0


def resolve_powers(
    conditions: Mapping[str, Any], config: Mapping[str, Any], mode: str
) -> Dict[str, float]:
    """Three source-term powers; zero inactive knobs unless report_all."""
    bag = _heating_mode_bag(conditions, config)
    p_joule = _power_from_bag(bag, "P_joule", "p_joule")
    p_resistive = _power_from_bag(bag, "P_resistive", "p_resistive")
    p_photonic = _power_from_bag(bag, "P_photonic", "p_photonic")

    if mode == "joule" and p_joule <= 0.0:
        current_a = as_float(conditions.get("current_A", config.get("current_A")), 0.0)
        voltage_v = as_float(conditions.get("voltage_V", config.get("voltage_V")), 0.0)
        v_th = as_float(config.get("V_th", conditions.get("V_th")), 1.54)
        if current_a > 0.0 and voltage_v > 0.0:
            p_joule = max(0.0, current_a * (voltage_v - v_th))

    if mode == "resistive" and p_resistive <= 0.0:
        i_h = as_float(
            conditions.get("heater_current_A", config.get("heater_current_A")), 0.0
        )
        r_h = as_float(
            conditions.get("heater_resistance_ohm", config.get("heater_resistance_ohm")),
            0.0,
        )
        if i_h > 0.0 and r_h > 0.0:
            p_resistive = (i_h**2) * r_h

    if mode == "photonic" and p_photonic <= 0.0:
        p_laser = as_float(
            conditions.get("laser_power_W", config.get("laser_power_W")), 0.0
        )
        if p_laser <= 0.0:
            p_laser = as_float(
                conditions.get("laser_power_mW", config.get("laser_power_mW")), 0.0
            ) * 1e-3
        eta = min(
            max(as_float(config.get("absorptance", conditions.get("absorptance")), 0.3), 0.0),
            1.0,
        )
        p_photonic = eta * max(p_laser, 0.0)

    report_all = truthy(conditions.get("report_all_heating_knobs"))
    return {
        "P_joule": max(0.0, p_joule) if (mode == "joule" or report_all) else 0.0,
        "P_resistive": max(0.0, p_resistive) if (mode == "resistive" or report_all) else 0.0,
        "P_photonic": max(0.0, p_photonic) if (mode == "photonic" or report_all) else 0.0,
    }


def active_power(powers: Mapping[str, float], mode: str) -> float:
    return float(powers.get(mode_to_source_term(mode), 0.0))


def phase_fraction_liquid_pd(
    temperature_k: float,
    conditions: Mapping[str, Any],
    config: Mapping[str, Any],
    *,
    mode: str,
    p_photonic_w: float,
) -> Tuple[float, str]:
    """Local Pd film fraction. Never invent melt from ambient T or Letts-class mW."""
    tm = float(lpg.HOST_ANCHORS["pd"]["melting_point_k"])
    supplied = conditions.get(
        "phase_fraction_liquid",
        conditions.get("host.phase_fraction_liquid", config.get("phase_fraction_liquid")),
    )
    if supplied is not None:
        try:
            f_l = float(supplied)
            if math.isfinite(f_l):
                return min(max(f_l, 0.0), 1.0), "engine_supplied"
        except (TypeError, ValueError):
            pass

    cite_gated_melt = truthy(
        conditions.get("cite_gated_melt", config.get("cite_gated_melt"))
    )
    if mode == "photonic":
        if p_photonic_w * 1e3 <= LETTS_CLASS_LASER_MW_CEILING and not cite_gated_melt:
            return 0.0, "photonic_letts_class_not_melt"

    if not cite_gated_melt and temperature_k < tm:
        return 0.0, "below_tm_solid"

    if cite_gated_melt and temperature_k >= tm:
        # model assumption: local-film floor 0.05 and overshoot×5 heuristic (not a cite)
        overshoot = (temperature_k - tm) / max(tm, 1.0)
        return min(1.0, max(0.05, overshoot * 5.0)), "cite_gated_local_film"

    if temperature_k >= tm and not cite_gated_melt:
        return 0.0, "tm_reached_without_cite_gated_melt_flag"

    return 0.0, "default_solid"


def phase_fraction_liquid_ni(
    temperature_k: float,
    conditions: Mapping[str, Any],
    config: Mapping[str, Any],
    *,
    mode: str,
    p_photonic_w: float,
) -> Tuple[float, str]:
    """Local Ni film fraction. Never invent melt from ambient T or mW laser."""
    tm = float(lpg.HOST_ANCHORS["ni"]["melting_point_k"])
    supplied = conditions.get(
        "phase_fraction_liquid",
        conditions.get("host.phase_fraction_liquid", config.get("phase_fraction_liquid")),
    )
    if supplied is not None:
        try:
            f_l = float(supplied)
            if math.isfinite(f_l):
                return min(max(f_l, 0.0), 1.0), "engine_supplied"
        except (TypeError, ValueError):
            pass

    cite_gated_melt = truthy(
        conditions.get("cite_gated_melt", config.get("cite_gated_melt"))
    )
    if mode == "photonic":
        # MS-LASER Ni melt needs cite-gated fluence; mW-class is not melt validation.
        if p_photonic_w * 1e3 <= LETTS_CLASS_LASER_MW_CEILING and not cite_gated_melt:
            return 0.0, "photonic_mw_class_not_ni_melt"

    if not cite_gated_melt and temperature_k < tm:
        return 0.0, "below_tm_solid"

    if cite_gated_melt and temperature_k >= tm:
        # model assumption: local-film floor 0.05 and overshoot×5 heuristic (not a cite)
        overshoot = (temperature_k - tm) / max(tm, 1.0)
        return min(1.0, max(0.05, overshoot * 5.0)), "cite_gated_local_film"

    if temperature_k >= tm and not cite_gated_melt:
        return 0.0, "tm_reached_without_cite_gated_melt_flag"

    return 0.0, "default_solid"


def richardson_j_a_cm2(
    temperature_k: float, *, work_function_eV: float, richardson_a: float
) -> float:
    """Richardson–Dushman J (A cm^-2) with host-keyed solid Wf / A."""
    if temperature_k <= 0.0:
        return 0.0
    exponent = -(work_function_eV * E_CHARGE) / (KB * temperature_k)
    if exponent < -700:
        return 0.0
    return richardson_a * (temperature_k**2) * math.exp(exponent)


def exploratory_enhancement(*, f_l: float, temperature_k: float, j_thermionic: float) -> float:
    # model assumption: melt_boost 0.5·f_L; thermionic log10×0.05 capped at 0.5;
    # arm when T≥1000 K and J>1e-6 A/cm² (not primary-cite calibrated).
    melt_boost = 1.0 + 0.5 * f_l
    thermionic_boost = 1.0
    if temperature_k >= 1000.0 and j_thermionic > 1e-6:
        thermionic_boost = 1.0 + min(
            0.5, math.log10(max(j_thermionic, 1e-30) + 1.0) * 0.05
        )
    return lpg.cap_enhancement(melt_boost * thermionic_boost)
