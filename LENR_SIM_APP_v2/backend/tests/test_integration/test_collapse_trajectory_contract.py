"""
Contract tests for the additive ``collapse_trajectory`` block.

``simulate_collapse`` integrates R(t) and dR/dt, but only scalar peak conditions
were ever reported, so no client could draw the actual collapse curve. The block
is additive: every previously locked field must survive unchanged.
"""

from fastapi.testclient import TestClient


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def _bubble_payload() -> dict:
    return {
        "bubble": {
            "initial_radius_um": 10.0,
            "driving_pressure_bar": 1.5,
            "frequency_khz": 20.0,
            "ambient_temperature_k": 298.0,
        },
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "lattice": {"loading_ratio": 0.9},
        "num_cycles": 2,
    }


def test_collapse_trajectory_is_present_and_plottable() -> None:
    resp = _client().post("/api/unified/bubble-lattice", json=_bubble_payload())
    assert resp.status_code == 200
    trajectory = resp.json()["collapse_trajectory"]

    assert trajectory, "collapse_trajectory must be populated by default"
    for key in ("time_s", "radius_um", "sample_count", "source"):
        assert key in trajectory, f"missing trajectory field: {key}"

    assert trajectory["source"] == "rayleigh_plesset_trajectory"
    assert len(trajectory["time_s"]) == len(trajectory["radius_um"])
    assert trajectory["sample_count"] == len(trajectory["time_s"])
    assert trajectory["sample_count"] > 1


def test_collapse_trajectory_is_bounded_for_transport() -> None:
    """A 200-point cap keeps the payload plottable without shipping the raw grid."""
    trajectory = (
        _client()
        .post("/api/unified/bubble-lattice", json=_bubble_payload())
        .json()["collapse_trajectory"]
    )
    assert trajectory["sample_count"] <= 200  # retained events count inside the cap
    assert trajectory["downsample_step"] >= 1


def test_trajectory_minimum_matches_reported_min_radius() -> None:
    """The collapse instant must survive downsampling, since every peak
    quantity is evaluated there."""
    data = _client().post("/api/unified/bubble-lattice", json=_bubble_payload()).json()
    trajectory = data["collapse_trajectory"]
    reported_min_um = data["collapse_results"]["min_radius_um"]

    idx = trajectory["min_radius_sample_index"]
    assert 0 <= idx < len(trajectory["radius_um"])
    sampled_min = trajectory["radius_um"][idx]

    assert sampled_min == min(trajectory["radius_um"])
    assert sampled_min == abs(sampled_min)
    # Same collapse, so the sampled minimum agrees with the headline value.
    assert abs(sampled_min - reported_min_um) <= max(1e-9, 0.01 * reported_min_um)


def test_retained_extrema_and_endpoint_match_full_output() -> None:
    """Review 06/07: retained max |U| is the engine peak, not a strided ~81 m/s,
    and the last retained sample is the simulated end."""
    data = _client().post("/api/unified/bubble-lattice", json=_bubble_payload()).json()
    trajectory = data["collapse_trajectory"]
    dynamics = data["collapse_results"]["bubble_dynamics"]
    duration_s = data["collapse_results"]["time_basis"]["simulated_duration_s"]

    retained_speed = max(abs(v) for v in trajectory["wall_velocity_m_s"])
    assert retained_speed == dynamics["peak_wall_speed_m_s"]
    assert retained_speed > 300.0
    peak_index = trajectory["retention"]["event_sample_index"]["max_inward_speed"]
    assert trajectory["time_s"][peak_index] == dynamics["peak_wall_speed_time_s"]

    assert trajectory["time_s"][0] == 0.0
    assert abs(trajectory["time_s"][-1] - duration_s) <= 1e-12 * duration_s
    assert duration_s == 1e-4


def test_fitted_vertex_is_flagged_on_the_retained_grid() -> None:
    trajectory = (
        _client()
        .post("/api/unified/bubble-lattice", json=_bubble_payload())
        .json()["collapse_trajectory"]
    )
    flags = trajectory["is_fitted_vertex"]
    assert len(flags) == trajectory["sample_count"]
    assert trajectory["fitted_vertex_sample_indices"] == [
        trajectory["min_radius_sample_index"]
    ]
    retention = trajectory["retention"]
    assert retention["schema"] == "lenr-trajectory-retention-v1"
    assert retention["full_output_sample_count"] > trajectory["sample_count"]
    assert retention["event_sample_index"]["min_radius"] == trajectory["min_radius_sample_index"]


def test_trajectory_radii_are_finite_and_positive() -> None:
    trajectory = (
        _client()
        .post("/api/unified/bubble-lattice", json=_bubble_payload())
        .json()["collapse_trajectory"]
    )
    for radius in trajectory["radius_um"]:
        assert radius > 0.0
        assert radius == radius  # not NaN
    times = trajectory["time_s"]
    assert times == sorted(times), "time samples must stay monotonic"


