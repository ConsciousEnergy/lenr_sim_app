#!/usr/bin/env python3
"""Runtime manifest hashes: print docker build-args, check or rewrite the lock.

  build-args  KEY=value lines for LENR_GIT_SHA / LENR_*_HASH (docker --build-arg)
  check       exit 1 when app/data/runtime_manifest_lock.json != tree hashes
  write       regenerate the lock hashes from the tree

Stdlib only; no secrets are read.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
BACKEND = REPO_ROOT / "LENR_SIM_APP_v2" / "backend"
LOCK = BACKEND / "app" / "data" / "runtime_manifest_lock.json"
ENV_NAMES = {
    "equation_ir_hash": "LENR_EQUATION_IR_HASH",
    "paper_hash": "LENR_PAPER_HASH",
    "dataset_manifest_hash": "LENR_DATASET_MANIFEST_HASH",
}


def _load_hashes():
    path = BACKEND / "app" / "services" / "runtime_manifest_hashes.py"
    spec = importlib.util.spec_from_file_location("runtime_manifest_hashes", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _git_sha() -> str:
    out = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, capture_output=True, text=True, check=True
    )
    return out.stdout.strip()


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else ""
    tree = _load_hashes().compute_tree_hashes(REPO_ROOT)
    if cmd == "build-args":
        print(f"LENR_GIT_SHA={_git_sha()}")
        for key, env in ENV_NAMES.items():
            if tree[key]:
                print(f"{env}={tree[key]}")
        return 0
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    if cmd == "write":
        lock.update({k: v for k, v in tree.items() if v})
        LOCK.write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return 0
    if cmd == "check":
        bad = [k for k, v in tree.items() if v and lock.get(k) != v]
        for key in bad:
            print(f"lock mismatch {key}: lock={lock.get(key)} tree={tree[key]}", file=sys.stderr)
        if bad:
            print("Run: python3 LENR_SIM_APP_v2/infrastructure/scripts/runtime_manifest_hashes.py write", file=sys.stderr)
        return 1 if bad else 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
