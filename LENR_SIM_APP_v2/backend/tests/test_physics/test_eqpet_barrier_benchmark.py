"""Review 03 p1-tsc-eqpet-barrier-benchmark: listing and corrected EQPET port.

Paper-model estimates only. Mismatches are recorded, never tuned.
The module stays out of the 30-theory registry and must not feed scoring,
EQ-OPEN discharge, claim tiers, or ``lenr_proved``.
"""
from __future__ import annotations

import ast
import math
from pathlib import Path

import pytest

from app.physics_engine.eqpet_benchmark import eqpet_barrier_benchmark_report
from app.physics_engine.eqpet_benchmark.constants import (
    CORRECTED,
    LISTING_FAITHFUL,
    corrected_gamow_coeff,
    corrected_hbar2_over_2mu_kev_pm2,
    listing_kinetic_length_pm,
)
from app.physics_engine.eqpet_benchmark.gamow import (
    analytic_bare_coulomb_gamma,
    bare_coulomb_limit_gate,
    bare_coulomb_potential_mev,
    mesh_convergence_gate,
    outer_turning_point_fm,
)
from app.physics_engine.eqpet_benchmark.gwf2 import gwf2_search
from app.physics_engine.eqpet_benchmark.hmeqpet import hmeqpet_both_modes, hmeqpet_listing_faithful
from app.physics_engine.eqpet_benchmark.potentials import vs1, vs2_listing
from app.physics_engine.open_questions import build_open_questions
from app.physics_engine.theory_pipeline import get_default_pipeline

pytestmark = pytest.mark.physics

BACKEND = Path(__file__).resolve().parents[2]
REPO = BACKEND.parent.parent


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


def test_report_always_returns_both_modes_and_honesty_tags() -> None:
    report = eqpet_barrier_benchmark_report()
    assert report["modes_reported"] == [LISTING_FAITHFUL, CORRECTED]
    assert report["paper_model_estimate"] is True
    assert report["not_a_measurement"] is True
    assert report["lenr_proved"] is False
    assert report["feeds_scoring"] is False
    assert report["in_theory_registry"] is False
    assert LISTING_FAITHFUL in report and CORRECTED in report
    assert report["listing_faithful"]["listing_mode"] == LISTING_FAITHFUL
    assert report["corrected"]["listing_mode"] == CORRECTED
    _walk_tags(report)
    # CI does not mount the Project store. The recorded notes must still be present.
    assert report["transcription"]["reconciled"] is True
    assert report["transcription"]["exists"] is report["transcription"]["runtime_file_readable"]
    assert "33.8 pm" in " ".join(report["transcription"]["unread_not_reconstructed"])
    missing = eqpet_barrier_benchmark_report(transcription_path="/tmp/eqpet-transcription-absent.md")
    assert missing["transcription"]["exists"] is False
    assert missing["transcription"]["reconciled"] is True
    assert report["printed_tokens"]["nhfe_ddee_vs1"] == "-2.59E+02"
    assert report["plan_review_not_printed"]["bare_00_log10"] == pytest.approx(-1685.0)


def test_ddee_unscaled_mesh_matches_printed_nhfe_token() -> None:
    radius_nm = 10.0e-6 * (15 ** 3)
    listing = vs1(radius_nm, 2.0, 2.0, mode=LISTING_FAITHFUL, program="ddee", units="ev_nm")
    vs2 = vs2_listing(radius_nm, 2.0, 2.0, mode=LISTING_FAITHFUL, program="ddee", units="ev_nm")
    assert radius_nm == pytest.approx(0.03375)
    assert listing["vs1"] == pytest.approx(-258.77, abs=0.02)
    assert vs2["vs2"] == pytest.approx(-445.60, abs=0.05)
    assert vs2["fdd_read_before_set"] == 0.0
    report = eqpet_barrier_benchmark_report()
    # Printed token is -2.59E+02, not the plan token -259.0. Radius token is 3.38E-02 nm.
    assert report["listing_faithful"]["ddee_mesh_min"]["vs1_ev"] == pytest.approx(-259.0, abs=0.3)
    assert report["listing_faithful"]["ddee_mesh_min"]["radius_nm"] == pytest.approx(0.03375)
    row = next(item for item in report["mismatches"] if item["id"] == "printed_ddee_token_vs_plan_minus_259")
    assert row["paper_value"] == "-2.59E+02"
    assert row["printed_in_uploads"] is True
    # Computed ≈ −258.765 eV agrees with printed -2.59E+02 at printed precision
    # and inside the 2% band. The stored paper value stays the printed token.
    assert row["computed"] == pytest.approx(-258.765, abs=0.01)
    assert row["matched_within_2pct"] is True
    assert row["tuned_to_paper"] is False
    assert row["paper_model_estimate"] is True
    assert row["not_a_measurement"] is True


