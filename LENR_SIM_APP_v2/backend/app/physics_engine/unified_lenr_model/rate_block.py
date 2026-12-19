"""Reaction-rate block for /simulate and /bubble-lattice (Review 03 P0-01).

The point, the bare and two-body references and any uncertainty all come from
``rate_evaluator.evaluate_rate``. ``uncertainty`` carries an interval only when
the scenario evaluated the point's model ID; an interval for any other model is
returned separately as ``exploratory_uncertainty`` and never under the point.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence

from .config import SimulationConfig
from .rate_evaluator import (
    DuplicatedFactorError,
    RatePoint,
    bare_reference_point,
    build_rate_point,
    evaluate_point,
    normalize_rate_mode,
)
from .reaction_rate_engine import RateMode, ReactionRateResult
from .reaction_rate_uq import propagate_rate_uncertainty
from .reaction_spec import RATE_COMPUTED
from .uq_scenarios import ROUTE_DEFAULT_SCENARIO, get_scenario, scenarios_for_mode


def _unavailable(point: RatePoint, reason: str, **extra: Any) -> Dict[str, Any]:
    return {
        "mode": point.model.rate_mode,
        "status": "unavailable",
        "reason": reason,
        "interval_kind": "unavailable",
        "model_id": point.model.model_id,
        **extra,
    }


def uncertainty_for_point(
    config: SimulationConfig,
    point: RatePoint,
    point_result: ReactionRateResult,
    *,
    scenario_id: Optional[str],
    vary: Optional[Sequence[str]],
    n_samples: int,
    seed: Optional[int],
    experimental_band: Optional[List[float]],
    material_key: str,
) -> Dict[str, Any]:
    """``{"uncertainty": ...}`` plus ``exploratory_uncertainty`` when the scenario's model differs."""
    mode = point.model.rate_mode
    available = scenarios_for_mode(mode, material_key)
    if point_result.rate_status != RATE_COMPUTED:
        # Sampling a rate that is not computed would report placeholder zeros as an interval.
        reaction_id = (point_result.reaction or {}).get("reaction_id", point.model.reaction)
        return {"uncertainty": _unavailable(point, point_result.rate_status, reaction_id=reaction_id)}
    sid = scenario_id or ROUTE_DEFAULT_SCENARIO[mode]
    if sid is None:
        return {"uncertainty": _unavailable(point, "no_case_specific_priors", available_scenarios=available)}
    try:
        scenario = get_scenario(sid, material_key)
    except KeyError:
        return {"uncertainty": _unavailable(point, "unknown_scenario", scenario_id=sid, available_scenarios=available)}
    if scenario.rate_mode != mode:
        return {"uncertainty": _unavailable(point, "scenario_mode_mismatch", scenario_id=sid, available_scenarios=available)}
    band = None
    if experimental_band and len(experimental_band) == 2:
        band = (float(experimental_band[0]), float(experimental_band[1]))
    try:
        uq = propagate_rate_uncertainty(
            config,
            mode=mode,
            n_samples=int(n_samples),
            seed=seed,
            experimental_band=band,
            material_key=material_key,
            point=point,
            scenario=scenario,
            vary=vary,
        )
    except DuplicatedFactorError as exc:
        rejected = {
            "status": "rejected",
            "reason": "duplicated_factor",
            "duplicates": exc.duplicates,
            "scenario_id": sid,
            "scenario": scenario.as_dict(),
            "available_scenarios": [s for s in available if s != sid],
        }
        return {
            "uncertainty": _unavailable(point, "duplicated_factor", scenario_id=sid),
            "exploratory_uncertainty": rejected,
        }
    except ValueError as exc:
        return {"uncertainty": _unavailable(point, "invalid_scenario_request", scenario_id=sid, detail=str(exc))}
    payload = uq.as_dict()
    if uq.status != "computed":
        return {"uncertainty": _unavailable(point, uq.reason or uq.status, scenario_id=sid, counts=uq.counts)}
    if uq.model_id == point.model.model_id:
        return {"uncertainty": payload}
    return {
        "uncertainty": _unavailable(
            point, "scenario_model_differs_from_point", scenario_id=sid, scenario_model_id=uq.model_id,
        ),
        "exploratory_uncertainty": payload,
    }


def build_rate_block(
    config: SimulationConfig,
    enhancement: float,
    *,
    mode: str,
    include_uncertainty: bool,
    uncertainty_samples: int,
    random_seed: Optional[int],
    experimental_band: Optional[List[float]],
    material_key: str,
    geometry_mode: Optional[str] = None,
    p4_occupation: Optional[float] = None,
    uncertainty_scenario: Optional[str] = None,
    uncertainty_vary: Optional[Sequence[str]] = None,
    formation_model: Optional[str] = None,
    q_tsc_m3_s: Optional[float] = None,
    yield_model: Optional[str] = None,
) -> Dict[str, Any]:
    """Point rate, bare reference, two-body reference and optional uncertainty (RORO)."""
    mode_value = normalize_rate_mode(mode)
    point = build_rate_point(
        config,
        mode=mode_value,
        enhancement=enhancement,
        geometry_mode=geometry_mode,
        p4_occupation=p4_occupation,
        formation_model=formation_model,
        q_tsc_m3_s=q_tsc_m3_s,
        yield_model=yield_model,
    )
    point_result = evaluate_point(config, point)
    block: Dict[str, Any] = {
        "rate": point_result.as_dict(),
        "bare_reference": evaluate_point(config, bare_reference_point(config)).as_dict(),
    }
    if mode_value != RateMode.TWO_BODY.value:
        two_body_point = build_rate_point(config, mode=RateMode.TWO_BODY, enhancement=enhancement)
        block["two_body_reference"] = evaluate_point(config, two_body_point).as_dict()
    if include_uncertainty:
        block.update(
            uncertainty_for_point(
                config,
                point,
                point_result,
                scenario_id=uncertainty_scenario,
                vary=uncertainty_vary,
                n_samples=uncertainty_samples,
                seed=random_seed,
                experimental_band=experimental_band,
                material_key=material_key,
            )
        )
    return block


__all__ = ["build_rate_block", "uncertainty_for_point"]
