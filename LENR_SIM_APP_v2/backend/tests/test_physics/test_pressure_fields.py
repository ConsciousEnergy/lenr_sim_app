"""Review 03 M05: separated pressure fields and phase-unknown behaviour.

Reference values are external, not taken from the implementation:
IAPWS-IF97 (2007) Table 35 verification values for p_sat, and the NIST steam
tables (about 26.39 bar at 500 K).
"""

import pytest

from app.physics_engine.pressure_fields import (
    PHASE_UNKNOWN,
    PressureFieldsInput,
    build_pressure_fields,
    water_saturation_pressure_pa,
)


def _inp(**overrides) -> PressureFieldsInput:
    base = dict(
        ambient_temperature_k=500.0,
        acoustic_amplitude_pa=2.0e5,
        solver_static_pressure_pa=101325.0,
        initial_gas_pressure_pa=101325.0 + 2 * 0.0728 / 10e-6,
        solvent_type="h2o",
    )
    base.update(overrides)
    return PressureFieldsInput(**base)


@pytest.mark.parametrize(
    "temperature_k, expected_mpa",
    [(300.0, 0.353658941e-2), (500.0, 0.263889776e1), (600.0, 0.123443146e2)],
)
def test_saturation_pressure_matches_iapws_verification_values(temperature_k, expected_mpa) -> None:
    assert water_saturation_pressure_pa(temperature_k) == pytest.approx(expected_mpa * 1e6, rel=1e-8)


def test_saturation_pressure_at_500_k_is_about_26_39_bar() -> None:
    assert water_saturation_pressure_pa(500.0) / 1e5 == pytest.approx(26.39, abs=0.01)


@pytest.mark.parametrize("temperature_k", [0.0, 273.0, 647.2, 2000.0, float("nan")])
def test_saturation_pressure_is_none_outside_iapws_range(temperature_k) -> None:
    assert water_saturation_pressure_pa(temperature_k) is None


def test_four_pressure_fields_are_reported_separately_and_not_summed() -> None:
    fields = build_pressure_fields(_inp())
    assert fields["static_absolute"]["solver_pa"] == 101325.0
    assert fields["acoustic_amplitude"]["pa"] == 2.0e5
    assert fields["internal_gas"]["initial_pa"] == pytest.approx(101325.0 + 14560.0)
    assert fields["vapor"]["value_pa"] == pytest.approx(26.39e5, rel=1e-3)
    assert "total_pressure" not in fields


def test_two_bar_drive_is_not_a_static_pressure() -> None:
    fields = build_pressure_fields(_inp(acoustic_amplitude_pa=2.0e5))
    assert fields["static_absolute"]["declared_pa"] is None
    assert fields["static_absolute"]["solver_pa"] != fields["acoustic_amplitude"]["pa"]


def test_temperature_reference_states_what_the_scalar_refers_to() -> None:
    reference = build_pressure_fields(_inp())["temperature_reference"]
    assert reference["value_k"] == 500.0
    assert reference["host_temperature_modelled"] is False
    assert "liquid" in reference["refers_to"]
    assert reference["declared_scope"] is None


def test_phase_is_unknown_when_scope_and_static_pressure_are_undeclared() -> None:
    phase = build_pressure_fields(_inp())["phase"]
    assert phase["classification"] == PHASE_UNKNOWN
    assert "temperature_scope_not_declared" in phase["reasons"]
    assert "static_pressure_not_declared" in phase["reasons"]


def test_phase_is_unknown_for_d2o_even_when_fully_declared() -> None:
    fields = build_pressure_fields(
        _inp(solvent_type="d2o", declared_static_pressure_pa=50e5, temperature_scope="liquid")
    )
    assert fields["vapor"]["value_pa"] is None
    assert fields["vapor"]["h2o_pure_reference_pa"] == pytest.approx(26.39e5, rel=1e-3)
    assert fields["phase"]["classification"] == PHASE_UNKNOWN
    assert any(r.startswith("vapor_pressure_unavailable") for r in fields["phase"]["reasons"])


def test_phase_is_unknown_outside_iapws_temperature_range() -> None:
    fields = build_pressure_fields(
        _inp(ambient_temperature_k=700.0, declared_static_pressure_pa=50e5, temperature_scope="both")
    )
    assert fields["vapor"]["status"] == "temperature_outside_iapws_range"
    assert fields["phase"]["classification"] == PHASE_UNKNOWN


def test_phase_is_unknown_for_an_unrecognised_scope() -> None:
    fields = build_pressure_fields(_inp(declared_static_pressure_pa=50e5, temperature_scope="gas"))
    assert fields["phase"]["classification"] == PHASE_UNKNOWN


@pytest.mark.parametrize(
    "static_bar, expected",
    [(1.0, "liquid_would_boil_below_saturation"), (50.0, "liquid_above_saturation")],
)
def test_declared_phase_compares_static_pressure_with_vapor_pressure(static_bar, expected) -> None:
    fields = build_pressure_fields(
        _inp(declared_static_pressure_pa=static_bar * 1e5, temperature_scope="liquid")
    )
    assert fields["phase"]["classification"] == expected
    assert "host phase is not modelled" in fields["phase"]["scope_note"]


def test_electrolyte_activity_is_flagged_as_not_applied() -> None:
    vapor = build_pressure_fields(_inp(electrolyte_molarity_mol_l=0.5))["vapor"]
    assert vapor["electrolyte_activity_applied"] is False
    assert vapor["status"] == "pure_solvent_reference_electrolyte_activity_not_applied"
