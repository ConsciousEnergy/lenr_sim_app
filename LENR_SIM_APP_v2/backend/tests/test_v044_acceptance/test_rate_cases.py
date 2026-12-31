"""R01–R08: rate availability, units, hosts, and replayed inputs."""
from __future__ import annotations

import asyncio
import math

import numpy as np
import pytest
from fastapi import HTTPException

from app.physics_engine.rate_availability import rate_availability
from app.physics_engine.unified_lenr_model import thermal_sigmav
from app.physics_engine.unified_lenr_model.config import MaterialProperties
from app.physics_engine.unified_lenr_model.reaction_identity import build_reaction_identity
from app.physics_engine.unified_lenr_model.reaction_spec import DD_SPEC
from tests.test_v044_acceptance.support import (
    assert_unavailable,
    expect,
    given,
    quantity,
    reference_request,
    simulate,
)

pytestmark = pytest.mark.physics


def _identity(density):
    return build_reaction_identity(
        host_material="Palladium", reactant="deuterium", loaded_number_density_m3=density
    )


def _fixed_sigmav(monkeypatch, ln_sigmav: float) -> None:
    fixed = thermal_sigmav.ThermalSigmaV("finite", "acceptance fixture", ln_sigmav_m3_s=ln_sigmav)
    monkeypatch.setattr(thermal_sigmav, "maxwellian_sigmav", lambda *a, **k: fixed)


def _block(terms) -> dict:
    return {
        "rate_status": "computed",
        "rate_per_m3_s": terms.rate_per_m3_s,
        "provenance": terms.as_provenance(),
    }


def test_r01_failed_engine_leaves_primary_rate_unavailable(monkeypatch) -> None:
    from app.api.routes import unified_simulation

    def fail(*_args, **_kwargs):
        raise RuntimeError("forced engine failure")

    monkeypatch.setattr(unified_simulation, "_compose_rate_block", fail)
    entry = quantity(simulate(reference_request("forced_solver_failure")), "reaction_rate")
    assert_unavailable(entry)
    assert entry["status"] in {"unavailable", "numerical_failure"}
    assert entry["log10_value"] is None


def test_r02_tiny_positive_rate_keeps_log_value(monkeypatch) -> None:
    rate = given("R02")["rate_m_minus_3_s_minus_1"]
    identity = _identity(2.0)
    _fixed_sigmav(monkeypatch, math.log(rate / identity.pair_density_m3))
    terms = thermal_sigmav.thermal_rate_terms(identity, 300.0, enhancement=1.0)
    availability = rate_availability(_block(terms))
    assert availability["log10_rate_per_m3_s"] == pytest.approx(expect("R02")["log10_rate"], abs=1e-9)
    assert terms.rate_per_m3_s > 0.0
    assert terms.rate_value_status == "finite"


def test_r02_typed_rate_carries_log_value() -> None:
    body = simulate(reference_request("pd_d"))
    entry = quantity(body, "reaction_rate")
    bare = body["reaction_rate_engine"]["bare_reference"]["provenance"]["log10_rate_per_m3_s"]
    assert entry["status"] == "finite"
    assert entry["log10_value"] == pytest.approx(bare, abs=1e-9)


def test_r03_underflow_keeps_finite_logarithm(monkeypatch) -> None:
    target = given("R03")["log10_rate"]
    identity = _identity(2.0)
    _fixed_sigmav(monkeypatch, target * math.log(10.0) - math.log(identity.pair_density_m3))
    terms = thermal_sigmav.thermal_rate_terms(identity, 300.0, enhancement=1.0)
    assert terms.rate_value_status == expect("R03")["state"]
    assert terms.log10_rate_per_m3_s == pytest.approx(target, abs=1e-9)


