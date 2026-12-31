"""Read-only laboratory experiment coverage matrix."""
from __future__ import annotations

from fastapi import APIRouter

from app.physics_engine.experiment_coverage import build_experiment_coverage

router = APIRouter(prefix="/physics", tags=["Experiment coverage"])


@router.get("/experiment-coverage")
def get_experiment_coverage() -> dict:
    return build_experiment_coverage()
