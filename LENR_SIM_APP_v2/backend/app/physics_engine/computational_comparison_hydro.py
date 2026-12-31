"""Hydrodynamic comparison rows: RP/KM, resolved extrema, solver-switch withhold."""
from __future__ import annotations

import dataclasses
from typing import Any, Dict, Mapping

from app.physics_engine.bubble_lattice_interaction import (
    BubbleLatticeInteraction,
    BubbleParameters,
    LatticeParameters,
)
from app.physics_engine.computational_comparison_conditions import HYDRO_REFINEMENT_LEVELS
from app.physics_engine.computational_comparison_withhold import apply_solver_switch_withhold
from app.physics_engine.rp_km_comparison import compare_rp_km
from app.physics_engine.screening_kernel import compute_screening_enhancement
from app.physics_engine.solver_switch_stability import (
    SWITCH_AT,
    record_run_solver_switch,
    withhold_unqualified_comparison,
)


def bubble_parameters(condition: Mapping[str, Any], *, gas_type: str = "deuterium") -> BubbleParameters:
    return BubbleParameters.for_gas(
        gas_type,
        initial_radius=float(condition["initial_radius_m"]),
        driving_pressure=float(condition["driving_pressure_pa"]),
        frequency=float(condition["frequency_hz"]),
        ambient_temperature=float(condition["temperature_k"]),
    )


def lattice_parameters(condition: Mapping[str, Any]) -> LatticeParameters:
    lattice = LatticeParameters.for_material(str(condition["host_material"]))
    lattice.loading_ratio = float(condition["loading_ratio"])
    return lattice


def _row(**kwargs: Any) -> Dict[str, Any]:
    row = {
        "question": kwargs.pop("question"),
        "shared_assumptions": kwargs.pop("shared_assumptions"),
        "observable": kwargs.pop("observable"),
        "unit": kwargs.pop("unit"),
        "decision_criterion": kwargs.pop("decision_criterion"),
        "depends_on_solver_branch": kwargs.pop("depends_on_solver_branch", False),
        "result": kwargs.pop("result"),
        "agreement_status": kwargs.pop("agreement_status"),
        "usable_for_comparison": True,
        "scored": False,
        "ranked": False,
    }
    row.update(kwargs)
    return row


