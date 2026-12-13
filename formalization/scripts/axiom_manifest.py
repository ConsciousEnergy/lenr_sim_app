#!/usr/bin/env python3
"""CI-generated `#print axioms` manifest for LenrFormal (Review 03 L02).

Runs ``formalization/lean/scripts/AxiomReport.lean`` (after ``lake build``),
classifies each public theorem's axiom dependencies into four buckets, enforces
the honesty policy, and writes or diffs ``formalization/lean/axiom_manifest.json``.

Buckets (flagged separately):

* ``foundational`` — Lean kernel / stdlib: ``propext``, ``Classical.choice``,
  ``Quot.sound``.
* ``custom`` — application-declared axioms. Only the two RealShim ordering-proxy
  bridges are allowed, declared in ``LenrFormal.RealShim``; every theorem that
  uses them must carry a matching row in ``LenrFormal.AxiomManifest``.
* ``sorry`` — ``sorryAx``. Always a failure.
* ``native_decide`` — ``Lean.ofReduceBool`` / ``Lean.ofReduceNat`` /
  ``Lean.trustCompiler`` (trusts the compiler, not the kernel). Fails unless
  allowlisted; prefer ``decide`` / ``omega``.

Usage::

    python formalization/scripts/axiom_manifest.py --check   # CI
    python formalization/scripts/axiom_manifest.py --write   # refresh

Does not close any ``EQ-OPEN-*``; does not flip ``lenr_proved``.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
LEAN_DIR = REPO_ROOT / "formalization" / "lean"
MODULE_DIR = LEAN_DIR / "LenrFormal"
MANIFEST_PATH = LEAN_DIR / "axiom_manifest.json"
HAND_MANIFEST_PATH = MODULE_DIR / "AxiomManifest.lean"
ROOT_MODULE = "LenrFormal"

FOUNDATIONAL_AXIOMS = frozenset({"propext", "Classical.choice", "Quot.sound"})
SORRY_AXIOMS = frozenset({"sorryAx"})
NATIVE_AXIOMS = frozenset({"Lean.ofReduceBool", "Lean.ofReduceNat", "Lean.trustCompiler"})
ALLOWED_CUSTOM_AXIOMS = frozenset(
    {"LenrFormal.RealShim.expZ_strict_mono", "LenrFormal.RealShim.expZ_zero"}
)
CUSTOM_AXIOM_MODULE = "LenrFormal.RealShim"
NATIVE_DECIDE_ALLOWLIST: frozenset[str] = frozenset()

_HAND_ROW = re.compile(
    r'theoremName\s*:=\s*"([^"]+)".*?customAxioms\s*:=\s*\[([^\]]*)\]', re.DOTALL
)


def classify_axioms(axioms: list[str]) -> dict[str, list[str]]:
    buckets: dict[str, list[str]] = {
        "foundational": [], "custom": [], "sorry": [], "native_decide": []
    }
    for name in sorted(axioms):
        if name in FOUNDATIONAL_AXIOMS: buckets["foundational"].append(name)
        elif name in SORRY_AXIOMS: buckets["sorry"].append(name)
        elif name in NATIVE_AXIOMS: buckets["native_decide"].append(name)
        else: buckets["custom"].append(name)
    return buckets


def run_lean_report() -> dict:
    proc = subprocess.run(
        ["lake", "env", "lean", "--run", "scripts/AxiomReport.lean"],
        cwd=LEAN_DIR, capture_output=True, text=True, check=False,
    )
    if proc.returncode != 0:
        sys.exit(f"AxiomReport.lean failed (run `lake build` first):\n{proc.stderr}")
    return json.loads(proc.stdout)


def disk_modules(module_dir: Path = MODULE_DIR) -> list[str]:
    return sorted(f"{ROOT_MODULE}.{p.stem}" for p in module_dir.glob("*.lean"))


def parse_hand_manifest(text: str) -> dict[str, list[str]]:
    return {
        name: sorted(re.findall(r'"([^"]+)"', axioms))
        for name, axioms in _HAND_ROW.findall(text)
    }


def build_manifest(report: dict, modules_on_disk: list[str]) -> dict:
    theorems = []
    for row in report["theorems"]:
        buckets = classify_axioms(row["axioms"])
        theorems.append({"name": row["name"], "module": row["module"], **buckets})
    imported = set(report["imported_modules"])
    flagged = {
        key: sorted(t["name"] for t in theorems if t[key])
        for key in ("custom", "sorry", "native_decide")
    }
    return {
        "schema": "lenr-axiom-manifest-v1",
        "lean_version": report["lean_version"],
        "root_module": ROOT_MODULE,
        "lenr_proved": False,
        "summary": {
            "public_theorems": len(theorems),
            "custom_axiom_theorems": len(flagged["custom"]),
            "sorry_theorems": len(flagged["sorry"]),
            "native_decide_theorems": len(flagged["native_decide"]),
            "axiom_free_theorems": sum(
                1 for t in theorems
                if not (t["foundational"] or t["custom"] or t["sorry"] or t["native_decide"])
            ),
        },
        "declared_custom_axioms": report["declared_axioms"],
        "modules_not_imported_by_root": sorted(set(modules_on_disk) - imported),
        "flagged": flagged,
        "theorems": theorems,
    }


def policy_violations(manifest: dict, hand_rows: dict[str, list[str]]) -> list[str]:
    errors: list[str] = []
    for name in manifest["flagged"]["sorry"]:
        errors.append(f"sorryAx: {name}")
    for name in manifest["flagged"]["native_decide"]:
        if name not in NATIVE_DECIDE_ALLOWLIST:
            errors.append(f"native_decide (Lean.ofReduceBool) not allowlisted: {name}")
    for ax in manifest["declared_custom_axioms"]:
        if ax["name"] not in ALLOWED_CUSTOM_AXIOMS:
            errors.append(f"unexpected custom axiom declared: {ax['name']} ({ax['module']})")
        elif ax["module"] != CUSTOM_AXIOM_MODULE:
            errors.append(f"custom axiom outside {CUSTOM_AXIOM_MODULE}: {ax['name']}")
    for module in manifest["modules_not_imported_by_root"]:
        errors.append(f"module not imported by {ROOT_MODULE}.lean (unbuilt proofs): {module}")
    generated = {t["name"]: t["custom"] for t in manifest["theorems"] if t["custom"]}
    for name, custom in generated.items():
        stray = sorted(set(custom) - ALLOWED_CUSTOM_AXIOMS)
        if stray:
            errors.append(f"{name} depends on non-RealShim custom axioms: {stray}")
        if name not in hand_rows:
            errors.append(f"{name} uses {custom} but has no AxiomManifest.lean row")
        elif hand_rows[name] != custom:
            errors.append(f"AxiomManifest.lean row for {name} lists {hand_rows[name]}, "
                          f"#print axioms gives {custom}")
    for name in sorted(set(hand_rows) - set(generated)):
        errors.append(f"AxiomManifest.lean row {name} has no custom-axiom theorem")
    return errors


def render(manifest: dict) -> str:
    """Pretty header, one compact theorem row per line (diff-friendly)."""
    header = {k: v for k, v in manifest.items() if k != "theorems"}
    head = json.dumps(header, indent=1)[:-2]
    rows = ",\n".join("  " + json.dumps(t, separators=(",", ":")) for t in manifest["theorems"])
    return f'{head},\n "theorems": [\n{rows}\n ]\n}}\n'


def diff_summary(old: dict, new: dict) -> list[str]:
    old_rows = {t["name"]: t for t in old.get("theorems", [])}
    new_rows = {t["name"]: t for t in new["theorems"]}
    lines = [f"+ {n}" for n in sorted(set(new_rows) - set(old_rows))]
    lines += [f"- {n}" for n in sorted(set(old_rows) - set(new_rows))]
    lines += [f"~ {n}" for n in sorted(set(old_rows) & set(new_rows)) if old_rows[n] != new_rows[n]]
    if not lines:
        lines.append("(header / summary fields differ)")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="fail if committed manifest is stale")
    mode.add_argument("--write", action="store_true", help="rewrite the committed manifest")
    parser.add_argument("--report", type=Path, help="pre-generated AxiomReport JSON")
    args = parser.parse_args(argv)

    report = json.loads(args.report.read_text()) if args.report else run_lean_report()
    manifest = build_manifest(report, disk_modules())
    errors = policy_violations(manifest, parse_hand_manifest(HAND_MANIFEST_PATH.read_text()))
    print(json.dumps(manifest["summary"]))
    for err in errors:
        print(f"POLICY: {err}", file=sys.stderr)

    if args.write:
        MANIFEST_PATH.write_text(render(manifest))
        print(f"wrote {MANIFEST_PATH.relative_to(REPO_ROOT)}")
        return 1 if errors else 0

    committed = json.loads(MANIFEST_PATH.read_text()) if MANIFEST_PATH.exists() else {}
    if committed != manifest:
        print("axiom_manifest.json is stale; run axiom_manifest.py --write:", file=sys.stderr)
        for line in diff_summary(committed, manifest):
            print(f"  {line}", file=sys.stderr)
        return 1
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
