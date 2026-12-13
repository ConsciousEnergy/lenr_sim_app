"""RP vs KM on identical inputs, timed extrema, and refinement (Review 03 M06)."""

import dataclasses
from types import SimpleNamespace

import numpy as np
import pytest

from app.physics_engine.bubble_lattice_interaction import (
    BubbleLatticeInteraction,
    BubbleParameters,
    LatticeParameters,
)
from app.physics_engine.collapse_extrema import energy_balance, resolve_extrema
from app.physics_engine.rp_km_comparison import (
    KM_AUTO_MACH_THRESHOLD,
    _integrate,
    _validity,
    compare_rp_km,
)

pytestmark = pytest.mark.physics

FAST_LEVELS = (
    {"label": "coarse", "rtol": 1e-6, "max_step_periods": 1.0 / 200.0},
    {"label": "medium", "rtol": 1e-8, "max_step_periods": 1.0 / 2000.0},
)


@pytest.fixture(scope="module")
def pd_d_comparison() -> dict:
    return compare_rp_km(
        BubbleParameters(ambient_temperature=300.0),
        LatticeParameters.for_material("palladium"),
        refinement_levels=FAST_LEVELS,
    )


def _analytic_solution(t_steps: np.ndarray) -> SimpleNamespace:
    """R = 1 + 0.5 cos(2 pi t): minimum 0.5 at t = 0.5, speed peaks at t = 0.25, 0.75."""
    def dense(tau):
        tau = np.asarray(tau, dtype=float)
        return np.array([1.0 + 0.5 * np.cos(2 * np.pi * tau), -np.pi * np.sin(2 * np.pi * tau)])

    states = dense(t_steps)
    return SimpleNamespace(t=t_steps, y=states, sol=dense)


def test_extrema_are_refined_between_steps_and_carry_their_own_time() -> None:
    # Coarse, uneven steps that straddle every extremum.
    steps = np.array([0.0, 0.11, 0.37, 0.58, 0.81, 1.0])
    ext = resolve_extrema(_analytic_solution(steps), sound_speed_m_s=10.0, hard_core_radius_m=1e-3)

    assert ext["min_radius_m"]["value"] == pytest.approx(0.5, abs=1e-6)
    assert ext["min_radius_m"]["time_s"] == pytest.approx(0.5, abs=1e-4)
    assert ext["peak_wall_speed_m_s"]["value"] == pytest.approx(np.pi, rel=1e-6)
    assert ext["peak_wall_speed_m_s"]["time_s"] in (pytest.approx(0.25, abs=1e-3), pytest.approx(0.75, abs=1e-3))
    assert ext["peak_mach"]["time_s"] == ext["peak_wall_speed_m_s"]["time_s"]
    assert abs(ext["wall_velocity_at_min_radius_m_s"]["value"]) < 1e-3
    assert ext["peak_speed_and_min_radius_same_instant"] is False


def test_both_models_run_on_identical_inputs(pd_d_comparison: dict) -> None:
    assert pd_d_comparison["schema"] == "rp-km-comparison-v1"
    assert pd_d_comparison["inputs_identical"] is True
    assert set(pd_d_comparison["models"]) == {"rayleigh_plesset", "keller_miksis"}
    assert "bubble_dynamics_mode" not in pd_d_comparison["inputs"]


def test_every_peak_has_a_time_inside_the_simulated_duration(pd_d_comparison: dict) -> None:
    duration = pd_d_comparison["time_basis"]["simulated_duration_s"]
    for report in pd_d_comparison["models"].values():
        for level in report["refinement"]:
            for key, entry in level["extrema"].items():
                if isinstance(entry, dict):
                    assert set(entry) == {"value", "time_s"}, key
                    assert 0.0 <= entry["time_s"] <= duration, key
            ext = level["extrema"]
            # The wall is at rest at minimum radius, so peak speed is a different instant.
            assert ext["peak_speed_and_min_radius_same_instant"] is False
            assert abs(ext["wall_velocity_at_min_radius_m_s"]["value"]) < 1e-3 * ext["peak_wall_speed_m_s"]["value"]


def test_rp_energy_residual_is_small_and_shrinks_under_refinement(pd_d_comparison: dict) -> None:
    levels = pd_d_comparison["models"]["rayleigh_plesset"]["refinement"]
    coarse, medium = (lv["energy_residual"]["max_relative_residual"] for lv in levels)
    assert medium < coarse
    assert medium < 1e-4


def test_km_reduces_to_rp_as_sound_speed_goes_to_infinity() -> None:
    bubble = BubbleParameters(ambient_temperature=300.0, sound_speed=1e12)
    lattice = LatticeParameters.for_material("palladium")
    total = 2.0 / bubble.frequency
    extrema = {}
    for mode in ("rayleigh_plesset", "keller_miksis"):
        model = BubbleLatticeInteraction(dataclasses.replace(bubble, bubble_dynamics_mode=mode), lattice)
        solution, _ = _integrate(model, total, 1e-8, total / 4000.0)
        extrema[mode] = resolve_extrema(solution, sound_speed_m_s=1e12, hard_core_radius_m=model.hard_core_radius)
    rp, km = extrema["rayleigh_plesset"], extrema["keller_miksis"]
    assert km["min_radius_m"]["value"] == pytest.approx(rp["min_radius_m"]["value"], rel=1e-3)
    assert km["min_radius_m"]["time_s"] == pytest.approx(rp["min_radius_m"]["time_s"], rel=1e-6)


