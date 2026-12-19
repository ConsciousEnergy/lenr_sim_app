"""Velocity-Verlet port of the JCF14 base loop.

Execution follows BASIC line-number order. Line 315 is numbered before line
320, so the 1 fm floor on RDD(I) is overwritten when line 320 recomputes
RDD(I) = R0 - R(I). The 2000-step DIM is a PC-memory cap and is not a stop.
A step budget is only a runaway guard.
"""
from __future__ import annotations

import math
from typing import Dict, List, Optional

from .constants import (
    DEFAULT_TDT_FS,
    LISTING_FMREV_DEUTERON,
    LISTING_R0_PM,
    LISTING_STOP_PM,
    LISTING_V0_PM_PER_FS,
    MODES,
)
from .force import acceleration, vs1_parts

STEP_BUDGET = 2_000_000


def schedule_dt(radius_pm: float, tdt_fs: float) -> float:
    dt = float(tdt_fs)
    if radius_pm <= 20.0:
        dt = 0.1 * tdt_fs
    if radius_pm <= 5.0:
        dt = 0.01 * tdt_fs
    if radius_pm <= 1.0:
        dt = 0.001 * tdt_fs
    if radius_pm <= 0.5:
        dt = 0.0001 * tdt_fs
    if radius_pm <= 0.05:
        dt = 0.00001 * tdt_fs
    return dt


def _row(
    time_fs: float,
    radius_pm: float,
    velocity: float,
    mass: float,
    charge: float,
    bias: float,
    ek: float,
    n_faces: float,
    n_edges: float,
    fmrev: float,
    mode: str,
    include_vh: bool,
    dt: float,
) -> Dict[str, float]:
    force = acceleration(
        radius_pm,
        mass=mass,
        charge=charge,
        bias=bias,
        ek_kev_pm=ek,
        n_faces=n_faces,
        n_edges=n_edges,
        fmrev=fmrev,
        mode=mode,
    )
    vs = vs1_parts(radius_pm, mass, charge, include_vh=include_vh)["vs1"]
    return {
        "t_fs": time_fs,
        "rdd_pm": radius_pm,
        "v_pm_per_fs": velocity,
        "ed_kev": (0.5 / fmrev) * velocity * velocity,
        "vs_kev": vs,
        "fcond": force["fcond"],
        "balance": force["balance"],
        "g": force["g"],
        "mass": mass,
        "dt_fs": dt,
    }


def integrate_verlet(
    *,
    mode: str,
    bias: float,
    mass: float,
    charge: float,
    tdt_fs: float = DEFAULT_TDT_FS,
    ek_kev_pm: float,
    n_faces: float,
    n_edges: float,
    fmrev: float = LISTING_FMREV_DEUTERON,
    r0_pm: float = LISTING_R0_PM,
    v0_pm_per_fs: float = LISTING_V0_PM_PER_FS,
    stop_pm: float = LISTING_STOP_PM,
    include_vh: bool = True,
    ms_update: bool = False,
    t_limit_fs: Optional[float] = None,
    record_rows: bool = False,
    max_rows: Optional[int] = None,
    step_budget: int = STEP_BUDGET,
) -> Dict[str, object]:
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    if tdt_fs <= 0.0 or not math.isfinite(tdt_fs):
        raise ValueError("tdt_fs must be positive and finite")
    # Lines 210-218: V(1)=V0, R(1)=V(1)*TDT. Print line 920 sets T(1)=TDT.
    inward = float(v0_pm_per_fs) * float(tdt_fs)
    velocity = float(v0_pm_per_fs)
    mass_now = float(mass)
    time_fs = float(tdt_fs)
    rows: List[Dict[str, float]] = []
    first_cross: Dict[str, Optional[float]] = {"to_20_fm_fs": None, "to_stop_fs": None}
    min_radius = float(r0_pm)
    status = "step_budget_exhausted"
    steps = 0
    last: Optional[Dict[str, float]] = None

    for _ in range(int(step_budget)):
        steps += 1
        # Line-number order: 315 then 320. 320 overwrites the floor.
        radius = float(r0_pm) - inward
        if radius <= 0.0 or not math.isfinite(radius):
            # The listing can jump from just above the floor to a nonpositive
            # radius in one scheduled step. Record that jump; do not invent a stop.
            status = "jumped_through_floor"
            break
        dt = schedule_dt(radius, tdt_fs)
        row = _row(
            time_fs, radius, velocity, mass_now, charge, bias, ek_kev_pm,
            n_faces, n_edges, fmrev, mode, include_vh, dt,
        )
        last = row
        min_radius = min(min_radius, radius)
        if record_rows and (max_rows is None or len(rows) < max_rows):
            rows.append(row)
        if first_cross["to_20_fm_fs"] is None and radius <= 0.020:
            first_cross["to_20_fm_fs"] = time_fs
        if radius <= stop_pm:
            first_cross["to_stop_fs"] = time_fs
            status = "stopped_at_floor"
            break
        if t_limit_fs is not None and time_fs >= t_limit_fs:
            status = "time_limit"
            break
        if max_rows is not None and record_rows and len(rows) >= max_rows:
            status = "row_limit"
            break

        force = row["g"]
        inward_next = inward + velocity * dt + 0.5 * force * dt * dt
        radius_next = float(r0_pm) - inward_next
        # Line 513 floors the radius used for the second force only.
        radius_force = stop_pm if radius_next <= stop_pm else radius_next
        if radius_force <= 0.0 or not math.isfinite(radius_force):
            status = "nonpositive_radius"
            break
        force_next = acceleration(
            radius_force,
            mass=mass_now,
            charge=charge,
            bias=bias,
            ek_kev_pm=ek_kev_pm,
            n_faces=n_faces,
            n_edges=n_edges,
            fmrev=fmrev,
            mode=mode,
        )["g"]
        velocity = velocity + 0.5 * dt * (force_next + force)
        inward = inward_next
        # DDL2 lines 610 and 624, used only by the shared-force fixture.
        if ms_update and ek_kev_pm > 3.0:
            mass_now = min(138.0 / radius, 1000.0)
        time_fs = time_fs + dt

    return {
        "status": status,
        "steps": steps,
        "array_cap_applied": False,
        "first_cross": first_cross,
        "min_radius_pm": min_radius,
        "last": last,
        "rows": rows,
        "force_mode": mode,
    }
