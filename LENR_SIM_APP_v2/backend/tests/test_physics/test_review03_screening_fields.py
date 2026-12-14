"""Review 03 P0-05: separated screening fields, expansion parameter, omission status.

Physical, presentation and scenario fields are independent; U_e/E is the
expansion parameter, not an error bound; the bubble-lattice identity safeguard
stays and its omission is propagated. Does not close EQ-OPEN-* or set
lenr_proved; no claim tier changes.
"""

from __future__ import annotations

import math

import pytest
from scipy import constants as const

from app.physics_engine.bubble_lattice_interaction import (
    BubbleLatticeInteraction,
    BubbleParameters,
    LatticeParameters,
)
from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR
from app.physics_engine.screening_kernel import (
    PHYSICAL_STATUS_COMPUTED,
    PHYSICAL_STATUS_OMITTED_NOT_LICENSED,
    PHYSICAL_STATUS_OMITTED_OVERFLOW,
    applied_screening_factor,
    compute_screening_enhancement,
    screening_omission_annotation,
)
from tests.test_physics import review03_reference_values as ref

pytestmark = pytest.mark.physics


def _temperature_for_mean_energy(energy_ev: float) -> float:
    return energy_ev * const.e / (1.5 * const.k)


def _at(energy_ev: float, u_e_ev: float, **kwargs) -> dict:
    return compute_screening_enhancement(
        temperature_k=_temperature_for_mean_energy(energy_ev),
        screening_potential_ev=u_e_ev,
        **kwargs,
    )


class TestSeparatedFields:
    @pytest.mark.parametrize("ceiling", [10.0, 1e3, MAX_ENHANCEMENT_FACTOR, 1e9])
    def test_chart_ceiling_leaves_physical_value_invariant(self, ceiling: float) -> None:
        reference = _at(10.0, 0.95)
        result = _at(10.0, 0.95, ceiling=ceiling)
        assert result["physical_status"] == PHYSICAL_STATUS_COMPUTED
        assert result["physical_log10_enhancement"] == pytest.approx(6.4776, abs=1e-4)
        assert result["physical_enhancement"] == pytest.approx(reference["physical_enhancement"])
        assert result["physical_enhancement"] == pytest.approx(3.0032e6, rel=1e-4)
        assert result["presentation_ceiling"] == ceiling
        assert result["enhancement"] == pytest.approx(min(result["physical_enhancement"], ceiling))
        assert result["scenario_max_enhancement"] == MAX_ENHANCEMENT_FACTOR

    def test_scenario_constraint_is_reported_not_applied(self) -> None:
        result = _at(10.0, 0.95)
        assert result["physical_exceeds_scenario_max"] is True
        assert result["physical_enhancement"] > MAX_ENHANCEMENT_FACTOR
        assert result["enhancement"] == MAX_ENHANCEMENT_FACTOR
        below = _at(100.0, 9.9)
        assert below["physical_exceeds_scenario_max"] is False

    def test_unlicensed_keeps_sensitivity_log_but_no_physical_value(self) -> None:
        result = compute_screening_enhancement(temperature_k=300.0, material="palladium")
        assert result["physical_status"] == PHYSICAL_STATUS_OMITTED_NOT_LICENSED
        assert result["physical_enhancement"] is None
        assert result["physical_log10_enhancement"] is None
        assert result["physical_exceeds_scenario_max"] is None
        assert result["log10_enhancement_raw"] > 5.0
        assert applied_screening_factor(result) == 1.0

    def test_licensed_overflow_is_omitted_with_finite_log(self) -> None:
        result = _at(1e-3, 1e-4)
        assert result["accuracy_licensed"] is True
        assert result["exponent_raw"] > 709.0
        assert result["physical_status"] == PHYSICAL_STATUS_OMITTED_OVERFLOW
        assert result["physical_enhancement"] is None
        assert math.isfinite(result["physical_log10_enhancement"])
        assert result["physical_exceeds_scenario_max"] is True
        assert applied_screening_factor(result) == 1.0


class TestBoundarySet:
    @pytest.mark.parametrize(("u_e", "energy"), ref.UE_E_BOUNDARY_SET)
    def test_kernel_status_and_expansion_parameter(self, u_e: float, energy: float) -> None:
        result = _at(energy, u_e)
        x = u_e / energy
        licensed = ref.ue_over_e_licensed(u_e, energy)
        assert result["accuracy_licensed"] is licensed
        if not licensed:
            assert result["expansion_parameter"] is None
            assert result["physical_status"] == PHYSICAL_STATUS_OMITTED_NOT_LICENSED
            return
        eta = ref.sommerfeld_eta(
            result["thermal_energy_ev"], z1=1, z2=1, m1_kg=2.014 * const.u, m2_kg=2.014 * const.u
        )
        assert result["expansion_parameter"] == pytest.approx(x, abs=1e-15)
        assert result["physical_status"] == PHYSICAL_STATUS_COMPUTED
        assert result["physical_log10_enhancement"] == pytest.approx(
            ref.log_penetration_ratio_linear(eta, x) / math.log(10.0), rel=1e-9, abs=1e-15
        )


