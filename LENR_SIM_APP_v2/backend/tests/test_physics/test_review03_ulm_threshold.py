"""Review 03 P0-04: shared ULM threshold, log-space channel factor, named power Q.

Independent side: ``review03_reference_values`` (CODATA via scipy, no ``app``
imports). Bookkeeping only: the mass enhancement stays a speculative scenario
input, EQ-OPEN-EC-01 stays OPEN and ``lenr_proved`` stays false.
"""

from __future__ import annotations

import json
import math

import pytest
from scipy import constants as const

from app.physics.weak_interaction import (
    THRESHOLD_ELECTRON_MEV,
    ULM_MASS_THRESHOLD,
    WEAK_CROSS_SECTION_ENERGY_BASIS,
    boltzmann_ec_factor,
    is_ulm_mass_sufficient,
    ulm_channel_factor,
)
from app.physics_engine.open_question_details import (
    ElectronCaptureQuestionInput,
    build_electron_capture_question,
)
from app.physics_engine.theories.widom_larsen import BETA_0_WL_2006, WidomLarsenTheory
from app.physics_engine.unified_lenr_model.config import SimulationConfig
from app.physics_engine.unified_lenr_model.power_q_channel import (
    POWER_Q_DD_HE4_PROXY,
    POWER_Q_TSC_4D,
)
from app.physics_engine.unified_lenr_model.reaction_rate_engine import (
    compute_reaction_rate,
    compute_three_body_rate,
    compute_trapped_state_rate,
)
from tests.test_formalization.test_lean_python_agreement import LEAN_DIR
from tests.test_physics import review03_reference_values as ref

pytestmark = pytest.mark.physics

LEAN_NBODY = LEAN_DIR / "NBody.lean"

BETA_CASES = {
    "below": ref.ulm_threshold_ratio() - 1e-5,
    "at": ref.ulm_threshold_ratio(),
    "above": ref.ulm_threshold_ratio() + 1e-5,
    "beta_3": 3.0,
}


def _cfg(temperature: float = 380.0) -> SimulationConfig:
    return SimulationConfig(temperature=temperature, loading_ratio=0.9)


def _wl(beta: float):
    return WidomLarsenTheory().calculate(
        {"temperature": 300.0, "loading_ratio": 0.9, "electron_density": 6.8e28},
        {"electron_mass_renormalization": beta},
    )


def _log10_boltzmann(temperature_k: float) -> float:
    return -THRESHOLD_ELECTRON_MEV * 1e6 * const.e / (const.k * temperature_k) / math.log(10.0)


# --- One constants-derived threshold ---------------------------------------


def test_total_mass_threshold_is_mn_minus_mp_over_me() -> None:
    assert ULM_MASS_THRESHOLD.total_mass_ratio == pytest.approx(ref.ulm_threshold_ratio(), rel=1e-12)
    assert ULM_MASS_THRESHOLD.total_mass_ratio == pytest.approx(ref.ULM_THRESHOLD_RATIO, abs=1e-6)
    assert ULM_MASS_THRESHOLD.total_mass_ratio < ref.REJECTED_THRESHOLD_RATIO - 0.99


def test_added_mass_threshold_and_rest_energy_deficit() -> None:
    added = (ref.M_N - ref.M_P - ref.M_E) / ref.M_E
    deficit_mev = (ref.M_N - ref.M_P - ref.M_E) * const.c**2 / (1e6 * const.e)
    assert ULM_MASS_THRESHOLD.added_mass_ratio == pytest.approx(added, rel=1e-12)
    assert ULM_MASS_THRESHOLD.added_mass_ratio == pytest.approx(
        ULM_MASS_THRESHOLD.total_mass_ratio - 1.0, rel=1e-12
    )
    assert ULM_MASS_THRESHOLD.rest_energy_deficit_mev == pytest.approx(deficit_mev, rel=1e-12)
    assert ULM_MASS_THRESHOLD.rest_energy_deficit_mev == pytest.approx(0.78233, abs=1e-5)
    # The Lean-pinned 0.782 MeV is the same deficit rounded to keV.
    assert round(ULM_MASS_THRESHOLD.rest_energy_deficit_mev, 3) == THRESHOLD_ELECTRON_MEV


