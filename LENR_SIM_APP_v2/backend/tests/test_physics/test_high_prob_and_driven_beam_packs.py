"""Honesty locks for high-prob association + F08 driven-beam MH packs."""

from __future__ import annotations

import json
from pathlib import Path

from app.data.dataset_io import (
    datasets_root,
    driven_beam_mh_literature_records,
)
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
