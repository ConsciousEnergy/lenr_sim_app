"""H01–H06: nuclear heat, power accounting, and exposure."""
from __future__ import annotations

import pytest

from app.physics_engine.bubble_simulated_duration import simulated_duration_s
from app.physics_engine.paper_benchmark_budget import active_expected_events, rate_includes_duty
from app.physics_engine.reaction_identity_records import build_reaction_identity_records
from app.physics_engine.theories.swartz_nanor import SwartzNanorTheory
from app.physics_engine.unified_lenr_model.reaction_identity import reaction_identity_for_request
from tests.test_v044_acceptance.support import (
    assert_unavailable,
    expect,
    given,
    known_gap,
    quantity,
    quantity_block,
    reference_request,
    simulate,
)

pytestmark = pytest.mark.physics

WATT_SOURCES = ["miles_heat_helium", "non_equilibrium_thermo", "null_recombination", "swartz_nanor"]


def _scenarios(body, kind: str):
    return [row for row in quantity_block(body).get("scenarios") or [] if row.get("kind") == kind]


def _swartz(current_density: float, area=None) -> dict:
    conditions = {"temperature": 300.0, "loading_ratio": 0.9, "current_density_mA_cm2": current_density}
    if area is not None:
        conditions["electrode_area_cm2"] = area
    return SwartzNanorTheory().calculate(conditions).observables


@known_gap("H01", "p1-rate-heat")
def test_h01_unsupported_ni_h_has_no_nuclear_products() -> None:
    body = simulate(reference_request("ni_h_unsupported"))
    assert body["reaction_spec"]["rate_status"] == given("H01")["rate_status"]
    for name in ("nuclear_heat", "helium4_rate", "neutron_rate"):
        entry = quantity(body, name)
        assert_unavailable(entry)
        assert entry["status"] == "unsupported_channel"
    assert body["open_questions"]["occurrence"]["anchored"] is False
    assert _scenarios(body, "null_control"), "conventional heat stays visible as its own kind"


@known_gap("H02", "p1-rate-heat")
def test_h02_default_scale_heat_is_a_scenario() -> None:
    body = simulate(reference_request("ni_h_unsupported", enabled_theories=WATT_SOURCES))
    curves = [row for row in _scenarios(body, "response_curve") if row.get("model_id") == "swartz_nanor"]
    assert len(curves) == 1
    assert curves[0]["value"] == pytest.approx(expect("H02")["scenario_response_W"], rel=1e-9)
    assert_unavailable(quantity(body, "nuclear_heat"))
    assert_unavailable(quantity(body, "helium4_rate"))


@known_gap("H03", "p1-rate-heat")
def test_h03_input_power_uses_electrode_area() -> None:
    inputs, outputs = given("H03"), expect("H03")
    for area, watts, cop in zip(inputs["area_cm2"], outputs["input_W"], outputs["COP_if_excess_is_total_W"]):
        observables = _swartz(inputs["current_density_mA_cm2"], area)
        assert observables.get("input_power_W") == pytest.approx(watts, rel=1e-9)
        assert observables.get("cop") == pytest.approx(cop, rel=1e-9)


@known_gap("H04", "p1-rate-heat")
def test_h04_missing_area_reports_power_density_only() -> None:
    observables = _swartz(given("H04")["current_density_mA_cm2"])
    assert observables.get("input_power_W") is None
    assert observables.get("cop") is None
    assert observables.get("input_power_density_W_cm2") == pytest.approx(
        expect("H04")["allow_power_density_W_cm2"], rel=1e-9
    )


def test_h05_duty_is_applied_once() -> None:
    inputs, outputs = given("H05"), expect("H05")
    elapsed = simulated_duration_s(inputs["cycles"], inputs["frequency_Hz"])
    assert elapsed == pytest.approx(outputs["elapsed_s"], rel=1e-12, abs=0)
    assert elapsed * inputs["duty"] == pytest.approx(outputs["on_time_s"], rel=1e-12, abs=0)
    basis = {"volume_m3": inputs["volume_m3"], "time_s": elapsed, "duty_fraction": inputs["duty"],
             "rate_status": "computed", "rate_value_status": "finite"}
    rate = inputs["on_state_rate_m_minus_3_s_minus_1"]
    on_state = active_expected_events(rate_per_m3_s=rate, **basis)
    assert on_state["n_events"] == pytest.approx(outputs["expected_events"], rel=1e-12)
    averaged = active_expected_events(
        rate_per_m3_s=rate * inputs["duty"],
        cycle_averaged=rate_includes_duty({"rate_includes_duty": True}),
        **basis,
    )
    assert averaged["n_events"] == pytest.approx(outputs["expected_events"], rel=1e-12)


def test_h06_identity_records_separate_branch_and_deposition() -> None:
    identity = reaction_identity_for_request(host_material="palladium", reactant="deuterium", loading_ratio=0.9)
    records = build_reaction_identity_records(identity=identity, loading_ratio=0.9)
    assert records["selected_rate_branch"]["branch"] == given("H06")["rate_branch"]
    scenario = records["hypothetical_heat_scenario"]
    assert scenario["q_mev"] == 23.8
    assert scenario["is_selected_branch_verdict"] is False


@known_gap("H06", "p1-rate-heat")
def test_h06_deposition_scenario_is_not_merged_into_canonical_heat() -> None:
    body = simulate(reference_request("pd_d"))
    heat = quantity(body, "nuclear_heat")
    if heat["value"] is not None:
        assert heat["branch_id"] == given("H06")["rate_branch"]
    scenarios = _scenarios(body, "deposition_scenario")
    assert any(row.get("scenario_id") == "scenario_dd_to_he4_23p8_mev_lattice" for row in scenarios)
