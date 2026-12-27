"""Keep the 50-point enhancement timeline from deciding scientific questions.

Headline minima, compression, peak conditions, and downstream eligibility
follow the solver extrema (production output grid, with integrator-resolved
extrema beside them). The 50-row timeline remains a display summary. Its
sampled minimum can sit between solver samples, so the sampling gap stays
visible.

This module does not change the 0.3 Mach switch, the production KM
derivative, or the default pressure law. A radius match does not validate a
nuclear rate. ``lenr_proved`` stays false.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence

WAVEFORM_DECISION_SCHEMA = "waveform-decision-v1"
TIMELINE_SAMPLE_COUNT = 50
# Fine RP/KM comparison on the 0.9 bar Pd-D reference (26 December 2026).
NOMINAL_RP_KM_MIN_GAP_UM = 0.24118
INITIAL_OVER_MINIMUM = "initial_radius_over_minimum"
SAMPLED_MAX_OVER_MIN = "sampled_maximum_over_sampled_minimum"


def _timeline_minimum(timeline: Sequence[Dict[str, Any]]) -> Dict[str, float]:
    if not timeline:
        return {"radius_um": 0.0, "normalized_time": 0.0, "time_s": 0.0}
    best = min(timeline, key=lambda row: float(row.get("radius_um", 0.0)))
    return {
        "radius_um": float(best.get("radius_um", 0.0)),
        "normalized_time": float(best.get("normalized_time", 0.0)),
        "time_s": float(best.get("time_s", 0.0)),
        "sample_count": float(len(timeline)),
    }


def production_compression_readout(
    *,
    initial_radius_um: float,
    minimum_radius_um: float,
    compression_ratio: float,
) -> Dict[str, Any]:
    return {
        "kind": INITIAL_OVER_MINIMUM,
        "label": "initial radius / minimum",
        "resolution": "production_output_grid",
        "initial_radius_um": float(initial_radius_um),
        "minimum_radius_um": float(minimum_radius_um),
        "value": float(compression_ratio),
    }


def sampled_compression_readout(
    *,
    compression_invariant: float,
    sample_count: int,
) -> Dict[str, Any]:
    return {
        "kind": SAMPLED_MAX_OVER_MIN,
        "label": "sampled maximum / sampled minimum",
        "resolution": f"enhancement_timeline_{int(sample_count)}_samples",
        "sample_count": int(sample_count),
        "value": float(compression_invariant),
    }


def build_waveform_decision(
    timeline: List[Dict[str, Any]],
    *,
    production_min_radius_um: float,
    production_min_time_s: float,
    resolved_min_radius_um: Optional[float] = None,
    resolved_min_time_s: Optional[float] = None,
    initial_radius_um: float = 10.0,
    compression_ratio: float = 1.0,
) -> Dict[str, Any]:
    """Scientific minima follow solver extrema. The timeline cannot override."""
    sampled = _timeline_minimum(timeline)
    production_min = float(production_min_radius_um)
    scientific_min = (
        float(resolved_min_radius_um)
        if resolved_min_radius_um is not None
        else production_min
    )
    scientific_time = (
        float(resolved_min_time_s)
        if resolved_min_time_s is not None
        else float(production_min_time_s)
    )
    sampling_gap_um = float(sampled["radius_um"] - production_min)
    return {
        "schema": WAVEFORM_DECISION_SCHEMA,
        "timeline_can_decide": False,
        "scientific_min_follows": "resolved_solver_extrema",
        "product_min_follows": "production_output_grid",
        "peak_conditions_follow": "production",
        "downstream_eligibility_follows": "production_solver_extrema",
        "timeline": {
            "sample_count": int(sampled.get("sample_count", len(timeline))),
            "resolution": "enhancement_timeline_uniform_normalized_time",
            "min_radius_um": sampled["radius_um"],
            "normalized_time": sampled["normalized_time"],
            "time_s": sampled["time_s"],
            "role": "display_summary",
        },
        "production": {
            "min_radius_um": production_min,
            "time_s": float(production_min_time_s),
            "resolution": "production_output_grid",
        },
        "resolved": {
            "min_radius_um": scientific_min,
            "time_s": scientific_time,
            "resolution": "integrator_steps_and_dense_output",
        },
        "sampling_gap_um": sampling_gap_um,
        "sampling_gap_exceeds_nominal_rp_km_min_gap": abs(sampling_gap_um)
        > NOMINAL_RP_KM_MIN_GAP_UM,
        "nominal_rp_km_min_gap_um": NOMINAL_RP_KM_MIN_GAP_UM,
        "compression": production_compression_readout(
            initial_radius_um=initial_radius_um,
            minimum_radius_um=production_min,
            compression_ratio=compression_ratio,
        ),
        "lenr_proved": False,
        "note": (
            "The 50-point enhancement timeline is a display summary. Scientific "
            "minima, compression, and eligibility follow the solver extrema. "
            "A radius match does not validate a nuclear rate. lenr_proved stays "
            "false and EQ-OPEN-* stay OPEN."
        ),
    }


__all__ = [
    "NOMINAL_RP_KM_MIN_GAP_UM",
    "WAVEFORM_DECISION_SCHEMA",
    "build_waveform_decision",
    "production_compression_readout",
    "sampled_compression_readout",
]
