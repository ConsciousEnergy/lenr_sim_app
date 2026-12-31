"""Citation-key registry loader and resolution helpers."""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Set

from app.data.dataset_io import datasets_root, load_dataset

SCHEMA = "lenr-citation-registry-v1"
DATASET_NAME = "citation_registry.v1.json"
_KEY_TOKEN = re.compile(r"(?:—|-)\s*([A-Za-z][A-Za-z0-9_]+)\s*$")
_DOI_TOKEN = re.compile(r"doi:\s*(10\.\S+)", re.I)


@lru_cache(maxsize=2)
def citation_registry() -> Dict[str, Any]:
    payload = load_dataset(DATASET_NAME)
    if payload.get("schema") != SCHEMA:
        raise ValueError(f"{DATASET_NAME} must use schema {SCHEMA}")
    entries = payload.get("entries") or {}
    if not isinstance(entries, dict):
        raise ValueError(f"{DATASET_NAME} entries must be an object")
    return payload


def registry_keys() -> Set[str]:
    return set(citation_registry()["entries"])


def repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "docs" / "A_Unified_Theoretical_Framework_for_LENR.md").is_file():
            return parent
    raise FileNotFoundError("could not locate repository root for citation surfaces")


def bibliography_text() -> str:
    root = repo_root()
    paper = (root / "docs" / "A_Unified_Theoretical_Framework_for_LENR.md").read_text(
        encoding="utf-8"
    )
    refs = (
        root
        / "LENR_SIM_APP_v2"
        / "frontend"
        / "src"
        / "pages"
        / "theory-paper"
        / "ReferencesSection.jsx"
    ).read_text(encoding="utf-8")
    return paper + "\n" + refs


def unresolved_keys(keys: Iterable[str]) -> List[str]:
    root = repo_root()
    paper = (root / "docs" / "A_Unified_Theoretical_Framework_for_LENR.md").read_text(
        encoding="utf-8"
    ).lower()
    refs = (
        root
        / "LENR_SIM_APP_v2"
        / "frontend"
        / "src"
        / "pages"
        / "theory-paper"
        / "ReferencesSection.jsx"
    ).read_text(encoding="utf-8").lower()
    known = registry_keys()
    missing = []
    for key in sorted(set(keys)):
        if "assumption" in key:
            continue
        token = key.lower()
        if key not in known or token not in paper or token not in refs:
            missing.append(key)
    return missing


def key_from_reference(text: str) -> str | None:
    stripped = text.strip()
    match = _KEY_TOKEN.search(stripped)
    if match:
        return match.group(1)
    # A trailing DOI may follow the key: "… — key — doi:10.…"
    embedded = re.search(r"(?:—|-)\s*([A-Za-z][A-Za-z0-9_]+)\s*—\s*doi:", stripped, re.I)
    if embedded:
        return embedded.group(1)
    return None


def reference_is_resolvable(text: str) -> bool:
    if "model assumption" in text.lower():
        return True
    if _DOI_TOKEN.search(text) or re.search(r"\b10\.\d{4,}", text) or re.search(r"arXiv:", text, re.I):
        return True
    key = key_from_reference(text)
    return bool(key and key in registry_keys())
