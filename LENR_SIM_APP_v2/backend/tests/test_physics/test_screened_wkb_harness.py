"""Review 03 p2-m11-screened-wkb: gated screened-WKB comparison harness.

Bare-Coulomb limit, turning points and mesh convergence gate every comparison.
EQPET Vs rows are labelled hypothesis potentials. Nothing here feeds scoring,
EQ-OPEN discharge, claim tiers, or ``lenr_proved``.
"""
from __future__ import annotations

import ast
import math
from pathlib import Path

import pytest
from scipy import constants as sc
from scipy.integrate import quad
from scipy.special import lambertw

from app.physics_engine.eqpet_benchmark import eqpet_barrier_benchmark_report
from app.physics_engine.open_questions import build_open_questions
from app.physics_engine.screened_wkb import gates as wkb_gates
from app.physics_engine.screened_wkb import screened_wkb_comparison_report
from app.physics_engine.screened_wkb.potentials import (
    EVIDENCE_AUTHOR_HYPOTHESIS,
    codata_coulomb_mev_fm,
    dielectric_spec,
    eqpet_hypothesis_spec,
    thomas_fermi_length_fm,
)
from app.physics_engine.theory_pipeline import get_default_pipeline

pytestmark = pytest.mark.physics

BACKEND = Path(__file__).resolve().parents[2]
REPO = BACKEND.parent.parent
APP = BACKEND / "app"


@pytest.fixture(scope="module")
def report():
    return screened_wkb_comparison_report(dielectric_epsilon_r=2.0)


def _row(report, row_id: str, energy_ev: float):
    return next(r for r in report["comparisons"] if r["id"] == row_id and r["energy_ev"] == energy_ev)


def test_gates_run_first_and_all_pass(report) -> None:
    assert report["gate_order"] == ["bare_coulomb_limit", "turning_points", "mesh_convergence"]
    assert all(report["gates"][name]["passed"] for name in report["gate_order"])
    assert report["gates_passed"] is True
    assert report["comparison_status"] == "computed"
    uniform = report["gates"]["bare_coulomb_limit"]["eqpet_uniform_mesh_gate"]
    assert uniform["listing_faithful"]["passed"] and uniform["corrected"]["passed"]
    assert len(report["comparisons"]) == 7 * len(report["numerics"]["energies_ev"])


def test_failed_gate_withholds_every_comparison(monkeypatch) -> None:
    monkeypatch.setattr(wkb_gates, "BARE_LIMIT_REL_TOL", 1.0e-12)
    blocked = screened_wkb_comparison_report(energies_ev=[100.0])
    assert blocked["gates"]["bare_coulomb_limit"]["passed"] is False
    assert blocked["gates_passed"] is False
    assert blocked["comparison_status"] == "blocked_by_gates"
    assert blocked["comparisons"] == []


def test_bare_limit_identities(report) -> None:
    for row in report["gates"]["bare_coulomb_limit"]["per_energy"]:
        errs = row["relative_errors"]
        assert errs["dielectric_eps1_vs_bare"] == 0.0
        assert errs["shift_zero_vs_bare"] == 0.0
        assert errs["point_charge_gamma_equals_pi_eta"] < 1.0e-9
        assert errs["geometric_mesh_vs_analytic"] < 1.0e-4
    for energy_ev in report["numerics"]["energies_ev"]:
        assert _row(report, "bare_coulomb", energy_ev)["log10_enhancement_vs_bare"] == pytest.approx(0.0, abs=1e-9)


def test_turning_points_match_closed_forms(report) -> None:
    rows = report["gates"]["turning_points"]["rows"]
    analytic = [r for r in rows if r["analytic_turning_point_fm"] is not None]
    assert analytic and all(r["analytic_relative_error"] < 1.0e-9 for r in analytic)
    eqpet = [r for r in rows if r["id"].startswith("eqpet_")]
    assert eqpet and all(r["scans_agree"] and r["analytic_turning_point_fm"] is None for r in eqpet)
    k = codata_coulomb_mev_fm()
    lam = k / 800.0e-6
    energy = 100.0e-6
    expected = lam * float(lambertw(k / (lam * energy)).real)
    assert _row(report, "yukawa", 100.0)["turning_point_fm"] == pytest.approx(expected, rel=1e-9)
    assert _row(report, "constant_shift", 100.0)["turning_point_fm"] == pytest.approx(k / (energy + 800.0e-6))


