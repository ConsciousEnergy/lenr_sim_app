#!/usr/bin/env python3
"""Require a shared equivalence table for every E1–E3 IR row.

Also checks that each v1 table includes zero, domain-edge, undefined, and
negative examples. E4 Poisson–Schrödinger rows are out of scope.
Does not close EQ-OPEN-* or set lenr_proved.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - backend 3.11 CI has no PyYAML
    yaml = None

from gen_equivalence_boundary import stale_errors as generated_stale_errors
from ir_yaml import load_ir_yaml

ROOT = Path(__file__).resolve().parents[2]
IR_DIR = ROOT / "formalization" / "ir" / "equations"
BOUNDARY = ROOT / "formalization" / "ir" / "boundary"
REQUIRED_KINDS = {"zero", "edge", "undefined", "negative"}


def _load(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if yaml is not None:
        return yaml.safe_load(text)
    return load_ir_yaml(text)


def load_ir() -> list[dict]:
    rows = []
    for path in sorted(IR_DIR.glob("*.yaml")):
        rows.append(_load(path))
    return rows


def load_tables() -> list[dict]:
    tables = []
    for path in sorted(BOUNDARY.glob("*.json")):
        tables.append(json.loads(path.read_text(encoding="utf-8")))
    return tables


def collect_errors() -> list[str]:
    errors: list[str] = []
    covered: set[str] = set()
    for table in load_tables():
        for equation_id in table.get("equation_ids") or []:
            covered.add(equation_id)
        if table.get("schema") != "lenr-equivalence-table-v1":
            continue
        kinds = {row.get("kind") for row in table.get("rows") or []}
        missing = REQUIRED_KINDS - kinds
        if missing:
            errors.append(
                f"{table.get('model')}: missing row kinds {sorted(missing)}"
            )
        if not table.get("rows"):
            errors.append(f"{table.get('model')}: table has no rows")
    for eq in load_ir():
        fidelity = eq.get("fidelity_class")
        equation_id = eq.get("id")
        if fidelity in {"E1", "E2", "E3"} and equation_id not in covered:
            errors.append(f"{equation_id} ({fidelity}) has no shared equivalence table")
        if equation_id in {
            "EQ-OPEN-MEV-01",
            "EQ-OPEN-RAD-01",
            "EQ-OPEN-RATE-01",
            "EQ-OPEN-EC-01",
            "EQ-OPEN-YIELD-01",
        } and eq.get("tag") != "OPEN":
            errors.append(f"{equation_id}: EQ-OPEN row must stay OPEN")
    errors.extend(generated_stale_errors())
    return errors


def main() -> int:
    errors = collect_errors()
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print("check_equivalence_tables: FAIL")
        return 1
    print("check_equivalence_tables: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
