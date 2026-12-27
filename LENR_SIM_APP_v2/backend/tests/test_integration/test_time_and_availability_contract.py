"""Follow-up review 2026-12-22 suggested PR 1: time and availability."""
from __future__ import annotations

import math

import pytest
from fastapi.testclient import TestClient

SYNTHETIC_RATE = 2.0e10
VOLUME_M3 = 1.0e-6
DUTY = 0.5

PD_D_REQUEST = {
    "bubble": {
        "ambient_temperature_k": 300,
        "initial_radius_um": 10,
        "driving_pressure_bar": 1.5,
        "frequency_khz": 20,
    },
    "material": {"host_material": "palladium", "reactant": "deuterium"},
    "lattice": {"loading_ratio": 0.9},
    "electrolyte": {
        "family": "li",
        "species": "lioh",
        "molarity_mol_l": 0.3,
        "solvent_type": "d2o",
    },
    "num_cycles": 2,
    "include_dynamics_comparison": False,
    "active_volume_m3": VOLUME_M3,
    "duty_fraction": DUTY,
    "rate_mode": "two_body",
}

NI_H_REQUEST = {
    "bubble": {
        "ambient_temperature_k": 500,
        "initial_radius_um": 8.3,
        "driving_pressure_bar": 2,
        "frequency_khz": 25,
    },
    "material": {"host_material": "nickel", "reactant": "hydrogen"},
    "lattice": {"loading_ratio": 0.85},
    "electrolyte": {
        "family": "k",
        "species": "koh",
        "molarity_mol_l": 0.35,
        "solvent_type": "d2o",
    },
    "num_cycles": 2,
    "include_dynamics_comparison": False,
    "active_volume_m3": VOLUME_M3,
    "duty_fraction": DUTY,
    "rate_mode": "two_body",
    "excess_power_W": 1.0,
}


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def _synthetic_rate_block(*_args, **_kwargs):
    return {
        "rate": {
            "rate_per_m3_s": SYNTHETIC_RATE,
            "rate_status": "computed",
            "mode": "two_body",
            "claim_tier": "established_reference",
            "provenance": {
                "rate_value_status": "finite",
                "log10_rate_per_m3_s": math.log10(SYNTHETIC_RATE),
            },
            "reaction": {
                "reaction_id": "D(d,n)He3",
                "spec": {"q_value_mev": 3.269},
            },
        },
        "inputs": {"evaluated_at": "collapse_peak"},
    }


@pytest.fixture
def client() -> TestClient:
    return _client()


@pytest.mark.parametrize(
    "payload,cycles,on_time_s",
    [
        ({**PD_D_REQUEST, "num_cycles": 1}, 1, 2.5e-5),
        (PD_D_REQUEST, 2, 5.0e-5),
        (NI_H_REQUEST, 2, 4.0e-5),
    ],
)
def test_active_duty_uses_seconds(client, payload, cycles, on_time_s) -> None:
    body = dict(payload)
    body["num_cycles"] = cycles
    response = client.post("/api/unified/bubble-lattice", json=body)
    assert response.status_code == 200
    when = response.json()["open_questions"]["when"]
    assert math.isclose(when["duty_cycle_s"], on_time_s, rel_tol=1e-12, abs_tol=0)
    assert when["simulated_duration_s"] == pytest.approx(on_time_s / DUTY)


def test_uniform_count_or_withheld_peak(client) -> None:
    response = client.post("/api/unified/bubble-lattice", json=PD_D_REQUEST)
    assert response.status_code == 200
    run = response.json()
    events = run["open_questions"]["when"]["active_expected_events"]
    rate = run["reaction_rate_engine"]["rate"]["rate_per_m3_s"]
    assert rate > 0
    if events.get("n_events") is None:
        assert events.get("status") not in (None, "computed", "exact_zero")
        assert events.get("note")
        return
    assert math.isclose(
        events["n_events"], rate * VOLUME_M3 * 1.0e-4 * DUTY, rel_tol=1e-10, abs_tol=0
    )
    assert events["time_s"] == pytest.approx(1.0e-4)
    assert events["peak_rate_approximation"] is True
    assert events["empirical_yield_available"] is False
    assert "peak rate" in events["note"].lower()


def test_unsupported_count_is_unavailable(client) -> None:
    response = client.post("/api/unified/bubble-lattice", json=NI_H_REQUEST)
    assert response.status_code == 200
    run = response.json()
    assert run["reaction_rate_engine"]["rate"]["rate_status"] == "unsupported_channel"
    assert run["reaction_rate_engine"]["rate"]["rate_per_m3_s"] is None
    events = run["open_questions"]["when"]["active_expected_events"]
    assert events.get("n_events") is None and events.get("log10_n_events") is None
    assert events.get("status") not in (None, "computed", "exact_zero")


def test_unsupported_has_no_threshold_verdict(client) -> None:
    response = client.post("/api/unified/bubble-lattice", json=NI_H_REQUEST)
    assert response.status_code == 200
    open_questions = response.json()["open_questions"]
    assert open_questions["when"]["threshold_crossed"] is None
    assert open_questions["when"]["R_mode_per_m3_s"] is None
    assert open_questions["working_hypothesis"]["q3"]["threshold_crossed"] is None
    assert open_questions["working_hypothesis"]["q3"]["R_mode_per_m3_s"] is None


def test_neutron_branch_remains_identified(client) -> None:
    response = client.post("/api/unified/bubble-lattice", json=PD_D_REQUEST)
    rate = response.json()["reaction_rate_engine"]["rate"]
    assert rate["reaction"]["reaction_id"] == "D(d,n)He3"
    assert math.isclose(rate["reaction"]["spec"]["q_value_mev"], 3.269, rel_tol=1e-6)


