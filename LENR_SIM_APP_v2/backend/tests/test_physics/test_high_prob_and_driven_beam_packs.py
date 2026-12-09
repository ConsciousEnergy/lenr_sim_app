"""Honesty locks for high-prob association + F08 driven-beam MH packs."""

from __future__ import annotations

import json
from pathlib import Path

from app.data.dataset_io import (
    datasets_root,
    driven_beam_mh_literature_records,
)
from app.data.observation_typing import (
    is_not_measured_excess_heat,
    measured_excess_heat_values,
    measured_excess_heat_watts,
    model_expectation_value_w,
    usable_for_empirical_likelihood,
)
from app.physics_engine.calorimetry_significance import resolve_measured_excess_power_w
from app.scripts.build_driven_beam_mh_pack import build_experiments as build_mh
from app.scripts.build_high_prob_association_pack import (
    CITE_GATED_KASAGI,
    build_experiments as build_high_prob,
)


def test_driven_beam_mh_corpus_has_no_drive_null_and_no_sigma() -> None:
    records = driven_beam_mh_literature_records()
    ids = {str(r["literature_id"]) for r in records}
    assert "driven-beam-mh-no-drive-null" in ids
    assert "nature-2025-electrochemical-loading-dd" in ids
    assert "natcommun-2026-subkev-mh-yield-plateau" in ids
    for row in records:
        assert row.get("sigma_Q_W") is None
        assert row.get("parameters", {}).get("enhancement_cap_inflation_forbidden") is True
        assert (row.get("results") or {}).get("spontaneous_ambient_claim") is False


def test_driven_beam_mh_no_drive_typed_null_r2_03() -> None:
    """R2-03: synthetic no-drive must not look like measured 0.0 heat."""
    records = driven_beam_mh_literature_records()
    null = next(
        r for r in records if r["literature_id"] == "driven-beam-mh-no-drive-null"
    )
    assert null.get("record_kind") == "synthetic_null_contract"
    assert null.get("usable_for_empirical_likelihood") is False
    assert null.get("excess_heat_watts") is None
    assert null["observation"]["status"] == "not_measured"
    assert null["observation"]["value_W"] is None
    assert null["model_expectation"]["value_W"] == 0.0
    assert usable_for_empirical_likelihood(null) is False
    assert is_not_measured_excess_heat(null) is True
    assert measured_excess_heat_watts(null) is None
    assert model_expectation_value_w(null) == 0.0
    q_w, source, _seed = resolve_measured_excess_power_w(null)
    assert q_w is None and source is None
    # Placeholder 0.0 must not enter measured aggregates even if a loader set it.
    poisoned = {**null, "excess_heat_watts": 0.0}
    assert measured_excess_heat_watts(poisoned) is None
    assert measured_excess_heat_values([poisoned, {"excess_heat_watts": 1.5}]) == [1.5]


def test_driven_beam_mh_pack_builder_honesty() -> None:
    experiments = build_mh()
    assert len(experiments) == 3
    drives = {row["results"]["drive_regime"] for row in experiments}
    assert "no_drive" in drives
    for row in experiments:
        assert row["results"]["lenr_proved"] is False
        assert row["results"]["enhancement_cap_policy"]["inflate_from_driven_beam"] is False
        assert row.get("sigma_Q_W") is None
        assert row.get("discovery_grade_eligible") is False
        # Missing / not_measured heat must stay None — never coerced to 0.0.
        assert row.get("excess_heat_watts") is None
    null = next(
        r for r in experiments if r["literature_id"] == "driven-beam-mh-no-drive-null"
    )
    assert null["usable_for_empirical_likelihood"] is False
    assert null["observation"]["status"] == "not_measured"
    assert null["results"]["observation"]["value_W"] is None
    assert null["model_expectation"]["value_W"] == 0.0


def test_high_prob_pack_builder_never_fabricates_sigma() -> None:
    experiments = build_high_prob()
    assert len(experiments) >= 10
    kasagi = [r for r in experiments if r["literature_id"] in CITE_GATED_KASAGI]
    assert len(kasagi) >= 2
    for row in kasagi:
        assert row.get("sigma_Q_W") == 0.08
        assert row.get("moe_provenance") == "literature_reported"
    non_kasagi = [r for r in experiments if r["literature_id"] not in CITE_GATED_KASAGI]
    for row in non_kasagi:
        assert row.get("moe_provenance") != "literature_reported"
        assert row.get("discovery_grade_eligible") is not True
        assert row["results"]["lenr_proved"] is False


def test_committed_pack_manifests_on_disk() -> None:
    root = datasets_root() / "reviewer_packs"
    for pack_id in ("high_prob_association_v1", "driven_beam_metal_hydride_v1"):
        manifest_path = root / pack_id / "manifest.json"
        assert manifest_path.is_file()
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert manifest["lenr_proved"] is False
        assert manifest["empirical_claim_tiers_raised"] is False
        assert Path(root / pack_id / "experiments.jsonl").is_file()
