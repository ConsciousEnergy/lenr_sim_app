"""Review 06 item 1: additive pressure trace on the retained collapse grid."""

import math

import numpy as np
import pytest

from app.physics_engine.bubble_lattice_interaction import (
    BubbleLatticeInteraction,
    BubbleParameters,
    LatticeParameters,
)
from app.physics_engine.pressure_trace import (
    PRESSURE_SERIES,
    analytic_solver_gas_pressure_pa,
    build_pressure_basis,
    build_pressure_trace,
    build_schedule_provenance,
    evaluate_sample_pressures,
)


def build_model(
    *,
    driving_pressure: float = 1.5e5,
    mode: str = "rayleigh_plesset",
    temperature_k: float = 300.0,
) -> BubbleLatticeInteraction:
    bubble = BubbleParameters(
        initial_radius=10e-6,
        driving_pressure=driving_pressure,
        frequency=20e3,
        ambient_temperature=temperature_k,
        bubble_dynamics_mode=mode,
    )
    return BubbleLatticeInteraction(bubble, LatticeParameters.for_material("palladium"))


def _trace(model: BubbleLatticeInteraction, *, cycles: int = 2) -> tuple[dict, dict]:
    model.simulate_collapse(num_cycles=cycles, points_per_cycle=1000)
    trajectory = model.get_collapse_trajectory()
    return trajectory, build_pressure_trace(model, trajectory)


def test_rest_hand_check_matches_review06() -> None:
    model = build_model()
    row = evaluate_sample_pressures(
        model, time_s=0.0, radius_m=model.bubble.initial_radius, wall_velocity_m_s=0.0
    )
    assert row["blank_reason"] is None
    assert row["gas_law_pa"] == pytest.approx(115885.0, abs=1e-6)
    assert row["reporting_proxy_pa"] == pytest.approx(101325.0, abs=1e-6)
    assert row["reporting_proxy_raw_pa"] == pytest.approx(101325.0, abs=1e-6)
    assert row["far_field_pa"] == pytest.approx(101325.0, abs=1e-6)
    assert row["surface_pa"] == pytest.approx(14560.0, abs=1e-6)
    assert row["viscous_pa"] == pytest.approx(0.0, abs=1e-12)
    assert row["electric_pa"] == pytest.approx(44270.94, abs=0.01)
    assert row["net_drive_pa"] == pytest.approx(44270.94, abs=0.01)
    assert row["gas_over_proxy_raw"] == pytest.approx(115885.0 / 101325.0, rel=1e-9)
    acceleration = (row["net_drive_pa"] / model.bubble.fluid_density) / model.bubble.initial_radius
    assert acceleration == pytest.approx(4.436e6, rel=1e-3)


def test_negative_wall_speed_reverses_the_viscous_sign() -> None:
    model = build_model()
    inward = evaluate_sample_pressures(
        model, time_s=1e-6, radius_m=9e-6, wall_velocity_m_s=-20.0
    )
    outward = evaluate_sample_pressures(
        model, time_s=1e-6, radius_m=9e-6, wall_velocity_m_s=20.0
    )
    assert inward["viscous_pa"] < 0.0
    assert outward["viscous_pa"] > 0.0
    assert inward["viscous_pa"] == pytest.approx(-outward["viscous_pa"], rel=1e-12)


@pytest.mark.parametrize("mode", ["rayleigh_plesset", "keller_miksis"])
def test_trace_aligns_to_the_retained_grid_and_keeps_the_fitted_vertex(mode: str) -> None:
    model = build_model(mode=mode)
    trajectory, trace = _trace(model)
    assert trace["schema"] == "lenr-pressure-trace-v1"
    assert trace["grid"] == "collapse_trajectory"
    assert trace["sample_count"] == trajectory["sample_count"]
    assert trace["min_radius_sample_index"] == trajectory["min_radius_sample_index"]
    assert trace["time_s"] == trajectory["time_s"]
    assert trace["radius_um"] == trajectory["radius_um"]
    for name in PRESSURE_SERIES:
        assert len(trace[name]) == trace["sample_count"]
    assert len(trace["blank_reason"]) == trace["sample_count"]

    idx = trace["min_radius_sample_index"]
    assert trajectory["wall_velocity_m_s"][idx] == pytest.approx(0.0, abs=1e-12)
    assert trace["blank_reason"][idx] is None
    assert trace["gas_law_pa"][idx] is not None
    assert trace["reporting_proxy_pa"][idx] is not None
    # Default 1.5 bar RP fixture from Review 06 / tip-dev reproduction.
    if mode == "rayleigh_plesset":
        assert trajectory["radius_um"][idx] == pytest.approx(8.205203, rel=1e-6)
        assert trajectory["time_s"][idx] * 1e6 == pytest.approx(12.064007, rel=1e-6)
        assert trace["gas_law_pa"][idx] == pytest.approx(265824.05, rel=1e-6)
        assert trace["reporting_proxy_pa"][idx] == pytest.approx(232425.44, rel=1e-6)
        assert trace["net_drive_pa"][idx] == pytest.approx(94649.34, abs=0.02)


def test_initial_retained_sample_exports_both_pressures() -> None:
    model = build_model()
    trajectory, trace = _trace(model)
    assert trajectory["time_s"][0] == pytest.approx(0.0)
    assert trajectory["radius_um"][0] == pytest.approx(10.0)
    assert trace["gas_law_pa"][0] == pytest.approx(115885.0, abs=1e-6)
    assert trace["reporting_proxy_pa"][0] == pytest.approx(101325.0, abs=1e-6)
    assert trace["gas_law_pa"][0] != trace["reporting_proxy_pa"][0]


