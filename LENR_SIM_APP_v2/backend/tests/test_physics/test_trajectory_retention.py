"""Review 06/07 shared hydro honesty: extrema and endpoints survive retention."""

import math

import numpy as np
import pytest

from app.physics_engine.bubble_lattice_interaction import (
    BubbleLatticeInteraction,
    BubbleParameters,
    LatticeParameters,
)
from app.physics_engine.trajectory_retention import (
    EVENT_NAMES,
    RETENTION_SCHEMA,
    build_retention_report,
    select_retained_indices,
)

N_FULL = 2001
MAX_POINTS = 200


def _smooth_series(n: int = N_FULL) -> tuple[np.ndarray, np.ndarray]:
    phase = np.linspace(0.0, 4.0 * np.pi, n)
    radius = 10e-6 * (1.0 + 0.1 * np.sin(phase))
    velocity = 5.0 * np.cos(phase)
    return radius, velocity


def _off_stride_index(step: int, near: int) -> int:
    index = near
    while index % step == 0:
        index += 1
    return index


def _plain_stride_step(n: int = N_FULL, max_points: int = MAX_POINTS) -> int:
    return int(math.ceil(n / max_points))


def test_narrow_speed_peak_between_strides_is_retained() -> None:
    radius, velocity = _smooth_series()
    spike = _off_stride_index(_plain_stride_step(), 1311)
    velocity[spike] = -324.253
    velocity[spike + 1] = 120.0
    assert spike % _plain_stride_step() != 0, "fixture must sit between plain strides"

    selection = select_retained_indices(
        radius=radius, wall_velocity=velocity, n=N_FULL, max_points=MAX_POINTS
    )
    kept = selection["indices"]
    assert spike in kept
    assert spike + 1 in kept
    assert selection["events"]["max_inward_speed"] == spike
    assert selection["events"]["max_outward_speed"] == spike + 1
    retained_peak = max(abs(velocity[i]) for i in kept)
    assert retained_peak == float(np.max(np.abs(velocity)))


def test_narrow_radius_trough_and_crest_between_strides_are_retained() -> None:
    radius, velocity = _smooth_series()
    step = _plain_stride_step()
    trough = _off_stride_index(step, 503)
    crest = _off_stride_index(step, 1707)
    radius[trough] = 1e-8
    radius[crest] = 5e-5

    selection = select_retained_indices(
        radius=radius, wall_velocity=velocity, n=N_FULL, max_points=MAX_POINTS
    )
    assert trough in selection["indices"]
    assert crest in selection["indices"]
    assert selection["events"]["min_radius"] == trough
    assert selection["events"]["max_radius"] == crest


def test_endpoints_are_retained_when_off_stride() -> None:
    radius, velocity = _smooth_series()
    assert (N_FULL - 1) % _plain_stride_step() != 0
    kept = select_retained_indices(
        radius=radius, wall_velocity=velocity, n=N_FULL, max_points=MAX_POINTS
    )["indices"]
    assert kept[0] == 0
    assert kept[-1] == N_FULL - 1


def test_budget_holds_and_indices_are_sorted_unique() -> None:
    radius, velocity = _smooth_series()
    selection = select_retained_indices(
        radius=radius,
        wall_velocity=velocity,
        n=N_FULL,
        max_points=MAX_POINTS,
        fitted_indices=[777],
    )
    kept = selection["indices"]
    assert len(kept) <= MAX_POINTS
    assert kept == sorted(set(kept))
    assert 777 in kept
    assert selection["fitted_indices"] == [777]


def test_events_win_over_a_tiny_budget() -> None:
    radius, velocity = _smooth_series()
    selection = select_retained_indices(
        radius=radius, wall_velocity=velocity, n=N_FULL, max_points=2
    )
    for name in EVENT_NAMES:
        assert selection["events"][name] in selection["indices"]


def test_short_output_keeps_every_sample() -> None:
    radius, velocity = _smooth_series(50)
    selection = select_retained_indices(
        radius=radius, wall_velocity=velocity, n=50, max_points=MAX_POINTS
    )
    assert selection["indices"] == list(range(50))
    assert selection["step"] == 1


