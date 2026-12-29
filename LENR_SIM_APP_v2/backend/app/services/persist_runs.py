"""Route-facing persist helpers for unified, bubble-lattice, and theory runs."""

from __future__ import annotations

from typing import Any, Dict, Optional

from app.models.database_models import ExperimentStatus
from app.services.enhancement_history import (
    compact_saturation_snippet,
    prefer_heat_watts,
    wrap_attached_pipeline,
)
from app.services.simulation_persistence import (
    DISCLAIMER,
    SOURCE_AUTO_PERSIST,
    _compact_results,
    _dump,
    _pa_to_bar,
    optional_float,
    persist_best_effort,
    supplied_fields,
)

PIPELINE_NOT_COMBINABLE = {
    "engine": "theory_pipeline_scores_attached",
    "not_combinable_with": ["peak_conditions.enhancement_factor"],
    "note": (
        "Theory Testbed association scores. Not multiplied into "
        "bubble-lattice peak enhancement."
    ),
}


def provenance_from_mapping(data: Dict[str, Any]) -> Dict[str, Any]:
    """Copy campaign literature keys into parameters_json (omit empties)."""
    payload: Dict[str, Any] = {}
    preset = data.get("campaign_preset")
    tag = data.get("campaign_tag") or data.get("tag")
    literature_id = data.get("literature_id")
    claim_tag = data.get("claim_tag")
    open_ids = data.get("open_question_ids")
    if preset:
        payload["campaign_preset"] = preset
    if tag:
        payload["tag"] = tag
    if literature_id:
        payload["literature_id"] = literature_id
    if claim_tag:
        payload["claim_tag"] = claim_tag
    if isinstance(open_ids, list) and open_ids:
        payload["open_question_ids"] = [str(item) for item in open_ids if item]
    return payload


def campaign_experiment_name(
    *,
    kind: str,
    material: str,
    rate_mode: str,
    temperature: Optional[float],
    tag: Optional[str] = None,
    failed: bool = False,
) -> str:
    """Prefer the campaign tag so Analytics History can slice by literature cell."""
    prefix = "FAILED " if failed else ""
    if tag:
        return f"{prefix}Campaign {tag}"[:255]
    temp_label = (
        "T=unavailable" if temperature is None else f"T={float(temperature):.0f}K"
    )
    return f"{prefix}{kind} {material} {rate_mode} {temp_label}"[:255]


def _merge_parameters(
    base: Dict[str, Any],
    data: Dict[str, Any],
) -> Dict[str, Any]:
    merged = dict(base)
    merged.update(provenance_from_mapping(data))
    return merged


async def persist_unified_simulation(
    request: Any,
    response: Any,
    pipeline_result: Any = None,
    *,
    session_id: Optional[str] = None,
    source: str = SOURCE_AUTO_PERSIST,
) -> Dict[str, Any]:
    req = _dump(request)
    resp = _dump(response)
    material = ((req.get("material") or {}).get("host_material") or "palladium")
    lattice = req.get("lattice") or {}
    enhancement = (resp.get("enhancement") or {}).get("total")
    observables = resp.get("observables") or {}
    typed_rate = (
        ((resp.get("quantity_results") or {}).get("quantities") or {}).get("reaction_rate")
        or {}
    )
    if typed_rate:
        fusion_rate = typed_rate.get("value")
    else:
        fusion_rate = observables.get("reaction_rate")
    rate_mode = req.get("rate_mode") or "two_body"
    supplied_env = supplied_fields(request, "environmental")
    temperature = optional_float(supplied_env.get("temperature"))
    pressure_pa = optional_float(supplied_env.get("pressure"))
    provenance = provenance_from_mapping(req)
    heat = prefer_heat_watts(
        observables.get("excess_heat_watts"),
        pipeline_result,
        resp.get("quantity_results"),
    )
    saturation = compact_saturation_snippet(
        enhancement_factor=enhancement,
        report=(resp.get("enhancement") or {}).get("saturation"),
    )
    return await persist_best_effort(
        experiment_type="unified_theory",
        name=campaign_experiment_name(
            kind="Unified",
            material=material,
            rate_mode=str(rate_mode),
            temperature=temperature,
            tag=provenance.get("tag"),
        ),
        material=material,
        temperature_k=temperature,
        pressure_bar=_pa_to_bar(pressure_pa),
        loading_ratio=lattice.get("loading_ratio"),
        enhancement_factor=enhancement,
        fusion_rate=fusion_rate,
        energy_output_kev=None,
        excess_heat_watts=heat,
        duration_seconds=req.get("total_time"),
        parameters=_merge_parameters(
            {
                "host_material": material,
                "reactant": (req.get("material") or {}).get("reactant"),
                "radiant_calorimetry": bool(lattice.get("radiant_calorimetry")),
                "rate_mode": rate_mode,
                "use_theory_pipeline": req.get("use_theory_pipeline"),
                "enabled_theories": req.get("enabled_theories"),
            },
            req,
        ),
        results=_compact_results(
            experiment_type="unified_theory",
            response=resp,
            extra={
                "enhancement_saturation": saturation,
                "success_odds_margins": (
                    (resp.get("analytics_transparency") or {}).get(
                        "success_odds_margins"
                    )
                ),
                "miles_heat_scale": (
                    (resp.get("analytics_transparency") or {}).get("miles_heat_scale")
                ),
                "fusion_rate_status": typed_rate.get("status"),
                "fusion_rate_model_id": typed_rate.get("model_id")
                or ((resp.get("observables_provenance") or {}).get("reaction_rate") or {}).get(
                    "model_id"
                ),
                "fusion_rate_unit": typed_rate.get("unit"),
                "execution_id": (resp.get("quantity_results") or {}).get("execution_id"),
            },
        ),
        pipeline_result=pipeline_result,
        session_id=session_id,
        source=source,
        conditions={
            "temperature": temperature,
            "loading_ratio": lattice.get("loading_ratio"),
            "pressure": pressure_pa,
        },
    )


