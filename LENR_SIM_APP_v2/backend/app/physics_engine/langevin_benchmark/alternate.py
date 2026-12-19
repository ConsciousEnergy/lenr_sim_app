"""Alternate integrator: solve_ivp DOP853 with a terminal floor event.

The continuous equation has no step schedule. Agreement with the scheduled
Verlet run is a numerical gate, not a paper target.
"""
from __future__ import annotations

from typing import Dict

import numpy as np
from scipy.integrate import solve_ivp

from .constants import LISTING_STOP_PM, MODES
from .force import acceleration


def integrate_dop853(
    *,
    mode: str,
    bias: float,
    mass: float,
    charge: float,
    ek_kev_pm: float,
    n_faces: float,
    n_edges: float,
    fmrev: float,
    r0_pm: float,
    v0_pm_per_fs: float,
    t_limit_fs: float,
    stop_pm: float = LISTING_STOP_PM,
) -> Dict[str, object]:
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")

    def rhs(_time: float, state: np.ndarray) -> list:
        radius = float(state[0])
        if radius <= stop_pm:
            radius = stop_pm
        force = acceleration(
            radius,
            mass=mass,
            charge=charge,
            bias=bias,
            ek_kev_pm=ek_kev_pm,
            n_faces=n_faces,
            n_edges=n_edges,
            fmrev=fmrev,
            mode=mode,
        )["g"]
        # state = [Rdd, V_inward]; dRdd/dt = -V_inward
        return [-float(state[1]), force]

    def hit_floor(_time: float, state: np.ndarray) -> float:
        return float(state[0]) - stop_pm

    hit_floor.terminal = True
    hit_floor.direction = -1.0

    def hit_20fm(_time: float, state: np.ndarray) -> float:
        return float(state[0]) - 0.020

    hit_20fm.terminal = False
    hit_20fm.direction = -1.0

    solution = solve_ivp(
        rhs,
        (0.0, float(t_limit_fs)),
        [float(r0_pm), float(v0_pm_per_fs)],
        method="DOP853",
        events=(hit_floor, hit_20fm),
        rtol=1.0e-6,
        atol=1.0e-8,
        dense_output=False,
    )
    t20 = None
    if solution.t_events[1].size:
        t20 = float(solution.t_events[1][0])
    t_stop = None
    if solution.t_events[0].size:
        t_stop = float(solution.t_events[0][0])
    return {
        "integrator": "solve_ivp_DOP853",
        "success": bool(solution.success),
        "status": int(solution.status),
        "message": str(solution.message),
        "to_20_fm_fs": t20,
        "to_stop_fs": t_stop,
        "n_rhs": int(solution.nfev),
        "force_mode": mode,
        "step_schedule": "none_continuous",
    }
