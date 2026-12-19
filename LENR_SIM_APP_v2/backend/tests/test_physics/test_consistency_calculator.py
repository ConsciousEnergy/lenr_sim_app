"""Review 03 §4 / M07 consistency calculator.

The §4 rows and the Q → joule conversion are compared with the independent
fixtures in ``review03_reference_values`` (no ``app`` imports on that side).
Outputs are conditional requirements, not predicted yields; ``lenr_proved``
stays false.
"""

from __future__ import annotations

import inspect
import math

import pytest
from scipy import constants as const

from app.physics_engine.consistency_calculator import (
    CHANNEL_DD_GAMMA_HE4,
    CHANNEL_DD_HE4_ACCOUNT,
    CHANNEL_DD_N_HE3,
    CHANNEL_DD_P_T,
    CHANNEL_TSC_4D,
    CONSISTENCY_CHANNELS,
    forward_consistency,
    inverse_required_rate,
    reproduce_section4_table,
)
from tests.test_physics import review03_reference_values as ref

pytestmark = pytest.mark.physics

SINK = "host_lattice"


def test_section4_table_matches_independent_fixtures() -> None:
    rows = reproduce_section4_table()
    assert [row["power_W"] for row in rows] == [row[0] for row in ref.SECTION4_ROWS]
    for row, (power_w, events_s, he4_day) in zip(rows, ref.SECTION4_ROWS):
        assert row["channel_id"] == CHANNEL_DD_HE4_ACCOUNT
        assert row["deposited_fraction"] == 1.0
        assert row["required_event_rate_s"] == pytest.approx(events_s, rel=5e-3)
        assert row["produced_he4_per_day"] == pytest.approx(he4_day, rel=5e-3)
        assert row["q_MeV"] == ref.DD_HE4_Q_MEV
        assert row["q_J"] == pytest.approx(ref.DD_HE4_Q_J, rel=1e-4)
        independent = ref.required_event_rate(
            power_w, deposited_fraction=1.0, q_j=ref.q_joules(ref.DD_HE4_Q_MEV)
        )
        assert row["required_event_rate_s"] == pytest.approx(independent, rel=1e-12)
        assert row["output_kind"] == "conditional_requirement"
        assert row["predicted_yield"] is False


def test_partial_deposition_scales_inversely() -> None:
    full = inverse_required_rate(
        1.0,
        channel_id=CHANNEL_DD_HE4_ACCOUNT,
        deposited_fraction=1.0,
        energy_momentum_sink=SINK,
    )
    half = inverse_required_rate(
        1.0,
        channel_id=CHANNEL_DD_HE4_ACCOUNT,
        deposited_fraction=0.5,
        energy_momentum_sink=SINK,
    )
    quarter = inverse_required_rate(
        1.0,
        channel_id=CHANNEL_DD_HE4_ACCOUNT,
        deposited_fraction=0.25,
        energy_momentum_sink=SINK,
    )
    assert half["required_event_rate_s"] == pytest.approx(2.0 * full["required_event_rate_s"])
    assert quarter["required_event_rate_s"] == pytest.approx(4.0 * full["required_event_rate_s"])
    assert half["produced_he4_per_day"] == pytest.approx(2.0 * full["produced_he4_per_day"])


@pytest.mark.parametrize("bad", [None, 0.0, -0.1, 1.5, float("nan"), float("inf")])
def test_epsilon_must_be_explicit_and_in_open_closed_unit_interval(bad) -> None:
    kwargs = {
        "channel_id": CHANNEL_DD_HE4_ACCOUNT,
        "deposited_fraction": bad,
        "energy_momentum_sink": SINK,
    }
    with pytest.raises(ValueError, match="deposited_fraction|ε|epsilon"):
        inverse_required_rate(1.0, **kwargs)


def test_inverse_signature_does_not_default_epsilon() -> None:
    params = inspect.signature(inverse_required_rate).parameters
    assert params["deposited_fraction"].default is inspect.Parameter.empty
    assert params["energy_momentum_sink"].default is inspect.Parameter.empty


def test_named_sink_is_required() -> None:
    with pytest.raises(ValueError, match="sink"):
        inverse_required_rate(
            1.0,
            channel_id=CHANNEL_DD_HE4_ACCOUNT,
            deposited_fraction=1.0,
            energy_momentum_sink="  ",
        )


def test_q_is_set_per_channel_never_23p85_on_the_neutron_branch() -> None:
    neutron = CONSISTENCY_CHANNELS[CHANNEL_DD_N_HE3]
    proton = CONSISTENCY_CHANNELS[CHANNEL_DD_P_T]
    account = CONSISTENCY_CHANNELS[CHANNEL_DD_HE4_ACCOUNT]
    gamma = CONSISTENCY_CHANNELS[CHANNEL_DD_GAMMA_HE4]
    tsc = CONSISTENCY_CHANNELS[CHANNEL_TSC_4D]

    assert neutron.q_mev == pytest.approx(3.269)
    assert neutron.q_mev != pytest.approx(23.85)
    assert neutron.neutron_branch is True
    assert proton.q_mev == pytest.approx(4.033)
    assert account.q_mev == pytest.approx(23.85)
    assert gamma.q_mev == pytest.approx(23.847)
    assert tsc.q_mev == pytest.approx(47.6)
    assert tsc.he4_per_event == 2

    inverse_n = inverse_required_rate(
        1.0,
        channel_id=CHANNEL_DD_N_HE3,
        deposited_fraction=1.0,
        energy_momentum_sink="neutron_escape",
    )
    assert inverse_n["q_MeV"] == pytest.approx(3.269)
    assert inverse_n["required_event_rate_s"] != pytest.approx(
        inverse_required_rate(
            1.0,
            channel_id=CHANNEL_DD_HE4_ACCOUNT,
            deposited_fraction=1.0,
            energy_momentum_sink=SINK,
        )["required_event_rate_s"]
    )
    assert inverse_n["produced_he4_per_day"] == 0.0


