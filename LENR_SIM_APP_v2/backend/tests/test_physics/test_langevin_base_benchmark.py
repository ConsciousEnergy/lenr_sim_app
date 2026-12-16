"""Review 03 p1-tsc-langevin-base-reproduction: deterministic base Langevin port.

Paper-model estimates only. Mismatches are recorded, never tuned.
The module stays out of the 30-theory registry and must not feed scoring,
EQ-OPEN discharge, claim tiers, or ``lenr_proved``.
"""
from __future__ import annotations

import ast
import math
from pathlib import Path

import pytest

from app.physics_engine.langevin_benchmark import langevin_base_benchmark_report
from app.physics_engine.langevin_benchmark.constants import (
    GRADIENT_CONSISTENT,
    LENGTH_TOLERANCE,
    LISTING_FAITHFUL,
    LISTING_FMREV_DEUTERON,
    TIME_TOLERANCE,
    mass_convention,
)
from app.physics_engine.langevin_benchmark.fixtures import (
    FACE_OLD,
    face_case,
    muonic_dd,
    z141_shared_force_rows,
)
from app.physics_engine.langevin_benchmark.force import (
    analytic_derivative,
    listed_derivative,
    vs1_parts,
)
from app.physics_engine.langevin_benchmark.integrate import schedule_dt
from app.physics_engine.open_questions import build_open_questions
from app.physics_engine.theory_pipeline import get_default_pipeline
from app.physics_engine.theories.takahashi_tsc import TakahashiTSCTheory

pytestmark = pytest.mark.physics

BACKEND = Path(__file__).resolve().parents[2]
REPO = BACKEND.parent.parent


@pytest.fixture(scope="module")
def report() -> dict:
    return langevin_base_benchmark_report()


def _walk_tags(node: object) -> None:
    if isinstance(node, dict):
        if "listing_mode" in node:
            assert node["paper_model_estimate"] is True
            assert node["not_a_measurement"] is True
            assert node["lenr_proved"] is False
            assert node["feeds_scoring"] is False
            assert node["feeds_eq_open"] is False
            assert node["feeds_claim_tiers"] is False
        for value in node.values():
            _walk_tags(value)
    elif isinstance(node, list):
        for value in node:
            _walk_tags(value)


def test_report_always_returns_both_modes_and_honesty_tags(report: dict) -> None:
    assert report["modes_reported"] == [LISTING_FAITHFUL, GRADIENT_CONSISTENT]
    assert report["paper_model_estimate"] is True
    assert report["not_a_measurement"] is True
    assert report["lenr_proved"] is False
    assert report["feeds_scoring"] is False
    assert report["feeds_eq_open"] is False
    assert report["feeds_claim_tiers"] is False
    assert report["in_theory_registry"] is False
    assert report["deterministic_only"] is True
    assert report["face_rule_policy"] == "both_side_by_side"
    assert report["jcf14_listing_read"] is True
    assert report["tolerances"]["time_relative"] == pytest.approx(TIME_TOLERANCE)
    assert report["tolerances"]["length_relative"] == pytest.approx(LENGTH_TOLERANCE)
    assert report[LISTING_FAITHFUL]["listing_mode"] == LISTING_FAITHFUL
    assert report[GRADIENT_CONSISTENT]["listing_mode"] == GRADIENT_CONSISTENT
    _walk_tags(report)
    missing = langevin_base_benchmark_report(
        independent_port_path="/tmp/langevin-independent-port-absent.md",
    )
    assert missing["independent_port"]["exists"] is False
    assert report["independent_port"]["exists"] is Path(report["independent_port"]["path"]).is_file()


def test_force_ratios_match_the_read_listing() -> None:
    probes = (
        (1.0, 1.0, 20.0, 0.9846),
        (1.0, 1.0, 74.0, 0.1006),
        (1.0, 1.41, 74.0, 14.016),
        (2.0, 2.0, 20.0, 9.923),
    )
    for mass, charge, radius, ratio in probes:
        listed = listed_derivative(radius, mass, charge)
        analytic = analytic_derivative(radius, mass, charge)
        assert listed / analytic == pytest.approx(ratio, rel=2e-3)
        step = 1.0e-4
        numerical = (
            vs1_parts(radius + step, mass, charge, include_vh=True)["vs1"]
            - vs1_parts(radius - step, mass, charge, include_vh=True)["vs1"]
        ) / (2.0 * step)
        assert analytic == pytest.approx(numerical, rel=1e-6, abs=1e-9)


