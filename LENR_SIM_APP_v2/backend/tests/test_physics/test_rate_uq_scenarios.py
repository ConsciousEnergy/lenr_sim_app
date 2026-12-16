"""Review 03 P0-01 acceptance for the uncertainty path (shared evaluator + named scenarios)."""

import numpy as np
import pytest

from app.physics_engine.unified_lenr_model.config import ReactantProperties, SimulationConfig
from app.physics_engine.unified_lenr_model.rate_block import uncertainty_for_point
from app.physics_engine.unified_lenr_model.rate_evaluator import (
    DuplicatedFactorError,
    bare_reference_point,
    build_rate_point,
    evaluate_point,
)
from app.physics_engine.unified_lenr_model.reaction_rate_uq import (
    propagate_rate_uncertainty,
    sample_rate_scenario,
)
from app.physics_engine.unified_lenr_model.uq_scenarios import (
    THREE_BODY_SCAN,
    TRAPPED_STATE_SCAN,
    TWO_BODY_BAND_SCAN,
    TWO_BODY_BROAD_SCAN_LEGACY,
    TWO_BODY_SHIFT_SCAN,
    get_scenario,
    scenario_registry,
)


def _cfg() -> SimulationConfig:
    return SimulationConfig(temperature=380.0, loading_ratio=0.9)


_CASES = [
    ("two_body", {"enhancement": 40.3}, TWO_BODY_BAND_SCAN),
    ("trapped_state", {}, TRAPPED_STATE_SCAN),
    ("trapped_state", {"geometry_mode": "fcc_tetrahedral", "p4_occupation": 0.05}, TRAPPED_STATE_SCAN),
    ("three_body", {}, THREE_BODY_SCAN),
]


@pytest.mark.parametrize("mode,inputs,scenario_id", _CASES)
def test_collapsed_priors_reproduce_the_point_in_log_space(mode, inputs, scenario_id) -> None:
    cfg = _cfg()
    point = build_rate_point(cfg, mode=mode, **inputs)
    point_log10 = evaluate_point(cfg, point).provenance["log10_rate_per_m3_s"]
    collapsed = get_scenario(scenario_id).collapsed_to(point)
    draws = sample_rate_scenario(cfg, point, collapsed, n_samples=32, seed=3)
    assert draws.model_id == point.model.model_id
    assert np.all(draws.log10_rates == point_log10)
    res = propagate_rate_uncertainty(cfg, mode=mode, n_samples=32, seed=3, point=point, scenario=collapsed)
    assert set(res.log10_credible_interval.values()) == {point_log10}


def test_collapsed_shift_scan_reproduces_the_bare_reference_under_its_own_model_id() -> None:
    cfg = _cfg()
    bare = bare_reference_point(cfg)
    collapsed = get_scenario(TWO_BODY_SHIFT_SCAN).collapsed_to(bare)
    draws = sample_rate_scenario(cfg, bare, collapsed, n_samples=16, seed=1)
    bare_log10 = evaluate_point(cfg, bare).provenance["log10_rate_per_m3_s"]
    assert np.all(draws.log10_rates == bare_log10)
    assert draws.model_id != bare.model.model_id


def test_one_mechanism_varied_at_a_time() -> None:
    cfg = _cfg()
    trapped = build_rate_point(cfg, mode="trapped_state")
    draws = sample_rate_scenario(cfg, trapped, get_scenario(TRAPPED_STATE_SCAN), n_samples=64, seed=4,
                                 vary=["cluster_lifetime_s"])
    assert draws.varied == ("cluster_lifetime_s",)
    assert draws.held == {"trap_separation_m": 25e-12, "fusion_probability": 1.0}
    lifetimes = get_scenario(TRAPPED_STATE_SCAN).priors[1].sample(draws.unit[:, 0])
    product = draws.rates * lifetimes
    assert np.allclose(product, product[0], rtol=1e-12, atol=0.0)

    three = build_rate_point(cfg, mode="three_body")
    draws = sample_rate_scenario(cfg, three, get_scenario(THREE_BODY_SCAN), n_samples=64, seed=5,
                                 vary=["conversion_probability"])
    eta = get_scenario(THREE_BODY_SCAN).priors[1].sample(draws.unit[:, 0])
    ratio = draws.rates / eta
    assert np.allclose(ratio, ratio[0], rtol=1e-12, atol=0.0)
    for scenario_id in (TWO_BODY_SHIFT_SCAN, TWO_BODY_BAND_SCAN):
        assert len(get_scenario(scenario_id).priors) == 1


def test_point_outside_prior_support_is_flagged() -> None:
    cfg = _cfg()
    point = build_rate_point(cfg, mode="two_body", enhancement=40.3)
    res = propagate_rate_uncertainty(cfg, mode="two_body", n_samples=16, seed=2, point=point,
                                     scenario=TWO_BODY_BAND_SCAN).as_dict()
    assert res["model_matches_point"] is True
    assert res["point_outside_prior_support"] == ["enhancement"]
    assert res["log10_credible_interval"]["p05"] > evaluate_point(cfg, point).provenance["log10_rate_per_m3_s"]

    inside = build_rate_point(cfg, mode="two_body", enhancement=1e4)
    res = propagate_rate_uncertainty(cfg, mode="two_body", n_samples=16, seed=2, point=inside,
                                     scenario=TWO_BODY_BAND_SCAN).as_dict()
    assert res["point_outside_prior_support"] == []


