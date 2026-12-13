"""Unit tests for axiom_manifest.py policy logic (no Lean toolchain needed)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import axiom_manifest as am  # noqa: E402

STRICT = "LenrFormal.RealShim.expZ_strict_mono"
ZERO = "LenrFormal.RealShim.expZ_zero"


def _report(theorems, declared=None, modules=("LenrFormal", "LenrFormal.RealShim")):
    return {
        "lean_version": "4.14.0",
        "imported_modules": list(modules),
        "declared_axioms": declared if declared is not None else [
            {"name": STRICT, "module": "LenrFormal.RealShim"},
            {"name": ZERO, "module": "LenrFormal.RealShim"},
        ],
        "theorems": [{"name": n, "module": "LenrFormal.RealShim", "axioms": a} for n, a in theorems],
    }


def _violations(theorems, hand=None, disk=("LenrFormal.RealShim",), **kw):
    manifest = am.build_manifest(_report(theorems, **kw), list(disk))
    return manifest, am.policy_violations(manifest, hand or {})


def test_classify_separates_all_four_buckets():
    buckets = am.classify_axioms(["propext", "sorryAx", "Lean.ofReduceBool", STRICT, "Quot.sound"])
    assert buckets == {
        "foundational": ["Quot.sound", "propext"],
        "custom": [STRICT],
        "sorry": ["sorryAx"],
        "native_decide": ["Lean.ofReduceBool"],
    }


def test_clean_manifest_has_no_violations():
    manifest, errors = _violations(
        [("A.ok", ["propext"]), ("A.shim", [STRICT])], hand={"A.shim": [STRICT]}
    )
    assert errors == []
    assert manifest["summary"]["axiom_free_theorems"] == 0
    assert manifest["flagged"]["custom"] == ["A.shim"]


def test_sorry_is_flagged_and_fails():
    manifest, errors = _violations([("A.bad", ["sorryAx"])])
    assert manifest["flagged"]["sorry"] == ["A.bad"]
    assert any("sorryAx" in e for e in errors)


def test_native_decide_is_flagged_separately_and_fails_unless_allowlisted():
    manifest, errors = _violations([("A.nd", ["Lean.ofReduceBool"])])
    assert manifest["flagged"]["native_decide"] == ["A.nd"]
    assert manifest["flagged"]["sorry"] == []
    assert any("native_decide" in e for e in errors)


def test_new_custom_axiom_fails():
    declared = [{"name": "LenrFormal.Foo.magic", "module": "LenrFormal.Foo"}]
    _, errors = _violations([("A.m", ["LenrFormal.Foo.magic"])], declared=declared,
                            hand={"A.m": ["LenrFormal.Foo.magic"]})
    assert any("unexpected custom axiom" in e for e in errors)
    assert any("non-RealShim" in e for e in errors)


def test_realshim_axiom_declared_elsewhere_fails():
    _, errors = _violations([], declared=[{"name": STRICT, "module": "LenrFormal.Gamow"}])
    assert any("outside LenrFormal.RealShim" in e for e in errors)


def test_hand_manifest_must_match_generated_rows():
    _, missing = _violations([("A.shim", [STRICT, ZERO])])
    assert any("no AxiomManifest.lean row" in e for e in missing)
    _, mismatch = _violations([("A.shim", [STRICT, ZERO])], hand={"A.shim": [STRICT]})
    assert any("lists" in e for e in mismatch)
    _, stale = _violations([], hand={"A.gone": [STRICT]})
    assert any("has no custom-axiom theorem" in e for e in stale)


def test_module_not_imported_by_root_fails():
    _, errors = _violations([], disk=("LenrFormal.RealShim", "LenrFormal.Orphan"))
    assert any("LenrFormal.Orphan" in e for e in errors)


def test_parse_hand_manifest_reads_real_file():
    rows = am.parse_hand_manifest(am.HAND_MANIFEST_PATH.read_text())
    assert rows["LenrFormal.Gamow.penetration_strict_anti_mono"] == [STRICT]
    assert rows["LenrFormal.RealShim.expZ_neg_le_one"] == [STRICT, ZERO]


def test_committed_manifest_is_valid_and_honest():
    manifest = json.loads(am.MANIFEST_PATH.read_text())
    assert manifest["lenr_proved"] is False
    assert manifest["flagged"]["sorry"] == []
    assert {a["name"] for a in manifest["declared_custom_axioms"]} == am.ALLOWED_CUSTOM_AXIOMS
    assert manifest["modules_not_imported_by_root"] == []
    assert am.render(manifest) == am.MANIFEST_PATH.read_text()
    errors = am.policy_violations(manifest, am.parse_hand_manifest(am.HAND_MANIFEST_PATH.read_text()))
    assert errors == []
