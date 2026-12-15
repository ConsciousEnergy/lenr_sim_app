"""Review 03 p1-tsc-formation-yield-split: Q_tsc × η and named legacy mode.

Never feeds scoring, EQ-OPEN discharge, claim tiers or ``lenr_proved``.
"""
from __future__ import annotations

import ast
import math
from pathlib import Path

import pytest
from scipy import constants as const

from app.physics_engine.consistency_calculator import (
    CHANNEL_TSC_4D,
    inverse_required_formation_rate,
    inverse_required_rate,
)
from app.physics_engine.unified_lenr_model.config import SimulationConfig
from app.physics_engine.unified_lenr_model.rate_evaluator import (
    build_rate_point,
    evaluate_point,
)
from app.physics_engine.unified_lenr_model.reaction_rate_engine import (
    DEFAULT_CLUSTER_LIFETIME_S,
    compute_trapped_state_rate,
)
from app.physics_engine.unified_lenr_model.tsc_formation_yield import (
    AUTHOR_SPECULATION_Q_TSC_PER_MOL_NI_S,
    AUTHOR_SPECULATION_SCENARIO_ID,
    FORMATION_LEGACY,
    FORMATION_Q_TSC_ETA,
    LEGACY_IMPLIED_Q_TSC_PRE_P0_03_M3_S,
    RATE_NOT_COMPUTABLE,
    YIELD_LEGACY_WKB,
    YIELD_UNIT_PAPER,
    author_speculation_documentation,
    implied_legacy_q_tsc_m3_s,
)

pytestmark = pytest.mark.physics


def _cfg(temperature: float = 380.0, loading_ratio: float = 0.9) -> SimulationConfig:
    return SimulationConfig(temperature=temperature, loading_ratio=loading_ratio)


def test_legacy_mode_preserves_rate_and_reports_implied_q_tsc() -> None:
    cfg = _cfg()
    res = compute_trapped_state_rate(cfg)
    assert res.rate_status == "computed"
    assert res.provenance["formation_model_id"] == FORMATION_LEGACY
    implied = implied_legacy_q_tsc_m3_s(
        res.provenance["n_sites_m3"],
        res.provenance["P_occ"],
        res.provenance["cluster_lifetime_s"],
    )
    assert res.provenance["implied_legacy_q_tsc_m3_s"] == pytest.approx(implied)
    assert res.provenance["q_tsc_m3_s"] == pytest.approx(implied)
    assert res.provenance["eta"] == pytest.approx(
        res.provenance["barrier_penetration"]
        * res.provenance["fusion_probability"]
        * res.collective_factor
    )
    assert res.rate_per_m3_s == pytest.approx(implied * res.provenance["eta"], rel=1e-12)
    # Plan figure 6.65e46 was pre-P0-03; post-density defaults are larger.
    assert res.provenance["implied_legacy_q_tsc_pre_p0_03_m3_s"] == LEGACY_IMPLIED_Q_TSC_PRE_P0_03_M3_S
    assert implied == pytest.approx(3.057903e48, rel=1e-5)


def test_q_tsc_times_eta_is_not_computable_without_q_tsc() -> None:
    res = compute_trapped_state_rate(_cfg(), formation_model=FORMATION_Q_TSC_ETA)
    assert res.rate_status == RATE_NOT_COMPUTABLE
    assert res.rate_per_m3_s == 0.0
    assert res.provenance["q_tsc_supplied"] == 0.0
    assert "Q_tsc" in res.notes or "not computable" in res.notes.lower()


def test_q_tsc_times_eta_computes_r_equals_q_times_eta() -> None:
    cfg = _cfg()
    legacy = compute_trapped_state_rate(cfg)
    q_tsc = 1.0e20
    res = compute_trapped_state_rate(
        cfg,
        formation_model=FORMATION_Q_TSC_ETA,
        q_tsc_m3_s=q_tsc,
        yield_model=YIELD_LEGACY_WKB,
    )
    assert res.rate_status == "computed"
    assert res.rate_per_m3_s == pytest.approx(q_tsc * legacy.provenance["eta"], rel=1e-12)
    assert res.provenance["q_tsc_supplied"] == 1.0
    assert res.provenance["q_tsc_m3_s"] == pytest.approx(q_tsc)


def test_unit_yield_paper_estimate_sets_eta_to_one() -> None:
    res = compute_trapped_state_rate(
        _cfg(),
        formation_model=FORMATION_Q_TSC_ETA,
        q_tsc_m3_s=2.0e11,
        yield_model=YIELD_UNIT_PAPER,
    )
    assert res.provenance["eta"] == pytest.approx(1.0)
    assert res.rate_per_m3_s == pytest.approx(2.0e11)
    assert res.provenance["yield_is_unit_paper_estimate"] == 1.0