def test_four_d_event_uses_47p6_mev_and_two_alphas() -> None:
    result = inverse_required_rate(
        1.0,
        channel_id=CHANNEL_TSC_4D,
        deposited_fraction=1.0,
        energy_momentum_sink=SINK,
    )
    q_j = 47.6e6 * const.e
    assert result["q_MeV"] == pytest.approx(47.6)
    assert result["q_J"] == pytest.approx(q_j, rel=1e-12)
    assert result["required_event_rate_s"] == pytest.approx(1.0 / q_j, rel=1e-12)
    assert result["he4_per_event"] == 2
    assert result["produced_he4_per_day"] == pytest.approx(2.0 * result["required_event_rate_s"] * 86400.0)
    assert result["claim_tier"] == "speculative_exploratory"
    assert result["output_kind"] == "conditional_requirement"


def test_forward_chain_keeps_produced_recovered_detected_separate() -> None:
    rate = 2.62e11
    duration = 86400.0
    result = forward_consistency(
        rate,
        channel_id=CHANNEL_DD_HE4_ACCOUNT,
        deposited_fraction=1.0,
        energy_momentum_sink=SINK,
        duration_s=duration,
        recovery_efficiency={"He4": 0.5},
        detection_efficiency={"He4": 0.4},
        observed_power_W=1.1,
        observed_counts={"He4": 1.0e15},
    )
    produced = result["inventory"]["produced"]["He4"]
    recovered = result["inventory"]["recovered"]["He4"]
    detected = result["inventory"]["detected"]["He4"]
    assert produced == pytest.approx(rate * duration)
    assert recovered == pytest.approx(0.5 * produced)
    assert detected == pytest.approx(0.4 * recovered)
    assert produced != recovered != detected
    assert result["deposited_power_W"] == pytest.approx(rate * result["q_J"])
    assert result["residuals"]["heat_W"] == pytest.approx(1.1 - result["deposited_power_W"])
    assert result["residuals"]["counts"]["He4"] == pytest.approx(1.0e15 - detected)
    assert result["predicted_yield"] is False
    assert result["output_kind"] == "conditional_requirement"


def test_missing_recovery_or_detection_is_not_copied_from_produced() -> None:
    result = forward_consistency(
        1.0e8,
        channel_id=CHANNEL_DD_HE4_ACCOUNT,
        deposited_fraction=0.5,
        energy_momentum_sink=SINK,
        duration_s=10.0,
    )
    produced = result["inventory"]["produced"]["He4"]
    assert produced == pytest.approx(1.0e9)
    assert result["inventory"]["recovered"]["He4"] is None
    assert result["inventory"]["detected"]["He4"] is None
    assert result["inventory"]["recovered_status"] == "not_supplied"
    assert result["inventory"]["detected_status"] == "not_supplied"
    assert result["residuals"]["counts"]["He4"] is None
    assert result["residuals"]["heat_W"] is None


def test_neutron_branch_forward_inventory_has_no_helium4() -> None:
    result = forward_consistency(
        1.0e6,
        channel_id=CHANNEL_DD_N_HE3,
        deposited_fraction=0.3,
        energy_momentum_sink="neutron_escape",
        duration_s=1.0,
        recovery_efficiency={"n": 0.0, "He3": 0.8},
        detection_efficiency={"n": 0.0, "He3": 0.5},
    )
    assert "He4" not in result["inventory"]["produced"]
    assert result["inventory"]["produced"]["n"] == pytest.approx(1.0e6)
    assert result["inventory"]["produced"]["He3"] == pytest.approx(1.0e6)
    assert result["inventory"]["recovered"]["n"] == 0.0
    assert result["inventory"]["detected"]["He3"] == pytest.approx(0.4 * 1.0e6)
    assert result["q_MeV"] != pytest.approx(23.85)
    shares = result["product_kinetic_MeV"]
    assert shares["n"] > shares["He3"]
    assert shares["n"] + shares["He3"] == pytest.approx(result["q_MeV"], rel=1e-4)


def test_honesty_locks_and_not_a_predicted_yield() -> None:
    result = inverse_required_rate(
        0.001,
        channel_id=CHANNEL_DD_HE4_ACCOUNT,
        deposited_fraction=1.0,
        energy_momentum_sink=SINK,
    )
    assert result["lenr_proved"] is False
    assert result["eq_open_stay_open"] is True
    assert result["rh_theta_scoring"] is False
    assert result["predicted_yield"] is False
    assert result["output_kind"] == "conditional_requirement"
    assert result["energy_momentum_sink"] == SINK
    assert math.isfinite(result["required_event_rate_s"])


def test_calculator_is_not_imported_by_scoring_or_oracle() -> None:
    import ast
    from pathlib import Path

    root = Path(__file__).resolve().parents[2] / "app" / "physics_engine"
    forbidden_importers = (
        root / "theory_scoring.py",
        root / "decision_oracle.py",
        root / "open_questions.py",
    )
    for path in forbidden_importers:
        if not path.exists():
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        names = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                names.append(node.module)
        assert not any("consistency_calculator" in name for name in names), path