def hydro_block(condition: Mapping[str, Any]) -> Dict[str, Any]:
    bubble = bubble_parameters(condition)
    lattice = lattice_parameters(condition)
    comparison = compare_rp_km(
        bubble,
        lattice,
        num_cycles=int(condition["num_cycles"]),
        refinement_levels=HYDRO_REFINEMENT_LEVELS,
    )
    rp_bubble = dataclasses.replace(bubble, bubble_dynamics_mode="rayleigh_plesset")
    rp_model = BubbleLatticeInteraction(rp_bubble, lattice)
    rp_result = rp_model.simulate_collapse(num_cycles=int(condition["num_cycles"]))
    sampled = float((rp_result.bubble_dynamics or {}).get("peak_mach") or 0.0)
    km_auto = sampled >= SWITCH_AT
    solver_used = "keller_miksis" if km_auto else "rayleigh_plesset"
    refined = (
        comparison["models"]["rayleigh_plesset"]["refinement"][-1]["extrema"]["peak_mach"]["value"]
    )
    stability = record_run_solver_switch(
        rp_model=rp_model,
        rp_collapse_result=rp_result,
        num_cycles=int(condition["num_cycles"]),
        solver_used=solver_used,
        km_auto_selected=km_auto,
        requested_mode="auto",
        refined_mach=refined,
    )
    comparison = withhold_unqualified_comparison(comparison, stability)
    rp = comparison["models"]["rayleigh_plesset"]
    km = comparison["models"]["keller_miksis"]
    production = comparison["models"][solver_used]
    rows = [
        _row(
            question="Do Rayleigh-Plesset and Keller-Miksis report the same resolved minimum radius?",
            shared_assumptions="Identical bubble and lattice inputs; only the dynamics mode differs.",
            observable="resolved_min_radius",
            unit="m",
            decision_criterion="Same kind and unit; relative gap above 1e-2 is disagreement.",
            depends_on_solver_branch=True,
            agreement_status=_numeric_status(
                rp["refinement"][-1]["extrema"]["min_radius_m"]["value"],
                km["refinement"][-1]["extrema"]["min_radius_m"]["value"],
            ),
            result={
                "rayleigh_plesset_m": rp["refinement"][-1]["extrema"]["min_radius_m"]["value"],
                "keller_miksis_m": km["refinement"][-1]["extrema"]["min_radius_m"]["value"],
            },
        ),
        _row(
            question="Do the two solvers agree on resolved peak Mach and validity band?",
            shared_assumptions="Validity bands are model bookkeeping, not cited laboratory bounds.",
            observable="resolved_peak_mach",
            unit="1",
            decision_criterion="Both solvers must sit inside their own Mach band to be in domain.",
            depends_on_solver_branch=True,
            agreement_status=_validity_status(rp["validity"], km["validity"]),
            result={
                "rayleigh_plesset": rp["validity"],
                "keller_miksis": km["validity"],
            },
        ),
        _row(
            question="Does the production output grid resolve the collapse the integrator finds?",
            shared_assumptions="Production still reports output-grid extrema.",
            observable="production_vs_resolved_min_radius",
            unit="m",
            decision_criterion="Relative gap above 1e-2 means the production extrema are unresolved.",
            depends_on_solver_branch=True,
            agreement_status=(
                "agree" if production["engine_vs_resolved"]["engine_extrema_resolved"] else "disagree"
            ),
            result={
                "solver_used": solver_used,
                "production_min_radius_m": production["engine_reported"]["min_radius_m"]["value"],
                "resolved_min_radius_m": production["refinement"][-1]["extrema"]["min_radius_m"]["value"],
                "engine_extrema_resolved": production["engine_vs_resolved"]["engine_extrema_resolved"],
            },
        ),
        _row(
            question="Is the production RP-to-KM switch stable under sampling versus resolution?",
            shared_assumptions="Production still switches on sampled Mach >= 0.3. D7 stays open.",
            observable="solver_switch_stability",
            unit="1",
            decision_criterion="Unqualified comparisons that depend on the branch are withheld when unstable.",
            depends_on_solver_branch=False,
            agreement_status="stable" if stability["branch_stable"] else "unstable",
            result=stability,
        ),
    ]
    peak_t = float(production["engine_reported"]["max_temperature_k"])
    screening = compute_screening_enhancement(
        temperature_k=peak_t,
        material=str(condition["host_material"]),
        screening_potential_ev=float(lattice.screening_potential),
        reaction=lattice.reaction,
    )
    rows.append(
        _row(
            question="Is Assenbaum screening licensed at the production collapse-peak temperature?",
            shared_assumptions="Cited host U_e; license U_e/E <= 0.1. Collapse peak follows the solver that ran.",
            observable="screening_physical_status",
            unit="status",
            decision_criterion="Unlicensed screening is omitted; a display ceiling is not the applied factor.",
            depends_on_solver_branch=True,
            agreement_status=(
                "in_domain" if screening.get("physical_status") == "computed" else "out_of_domain"
            ),
            result={
                "physical_status": screening.get("physical_status"),
                "ue_over_e": screening.get("ue_over_e"),
                "accuracy_licensed": screening.get("accuracy_licensed"),
                "physical_enhancement": screening.get("physical_enhancement"),
                "presentation_ceiling": screening.get("presentation_ceiling"),
                "entered_product": screening.get("physical_status") == "computed",
            },
        )
    )
    withheld_rows = [apply_solver_switch_withhold(row, stability) for row in rows]
    gas = _gas_fill_diagnostic(condition, lattice, stability)
    return {
        "engine_group": "hydrodynamics",
        "counts_once": True,
        "members": [
            "rayleigh_plesset",
            "keller_miksis",
            "rp_km_comparison",
            "collapse_extrema_readout",
        ],
        "solver_switch_stability": stability,
        "dynamics_comparison": comparison,
        "production_solver_used": solver_used,
        "rows": withheld_rows,
        "gas_fill_diagnostic": gas,
        "refinement_levels": list(HYDRO_REFINEMENT_LEVELS),
    }


def _numeric_status(left: float, right: float, rel: float = 1e-2) -> str:
    scale = max(abs(left), abs(right), 1e-300)
    return "agree" if abs(left - right) / scale <= rel else "disagree"


def _validity_status(rp: Mapping[str, Any], km: Mapping[str, Any]) -> str:
    if not rp.get("within_validity") or not km.get("within_validity"):
        return "out_of_domain"
    return "agree" if rp.get("regime") == km.get("regime") else "disagree"


def _gas_fill_diagnostic(
    condition: Mapping[str, Any],
    lattice: LatticeParameters,
    stability: Mapping[str, Any],
) -> Dict[str, Any]:
    samples = {}
    for gas in ("hydrogen", "deuterium"):
        bubble = bubble_parameters(condition, gas_type=gas)
        model = BubbleLatticeInteraction(bubble, lattice)
        result = model.simulate_collapse(num_cycles=int(condition["num_cycles"]))
        samples[gas] = {
            "gas_type": gas,
            "polytropic_index": float(bubble.polytropic_index),
            "sampled_peak_mach": float((result.bubble_dynamics or {}).get("peak_mach") or 0.0),
        }
    row = _row(
        question="Does H2 versus D2 gas fill change sampled Mach on the same host inputs?",
        shared_assumptions="Gas fill is a model label. Named Ni-H cases keep the deuterium default.",
        observable="sampled_peak_mach",
        unit="1",
        decision_criterion="Diagnostic only; not a laboratory fill measurement.",
        depends_on_solver_branch=True,
        agreement_status=_numeric_status(
            samples["hydrogen"]["sampled_peak_mach"],
            samples["deuterium"]["sampled_peak_mach"],
        ),
        result=samples,
    )
    return apply_solver_switch_withhold(row, stability)
