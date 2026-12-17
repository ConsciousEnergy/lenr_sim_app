"""Review 06 §03 — opt-in Keller–Miksis wall-term derivative study."""

from __future__ import annotations

import dataclasses

import numpy as np
import pytest

from app.physics_engine.bubble_lattice_interaction import (
    BubbleLatticeInteraction,
    BubbleParameters,
    LatticeParameters,
)
from app.physics_engine.km_wall_term_study import (
    HONESTY_NOTE,
    MACH_REJECTION_THRESHOLD,
    STUDY_SCHEMA,
    central_difference_wall_derivative,
    high_c_wall_term_matches_rayleigh_plesset,
    keller_miksis_wall_term_rhs,
    run_km_wall_term_study,
)

pytestmark = pytest.mark.physics


@pytest.fixture(scope="module")
def review06_study() -> dict:
    bubble = BubbleParameters(
        initial_radius=10e-6,
        driving_pressure=0.1e5,
        frequency=20e3,
        ambient_temperature=300.0,
        bubble_dynamics_mode="keller_miksis",
    )
    return run_km_wall_term_study(
        bubble,
        LatticeParameters.for_material("palladium"),
        num_cycles=2,
        points_per_cycle=8000,
    )


def test_production_km_still_differentiates_gas_only() -> None:
    """Gas-term-only must remain the production default (lock)."""
    model = BubbleLatticeInteraction(
        BubbleParameters(bubble_dynamics_mode="keller_miksis"),
        LatticeParameters.for_material("palladium"),
    )
    # Spot-check: at finite U the wall-term acceleration differs from production.
    state = np.array([9.99e-6, -1.0])
    time_s = 3e-6
    production = model.keller_miksis_rhs(state, time_s)
    wall = keller_miksis_wall_term_rhs(model, state, time_s)
    assert production[0] == pytest.approx(wall[0])
    assert production[1] != pytest.approx(wall[1], rel=0, abs=1.0)
    # Dispatcher must still call production KM, never the study RHS.
    assert model._dynamics_rhs(state, time_s) == pytest.approx(production)


def test_review06_local_trough_table_and_rank_exchange(review06_study: dict) -> None:
    assert review06_study["schema"] == STUDY_SCHEMA
    assert review06_study["opt_in"] is True
    assert review06_study["production_derivative"] == "gas_term_only"
    assert "cannot choose a physically superior model without data" in review06_study["note"]
    assert HONESTY_NOTE in review06_study["note"] or review06_study["note"] == HONESTY_NOTE

    gas = review06_study["local_troughs"]["gas_only"]
    wall = review06_study["local_troughs"]["wall_terms"]

    assert gas["first"]["time_us"] == pytest.approx(3.1314, abs=5e-4)
    assert gas["first"]["radius_um"] == pytest.approx(9.9820, abs=5e-4)
    assert gas["second"]["time_us"] == pytest.approx(6.1883, abs=5e-4)
    assert gas["second"]["radius_um"] == pytest.approx(9.9759, abs=5e-4)
    assert gas["deeper"] == "second"

    assert wall["first"]["time_us"] == pytest.approx(3.1316, abs=5e-4)
    assert wall["first"]["radius_um"] == pytest.approx(9.9906, abs=5e-4)
    assert wall["second"]["time_us"] == pytest.approx(6.1879, abs=5e-4)
    assert wall["second"]["radius_um"] == pytest.approx(9.9918, abs=5e-4)
    assert wall["deeper"] == "first"

    assert review06_study["local_troughs"]["rank_exchange"] is True


def test_central_difference_error_is_tiny(review06_study: dict) -> None:
    max_error = review06_study["central_difference"]["max_relative_error"]
    assert max_error < 1e-8
    # Review 06 reported 3.96e-10 at its three states; stay in that ballpark.
    assert max_error < 1e-8