def test_r04_missing_and_zero_populations_differ() -> None:
    missing, zero = (_identity(value) for value in given("R04")["population_m_minus_3"])
    expected_missing, expected_zero = expect("R04")["distinct_states"]
    assert missing.rate_status == expected_missing
    assert thermal_sigmav.thermal_rate_terms(missing, 300.0, enhancement=1.0).rate_value_status == "missing"
    assert zero.rate_status == "computed"
    assert thermal_sigmav.thermal_rate_terms(zero, 300.0, enhancement=1.0).rate_value_status == expected_zero


def test_r05_identical_reactant_symmetry_applied_once(monkeypatch) -> None:
    inputs, outputs = given("R05"), expect("R05")
    identity = _identity(inputs["n_m_minus_3"])
    assert identity.pair_density_m3 == pytest.approx(outputs["pair_factor_m_minus_6"], rel=1e-12, abs=0)
    _fixed_sigmav(monkeypatch, math.log(inputs["sigma_v_m3_s"]))
    terms = thermal_sigmav.thermal_rate_terms(identity, 300.0, enhancement=inputs["enhancement"])
    assert terms.rate_per_m3_s == pytest.approx(outputs["rate_m_minus_3_s_minus_1"], rel=1e-9, abs=0)


def test_r05_pair_factor_names_its_unit() -> None:
    pair_factor = getattr(DD_SPEC, "pair_factor_m_minus_6", None)
    assert callable(pair_factor), "ReactionSpec.pair_factor_m_minus_6 is not implemented"
    n = given("R05")["n_m_minus_3"]
    assert pair_factor(n, n) == pytest.approx(expect("R05")["pair_factor_m_minus_6"], rel=1e-12, abs=0)


@pytest.mark.parametrize("fault", ["nan_integrand", "nan_s_factor"])
def test_r06_nonfinite_quadrature_is_invalid(monkeypatch, fault: str) -> None:
    if fault == "nan_integrand":
        monkeypatch.setattr(
            thermal_sigmav, "_ln_sigma_gamow", lambda *a, **k: (lambda x: np.full_like(x, np.nan))
        )
    else:
        monkeypatch.setattr(thermal_sigmav, "get_sfactor_parameters", lambda _b: {"S_0": math.nan})
    terms = thermal_sigmav.thermal_rate_terms(_identity(1e28), 300.0, enhancement=1.0)
    assert terms.rate_value_status == expect("R06")["state"]
    assert rate_availability(_block(terms))["available"] is False


@pytest.mark.parametrize("host", given("R07")["host"])
def test_r07_unsupported_host_is_not_palladium(host: str) -> None:
    try:
        resolved = MaterialProperties.from_name(host)
    except ValueError:
        resolved = None
    if resolved is not None:
        assert resolved.atomic_number != MaterialProperties.from_name("palladium").atomic_number
    payload = reference_request("copper", material={"host_material": host, "reactant": "deuterium"})
    try:
        body = simulate(payload)
    except HTTPException as exc:
        assert 400 <= exc.status_code < 500
        return
    rate = quantity(body, "reaction_rate")
    assert_unavailable(rate)
    assert expect("R07")["substitute_Pd"] is False
    assert expect("R07")["physical_rate"] is None
    block = body["quantity_results"]
    assert block.get("eligible_for_ranking") is expect("R07")["eligible_for_ranking"]
    assert rate.get("eligible_for_ranking") is False


def test_r08_zero_loading_survives_campaign_replay(monkeypatch) -> None:
    from app.campaign import runner

    case = {**next(iter(runner.iter_campaign_cases("smoke"))), "loading_ratio": 0.0}
    seen = []

    async def fake_case(*_args, **_kwargs):
        return None, {}

    async def fake_theories(request):
        seen.append(request.conditions.loading_ratio)
        return {}

    monkeypatch.setattr(runner, "iter_campaign_cases", lambda _preset: iter([dict(case)]))
    monkeypatch.setattr(runner, "_run_unified_case", fake_case)
    monkeypatch.setattr(runner, "run_theories", fake_theories)
    asyncio.run(runner.run_campaign("smoke"))
    assert runner._simulate_payload(case, "r08", "smoke").lattice.loading_ratio == 0.0
    assert seen == [expect("R08")["used_loading"]]