async def persist_bubble_lattice(
    request: Any,
    response: Any,
    *,
    session_id: Optional[str] = None,
    source: str = SOURCE_AUTO_PERSIST,
) -> Dict[str, Any]:
    req = _dump(request)
    resp = _dump(response)
    material = ((req.get("material") or {}).get("host_material") or "palladium")
    bubble = req.get("bubble") or {}
    lattice = req.get("lattice") or {}
    peak = resp.get("peak_conditions") or {}
    collapse = resp.get("collapse_results") or {}
    enhancement = peak.get("enhancement_factor") or collapse.get("peak_enhancement")
    breakdown = peak.get("enhancement_breakdown") or {}
    saturation_report = breakdown.get("saturation") if isinstance(breakdown, dict) else None
    saturation = compact_saturation_snippet(
        enhancement_factor=enhancement,
        report=saturation_report if isinstance(saturation_report, dict) else None,
    )
    attached = wrap_attached_pipeline(
        req.get("theory_result"),
        req.get("pipeline_scores"),
    )
    extra: Dict[str, Any] = {
        "peak_conditions": {
            k: peak.get(k)
            for k in ("temperature_k", "pressure_gpa", "enhancement_factor")
        },
        "enhancement_saturation": saturation,
    }
    if attached is not None:
        extra["composition_contract"] = dict(PIPELINE_NOT_COMBINABLE)
    supplied_bubble = supplied_fields(request, "bubble")
    temperature = optional_float(supplied_bubble.get("ambient_temperature_k"))
    pressure_bar = optional_float(supplied_bubble.get("driving_pressure_bar"))
    temp_label = (
        "T=unavailable" if temperature is None else f"T={float(temperature):.0f}K"
    )
    return await persist_best_effort(
        experiment_type="bubble_fusion",
        name=f"Bubble-lattice {material} {temp_label}",
        material=material,
        temperature_k=temperature,
        pressure_bar=pressure_bar,
        loading_ratio=lattice.get("loading_ratio"),
        enhancement_factor=enhancement,
        fusion_rate=None,
        energy_output_kev=None,
        excess_heat_watts=prefer_heat_watts(None, attached),
        duration_seconds=None,
        parameters=_merge_parameters(
            {
                "host_material": material,
                "reactant": (req.get("material") or {}).get("reactant"),
                "radiant_calorimetry": bool(lattice.get("radiant_calorimetry")),
                "rate_mode": req.get("rate_mode"),
                "frequency_khz": bubble.get("frequency_khz"),
                "initial_radius_um": bubble.get("initial_radius_um"),
            },
            req,
        ),
        results=_compact_results(
            experiment_type="bubble_fusion",
            response=resp,
            extra=extra,
        ),
        pipeline_result=attached,
        session_id=session_id,
        source=source,
        conditions={
            "temperature": temperature,
            "loading_ratio": lattice.get("loading_ratio"),
            "pressure": pressure_bar,
        },
    )