def test_vary_rejects_names_that_are_not_free_priors() -> None:
    cfg = _cfg()
    with pytest.raises(ValueError):
        propagate_rate_uncertainty(cfg, mode="trapped_state", n_samples=16, vary=["enhancement"])


def test_trapped_state_uq_receives_case_inputs() -> None:
    cfg = _cfg()
    scan = get_scenario(TRAPPED_STATE_SCAN)
    unity = sample_rate_scenario(cfg, build_rate_point(cfg, mode="trapped_state"), scan, n_samples=64, seed=6)
    supplied_point = build_rate_point(cfg, mode="trapped_state", p4_occupation=0.01)
    supplied = sample_rate_scenario(cfg, supplied_point, scan, n_samples=64, seed=6)
    assert np.allclose(supplied.rates, 0.01 * unity.rates, rtol=1e-12, atol=0.0)
    assert supplied.model_id == supplied_point.model.model_id != unity.model_id

    fcc_point = build_rate_point(cfg, mode="trapped_state", geometry_mode="fcc_tetrahedral")
    res = propagate_rate_uncertainty(cfg, mode="trapped_state", n_samples=32, seed=6, point=fcc_point)
    assert res.inapplicable_priors == ["trap_separation_m"]
    assert "trap_separation_m" not in res.sensitivity
    assert "separation=fcc_tetrahedral" in res.model_id


def test_three_body_scan_draws_are_unchanged_from_e79a011() -> None:
    """Same Sobol layout and kernel as before P0-01; quantiles captured at e79a011."""
    res = propagate_rate_uncertainty(_cfg(), mode="three_body", n_samples=256, seed=12345)
    expected = {"p05": 0.0, "p25": 3435995.4928724365, "p50": 3612844574.4065,
                "p75": 1526593755328.1692, "p95": 2246477265228085.2}
    assert res.credible_interval == expected


def test_scenarios_carry_source_support_correlations_and_flags() -> None:
    for scenario in scenario_registry("palladium").values():
        meta = scenario.as_dict()
        assert meta["kind"] == "exploratory" and meta["case_specific"] is False
        assert meta["claim_tier"] == "speculative_exploratory"
        assert meta["correlations"] and meta["extrapolation_flags"]
        for prior in meta["priors"]:
            assert prior["source"] and prior["units"]
            assert prior["support"][0] <= prior["support"][1]
    legacy = get_scenario(TWO_BODY_BROAD_SCAN_LEGACY).as_dict()
    assert [p["support"] for p in legacy["priors"]] == [[250.0, 18000.0], [1e3, 1e5]]
    assert "screening_counted_twice" in legacy["extrapolation_flags"]


def test_legacy_broad_scan_is_rejected_by_the_rate_factor_dag() -> None:
    cfg = _cfg()
    with pytest.raises(DuplicatedFactorError):
        propagate_rate_uncertainty(cfg, mode="two_body", n_samples=16, scenario=TWO_BODY_BROAD_SCAN_LEGACY)


def _uncertainty(cfg, point, scenario_id):
    return uncertainty_for_point(
        cfg, point, evaluate_point(cfg, point), scenario_id=scenario_id, vary=None,
        n_samples=32, seed=12345, experimental_band=None, material_key="palladium",
    )


def test_no_interval_is_reported_for_a_stale_model() -> None:
    cfg = _cfg()
    point = build_rate_point(cfg, enhancement=40.3)
    default = _uncertainty(cfg, point, None)
    assert default["uncertainty"]["reason"] == "no_case_specific_priors"
    assert "exploratory_uncertainty" not in default

    trapped = build_rate_point(cfg, mode="trapped_state")
    trapped_default = _uncertainty(cfg, trapped, None)
    assert trapped_default["uncertainty"]["reason"] == "no_case_specific_priors"
    assert "exploratory_uncertainty" not in trapped_default

    three = build_rate_point(cfg, mode="three_body")
    three_default = _uncertainty(cfg, three, None)
    assert three_default["uncertainty"]["reason"] == "no_case_specific_priors"
    assert "exploratory_uncertainty" not in three_default

    shifted = _uncertainty(cfg, point, TWO_BODY_SHIFT_SCAN)
    assert shifted["uncertainty"]["status"] == "unavailable"
    assert shifted["uncertainty"]["reason"] == "scenario_model_differs_from_point"
    assert "credible_interval" not in shifted["uncertainty"]
    assert shifted["exploratory_uncertainty"]["model_id"] != point.model.model_id
    assert shifted["exploratory_uncertainty"]["model_matches_point"] is False

    same_model = _uncertainty(cfg, point, TWO_BODY_BAND_SCAN)
    assert same_model["uncertainty"]["model_id"] == point.model.model_id
    assert same_model["uncertainty"]["status"] == "computed"

    legacy = _uncertainty(cfg, point, TWO_BODY_BROAD_SCAN_LEGACY)
    assert legacy["uncertainty"]["reason"] == "duplicated_factor"
    assert legacy["exploratory_uncertainty"]["status"] == "rejected"


def test_uncomputed_rate_gets_no_interval() -> None:
    cfg = _cfg()
    cfg.reactant = ReactantProperties.hydrogen()
    point = build_rate_point(cfg)
    out = _uncertainty(cfg, point, TWO_BODY_BAND_SCAN)
    assert out["uncertainty"]["status"] == "unavailable"
    assert out["uncertainty"]["reason"] != "computed"
    assert "credible_interval" not in out["uncertainty"]
