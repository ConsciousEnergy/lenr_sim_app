"""Consume the #705 solver-switch withhold flag in comparison rows.

When sampled and resolved Rayleigh-Plesset Mach fall on different sides of
0.3, or the resolved value is missing, unqualified comparisons that depend
on the solver branch stay visible as diagnostics and are not scored or
ranked as usable comparisons.
"""
from __future__ import annotations

from typing import Any, Dict, Mapping

WITHHELD_REASON = "solver_switch_unstable"


def solver_switch_allows_unqualified(stability: Mapping[str, Any] | None) -> bool:
    if not stability:
        return False
    return bool(stability.get("unqualified_comparison_allowed"))


def apply_solver_switch_withhold(
    row: Dict[str, Any],
    stability: Mapping[str, Any] | None,
) -> Dict[str, Any]:
    """Mark a branch-dependent row withheld without dropping the diagnostic."""
    withheld = dict(row)
    depends = bool(withheld.get("depends_on_solver_branch"))
    allowed = solver_switch_allows_unqualified(stability)
    withheld["unqualified_comparison_allowed"] = allowed if depends else True
    if not depends:
        withheld.setdefault("comparison_withheld", False)
        withheld.setdefault("usable_for_comparison", True)
        withheld.setdefault("scored", False)
        withheld.setdefault("ranked", False)
        return withheld
    withheld["comparison_withheld"] = not allowed
    withheld["usable_for_comparison"] = allowed
    withheld["scored"] = False
    withheld["ranked"] = False
    if allowed:
        withheld["withheld_reason"] = None
        return withheld
    withheld["agreement_status"] = "withheld"
    withheld["withheld_reason"] = WITHHELD_REASON
    withheld["usable_value"] = None
    withheld["note"] = (
        "Solver-switch stability withheld this unqualified comparison. "
        "The diagnostic values stay visible and are not scored or ranked."
    )
    return withheld


def withhold_unsupported_host(row: Dict[str, Any], *, host_material: str) -> Dict[str, Any]:
    blocked = dict(row)
    blocked["usable_for_comparison"] = False
    blocked["comparison_withheld"] = True
    blocked["scored"] = False
    blocked["ranked"] = False
    blocked["agreement_status"] = "unsupported"
    blocked["withheld_reason"] = "unsupported_host"
    blocked["usable_value"] = None
    blocked["substitute_pd"] = False
    blocked["host_material"] = host_material
    return blocked
