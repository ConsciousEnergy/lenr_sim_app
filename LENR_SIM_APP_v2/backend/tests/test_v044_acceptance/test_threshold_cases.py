"""T01–T09: discrepancy margins, detection limits, equivalence, and the frozen holdout."""
from __future__ import annotations

import pytest

from app.data import holdout_split
from app.physics_engine.joint_observation_ledger import empirically_equivalent
from app.physics_engine.many_body.branching_model import detector_gamma_ul_log10
from tests.test_v044_acceptance.support import expect, given, planned

pytestmark = pytest.mark.unit

ASSESSMENT = "app.physics_engine.threshold_assessment"


def _holdout_with_z(monkeypatch, z_values) -> dict:
    """Score the frozen holdout on synthetic rows without touching the committed data."""
    manifest = holdout_split.holdout_split_manifest()
    ids = holdout_split.partition_ids("holdout")
    q_null = float(manifest["null_model"]["q_excess_null_w"])
    records = {lid: {"literature_id": lid} for lid in ids}
    for lid, z in zip(ids, z_values):
        records[lid].update({"measured_excess_power_W": q_null + z, "sigma_Q_W": 1.0})
    monkeypatch.setattr(holdout_split, "_source_records", lambda _manifest: records)
    return holdout_split.holdout_null_residual_report()


def test_t01_covariance_enters_the_residual_margin() -> None:
    inputs, outputs = given("T01"), expect("T01")
    covariance = inputs["corr"] * inputs["u_obs_W"] * inputs["u_pred_W"]
    result = planned(ASSESSMENT, "residual_margin")(
        u_obs=inputs["u_obs_W"], u_pred=inputs["u_pred_W"], covariance=covariance, k=inputs["k"]
    )
    assert result["variance"] == pytest.approx(outputs["var_residual_W2"], rel=1e-12)
    assert result["u_r"] == pytest.approx(outputs["u_c_W"], rel=1e-12)
    assert result["margin"] == pytest.approx(outputs["margin_W"], rel=1e-12)


def test_t02_impossible_covariance_is_invalid() -> None:
    inputs = given("T02")
    result = planned(ASSESSMENT, "residual_margin")(
        u_obs=inputs["u_obs_W"], u_pred=inputs["u_pred_W"], covariance=inputs["covariance_W2"], k=3
    )
    assert result["state"] == expect("T02")["state"]
    assert result["margin"] is None


def test_t03_scenario_range_threshold() -> None:
    """D21 stays pending. Follow the review: withhold and show a sweep."""
    inputs, outputs = given("T03"), expect("T03")
    result = planned(ASSESSMENT, "scenario_range_assessment")(
        prediction_range=inputs["prediction_range_W"],
        model_standard_uncertainty=inputs["model_standard_uncertainty"],
        calibrated_distribution=inputs["calibrated_distribution"],
    )
    assert result["inferred_SD_W"] is None
    assert result["automatic_numeric_threshold"] is None
    assert result["state"] == outputs["state"]
    assert result["allow_scenario_sweep"] is outputs["allow_scenario_sweep"]


def test_t04_frozen_holdout_departs_at_absolute_z_of_three(monkeypatch) -> None:
    z_values = given("T04")["z"]
    report = _holdout_with_z(monkeypatch, z_values)
    rows = report["residuals"]
    assert [row["z"] for row in rows] == pytest.approx(z_values, abs=1e-12)
    departures = [row["literature_id"] in report["null_departure_ids"] for row in rows]
    assert departures == expect("T04")["frozen_two_sided_departure"]


def test_t04_positive_deviation_is_a_separate_flag() -> None:
    positive_deviation = planned(ASSESSMENT, "positive_deviation")
    flags = [positive_deviation(z=z, threshold=3.0) for z in given("T04")["z"]]
    assert flags == expect("T04")["positive_deviation"]


def test_t05_upper_bound_alone_cannot_be_contradicted_by_zero() -> None:
    inputs = given("T05")
    result = planned(ASSESSMENT, "bound_contradiction")(
        model_lower_bound=inputs["model_lower_bound"],
        model_upper_bound=inputs["model_upper_bound_counts"],
        observed=inputs["observed_counts"],
    )
    assert result["contradiction"] is False
    assert result["reason"]


def test_t06_zero_count_poisson_upper_limit() -> None:
    inputs, outputs = given("T06"), expect("T06")
    result = planned(ASSESSMENT, "poisson_upper_limit")(
        observed_counts=inputs["observed_counts"], background=inputs["known_background"],
        confidence=inputs["one_sided_confidence"], efficiency=inputs["efficiency"],
        live_s=inputs["live_s"],
    )
    for key in ("upper_detected_mean", "upper_emission_rate_per_s"):
        assert result[key] == pytest.approx(outputs[key], rel=1e-9)


@pytest.mark.parametrize("efficiency", given("T07")["efficiency"])
def test_t07_zero_or_missing_efficiency_gives_no_limit(efficiency) -> None:
    assert detector_gamma_ul_log10(1e-3, efficiency, 1e11) is None


def test_t08_equivalence_requires_containment() -> None:
    inputs = given("T08")
    flags = [empirically_equivalent(interval_lo=lo, interval_hi=hi, delta=inputs["delta"])
             for lo, hi in inputs["intervals"]]
    assert flags == [verdict == "equivalent" for verdict in expect("T08")["verdict"]]


def test_t08_equivalence_verdicts() -> None:
    verdict = planned("app.physics_engine.joint_observation_ledger", "equivalence_verdict")
    inputs = given("T08")
    results = [verdict(interval_lo=lo, interval_hi=hi, delta=inputs["delta"]) for lo, hi in inputs["intervals"]]
    assert results == expect("T08")["verdict"]
    assert verdict(interval_lo=0.5, interval_hi=1.5, delta=inputs["delta"]) == "unresolved"


def test_t09_holdout_below_minimum_is_insufficient(monkeypatch) -> None:
    inputs = given("T09")
    report = _holdout_with_z(monkeypatch, [5.0] * inputs["computable_rows"])
    assert len(report["holdout_ids"]) == inputs["reserved_rows"]
    assert report["n_computable"] == inputs["computable_rows"]
    assert report["min_computable_holdout_rows"] == inputs["min_required"]
    assert report["verdict"] == expect("T09")["verdict"]
    assert report["is_experimental_proof"] is False and report["lenr_proved"] is False