def test_wall_velocity_is_reported_when_available() -> None:
    trajectory = (
        _client()
        .post("/api/unified/bubble-lattice", json=_bubble_payload())
        .json()["collapse_trajectory"]
    )
    velocities = trajectory.get("wall_velocity_m_s")
    assert velocities is not None, "wall velocity should accompany the radius series"
    assert len(velocities) == len(trajectory["radius_um"])


def test_bubble_dynamics_diagnostics_are_reported() -> None:
    """Solver, mode and peak Mach so a client can tell whether the incompressible
    model was admissible at the wall speeds reached."""
    data = _client().post("/api/unified/bubble-lattice", json=_bubble_payload()).json()
    dynamics = data["collapse_results"]["bubble_dynamics"]

    assert dynamics["mode"] == "rayleigh_plesset"  # opt-in stays opt-in
    assert dynamics["solver"] in {
        "scipy.integrate.solve_ivp(LSODA)",
        "scipy.integrate.solve_ivp(BDF)",
    }
    assert dynamics["peak_mach"] >= 0.0
    assert "bounds_solver_used" in dynamics
    assert dynamics["compressibility_regime"] in {
        "incompressible_valid",
        "compressibility_marginal",
        "compressibility_significant",
    }


def test_limits_include_calculated_bound_fields() -> None:
    data = _client().post("/api/unified/bubble-lattice", json=_bubble_payload()).json()
    limits = data["collapse_results"]["limits"]
    assert "calculated_bound_k" in limits["temperature_k"]
    assert "calculated_bound_pa" in limits["pressure_pa"]
    assert "calculated_bound" in limits["compression_ratio"]
    assert limits["temperature_k"]["value"] == min(
        limits["temperature_k"]["value_raw"],
        limits["temperature_k"]["calculated_bound_k"],
    )


def test_km_auto_select_at_high_drive() -> None:
    payload = _bubble_payload()
    payload["bubble"]["driving_pressure_bar"] = 4.0
    dynamics = (
        _client()
        .post("/api/unified/bubble-lattice", json=payload)
        .json()["collapse_results"]["bubble_dynamics"]
    )
    assert dynamics["bounds_solver_used"] == "keller_miksis"
    assert dynamics["km_auto_selected"] is True
    assert dynamics["mode"] == "keller_miksis"


def test_keller_miksis_mode_is_selectable() -> None:
    payload = _bubble_payload()
    payload["bubble"]["bubble_dynamics_mode"] = "keller_miksis"
    data = _client().post("/api/unified/bubble-lattice", json=payload).json()

    assert data["success"] is True
    assert data["collapse_results"]["bubble_dynamics"]["mode"] == "keller_miksis"


def test_invalid_dynamics_mode_falls_back_not_500() -> None:
    payload = _bubble_payload()
    payload["bubble"]["bubble_dynamics_mode"] = "nonsense_mode"
    response = _client().post("/api/unified/bubble-lattice", json=payload)

    assert response.status_code == 200
    assert response.json()["collapse_results"]["bubble_dynamics"]["mode"] == (
        "rayleigh_plesset"
    )


def test_mechanism_provenance_names_the_screening_kernel() -> None:
    data = _client().post("/api/unified/bubble-lattice", json=_bubble_payload()).json()
    provenance = data["collapse_results"]["mechanism_provenance"]

    assert provenance["screening"]["model"] == "assenbaum_rolfs_gamow_cited_range_v1"
    assert provenance["screening"]["citations"], "screening potential needs citations"
    assert provenance["screening"]["screening_potential_ev"] > 0
    # Casimir at collapse pressures is outside its continuum domain, and says so.
    assert provenance["casimir"]["domain_valid"] is False
    assert "warning" in provenance["casimir"]


def test_existing_bubble_lattice_contract_is_unchanged() -> None:
    """Additivity guard: the trajectory block must not disturb locked fields."""
    data = _client().post("/api/unified/bubble-lattice", json=_bubble_payload()).json()

    assert data["success"] is True
    assert data["contract_version"].endswith("-science-gate-1")
    for field in (
        "collapse_results",
        "peak_conditions",
        "proton_phases",
        "enhancement_timeline",
        "reaction_rate_engine",
        "validation",
    ):
        assert field in data, f"missing locked field: {field}"

    # Reporting limits and saturation provenance stay where clients expect them.
    assert "limits" in data["collapse_results"]
    assert "saturation" in data["peak_conditions"]["enhancement_breakdown"]
    prediction = data["peak_conditions"]["enhancement_breakdown"]["prediction"]
    assert prediction["composition_rule"] == "bubble_grouped_max_product"
    assert "physics_governed" in prediction
    assert "claim_tier_display" in prediction
    assert prediction["claim_tier_display"]["total"] <= 1e5

    # HIP-06 additive spacetime buffer + viz_channels (never invent melt / P_*).
    buffer = data.get("spacetime_sample_buffer") or {}
    assert buffer.get("schema") == "lenr-spacetime-sample-v1"
    assert buffer.get("sample_count", 0) >= 1
    viz_channels = data.get("viz_channels") or {}
    assert viz_channels.get("host.phase_fraction_liquid") is None
    assert viz_channels.get("heat.P_joule") is None
