"""Output-density changes must not move resolved events or validity."""

import pytest

from app.physics_engine.bubble_lattice_interaction import (
    BubbleLatticeInteraction,
    BubbleParameters,
    LatticeParameters,
)
from app.physics_engine.collapse_extrema_readout import resolve_model_extrema
from app.physics_engine.rp_km_comparison import KM_AUTO_MACH_THRESHOLD

pytestmark = pytest.mark.physics

DENSITIES = (999, 1000, 1001)


def _resolved(mode: str, driving_pressure: float, points: int) -> dict:
    model = BubbleLatticeInteraction(
        BubbleParameters(
            ambient_temperature=300.0,
            driving_pressure=driving_pressure,
            bubble_dynamics_mode=mode,
        ),
        LatticeParameters.for_material("palladium"),
    )
    collapse = model.simulate_collapse(num_cycles=2, points_per_cycle=points)
    resolved = resolve_model_extrema(model, num_cycles=2)
    return {"collapse": collapse, "resolved": resolved}


@pytest.mark.parametrize("mode", ["rayleigh_plesset", "keller_miksis"])
def test_mild_pd_d_resolved_event_is_invariant_across_output_density(mode: str) -> None:
    rows = [_resolved(mode, 0.9e5, points) for points in DENSITIES]
    mins = [row["resolved"]["min_radius_m"]["value"] for row in rows]
    times = [row["resolved"]["min_radius_m"]["time_s"] for row in rows]
    valid = [row["resolved"]["validity"]["within_validity"] for row in rows]
    machs = [row["resolved"]["peak_mach"]["value"] for row in rows]
    assert mins[1] == pytest.approx(mins[0], rel=1e-9)
    assert mins[2] == pytest.approx(mins[0], rel=1e-9)
    assert times[1] == pytest.approx(times[0], rel=1e-9)
    assert times[2] == pytest.approx(times[0], rel=1e-9)
    assert valid[0] is True and valid[1] is True and valid[2] is True
    assert machs[1] == pytest.approx(machs[0], rel=1e-9)
    # The 0.3 Mach switch itself is unchanged.
    assert KM_AUTO_MACH_THRESHOLD == 0.3


def test_default_pd_d_resolved_extrema_stay_put_when_only_density_changes() -> None:
    rows = [_resolved("rayleigh_plesset", 1.5e5, points) for points in DENSITIES]
    mins = [row["resolved"]["min_radius_m"]["value"] for row in rows]
    valid = [row["resolved"]["validity"]["within_validity"] for row in rows]
    assert mins[1] == pytest.approx(mins[0], rel=1e-6)
    assert mins[2] == pytest.approx(mins[0], rel=1e-6)
    assert valid == [False, False, False]
    # Production-grid Mach can still move the unaltered 0.3 switch; that
    # owner decision is outside this waveform change.
    grid_mach = [float(row["collapse"].bubble_dynamics["peak_mach"]) for row in rows]
    assert grid_mach[1] < KM_AUTO_MACH_THRESHOLD
    assert grid_mach[0] >= KM_AUTO_MACH_THRESHOLD or grid_mach[2] >= KM_AUTO_MACH_THRESHOLD