def test_scaled_dde22_depth_is_recorded_not_tuned() -> None:
    report = eqpet_barrier_benchmark_report()
    scaled = report["corrected"]["scaled_vs_min"]
    # Galley Fig. 10 prints -0.1804 keV at 19.0 pm. Plan -180.3 eV at 19.1 pm is not a source print.
    assert scaled["vs1_ev"] == pytest.approx(-180.4, abs=0.2)
    assert scaled["radius_pm"] == pytest.approx(19.1, abs=0.05)
    row = next(item for item in report["mismatches"] if item["id"] == "scaled_depth_vs_galley_fig10")
    assert row["tuned_to_paper"] is False
    assert row["printed_in_uploads"] is True
    assert "plan-review" in row["note"]


def test_gwf2_listing_fixtures_require_listing_kinetic() -> None:
    d2 = gwf2_search(1.0, 1.0, 1.0, mode=LISTING_FAITHFUL)
    muonic = gwf2_search(207.0, 1.0, 1.0, mode=LISTING_FAITHFUL)
    dde = gwf2_search(2.0, 2.0, 1.0, mode=LISTING_FAITHFUL)
    assert d2["uses_vs2"] is True
    assert d2["rgs_pm"] == pytest.approx(76.69)
    assert d2["egs_kev"] == pytest.approx(-3.51406375627276e-2, rel=1e-12)
    # 0.805 pm / -3.005 keV are galley Figs. 6-7, not an NHFE dump.
    assert muonic["rgs_pm"] == pytest.approx(0.805, abs=5e-4)
    assert muonic["egs_kev"] == pytest.approx(-3.005, abs=5e-4)
    assert dde["rgs_pm"] == pytest.approx(21.82, abs=0.01)
    assert dde["egs_kev"] == pytest.approx(-0.172, abs=5e-4)
    assert dde["potential_mesh_min_kev"] == pytest.approx(-0.1804, abs=5e-4)
    # Listing muonic-dd example keeps μ = 1 amu for the d–d pair; ms = 207 is the quasi-particle mass.
    corrected_mu = gwf2_search(207.0, 1.0, 1.0, mode=CORRECTED)
    assert corrected_mu["reduced_mass_amu"] == pytest.approx(1.0)
    # 0.856 pm is a corrected-port computation, not a source print.
    assert corrected_mu["rgs_pm"] == pytest.approx(0.856, abs=5e-4)
    assert corrected_mu["kinetic_coefficient"] == pytest.approx(
        corrected_hbar2_over_2mu_kev_pm2(1.0), rel=1e-12
    )
    assert muonic["kinetic_coefficient"] == pytest.approx(1.059e-4, rel=1e-12)


def test_kinetic_constants_are_length_versus_energy_length_squared() -> None:
    assert listing_kinetic_length_pm(1.0) == pytest.approx(1.0592e-4, rel=2e-4)
    # 2.090e-2 is CODATA / plan-review, not a printed paper token.
    assert corrected_hbar2_over_2mu_kev_pm2(1.0) == pytest.approx(2.0901e-2, rel=2e-4)
    assert corrected_gamow_coeff() == pytest.approx(0.21874, rel=2e-4)


def test_true_eqpet_misses_stay_unmatched() -> None:
    report = eqpet_barrier_benchmark_report()
    unmatched_ids = {
        "gwf2_kinetic_vs_listing",
        "hmeqpet_tsc_min_bf4_vs_2008",
        "hmeqpet_dde22_bf2_vs_2008",
        "bare_00_plan_review_vs_standard_gamow",
        "hmeqpet_corrected_tsc_min_bf4",
    }
    rows = {item["id"]: item for item in report["mismatches"]}
    for miss_id in unmatched_ids:
        row = rows[miss_id]
        assert row["matched_within_2pct"] is False
        assert row["tuned_to_paper"] is False
    matched = [item for item in report["mismatches"] if item["matched_within_2pct"]]
    assert {item["id"] for item in matched} == {
        "printed_ddee_token_vs_plan_minus_259",
        "plan_r6_33p8_pm_not_in_uploads",
        "scaled_depth_vs_galley_fig10",
    }


def test_hmeqpet_listing_does_not_match_2008_table() -> None:
    tsc = hmeqpet_listing_faithful(21.0)
    dde = hmeqpet_listing_faithful(21800.0)
    assert tsc["mass"] == pytest.approx(43689.0 / 21.0)
    # Listing-port computations. The NHFE HMEQPET listing has no numeric printout.
    assert tsc["bf4"]["value"] == pytest.approx(7.41e-2, rel=0.02)
    assert dde["bf2"]["value"] == pytest.approx(4.27e-18, rel=0.05)
    report = eqpet_barrier_benchmark_report()
    miss_tsc = next(item for item in report["mismatches"] if item["id"] == "hmeqpet_tsc_min_bf4_vs_2008")
    miss_dde = next(item for item in report["mismatches"] if item["id"] == "hmeqpet_dde22_bf2_vs_2008")
    assert miss_tsc["paper_value"] == pytest.approx(1.98e-3)
    assert miss_tsc["matched_within_2pct"] is False
    assert miss_tsc["printed_in_uploads"] is True
    assert "21 fm" in miss_tsc["note"]
    assert miss_dde["paper_value"] == pytest.approx(1.30e-46)
    assert miss_dde["matched_within_2pct"] is False
    assert miss_tsc["tuned_to_paper"] is False


