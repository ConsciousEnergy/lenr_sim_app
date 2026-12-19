"""Review 03 P2 Takahashi TSC paper-benchmark panel API.

Additive only. Q_tsc has no default. Outputs are paper model estimates and do
not change ``contract_version`` or ``lenr-run-export-v1``.
"""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.physics_engine.tsc_paper_benchmark_panel import (
    formation_from_q_tsc,
    panel_payload,
    required_formation_rate,
)

router = APIRouter(prefix="/physics", tags=["Takahashi TSC paper benchmark"])


class FormationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    q_tsc_m3_s: Optional[float] = Field(
        default=None,
        description="Volumetric cluster-formation rate. No default.",
    )
    per_cluster_yield: Optional[float] = Field(
        default=None,
        description="Per-cluster yield η. Required only when Q_tsc is supplied.",
    )


class RequiredRateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    power_W: float
    deposited_fraction: float = Field(..., description="ε; required, 0 < ε ≤ 1")
    energy_momentum_sink: str = Field(..., min_length=1)
    per_cluster_yield: float = Field(..., description="η; required, > 0. No default.")

    @field_validator("deposited_fraction")
    @classmethod
    def _epsilon_range(cls, value: float) -> float:
        if not (0.0 < float(value) <= 1.0):
            raise ValueError("deposited_fraction must satisfy 0 < ε ≤ 1")
        return float(value)

    @field_validator("energy_momentum_sink")
    @classmethod
    def _sink_named(cls, value: str) -> str:
        sink = value.strip()
        if not sink:
            raise ValueError("energy_momentum_sink must be named")
        return sink

    @field_validator("per_cluster_yield")
    @classmethod
    def _eta_positive(cls, value: float) -> float:
        eta = float(value)
        if not (eta > 0.0):
            raise ValueError("per_cluster_yield must be > 0")
        return eta


@router.get("/takahashi-tsc-paper-benchmark")
def get_tsc_paper_benchmark() -> dict:
    return panel_payload()


@router.post("/takahashi-tsc-paper-benchmark/formation")
def post_tsc_formation(body: FormationRequest) -> dict:
    try:
        return formation_from_q_tsc(body.q_tsc_m3_s, body.per_cluster_yield)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/takahashi-tsc-paper-benchmark/required-rate")
def post_tsc_required_rate(body: RequiredRateRequest) -> dict:
    try:
        return required_formation_rate(
            body.power_W,
            deposited_fraction=body.deposited_fraction,
            energy_momentum_sink=body.energy_momentum_sink,
            per_cluster_yield=body.per_cluster_yield,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
