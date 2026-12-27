"""Selected-branch heat floor must not silently use the 23.8 MeV account."""

from __future__ import annotations

import pytest
from scipy import constants as const

from app.physics_engine.open_questions import build_open_questions

RATE = 5.0e17
VOLUME_M3 = 1.0e-6
POWER_W = 1.0
Q_NEUTRON_MEV = 3.269


def _neutron_rate_block() -> dict:
    return {
        "rate": {
            "rate_per_m3_s": RATE,
            "rate_status": "computed",
            "mode": "two_body",
            "provenance": {"rate_value_status": "finite"},
            "reaction": {
                "reaction_id": "D(d,n)He3",
                "spec": {"q_value_mev": Q_NEUTRON_MEV},
            },
        }
    }


def _max_average_power_w(q_mev: float, duty: float) -> float:
    q_j = q_mev * 1e6 * const.e
    return RATE * VOLUME_M3 * q_j * duty


@pytest.mark.parametrize("duty", [1.0, 0.5])
def test_neutron_branch_does_not_cross_1w_on_helium_account(duty: float) -> None:
    block = build_open_questions(
        route_mode="bubble_lattice",
        time_basis_supplied=True,
        total_time=1.0,
        observations={"excess_power_W": POWER_W},
        rate_block=_neutron_rate_block(),
        duty_fraction=duty,
        active_volume_m3=VOLUME_M3,
        rate_basis="uniform_on_state",
    )
    when = block["when"]
    assert _max_average_power_w(Q_NEUTRON_MEV, duty) < POWER_W
    assert when["selected_q_mev"] == pytest.approx(Q_NEUTRON_MEV)
    assert when["threshold_crossed"] is False
    assert when["R_obs_per_m3_s"] == pytest.approx(
        POWER_W / (Q_NEUTRON_MEV * 1e6 * const.e * VOLUME_M3 * duty)
    )
    helium_floor = block["working_hypothesis"]["q3"]["R_obs_per_m3_s"]
    assert when["helium4_scenario_R_obs_per_m3_s"] == pytest.approx(helium_floor)
    assert when["R_obs_per_m3_s"] != pytest.approx(helium_floor)
    assert when["recovery_fraction_eta"] == pytest.approx(1.0)
    assert when["eta_min"] == pytest.approx(0.0)
    assert when["eta_max"] == pytest.approx(1.0)
    assert when["heat_bound_verdict"] == "cannot_meet"
    assert when["selected_branch_max_power_W"] < POWER_W


def test_missing_branch_q_withholds_heat_comparison() -> None:
    block = build_open_questions(
        route_mode="bubble_lattice",
        observations={"excess_power_W": POWER_W},
        rate_block={
            "rate": {
                "rate_per_m3_s": RATE,
                "rate_status": "computed",
                "mode": "two_body",
            }
        },
        active_volume_m3=VOLUME_M3,
    )
    assert block["when"]["threshold_crossed"] is None
    assert block["when"]["R_obs_per_m3_s"] is None
    assert "23.8" in (block["when"]["heat_comparison_reason"] or "")
