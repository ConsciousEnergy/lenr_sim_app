"""Runtime manifest lock must match the tree; tree hashes must be location-independent."""

from __future__ import annotations

import importlib.util
import json
import shutil
from pathlib import Path

_BACKEND = Path(__file__).resolve().parents[1]
_REPO = _BACKEND.parents[1]
_HASHES = _BACKEND / "app" / "services" / "runtime_manifest_hashes.py"
_LOCK = _BACKEND / "app" / "data" / "runtime_manifest_lock.json"


def _load():
    spec = importlib.util.spec_from_file_location("runtime_manifest_hashes", _HASHES)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_lock_matches_tree() -> None:
    tree = _load().compute_tree_hashes(_REPO)
    lock = json.loads(_LOCK.read_text(encoding="utf-8"))
    for key, value in tree.items():
        if value:
            assert lock[key] == value, f"{key}: run runtime_manifest_hashes.py write"


def test_hashes_independent_of_checkout_location(tmp_path: Path) -> None:
    hashes = _load()
    src = _REPO / "formalization" / "ir" / "equations"
    if not src.is_dir():
        return
    dst = tmp_path / "elsewhere" / "formalization" / "ir" / "equations"
    shutil.copytree(src, dst)
    assert hashes.equation_ir_hash(tmp_path / "elsewhere") == hashes.equation_ir_hash(_REPO)