def test_mesh_convergence_on_every_row(report) -> None:
    rows = report["gates"]["mesh_convergence"]["rows"]
    assert len(rows) == len(report["comparisons"])
    for row in rows:
        assert row["passed"] is True
        assert row["delta_2n_to_4n"] <= row["delta_n_to_2n"]
        assert row["relative_fine"] < 5.0e-4


def test_thomas_fermi_length_independent_form() -> None:
    n_e = 6.8e28
    k_f = (3.0 * math.pi ** 2 * n_e) ** (1.0 / 3.0)
    # Equivalent textbook form k_TF² = 4 k_F / (π a_B).
    k_tf = math.sqrt(4.0 * k_f / (math.pi * sc.physical_constants["Bohr radius"][0]))
    tf = thomas_fermi_length_fm(n_e)
    assert tf["screening_length_fm"] == pytest.approx(1.0e15 / k_tf, rel=1e-9)
    assert tf["screening_length_fm"] == pytest.approx(57370.7, rel=1e-5)
    assert tf["fermi_energy_ev"] == pytest.approx(6.075, abs=1e-3)


def test_yukawa_gamma_against_independent_quadrature(report) -> None:
    row = _row(report, "yukawa", 100.0)
    k = codata_coulomb_mev_fm()
    lam = row["parameters"]["screening_length_fm"]
    energy = 100.0e-6
    b = row["turning_point_fm"]
    mu_c2 = report["inputs"]["reduced_mass_amu"] * sc.physical_constants["atomic mass constant energy equivalent in MeV"][0]
    hbar_c = sc.hbar * sc.c / sc.e * 1.0e9  # MeV·fm

    def integrand(r: float) -> float:
        return math.sqrt(max((k / r) * math.exp(-r / lam) - energy, 0.0))

    integral, _ = quad(integrand, 5.0, b, limit=400, points=[50.0, 500.0])
    gamma_ref = math.sqrt(2.0 * mu_c2) / hbar_c * integral
    assert row["gamma"] == pytest.approx(gamma_ref, rel=5.0e-5)


def test_assenbaum_truncation_probe_matches_documented_value(report) -> None:
    probe = report["assenbaum_truncation_probe"]
    assert probe["relative_error_of_exponential"] == pytest.approx(0.4011, abs=5.0e-4)
    assert probe["matches_documented"] is True


def test_screening_comparisons_are_physically_ordered(report) -> None:
    for energy_ev in report["numerics"]["energies_ev"]:
        shift = _row(report, "constant_shift", energy_ev)["log10_enhancement_vs_bare"]
        yukawa = _row(report, "yukawa", energy_ev)["log10_enhancement_vs_bare"]
        tf = _row(report, "thomas_fermi_linearized", energy_ev)["log10_enhancement_vs_bare"]
        # e^(−R/λ) ≥ 1 − R/λ: a constant shift bounds the matched Yukawa from above.
        assert shift >= yukawa > tf > 0.0
    tf_10kev = _row(report, "thomas_fermi_linearized", 10000.0)
    assert tf_10kev["assenbaum_accuracy_licensed"] is True
    assert tf_10kev["log10_enhancement_vs_bare"] == pytest.approx(tf_10kev["assenbaum_log10_f"], rel=0.02)
    low = _row(report, "yukawa", 1.0)
    assert low["assenbaum_accuracy_licensed"] is False
    assert low["assenbaum_log10_f"] is None
    assert low["assenbaum_status"] == "approximation_not_licensed"