def test_engine_widom_larsen_and_q4_share_the_threshold() -> None:
    engine = compute_three_body_rate(_cfg()).provenance["mass_threshold_ratio"]
    q4 = build_electron_capture_question(
        ElectronCaptureQuestionInput(rate_provenance={}, mode="three_body")
    )["mass_renormalization_threshold_mstar_over_me"]
    assert engine == BETA_0_WL_2006 == q4 == ULM_MASS_THRESHOLD.total_mass_ratio
    assert _wl(4.0).observables["mass_threshold_ratio"] == engine


@pytest.mark.parametrize("case", sorted(BETA_CASES))
def test_mass_sufficient_agrees_across_engine_wl_and_q4(case: str) -> None:
    beta = BETA_CASES[case]
    expected = ref.ulm_mass_sufficient(beta)
    assert is_ulm_mass_sufficient(beta) is expected
    engine = compute_three_body_rate(_cfg(), mass_renormalization=beta).provenance
    assert engine["mass_sufficient"] == float(expected)
    assert _wl(beta).observables["mass_sufficient"] == float(expected)
    q4 = build_electron_capture_question(
        ElectronCaptureQuestionInput(
            rate_provenance={"mass_renormalization": beta}, mode="three_body"
        )
    )
    assert q4["mass_renormalization_threshold_met"] is expected
    assert q4["status"] == "OPEN"


def test_beta_three_opens_the_channel_that_the_old_threshold_closed() -> None:
    assert 3.0 < ref.REJECTED_THRESHOLD_RATIO
    prov = compute_three_body_rate(_cfg(), mass_renormalization=3.0).provenance
    assert prov["channel_factor_status"] == "threshold_met"
    assert prov["channel_factor"] == 1.0


def test_lean_ulm_gate_is_the_floor_of_the_python_threshold() -> None:
    assert "253 ≤ mStarHundredths" in LEAN_NBODY.read_text(encoding="utf-8")
    assert math.floor(ULM_MASS_THRESHOLD.total_mass_ratio * 100) == 253


# --- Log value and status instead of the -700 clamp -------------------------


def test_sub_threshold_channel_keeps_log_value_and_underflow_status() -> None:
    below = compute_three_body_rate(_cfg(), mass_renormalization=BETA_CASES["below"])
    opened = compute_three_body_rate(_cfg(), mass_renormalization=4.0)
    prov = below.provenance
    assert prov["channel_factor_status"] == "underflow"
    assert prov["log10_channel_factor"] == pytest.approx(_log10_boltzmann(380.0), rel=1e-12)
    assert prov["log10_channel_factor"] < -700.0 / math.log(10.0)
    assert below.rate_per_m3_s == 0.0
    assert prov["rate_value_status"] == "underflow"
    assert prov["log10_rate_per_m3_s"] == pytest.approx(
        opened.provenance["log10_rate_per_m3_s"] + prov["log10_channel_factor"], rel=1e-12
    )
    assert opened.provenance["log10_rate_per_m3_s"] == pytest.approx(
        math.log10(opened.rate_per_m3_s), rel=1e-12
    )


def test_old_exp_minus_700_floor_is_gone() -> None:
    prov = compute_three_body_rate(_cfg(1e7), mass_renormalization=2.0).provenance
    assert prov["channel_factor"] < math.exp(-700.0)
    assert prov["log10_channel_factor"] == pytest.approx(_log10_boltzmann(1e7), rel=1e-12)


def test_hot_sub_threshold_channel_is_finite_and_matches_its_log() -> None:
    prov = compute_three_body_rate(_cfg(1e9), mass_renormalization=2.0).provenance
    assert prov["channel_factor_status"] == "boltzmann_suppressed"
    assert prov["channel_factor"] == pytest.approx(10.0 ** prov["log10_channel_factor"], rel=1e-9)
    assert prov["rate_value_status"] == "finite"