def test_vh_changes_vs1_and_not_the_listed_force() -> None:
    with_vh = vs1_parts(74.0, 2.0, 2.0, include_vh=True)["vs1"]
    without_vh = vs1_parts(74.0, 2.0, 2.0, include_vh=False)["vs1"]
    assert with_vh - without_vh == pytest.approx(-0.0136 * 4.0 * 2.0)
    assert math.isfinite(listed_derivative(74.0, 2.0, 2.0))


def test_step_schedule_matches_listing_thresholds() -> None:
    tdt = 0.1
    assert schedule_dt(20.1, tdt) == pytest.approx(tdt)
    assert schedule_dt(20.0, tdt) == pytest.approx(0.1 * tdt)
    assert schedule_dt(5.0, tdt) == pytest.approx(0.01 * tdt)
    assert schedule_dt(1.0, tdt) == pytest.approx(0.001 * tdt)
    assert schedule_dt(0.5, tdt) == pytest.approx(0.0001 * tdt)
    assert schedule_dt(0.05, tdt) == pytest.approx(0.00001 * tdt)


def test_listing_old_face_is_inside_time_tolerance_and_new_face_is_recorded(report: dict) -> None:
    listing = report[LISTING_FAITHFUL]["face_rules_side_by_side"]
    gradient = report[GRADIENT_CONSISTENT]["face_rules_side_by_side"]
    assert listing["old"]["to_20_fm_fs"] == pytest.approx(1.450187, rel=1e-6)
    assert listing["new"]["to_20_fm_fs"] == pytest.approx(2.809175, rel=1e-6)
    assert gradient["old"]["to_20_fm_fs"] == pytest.approx(1.745383, rel=1e-6)
    assert gradient["new"]["to_20_fm_fs"] == pytest.approx(3.154093, rel=1e-6)
    by_id = {row["id"]: row for row in report["mismatches"]}
    assert by_id["listing_faithful_old_face_vs_jcf14_1p4fs"]["matched_within_diadon_tolerance"] is True
    assert by_id["listing_faithful_new_face_vs_jcf14_3p6fs"]["matched_within_diadon_tolerance"] is False
    assert by_id["gradient_consistent_old_face_vs_jcf14_1p4fs"]["matched_within_diadon_tolerance"] is False
    assert by_id["gradient_consistent_new_face_vs_jcf14_3p6fs"]["matched_within_diadon_tolerance"] is False
    for row in report["mismatches"]:
        assert row["tuned_to_paper"] is False
        assert row["paper_model_estimate"] is True
        assert row["not_a_measurement"] is True


def test_length_fixtures_are_recorded_not_retuned(report: dict) -> None:
    by_id = {row["id"]: row for row in report["mismatches"]}
    mu = by_id["listing_faithful_muonic_gs_vs_0p79pm"]
    d3 = by_id["listing_faithful_d3_gs_vs_85pm"]
    assert mu["computed"] == pytest.approx(0.699588, rel=1e-5)
    assert mu["matched_within_diadon_tolerance"] is False
    assert d3["computed"] == pytest.approx(79.5290, rel=1e-4)
    assert d3["matched_within_diadon_tolerance"] is False
    grad_mu = by_id["gradient_consistent_muonic_gs_vs_0p79pm"]
    assert grad_mu["computed"] == pytest.approx(49.1629, rel=1e-4)
    assert grad_mu["matched_within_diadon_tolerance"] is False
    assert "2D+" in report[LISTING_FAITHFUL]["muonic_dd"]["geometry_assumption"]


def test_z141_shared_force_rows_are_not_a_ddl2_reproduction() -> None:
    listing = z141_shared_force_rows(LISTING_FAITHFUL)
    gradient = z141_shared_force_rows(GRADIENT_CONSISTENT)
    assert listing["ddl2_reproduction"] is False
    assert listing["within_length_tolerance"] is True
    assert listing["max_relative_error"] == pytest.approx(0.00317357, rel=1e-4)
    assert listing["within_plan_0p3pct"] is False
    assert listing["worst"]["column"] == "vs_kev"
    assert len(listing["comparisons"]) == 10
    assert gradient["max_relative_error"] > 0.90
    assert gradient["worst"]["column"] == "balance"


