"""Review 03 §4 / M07 consistency calculator API.

ε (deposited fraction) is required. There is no default of 1.0 while
``decide-uq-default-and-epsilon`` remains open.
"""
from __future__ import annotations

from typing import Dict, Literal, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.physics_engine.consistency_calculator import (
    forward_consistency,
    inverse_required_rate,
    list_consistency_channels,
    section4_payload,
)
from app.physics_engine.unified_lenr_model.tsc_formation_yield import (
    author_speculation_documentation,
)

router = APIRouter(prefix="/physics", tags=["Consistency calculator"])


class ConsistencyCalculatorRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    mode: Literal["inverse", "forward"]
    channel_id: str
    deposited_fraction: float = Field(..., description="Deposited fraction ε; required, 0 < ε ≤ 1")
    energy_momentum_sink: str = Field(..., min_length=1)
    power_W: Optional[float] = None
    event_rate_s: Optional[float] = None
    duration_s: Optional[float] = None
    recovery_efficiency: Optional[Dict[str, float]] = None
    detection_efficiency: Optional[Dict[str, float]] = None
    observed_power_W: Optional[float] = None
    observed_counts: Optional[Dict[str, float]] = None
    per_cluster_yield: Optional[float] = Field(
        default=None,
        description=(
            "Optional per-cluster yield η for inverse Q_tsc,req = P/(ε·Q·η). "
            "No default; required only when the formation-rate requirement is requested."
        ),
    )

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
    def _eta_positive(cls, value: Optional[float]) -> Optional[float]:
        if value is None:
            return None
        eta = float(value)
        if not (eta > 0.0):
            raise ValueError("per_cluster_yield must be > 0")
        return eta


@router.get("/consistency-calculator/channels")
def get_consistency_channels() -> dict:
    return {
        "schema_version": "consistency-calculator-v1",
        "lenr_proved": False,
        "channels": list(list_consistency_channels()),
        "author_speculation_q_tsc": author_speculation_documentation(),
    }


@router.get("/consistency-calculator/section4")
def get_section4_table() -> dict:
    return section4_payload()


@router.post("/consistency-calculator")
def post_consistency_calculator(body: ConsistencyCalculatorRequest) -> dict:
    try:
        if body.mode == "inverse":
            if body.power_W is None:
                raise ValueError("power_W is required for inverse mode")
            return inverse_required_rate(
                body.power_W,
                channel_id=body.channel_id,
                deposited_fraction=body.deposited_fraction,
                energy_momentum_sink=body.energy_momentum_sink,
                per_cluster_yield=body.per_cluster_yield,
            )
        if body.event_rate_s is None:
            raise ValueError("event_rate_s is required for forward mode")
        if body.duration_s is None:
            raise ValueError("duration_s is required for forward mode")
        return forward_consistency(
            body.event_rate_s,
            channel_id=body.channel_id,
            deposited_fraction=body.deposited_fraction,
            energy_momentum_sink=body.energy_momentum_sink,
            duration_s=body.duration_s,
            recovery_efficiency=body.recovery_efficiency,
            detection_efficiency=body.detection_efficiency,
            observed_power_W=body.observed_power_W,
            observed_counts=body.observed_counts,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