class TestTruncationProbe:
    def test_expansion_parameter_is_not_an_error_bound(self) -> None:
        probe = ref.TRUNCATION_PROBE
        result = _at(probe["energy_ev"], probe["u_e_ev"])
        x = result["expansion_parameter"]
        eta = result["sommerfeld_parameter"]
        truncation = ref.truncation_relative_difference(eta, x)
        assert x == pytest.approx(0.099)
        assert truncation == pytest.approx(0.4011, abs=2e-4)
        assert truncation > 4.0 * x
        assert "declared_approximation_relative_error" not in result

    def test_truncation_leading_order_is_three_quarters_pi_eta_x_squared(self) -> None:
        eta, x = 15.8036, 1e-3
        delta = ref.log_penetration_ratio_linear(eta, x) - ref.log_penetration_ratio_shifted(eta, x)
        assert delta == pytest.approx(0.75 * math.pi * eta * x**2, rel=2e-3)


class TestPublicBoundary:
    @pytest.mark.parametrize(
        "kwargs",
        [
            {"temperature_k": 1000.0, "mass_amu": 0.0},
            {"temperature_k": 1000.0, "mass_amu": math.nan},
            {"temperature_k": 1000.0, "z1": -1},
            {"temperature_k": 1000.0, "ceiling": 0.0},
            {"temperature_k": 1000.0, "ceiling": math.inf},
            {"temperature_k": 1000.0, "screening_potential_ev": math.nan},
        ],
        ids=["zero_mass", "nan_mass", "neg_z", "zero_ceiling", "inf_ceiling", "nan_ue"],
    )
    def test_rejects_invalid_inputs(self, kwargs: dict) -> None:
        with pytest.raises(ValueError):
            compute_screening_enhancement(**kwargs)

    def test_zero_temperature_and_zero_potential_are_valid(self) -> None:
        cold = compute_screening_enhancement(temperature_k=0.0)
        assert cold["physical_status"] == PHYSICAL_STATUS_OMITTED_NOT_LICENSED
        bare = _at(100.0, 0.0)
        assert bare["physical_enhancement"] == 1.0
        assert bare["expansion_parameter"] == 0.0


class TestOmissionPropagation:
    def test_bubble_lattice_identity_when_omitted(self) -> None:
        model = BubbleLatticeInteraction(BubbleParameters(), LatticeParameters.for_material("palladium"))
        breakdown = model._calculate_enhancement_breakdown(
            temperature=300.0, pressure=1.0e5, electric_field=0.0, compression=1.0
        )
        assert breakdown["screening"] == 1.0
        annotation = screening_omission_annotation(model._screening_report(300.0))
        assert annotation == {
            "physical_status": PHYSICAL_STATUS_OMITTED_NOT_LICENSED,
            "entered_product": False,
            "applied_value": 1.0,
            "physical_log10_enhancement": None,
        }

    def test_bubble_lattice_applies_uncapped_physical_when_licensed(self) -> None:
        lattice = LatticeParameters(host_material="palladium", screening_potential=1.0)
        model = BubbleLatticeInteraction(BubbleParameters(), lattice)
        temperature = _temperature_for_mean_energy(10.0)
        report = model._screening_report(temperature)
        breakdown = model._calculate_enhancement_breakdown(
            temperature=temperature, pressure=1.0e5, electric_field=0.0, compression=1.0
        )
        assert report["physical_status"] == PHYSICAL_STATUS_COMPUTED
        assert breakdown["screening"] == pytest.approx(report["physical_enhancement"])
        assert breakdown["screening"] > MAX_ENHANCEMENT_FACTOR
        assert breakdown["total"] <= MAX_ENHANCEMENT_FACTOR

    def test_instantaneous_enhancement_carries_screening_status(self) -> None:
        model = BubbleLatticeInteraction(BubbleParameters(), LatticeParameters.for_material("palladium"))
        instant = model.calculate_instantaneous_enhancement(0.5)
        assert instant["screening"]["entered_product"] is False
        assert instant["screening"]["applied_value"] == 1.0

    def test_api_saturation_cell_reports_omission(self) -> None:
        from fastapi.testclient import TestClient

        from app.main import app

        payload = {
            "bubble": {
                "initial_radius_um": 10.0,
                "driving_pressure_bar": 1.5,
                "frequency_khz": 20.0,
                "ambient_temperature_k": 298.0,
            },
            "material": {"host_material": "palladium", "reactant": "deuterium"},
            "lattice": {"loading_ratio": 0.9},
            "num_cycles": 2,
        }
        data = TestClient(app).post("/api/unified/bubble-lattice", json=payload).json()
        cell = data["peak_conditions"]["enhancement_breakdown"]["saturation"]["mechanisms"][
            "screening"
        ]
        assert cell["physical_status"] == PHYSICAL_STATUS_OMITTED_NOT_LICENSED
        assert cell["entered_product"] is False
        assert cell["applied_value"] == 1.0
        provenance = data["collapse_results"]["mechanism_provenance"]["screening"]
        assert provenance["physical_status"] == PHYSICAL_STATUS_OMITTED_NOT_LICENSED
        assert provenance["expansion_parameter"] is None
        assert "declared_approximation_relative_error" not in provenance
        assert provenance["presentation_ceiling"] == MAX_ENHANCEMENT_FACTOR
        assert provenance["scenario_max_enhancement"] == MAX_ENHANCEMENT_FACTOR

    def test_unified_wrapper_propagates_status(self) -> None:
        from app.physics_engine.unified_lenr_model.config import SimulationConfig
        from app.physics_engine.unified_lenr_model.screening import (
            calculate_electron_screening,
        )

        result = calculate_electron_screening(SimulationConfig(temperature=300.0))
        assert result.value == 1.0
        assert result.parameters["physical_status"] == PHYSICAL_STATUS_OMITTED_NOT_LICENSED
        assert result.parameters["expansion_parameter"] is None
