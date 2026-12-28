"""v0.4.4 clamp, D17 scaling, cap-tie, and group-selection checks."""
from __future__ import annotations

import math

import pytest

from app.physics_engine.gamow_log import (
    linear_gamow_probability,
    log10_gamow_probability,
    log10_gamow_ratio,
)
from app.physics_engine.theory_group_selection import (
    SELECTION_RULE,
    UNCALIBRATED_SCALING_IDS,
)
from app.physics_engine.theory_pipeline import get_default_pipeline
from app.physics_engine.theory_protocol import TheoryContribution
from app.physics_engine.theories.chubb_ion_band import ChubbIonBandTheory
from app.physics_engine.theories.czerski_thermal_spike import CzerskiThermalSpikeTheory
from app.physics_engine.theories.hagelstein_phonon import HagelsteinPhononTheory
from app.physics_engine.theories.iwamura_transmutation import IwamuraTransmutationTheory
from app.physics_engine.theories.kim_bec import KimBECTheory
from app.physics_engine.theories.non_equilibrium_thermo import NonEquilibriumThermoTheory
from app.physics_engine.theories.swartz_nanor import SwartzNanorTheory
from app.physics_engine.theories.takahashi_tsc import TakahashiTSCTheory
from app.physics_engine.theories.vysotskii_ccs import VysotskiiCCSTheory

pytestmark = pytest.mark.unit

STANDARD = {
    "temperature": 300.0,
    "loading_ratio": 0.9,
    "pressure": 101325.0,
    "electron_density": 6.8e28,
    "host_material": "palladium",
}


def test_unclamped_room_temperature_gamow_log_is_finite() -> None:
    exponent = 2.0 * math.pi * 800.0
    linear, status = linear_gamow_probability(exponent)
    assert status == "underflow"
    assert linear == 0.0
    assert math.isfinite(log10_gamow_probability(exponent))
    assert math.isfinite(log10_gamow_ratio(exponent - 10.0, exponent))


@pytest.mark.parametrize(
    "theory",
    [
        KimBECTheory(),
        VysotskiiCCSTheory(),
        ChubbIonBandTheory(),
        TakahashiTSCTheory(),
        IwamuraTransmutationTheory(),
        CzerskiThermalSpikeTheory(),
    ],
)
def test_theory_modules_do_not_clamp_gamow_exponents(theory) -> None:
    conditions = dict(STANDARD)
    if theory.theory_id == "czerski_thermal_spike":
        conditions.update({"beam_energy_kev": 2.0, "host_material": "zirconium"})
    if theory.theory_id == "chubb_ion_band":
        conditions["loading_ratio"] = 0.9
    result = theory.calculate(conditions)
    assert result.is_applicable
    observables = result.observables
    for key, value in observables.items():
        if str(key).endswith("_clamped"):
            assert value == 0.0
        if "gamow_exponent" in str(key) and isinstance(value, (int, float)):
            assert math.isfinite(float(value))
    log_keys = [key for key in observables if str(key).startswith("log10_P_tunnel")]
    assert log_keys
    for key in log_keys:
        assert math.isfinite(float(observables[key]))


@pytest.mark.parametrize("theory_id", sorted(UNCALIBRATED_SCALING_IDS))
def test_d17_scalings_are_labelled_and_keep_uncapped_logs(theory_id: str) -> None:
    modules = {
        "iwamura_transmutation": IwamuraTransmutationTheory(),
        "swartz_nanor": SwartzNanorTheory(),
        "hagelstein_phonon": HagelsteinPhononTheory(),
        "non_equilibrium_thermo": NonEquilibriumThermoTheory(),
    }
    result = modules[theory_id].calculate(
        {**STANDARD, "input_power_W": 1.0, "excess_heat_W": 0.2}
    )
    assert result.observables.get("uncalibrated_scaling") == 1.0
    assert result.observables.get("scaling_is_model_assumption") == 1.0
    assert math.isfinite(float(result.observables["log10_enhancement_raw"]))
    assert result.provenance.get("uncalibrated_scaling") is True
    assert result.provenance.get("primary_composition") is False


def test_d17_modules_do_not_enter_primary_composition() -> None:
    payload = get_default_pipeline().run(STANDARD).to_dict()
    selected = {
        entry["selected_theory"]
        for entry in payload["composition_provenance"]["applied_groups"]
        if entry.get("selected_theory")
    }
    assert selected.isdisjoint(UNCALIBRATED_SCALING_IDS)
    excluded = {
        row["theory_id"]: row["excluded_by"]
        for row in payload["composition_provenance"]["excluded_theories"]
    }
    for theory_id in UNCALIBRATED_SCALING_IDS:
        if theory_id in excluded:
            assert excluded[theory_id] == "uncalibrated_scaling"


def test_pipeline_reports_actual_selection_rule_and_cap_ties() -> None:
    payload = get_default_pipeline().run(STANDARD).to_dict()
    provenance = payload["composition_provenance"]
    for group in provenance["applied_groups"]:
        assert group["rule"] == SELECTION_RULE
        assert "is_tie" in group
    assert provenance["module_saturation"]
    for row in provenance["module_saturation"]:
        if row["is_saturated"]:
            assert row["log10_enhancement_raw"] is None or row["log10_enhancement_raw"] >= 5.0


def test_e08_style_tie_does_not_depend_on_order() -> None:
    pipeline = get_default_pipeline()
    first = [
        TheoryContribution(theory_id="A", theory_name="A", enhancement_factor=10, confidence=0.2),
        TheoryContribution(theory_id="B", theory_name="B", enhancement_factor=4, confidence=0.5),
    ]
    from app.physics_engine import theory_pipeline as tp

    original = dict(tp.THEORY_COMPOSITION_GROUPS)
    try:
        tp.THEORY_COMPOSITION_GROUPS["A"] = "acceptance_tie"
        tp.THEORY_COMPOSITION_GROUPS["B"] = "acceptance_tie"
        left = pipeline._combine_contributions(first, tp.DEFAULT_COMBINATION_RULE)
        right = pipeline._combine_contributions(list(reversed(first)), tp.DEFAULT_COMBINATION_RULE)
    finally:
        tp.THEORY_COMPOSITION_GROUPS.clear()
        tp.THEORY_COMPOSITION_GROUPS.update(original)
    assert left["applied_groups"][0]["is_tie"] is True
    assert right["applied_groups"][0]["is_tie"] is True
    assert left["applied_groups"][0]["tied_theories"] == ["A", "B"]
    assert left["combined_enhancement"] == right["combined_enhancement"]
