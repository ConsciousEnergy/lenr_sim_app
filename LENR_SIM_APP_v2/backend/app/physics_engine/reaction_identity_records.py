"""Three named reaction records: selected branch, table candidate, heat scenario.

A library row must not authenticate the calculated channel or decide a watt
threshold. Model outputs are not laboratory measurements. ``lenr_proved`` stays
false.
"""
from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from app.physics_engine.parkhomov_validation import (
    infer_default_products,
    infer_default_reactants,
    validate_transmutation,
)
from app.physics_engine.rate_availability import serialized_rate_per_m3_s
from app.physics_engine.unified_lenr_model.reaction_identity import ReactionIdentity
from app.physics_engine.unified_lenr_model.reaction_spec import (
    DEPOSITION_DD_HE4_Q_MEV,
    DEPOSITION_DD_HE4_SCENARIO,
)

RECORDS_SCHEMA = "reaction-identity-records-v1"
ETA_MIN = 0.0
ETA_MAX = 1.0
ISOLATED_BRANCH_ETA = 1.0

# Products include emitted particles. Table rows may omit leptons or photons.
_BRANCH_PRODUCTS: Dict[str, Tuple[Tuple[str, int], ...]] = {
    "D(d,n)He3": (("He", 3), ("n", 1)),
    "D(d,p)T": (("T", 3), ("H", 1)),
    "D(d,gamma)He4": (("He", 4),),
    "p(p,e+nu)d": (("D", 2),),
    "p(d,gamma)He3": (("He", 3),),
}
_BRANCH_EMITTED: Dict[str, Tuple[str, ...]] = {
    "D(d,n)He3": ("n",),
    "D(d,p)T": ("p",),
    "D(d,gamma)He4": ("gamma",),
    "p(p,e+nu)d": ("e+", "nu"),
    "p(d,gamma)He3": ("gamma",),
}
_BRANCH_REACTANTS: Dict[str, Tuple[Tuple[str, int], ...]] = {
    "D(d,n)He3": (("D", 2), ("D", 2)),
    "D(d,p)T": (("D", 2), ("D", 2)),
    "D(d,gamma)He4": (("D", 2), ("D", 2)),
    "p(p,e+nu)d": (("H", 1), ("H", 1)),
    "p(d,gamma)He3": (("H", 1), ("D", 2)),
}


def _nuclide_dicts(entries: Sequence[Tuple[str, int]]) -> List[Dict[str, Any]]:
    return [{"symbol": symbol, "A": mass} for symbol, mass in entries]


def _nuclide_label(item: Any) -> str:
    if isinstance(item, Mapping):
        symbol = str(item.get("symbol") or "")
        mass = int(item.get("A") or 0)
    elif isinstance(item, (tuple, list)) and len(item) == 2:
        symbol = str(item[0])
        mass = int(item[1])
    else:
        return ""
    if symbol == "n" or mass <= 0:
        return symbol
    return f"{symbol}-{mass}"


def _products_label(products: Sequence[Any], fallback: str) -> str:
    labels = [label for label in (_nuclide_label(item) for item in products or ()) if label]
    return " + ".join(labels) if labels else fallback


def _product_key(products: Sequence[Any]) -> Tuple[Tuple[str, int], ...]:
    rows: List[Tuple[str, int]] = []
    for item in products or ():
        if isinstance(item, Mapping):
            rows.append((str(item.get("symbol") or ""), int(item.get("A") or 0)))
        elif isinstance(item, (tuple, list)) and len(item) == 2:
            rows.append((str(item[0]), int(item[1])))
    return tuple(sorted(rows, key=lambda row: (row[0], row[1])))


def selected_branch_products(reaction_id: str) -> Tuple[Tuple[str, int], ...]:
    return _BRANCH_PRODUCTS.get(reaction_id, ())


def product_identity_matches(
    selected_products: Sequence[Any], candidate_products: Sequence[Any]
) -> bool:
    selected = _product_key(selected_products)
    candidate = _product_key(candidate_products)
    if not selected or not candidate:
        return False
    return selected == candidate


def lookup_exploratory_table(host: str, reactant: str) -> Dict[str, Any]:
    """Host/reactant table search. The hit is a candidate, not the selected branch."""
    return validate_transmutation(
        reactants=infer_default_reactants(host, reactant),
        products=infer_default_products(host, reactant),
    )


