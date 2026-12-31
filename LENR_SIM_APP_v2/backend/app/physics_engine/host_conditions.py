"""Host-table helpers for Theory Testbed conditions.

Electron densities come from the live bubble-lattice host table, which already
matches ``core_constants.MATERIALS`` for Pd (6.8e28) and Ni (9.1e28). Handbook
consistency is not a LENR claim.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

# Pd conduction-electron density already used as the Testbed default.
PD_ELECTRON_DENSITY_M3: float = 6.8e28


def electron_density_for_host(host_material: Optional[str]) -> float:
    """Return the stored host electron density, or the Pd default when omitted."""
    if not host_material:
        return PD_ELECTRON_DENSITY_M3
    from app.physics_engine.unified_lenr_model.host_support import host_is_supported

    if not host_is_supported(host_material):
        raise ValueError(
            f"Host {host_material!r} has no supported electron-density mapping."
        )
    from app.physics_engine.bubble_lattice_interaction import LatticeParameters

    return float(LatticeParameters.for_material(host_material).electron_density)


def apply_host_electron_density(conditions: Dict[str, Any]) -> Dict[str, Any]:
    """Fill host electron density when the caller left the Pd default.

    An explicit non-Pd density is kept. Unknown hosts are not filled from the
    palladium lattice table.
    """
    host = conditions.get("host_material")
    if not host:
        return conditions
    from app.physics_engine.unified_lenr_model.host_support import host_is_supported

    if not host_is_supported(str(host)):
        return conditions
    current = conditions.get("electron_density", PD_ELECTRON_DENSITY_M3)
    try:
        current_n = float(current)
    except (TypeError, ValueError):
        current_n = PD_ELECTRON_DENSITY_M3
    if abs(current_n - PD_ELECTRON_DENSITY_M3) > 1.0:
        return conditions
    conditions["electron_density"] = electron_density_for_host(str(host))
    return conditions
