"""Read-only computational comparison table.

Serves the Phase 4 model-comparison table. The table does not consume
``/api/unified/compare`` or the development fitting router.
"""
from __future__ import annotations

from fastapi import APIRouter

from app.core.compute_guard import heavy_compute_slot, run_in_threadpool
from app.physics_engine.computational_comparison import build_computational_comparison_table

router = APIRouter(prefix="/physics", tags=["Computational comparison"])


@router.get("/computational-comparison")
async def get_computational_comparison() -> dict:
    async with heavy_compute_slot("physics/computational-comparison"):
        return await run_in_threadpool(build_computational_comparison_table)
