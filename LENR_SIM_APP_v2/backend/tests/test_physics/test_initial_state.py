"""Review 06 §01 — engine-only zero-drive initial-state diagnostic."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.physics_engine.bubble_lattice_interaction import (
    BubbleLatticeInteraction,
    BubbleParameters,
    LatticeParameters,
)
from app.physics_engine.initial_state import (
    DIAGNOSTIC_SCHEMA,
    FIELD_ASSUMPTIONS,
    HONESTY_NOTE,
    HTTP_DRIVING_PRESSURE_FLOOR_BAR,
    evaluate_zero_drive_cases,
    run_zero_drive_diagnostic,
)

pytestmark = pytest.mark.physics


@pytest.fixture(scope="module")
def zero_drive() -> dict:
    return evaluate_zero_drive_cases(
        initial_radius_m=10e-6,
        ambient_temperature_k=300.0,
        frequency_hz=20e3,
    )


def test_schema_and_honesty_labels(zero_drive: dict) -> None:
    assert zero_drive["schema"] == DIAGNOSTIC_SCHEMA
    assert zero_drive["engine_only"] is True
    assert zero_drive["acoustic_amplitude_pa"] == 0.0
    assert zero_drive["http_driving_pressure_floor_bar"] == HTTP_DRIVING_PRESSURE_FLOOR_BAR
    assert zero_drive["http_floor_unchanged"] is True
    assert HONESTY_NOTE in zero_drive["note"]
    assert "code assumptions" in zero_drive["note"].lower() or "code_assumption" in str(
        zero_drive["field_assumptions"]
    )
    for key in ("scaling", "sign", "permittivity"):
        assert zero_drive["field_assumptions"][key]["label"] == "code_assumption"
        assert FIELD_ASSUMPTIONS[key]["label"] == "code_assumption"


def test_review06_hand_check_shipped_state(zero_drive: dict) -> None:
    shipped = zero_drive["cases"]["shipped_state"]
    assert shipped["P_gas_pa"] == pytest.approx(115885.0, abs=0.5)
    assert shipped["P_infinity_pa"] == pytest.approx(101325.0, abs=0.5)
    assert shipped["P_surface_pa"] == pytest.approx(14560.0, abs=0.5)
    assert shipped["P_viscous_pa"] == pytest.approx(0.0, abs=1e-12)
    assert shipped["P_electric_pa"] == pytest.approx(44270.94, abs=0.05)
    assert shipped["net_drive_pa"] == pytest.approx(44270.94, abs=0.05)
    assert shipped["rp_acceleration_m_s2"] == pytest.approx(4.436e6, rel=1e-3)


def test_no_field_cancels_at_rest(zero_drive: dict) -> None:
    no_field = zero_drive["cases"]["no_field"]
    assert no_field["double_layer_field_v_m"] == 0.0
    assert no_field["P_electric_pa"] == pytest.approx(0.0, abs=1e-12)
    assert no_field["net_drive_pa"] == pytest.approx(0.0, abs=1e-9)
    assert no_field["rp_acceleration_m_s2"] == pytest.approx(0.0, abs=1e-6)


def test_rebalanced_inventory_cancels_with_field(zero_drive: dict) -> None:
    rebalanced = zero_drive["cases"]["rebalanced_gas_inventory"]
    shipped = zero_drive["cases"]["shipped_state"]
    assert rebalanced["kind"] == "hypothetical_rebalanced_gas_inventory"
    assert rebalanced["P_electric_pa"] == pytest.approx(shipped["P_electric_pa"])
    assert rebalanced["P_gas_pa"] == pytest.approx(
        shipped["P_gas_pa"] - shipped["P_electric_pa"], abs=1e-6
    )
    assert rebalanced["net_drive_pa"] == pytest.approx(0.0, abs=1e-6)
    assert rebalanced["rp_acceleration_m_s2"] == pytest.approx(0.0, abs=1e-6)
    assert 0.0 < rebalanced["inventory_scale_vs_shipped"] < 1.0


def test_production_defaults_unchanged_by_diagnostic() -> None:
    """Diagnostic must not mutate shipped BubbleParameters defaults."""
    before = BubbleParameters()
    assert before.driving_pressure == pytest.approx(1.5e5)
    assert before.double_layer_field == pytest.approx(1e8)
    run_zero_drive_diagnostic(before, LatticeParameters.for_material("palladium"))
    after = BubbleParameters()
    assert after.driving_pressure == pytest.approx(1.5e5)
    assert after.double_layer_field == pytest.approx(1e8)
    # Caller instance is not rewritten either.
    assert before.driving_pressure == pytest.approx(1.5e5)


def test_http_driving_pressure_floor_remains_0_1_bar() -> None:
    """Public API floor stays 0.1 bar; Pa = 0 is engine-only."""
    from app.api.routes.unified_simulation import BubbleConfig

    assert HTTP_DRIVING_PRESSURE_FLOOR_BAR == pytest.approx(0.1)
    driving = BubbleConfig.model_fields["driving_pressure_bar"]
    ge_constraint = None
    for meta in driving.metadata:
        ge_constraint = getattr(meta, "ge", ge_constraint)
    assert ge_constraint == pytest.approx(0.1)

    with pytest.raises(ValidationError):
        BubbleConfig(driving_pressure_bar=0.0)
    with pytest.raises(ValidationError):
        BubbleConfig(driving_pressure_bar=0.09)
    ok = BubbleConfig(driving_pressure_bar=0.1)
    assert ok.driving_pressure_bar == pytest.approx(0.1)


def test_shipped_rest_matches_pressure_terms_directly() -> None:
    bubble = BubbleParameters(
        initial_radius=10e-6,
        driving_pressure=0.0,
        frequency=20e3,
        ambient_temperature=300.0,
    )
    model = BubbleLatticeInteraction(bubble, LatticeParameters.for_material("palladium"))
    terms = model.pressure_terms(bubble.initial_radius, 0.0, 0.0)
    diagnostic = evaluate_zero_drive_cases(
        initial_radius_m=10e-6,
        ambient_temperature_k=300.0,
    )
    shipped = diagnostic["cases"]["shipped_state"]
    assert shipped["P_gas_pa"] == pytest.approx(terms["P_gas"])
    assert shipped["P_electric_pa"] == pytest.approx(terms["P_electric"])