def test_array_cap_is_not_a_physics_stop() -> None:
    muonic = muonic_dd(LISTING_FAITHFUL, 0.846, 0.1)
    assert muonic["array_cap_applied"] is False
    assert muonic["steps"] > 2000
    collapsed = face_case(FACE_OLD, 0.846, 0.1, LISTING_FAITHFUL)
    assert collapsed["array_cap_applied"] is False
    assert collapsed["first_cross"]["to_20_fm_fs"] is not None


def test_numerical_gates_and_sensitivity(report: dict) -> None:
    for mode in (LISTING_FAITHFUL, GRADIENT_CONSISTENT):
        gates = report["gates"][mode]
        assert gates["step_halving"]["within_time_tolerance"] is True
        assert gates["alternate_integrator"]["within_time_tolerance"] is True
        assert gates["alternate_integrator"]["integrator"] == "solve_ivp_DOP853"
        assert gates["alternate_integrator"]["initial_state"] == "listing_first_row"
        rows = report["sensitivity"][mode]
        biases = {row["bias"] for row in rows}
        radii = {row["r0_pm"] for row in rows}
        speeds = {row["v0_pm_per_fs"] for row in rows}
        faces = {row["face_rule"] for row in rows}
        assert {0.846, 0.873, 0.91} <= biases
        assert {74.0, 138.0} <= radii
        assert {0.5, 1.0, 2.0} <= speeds
        assert faces == {"old_face_rule", "new_face_rule"}
    mass = mass_convention()
    assert mass["listing_fmrev_deuteron"] == pytest.approx(LISTING_FMREV_DEUTERON)
    assert mass["codata_inverse_deuteron_mass"] != pytest.approx(LISTING_FMREV_DEUTERON, rel=1e-3)
    assert "365 eV" in mass["author_note"]
    assert report["mass_convention"]["kinetic_energy"].startswith("ED = V^2")


def test_scaffold_stays_unscored_and_benchmark_stays_out_of_registry() -> None:
    result = TakahashiTSCTheory().calculate(
        {"temperature": 300.0, "loading_ratio": 0.9, "pressure": 1e5, "electron_density": 1e28},
        {},
    )
    provenance = result.provenance or {}
    assert provenance.get("p1_rebuild_status") == "started_scaffold"
    assert "langevin_tsc_condensation_trajectory" in provenance.get("p1_rebuild_targets", [])
    report = langevin_base_benchmark_report()
    assert report["scaffold_target"] == "langevin_tsc_condensation_trajectory"
    ids = get_default_pipeline().registered_ids
    assert len(ids) == 30
    assert not any("langevin" in tid for tid in ids)
    root = BACKEND / "app" / "physics_engine"
    forbidden = (
        root / "theory_scoring.py",
        root / "decision_oracle.py",
        root / "open_questions.py",
        root / "theory_pipeline.py",
        root / "theories" / "takahashi_tsc.py",
    )
    for path in forbidden:
        text = path.read_text(encoding="utf-8")
        assert "langevin_benchmark" not in text
        tree = ast.parse(text)
        names = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                names.append(node.module)
        assert not any("langevin_benchmark" in name for name in names)


def test_markers_and_open_questions_unchanged() -> None:
    markers = (
        BACKEND / "app" / "core" / "config.py",
        REPO / "LENR_SIM_APP_v2" / "frontend" / "package.json",
        REPO / "LENR_SIM_APP_v2" / "frontend" / "src" / "config" / "version.js",
        REPO / "LENR_SIM_APP_v2" / "infrastructure" / "docker" / "Dockerfile.backend",
    )
    for path in markers:
        assert "0.4.3-beta" in path.read_text(encoding="utf-8")
        assert "0.4.4" not in path.read_text(encoding="utf-8")
    block = build_open_questions(route_mode="legacy_unified_model")
    assert block["lenr_proved"] is False
    assert block["open_ids"] == [
        "EQ-OPEN-MEV-01",
        "EQ-OPEN-RAD-01",
        "EQ-OPEN-RATE-01",
        "EQ-OPEN-EC-01",
        "EQ-OPEN-YIELD-01",
    ]
    for key in (
        "q_mev_gap",
        "q_radiation",
        "q_statistical",
        "q_electron_capture",
        "q_integrated_yield",
    ):
        assert block[key]["id"].startswith("EQ-OPEN-")
        assert block[key]["status"] not in ("CLOSED", "DISCHARGED", "RESOLVED")
