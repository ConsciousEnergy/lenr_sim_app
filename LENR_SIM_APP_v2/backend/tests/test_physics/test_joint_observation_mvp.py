"""SCI / FORM / DATA checks for Review 02 joint observation MVP.

F05 / F09 / F10 / F15 / R2-11:
- shared synthetic event ledger (heat / He / radiation → one event_id)
- instrument nulls; missing ≠ 0
- exact vs empirical predicates
- H0 / H1 / H2 design
- no EQ-OPEN close / lenr_proved false
"""

from __future__ import annotations

import math
from pathlib import Path

import pytest

from app.physics_engine.joint_observation_ledger import (
    CHANNEL_HYPOTHESIZED_HEAT_HE,
    HYPOTHESIS_H0,
    HYPOTHESIS_H1,
    HYPOTHESIS_H2,
    INSTRUMENT_HE,
    INSTRUMENT_HEAT,
    INSTRUMENT_RADIATION,
    SCHEMA_VERSION,
    STATUS_CENSORED_BELOW_LOD,
    STATUS_MISSING,
    STATUS_NOT_MEASURED,
    STATUS_STRUCTURAL_ZERO,
    empirically_equivalent,
    energy_accounting_note,
    hypothesis_design,
    identity_consistent,
    load_joint_observation_mvp,
    measured_observation_values,
    missing_is_not_zero,
    observation_numeric_value,
    observations_for_event,
    summarize_event,
    usable_for_empirical_likelihood,
    validate_ledger,
)

pytestmark = [pytest.mark.physics, pytest.mark.unit]

Q_MEV = 23.8
Q_J = Q_MEV * 1.602176634e-13
WINDOW_S = 1.0e5


@pytest.fixture(scope="module")
def ledger() -> dict:
    return load_joint_observation_mvp()


def test_dataset_loads_and_validates(ledger: dict) -> None:
    assert ledger["schema_version"] == SCHEMA_VERSION
    assert ledger["lenr_proved"] is False
    assert ledger.get("closes_eq_open") is False
    report = validate_ledger(ledger)
    assert report["ok"] is True
    assert report["errors"] == []
    assert report["event_count"] >= 2
    assert report["observation_count"] >= 6


def test_shared_event_links_heat_he_radiation(ledger: dict) -> None:
    obs = observations_for_event(ledger, "synth-event-dd-he4-001")
    instruments = {row["instrument"] for row in obs}
    assert instruments == {INSTRUMENT_HEAT, INSTRUMENT_HE, INSTRUMENT_RADIATION}
    summary = summarize_event(ledger, "synth-event-dd-he4-001")
    assert summary["ok"] is True
    assert set(summary["instruments"]) == instruments
    assert summary["channel"] == CHANNEL_HYPOTHESIZED_HEAT_HE
    assert summary["hypothesis_class"] == HYPOTHESIS_H1
    assert summary["missing_not_zero"] is True


def test_missing_and_not_measured_are_not_zero(ledger: dict) -> None:
    obs = observations_for_event(ledger, "synth-event-dd-he4-001")
    assert obs
    for row in obs:
        assert row["status"] in {STATUS_NOT_MEASURED, STATUS_MISSING}
        assert missing_is_not_zero(row) is True
        assert observation_numeric_value(row) is None
        assert usable_for_empirical_likelihood(row) is False
    # Must not enter measured aggregates as 0.0
    assert measured_observation_values(obs) == []


def test_structural_zero_distinct_from_not_measured(ledger: dict) -> None:
    obs = observations_for_event(ledger, "synth-event-conventional-null-002")
    by_id = {row["observation_id"]: row for row in obs}
    structural = by_id["obs-heat-h0-002"]
    censored = by_id["obs-rad-h0-002"]
    assert structural["status"] == STATUS_STRUCTURAL_ZERO
    assert observation_numeric_value(structural) == 0.0
    assert censored["status"] == STATUS_CENSORED_BELOW_LOD
    assert observation_numeric_value(censored) is None
    assert missing_is_not_zero(censored) is True


def test_exact_identity_is_not_empirical_equivalence() -> None:
    assert identity_consistent(residual=0.0) is True
    assert identity_consistent(residual=1e-9, atol=0.0) is False
    # Exact zero alone does not imply empirical equivalence without interval+δ
    assert empirically_equivalent(interval_lo=-1.0, interval_hi=1.0, delta=0.1) is False


def test_wide_ci_containing_zero_fails_equivalence() -> None:
    # FORM-R2-03
    assert (
        empirically_equivalent(interval_lo=-10.0, interval_hi=10.0, delta=1.0) is False
    )
    assert empirically_equivalent(interval_lo=-0.2, interval_hi=0.2, delta=0.5) is True
    assert empirically_equivalent(interval_lo=0.2, interval_hi=-0.2, delta=0.5) is False
    assert empirically_equivalent(interval_lo=-0.1, interval_hi=0.1, delta=0.0) is False
    assert empirically_equivalent(interval_lo=-0.1, interval_hi=0.1, delta=-1.0) is False


def test_h0_h1_h2_design_present(ledger: dict) -> None:
    design = ledger["hypothesis_design"]
    assert design["H0"]["id"] == HYPOTHESIS_H0
    assert design["H1"]["id"] == HYPOTHESIS_H1
    assert design["H2"]["id"] == HYPOTHESIS_H2
    assert design["H2"]["role"]
    assert design["lenr_proved"] is False
    assert design["closes_eq_open"] is False
    # Module helper matches fixture contract
    helper = hypothesis_design()
    assert helper["H1"]["predicts_nuclear_channel"] is True
    assert "hypothesized heat–helium" in helper["H1"]["channel_wording"]


def test_r2_11_energy_accounting_one_expected_event() -> None:
    note = energy_accounting_note(expected_count=1.0, q_mev=Q_MEV)
    expected_power = Q_J / WINDOW_S
    assert note["detectability"] is False
    assert note["lenr_proved"] is False
    assert math.isclose(note["fully_deposited_power_w"], expected_power, rel_tol=1e-9)
    assert math.isclose(note["p_at_least_one_poisson"], 1.0 - math.exp(-1.0), rel_tol=1e-12)
    assert "hypothesized" in note["channel_wording"]


def test_honesty_locks_on_summaries(ledger: dict) -> None:
    summary = summarize_event(ledger, "synth-event-dd-he4-001")
    assert summary["lenr_proved"] is False
    assert summary["closes_eq_open"] is False
    assert summary["eq_open_stay_open"] is True
    assert summary["rh_theta_scoring"] is False
    # Synthetic H1 event remains barred from empirical likelihood aggregates
    assert summary["usable_for_empirical_likelihood"] is False


def test_dataset_path_exists() -> None:
    path = (
        Path(__file__).resolve().parents[3]
        / "datasets"
        / "joint_observation_mvp.v1.json"
    )
    assert path.is_file()
