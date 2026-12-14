"""Review 03 P1-07 acceptance: auditable reaction-rate uncertainty summaries."""

import math

import numpy as np
import pytest

from app.physics_engine.unified_lenr_model import rate_block
from app.physics_engine.unified_lenr_model.config import ReactantProperties, SimulationConfig
from app.physics_engine.unified_lenr_model.rate_evaluator import build_rate_point, evaluate_point
from app.physics_engine.unified_lenr_model.reaction_rate_uq import UQResult, propagate_rate_uncertainty
from app.physics_engine.unified_lenr_model.sobol_indices import sobol_indices
from app.physics_engine.unified_lenr_model.uq_audit import band_likelihood
from app.physics_engine.unified_lenr_model.uq_scenarios import TRAPPED_STATE_SCAN, TWO_BODY_BAND_SCAN, get_scenario


def _cfg() -> SimulationConfig:
    return SimulationConfig(temperature=380.0, loading_ratio=0.9)


def _band_scan(**kwargs) -> UQResult:
    cfg = _cfg()
    point = build_rate_point(cfg, mode="two_body", enhancement=40.3)
    return propagate_rate_uncertainty(cfg, mode="two_body", n_samples=256, seed=12345, point=point,
                                      scenario=TWO_BODY_BAND_SCAN, **kwargs)


def test_counts_report_attempted_valid_excluded_and_out_of_domain() -> None:
    counts = _band_scan().counts
    assert (counts["attempted"], counts["valid"], counts["excluded"]) == (256, 256, 0)
    # Constant S0 below the 0.5 keV fit window at 380 K with no shift: every draw is extrapolated.
    assert counts["out_of_domain"] == 256
    assert counts["out_of_domain_reasons"] == {"s_factor_below_declared_range": 256}

    trapped = propagate_rate_uncertainty(_cfg(), mode="trapped_state", n_samples=100, seed=1).counts
    assert trapped["attempted"] == trapped["valid"] == 100
    assert trapped["out_of_domain"] is None and trapped["domain_checks"] == []

    three = propagate_rate_uncertainty(_cfg(), mode="three_body", n_samples=256, seed=12345).counts
    assert sum(three["value_statuses"].values()) == three["valid"] == 256
    assert three["value_statuses"].get("underflow", 0) > 0


def test_all_invalid_draws_are_unavailable_never_a_zero_interval() -> None:
    cfg = _cfg()
    cfg.reactant = ReactantProperties.hydrogen()
    res = propagate_rate_uncertainty(cfg, mode="two_body", n_samples=64, seed=12345)
    assert res.status == "unavailable" and res.reason == "no_valid_draws"
    assert res.counts["valid"] == 0 and res.counts["excluded"] == 64
    payload = res.as_dict()
    assert payload["interval_kind"] == "unavailable"
    for key in ("credible_interval", "log10_credible_interval", "median", "mean", "sensitivity"):
        assert key not in payload


def test_rate_block_reports_an_unavailable_scenario_without_an_interval(monkeypatch) -> None:
    cfg = _cfg()
    cfg_h = _cfg()
    cfg_h.reactant = ReactantProperties.hydrogen()
    unavailable = propagate_rate_uncertainty(cfg_h, mode="two_body", n_samples=16, seed=1)
    monkeypatch.setattr(rate_block, "propagate_rate_uncertainty", lambda *a, **k: unavailable)
    point = build_rate_point(cfg, enhancement=40.3)
    out = rate_block.uncertainty_for_point(
        cfg, point, evaluate_point(cfg, point), scenario_id=TWO_BODY_BAND_SCAN, vary=None,
        n_samples=16, seed=1, experimental_band=None, material_key="palladium",
    )
    assert out["uncertainty"]["status"] == "unavailable"
    assert out["uncertainty"]["reason"] == "no_valid_draws"
    assert out["uncertainty"]["counts"]["valid"] == 0
    assert "credible_interval" not in out["uncertainty"]


def test_likelihood_is_normalized_in_log_space_below_double_precision() -> None:
    # sqrt(lo·hi) = sqrt(1e-421) underflows in float; the old weights were all zero and silently uniform.
    res = _band_scan(experimental_band=(1e-211, 1e-210))
    like = res.likelihood
    assert res.interval_kind == "posterior_credible"
    assert like["centre_log10"] == pytest.approx(-210.5, abs=1e-12)
    assert like["sigma_log10"] == pytest.approx(0.5, abs=1e-12)
    assert 1.0 <= like["effective_sample_size"] <= 256
    assert like["incompatible_data"] is False
    assert res.log10_credible_interval["p50"] > res.prior_log10_credible_interval["p50"]