def test_paper_reference_stays_frozen(client) -> None:
    for payload in (PD_D_REQUEST, NI_H_REQUEST):
        response = client.post("/api/unified/bubble-lattice", json=payload)
        assert response.status_code == 200
        assert (
            response.json()["open_questions"]["when"]["two_body_reference_log10_n"]
            == -40
        )


def test_legacy_simulate_keeps_seconds_contract(client) -> None:
    payload = {
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "environmental": {"temperature": 320.0, "pressure": 101325.0},
        "lattice": {"loading_ratio": 0.9},
        "time_steps": 10,
        "total_time": 20.0,
        "duty_fraction": 0.5,
        "active_volume_m3": VOLUME_M3,
    }
    response = client.post("/api/unified/simulate", json=payload)
    assert response.status_code == 200
    when = response.json()["open_questions"]["when"]
    assert when["duty_cycle_s"] == 10.0
    events = when["active_expected_events"]
    if events.get("status") == "computed":
        assert events["time_s"] == pytest.approx(20.0)


@pytest.mark.parametrize("include_comparison", [False, True])
@pytest.mark.parametrize(
    "cycles,frequency_khz,expected_n",
    [
        (2, 20.0, 1.0),
        (1, 20.0, 0.5),
        (2, 25.0, 0.8),
    ],
)
def test_synthetic_uniform_rate_counts(
    client, monkeypatch, include_comparison, cycles, frequency_khz, expected_n
) -> None:
    monkeypatch.setattr(
        "app.api.routes.unified_simulation.build_bubble_rate_engine_block",
        _synthetic_rate_block,
    )
    payload = {
        **PD_D_REQUEST,
        "num_cycles": cycles,
        "include_dynamics_comparison": include_comparison,
        "bubble": {**PD_D_REQUEST["bubble"], "frequency_khz": frequency_khz},
    }
    response = client.post("/api/unified/bubble-lattice", json=payload)
    assert response.status_code == 200
    events = response.json()["open_questions"]["when"]["active_expected_events"]
    assert events["status"] == "computed"
    assert events["n_events"] == pytest.approx(expected_n)
    duration = cycles / (frequency_khz * 1.0e3)
    assert events["time_s"] == pytest.approx(duration)
    assert response.json()["open_questions"]["when"]["duty_cycle_s"] == pytest.approx(
        duration * DUTY
    )


def _unavailable_open_questions(rate_block):
    from app.physics_engine.open_questions import build_open_questions

    return build_open_questions(
        route_mode="bubble_lattice",
        rate_mode="two_body",
        rate_block=rate_block,
        total_time=1.0e-4,
        duty_fraction=DUTY,
        active_volume_m3=VOLUME_M3,
        time_basis_supplied=True,
        observations={"excess_power_W": 1.0},
    )


def _assert_rate_stays_unavailable(block, *, status=None) -> None:
    events = block["when"]["active_expected_events"]
    assert events["n_events"] is None
    assert events["log10_n_events"] is None
    assert events["status"] not in (None, "computed", "exact_zero")
    if status is not None:
        assert events["status"] == status
    assert block["when"]["threshold_crossed"] is None
    assert block["when"]["R_mode_per_m3_s"] is None
    assert block["working_hypothesis"]["q3"]["threshold_crossed"] is None
    assert block["working_hypothesis"]["q3"]["R_mode_per_m3_s"] is None
    assert block["lenr_proved"] is False


def test_empty_rate_block_stays_unavailable() -> None:
    _assert_rate_stays_unavailable(_unavailable_open_questions({}), status="missing")


def test_missing_linear_rate_stays_unavailable() -> None:
    _assert_rate_stays_unavailable(
        _unavailable_open_questions(
            {
                "rate": {
                    "rate_status": "computed",
                    "provenance": {"rate_value_status": "finite"},
                }
            }
        ),
        status="missing",
    )


@pytest.mark.parametrize("bad_rate", [float("nan"), float("inf"), float("-inf"), -1.0])
def test_nonfinite_or_negative_rate_stays_unavailable(bad_rate) -> None:
    _assert_rate_stays_unavailable(
        _unavailable_open_questions(
            {
                "rate": {
                    "rate_per_m3_s": bad_rate,
                    "rate_status": "computed",
                    "provenance": {"rate_value_status": "finite"},
                }
            }
        ),
        status="invalid",
    )


def test_save_export_fields_follow_corrected_duration(client) -> None:
    response = client.post("/api/unified/bubble-lattice", json=PD_D_REQUEST)
    assert response.status_code == 200
    run = response.json()
    assert run["collapse_results"]["time_basis"]["simulated_duration_s"] == pytest.approx(
        1.0e-4
    )
    events = run["open_questions"]["when"]["active_expected_events"]
    assert events["time_s"] == pytest.approx(1.0e-4)
    q_yield = run["open_questions"]["q_integrated_yield"]
    assert q_yield["active_duration_s"] == pytest.approx(5.0e-5)
    assert q_yield["yield_window"] == "drive_time"
    assert q_yield["yield_window_label"] == "drive time"
    nih = client.post("/api/unified/bubble-lattice", json=NI_H_REQUEST).json()
    assert nih["open_questions"]["when"]["active_expected_events"]["n_events"] is None
    assert nih["open_questions"]["lenr_proved"] is False
    assert nih["open_questions"]["q_statistical"]["status"] != "CLOSED"