def test_km_energy_balance_omits_radiation_so_its_residual_exceeds_rp(pd_d_comparison: dict) -> None:
    models = pd_d_comparison["models"]
    rp = models["rayleigh_plesset"]["refinement"][-1]["energy_residual"]["max_relative_residual"]
    km = models["keller_miksis"]["refinement"][-1]["energy_residual"]["max_relative_residual"]
    assert km > 10 * rp
    assert "radiation" in models["keller_miksis"]["energy_residual_meaning"]


def test_resolved_minimum_is_at_least_as_deep_as_the_output_grid_minimum(pd_d_comparison: dict) -> None:
    for report in pd_d_comparison["models"].values():
        engine = report["engine_reported"]["min_radius_m"]["value"]
        resolved = report["refinement"][-1]["extrema"]["min_radius_m"]["value"]
        assert resolved <= engine * (1.0 + 1e-6)
        gap = report["engine_vs_resolved"]
        assert gap["engine_extrema_resolved"] is (gap["min_radius_relative_gap"] <= 1e-2)
        assert report["engine_reported"]["extrema_basis"] == "output_grid_samples"


def test_solver_switch_decision_is_reported_on_both_bases(pd_d_comparison: dict) -> None:
    switch = pd_d_comparison["solver_switch"]
    assert switch["threshold_peak_mach"] == KM_AUTO_MACH_THRESHOLD
    assert switch["switches_on_engine_value"] is (switch["rp_engine_peak_mach"] >= KM_AUTO_MACH_THRESHOLD)
    assert switch["switches_on_resolved_value"] is (switch["rp_resolved_peak_mach"] >= KM_AUTO_MACH_THRESHOLD)
    assert switch["decision_stable"] is (switch["switches_on_engine_value"] == switch["switches_on_resolved_value"])


def test_synchronized_timeline_integrates_both_models_over_the_same_instants(pd_d_comparison: dict) -> None:
    timeline = pd_d_comparison["synchronized_rate_timeline"]
    duration = pd_d_comparison["time_basis"]["simulated_duration_s"]
    assert timeline["span_s"] == [0.0, duration]
    assert timeline["refinement_level"] == "medium"
    assert timeline["shared_instants"] > 100
    for entry in timeline["per_model"].values():
        assert entry["enhancement_time_integral_s"] > 0.0
        assert entry["time_averaged_enhancement"] == pytest.approx(entry["enhancement_time_integral_s"] / duration)
        assert 0.0 <= entry["peak_enhancement"]["time_s"] <= duration


def test_time_basis_separates_duration_events_and_animation(pd_d_comparison: dict) -> None:
    basis = pd_d_comparison["time_basis"]
    # Two 20 kHz cycles span 100 us.
    assert basis["simulated_duration_s"] == pytest.approx(100e-6)
    assert basis["drive_period_s"] == pytest.approx(50e-6)
    assert set(basis["event_times_s"]) == {"rayleigh_plesset", "keller_miksis"}
    assert "not physical seconds" in basis["animation_time"]


@pytest.mark.parametrize(
    ("mode", "mach", "regime", "valid"),
    [
        ("rayleigh_plesset", 0.005, "incompressible_valid", True),
        ("rayleigh_plesset", 0.05, "compressibility_marginal", True),
        ("rayleigh_plesset", 0.2, "rp_outside_validity", False),
        ("keller_miksis", 0.2, "weakly_compressible_valid", True),
        ("keller_miksis", 0.6, "km_marginal", True),
        ("keller_miksis", 1.5, "km_outside_validity", False),
    ],
)
def test_validity_bands(mode: str, mach: float, regime: str, valid: bool) -> None:
    result = _validity(mode, mach)
    assert result["regime"] == regime
    assert result["within_validity"] is valid


def test_energy_balance_reports_its_own_time() -> None:
    model = BubbleLatticeInteraction(BubbleParameters(), LatticeParameters())
    solution, _ = _integrate(model, 1.0 / model.bubble.frequency, 1e-8, None)
    balance = energy_balance(solution, model)
    assert 0.0 <= balance["residual_time_s"] <= 1.0 / model.bubble.frequency
    assert balance["peak_kinetic_energy_j"]["value"] > 0.0


@pytest.mark.parametrize("kwargs", [{"num_cycles": 0}, {"refinement_levels": FAST_LEVELS[:1]}])
def test_invalid_arguments_raise(kwargs: dict) -> None:
    with pytest.raises(ValueError):
        compare_rp_km(**kwargs)