def test_central_difference_rejects_high_mach() -> None:
    model = BubbleLatticeInteraction(
        BubbleParameters(bubble_dynamics_mode="keller_miksis", sound_speed=1481.0),
        LatticeParameters.for_material("palladium"),
    )
    # Clearly above the |M| >= 0.1 rejection gate.
    with pytest.raises(ValueError, match=r"\|M\|"):
        central_difference_wall_derivative(
            model,
            radius_m=10e-6,
            wall_velocity_m_s=0.15 * 1481.0,
        )


def test_high_c_limit_recovers_rayleigh_plesset(review06_study: dict) -> None:
    high_c = review06_study["high_c_limit"]
    assert high_c["passes"] is True
    assert high_c["relative_error"] < 1e-5

    model = BubbleLatticeInteraction(
        BubbleParameters(bubble_dynamics_mode="keller_miksis"),
        LatticeParameters.for_material("palladium"),
    )
    check = high_c_wall_term_matches_rayleigh_plesset(
        model, state=(9.5e-6, -2.0), time_s=2e-6, sound_speed=1e14
    )
    assert check["passes"] is True


def test_study_mach_gate_rejects_abs_mach_ge_threshold(review06_study: dict) -> None:
    gate = review06_study["mach_gate"]
    assert gate["threshold"] == MACH_REJECTION_THRESHOLD
    assert gate["rejects_abs_mach_ge_threshold"] is True
    # Mild 0.1 bar Review 06 case stays inside the study domain.
    assert gate["peak_mach_rejected"] is False
    assert gate["peak_mach_gas_only"] < MACH_REJECTION_THRESHOLD
    assert gate["peak_mach_wall_terms"] < MACH_REJECTION_THRESHOLD


def test_half_bar_deepest_radii_match_review06() -> None:
    """At 0.5 bar the two deepest radii (gas vs wall) match the Review 06 pair."""
    bubble = BubbleParameters(
        initial_radius=10e-6,
        driving_pressure=0.5e5,
        frequency=20e3,
        ambient_temperature=300.0,
        bubble_dynamics_mode="keller_miksis",
    )
    study = run_km_wall_term_study(
        bubble,
        LatticeParameters.for_material("palladium"),
        num_cycles=2,
        points_per_cycle=8000,
    )
    gas_radii = [
        study["local_troughs"]["gas_only"]["first"]["radius_um"],
        study["local_troughs"]["gas_only"]["second"]["radius_um"],
    ]
    # Re-run trough scan without the below-R0 filter for deepest-of-all.
    model = BubbleLatticeInteraction(
        dataclasses.replace(bubble, bubble_dynamics_mode="keller_miksis"),
        LatticeParameters.for_material("palladium"),
    )
    from app.physics_engine.km_wall_term_study import _integrate_on_grid, _local_troughs

    gas_t, gas_r, _, _ = _integrate_on_grid(
        model,
        lambda state, time: model.keller_miksis_rhs(state, time),
        num_cycles=2,
        points_per_cycle=8000,
    )
    wall_t, wall_r, _, _ = _integrate_on_grid(
        model,
        lambda state, time: keller_miksis_wall_term_rhs(model, state, time),
        num_cycles=2,
        points_per_cycle=8000,
    )
    gas_deepest = min(t["radius_um"] for t in _local_troughs(gas_t, gas_r))
    wall_deepest = min(t["radius_um"] for t in _local_troughs(wall_t, wall_r))
    assert gas_deepest == pytest.approx(9.34585, abs=5e-5)
    assert wall_deepest == pytest.approx(9.37483, abs=5e-5)
    # Sanity: the below-R0 first/second troughs still exist.
    assert all(r < 10.0 for r in gas_radii)


def test_study_does_not_mutate_caller_bubble_mode() -> None:
    bubble = BubbleParameters(bubble_dynamics_mode="rayleigh_plesset", driving_pressure=0.1e5)
    run_km_wall_term_study(bubble, LatticeParameters.for_material("palladium"), points_per_cycle=500)
    assert bubble.bubble_dynamics_mode == "rayleigh_plesset"
