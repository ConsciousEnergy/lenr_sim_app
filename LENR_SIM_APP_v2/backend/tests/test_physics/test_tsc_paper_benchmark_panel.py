"""Review 03 p2-tsc-paper-benchmark-panel: payload honesty and recorded misses."""
from __future__ import annotations

import ast
from pathlib import Path

import pytest

from app.physics_engine.open_questions import build_open_questions
from app.physics_engine.theory_pipeline import get_default_pipeline
from app.physics_engine.tsc_paper_benchmark_panel import (
    CHIPS,
    SCHEMA_VERSION,
    formation_from_q_tsc,
    panel_payload,
    required_formation_rate,
)

pytestmark = pytest.mark.physics

BACKEND = Path(__file__).resolve().parents[2]
REPO = BACKEND.parent.parent


@pytest.fixture(scope="module")
def payload() -> dict:
    return panel_payload()


def test_panel_honesty_and_no_default_q_tsc(payload: dict) -> None:
    assert payload["schema_version"] == SCHEMA_VERSION
    assert payload["title"] == "Paper benchmark — Takahashi TSC"
    assert payload["paper_model_estimate"] is True
    assert payload["not_a_measurement"] is True
    assert payload["lenr_proved"] is False
    assert payload["feeds_scoring"] is False
    assert payload["feeds_eq_open"] is False
    assert payload["feeds_claim_tiers"] is False
    assert payload["q_tsc_default"] is None
    assert payload["formation"]["rate_status"] == "not_computable"
    assert payload["formation"]["q_tsc_m3_s"] is None
    assert payload["chips"] == list(CHIPS)
    assert payload["ddl2_parked"] is True
    assert payload["metallic_liquid_phase_viz"] is False
    assert payload["author_speculation_q_tsc"]["is_default"] is False


def test_trajectories_cover_both_faces_and_modes(payload: dict) -> None:
    for mode in ("listing_faithful", "gradient_consistent"):
        for face in ("old", "new"):
            block = payload["trajectories"][mode][face]
            assert len(block["rows"]) > 10
            assert {"t_fs", "rdd_pm", "ed_kev"} <= set(block["rows"][0])
            assert block["paper_model_estimate"] is True
            assert block["array_cap_applied"] is False


def test_eqpet_printed_token_is_not_a_false_miss(payload: dict) -> None:
    row = next(
        item
        for item in payload["eqpet"]["mismatches"]
        if item["id"] == "printed_ddee_token_vs_plan_minus_259"
    )
    assert row["paper_value"] == "-2.59E+02"
    assert row["computed"] == pytest.approx(-258.765, abs=0.01)
    assert row["matched_within_2pct"] is True
    assert "recorded miss" not in row["status_label"]
    assert "paper model estimate" in row["status_label"]
    assert row["successful_reproduction"] is False
    misses = [
        item["id"]
        for item in payload["eqpet"]["mismatches"]
        if not item["matched_within_2pct"]
    ]
    assert "hmeqpet_tsc_min_bf4_vs_2008" in misses
    assert "gwf2_kinetic_vs_listing" in misses
    assert len(misses) == 5


def test_langevin_land_policy_covers_both_force_modes(payload: dict) -> None:
    policy = payload["langevin"]["land_policy"]
    assert "both force modes" in policy
    assert "listing_faithful" in policy
    assert "gradient_consistent" in policy
    assert "new-face time" in policy.lower()
    assert "EQPET" in policy
    assert "own table" in policy
    gradient_misses = [
        row["id"]
        for row in payload["langevin"]["mismatches"]
        if row["id"].startswith("gradient_consistent_")
        and not row["matched_within_diadon_tolerance"]
    ]
    assert len(gradient_misses) == 4
    for row in payload["langevin"]["mismatches"]:
        if not row["matched_within_diadon_tolerance"]:
            assert "recorded miss" in row["status_label"]
            assert row["successful_reproduction"] is False


def test_listing_faithful_diadon_misses_stay_recorded(payload: dict) -> None:
    misses = {
        row["id"]: row
        for row in payload["langevin"]["mismatches"]
        if not row["matched_within_diadon_tolerance"]
    }
    for miss_id in (
        "listing_faithful_new_face_vs_jcf14_3p6fs",
        "listing_faithful_muonic_gs_vs_0p79pm",
        "listing_faithful_d3_gs_vs_85pm",
    ):
        row = misses[miss_id]
        assert row["successful_reproduction"] is False
        assert "recorded miss" in row["status_label"]
        assert row["tuned_to_paper"] is False
    assert payload["langevin"]["listing_faithful_recorded_misses"] == [
        "listing_faithful_new_face_vs_jcf14_3p6fs",
        "listing_faithful_muonic_gs_vs_0p79pm",
        "listing_faithful_d3_gs_vs_85pm",
    ]
    new_t = misses["listing_faithful_new_face_vs_jcf14_3p6fs"]["computed"]
    mu = misses["listing_faithful_muonic_gs_vs_0p79pm"]["computed"]
    d3 = misses["listing_faithful_d3_gs_vs_85pm"]["computed"]
    assert new_t == pytest.approx(2.809175, rel=1e-6)
    assert mu == pytest.approx(0.699588, rel=1e-5)
    assert d3 == pytest.approx(79.5290, rel=1e-4)


def test_formation_requires_supplied_q_tsc_and_eta() -> None:
    missing = formation_from_q_tsc(None, 1.0)
    assert missing["rate_status"] == "not_computable"
    assert missing["rate_per_m3_s"] is None
    with pytest.raises(ValueError, match="per_cluster_yield"):
        formation_from_q_tsc(1.0e20, None)
    supplied = formation_from_q_tsc(1.0e20, 0.5)
    assert supplied["rate_per_m3_s"] == pytest.approx(5.0e19)
    assert supplied["feeds_scoring"] is False


def test_required_rate_uses_47p6_mev_and_rejects_missing_eta() -> None:
    result = required_formation_rate(
        1.0,
        deposited_fraction=1.0,
        energy_momentum_sink="host_lattice",
        per_cluster_yield=1.0,
    )
    assert result["q_MeV"] == pytest.approx(47.6)
    assert result["required_formation_rate_s"] == pytest.approx(1.311e11, rel=1e-3)
    assert result["predicted_yield"] is False
    assert result["q_tsc_default"] is None
    with pytest.raises(ValueError):
        required_formation_rate(
            1.0,
            deposited_fraction=0.0,
            energy_momentum_sink="host_lattice",
            per_cluster_yield=1.0,
        )


def test_panel_stays_out_of_scoring_imports() -> None:
    ids = get_default_pipeline().registered_ids
    assert len(ids) == 30
    root = BACKEND / "app" / "physics_engine"
    forbidden = (
        root / "theory_scoring.py",
        root / "decision_oracle.py",
        root / "open_questions.py",
        root / "theory_pipeline.py",
    )
    for path in forbidden:
        text = path.read_text(encoding="utf-8")
        assert "tsc_paper_benchmark_panel" not in text
        tree = ast.parse(text)
        names = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                names.append(node.module)
        assert not any("tsc_paper_benchmark" in name for name in names)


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
