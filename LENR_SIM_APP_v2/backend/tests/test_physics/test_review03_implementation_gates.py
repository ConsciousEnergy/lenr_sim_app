"""Review 03 P0 test-first gates: implementation vs independent reference.

Reference values come from ``review03_reference_values`` (CODATA via scipy, no
``app`` imports). Gates for known defects are ``xfail(strict=True)`` with
``raises=AssertionError``: they fail today for the stated reason, and turn red
(XPASS) once the fix lands, so the fixing PR must remove the marker. Gates that
already pass are parity guards the fixes must keep.

Owning todos: p0-r3-03-densities, p0-r3-04-ulm-threshold-log-status,
p0-r3-05-screening-fields. No claim tier, EQ-OPEN status or ``lenr_proved``
changes here.
"""

from __future__ import annotations

import dataclasses
import math

import pytest
from scipy import constants as const

from app.physics_engine.screening_kernel import (
    assenbaum_accuracy_licensed,
    compute_screening_enhancement,
    sommerfeld_parameter,
)
from app.physics_engine.theories.widom_larsen import BETA_0_WL_2006, WidomLarsenTheory
from app.physics_engine.unified_lenr_model.config import SimulationConfig
from app.physics_engine.unified_lenr_model.cross_sections import calculate_reaction_rate
from app.physics_engine.unified_lenr_model.reaction_rate_engine import (
    _reactant_number_density,
    compute_three_body_rate,
)
from tests.test_physics import review03_reference_values as ref

pytestmark = pytest.mark.physics


def _gate(todo: str, reason: str) -> pytest.MarkDecorator:
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"{todo}: {reason}")


DENSITY_GATE = _gate("p0-r3-03-densities", "host density inferred as electron_density / Z")
THRESHOLD_GATE = _gate(
    "p0-r3-04-ulm-threshold-log-status",
    "engine threshold is (m_n − m_p + m_e)/m_e ≈ 3.531, not (m_n − m_p)/m_e ≈ 2.531",
)


def _screening_gate(reason: str) -> pytest.MarkDecorator:
    return _gate("p0-r3-05-screening-fields", reason)


def _pd_config(**kwargs) -> SimulationConfig:
    return SimulationConfig(loading_ratio=0.9, **{"temperature": 320.0, **kwargs})


def _temperature_for_mean_energy(energy_ev: float) -> float:
    return energy_ev * const.e / (1.5 * const.k)


# --- Densities (Review 03 P0-03) -------------------------------------------


@DENSITY_GATE
def test_engine_host_site_density_matches_fcc_reference() -> None:
    cfg = _pd_config()
    n_host = _reactant_number_density(cfg) / cfg.loading_ratio
    assert cfg.host_material.lattice_constant == ref.PD_LATTICE_CONSTANT_M
    assert n_host == pytest.approx(ref.fcc_site_density(ref.PD_LATTICE_CONSTANT_M), rel=1e-3)


@DENSITY_GATE
def test_engine_host_site_density_matches_bulk_density_reference() -> None:
    cfg = _pd_config()
    n_host = _reactant_number_density(cfg) / cfg.loading_ratio
    n_bulk = ref.molar_number_density(ref.PD_DENSITY_KG_M3, ref.PD_MOLAR_MASS_KG_MOL)
    assert n_host == pytest.approx(n_bulk, rel=5e-3)


@DENSITY_GATE
def test_doubling_mobile_electrons_leaves_host_count_unchanged() -> None:
    base = _pd_config(temperature=1e7)
    doubled = _pd_config(temperature=1e7)
    doubled.host_material = dataclasses.replace(
        base.host_material, electron_density=2.0 * base.host_material.electron_density
    )
    assert _reactant_number_density(doubled) == pytest.approx(_reactant_number_density(base))
    assert calculate_reaction_rate(doubled, 1.0) == pytest.approx(
        calculate_reaction_rate(base, 1.0)
    )


# --- ULM threshold (Review 03 P0-04) ---------------------------------------


def test_widom_larsen_threshold_matches_reference() -> None:
    assert BETA_0_WL_2006 == pytest.approx(ref.ulm_threshold_ratio(), rel=1e-12)


_BETA_CASES = {
    "below": ref.ulm_threshold_ratio() - 1e-5,
    "at": ref.ulm_threshold_ratio(),
    "above": ref.ulm_threshold_ratio() + 1e-5,
    "beta_3": 3.0,
}


@pytest.mark.parametrize("case", sorted(_BETA_CASES))
def test_widom_larsen_mass_sufficient_matches_reference(case: str) -> None:
    beta = _BETA_CASES[case]
    result = WidomLarsenTheory().calculate(
        {"temperature": 300.0, "loading_ratio": 0.9, "electron_density": 6.8e28},
        {"electron_mass_renormalization": beta},
    )
    assert result.observables["mass_sufficient"] == float(ref.ulm_mass_sufficient(beta))


@THRESHOLD_GATE
def test_engine_threshold_ratio_matches_reference() -> None:
    provenance = compute_three_body_rate(_pd_config(), mass_renormalization=3.0).provenance
    assert provenance["mass_threshold_ratio"] == pytest.approx(ref.ULM_THRESHOLD_RATIO, abs=1e-6)