def test_incompatible_band_is_flagged_and_the_headline_stays_prior_only() -> None:
    res = _band_scan(experimental_band=(1e10, 1e12))
    like = res.likelihood
    assert like["incompatible_data"] is True
    assert like["incompatible_reason"] == "no_draw_within_3_sigma_of_band"
    assert like["min_abs_z"] > 200 and like["ess_below_min"] is True
    assert res.interval_kind == "predictive"
    assert res.credible_interval == res.prior_credible_interval
    assert like["weighted_log10_credible_interval"]["p50"] is not None


def test_prior_only_quantiles_are_reported_beside_weighted_ones() -> None:
    cfg = _cfg()
    prior = propagate_rate_uncertainty(cfg, mode="trapped_state", n_samples=256, seed=12345)
    post = propagate_rate_uncertainty(cfg, mode="trapped_state", n_samples=256, seed=12345,
                                      experimental_band=(1e10, 1e12))
    assert post.prior_credible_interval == prior.credible_interval
    assert post.prior_log10_credible_interval == prior.log10_credible_interval
    assert post.interval_kind == "posterior_credible"
    # A compatible band gives the pre-P1-07 posterior (normalization only rescales the weights).
    expected = {"p05": 1175397532.5382056, "p50": 82946157626.25044, "p95": 2551339229645.6777}
    for key, value in expected.items():
        assert post.credible_interval[key] == pytest.approx(value, rel=1e-12)
    assert 1.0 <= post.likelihood["effective_sample_size"] < 256


def test_effective_sample_size_bounds_and_exact_zeros() -> None:
    weights, like = band_likelihood(np.full(50, 11.0), (1e10, 1e12))
    assert np.isclose(weights.sum(), 1.0) and like["effective_sample_size"] == pytest.approx(50.0)
    weights, like = band_likelihood(np.array([11.0, np.nan, np.nan]), (1e10, 1e12))
    assert list(weights) == [1.0, 0.0, 0.0] and like["effective_sample_size"] == pytest.approx(1.0)
    weights, like = band_likelihood(np.full(4, np.nan), (1e10, 1e12))
    assert like["incompatible_data"] is True and like["incompatible_reason"] == "no_draw_with_positive_rate"


@pytest.mark.parametrize("band,reason", [((0.0, 1e12), "non_positive_band"), ((1e12, 1e10), "band_high_below_low")])
def test_invalid_band_is_reported_not_silently_ignored(band, reason) -> None:
    res = propagate_rate_uncertainty(_cfg(), mode="trapped_state", n_samples=32, seed=1, experimental_band=band)
    assert res.likelihood == {"status": "invalid_band", "reason": reason, "band": list(band)}
    assert res.interval_kind == "predictive"
    assert res.components["measurement"]["status"] == "invalid_band"


def test_correlation_scores_are_renamed_and_not_sobol_indices() -> None:
    res = propagate_rate_uncertainty(_cfg(), mode="trapped_state", n_samples=256, seed=12345)
    corr = res.log_rate_correlation
    assert corr["not_sobol_indices"] is True
    assert corr["method"] == "abs_pearson_unit_input_vs_log10_rate_normalized"
    assert sum(corr["scores"].values()) == pytest.approx(1.0)
    payload = res.as_dict()
    assert payload["sensitivity"] == corr["scores"]
    assert "not Sobol" in payload["sensitivity_is"]
    assert payload["sobol_indices"]["status"] == "not_run"


def _ishigami(unit: np.ndarray, a: float = 7.0, b: float = 0.1) -> np.ndarray:
    x = -np.pi + 2.0 * np.pi * unit
    return np.sin(x[:, 0]) + a * np.sin(x[:, 1]) ** 2 + b * x[:, 2] ** 4 * np.sin(x[:, 0])