def test_missing_or_nonfinite_velocity_is_not_an_event() -> None:
    radius, velocity = _smooth_series()
    events = select_retained_indices(
        radius=radius, wall_velocity=None, n=N_FULL, max_points=MAX_POINTS
    )["events"]
    assert events["max_outward_speed"] is None
    assert events["max_inward_speed"] is None

    velocity[900] = np.nan
    velocity[901] = np.inf
    events = select_retained_indices(
        radius=radius, wall_velocity=velocity, n=N_FULL, max_points=MAX_POINTS
    )["events"]
    assert events["max_outward_speed"] not in (900, 901)
    assert math.isfinite(velocity[events["max_outward_speed"]])


def test_empty_output_returns_no_indices() -> None:
    selection = select_retained_indices(
        radius=np.array([]), wall_velocity=None, n=0, max_points=MAX_POINTS
    )
    assert selection["indices"] == []
    assert all(value is None for value in selection["events"].values())


def test_retention_report_maps_events_onto_retained_grid() -> None:
    radius, velocity = _smooth_series()
    selection = select_retained_indices(
        radius=radius, wall_velocity=velocity, n=N_FULL, max_points=MAX_POINTS
    )
    report = build_retention_report(
        selection=selection, n_full=N_FULL, max_points=MAX_POINTS
    )
    assert report["schema"] == RETENTION_SCHEMA
    assert report["full_output_sample_count"] == N_FULL
    for name, full_index in selection["events"].items():
        kept_index = report["event_sample_index"][name]
        assert selection["indices"][kept_index] == full_index


def _default_model() -> BubbleLatticeInteraction:
    bubble = BubbleParameters(
        initial_radius=10e-6,
        driving_pressure=1.5e5,
        frequency=20e3,
        ambient_temperature=298.0,
    )
    return BubbleLatticeInteraction(bubble, LatticeParameters.for_material("palladium"))


def test_engine_retained_extrema_match_full_output() -> None:
    model = _default_model()
    result = model.simulate_collapse(num_cycles=2, points_per_cycle=1000)
    trajectory = model.get_collapse_trajectory()
    full = model._trajectory

    retained_speed = max(abs(v) for v in trajectory["wall_velocity_m_s"])
    assert retained_speed == result.bubble_dynamics["peak_wall_speed_m_s"]
    # Review 07: ~324 m/s must not collapse to the strided ~81 m/s.
    assert retained_speed > 300.0

    assert max(trajectory["wall_velocity_m_s"]) == float(np.max(full["dRdt"]))
    assert min(trajectory["wall_velocity_m_s"]) == float(np.min(full["dRdt"]))
    assert min(trajectory["radius_um"]) == pytest.approx(float(np.min(full["R"])) * 1e6, rel=1e-12)
    assert max(trajectory["radius_um"]) == pytest.approx(float(np.max(full["R"])) * 1e6, rel=1e-12)

    period = 1.0 / model.bubble.frequency
    assert trajectory["time_s"][0] == 0.0
    assert trajectory["time_s"][-1] == pytest.approx(2 * period, rel=1e-12)
    assert trajectory["time_s"][-1] == pytest.approx(1e-4, rel=1e-12)
    assert trajectory["sample_count"] <= 200


def test_engine_flags_the_fitted_vertex() -> None:
    model = _default_model()
    model.simulate_collapse(num_cycles=2, points_per_cycle=1000)
    trajectory = model.get_collapse_trajectory()

    min_index = trajectory["min_radius_sample_index"]
    assert trajectory["fitted_vertex_sample_indices"] == [min_index]
    assert trajectory["is_fitted_vertex"][min_index] is True
    assert sum(trajectory["is_fitted_vertex"]) == 1
    assert trajectory["wall_velocity_m_s"][min_index] == 0.0
    assert trajectory["time_s"][min_index] == pytest.approx(12.064007e-6, abs=1e-11)
    assert len(trajectory["is_fitted_vertex"]) == trajectory["sample_count"]
    assert len(trajectory["full_output_sample_index"]) == trajectory["sample_count"]
