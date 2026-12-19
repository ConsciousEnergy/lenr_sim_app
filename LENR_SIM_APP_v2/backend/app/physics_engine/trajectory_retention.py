"""Event-preserving retention for the downsampled collapse trajectory.

Review 06 / Review 07 shared hydro honesty. A plain stride over the full solver
output dropped any extremum that fell between strides: at the default 1.5 bar
drive the engine peak wall speed is ~324 m/s while the strided grid topped out
near 81 m/s, and the last retained sample stopped short of the simulated end.

Events are located on the full output first and always kept; the stride only
fills the remaining sample budget. This module selects indices. It does not
alter the solution, the enhancement inputs, or the pressure choice.
"""

from __future__ import annotations

import math
from typing import Any, Dict, Iterable, List, Optional

import numpy as np

RETENTION_SCHEMA = "lenr-trajectory-retention-v1"

# Order is the tie-break when one sample is several events at once.
EVENT_NAMES = (
    "start",
    "end",
    "min_radius",
    "max_radius",
    "max_outward_speed",
    "max_inward_speed",
)


def _finite_argext(values: Optional[np.ndarray], n: int, *, use_max: bool) -> Optional[int]:
    if values is None or values.size < n:
        return None
    window = values[:n]
    finite = np.isfinite(window)
    if not np.any(finite):
        return None
    masked = np.where(finite, window, -np.inf if use_max else np.inf)
    return int(np.argmax(masked) if use_max else np.argmin(masked))


def locate_full_output_events(
    radius: np.ndarray,
    wall_velocity: Optional[np.ndarray],
    n: int,
) -> Dict[str, Optional[int]]:
    """Full-output index of each retained event; ``None`` when undefined."""
    if n < 1:
        return {name: None for name in EVENT_NAMES}
    return {
        "start": 0,
        "end": n - 1,
        "min_radius": _finite_argext(radius, n, use_max=False),
        "max_radius": _finite_argext(radius, n, use_max=True),
        # Signed extrema: max_outward is the largest positive U, max_inward the
        # most negative U. max |U| is always one of the two.
        "max_outward_speed": _finite_argext(wall_velocity, n, use_max=True),
        "max_inward_speed": _finite_argext(wall_velocity, n, use_max=False),
    }


def select_retained_indices(
    *,
    radius: np.ndarray,
    wall_velocity: Optional[np.ndarray],
    n: int,
    max_points: int,
    fitted_indices: Iterable[int] = (),
) -> Dict[str, Any]:
    """Pick full-output indices: events and fitted vertices first, then a stride.

    Events always survive, so the result can exceed ``max_points`` only when
    ``max_points`` is smaller than the event count itself.

    Returns:
        Dict with sorted ``indices``, the fill ``step``, full-output ``events``,
        and the in-range ``fitted_indices``.
    """
    if n < 1:
        return {
            "indices": [],
            "step": 1,
            "events": locate_full_output_events(radius, wall_velocity, 0),
            "fitted_indices": [],
        }

    events = locate_full_output_events(radius, wall_velocity, n)
    fitted = sorted({int(i) for i in fitted_indices if 0 <= int(i) < n})
    mandatory = {i for i in events.values() if i is not None} | set(fitted)

    budget = max(1, int(max_points))
    if n <= budget:
        return {"indices": list(range(n)), "step": 1, "events": events, "fitted_indices": fitted}

    fill_budget = max(1, budget - len(mandatory))
    step = max(1, int(math.ceil(n / fill_budget)))
    indices = sorted(set(range(0, n, step)) | mandatory)
    return {"indices": indices, "step": step, "events": events, "fitted_indices": fitted}


def build_retention_report(
    *,
    selection: Dict[str, Any],
    n_full: int,
    max_points: int,
) -> Dict[str, Any]:
    """Map full-output events onto the retained grid for the trajectory block."""
    indices: List[int] = selection["indices"]
    position = {full: kept for kept, full in enumerate(indices)}
    events_retained = {
        name: (position.get(full) if full is not None else None)
        for name, full in selection["events"].items()
    }
    return {
        "schema": RETENTION_SCHEMA,
        "policy": (
            "Endpoints, minimum and maximum radius, signed wall-speed extrema, "
            "and fitted vertices are located on the full solver output and kept "
            "before a uniform stride fills the remaining sample budget."
        ),
        "full_output_sample_count": int(n_full),
        "max_points": int(max_points),
        "event_sample_index": events_retained,
        "event_full_output_index": dict(selection["events"]),
        "fitted_vertex_note": (
            "A fitted vertex is a parabolic sub-grid extremum spliced into the "
            "solver output; its wall velocity of 0 is an assumption at the "
            "extremum, not a solver sample."
        ),
    }
