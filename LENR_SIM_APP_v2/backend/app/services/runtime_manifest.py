"""Public runtime / release provenance manifest (Review 02 R2-12).

Read-only identity for FE/BE coherence, export replay, and README sync.
Never exposes secrets, hostnames, or internal addresses. Does not flip
``lenr_proved`` or close EQ-OPEN-*.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from app.core.config import settings
from app.physics_engine.run_export import SCHEMA_VERSION as RUN_EXPORT_SCHEMA

MANIFEST_SCHEMA = "lenr-runtime-manifest-v1"
ENGINE_SCHEMA = "lenr-engine-schema-v1"
CONTRACT_SUFFIX = "science-gate-1"

REQUIRED_OPEN_IDS = (
    "EQ-OPEN-MEV-01",
    "EQ-OPEN-RAD-01",
    "EQ-OPEN-RATE-01",
    "EQ-OPEN-EC-01",
    "EQ-OPEN-YIELD-01",
)

_LOCK_REL = Path("app") / "data" / "runtime_manifest_lock.json"


def _iso_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _repo_root() -> Path:
    """Walk up to the git / formalization root, or /app in the backend image."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "formalization" / "ir" / "equations").is_dir():
            return parent
        if (parent / ".git").exists() and (parent / "LENR_SIM_APP_v2").is_dir():
            return parent
    if Path("/app/datasets").is_dir():
        return Path("/app")
    return here.parents[min(2, len(here.parents) - 1)]


