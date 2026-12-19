"""Cluster-potential listing: Vs1 mesh and the printed expectation potential.

This is the NHFE cluster-potential program, not the Langevin trajectory.
The Langevin port is out of scope for this benchmark.
"""
from __future__ import annotations

from typing import Dict

from .constants import CORRECTED, LISTING_FAITHFUL, honesty_tags
from .potentials import vs1


def cluster_expectation(
    radius_pm: float,
    mass: float,
    charge: float,
    *,
    mode: str,
    ek_kev_pm: float,
    n_faces: float,
    bias: float,
) -> Dict[str, object]:
    row = vs1(radius_pm, mass, charge, mode=mode, program="cluster", units="kev_pm")
    vexpect = -bias * ek_kev_pm / radius_pm + n_faces * row["vs1"]
    return {
        **honesty_tags(mode),
        "radius_pm": radius_pm,
        "vs1_kev": row["vs1"],
        "vexpect_kev": vexpect,
        "ek_kev_pm": ek_kev_pm,
        "n_faces": n_faces,
        "bias": bias,
    }


def cluster_potential_both_modes() -> Dict[str, object]:
    """Printed 4D/TSC new-rule example: EK 11.85, FNf 4, BA 0.85, ms=Z=1."""
    kwargs = dict(ek_kev_pm=11.85, n_faces=4.0, bias=0.85)
    return {
        "listing_defaults_not_used": {
            "ek": 6.13,
            "n_faces": 4,
            "bias": 0.70,
            "note": "Listing defaults differ from the printed 4D/TSC new example.",
        },
        "listing_faithful": cluster_expectation(1.0, 1.0, 1.0, mode=LISTING_FAITHFUL, **kwargs),
        "corrected": cluster_expectation(1.0, 1.0, 1.0, mode=CORRECTED, **kwargs),
    }
