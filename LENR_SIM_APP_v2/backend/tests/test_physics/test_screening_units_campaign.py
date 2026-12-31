"""Screening license, Gamow log, pair-factor units, and campaign input records."""
from __future__ import annotations

import math

import pytest

from app.campaign.literature import iter_literature_baseline_cells
from app.campaign.runner import campaign_input_record
from app.physics_engine.many_body.branching_model import (
    detector_gamma_ul_log10,
    detector_neutron_ul_log10,
)
from app.physics_engine.theories.electron_screening import ElectronScreeningTheory
from app.physics_engine.theories.quantum_tunneling_theory import QuantumTunnelingTheory
from app.physics_engine.unified_lenr_model.reaction_spec import DD_SPEC

pytestmark = pytest.mark.physics


def test_unlicensed_screening_is_omitted_from_composition() -> None:
    contribution = ElectronScreeningTheory().calculate(
        {
            "temperature": 300.0,
            "electron_density": 6.8e28,
            "host_material": "nickel",
        }
    )
    assert contribution.enhancement_factor == 1.0
    assert contribution.reaction_rate_modifier == 1.0
    assert contribution.observables["physical_status"] == "omitted_not_licensed"
    assert contribution.observables["host_material"] == "nickel"
    assert contribution.observables["rydberg_applied"] is False
    assert contribution.confidence == 0.0


def test_gamow_log_stays_finite_without_exponent_clamp() -> None:
    contribution = QuantumTunnelingTheory().calculate({"temperature": 300.0})
    exponent = contribution.observables["gamow_exponent"]
    assert exponent > 700.0
    assert contribution.observables["log10_gamow_probability"] == pytest.approx(
        -exponent / math.log(10.0)
    )
    assert contribution.observables["gamow_value_status"] == "underflow"
    assert contribution.observables["gamow_probability"] == 0.0


def test_pair_factor_matches_deprecated_alias() -> None:
    n = 2.0e20
    assert DD_SPEC.pair_factor_m_minus_6(n, n) == DD_SPEC.pair_density_m3(n, n)
    assert DD_SPEC.as_dict()["pair_factor_unit"] == "m^-6"


def test_positive_efficiency_still_yields_a_limit() -> None:
    assert detector_gamma_ul_log10(1e-3, 1.0, 1e11) is not None
    assert detector_neutron_ul_log10(1e-6, 1.0, 1e6) == -12.0


def test_campaign_record_keeps_zero_loading_and_names_defaults() -> None:
    record = campaign_input_record(
        {
            "temperature": 5000.0,
            "loading_ratio": 0.0,
            "host_material": "palladium",
            "reactant": "deuterium",
        }
    )
    assert record["used"]["loading_ratio"] == 0.0
    assert record["used"]["temperature_k"] == 2000.0
    assert "temperature_clamped" in record["notes"]
    assert "loading_defaulted_to_0.9" not in record["notes"]


def test_literature_cells_pass_pressure_and_mark_assumed_loading() -> None:
    cells = list(iter_literature_baseline_cells())
    assert cells
    assert all("pressure" in cell for cell in cells)
    assumed = [cell for cell in cells if cell["loading_assumed"]]
    assert assumed
    assert all(cell["loading_ratio"] == 0.9 for cell in assumed)
