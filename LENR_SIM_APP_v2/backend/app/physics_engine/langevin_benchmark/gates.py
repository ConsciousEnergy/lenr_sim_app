"""Step-halving, alternate integrator, and sensitivity table."""
from __future__ import annotations

from typing import Dict, List, Optional

from .alternate import integrate_dop853
from .constants import (
    LISTING_BA_RECOMMENDED,
    LISTING_EK_4D,
    LISTING_FMREV_DEUTERON,
    TIME_TOLERANCE,
    honesty_tags,
)
from .fixtures import FACE_NEW, FACE_OLD, face_case, relative_error


def cross_20_fm(result: Dict[str, object]) -> Optional[float]:
    cross = result["first_cross"]
    assert isinstance(cross, dict)
    value = cross["to_20_fm_fs"]
    return None if value is None else float(value)


def numerical_gates(mode: str, bias: float, tdt: float) -> Dict[str, object]:
    base = face_case(FACE_OLD, bias, tdt, mode)
    half = face_case(FACE_OLD, bias, tdt / 2.0, mode)
    t_base = cross_20_fm(base)
    t_half = cross_20_fm(half)
    half_rel = None if t_base is None or t_half is None else relative_error(t_half, t_base)
    alt = integrate_dop853(
        mode=mode,
        bias=bias,
        mass=2.0,
        charge=2.0,
        ek_kev_pm=LISTING_EK_4D,
        n_faces=6.0,
        n_edges=6.0,
        fmrev=LISTING_FMREV_DEUTERON,
        r0_pm=74.0 - 1.0 * tdt,
        v0_pm_per_fs=1.0,
        t_limit_fs=8.0,
    )
    printed_clock = None if alt["to_20_fm_fs"] is None else float(alt["to_20_fm_fs"]) + tdt
    alt["printed_clock_to_20_fm_fs"] = printed_clock
    alt["initial_state"] = "listing_first_row"
    alt_rel = None
    if t_base is not None and printed_clock is not None:
        alt_rel = relative_error(printed_clock, t_base)
    return {
        **honesty_tags(mode),
        "step_halving": {
            "tdt_fs": tdt,
            "half_tdt_fs": tdt / 2.0,
            "to_20_fm_fs": t_base,
            "half_to_20_fm_fs": t_half,
            "relative_change": half_rel,
            "within_time_tolerance": half_rel is not None and half_rel <= TIME_TOLERANCE,
        },
        "alternate_integrator": {
            **alt,
            "verlet_to_20_fm_fs": t_base,
            "relative_difference": alt_rel,
            "within_time_tolerance": alt_rel is not None and alt_rel <= TIME_TOLERANCE,
        },
    }


def sensitivity_table(mode: str, tdt: float) -> List[Dict[str, object]]:
    rows: List[Dict[str, object]] = []
    for bias in (0.846, 0.873, LISTING_BA_RECOMMENDED):
        for face in (FACE_OLD, FACE_NEW):
            for r0 in (74.0, 138.0):
                for v0 in (0.5, 1.0, 2.0):
                    result = face_case(face, bias, tdt, mode, r0_pm=r0, v0_pm_per_fs=v0)
                    rows.append({
                        "force_mode": mode,
                        "face_rule": face["name"],
                        "bias": bias,
                        "r0_pm": r0,
                        "v0_pm_per_fs": v0,
                        "tdt_fs": tdt,
                        "to_20_fm_fs": cross_20_fm(result),
                        "status": result["status"],
                    })
    for tdt_row in (0.05, 0.1, 0.2):
        for face in (FACE_OLD, FACE_NEW):
            result = face_case(face, 0.846, tdt_row, mode)
            rows.append({
                "force_mode": mode,
                "face_rule": face["name"],
                "bias": 0.846,
                "r0_pm": 74.0,
                "v0_pm_per_fs": 1.0,
                "tdt_fs": tdt_row,
                "to_20_fm_fs": cross_20_fm(result),
                "status": result["status"],
                "row_kind": "tdt_sensitivity",
            })
    return rows
