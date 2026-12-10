#!/usr/bin/env python3
"""Fail if Lean sources reintroduce OrderingProxy→Probability coercions."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEAN_DIR = ROOT / "formalization" / "lean" / "LenrFormal"

# Only flag definition/instance surface, not documentation that quotes the ban.
FORBIDDEN_DEF = [
    (
        re.compile(
            r"(?m)^(instance|def|abbrev|theorem|lemma)\b[^\n]*\b"
            r"Coe\s+OrderingProxy\s+Probability\b"
        ),
        "instance/def Coe OrderingProxy Probability",
    ),
    (
        re.compile(
            r"(?m)^(instance|def|abbrev|theorem|lemma)\b[^\n]*\b"
            r"Coe\s+IntProxyBound\s+Probability\b"
        ),
        "instance/def Coe IntProxyBound Probability",
    ),
    (
        re.compile(r"(?m)^(def|abbrev)\s+Probability\.ofOrderingProxy\b"),
        "def Probability.ofOrderingProxy",
    ),
    (
        re.compile(r"(?m)^(def|abbrev)\s+Probability\.ofIntProxyBound\b"),
        "def Probability.ofIntProxyBound",
    ),
    (
        re.compile(r"(?m)^(def|abbrev)\s+Probability\.ofExpZ\b"),
        "def Probability.ofExpZ",
    ),
]

REQUIRED_FILES = [
    LEAN_DIR / "TypedProxies.lean",
    LEAN_DIR / "AxiomManifest.lean",
    LEAN_DIR / "Gamow.lean",
]


def main() -> int:
    errors: list[str] = []
    for path in REQUIRED_FILES:
        if not path.is_file():
            errors.append(f"missing required file: {path}")

    for path in sorted(LEAN_DIR.glob("*.lean")):
        text = path.read_text(encoding="utf-8")
        for pattern, label in FORBIDDEN_DEF:
            if pattern.search(text):
                errors.append(f"{path.relative_to(ROOT)}: forbidden `{label}`")

    gamow = (LEAN_DIR / "Gamow.lean").read_text(encoding="utf-8")
    if "def penetration (eta : Int) : OrderingProxy" not in gamow:
        errors.append(
            "Gamow.penetration must return OrderingProxy "
            "(typed quarantine regression)"
        )
    if "import LenrFormal.TypedProxies" not in gamow:
        errors.append("Gamow.lean must import LenrFormal.TypedProxies")

    proxies = (LEAN_DIR / "TypedProxies.lean").read_text(encoding="utf-8")
    if "absentCoercionApiLock" not in proxies:
        errors.append("TypedProxies.lean missing absentCoercionApiLock")
    if "structure OrderingProxy where" not in proxies:
        errors.append("TypedProxies.lean missing OrderingProxy")
    if "structure Probability where" not in proxies:
        errors.append("TypedProxies.lean missing Probability")

    if errors:
        print("ERROR: typed-proxy quarantine check failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("OK: typed-proxy quarantine intact (no OrderingProxy→Probability Coe)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