def test_corrected_hmeqpet_tsc_min_barrier_vanishes_and_dde_is_recorded() -> None:
    both = hmeqpet_both_modes(21.0, 0.0)
    assert both["corrected"]["status"] == "barrier_vanishes"
    assert both["corrected"]["bf4"]["value"] == pytest.approx(1.0)
    dde = hmeqpet_both_modes(21800.0, 0.0)["corrected"]
    assert dde["status"] == "integrated"
    assert dde["bf2"]["value"] == pytest.approx(1.10e-23, rel=0.05)
    assert not math.isclose(float(dde["bf2"]["value"]), 7.7e-23, rel_tol=0.2)


def test_bare_coulomb_table_mismatch_is_recorded_in_log10() -> None:
    report = eqpet_barrier_benchmark_report()
    row = next(item for item in report["mismatches"] if item["id"] == "bare_00_plan_review_vs_standard_gamow")
    assert row["paper_value"] == pytest.approx(-1685.0)
    assert row["printed_in_uploads"] is False
    assert row["source_kind"] == "plan_review_not_printed"
    assert row["computed"] == pytest.approx(-915.2, abs=1.0)
    assert row["matched_within_2pct"] is False
    analytic = analytic_bare_coulomb_gamma(0.22e-6, 5.0, 1.0, CORRECTED)
    log10_bf = (-2.0 * analytic["gamma"]) / math.log(10.0)
    assert log10_bf == pytest.approx(row["computed"], rel=1e-6)


def test_cluster_printed_expectation_potential() -> None:
    report = eqpet_barrier_benchmark_report()
    listing = report["listing_faithful"]["cluster_potential"]
    assert listing["vs1_kev"] == pytest.approx(1.40, abs=0.01)
    assert listing["vexpect_kev"] == pytest.approx(-4.47576559663592, rel=1e-12)
    assert report["cluster_printed_rdd2"]["vexpect_kev"] == pytest.approx(-2.31945974025212, rel=1e-12)
    assert report["cluster_listing_defaults"]["ek"] == pytest.approx(6.13)


def test_m11_gates_pass_in_both_modes() -> None:
    for mode in (LISTING_FAITHFUL, CORRECTED):
        bare = bare_coulomb_limit_gate(mode=mode)
        assert bare["passed"] is True
        analytic = analytic_bare_coulomb_gamma(1.0e-2, 5.0, 1.0, mode)
        mesh = mesh_convergence_gate(
            bare_coulomb_potential_mev,
            5.0,
            analytic["b_fm"],
            1.0e-2,
            1.0,
            mode,
        )
        assert mesh["passed"] is True
        turning = outer_turning_point_fm(bare_coulomb_potential_mev, 1.0e-2, 5.0, analytic["b_fm"] * 1.01)
        assert turning == pytest.approx(analytic["b_fm"], rel=1e-3)
    report = eqpet_barrier_benchmark_report()
    assert report["gates"]["bare_coulomb_limit"][LISTING_FAITHFUL]["passed"] is True
    assert report["gates"]["bare_coulomb_limit"][CORRECTED]["passed"] is True
    assert report["gates"]["mesh_convergence"][LISTING_FAITHFUL]["passed"] is True
    assert report["gates"]["turning_points"]["tsc_min_barrier_vanishes"] is True


def test_benchmark_stays_out_of_theory_registry_and_scoring_imports() -> None:
    ids = get_default_pipeline().registered_ids
    assert len(ids) == 30
    assert not any("eqpet" in tid for tid in ids)
    root = BACKEND / "app" / "physics_engine"
    forbidden = (
        root / "theory_scoring.py",
        root / "decision_oracle.py",
        root / "open_questions.py",
        root / "theory_pipeline.py",
    )
    for path in forbidden:
        text = path.read_text(encoding="utf-8")
        assert "eqpet_benchmark" not in text
        tree = ast.parse(text)
        names = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                names.append(node.module)
        assert not any("eqpet" in name for name in names)


def test_markers_and_open_questions_unchanged() -> None:
    markers = (
        BACKEND / "app" / "core" / "config.py",
        REPO / "LENR_SIM_APP_v2" / "frontend" / "package.json",
        REPO / "LENR_SIM_APP_v2" / "frontend" / "src" / "config" / "version.js",
        REPO / "LENR_SIM_APP_v2" / "infrastructure" / "docker" / "Dockerfile.backend",
    )
    for path in markers:
        assert "0.4.4-beta" in path.read_text(encoding="utf-8")
        assert "0.4.5" not in path.read_text(encoding="utf-8")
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
