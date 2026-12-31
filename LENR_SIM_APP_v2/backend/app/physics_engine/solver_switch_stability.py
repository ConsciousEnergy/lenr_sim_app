"""Interim solver-switch stability until D7 settles dynamics sampling.

Production still switches Rayleigh-Plesset to Keller-Miksis when the
output-grid peak Mach reaches 0.3. This record keeps the sampled and
resolved Rayleigh-Plesset Mach values and the solver actually used. When
those two estimates fall on different sides of 0.3, or the resolved value
is missing, the branch is unstable and unqualified comparisons that depend
on it are withheld.

The production switch itself is unchanged. Model output only; ``lenr_proved``
stays false.
"""
from __future__ import annotations

import math
from typing import Any, Dict, Optional

SWITCH_AT = 0.3
STABILITY_SCHEMA = "solver-switch-stability-v1"


def _finite_mach(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        mach = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(mach):
        return None
    return mach


def _crosses_switch(mach: Optional[float], switch_at: float) -> Optional[bool]:
    if mach is None:
        return None
    return mach >= switch_at


def assess_solver_switch(
    *,
    sampled_mach: Any,
    refined_mach: Any,
    switch_at: float = SWITCH_AT,
) -> Dict[str, Any]:
    """Compare sampled and resolved Mach against the production 0.3 switch."""
    sampled = _finite_mach(sampled_mach)
    refined = _finite_mach(refined_mach)
    sampled_side = _crosses_switch(sampled, switch_at)
    refined_side = _crosses_switch(refined, switch_at)
    branch_stable = (
        sampled_side is not None
        and refined_side is not None
        and sampled_side == refined_side
    )
    return {
        "sampled_mach": sampled if sampled is not None else sampled_mach,
        "refined_mach": refined if refined is not None else refined_mach,
        "switch_at": float(switch_at),
        "branch_stable": bool(branch_stable),
        "unqualified_comparison_allowed": bool(branch_stable),
        "record_both": True,
    }


def resolve_rp_peak_mach(model: Any, *, num_cycles: int) -> Optional[float]:
    """Integrator-resolved Rayleigh-Plesset peak Mach, or None on failure."""
    try:
        from app.physics_engine.collapse_extrema_readout import resolve_model_extrema

        resolved = resolve_model_extrema(model, num_cycles=num_cycles)
        if not resolved.get("integration_success", False):
            return None
        return _finite_mach((resolved.get("peak_mach") or {}).get("value"))
    except Exception:
        return None


def record_run_solver_switch(
    *,
    rp_model: Any,
    rp_collapse_result: Any,
    num_cycles: int,
    solver_used: str,
    km_auto_selected: bool,
    requested_mode: str,
    refined_mach: Any = None,
) -> Dict[str, Any]:
    """Record both RP Mach estimates and the solver the product actually used."""
    sampled = _finite_mach(
        (getattr(rp_collapse_result, "bubble_dynamics", None) or {}).get("peak_mach")
    )
    refined = _finite_mach(refined_mach)
    if refined is None:
        refined = resolve_rp_peak_mach(rp_model, num_cycles=num_cycles)
    assessment = assess_solver_switch(sampled_mach=sampled, refined_mach=refined)
    return {
        "schema": STABILITY_SCHEMA,
        **assessment,
        "solver_used": str(solver_used),
        "km_auto_selected": bool(km_auto_selected),
        "requested_mode": str(requested_mode),
        "production_switch_unchanged": True,
        "kind": "model_output",
        "lenr_proved": False,
        "note": (
            "Sampled Mach is the production output-grid Rayleigh-Plesset peak. "
            "Refined Mach is the integrator-resolved Rayleigh-Plesset peak. "
            "When the two estimates fall on different sides of 0.3, or the "
            "resolved value is missing, unqualified comparisons that depend on "
            "the solver branch are withheld. The production switch is unchanged. "
            "lenr_proved stays false."
        ),
    }


def withhold_unqualified_comparison(
    comparison: Dict[str, Any],
    stability: Dict[str, Any],
) -> Dict[str, Any]:
    """Keep an opt-in diagnostic visible and mark it unqualified when unstable."""
    if not comparison:
        return comparison
    allowed = bool(stability.get("unqualified_comparison_allowed"))
    return {
        **comparison,
        "unqualified_comparison_allowed": allowed,
        "comparison_withheld": not allowed,
        "withheld_reason": None if allowed else "solver_switch_unstable",
    }


__all__ = [
    "SWITCH_AT",
    "STABILITY_SCHEMA",
    "assess_solver_switch",
    "record_run_solver_switch",
    "resolve_rp_peak_mach",
    "withhold_unqualified_comparison",
]