def test_author_speculation_is_documented_never_default() -> None:
    docs = author_speculation_documentation()
    assert docs["scenario_id"] == AUTHOR_SPECULATION_SCENARIO_ID
    assert docs["q_tsc_per_mol_Ni_s"] == AUTHOR_SPECULATION_Q_TSC_PER_MOL_NI_S
    assert docs["is_default"] is False
    assert docs["is_preset"] is False
    assert docs["feeds_scoring"] is False
    assert docs["feeds_lenr_proved"] is False

    legacy = compute_trapped_state_rate(_cfg())
    assert legacy.provenance["author_speculation_q_tsc_per_mol_Ni_s"] == pytest.approx(
        AUTHOR_SPECULATION_Q_TSC_PER_MOL_NI_S
    )
    assert legacy.provenance["author_speculation_is_default"] == 0.0
    assert legacy.provenance["author_speculation_is_preset"] == 0.0
    # Speculation is not used as the volumetric Q_tsc.
    assert legacy.provenance["q_tsc_m3_s"] != pytest.approx(AUTHOR_SPECULATION_Q_TSC_PER_MOL_NI_S)


def test_evaluator_model_id_changes_with_formation_and_missing_q_tsc() -> None:
    cfg = _cfg()
    legacy = build_rate_point(cfg, mode="trapped_state")
    missing = build_rate_point(cfg, mode="trapped_state", formation_model=FORMATION_Q_TSC_ETA)
    supplied = build_rate_point(
        cfg, mode="trapped_state", formation_model=FORMATION_Q_TSC_ETA, q_tsc_m3_s=1e20
    )
    assert "formation=legacy_n_sites_p_occ_inv_tau" in legacy.model.model_id
    assert "formation=q_tsc_times_eta" in missing.model.model_id
    assert "q_tsc=missing" in missing.model.model_id
    assert "q_tsc=supplied" in supplied.model.model_id
    assert evaluate_point(cfg, missing).rate_status == RATE_NOT_COMPUTABLE
    assert evaluate_point(cfg, supplied).rate_status == "computed"
    assert evaluate_point(cfg, legacy).rate_status == "computed"


def test_inverse_q_tsc_req_uses_47p6_mev_and_eta() -> None:
    q_j = 47.6e6 * const.e
    power = 1.0
    eta = 1.0
    result = inverse_required_formation_rate(
        power,
        channel_id=CHANNEL_TSC_4D,
        deposited_fraction=1.0,
        energy_momentum_sink="host_lattice",
        per_cluster_yield=eta,
    )
    assert result["q_MeV"] == pytest.approx(47.6)
    assert result["required_event_rate_s"] == pytest.approx(power / q_j, rel=1e-12)
    assert result["required_formation_rate_s"] == pytest.approx(power / (q_j * eta), rel=1e-12)
    assert result["required_formation_rate_s"] == pytest.approx(1.311e11, rel=1e-3)
    assert result["formation_rate_kind"] == "conditional_requirement"
    assert result["predicted_yield"] is False
    assert result["lenr_proved"] is False
    assert result["author_speculation_q_tsc"]["is_default"] is False

    half = inverse_required_rate(
        power,
        channel_id=CHANNEL_TSC_4D,
        deposited_fraction=1.0,
        energy_momentum_sink="host_lattice",
        per_cluster_yield=0.5,
    )
    assert half["required_formation_rate_s"] == pytest.approx(
        2.0 * result["required_formation_rate_s"], rel=1e-12
    )


@pytest.mark.parametrize("bad", [None, 0.0, -1.0, float("nan")])
def test_inverse_formation_requires_positive_eta(bad) -> None:
    with pytest.raises(ValueError, match="per_cluster_yield|η"):
        inverse_required_formation_rate(
            1.0,
            channel_id=CHANNEL_TSC_4D,
            deposited_fraction=1.0,
            energy_momentum_sink="host_lattice",
            per_cluster_yield=bad,
        )


def test_formation_yield_not_imported_by_scoring_oracle_or_open_questions() -> None:
    root = Path(__file__).resolve().parents[2] / "app" / "physics_engine"
    forbidden = (
        root / "theory_scoring.py",
        root / "decision_oracle.py",
        root / "open_questions.py",
    )
    markers = ("tsc_formation_yield", "FORMATION_Q_TSC_ETA", "AUTHOR_SPECULATION_Q_TSC")
    for path in forbidden:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        names = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                names.append(node.module)
        text = path.read_text(encoding="utf-8")
        assert not any(marker in name for name in names for marker in markers), path
        assert "tsc_formation_yield" not in text


def test_cluster_lifetime_still_positive_default() -> None:
    assert DEFAULT_CLUSTER_LIFETIME_S == pytest.approx(1e-20)
    assert math.isfinite(compute_trapped_state_rate(_cfg()).rate_per_m3_s)