def stamp_exploratory_candidate(
    transmutation_validation: Optional[Mapping[str, Any]],
    *,
    selected_reaction_id: str,
) -> Dict[str, Any]:
    block = dict(transmutation_validation or {})
    block["record_role"] = "exploratory_table_candidate"
    block["selected_branch_reaction_id"] = selected_reaction_id
    block["implies_reactant_inventory"] = False
    block["feeds_production_rate_is_not_this_rate"] = True
    block["claim_tier"] = "speculative_exploratory"
    block["note"] = (
        "Exploratory library candidate. A table hit does not authenticate the "
        "selected branch or decide a heat threshold."
    )
    return block


def evaluate_candidate_substitution(
    *,
    selected_products: Sequence[Any],
    candidate: Optional[Mapping[str, Any]],
) -> Dict[str, Any]:
    row = dict(candidate or {})
    matches = product_identity_matches(selected_products, row.get("products") or ())
    if not row:
        return {
            "candidate_present": False,
            "product_identity_matches": False,
            "heat_substitution_allowed": False,
            "fit_substitution_allowed": False,
            "reason": "No table candidate is present.",
        }
    if matches:
        return {
            "candidate_present": True,
            "product_identity_matches": True,
            "heat_substitution_allowed": False,
            "fit_substitution_allowed": False,
            "reason": (
                "Product identity matches the selected branch, but heat and any "
                "branch-specific fit still use the selected-branch Q and rate. "
                "A table Q is not substituted."
            ),
        }
    selected_label = _products_label(selected_products, "unresolved products")
    candidate_label = _products_label(
        row.get("products") or (), "unresolved candidate products"
    )
    return {
        "candidate_present": True,
        "product_identity_matches": False,
        "heat_substitution_allowed": False,
        "fit_substitution_allowed": False,
        "reason": (
            f"Product identity differs: selected branch products {selected_label} "
            f"do not match table candidate products {candidate_label}. "
            "The heat decision and branch-specific fit refuse the substitution."
        ),
    }


def _primary_candidate(transmutation_validation: Mapping[str, Any]) -> Dict[str, Any]:
    matches = list(transmutation_validation.get("matching_reactions") or [])
    return dict(matches[0]) if matches else {}


