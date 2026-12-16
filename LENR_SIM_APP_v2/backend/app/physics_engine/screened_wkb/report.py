"""Screened-WKB comparison report (Review 03 M11 / P0-05 tail).

Order is fixed: bare-Coulomb limit, turning points and mesh convergence run
first. Thomas–Fermi, Yukawa, constant-shift, dielectric and EQPET rows are
compared only when every gate passes; otherwise the comparison block is
withheld with ``blocked_by_gates``.
"""
from __future__ import annotations

import math
from typing import Dict, List, Optional, Sequence, Tuple

from app.physics_engine.eqpet_benchmark.constants import (
    CORRECTED,
    LISTING_GAMOW,
    LISTING_R0_FM,
    corrected_gamow_coeff,
)
from app.physics_engine.eqpet_benchmark.gamow import analytic_bare_coulomb_gamma, barrier_probability
from app.physics_engine.screening_kernel import assenbaum_accuracy_licensed, ue_over_e
from app.physics_engine.unified_lenr_model.config import MaterialProperties
from app.physics_engine.unified_lenr_model.reaction_spec import DD_SPEC
from app.physics_engine.unified_lenr_model.screening_data import get_screening_potential_range

from .gates import bare_coulomb_limit_gates, mesh_gate, turning_point_gate
from .potentials import (
    EV_TO_MEV,
    bare_coulomb_spec,
    codata_coulomb_mev_fm,
    constant_shift_spec,
    dielectric_spec,
    eqpet_hypothesis_spec,
    thomas_fermi_spec,
    yukawa_length_for_shift_fm,
    yukawa_spec,
)
from .wkb import evaluate_barrier, geometric_gamma

HARNESS_ID = "p2-m11-screened-wkb"
#: 300 K kT, then decades to 10 keV (centre-of-mass energies).
DEFAULT_ENERGIES_EV: Tuple[float, ...] = (0.025852, 1.0, 10.0, 100.0, 1000.0, 10000.0)
DEFAULT_EQPET_CASES: Tuple[Tuple[float, float], ...] = ((1.0, 1.0), (2.0, 2.0))
DEFAULT_N_MESH = 1000
#: Review 03 P0-05 documented probe: x = U_e/E = 0.099 at E = 100 eV, D + D.
ASSENBAUM_PROBE_ENERGY_EV = 100.0
ASSENBAUM_PROBE_X = 0.099
ASSENBAUM_PROBE_DOCUMENTED_REL_ERROR = 0.4011
LN10 = math.log(10.0)


def harness_tags() -> Dict[str, object]:
    return {
        "model_estimate": True,
        "not_a_measurement": True,
        "lenr_proved": False,
        "feeds_scoring": False,
        "feeds_eq_open": False,
        "feeds_claim_tiers": False,
        "eq_open_stay_open": True,
        "in_theory_registry": False,
    }


def _validate_energies(energies_ev: Sequence[float]) -> Tuple[float, ...]:
    values = tuple(float(e) for e in energies_ev)
    if not values or any(not math.isfinite(e) or e <= 0.0 for e in values):
        raise ValueError("energies_ev must be a non-empty list of positive finite energies")
    return values


def _build_specs(
    *,
    coulomb: float,
    mobile_electron_density_m3: Optional[float],
    yukawa_u_e_ev: Optional[float],
    shift_u_e_ev: Optional[float],
    dielectric_epsilon_r: Optional[float],
    eqpet_cases: Sequence[Tuple[float, float]],
) -> Tuple[List[Dict[str, object]], Dict[str, object], List[Dict[str, object]]]:
    pd = MaterialProperties.palladium()
    pd_range = get_screening_potential_range("palladium")
    n_e = pd.mobile_electron_density_m3 if mobile_electron_density_m3 is None else float(mobile_electron_density_m3)
    n_e_source = "MaterialProperties.palladium().mobile_electron_density_m3" if mobile_electron_density_m3 is None else "caller"
    u_yuk = pd_range.typical if yukawa_u_e_ev is None else float(yukawa_u_e_ev)
    u_shift = pd_range.typical if shift_u_e_ev is None else float(shift_u_e_ev)
    ue_source = f"palladium typical U_e, cited range {pd_range.minimum:g}-{pd_range.maximum:g} eV ({', '.join(pd_range.citations)})"
    specs = [
        bare_coulomb_spec(coulomb),
        thomas_fermi_spec(n_e, coulomb, n_e_source),
        yukawa_spec(
            yukawa_length_for_shift_fm(u_yuk, coulomb),
            coulomb,
            evidence_note=(
                "Yukawa form is an assumption. Its length is set so Z1Z2e²/λ equals the cited U_e; "
                "the cited U_e is a fitted shift, so the radial shape is not measured."
            ),
            parameters={"u_e_matched_ev": u_yuk, "u_e_source": ue_source if yukawa_u_e_ev is None else "caller"},
        ),
        constant_shift_spec(u_shift, coulomb, ue_source if shift_u_e_ev is None else "caller"),
    ]
    not_computable: List[Dict[str, object]] = []
    if dielectric_epsilon_r is None:
        not_computable.append({
            "id": "dielectric_static",
            "status": "not_computable",
            "reason": "epsilon_r not supplied; there is no default static permittivity",
            **harness_tags(),
        })
    else:
        specs.append(dielectric_spec(dielectric_epsilon_r, coulomb))
    specs.extend(eqpet_hypothesis_spec(m, z) for m, z in eqpet_cases)
    inputs = {
        "reaction": "D+D",
        "reduced_mass_amu": DD_SPEC.reduced_mass_amu,
        "mobile_electron_density_m3": n_e,
        "mobile_electron_density_source": n_e_source,
        "yukawa_u_e_ev": u_yuk,
        "shift_u_e_ev": u_shift,
        "u_e_source": ue_source,
        "pd_u_e_range_ev": [pd_range.minimum, pd_range.typical, pd_range.maximum],
        "dielectric_epsilon_r": dielectric_epsilon_r,
        "eqpet_cases": [list(case) for case in eqpet_cases],
    }
    return specs, inputs, not_computable


