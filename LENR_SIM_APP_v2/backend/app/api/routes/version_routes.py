"""Public read-only runtime / version manifest (Review 02 R2-12)."""

from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter

from app.services.runtime_manifest import build_runtime_manifest

router = APIRouter(tags=["Version"])


@router.get("/version")
@router.get("/api/version")
async def get_runtime_version() -> Dict[str, Any]:
    """Public build identity: version, SHA, schema, paper/dataset hashes.

    Never includes secrets or internal addresses. Mixed FE/BE pairs must be
    surfaced by the SPA as a warning (not a silent fallback).
    """
    return build_runtime_manifest()