def test_eqpet_rows_are_labelled_hypothesis_potentials(report) -> None:
    eqpet_rows = [r for r in report["comparisons"] if r["family"] == "eqpet_hypothesis"]
    assert {r["id"] for r in eqpet_rows} == {"eqpet_vs1_m1_z1", "eqpet_vs1_m2_z2"}
    for row in eqpet_rows:
        assert row["hypothesis_potential"] is True
        assert row["paper_model_estimate"] is True
        assert row["evidence_status"] == EVIDENCE_AUTHOR_HYPOTHESIS
        assert "hypothesis" in row["evidence_note"] and "No independent measurement" in row["evidence_note"]
        assert row["coulomb_mev_fm"] == pytest.approx(1.44)
        assert row["gamma_listing_coefficient_0p218"] < row["gamma"]
    for row in report["comparisons"]:
        if row["family"] != "eqpet_hypothesis":
            assert row["hypothesis_potential"] is False
            assert row["paper_model_estimate"] is False


def test_eqpet_potential_is_the_benchmark_port() -> None:
    spec = eqpet_hypothesis_spec(2.0, 2.0)
    vs_ev = (spec["potential"](19100.0) + spec["parameters"]["vh_mev"]) * 1.0e6
    scaled = eqpet_barrier_benchmark_report()["corrected"]["scaled_vs_min"]
    assert vs_ev == pytest.approx(scaled["vs1_ev"], abs=0.05)


def test_dielectric_has_no_default_and_rejects_anti_screening() -> None:
    default = screened_wkb_comparison_report(energies_ev=[100.0])
    assert default["not_computable"][0]["id"] == "dielectric_static"
    assert default["not_computable"][0]["status"] == "not_computable"
    assert not any(r["family"] == "dielectric" for r in default["comparisons"])
    with pytest.raises(ValueError):
        dielectric_spec(0.5, codata_coulomb_mev_fm())
    with pytest.raises(ValueError):
        screened_wkb_comparison_report(energies_ev=[-1.0])


def test_every_row_carries_honesty_tags(report) -> None:
    rows = list(report["comparisons"]) + [report]
    for row in rows:
        assert row["model_estimate"] is True
        assert row["not_a_measurement"] is True
        assert row["lenr_proved"] is False
        assert row["feeds_scoring"] is False
        assert row["feeds_eq_open"] is False
        assert row["feeds_claim_tiers"] is False
        assert row["in_theory_registry"] is False


def _imported_modules(path: Path) -> list:
    names = []
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8-sig"))):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.append(node.module)
    return names


def test_harness_is_imported_by_nothing_in_app() -> None:
    ids = get_default_pipeline().registered_ids
    assert len(ids) == 30
    assert not any("wkb" in tid for tid in ids)
    package = APP / "physics_engine" / "screened_wkb"
    for path in APP.rglob("*.py"):
        if package in path.parents:
            continue
        assert not any("screened_wkb" in name for name in _imported_modules(path)), path
    for path in package.glob("*.py"):
        assert not any(
            token in name for name in _imported_modules(path)
            for token in ("theory_scoring", "decision_oracle", "open_questions", "riemann", "theta")
        ), path


def test_markers_and_open_questions_unchanged() -> None:
    markers = (
        APP / "core" / "config.py",
        REPO / "LENR_SIM_APP_v2" / "frontend" / "package.json",
        REPO / "LENR_SIM_APP_v2" / "frontend" / "src" / "config" / "version.js",
        REPO / "LENR_SIM_APP_v2" / "infrastructure" / "docker" / "Dockerfile.backend",
    )
    for path in markers:
        text = path.read_text(encoding="utf-8")
        assert "0.4.3-beta" in text
        assert "0.4.4" not in text
    block = build_open_questions(route_mode="legacy_unified_model")
    assert block["lenr_proved"] is False
    assert block["open_ids"] == [
        "EQ-OPEN-MEV-01",
        "EQ-OPEN-RAD-01",
        "EQ-OPEN-RATE-01",
        "EQ-OPEN-EC-01",
        "EQ-OPEN-YIELD-01",
    ]