def _backend_root() -> Path:
    """Directory that contains ``app/`` (``/app`` in Docker, ``backend/`` locally)."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "app" / "core" / "config.py").is_file():
            return parent
    return Path("/app")


def _sha256_files(paths: Iterable[Path]) -> Optional[str]:
    files: List[Path] = [p for p in paths if p.is_file()]
    if not files:
        return None
    digest = hashlib.sha256()
    for path in sorted(files, key=lambda p: str(p).replace("\\", "/")):
        rel = str(path).replace("\\", "/")
        digest.update(rel.encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def _git_sha() -> Optional[str]:
    for key in ("LENR_GIT_SHA", "LENR_TIP_DEV_SHA", "GIT_COMMIT", "SOURCE_COMMIT", "GITHUB_SHA"):
        value = (os.getenv(key) or "").strip()
        if value:
            return value[:40]
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=_repo_root(),
            check=True,
            capture_output=True,
            text=True,
        )
        sha = (result.stdout or "").strip()
        return sha[:40] if sha else None
    except Exception:
        return None


def _build_timestamp() -> str:
    for key in ("LENR_BUILD_TIMESTAMP", "SOURCE_DATE_EPOCH"):
        raw = (os.getenv(key) or "").strip()
        if not raw:
            continue
        if raw.isdigit():
            return datetime.fromtimestamp(int(raw), tz=timezone.utc).replace(
                microsecond=0
            ).isoformat()
        return raw
    return _iso_now()


def _frontend_artifact_id() -> Optional[str]:
    for key in ("LENR_FRONTEND_ARTIFACT_ID", "VITE_BUILD_ID", "FRONTEND_BUILD_ID"):
        value = (os.getenv(key) or "").strip()
        if value:
            return value[:128]
    return None


@lru_cache(maxsize=1)
def _load_lock() -> Dict[str, Any]:
    lock_path = _backend_root() / _LOCK_REL
    if not lock_path.is_file():
        # Fallback when imported as package path ``app/data/...``.
        alt = Path(__file__).resolve().parents[1] / "data" / "runtime_manifest_lock.json"
        lock_path = alt if alt.is_file() else lock_path
    if not lock_path.is_file():
        return {}
    try:
        with lock_path.open(encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def compute_equation_ir_hash() -> Optional[str]:
    root = _repo_root()
    paths = list((root / "formalization" / "ir" / "equations").glob("*.yaml"))
    return _sha256_files(paths)


def compute_paper_hash() -> Optional[str]:
    root = _repo_root()
    candidates = [
        root / "docs" / "A_Unified_Theoretical_Framework_for_LENR.md",
        root / "LENR_SIM_APP_v2" / "docs" / "A_Unified_Theoretical_Framework_for_LENR.md",
    ]
    for path in candidates:
        if path.is_file():
            return _sha256_files([path])
    return None


def compute_dataset_manifest_hash() -> Optional[str]:
    root = _repo_root()
    candidates = [
        root / "LENR_SIM_APP_v2" / "datasets" / "reviewer_packs",
        root / "datasets" / "reviewer_packs",
    ]
    for base in candidates:
        if base.is_dir():
            return _sha256_files(base.glob("*/manifest.json"))
    return None


def _resolve_hash(*, env_key: str, lock_key: str, live: Optional[str]) -> Optional[str]:
    env_value = (os.getenv(env_key) or "").strip()
    if env_value:
        return env_value
    if live:
        return live
    lock = _load_lock()
    locked = lock.get(lock_key)
    return str(locked) if locked else None


def contract_version_token() -> str:
    return f"v{settings.APP_VERSION}-{CONTRACT_SUFFIX}"


def build_runtime_manifest(*, include_build_now: bool = True) -> Dict[str, Any]:
    """Return the public read-only runtime manifest (RORO)."""
    lock = _load_lock()
    equation_ir_hash = _resolve_hash(
        env_key="LENR_EQUATION_IR_HASH",
        lock_key="equation_ir_hash",
        live=compute_equation_ir_hash(),
    )
    paper_hash = _resolve_hash(
        env_key="LENR_PAPER_HASH",
        lock_key="paper_hash",
        live=compute_paper_hash(),
    )
    dataset_manifest_hash = _resolve_hash(
        env_key="LENR_DATASET_MANIFEST_HASH",
        lock_key="dataset_manifest_hash",
        live=compute_dataset_manifest_hash(),
    )

    frontend_artifact_id = _frontend_artifact_id()
    if not frontend_artifact_id:
        frontend_artifact_id = lock.get("frontend_artifact_id") or settings.APP_VERSION

    build_timestamp = _build_timestamp() if include_build_now else lock.get("build_timestamp")

    return {
        "schema": MANIFEST_SCHEMA,
        "app_name": settings.APP_NAME,
        "app_version": settings.APP_VERSION,
        "git_sha": _git_sha(),
        "contract_version": contract_version_token(),
        "engine_schema": ENGINE_SCHEMA,
        "run_export_schema": RUN_EXPORT_SCHEMA,
        "equation_ir_hash": equation_ir_hash,
        "paper_hash": paper_hash,
        "dataset_manifest_hash": dataset_manifest_hash,
        "frontend_artifact_id": frontend_artifact_id,
        "build_timestamp": build_timestamp,
        "environment": str(settings.ENVIRONMENT.value if hasattr(settings.ENVIRONMENT, "value") else settings.ENVIRONMENT),
        "lenr_proved": False,
        "eq_open_status": "all_five_OPEN",
        "required_open_ids": list(REQUIRED_OPEN_IDS),
        "path_b_authorized": False,
        "disclaimer": (
            "Public build identity only. Model output ≠ laboratory proof. "
            "Container build success does not authorize Path B. "
            "Record the actually deployed version separately from tip markers."
        ),
        "secrets_exposed": False,
    }


def runtime_provenance_block() -> Dict[str, Any]:
    """Compact provenance slice for export / benchmark pack embedding."""
    manifest = build_runtime_manifest()
    return {
        "runtime_manifest_schema": MANIFEST_SCHEMA,
        "app_version": manifest["app_version"],
        "git_sha": manifest["git_sha"],
        "contract_version": manifest["contract_version"],
        "engine_schema": manifest["engine_schema"],
        "run_export_schema": manifest["run_export_schema"],
        "equation_ir_hash": manifest["equation_ir_hash"],
        "paper_hash": manifest["paper_hash"],
        "dataset_manifest_hash": manifest["dataset_manifest_hash"],
        "frontend_artifact_id": manifest["frontend_artifact_id"],
        "lenr_proved": False,
        "eq_open_status": "all_five_OPEN",
    }


def versions_match(*, frontend_version: str, backend_version: str) -> bool:
    """True when FE and BE release markers agree (R2-12 coherence)."""
    fe = (frontend_version or "").strip()
    be = (backend_version or "").strip()
    if not fe or not be:
        return False
    return fe == be


__all__ = [
    "MANIFEST_SCHEMA",
    "ENGINE_SCHEMA",
    "build_runtime_manifest",
    "runtime_provenance_block",
    "compute_equation_ir_hash",
    "compute_paper_hash",
    "compute_dataset_manifest_hash",
    "contract_version_token",
    "versions_match",
]
