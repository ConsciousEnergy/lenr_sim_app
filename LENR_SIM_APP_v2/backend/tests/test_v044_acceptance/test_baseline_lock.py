"""Integrity of the frozen v0.4.4-beta baseline and acceptance-case coverage."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from tests.test_v044_acceptance.support import BASELINE_DIR, CASES, CONTRACT, load_baseline

pytestmark = pytest.mark.unit

HERE = Path(__file__).resolve().parent


def test_every_acceptance_case_has_a_test() -> None:
    source = "\n".join(path.read_text(encoding="utf-8") for path in HERE.glob("test_*_cases.py"))
    covered = {match.upper() for match in re.findall(r"^def test_([rhetx]\d\d)_", source, re.M)}
    assert len(CASES) == 34
    assert covered == set(CASES)


def test_baseline_files_share_one_revision() -> None:
    cases = load_baseline("acceptance_cases.json")
    snapshot = load_baseline("before_fix_snapshot.json")
    assert cases["source_rev"] == snapshot["source_rev"] == CONTRACT["source_rev"]
    assert snapshot["runtime"]["git_sha"] == CONTRACT["source_rev"]
    assert set(snapshot["reference_cases"]) == set(CONTRACT["reference_cases"])
    assert len(snapshot["comparison_conditions"]) == 5


def test_baseline_keeps_honesty_locks() -> None:
    snapshot = load_baseline("before_fix_snapshot.json")
    assert CONTRACT["lenr_proved"] is False and snapshot["lenr_proved"] is False
    assert snapshot["runtime"]["eq_open_status"] == "all_five_OPEN"
    assert (BASELINE_DIR.parent / "baseline-2026-12-12" / "goldens").is_dir()