def test_hard_core_guard_leaves_blank_cells() -> None:
    model = build_model()
    floor = model.hard_core_radius
    row = evaluate_sample_pressures(
        model, time_s=1e-5, radius_m=floor, wall_velocity_m_s=0.0
    )
    assert row["blank_reason"] == "hard_core_guard"
    for name in PRESSURE_SERIES:
        assert row[name] is None


def test_non_finite_state_leaves_blank_cells() -> None:
    model = build_model()
    row = evaluate_sample_pressures(
        model, time_s=math.nan, radius_m=9e-6, wall_velocity_m_s=0.0
    )
    assert row["blank_reason"] == "state_not_finite"
    assert row["gas_law_pa"] is None
    assert row["net_drive_pa"] is None


def test_missing_wall_velocity_blanks_only_velocity_terms() -> None:
    model = build_model()
    row = evaluate_sample_pressures(
        model, time_s=0.0, radius_m=model.bubble.initial_radius, wall_velocity_m_s=None
    )
    assert row["blank_reason"] == "wall_velocity_undefined"
    assert row["gas_law_pa"] == pytest.approx(115885.0, abs=1e-6)
    assert row["viscous_pa"] is None
    assert row["net_drive_pa"] is None


def test_gas_law_consistency_failure_blanks_the_row() -> None:
    model = build_model()

    def _inconsistent(radius, velocity, time):
        terms = BubbleLatticeInteraction.pressure_terms(model, radius, velocity, time)
        terms = dict(terms)
        terms["P_gas"] = float(terms["P_gas"]) * 1.01
        return terms

    model.pressure_terms = _inconsistent  # test-only override of the bound method
    row = evaluate_sample_pressures(
        model, time_s=0.0, radius_m=model.bubble.initial_radius, wall_velocity_m_s=0.0
    )
    assert row["blank_reason"] == "gas_law_consistency_failed"
    assert row["gas_law_pa"] is None
    assert row["reporting_proxy_pa"] is None


def test_reporting_proxy_ceiling_is_exported_without_changing_the_law() -> None:
    model = build_model()
    # Tiny radius above the guard still hits the reporting ceiling.
    radius = 2.0 * model.hard_core_radius
    conditions = model.conditions_at_radius(radius)
    row = evaluate_sample_pressures(
        model, time_s=0.0, radius_m=radius, wall_velocity_m_s=0.0
    )
    assert conditions["pressure_raw"] > 1.0e10
    assert conditions["pressure"] == pytest.approx(1.0e10)
    assert row["reporting_proxy_raw_pa"] == pytest.approx(conditions["pressure_raw"])
    assert row["reporting_proxy_pa"] == pytest.approx(1.0e10)
    assert analytic_solver_gas_pressure_pa(model, radius) == pytest.approx(row["gas_law_pa"])


def test_enhancement_still_reads_the_reporting_proxy() -> None:
    model = build_model()
    model.simulate_collapse(num_cycles=2, points_per_cycle=1000)
    instant = model.calculate_instantaneous_enhancement(0.0)
    assert instant["conditions"]["pressure"] == pytest.approx(101325.0, abs=1e-6)
    assert instant["conditions"]["pressure"] != pytest.approx(115885.0, abs=1.0)


def test_production_keller_miksis_still_differentiates_only_the_gas_term() -> None:
    model = build_model(mode="keller_miksis")
    state = np.array([9.0e-6, -25.0])
    time_s = 2.0e-6
    radius, velocity = float(state[0]), float(state[1])
    terms = model.pressure_terms(radius, velocity, time_s)
    p_liquid = terms["P_gas"] - terms["P_surface"] - terms["P_viscous"] + terms["P_electric"]
    sound_speed = max(float(model.bubble.sound_speed), 1.0)
    mach = velocity / sound_speed
    lhs = max(1.0 - mach, 1e-6)
    rho = model.bubble.fluid_density
    rhs = (
        (1.0 + mach) * (p_liquid - terms["P_infinity"]) / rho
        + radius * terms["dP_gas_dt"] / (rho * sound_speed)
        - 1.5 * (1.0 - mach / 3.0) * velocity**2
    )
    expected = rhs / (lhs * radius)
    got = float(model.keller_miksis_rhs(state, time_s)[1])
    assert got == pytest.approx(expected, rel=1e-12)


def test_pressure_basis_names_the_two_laws_and_keeps_the_proxy_as_the_enhancement_input() -> None:
    basis = build_pressure_basis()
    assert basis["reporting_proxy"]["enhancement_input"] is True
    assert basis["not_fed_to_enhancement"] is True
    assert "not the solver gas pressure" in basis["reporting_proxy"]["note"]
    assert basis["electric"]["assumption"]


def test_schedule_provenance_records_the_presentation_schedule() -> None:
    provenance = build_schedule_provenance(
        simulated_duration_s=1.0e-4, num_cycles=2, frequency_hz=20e3
    )
    assert provenance["kind"] == "presentation_schedule"
    assert provenance["phase_names_are_motion_labels"] is False
    assert provenance["expansion_cycle_fraction"] == pytest.approx(0.907)
    assert provenance["segments"][0]["name"] == "EXPANSION"
    assert provenance["segments"][0]["end_exclusive"] == pytest.approx(0.907)
    assert provenance["timeline_row_count"] == 50
    assert "time_s" in provenance["timeline_time"]