def test_zero_temperature_is_an_exact_zero_not_a_log() -> None:
    factor = boltzmann_ec_factor(0.0)
    assert (factor.value, factor.log_value, factor.status) == (0.0, None, "exact_zero")
    opened = ulm_channel_factor(4.0, 0.0)
    assert (opened.value, opened.status) == (1.0, "threshold_met")


def test_widom_larsen_reports_log_boltzmann_and_status() -> None:
    result = _wl(4.0)
    assert result.observables["boltzmann_suppression"] == 0.0
    assert result.observables["log10_boltzmann_suppression"] == pytest.approx(
        _log10_boltzmann(300.0), rel=1e-12
    )
    assert result.provenance["boltzmann_suppression_status"] == "underflow"


def test_sub_threshold_result_is_strict_json() -> None:
    res = compute_three_body_rate(_cfg(), mass_renormalization=2.0)
    json.dumps(res.as_dict(), allow_nan=False)


# --- Fixed 1 MeV cross-section is a labelled scenario assumption -------------


def test_fixed_weak_cross_section_energy_is_labelled() -> None:
    prov = compute_three_body_rate(_cfg()).provenance
    assert prov["weak_cross_section_energy_eV"] == 1e6
    assert prov["weak_cross_section_energy_basis"] == WEAK_CROSS_SECTION_ENERGY_BASIS
    wl = _wl(4.0)
    assert wl.author_equations_vs_simulator_approximations["weak_cross_section_energy_eV"] == (
        WEAK_CROSS_SECTION_ENERGY_BASIS
    )
    names = {p["name"] for p in wl.free_or_fitted_parameters}
    assert "weak_cross_section_energy_eV" in names


# --- Explicit Q channel for the power falsifier -----------------------------


@pytest.mark.parametrize(
    "compute", [compute_trapped_state_rate, compute_three_body_rate], ids=["trapped", "three"]
)
def test_power_falsifier_q_channel_is_explicit(compute) -> None:
    proxy = compute(_cfg())
    four_d = compute(_cfg(), power_q_channel=POWER_Q_TSC_4D)
    p, f = proxy.provenance, four_d.provenance
    assert p["power_q_channel"] == POWER_Q_DD_HE4_PROXY and p["power_q_MeV"] == 23.8
    assert f["power_q_channel"] == POWER_Q_TSC_4D and f["power_q_MeV"] == 47.6
    assert p["power_density_W_m3"] == pytest.approx(
        proxy.rate_per_m3_s * ref.q_joules(23.8), rel=1e-12
    )
    assert f["power_density_W_m3"] == pytest.approx(2.0 * p["power_density_W_m3"], rel=1e-3)
    assert proxy.rate_per_m3_s == four_d.rate_per_m3_s


def test_events_per_watt_match_review03_section4() -> None:
    assert 1.0 / ref.q_joules(47.6) == pytest.approx(1.311e11, rel=1e-3)
    assert 1.0 / ref.q_joules(23.8) == pytest.approx(2.62e11, rel=2e-3)


def test_dispatcher_forwards_q_channel_and_rejects_unknown() -> None:
    res = compute_reaction_rate(
        _cfg(), 1.0, mode="trapped_state", power_q_channel=POWER_Q_TSC_4D
    )
    assert res.provenance["power_q_channel"] == POWER_Q_TSC_4D
    with pytest.raises(ValueError, match="power_q_channel"):
        compute_three_body_rate(_cfg(), power_q_channel="dd_he3_n")


# --- Honesty locks ----------------------------------------------------------


def test_threshold_fix_keeps_tiers_and_open_status() -> None:
    wl = _wl(3.0)
    assert wl.claim_tier == "speculative_exploratory"
    assert wl.empirical_support == "speculative"
    assert wl.provenance["eq_open_ec_01"] == "OPEN"
    assert wl.provenance["lenr_proved"] is False
    assert compute_three_body_rate(_cfg(), mass_renormalization=3.0).claim_tier == (
        "speculative_exploratory"
    )
