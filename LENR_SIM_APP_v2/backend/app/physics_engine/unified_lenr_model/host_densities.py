"""Host-site, electron and interstitial number densities (Review 03 P0-03).

Four densities answer different questions and are never derived from one another:

- ``host_site_density_m3``: host formula units per m³ (the denominator of the
  loading ratio x = n_H / n_host). Taken from the material's own crystal
  structure (formula units per conventional cell / cell volume) and
  cross-checked against the bulk value ρ·N_A/M. There is no fcc default: a
  material without a known structure falls back to ρ·N_A/M, else ``None``.
- ``mobile_electron_density_m3``: the host entry's ``electron_density`` input
  (screening lengths, electron-capture bookkeeping). A model input; changing it
  never changes the host count.
- ``total_electron_density_m3``: all electrons of the neutral loaded solid,
  electrons_per_formula_unit · n_host + Z_reactant · n_interstitial.
- ``occupied_interstitial_density_m3``: x · f_active · n_host.

Sample corrections (identity by default, so the ideal crystal is the baseline):

- ``lattice_expansion_ratio`` a_loaded/a: isotropic linear expansion of the
  host cell on loading; n_host scales by its inverse cube. Example only, not a
  default: β-phase PdH_x has a ≈ 4.02–4.03 Å against 3.89 Å for α-Pd
  (ratio ≈ 1.035, n_host × ≈ 0.90).
- ``porosity`` φ: void volume fraction of the sample; per-sample-volume
  densities scale by (1 − φ).
- ``active_fraction`` f_active: fraction of host sites in the loaded region,
  with ``loading_ratio`` read as the local x in that region. When the loading
  ratio is a sample average (resistance or weight gain), keep f_active = 1 so
  the dilution is not counted twice.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, Any, Dict, Optional

from scipy import constants as const

if TYPE_CHECKING:
    from .config import MaterialProperties

# Above this |n_crystal / n_bulk − 1| the material entry is flagged inconsistent.
SITE_DENSITY_CROSS_CHECK_REL_TOL = 0.02

SITE_SOURCE_CRYSTAL = "crystal_structure"
SITE_SOURCE_BULK = "bulk_density_rho_NA_over_M"
SITE_SOURCE_UNKNOWN = "unknown"

CROSS_CHECK_CONSISTENT = "consistent"
CROSS_CHECK_INCONSISTENT = "inconsistent"
CROSS_CHECK_NOT_CHECKABLE = "not_checkable"


@dataclass(frozen=True)
class CrystalStructure:
    key: str
    cell: str  # "cubic" or "hexagonal"
    formula_units_per_cell: int
    description: str


CRYSTAL_STRUCTURES: Dict[str, CrystalStructure] = {
    s.key: s
    for s in (
        CrystalStructure("fcc", "cubic", 4, "face-centred cubic (A1)"),
        CrystalStructure("bcc", "cubic", 2, "body-centred cubic (A2)"),
        CrystalStructure("hcp", "hexagonal", 2, "hexagonal close-packed (A3)"),
        CrystalStructure("graphite_2h", "hexagonal", 4, "AB-stacked hexagonal graphite"),
        CrystalStructure("zincblende", "cubic", 4, "zincblende (B3); formula units, 2 atoms each"),
    )
}


def cell_volume_m3(structure: CrystalStructure, a_m: float, c_m: Optional[float]) -> float:
    if structure.cell == "cubic":
        return a_m**3
    if c_m is None or c_m <= 0.0:
        raise ValueError(f"{structure.key} cell needs a positive lattice constant c")
    return math.sqrt(3.0) / 2.0 * a_m**2 * c_m


def crystal_site_density_m3(
    structure_key: Optional[str], a_m: float, c_m: Optional[float] = None
) -> Optional[float]:
    """Formula units per m³ for the named structure, or ``None`` if not tabulated."""
    structure = CRYSTAL_STRUCTURES.get(structure_key or "")
    if structure is None or not (a_m > 0.0):
        return None
    return structure.formula_units_per_cell / cell_volume_m3(structure, a_m, c_m)


def bulk_site_density_m3(
    mass_density_kg_m3: Optional[float], molar_mass_g_mol: float
) -> Optional[float]:
    """ρ·N_A/M (formula units per m³), or ``None`` without a mass density."""
    if not mass_density_kg_m3 or mass_density_kg_m3 <= 0.0 or molar_mass_g_mol <= 0.0:
        return None
    return mass_density_kg_m3 * const.N_A / (molar_mass_g_mol * 1e-3)


def _cross_check(n_crystal: Optional[float], n_bulk: Optional[float]) -> tuple:
    if n_crystal is None or n_bulk is None:
        return CROSS_CHECK_NOT_CHECKABLE, None
    rel = abs(n_crystal / n_bulk - 1.0)
    status = CROSS_CHECK_CONSISTENT if rel <= SITE_DENSITY_CROSS_CHECK_REL_TOL else CROSS_CHECK_INCONSISTENT
    return status, rel


def _validate_sample(lattice_expansion_ratio: float, porosity: float, active_fraction: float) -> None:
    if not (math.isfinite(lattice_expansion_ratio) and lattice_expansion_ratio > 0.0):
        raise ValueError("lattice_expansion_ratio must be finite and > 0")
    if not (math.isfinite(porosity) and 0.0 <= porosity < 1.0):
        raise ValueError("porosity must satisfy 0 <= porosity < 1")
    if not (math.isfinite(active_fraction) and 0.0 <= active_fraction <= 1.0):
        raise ValueError("active_fraction must satisfy 0 <= active_fraction <= 1")


@dataclass(frozen=True)
class HostDensities:
    host_site_density_m3: Optional[float]
    mobile_electron_density_m3: float
    total_electron_density_m3: Optional[float]
    occupied_interstitial_density_m3: Optional[float]
    crystal_structure: Optional[str]
    crystal_site_density_m3: Optional[float]
    bulk_site_density_m3: Optional[float]
    site_density_source: str
    site_density_cross_check: str
    site_density_cross_check_rel_diff: Optional[float]
    loading_ratio: float
    lattice_expansion_ratio: float
    porosity: float
    active_fraction: float

    def as_dict(self) -> Dict[str, Any]:
        return asdict(self)


def compute_host_densities(
    host: "MaterialProperties",
    *,
    loading_ratio: float,
    reactant_z: int = 1,
    lattice_expansion_ratio: float = 1.0,
    porosity: float = 0.0,
    active_fraction: float = 1.0,
) -> HostDensities:
    """Separate host-site, mobile/total electron and interstitial densities (RORO)."""
    _validate_sample(lattice_expansion_ratio, porosity, active_fraction)
    n_crystal = crystal_site_density_m3(
        host.crystal_structure, host.lattice_constant, host.lattice_constant_c
    )
    n_bulk = bulk_site_density_m3(host.mass_density_kg_m3, host.atomic_mass)
    cross_check, rel_diff = _cross_check(n_crystal, n_bulk)

    if n_crystal is not None:
        n_ideal, source = n_crystal, SITE_SOURCE_CRYSTAL
    elif n_bulk is not None:
        n_ideal, source = n_bulk, SITE_SOURCE_BULK
    else:
        n_ideal, source = None, SITE_SOURCE_UNKNOWN

    n_host = n_interstitial = n_total = None
    if n_ideal is not None:
        n_host = n_ideal * (1.0 - porosity) / lattice_expansion_ratio**3
        n_interstitial = float(loading_ratio) * active_fraction * n_host
        electrons_per_fu = host.electrons_per_formula_unit or float(host.atomic_number)
        n_total = electrons_per_fu * n_host + reactant_z * n_interstitial

    return HostDensities(
        host_site_density_m3=n_host,
        mobile_electron_density_m3=float(host.electron_density),
        total_electron_density_m3=n_total,
        occupied_interstitial_density_m3=n_interstitial,
        crystal_structure=host.crystal_structure,
        crystal_site_density_m3=n_crystal,
        bulk_site_density_m3=n_bulk,
        site_density_source=source,
        site_density_cross_check=cross_check,
        site_density_cross_check_rel_diff=rel_diff,
        loading_ratio=float(loading_ratio),
        lattice_expansion_ratio=float(lattice_expansion_ratio),
        porosity=float(porosity),
        active_fraction=float(active_fraction),
    )


__all__ = [
    "CRYSTAL_STRUCTURES",
    "CrystalStructure",
    "HostDensities",
    "SITE_DENSITY_CROSS_CHECK_REL_TOL",
    "bulk_site_density_m3",
    "cell_volume_m3",
    "compute_host_densities",
    "crystal_site_density_m3",
]