def _assenbaum_probe(reduced_mass_amu: float, coulomb: float) -> Dict[str, object]:
    energy_ev = ASSENBAUM_PROBE_ENERGY_EV
    u_e_ev = ASSENBAUM_PROBE_X * energy_ev
    energy = energy_ev * EV_TO_MEV
    g_e = analytic_bare_coulomb_gamma(energy, 0.0, reduced_mass_amu, CORRECTED, coulomb_mev_fm=coulomb)["gamma"]
    g_shift = analytic_bare_coulomb_gamma(energy + u_e_ev * EV_TO_MEV, 0.0, reduced_mass_amu, CORRECTED,
                                          coulomb_mev_fm=coulomb)["gamma"]
    exact_ln_f = 2.0 * (g_e - g_shift)
    linear_ln_f = math.pi * DD_SPEC.sommerfeld_parameter(energy_ev) * ASSENBAUM_PROBE_X
    rel_error = math.exp(linear_ln_f - exact_ln_f) - 1.0
    return {
        "energy_ev": energy_ev,
        "ue_over_e": ASSENBAUM_PROBE_X,
        "exact_shift_ln_f": exact_ln_f,
        "linear_pi_eta_x_ln_f": linear_ln_f,
        "relative_error_of_exponential": rel_error,
        "documented_value": ASSENBAUM_PROBE_DOCUMENTED_REL_ERROR,
        "documented_in": "screening_kernel.expansion_parameter (Review 03 P0-05)",
        "matches_documented": abs(rel_error - ASSENBAUM_PROBE_DOCUMENTED_REL_ERROR) < 5.0e-4,
    }


def _comparison_row(
    item: Dict[str, object], *, r0_fm: float, reduced_mass_amu: float, n_fine: int
) -> Dict[str, object]:
    spec = item["spec"]
    result = item["result"]
    energy_ev = float(item["energy_ev"])
    energy = energy_ev * EV_TO_MEV
    coulomb = float(spec["coulomb_mev_fm"])
    bare_analytic = analytic_bare_coulomb_gamma(energy, r0_fm, reduced_mass_amu, CORRECTED,
                                                coulomb_mev_fm=coulomb)["gamma"]
    bare = geometric_gamma(bare_coulomb_spec(coulomb)["potential"], r0_fm, coulomb / energy, energy,
                           reduced_mass_amu, n_fine, CORRECTED)["gamma"]
    gamma = float(result["gamma"])
    u_e = spec["u_e_equivalent_ev"]
    x = None if u_e is None else ue_over_e(float(u_e), energy_ev)
    licensed = bool(u_e is not None and assenbaum_accuracy_licensed(float(u_e), energy_ev))
    assenbaum_log10 = None
    if licensed and x is not None:
        assenbaum_log10 = math.pi * DD_SPEC.sommerfeld_parameter(energy_ev) * x / LN10
    row: Dict[str, object] = {
        "id": spec["id"],
        "family": spec["family"],
        "energy_ev": energy_ev,
        "status": result["status"],
        "gamma": gamma,
        "log10_p": barrier_probability(2, gamma)["log10"],
        "bare_gamma_same_mesh": bare,
        "bare_gamma_analytic": bare_analytic,
        "log10_enhancement_vs_bare": 2.0 * (bare - gamma) / LN10,
        "turning_point_fm": result["turning_point_fm"],
        "classically_allowed_pockets": result.get("classically_allowed_pockets", 0),
        "mesh_relative_fine": None if result["mesh"] is None else result["mesh"]["relative_fine"],
        "u_e_equivalent_ev": u_e,
        "ue_over_e": x,
        "assenbaum_accuracy_licensed": licensed,
        "assenbaum_log10_f": assenbaum_log10,
        "assenbaum_status": "computed" if assenbaum_log10 is not None else "approximation_not_licensed",
        "parameters": spec["parameters"],
        "coulomb_mev_fm": spec["coulomb_mev_fm"],
        "evidence_status": spec["evidence_status"],
        "evidence_note": spec["evidence_note"],
        "hypothesis_potential": spec["hypothesis_potential"],
        "paper_model_estimate": spec["paper_model_estimate"],
        **harness_tags(),
    }
    if spec["hypothesis_potential"]:
        row["gamma_listing_coefficient_0p218"] = gamma * LISTING_GAMOW / corrected_gamow_coeff()
    return row


