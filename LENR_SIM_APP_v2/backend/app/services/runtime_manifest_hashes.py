"""Stdlib-only tree hashing for the runtime manifest.

Shared by ``runtime_manifest`` (live hashes), the committed lock, and
``infrastructure/scripts/runtime_manifest_hashes.py`` (image build + CI check).
Digests cover root-relative POSIX paths, so they do not depend on where the
tree is checked out.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Dict, Iterable, List, Optional

PAPER_NAME = "A_Unified_Theoretical_Framework_for_LENR.md"
HASH_KEYS = ("equation_ir_hash", "paper_hash", "dataset_manifest_hash")


def sha256_files(paths: Iterable[Path], *, root: Path) -> Optional[str]:
    files: List[Path] = [p for p in paths if p.is_file()]
    if not files:
        return None

    def rel(path: Path) -> str:
        try:
            return path.relative_to(root).as_posix()
        except ValueError:
            return path.as_posix()

    digest = hashlib.sha256()
    for path in sorted(files, key=rel):
        digest.update(rel(path).encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def equation_ir_hash(root: Path) -> Optional[str]:
    return sha256_files((root / "formalization" / "ir" / "equations").glob("*.yaml"), root=root)


def paper_hash(root: Path) -> Optional[str]:
    for path in (root / "docs" / PAPER_NAME, root / "LENR_SIM_APP_v2" / "docs" / PAPER_NAME):
        if path.is_file():
            return sha256_files([path], root=root)
    return None


def _dataset_roots(root: Path) -> List[Path]:
    found: List[Path] = []
    for candidate in (root / "LENR_SIM_APP_v2" / "datasets", root / "datasets"):
        if candidate.is_dir():
            found.append(candidate)
    return found


def dataset_manifest_hash(root: Path) -> Optional[str]:
    paths: List[Path] = []
    for datasets in _dataset_roots(root):
        packs = datasets / "reviewer_packs"
        if packs.is_dir():
            paths.extend(packs.glob("*/manifest.json"))
        paths.extend(datasets.glob("*.json"))
        break
    if not paths:
        return None
    return sha256_files(paths, root=root)


def compute_tree_hashes(root: Path) -> Dict[str, Optional[str]]:
    return {
        "equation_ir_hash": equation_ir_hash(root),
        "paper_hash": paper_hash(root),
        "dataset_manifest_hash": dataset_manifest_hash(root),
    }
