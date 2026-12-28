"""Solver-switch stability: sampled vs resolved RP Mach around 0.3 (X03)."""
from __future__ import annotations

import math

import pytest

from app.physics_engine.bubble_lattice_interaction import (
    BubbleLatticeInteraction,
    BubbleParameters,
    LatticeParameters,
)
from app.physics_engine.rp_km_comparison import KM_AUTO_MACH_THRESHOLD, compare_rp_km
from app.physics_engine.solver_switch_stability import (
    SWITCH_AT,
    assess_solver_switch,
    record_run_solver_switch,
)

pytestmark = pytest.mark.physics

FAST_LEVELS = (
    {"label": "coarse", "rtol": 1e-6, "max_step_periods": 1.0 / 200.0},
    {"label": "medium", "rtol": 1e-8, "max_step_periods": 1.0 / 2000.0},
)


def test_switch_threshold_matches_production_auto_select() -> None:
    assert SWITCH_AT == KM_AUTO_MACH_THRESHOLD == 0.3


@pytest.mark.parametrize(
    ("sampled", "refined", "stable"),
    [
        (0.299, 0.301, False),
        (0.301, 0.299, False),
        (0.1, 0.12, True),
        (0.3, 0.3, True),
        (0.299999, 0.3, False),
        (0.4, 0.5, True),
    ],
)
def test_branch_is_stable_only_when_both_estimates_agree_on_the_switch(
    sampled: float, refined: float, stable: bool
) -> None:
    result = assess_solver_switch(sampled_mach=sampled, refined_mach=refined)
    assert result["sampled_mach"] == sampled
    assert result["refined_mach"] == refined
    assert result["switch_at"] == 0.3
    assert result["branch_stable"] is stable
    assert result["unqualified_comparison_allowed"] is stable
    assert result["record_both"] is True


@pytest.mark.parametrize("refined", [None, math.nan, math.inf])
def test_missing_or_nonfinite_refined_mach_is_unstable(refined) -> None:
    result = assess_solver_switch(sampled_mach=0.84, refined_mach=refined)
    assert result["branch_stable"] is False
    assert result["unqualified_comparison_allowed"] is False
    assert result["sampled_mach"] == 0.84


def test_default_pd_d_run_records_both_rp_mach_estimates() -> None:
    model = BubbleLatticeInteraction(
        BubbleParameters(ambient_temperature=300.0),
        LatticeParameters.for_material("palladium"),
    )
    collapse = model.simulate_collapse(num_cycles=2)
    record = record_run_solver_switch(
        rp_model=model,
        rp_collapse_result=collapse,
        num_cycles=2,
        solver_used="rayleigh_plesset",
        km_auto_selected=False,
        requested_mode="rayleigh_plesset",
    )
    assert record["sampled_mach"] == pytest.approx(collapse.bubble_dynamics["peak_mach"])
    assert record["refined_mach"] > record["sampled_mach"]
    assert record["sampled_mach"] < SWITCH_AT
    assert record["refined_mach"] >= SWITCH_AT
    assert record["solver_used"] == "rayleigh_plesset"
    assert record["km_auto_selected"] is False
    assert record["branch_stable"] is False
    assert record["unqualified_comparison_allowed"] is False
    assert record["lenr_proved"] is False


def test_low_drive_stays_on_the_same_side_of_the_switch() -> None:
    model = BubbleLatticeInteraction(
        BubbleParameters(ambient_temperature=300.0, driving_pressure=0.2e5),
        LatticeParameters.for_material("palladium"),
    )
    collapse = model.simulate_collapse(num_cycles=2)
    record = record_run_solver_switch(
        rp_model=model,
        rp_collapse_result=collapse,
        num_cycles=2,
        solver_used="rayleigh_plesset",
        km_auto_selected=False,
        requested_mode="rayleigh_plesset",
    )
    assert record["sampled_mach"] < SWITCH_AT
    assert record["refined_mach"] < SWITCH_AT
    assert record["branch_stable"] is True
    assert record["unqualified_comparison_allowed"] is True


def test_failed_rp_refinement_withholds_comparison() -> None:
    model = BubbleLatticeInteraction(
        BubbleParameters(ambient_temperature=300.0, driving_pressure=4.0e5),
        LatticeParameters.for_material("palladium"),
    )
    collapse = model.simulate_collapse(num_cycles=2)
    record = record_run_solver_switch(
        rp_model=model,
        rp_collapse_result=collapse,
        num_cycles=2,
        solver_used="keller_miksis",
        km_auto_selected=True,
        requested_mode="rayleigh_plesset",
    )
    assert record["sampled_mach"] >= SWITCH_AT
    assert record["solver_used"] == "keller_miksis"
    assert record["km_auto_selected"] is True
    if record["refined_mach"] is None:
        assert record["branch_stable"] is False
        assert record["unqualified_comparison_allowed"] is False
    else:
        agreed = (record["sampled_mach"] >= SWITCH_AT) == (record["refined_mach"] >= SWITCH_AT)
        assert record["branch_stable"] is agreed


def test_rp_km_comparison_reuses_the_same_stability_rule() -> None:
    comparison = compare_rp_km(
        BubbleParameters(ambient_temperature=300.0),
        LatticeParameters.for_material("palladium"),
        refinement_levels=FAST_LEVELS,
    )
    switch = comparison["solver_switch"]
    assessed = assess_solver_switch(
        sampled_mach=switch["rp_engine_peak_mach"],
        refined_mach=switch["rp_resolved_peak_mach"],
    )
    assert switch["decision_stable"] is assessed["branch_stable"]
    assert switch["branch_stable"] is assessed["branch_stable"]
    assert switch["unqualified_comparison_allowed"] is assessed["unqualified_comparison_allowed"]