@pytest.mark.parametrize(
    "case",
    [
        "below",
        pytest.param("at", marks=THRESHOLD_GATE),
        pytest.param("above", marks=THRESHOLD_GATE),
        pytest.param("beta_3", marks=THRESHOLD_GATE),
    ],
)
def test_engine_mass_sufficient_matches_reference(case: str) -> None:
    beta = _BETA_CASES[case]
    provenance = compute_three_body_rate(_pd_config(), mass_renormalization=beta).provenance
    assert provenance["mass_sufficient"] == float(ref.ulm_mass_sufficient(beta))


# --- Screening fields (Review 03 P0-05) ------------------------------------


@pytest.mark.parametrize(
    ("pair", "mass_amu"),
    [("p+p", ref.M_P / const.u), ("D+D", ref.M_D / const.u)],
)
def test_kernel_sommerfeld_parameter_matches_reference(pair: str, mass_amu: float) -> None:
    m_kg = mass_amu * const.u
    expected = ref.sommerfeld_eta(0.266, z1=1, z2=1, m1_kg=m_kg, m2_kg=m_kg)
    assert sommerfeld_parameter(0.266, mass_amu=mass_amu) == pytest.approx(expected, rel=1e-9)
    assert sommerfeld_parameter(0.266, mass_amu=mass_amu) == pytest.approx(
        ref.ETA_AT_0266_EV[pair], rel=5e-3
    )


@pytest.mark.parametrize("energy_ev", [10.0, 100.0, 1000.0])
def test_kernel_log_enhancement_is_first_order_pi_eta_x(energy_ev: float) -> None:
    result = compute_screening_enhancement(
        temperature_k=_temperature_for_mean_energy(energy_ev),
        screening_potential_ev=0.099 * energy_ev,
    )
    eta = ref.sommerfeld_eta(
        result["thermal_energy_ev"], z1=1, z2=1, m1_kg=2.014 * const.u, m2_kg=2.014 * const.u
    )
    expected = ref.log_penetration_ratio_linear(eta, result["ue_over_e"])
    assert result["exponent_raw"] == pytest.approx(expected, rel=1e-9)


@pytest.mark.parametrize(("u_e", "energy"), ref.UE_E_BOUNDARY_SET)
def test_accuracy_license_matches_ue_over_e_boundary_set(u_e: float, energy: float) -> None:
    assert assenbaum_accuracy_licensed(u_e, energy) is ref.ue_over_e_licensed(u_e, energy)


@pytest.mark.parametrize(
    ("u_e", "energy"),
    [
        pytest.param(-1.0, 100.0, marks=_screening_gate("negative U_e is licensed")),
        (1.0, 0.0),
        (1.0, -5.0),
        (math.nan, 100.0),
        (1.0, math.inf),
    ],
)
def test_accuracy_license_rejects_invalid_inputs(u_e: float, energy: float) -> None:
    assert assenbaum_accuracy_licensed(u_e, energy) is ref.ue_over_e_licensed(u_e, energy)


def _raises_value_error(**kwargs) -> bool:
    try:
        compute_screening_enhancement(**kwargs)
    except ValueError:
        return True
    return False


@_screening_gate("public boundary clamps or propagates invalid inputs instead of rejecting")
@pytest.mark.parametrize(
    "kwargs",
    [
        {"temperature_k": 1000.0, "screening_potential_ev": -1.0},
        {"temperature_k": 1000.0, "screening_potential_ev": math.inf},
        {"temperature_k": -5.0},
        {"temperature_k": math.nan},
        {"temperature_k": math.inf},
    ],
    ids=["neg_ue", "inf_ue", "neg_t", "nan_t", "inf_t"],
)
def test_kernel_rejects_negative_or_nonfinite_inputs(kwargs: dict) -> None:
    assert _raises_value_error(**kwargs)


def _probe_result(**kwargs) -> dict:
    probe = ref.TRUNCATION_PROBE
    return compute_screening_enhancement(
        temperature_k=_temperature_for_mean_energy(probe["energy_ev"]),
        screening_potential_ev=probe["u_e_ev"],
        **kwargs,
    )


@_screening_gate("physical_enhancement equals the presentation-capped value")
def test_physical_value_invariant_under_presentation_ceiling() -> None:
    default = _probe_result()
    tight = _probe_result(ceiling=10.0)
    assert default["accuracy_licensed"] and tight["accuracy_licensed"]
    assert tight["physical_enhancement"] == pytest.approx(default["physical_enhancement"])


@_screening_gate("U_e/E is reported as declared_approximation_relative_error")
def test_kernel_reports_ue_over_e_as_expansion_parameter() -> None:
    result = _probe_result()
    assert result.get("expansion_parameter") == pytest.approx(
        ref.TRUNCATION_PROBE["u_e_ev"] / ref.TRUNCATION_PROBE["energy_ev"]
    )


@_screening_gate("declared error 0.099 understates the 0.4011 truncation probe")
def test_declared_error_bound_not_below_truncation_probe() -> None:
    result = _probe_result()
    declared = result.get("declared_approximation_relative_error")
    eta = result["sommerfeld_parameter"]
    probe = ref.truncation_relative_difference(eta, result["ue_over_e"])
    assert probe == pytest.approx(ref.TRUNCATION_PROBE["value"], abs=2e-4)
    assert declared is None or declared >= probe