def screened_wkb_comparison_report(
    *,
    energies_ev: Optional[Sequence[float]] = None,
    mobile_electron_density_m3: Optional[float] = None,
    yukawa_u_e_ev: Optional[float] = None,
    shift_u_e_ev: Optional[float] = None,
    dielectric_epsilon_r: Optional[float] = None,
    eqpet_cases: Sequence[Tuple[float, float]] = DEFAULT_EQPET_CASES,
    r0_fm: float = LISTING_R0_FM,
    n_mesh: int = DEFAULT_N_MESH,
) -> Dict[str, object]:
    energies = _validate_energies(DEFAULT_ENERGIES_EV if energies_ev is None else energies_ev)
    if not math.isfinite(r0_fm) or r0_fm <= 0.0:
        raise ValueError("r0_fm must be positive and finite")
    if n_mesh < 50:
        raise ValueError("n_mesh must be at least 50")
    coulomb = codata_coulomb_mev_fm()
    mu = float(DD_SPEC.reduced_mass_amu)
    specs, inputs, not_computable = _build_specs(
        coulomb=coulomb,
        mobile_electron_density_m3=mobile_electron_density_m3,
        yukawa_u_e_ev=yukawa_u_e_ev,
        shift_u_e_ev=shift_u_e_ev,
        dielectric_epsilon_r=dielectric_epsilon_r,
        eqpet_cases=eqpet_cases,
    )
    evaluations: List[Dict[str, object]] = []
    for spec in specs:
        turning_fn = spec["analytic_turning_point"]
        for energy_ev in energies:
            energy = energy_ev * EV_TO_MEV
            evaluations.append({
                "id": spec["id"],
                "energy_ev": energy_ev,
                "spec": spec,
                "analytic_turning_point_fm": None if turning_fn is None else float(turning_fn(energy)),
                "result": evaluate_barrier(spec, energy, r0_fm=r0_fm, reduced_mass_amu=mu,
                                           mode=CORRECTED, n_mesh=n_mesh),
            })
    gates = {
        "bare_coulomb_limit": bare_coulomb_limit_gates(
            energies, coulomb=coulomb, r0_fm=r0_fm, reduced_mass_amu=mu, n_fine=4 * n_mesh,
            sommerfeld_eta=DD_SPEC.sommerfeld_parameter,
        ),
        "turning_points": turning_point_gate(evaluations),
        "mesh_convergence": mesh_gate(evaluations),
    }
    gates_passed = all(gate["passed"] for gate in gates.values())
    comparisons = (
        [_comparison_row(item, r0_fm=r0_fm, reduced_mass_amu=mu, n_fine=4 * n_mesh) for item in evaluations
         if item["result"]["status"] in ("integrated", "barrier_vanishes")]
        if gates_passed else []
    )
    return {
        "harness_id": HARNESS_ID,
        "review_id": "Review 03 M11 / P0-05 tail",
        **harness_tags(),
        "gate_order": ["bare_coulomb_limit", "turning_points", "mesh_convergence"],
        "gates": gates,
        "gates_passed": gates_passed,
        "comparison_status": "computed" if gates_passed else "blocked_by_gates",
        "comparisons": comparisons,
        "not_computable": not_computable,
        "assenbaum_truncation_probe": _assenbaum_probe(mu, coulomb),
        "inputs": inputs,
        "numerics": {
            "integrator": "eqpet_benchmark.gamow.trapezoid_gamma on a geometric R mesh",
            "gamow_coefficient_mode": CORRECTED,
            "gamow_coefficient": corrected_gamow_coeff(),
            "listing_gamow_coefficient": LISTING_GAMOW,
            "coulomb_mev_fm": coulomb,
            "probability": "P = exp(-2 Gamma), Gamma from r0 to the outer turning point",
            "enhancement_reference": "numeric bare Coulomb on the same mesh, with the row's Coulomb constant",
            "interpretation": "Barrier factors at fixed centre-of-mass energy; not rates, not Maxwellian averages",
            "r0_fm": r0_fm,
            "r0_note": "Inner cut-off; model assumption shared with the EQPET benchmark, not a nuclear radius fit.",
            "n_mesh_levels": [n_mesh, 2 * n_mesh, 4 * n_mesh],
            "energies_ev": list(energies),
            "energy_frame": "centre of mass",
        },
        "out_of_scope": [
            "Maxwellian averaging (thermal_sigmav owns it)",
            "dynamic, Lindhard or many-body screening",
            "any scored rate, EQ-OPEN discharge, claim tier, or lenr_proved",
            "reactions other than D+D",
        ],
    }
