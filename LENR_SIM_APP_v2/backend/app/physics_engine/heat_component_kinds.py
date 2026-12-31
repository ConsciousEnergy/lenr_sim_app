"""Kind labels for theory-module watt outputs.

Pipeline watts are scenarios. They are not canonical nuclear heat (D16).
"""
from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional

WATT_COMPONENT_KINDS = {
    "miles_heat_helium": "seed_scale",
    "non_equilibrium_thermo": "default_input",
    "null_recombination": "null_control",
    "swartz_nanor": "response_curve",
    "kasagi_radiant": "response_curve",
    "piantelli_ni_h": "response_curve",
    "letts_laser": "response_curve",
    "hydroton": "model_estimate",
    "phonon_coupling_legacy": "model_estimate",
    "takahashi_tsc": "model_estimate",
    "bubble_mhd_confinement": "model_estimate",
}


def watt_component_kind(theory_id: str) -> str:
    return WATT_COMPONENT_KINDS.get(str(theory_id), "model_estimate")


def heat_components_from_contributions(contributions: Optional[Any]) -> List[Dict[str, Any]]:
    """Tag each nonzero module watt output. Zero-watt modules are omitted."""
    rows: List[Dict[str, Any]] = []
    for contrib in contributions or []:
        if isinstance(contrib, Mapping):
            theory_id = str(contrib.get("theory_id") or "")
            watts = contrib.get("energy_output_watts")
            applicable = contrib.get("is_applicable", True)
        else:
            theory_id = str(getattr(contrib, "theory_id", "") or "")
            watts = getattr(contrib, "energy_output_watts", 0.0)
            applicable = bool(getattr(contrib, "is_applicable", True))
        if not theory_id or not applicable:
            continue
        try:
            value = float(watts)
        except (TypeError, ValueError):
            continue
        if value == 0.0:
            continue
        rows.append(
            {
                "theory_id": theory_id,
                "kind": watt_component_kind(theory_id),
                "energy_output_watts": value,
                "canonical_nuclear_heat": False,
            }
        )
    return rows