def build_selected_rate_branch(
    identity: ReactionIdentity,
    rate_block: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    spec = identity.spec
    rate = dict((rate_block or {}).get("rate") or {})
    products = selected_branch_products(spec.reaction_id)
    reactants = _BRANCH_REACTANTS.get(spec.reaction_id, ())
    pair_density = identity.pair_density_m3
    return {
        "record": "selected_rate_branch",
        "reaction_id": spec.reaction_id,
        "branch": spec.branch,
        "reactants": _nuclide_dicts(reactants),
        "products": _nuclide_dicts(products),
        "emitted_particles": list(_BRANCH_EMITTED.get(spec.reaction_id, ())),
        "q_value_mev": spec.q_value_mev,
        "q_source": spec.s_factor_source or spec.status_reason,
        "rate_status": identity.rate_status,
        "rate_per_m3_s": serialized_rate_per_m3_s(rate) if rate else None,
        "loading_ratio_implies_inventory": False,
        "pair_factor_m_minus_6": None if pair_density is None else float(pair_density),
        "pair_factor_unit": "m^-6",
        "pair_density_m3": None if pair_density is None else float(pair_density),
        "pair_density_unit": "m^-6",
        "host_material": identity.host_material,
        "loaded_isotope": identity.loaded_isotope,
        "lenr_proved": False,
    }


def build_heat_scenario(
    identity: ReactionIdentity,
    *,
    rate_basis: Optional[str] = None,
    open_questions: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    spec = identity.spec
    when = dict((open_questions or {}).get("when") or {})
    scenario_q = spec.deposition_q_value_mev
    if scenario_q is None and spec.deposition_model == DEPOSITION_DD_HE4_SCENARIO:
        scenario_q = DEPOSITION_DD_HE4_Q_MEV
    return {
        "record": "hypothetical_heat_scenario",
        "scenario_id": spec.deposition_model,
        "q_mev": scenario_q,
        "selected_branch_q_mev": spec.q_value_mev,
        "is_selected_branch_verdict": False,
        "recovery_fraction_eta": ISOLATED_BRANCH_ETA,
        "eta_min": ETA_MIN,
        "eta_max": ETA_MAX,
        "duty_applied_once": True,
        "peak_rate_needs_time_model": rate_basis == "collapse_peak",
        "heat_comparison_reason": when.get("heat_comparison_reason"),
        "selected_q_mev": when.get("selected_q_mev", spec.q_value_mev),
        "note": (
            "Named deposition scenario. Not the selected-branch heat floor. "
            "Isolated-branch recovery requires 0 ≤ η ≤ 1."
        ),
        "lenr_proved": False,
    }


def build_reaction_identity_records(
    *,
    identity: ReactionIdentity,
    rate_block: Optional[Mapping[str, Any]] = None,
    transmutation_validation: Optional[Mapping[str, Any]] = None,
    loading_ratio: Optional[float] = None,
    rate_basis: Optional[str] = None,
    open_questions: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    selected = build_selected_rate_branch(identity, rate_block)
    table = stamp_exploratory_candidate(
        transmutation_validation,
        selected_reaction_id=identity.spec.reaction_id,
    )
    candidate = _primary_candidate(table)
    substitution = evaluate_candidate_substitution(
        selected_products=selected["products"],
        candidate=candidate,
    )
    loading = None if loading_ratio is None else float(loading_ratio)
    return {
        "schema": RECORDS_SCHEMA,
        "selected_rate_branch": selected,
        "exploratory_table_candidate": {
            "record": "exploratory_table_candidate",
            "parkhomov_match": table.get("parkhomov_match"),
            "candidates": list(table.get("matching_reactions") or []),
            "primary": candidate or None,
            "implies_reactant_inventory": False,
            "loading_ratio": loading,
            "feeds_production_rate_is_not_this_rate": True,
            "claim_tier": "speculative_exploratory",
            "note": table.get("note"),
        },
        "hypothetical_heat_scenario": build_heat_scenario(
            identity, rate_basis=rate_basis, open_questions=open_questions
        ),
        "candidate_substitution": substitution,
        "lenr_proved": False,
    }


def inject_table_candidate(
    records: Mapping[str, Any], candidate: Mapping[str, Any]
) -> Dict[str, Any]:
    """Replace only the candidate view. Selected branch and heat stay put."""
    updated = dict(records)
    selected = dict(updated.get("selected_rate_branch") or {})
    heat = dict(updated.get("hypothetical_heat_scenario") or {})
    table = dict(updated.get("exploratory_table_candidate") or {})
    table["primary"] = dict(candidate)
    table["candidates"] = [dict(candidate)]
    table["parkhomov_match"] = "injected"
    substitution = evaluate_candidate_substitution(
        selected_products=selected.get("products") or (),
        candidate=candidate,
    )
    updated["exploratory_table_candidate"] = table
    updated["selected_rate_branch"] = selected
    updated["hypothetical_heat_scenario"] = heat
    updated["candidate_substitution"] = substitution
    return updated


def stamp_shell_pairing_exploratory(
    rate_block: Optional[Dict[str, Any]],
    records: Mapping[str, Any],
) -> Dict[str, Any]:
    block = dict(rate_block or {})
    pairing = dict(block.get("shell_pairing_branching") or {})
    if not pairing:
        return block
    substitution = dict(records.get("candidate_substitution") or {})
    pairing["claim_tier"] = pairing.get("claim_tier") or "speculative_exploratory"
    pairing["selected_branch_fit"] = False
    pairing["fit_substitution_allowed"] = False
    pairing["fit_refusal_reason"] = substitution.get("reason")
    pairing["note"] = (
        "Shell-pairing annotation stays exploratory. It re-weights table "
        "candidates only and does not authenticate the selected rate branch."
    )
    block["shell_pairing_branching"] = pairing
    return block


__all__ = [
    "RECORDS_SCHEMA",
    "build_reaction_identity_records",
    "evaluate_candidate_substitution",
    "inject_table_candidate",
    "lookup_exploratory_table",
    "product_identity_matches",
    "stamp_exploratory_candidate",
    "stamp_shell_pairing_exploratory",
]