async def persist_theory_pipeline(
    request: Any,
    result: Any,
    *,
    session_id: Optional[str] = None,
    source: str = SOURCE_AUTO_PERSIST,
) -> Dict[str, Any]:
    req = _dump(request)
    payload = result.to_dict() if hasattr(result, "to_dict") else _dump(result)
    conditions = req.get("conditions") or payload.get("conditions") or {}
    supplied_conditions = supplied_fields(request, "conditions")
    if not supplied_conditions and isinstance(request, dict):
        supplied_conditions = conditions if isinstance(conditions, dict) else {}
    material_system = str(conditions.get("material_system") or "")
    host_from_system = (
        material_system.split("_", 1)[0] if "_" in material_system else material_system
    )
    material = str(conditions.get("host_material") or host_from_system or "palladium")
    reactant = (
        material_system.split("_", 1)[1] if "_" in material_system else None
    )
    temperature = optional_float(supplied_conditions.get("temperature"))
    pressure_pa = optional_float(supplied_conditions.get("pressure"))
    stored_conditions = dict(conditions or {})
    if temperature is None:
        stored_conditions.pop("temperature", None)
    else:
        stored_conditions["temperature"] = temperature
    if pressure_pa is None:
        stored_conditions.pop("pressure", None)
    else:
        stored_conditions["pressure"] = pressure_pa
    provenance = provenance_from_mapping(req)
    combined = payload.get("combined_enhancement")
    saturation = compact_saturation_snippet(enhancement_factor=combined)
    return await persist_best_effort(
        experiment_type="lenr",
        name=campaign_experiment_name(
            kind="Theory pipeline",
            material=material,
            rate_mode="pipeline",
            temperature=temperature,
            tag=provenance.get("tag"),
        ),
        material=material,
        temperature_k=temperature,
        pressure_bar=_pa_to_bar(pressure_pa),
        loading_ratio=conditions.get("loading_ratio"),
        enhancement_factor=combined,
        fusion_rate=None,
        energy_output_kev=None,
        excess_heat_watts=payload.get("total_energy_watts"),
        duration_seconds=None,
        parameters=_merge_parameters(
            {
                "enabled_theories": req.get("enabled_theories") or payload.get("enabled_theories"),
                "material_system": conditions.get("material_system"),
                "host_material": material,
                "reactant": reactant,
            },
            req,
        ),
        results=_compact_results(
            experiment_type="lenr",
            response=payload,
            extra={"enhancement_saturation": saturation},
        ),
        pipeline_result=result,
        session_id=session_id,
        source=source,
        conditions=stored_conditions,
    )


async def persist_failed_simulation(
    case: Dict[str, Any],
    error: BaseException,
    *,
    session_id: Optional[str] = None,
    source: str = SOURCE_AUTO_PERSIST,
) -> Dict[str, Any]:
    """Persist a campaign/unified case that raised so Analytics can show failures."""
    material = str(case.get("host_material") or "palladium")
    temperature = optional_float(case.get("temperature"))
    pressure_pa = optional_float(case.get("pressure"))
    pressure_bar = (
        _pa_to_bar(pressure_pa)
        if pressure_pa is not None
        else optional_float(case.get("pressure_bar"))
    )
    provenance = provenance_from_mapping(case)
    return await persist_best_effort(
        experiment_type="unified_theory",
        name=campaign_experiment_name(
            kind="Unified",
            material=material,
            rate_mode=str(case.get("rate_mode") or "two_body"),
            temperature=temperature,
            tag=provenance.get("tag") or case.get("tag"),
            failed=True,
        ),
        material=material,
        temperature_k=temperature,
        pressure_bar=pressure_bar,
        loading_ratio=case.get("loading_ratio"),
        enhancement_factor=None,
        fusion_rate=None,
        energy_output_kev=None,
        excess_heat_watts=None,
        duration_seconds=None,
        parameters=_merge_parameters(
            {
                "reactant": case.get("reactant"),
                "rate_mode": case.get("rate_mode"),
                "use_theory_pipeline": case.get("use_theory_pipeline"),
                "enabled_theories": case.get("enabled_theories"),
            },
            case,
        ),
        results={
            "is_model_output": True,
            "disclaimer": DISCLAIMER,
            "scientific_outcome": "failed",
            "error": str(error)[:500],
        },
        session_id=session_id,
        source=source,
        status=ExperimentStatus.FAILED.value,
        conditions={
            "temperature": temperature,
            "loading_ratio": case.get("loading_ratio"),
            "pressure": pressure_pa if pressure_pa is not None else pressure_bar,
        },
    )


# Alias used by the campaign runner.
persist_failed_run = persist_failed_simulation
