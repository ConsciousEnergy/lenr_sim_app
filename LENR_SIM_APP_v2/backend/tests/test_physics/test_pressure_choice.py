"""Review 06 item 9 — versioned enhancement pressure choice, default unchanged."""

from __future__ import annotations

import pytest

from app.physics_engine.bubble_lattice_interaction import (
    BubbleLatticeInteraction,
    BubbleParameters,
    LatticeParameters,
)
from app.physics_engine.pressure_choice import (
    DEFAULT_ENHANCEMENT_PRESSURE_CHOICE,
    PRESSURE_CHOICE_SCHEMA,
    apply_pressure_choice_to_basis,
    build_enhancement_pressure_choice,
    normalize_enhancement_pressure_choice,
    resolve_enhancement_pressure_pa,
)
from app.physics_engine.pressure_trace import (
    analytic_solver_gas_pressure_pa,
    build_pressure_basis,
)

pytestmark = pytest.mark.physics


def _model() -> BubbleLatticeInteraction:
    return BubbleLatticeInteraction(
        BubbleParameters(
            initial_radius=10e-6,
            driving_pressure=1.5e5,
            frequency=20e3,
            ambient_temperature=300.0,
        ),
        LatticeParameters.for_material("palladium"),
    )


def test_default_choice_is_reporting_proxy() -> None:
    assert DEFAULT_ENHANCEMENT_PRESSURE_CHOICE == "reporting_proxy"
    assert normalize_enhancement_pressure_choice(None) == "reporting_proxy"
    assert normalize_enhancement_pressure_choice("GAS_LAW") == "gas_law"
    assert normalize_enhancement_pressure_choice("not-a-choice") == "reporting_proxy"


def test_resolve_default_matches_conditions_proxy() -> None:
    model = _model()
    conditions = model.conditions_at_radius(model.bubble.initial_radius)
    assert resolve_enhancement_pressure_pa(model, conditions) == pytest.approx(
        conditions["pressure"]
    )
    assert resolve_enhancement_pressure_pa(
        model, conditions, "reporting_proxy"
    ) == pytest.approx(101325.0)


def test_resolve_gas_law_uses_solver_polytropic_pressure() -> None:
    model = _model()
    conditions = model.conditions_at_radius(model.bubble.initial_radius)
    gas = analytic_solver_gas_pressure_pa(model, conditions["radius"])
    assert gas == pytest.approx(115885.0, abs=1.0)
    assert resolve_enhancement_pressure_pa(model, conditions, "gas_law") == pytest.approx(
        gas
    )
    assert resolve_enhancement_pressure_pa(model, conditions, "gas_law") != pytest.approx(
        conditions["pressure"]
    )


def test_instantaneous_enhancement_default_numerics_unchanged() -> None:
    model = _model()
    model.simulate_collapse(num_cycles=2, points_per_cycle=1000)
    legacy = model.calculate_instantaneous_enhancement(0.0)
    explicit = model.calculate_instantaneous_enhancement(
        0.0, pressure_choice="reporting_proxy"
    )
    assert legacy["enhancement"] == pytest.approx(explicit["enhancement"], rel=0, abs=0.0)
    assert legacy["enhancement_log10_raw"] == pytest.approx(
        explicit["enhancement_log10_raw"], rel=0, abs=0.0
    )
    assert legacy["conditions"]["pressure"] == pytest.approx(101325.0)
    assert explicit["enhancement_pressure_choice"] == "reporting_proxy"
    assert explicit["enhancement_pressure_pa"] == pytest.approx(101325.0)


def test_instantaneous_enhancement_gas_law_changes_input_not_display_proxy() -> None:
    model = _model()
    model.simulate_collapse(num_cycles=2, points_per_cycle=1000)
    proxy = model.calculate_instantaneous_enhancement(
        0.0, pressure_choice="reporting_proxy"
    )
    gas = model.calculate_instantaneous_enhancement(0.0, pressure_choice="gas_law")
    assert gas["conditions"]["pressure"] == pytest.approx(proxy["conditions"]["pressure"])
    assert gas["enhancement_pressure_pa"] == pytest.approx(115885.0, abs=1.0)
    assert gas["enhancement_pressure_choice"] == "gas_law"
    # Casimir/pressure path depends on absolute Pa; gas law is higher at R0.
    assert gas["enhancement_pressure_pa"] > proxy["enhancement_pressure_pa"]


def test_pressure_basis_reflects_active_choice() -> None:
    default_basis = build_pressure_basis()
    assert default_basis["reporting_proxy"]["enhancement_input"] is True
    assert default_basis["gas_law"]["enhancement_input"] is False
    assert default_basis["enhancement_pressure_choice"] == "reporting_proxy"
    assert default_basis["not_fed_to_enhancement"] is True

    gas_basis = build_pressure_basis(enhancement_pressure_choice="gas_law")
    assert gas_basis["reporting_proxy"]["enhancement_input"] is False
    assert gas_basis["gas_law"]["enhancement_input"] is True
    assert gas_basis["enhancement_pressure_choice"] == "gas_law"
    assert gas_basis["not_fed_to_enhancement"] is True


def test_choice_provenance_block() -> None:
    block = build_enhancement_pressure_choice("gas_law")
    assert block["schema"] == PRESSURE_CHOICE_SCHEMA
    assert block["active"] == "gas_law"
    assert block["default"] == "reporting_proxy"
    assert block["is_default"] is False
    assert "re-baseline" in block["note"]
    default_block = build_enhancement_pressure_choice()
    assert default_block["is_default"] is True
    assert apply_pressure_choice_to_basis({}, "gas_law") == {}