def test_sobol_indices_recover_the_ishigami_interaction_model() -> None:
    a, b = 7.0, 0.1
    v1 = 0.5 * (1.0 + b * math.pi**4 / 5.0) ** 2
    v2 = a**2 / 8.0
    v13 = b**2 * math.pi**8 * (1.0 / 18.0 - 1.0 / 50.0)
    variance = v1 + v2 + v13
    first = {"x1": v1 / variance, "x2": v2 / variance, "x3": 0.0}
    total = {"x1": (v1 + v13) / variance, "x2": v2 / variance, "x3": v13 / variance}
    rep = sobol_indices(_ishigami, ["x1", "x2", "x3"], n_base=4096, n_replicates=8, seed=1)
    assert rep["status"] == "computed" and rep["evaluations"] == 8 * 4096 * 5
    for name in first:
        s1, st = rep["indices"][name]["first_order"], rep["indices"][name]["total_order"]
        assert s1["mean"] == pytest.approx(first[name], abs=0.01)
        assert st["mean"] == pytest.approx(total[name], abs=0.005)
        assert s1["std"] < 0.01 and st["std"] < 0.005
    # x3 acts only through its interaction with x1.
    assert rep["indices"]["x3"]["total_order"]["mean"] - rep["indices"]["x3"]["first_order"]["mean"] > 0.2


def test_sobol_indices_report_non_finite_output_as_unavailable() -> None:
    rep = sobol_indices(lambda u: np.where(u[:, 0] < 0.5, np.nan, 1.0), ["x"], n_base=16, n_replicates=2, seed=0)
    assert rep["status"] == "unavailable" and rep["reason"] == "non_finite_output"


def test_rate_sobol_indices_match_the_additive_log_rate_of_the_trapped_state() -> None:
    # log10 R = c − log10 τ + log10 P: τ spans 2 decades, P spans 6, so S_τ = 4/40, S_P = 36/40, S = ST.
    res = propagate_rate_uncertainty(
        _cfg(), mode="trapped_state", n_samples=32, seed=12345,
        vary=["cluster_lifetime_s", "fusion_probability"], sobol_replicates=4, sobol_base_samples=256,
    )
    idx = res.sobol["indices"]
    for name, expected in (("cluster_lifetime_s", 0.1), ("fusion_probability", 0.9)):
        assert idx[name]["first_order"]["mean"] == pytest.approx(expected, abs=0.01)
        assert idx[name]["total_order"]["mean"] == pytest.approx(expected, abs=0.01)
    assert res.sobol["output"] == "log10_rate_per_m3_s"


def test_convergence_across_scrambled_sequences() -> None:
    cfg = _cfg()
    res = propagate_rate_uncertainty(cfg, mode="trapped_state", n_samples=64, seed=12345, convergence_replicates=3)
    conv = res.convergence
    assert conv["status"] == "computed" and conv["scramble_seeds"] == [12345, 12346, 12347, 12348]
    assert conv["spread_dex"]["prior"]["p95"] > 0.1 and conv["converged"] is False

    point = build_rate_point(cfg, mode="trapped_state")
    collapsed = get_scenario(TRAPPED_STATE_SCAN).collapsed_to(point)
    flat = propagate_rate_uncertainty(cfg, mode="trapped_state", n_samples=16, seed=1, point=point,
                                      scenario=collapsed, convergence_replicates=2).convergence
    assert flat["converged"] is True and set(flat["spread_dex"]["prior"].values()) == {0.0}
    assert propagate_rate_uncertainty(cfg, mode="trapped_state", n_samples=16, seed=1).convergence["status"] == "not_run"


def test_uncertainty_components_are_kept_separate() -> None:
    res = _band_scan(experimental_band=(1e-211, 1e-210))
    comp = res.components
    assert set(comp) == {"parameter", "measurement", "discretization", "model_structure"}
    assert comp["parameter"]["varied"] == ["enhancement"]
    assert comp["measurement"]["status"] == "applied"
    assert 0.0 <= comp["discretization"]["quadrature"]["max_log10_step_halving_delta"] < 1e-9
    assert comp["discretization"]["sampling"]["status"] == "not_run"
    assert comp["model_structure"]["status"] == "not_quantified"
    assert comp["model_structure"]["model_id"] == res.model_id

    trapped = propagate_rate_uncertainty(_cfg(), mode="trapped_state", n_samples=16, seed=1).components
    assert trapped["discretization"]["quadrature"]["status"] == "not_applicable"
    assert trapped["measurement"]["status"] == "not_supplied"


def test_audit_documents_seed_sequence_likelihood_and_units() -> None:
    audit = propagate_rate_uncertainty(_cfg(), mode="trapped_state", n_samples=100, seed=9).audit
    assert audit["seed"] == 9 and audit["n_requested"] == 100
    assert audit["n_drawn_power_of_two"] == 128 and audit["balanced"] is False
    assert audit["units"] == {"rate": "reactions_per_m3_per_s", "log10_rate": "log10(reactions m^-3 s^-1)"}
    assert audit["likelihood_form"] == "gaussian_in_log10_rate"
