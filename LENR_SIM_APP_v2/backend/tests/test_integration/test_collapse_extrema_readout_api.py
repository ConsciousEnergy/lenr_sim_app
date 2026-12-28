"""Bubble-lattice API: dual production/resolved collapse readout, production unchanged."""

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.integration


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def _payload(**extra) -> dict:
    return {
        "bubble": {"ambient_temperature_k": 300.0},
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "lattice": {"loading_ratio": 0.9},
        **extra,
    }


def test_default_run_reports_both_extrema_without_switching_production() -> None:
    resp = _client().post("/api/unified/bubble-lattice", json=_payload())
    assert resp.status_code == 200
    body = resp.json()
    collapse = body["collapse_results"]
    readout = collapse["collapse_extrema_readout"]

    assert collapse["min_radius_um"] == pytest.approx(8.205203, rel=1e-5)
    assert collapse["bubble_dynamics"]["extrema_basis"] == "output_grid_samples"
    assert collapse["max_temperature_k"] == pytest.approx(380.15, rel=1e-3)
    assert body["peak_conditions"]["temperature_k"] == pytest.approx(
        collapse["max_temperature_k"]
    )

    assert readout["schema"] == "collapse-extrema-readout-v1"
    assert readout["product_uses"] == "production_output_grid"
    assert readout["peak_conditions_follow"] == "production"
    assert readout["lenr_proved"] is False
    assert readout["production"]["min_radius_m"]["value_um"] == pytest.approx(
        collapse["min_radius_um"]
    )
    assert readout["production"]["min_radius_m"]["time_s"] == pytest.approx(
        collapse["collapse_time_us"] * 1e-6
    )
    assert readout["resolved"]["min_radius_m"]["value_um"] < collapse["min_radius_um"]
    assert readout["resolved"]["min_radius_m"]["value_um"] == pytest.approx(0.0765, rel=0.05)
    assert readout["resolved"]["min_radius_m"]["time_s"] != pytest.approx(
        readout["production"]["min_radius_m"]["time_s"], rel=1e-3
    )
    assert readout["resolved"]["peak_mach"]["value"] > readout["production"]["peak_mach"]["value"]
    assert readout["resolved"]["peak_wall_speed_m_s"]["value"] > 1.0e4
    assert readout["resolved"]["validity"]["within_validity"] is False
    assert "not a laboratory collapse" in readout["note"]
    assert "EQ-OPEN-* stay OPEN" in readout["note"]

    # Auto-switch still uses the production Mach, so default Pd-D stays on RP.
    assert collapse["bubble_dynamics"]["mode"] == "rayleigh_plesset"
    assert collapse["bubble_dynamics"]["km_auto_selected"] is False
    assert readout["production"]["peak_mach"]["value"] < 0.3
    assert readout["resolved"]["peak_mach"]["value"] >= 0.3


def test_km_auto_select_still_follows_production_mach() -> None:
    payload = _payload()
    payload["bubble"] = {"ambient_temperature_k": 300.0, "driving_pressure_bar": 4.0}
    collapse = _client().post("/api/unified/bubble-lattice", json=payload).json()[
        "collapse_results"
    ]
    assert collapse["bubble_dynamics"]["km_auto_selected"] is True
    assert collapse["bubble_dynamics"]["mode"] == "keller_miksis"
    readout = collapse["collapse_extrema_readout"]
    assert readout["production"]["extrema_basis"] == "output_grid_samples"
    assert readout["resolved"]["kind"] == "model_output"
    assert readout["lenr_proved"] is False


def test_readout_is_absent_from_opt_in_comparison_requirement() -> None:
    """The dual readout is on a completed default run; comparison stays opt-in."""
    body = _client().post("/api/unified/bubble-lattice", json=_payload()).json()
    assert body["dynamics_comparison"] == {}
    assert body["collapse_results"]["collapse_extrema_readout"]["schema"] == (
        "collapse-extrema-readout-v1"
    )


def test_default_run_records_unstable_switch_and_keeps_rp_mach() -> None:
    """Default Pd-D stays on RP; sampled and resolved Mach straddle 0.3."""
    collapse = _client().post("/api/unified/bubble-lattice", json=_payload()).json()[
        "collapse_results"
    ]
    readout = collapse["collapse_extrema_readout"]
    stability = collapse["solver_switch_stability"]

    assert collapse["bubble_dynamics"]["km_auto_selected"] is False
    assert collapse["bubble_dynamics"]["mode"] == "rayleigh_plesset"
    assert stability["sampled_mach"] == pytest.approx(readout["production"]["peak_mach"]["value"])
    assert stability["refined_mach"] == pytest.approx(readout["resolved"]["peak_mach"]["value"])
    assert readout["rp_sampled_mach"] == pytest.approx(stability["sampled_mach"])
    assert readout["rp_resolved_mach"] == pytest.approx(stability["refined_mach"])
    assert stability["solver_used"] == "rayleigh_plesset"
    assert stability["branch_stable"] is False
    assert stability["unqualified_comparison_allowed"] is False
    assert stability["lenr_proved"] is False


def test_km_switch_keeps_resolved_rp_mach_on_the_readout() -> None:
    payload = _payload()
    payload["bubble"] = {"ambient_temperature_k": 300.0, "driving_pressure_bar": 4.0}
    collapse = _client().post("/api/unified/bubble-lattice", json=payload).json()[
        "collapse_results"
    ]
    readout = collapse["collapse_extrema_readout"]
    stability = collapse["solver_switch_stability"]

    assert collapse["bubble_dynamics"]["km_auto_selected"] is True
    assert collapse["bubble_dynamics"]["mode"] == "keller_miksis"
    assert stability["solver_used"] == "keller_miksis"
    assert stability["sampled_mach"] >= 0.3
    assert readout["rp_sampled_mach"] == pytest.approx(stability["sampled_mach"])
    assert "rp_resolved_mach" in readout
    if stability["refined_mach"] is None:
        assert readout["rp_resolved_mach"] is None
        assert stability["branch_stable"] is False
        assert stability["unqualified_comparison_allowed"] is False
    else:
        assert readout["rp_resolved_mach"] == pytest.approx(stability["refined_mach"])


def test_unstable_branch_marks_opt_in_comparison_unqualified() -> None:
    body = _client().post(
        "/api/unified/bubble-lattice",
        json=_payload(include_dynamics_comparison=True),
    ).json()
    stability = body["collapse_results"]["solver_switch_stability"]
    comparison = body["dynamics_comparison"]
    assert stability["branch_stable"] is False
    assert comparison["schema"] == "rp-km-comparison-v1"
    assert comparison["unqualified_comparison_allowed"] is False
    assert comparison["comparison_withheld"] is True
    assert comparison["solver_switch"]["decision_stable"] is False
