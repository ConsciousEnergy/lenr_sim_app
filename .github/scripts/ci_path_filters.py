#!/usr/bin/env python3
"""Classify changed paths for .github/workflows/test.yml.

A skipped agreement job is not evidence that dataset, contract, or
Lean-Python checks passed.
"""
from __future__ import annotations

import argparse
import fnmatch
import os
import sys
from pathlib import Path

OUTPUT_KEYS = (
    "run_all",
    "backend",
    "frontend",
    "formalization",
    "infra",
    "agreement",
)

APP = "LENR_SIM_APP_v2/backend/app/"
UI = "LENR_SIM_APP_v2/frontend/src/"
TESTS = "LENR_SIM_APP_v2/backend/tests/"

AGREEMENT_PREFIXES = (
    "LENR_SIM_APP_v2/datasets/",
    "formalization/",
    f"{APP}physics_engine/",
    f"{APP}data/",
    f"{APP}api/routes/",
    f"{APP}routers/",
    f"{APP}services/",
    f"{APP}scripts/",
    f"{APP}campaign/",
    "LENR_SIM_APP_v2/docs/v0.4.4-beta/",
    f"{TESTS}test_formalization/",
    f"{TESTS}test_v044_acceptance/",
    ".github/workflows/",
    ".github/scripts/",
)

UI_EXPORT_PREFIXES = (
    f"{UI}utils/runArtifact",
    f"{UI}utils/unifiedExportPayload",
    f"{UI}utils/runIdentity",
    f"{UI}components/ExportHonestyModal",
    f"{UI}components/analytics/AnalyticsExportTab",
    f"{UI}components/unified-theory/UnifiedExport",
    f"{UI}components/visualizations/DataExportPanel",
)

AGREEMENT_FILES = {
    f"{TESTS}test_physics/test_application_datasets.py",
    f"{TESTS}test_physics/test_equivalence_tables.py",
    f"{TESTS}test_physics/test_run_export.py",
    f"{TESTS}test_physics/test_theory_composition_contract.py",
    f"{UI}config/version.js",
}


def _norm(path: str) -> str:
    normalized = path.replace("\\", "/")
    while normalized.startswith("./"):
        normalized = normalized[2:]
    return normalized


def _is_contract_test(path: str) -> bool:
    name = Path(path).name
    return path.startswith(TESTS) and "contract" in name


def is_agreement_path(path: str) -> bool:
    path = _norm(path)
    if path in AGREEMENT_FILES or _is_contract_test(path):
        return True
    if any(path.startswith(prefix) for prefix in AGREEMENT_PREFIXES):
        return True
    return any(path.startswith(prefix) for prefix in UI_EXPORT_PREFIXES)


def classify(paths: list[str], *, run_all: bool = False) -> dict[str, bool]:
    if run_all or not paths:
        return {key: True for key in OUTPUT_KEYS}

    flags = {key: False for key in OUTPUT_KEYS}
    for raw in paths:
        path = _norm(raw)
        if path == "LENR_SIM_APP_v2/backend" or path.startswith("LENR_SIM_APP_v2/backend/"):
            flags["backend"] = True
        if path == "LENR_SIM_APP_v2/frontend" or path.startswith("LENR_SIM_APP_v2/frontend/"):
            flags["frontend"] = True
        if (
            path.startswith("formalization/")
            or path.startswith("docs/FORMALIZATION/")
            or path.startswith("LENR_SIM_APP_v2/docs/FORMALIZATION/")
        ):
            flags["formalization"] = True
        if (
            path.startswith("LENR_SIM_APP_v2/infrastructure/")
            or path == ".github/workflows"
            or path.startswith(".github/workflows/")
        ):
            flags["infra"] = True
        if (
            path == ".github/workflows/test.yml"
            or fnmatch.fnmatch(path, "LENR_SIM_APP_v2/backend/requirements*.txt")
            or path == "LENR_SIM_APP_v2/frontend/package-lock.json"
        ):
            flags["backend"] = True
            flags["frontend"] = True
        if is_agreement_path(path):
            flags["agreement"] = True
    return flags


def _write_github_output(flags: dict[str, bool], destination: str | None) -> None:
    lines = [f"{key}={'true' if flags[key] else 'false'}" for key in OUTPUT_KEYS]
    text = "\n".join(lines) + "\n"
    if destination:
        with open(destination, "a", encoding="utf-8") as handle:
            handle.write(text)
    else:
        sys.stdout.write(text)
    summary = (
        f"backend={flags['backend']} frontend={flags['frontend']} "
        f"formalization={flags['formalization']} infra={flags['infra']} "
        f"agreement={flags['agreement']} run_all={flags['run_all']}"
    )
    print(summary, file=sys.stderr)
    skip_note = ""
    if not flags["agreement"] and not flags["run_all"]:
        skip_note = "agreement=false: skipped agreement checks are not evidence"
        print(skip_note, file=sys.stderr)
    step_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if step_summary:
        with open(step_summary, "a", encoding="utf-8") as handle:
            handle.write(summary + "\n")
            if skip_note:
                handle.write(skip_note + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-all", action="store_true")
    parser.add_argument("--stdin", action="store_true")
    parser.add_argument("--github-output", action="store_true")
    parser.add_argument("paths", nargs="*")
    args = parser.parse_args(argv)

    paths = list(args.paths)
    if args.stdin:
        paths.extend(line.strip() for line in sys.stdin if line.strip())
    flags = classify(paths, run_all=args.run_all)
    destination = os.environ.get("GITHUB_OUTPUT") if args.github_output else None
    _write_github_output(flags, destination)
    return 0


if __name__ == "__main__":
    sys.exit(main())
