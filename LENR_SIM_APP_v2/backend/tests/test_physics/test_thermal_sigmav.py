"""Review 03 P1-06: Maxwellian ⟨σv⟩ in log space against an independent reference.

``maxwellian_reference`` states the integral and its inputs and evaluates it
with mpmath; it has no app imports. The engine integrates the same formula by
trapezoid + log-sum-exp in ln(E/kT). Nothing here says LENR operates.
"""

from __future__ import annotations

import ast
import dataclasses
import math
import sys
from pathlib import Path

import numpy as np
import pytest

from app.physics_engine.unified_lenr_model.config import MaterialProperties, ReactantProperties, SimulationConfig
from app.physics_engine.unified_lenr_model.cross_sections import two_body_rate_terms
from app.physics_engine.unified_lenr_model.reaction_identity import resolve_reaction_identity
from app.physics_engine.unified_lenr_model.reaction_spec import DD_N_HE3_S_FACTOR_RANGE_KEV, DD_SPEC
from app.physics_engine.unified_lenr_model.thermal_sigmav import (
    KEV_BARN_TO_J_M2,
    log_maxwellian_integral,
    maxwellian_sigmav,
    thermal_rate_terms,
)
from tests.test_physics import maxwellian_reference as ref

LOG10_TOL = 1e-9


def _identity(temperature: float = 380.0, **config):
    return resolve_reaction_identity(SimulationConfig(temperature=temperature, loading_ratio=0.9, **config))


