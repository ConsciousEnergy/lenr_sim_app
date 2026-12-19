"""Named paper fixtures and the z=1.41 shared-force rows.

Printed z=1.41 tokens are the 2020-04-08 console columns. Those rows lie above
49 pm, so they test the shared force, the ms update, and the integrator. They
are not a DDL2 reproduction. The printed Vs column matches DDL2 line 365,
which omits the JCF14 constant term.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from .constants import (
    LENGTH_TOLERANCE,
    LISTING_EK_3D,
    LISTING_EK_4D,
    LISTING_FMREV_DEUTERON,
    LISTING_FMREV_PROTON,
    LISTING_R0_PM,
    TIME_TOLERANCE,
    Z141_ROW_TOLERANCE,
)
from .integrate import integrate_verlet

FACE_OLD = {"name": "old_face_rule", "mass": 2.0, "charge": 2.0, "n_faces": 6.0, "n_edges": 6.0}
FACE_NEW = {"name": "new_face_rule", "mass": 1.0, "charge": 1.0, "n_faces": 4.0, "n_edges": 6.0}

# Image read of 4HTSCLangevinDDL2z141.pdf page 8. Three significant figures.
Z141_PRINTED_ROWS: Tuple[Tuple[float, ...], ...] = (
    (0.08, 73.9, 1.00, 5.24e-6, -1.08e-2, 34.5, 30.6, 59.9),
    (0.16, 73.7, 5.80, 1.76e-4, -1.25e-2, 34.7, 60.5, 90.0),
    (0.24, 72.9, 13.1, 8.94e-4, -1.26e-2, 35.5, 61.5, 91.7),
    (0.32, 71.6, 20.5, 2.21e-3, -1.29e-2, 36.8, 63.4, 94.7),
    (0.40, 69.6, 28.3, 4.19e-3, -1.33e-2, 38.9, 66.4, 99.4),
    (0.48, 67.0, 36.5, 6.98e-3, -1.38e-2, 41.9, 70.6, 106.0),
    (0.56, 63.8, 45.4, 1.08e-2, -1.46e-2, 46.3, 76.6, 116.0),
    (0.64, 59.8, 55.2, 1.59e-2, -1.56e-2, 52.7, 85.2, 130.0),
    (0.72, 55.0, 66.3, 2.30e-2, -1.71e-2, 62.4, 97.8, 151.0),
    (0.80, 49.2, 79.4, 3.31e-2, -1.92e-2, 78.0, 117.0, 184.0),
)
Z141_COLUMNS = ("t_fs", "rdd_pm", "v_pm_per_fs", "ed_kev", "vs_kev", "fcond", "balance", "g")


def relative_error(computed: float, paper: float) -> float:
    if paper == 0.0:
        return abs(computed - paper)
    return abs(computed - paper) / abs(paper)


def within_time(computed: Optional[float], paper: float) -> bool:
    if computed is None:
        return False
    return relative_error(computed, paper) <= TIME_TOLERANCE


def within_length(computed: Optional[float], paper: float) -> bool:
    if computed is None:
        return False
    return relative_error(computed, paper) <= LENGTH_TOLERANCE


def face_case(face: Dict[str, object], bias: float, tdt_fs: float, mode: str, **overrides: object) -> Dict[str, object]:
    params = {
        "mode": mode,
        "bias": bias,
        "mass": face["mass"],
        "charge": face["charge"],
        "tdt_fs": tdt_fs,
        "ek_kev_pm": LISTING_EK_4D,
        "n_faces": face["n_faces"],
        "n_edges": face["n_edges"],
        "fmrev": LISTING_FMREV_DEUTERON,
        "r0_pm": LISTING_R0_PM,
        "include_vh": True,
    }
    params.update(overrides)
    return integrate_verlet(**params)  # type: ignore[arg-type]


def oscillation_midpoint(rows: List[Dict[str, float]], t_min_fs: float) -> Optional[float]:
    """Midpoint of the last late-window extrema, not the sample min/max."""
    late = [row["rdd_pm"] for row in rows if row["t_fs"] >= t_min_fs]
    if len(late) < 5:
        return None
    extrema = []
    direction = 0
    prev = late[0]
    for value in late[1:]:
        if value < prev:
            if direction > 0:
                extrema.append(prev)
            direction = -1
        elif value > prev:
            if direction < 0:
                extrema.append(prev)
            direction = 1
        prev = value
    window = extrema[-20:] if len(extrema) >= 2 else late
    return 0.5 * (min(window) + max(window))


def three_d_plus(mode: str, bias: float, tdt_fs: float, t_limit_fs: float = 400.0) -> Dict[str, object]:
    result = integrate_verlet(
        mode=mode,
        bias=bias,
        mass=1.0,
        charge=1.0,
        tdt_fs=tdt_fs,
        ek_kev_pm=LISTING_EK_3D,
        n_faces=4.0,
        n_edges=3.0,
        fmrev=LISTING_FMREV_DEUTERON,
        r0_pm=138.0,
        t_limit_fs=t_limit_fs,
        record_rows=True,
    )
    rows = result["rows"]
    assert isinstance(rows, list)
    result["late_midpoint_pm"] = oscillation_midpoint(rows, t_limit_fs * 0.7)
    result["window_fs"] = t_limit_fs
    result["geometry_source"] = "JCF14 Table-1 3D+: k=3.65, Ne=3, Nf=4; R0=138 pm from the figure text"
    return result


def muonic_dd(mode: str, bias: float, tdt_fs: float, r0_pm: float = 74.0, mass: float = 50.0, charge: float = 2.0) -> Dict[str, object]:
    result = integrate_verlet(
        mode=mode,
        bias=bias,
        mass=mass,
        charge=charge,
        tdt_fs=tdt_fs,
        ek_kev_pm=0.0,
        n_faces=1.0,
        n_edges=1.0,
        fmrev=LISTING_FMREV_DEUTERON,
        r0_pm=r0_pm,
        t_limit_fs=12.0,
        record_rows=True,
    )
    rows = result["rows"]
    assert isinstance(rows, list)
    result["late_midpoint_pm"] = oscillation_midpoint(rows, 8.3)
    result["geometry_assumption"] = (
        "JCF14 Table-1 does not list a muonic row. k=0, Ne=1, Nf=1 are the "
        "printed 2D+ values, used here as a labelled assumption."
    )
    return result


def z141_shared_force_rows(mode: str) -> Dict[str, object]:
    result = integrate_verlet(
        mode=mode,
        bias=0.85,
        mass=1.0,
        charge=1.41,
        tdt_fs=0.08,
        ek_kev_pm=LISTING_EK_4D,
        n_faces=6.0,
        n_edges=6.0,
        fmrev=LISTING_FMREV_PROTON,
        r0_pm=74.0,
        include_vh=False,
        ms_update=True,
        record_rows=True,
        max_rows=10,
    )
    rows = result["rows"]
    assert isinstance(rows, list)
    comparisons = []
    worst = 0.0
    worst_where = None
    for printed, row in zip(Z141_PRINTED_ROWS, rows):
        item = {"printed": dict(zip(Z141_COLUMNS, printed)), "computed": {key: row[key] for key in Z141_COLUMNS}}
        rels = {}
        for key, paper in zip(Z141_COLUMNS, printed):
            rel = relative_error(float(row[key]), float(paper))
            rels[key] = rel
            if rel > worst:
                worst = rel
                worst_where = {"column": key, "t_fs": row["t_fs"], "computed": row[key], "printed": paper}
        item["relative_error"] = rels
        comparisons.append(item)
    result["comparisons"] = comparisons
    result["max_relative_error"] = worst
    result["worst"] = worst_where
    result["within_plan_0p3pct"] = worst <= Z141_ROW_TOLERANCE
    result["within_length_tolerance"] = all(
        relative_error(float(row["rdd_pm"]), printed[1]) <= LENGTH_TOLERANCE
        for printed, row in zip(Z141_PRINTED_ROWS, rows)
    )
    result["ddl2_reproduction"] = False
    result["note"] = (
        "Shared-force fixture only. ms = min(138/R, 1000) after each step, from "
        "DDL2 lines 610 and 624. Vs uses DDL2 line 365 with the constant term "
        "omitted. FDDL2, the 5.64 fm cap, the 2.4 fm floor, and the velocity "
        "clamp are not applied."
    )
    return result