def test_reference_module_has_no_app_imports() -> None:
    tree = ast.parse(Path(ref.__file__).read_text(encoding="utf-8"))
    modules = [n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
    modules += [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]
    assert not [m for m in modules if m == "app" or m.startswith("app.")]


@pytest.mark.parametrize("case", [(300.0, 0.0), (1.0e7, 0.0), (380.0, 800.0)])
def test_mpmath_reference_reproduces_its_literal_table(case) -> None:
    assert ref.reference_log10_sigmav(*case) == pytest.approx(ref.REFERENCE_LOG10_SIGMAV[case], abs=LOG10_TOL)


@pytest.mark.parametrize("case", sorted(ref.REFERENCE_LOG10_SIGMAV))
def test_engine_matches_independent_maxwellian(case) -> None:
    temperature, shift_ev = case
    result = maxwellian_sigmav(DD_SPEC, temperature, screening_shift_ev=shift_ev)
    assert result.status in ("finite", "underflow")
    assert result.log10_sigmav_m3_s == pytest.approx(ref.REFERENCE_LOG10_SIGMAV[case], abs=LOG10_TOL)
    assert result.quadrature["log10_step_halving_delta"] < 1e-10
    assert result.quadrature["window_at_grid_edge"] is False


@pytest.mark.parametrize("temperature", [300.0, 380.0, 3000.0])
def test_reference_agrees_with_gamow_peak_saddle_point(temperature: float) -> None:
    """Clayton's τ-expansion is good to O(τ⁻²); τ ≈ 600–2000 here."""
    exact = ref.REFERENCE_LOG10_SIGMAV[(temperature, 0.0)]
    assert ref.saddle_point_log10_sigmav(temperature) == pytest.approx(exact, abs=1e-6)


def test_constant_cross_section_gives_analytic_mean_speed() -> None:
    """∫ x e^(−x) dx = 1, so a constant σ0 gives ⟨σv⟩ = σ0 · sqrt(8kT/(πμ))."""
    sigma0 = 1e-30
    integral = log_maxwellian_integral(lambda x: np.full_like(x, math.log(sigma0)))
    assert integral.ln_value == pytest.approx(math.log(sigma0), abs=1e-12)
    for temperature in (300.0, 1e7):
        speed = maxwellian_sigmav(DD_SPEC, temperature).mean_relative_speed_m_s
        assert speed == pytest.approx(ref.constant_sigma_mean_speed(temperature), rel=1e-12)


def test_gamow_energy_and_peak_match_formula() -> None:
    result = maxwellian_sigmav(DD_SPEC, 320.0)
    assert result.gamow_energy_kev == pytest.approx(ref.gamow_energy_kev(), rel=1e-12)
    assert result.gamow_peak_kev == pytest.approx(ref.gamow_peak_kev(320.0), rel=1e-12)
    assert result.integrand_peak_kev == pytest.approx(result.gamow_peak_kev, rel=0.01)
    lo, hi = result.integrand_window_kev
    assert lo < result.gamow_peak_kev < hi
    # The peak sits ~200 kT up the tail: σ(kT)·v̄ is a single-energy proxy, not ⟨σv⟩.
    assert result.integrand_peak_kev / (8.617333262e-8 * 320.0) > 150.0


def test_neutral_atom_mass_convention_gap_is_quoted() -> None:
    gap = ref.reference_log10_sigmav(300.0, mass_kg=ref.NUCLEAR_MASS_KG) - ref.REFERENCE_LOG10_SIGMAV[(300.0, 0.0)]
    assert gap == pytest.approx(0.0251, abs=5e-4)
    assert DD_SPEC.reduced_mass_kg == pytest.approx(ref.M_D_ATOM_KG / 2, rel=1e-12)


def test_kev_barn_conversion() -> None:
    assert KEV_BARN_TO_J_M2 == pytest.approx(1.602176634e-44, rel=1e-15)
    assert KEV_BARN_TO_J_M2 == ref.KEV_BARN_TO_J_M2


@pytest.mark.parametrize(
    ("temperature", "shift_ev", "status", "extrapolated"),
    [
        (300.0, 0.0, "below_declared_range", True),
        (380.0, 250.0, "below_declared_range", True),
        (380.0, 800.0, "within_declared_range", False),
        (1.16045e8, 0.0, "within_declared_range", False),
    ],
)
def test_s_factor_range_flags(temperature, shift_ev, status, extrapolated) -> None:
    provenance = maxwellian_sigmav(DD_SPEC, temperature, screening_shift_ev=shift_ev).as_provenance()
    assert provenance["s_factor_energy_range_keV"] == list(DD_N_HE3_S_FACTOR_RANGE_KEV) == list(ref.DD_S_FACTOR_RANGE_KEV)
    assert provenance["s_factor_range_status"] == status
    assert provenance["s_factor_extrapolated"] is extrapolated
    assert provenance["s_factor_form"] == "constant_S0"
    assert provenance["s_factor_at_peak_keV_b"] == ref.S0_KEV_B


def test_log_penetration_and_cross_section_are_carried_where_values_underflow() -> None:
    provenance = maxwellian_sigmav(DD_SPEC, 100.0).as_provenance()
    assert provenance["sigmav_status"] == "underflow"
    assert provenance["sigmav_m3_s"] == 0.0
    assert provenance["log10_sigmav_m3_s"] < -400.0
    e_peak_j = provenance["integrand_peak_keV"] * 1e3 * 1.602176634e-19
    assert provenance["log10_cross_section_at_peak_m2"] == pytest.approx(
        math.log10(ref.S0_KEV_B * ref.KEV_BARN_TO_J_M2) - math.log10(e_peak_j) + provenance["log10_penetration_at_peak"],
        abs=1e-9,
    )
    assert provenance["log10_penetration_at_peak"] == pytest.approx(
        -math.sqrt(ref.gamow_energy_kev() / provenance["integrand_peak_keV"]) / math.log(10.0), abs=1e-9
    )
    terms = thermal_rate_terms(_identity(100.0), 100.0, enhancement=1.0)
    assert terms.rate_value_status == "underflow"
    assert terms.rate_per_m3_s == 0.0
    assert terms.log10_rate_per_m3_s == pytest.approx(
        math.log10(terms.pair_density_m3) + provenance["log10_sigmav_m3_s"], abs=1e-9
    )


def test_rate_value_statuses() -> None:
    identity = _identity()
    assert thermal_rate_terms(identity, 380.0, enhancement=1.0).rate_value_status == "finite"
    assert thermal_rate_terms(identity, 380.0, enhancement=0.0).rate_value_status == "exact_zero"
    for bad in (-1.0, math.nan, math.inf):
        assert thermal_rate_terms(identity, 380.0, enhancement=bad).rate_value_status == "invalid"
    assert thermal_rate_terms(identity, 0.0, enhancement=1.0).rate_value_status == "invalid"
    assert thermal_rate_terms(identity, 380.0, enhancement=1.0, screening_shift_ev=-5.0).rate_value_status == "invalid"
    hydrogen = _identity(reactant=ReactantProperties.hydrogen())
    assert thermal_rate_terms(hydrogen, 380.0, enhancement=1.0).rate_value_status == "unsupported"
    no_sites = dataclasses.replace(MaterialProperties.palladium(), crystal_structure=None, mass_density_kg_m3=None)
    missing = _identity(host_material=no_sites)
    assert thermal_rate_terms(missing, 380.0, enhancement=1.0).rate_value_status == "missing"


def test_enhancement_below_one_is_a_multiplier() -> None:
    identity = _identity(1e7)
    one = thermal_rate_terms(identity, 1e7, enhancement=1.0)
    half = thermal_rate_terms(identity, 1e7, enhancement=0.5)
    assert half.rate_per_m3_s == pytest.approx(0.5 * one.rate_per_m3_s, rel=1e-12)
    assert half.log10_rate_per_m3_s - one.log10_rate_per_m3_s == pytest.approx(math.log10(0.5), abs=1e-12)


@pytest.mark.parametrize("temperature", [240.0, 250.0, 257.0])
def test_subnormal_sigmav_is_reported_as_underflow_zero(temperature: float) -> None:
    """ln⟨σv⟩ between ln(5e-324) and ln(float min): the linear field is 0.0, never a subnormal."""
    provenance = maxwellian_sigmav(DD_SPEC, temperature).as_provenance()
    assert -324.0 < provenance["log10_sigmav_m3_s"] < math.log10(sys.float_info.min)
    assert provenance["sigmav_status"] == "underflow"
    assert provenance["sigmav_m3_s"] == 0.0


def test_first_finite_sigmav_matches_its_log() -> None:
    provenance = maxwellian_sigmav(DD_SPEC, 258.0).as_provenance()
    assert provenance["sigmav_status"] == "finite"
    assert provenance["sigmav_m3_s"] >= sys.float_info.min
    assert math.log10(provenance["sigmav_m3_s"]) == pytest.approx(provenance["log10_sigmav_m3_s"], abs=1e-12)


def test_kt_proxy_statuses_match_the_thermal_path() -> None:
    identity = _identity(1e5)
    for bad in (-1.0, math.nan, math.inf):
        proxy = two_body_rate_terms(identity, 1e5, enhancement=bad)
        assert proxy.rate_value_status == thermal_rate_terms(identity, 1e5, enhancement=bad).rate_value_status
        assert proxy.rate_value_status == "invalid"
        assert proxy.rate_per_m3_s == 0.0 and proxy.log10_rate_per_m3_s is None
    assert two_body_rate_terms(identity, 1e5, enhancement=0.0).rate_value_status == "exact_zero"
    base = two_body_rate_terms(identity, 1e5, enhancement=1.0).log10_rate_per_m3_s
    subnormal = two_body_rate_terms(identity, 1e5, enhancement=1e-201)
    assert subnormal.log10_rate_per_m3_s == pytest.approx(base - 201.0, abs=1e-9)
    assert -324.0 < subnormal.log10_rate_per_m3_s < math.log10(sys.float_info.min)
    assert subnormal.rate_value_status == "underflow"
    assert subnormal.rate_per_m3_s == 0.0
