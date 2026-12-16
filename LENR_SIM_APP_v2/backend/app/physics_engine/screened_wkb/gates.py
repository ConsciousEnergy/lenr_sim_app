"""M11 gates: bare-Coulomb limit, turning points, mesh convergence.

Comparisons of screened potentials are reported only after every gate passes.
"""
from __future__ import annotations

import math
from typing import Dict, List, Sequence

from app.physics_engine.eqpet_benchmark.constants import CORRECTED, LISTING_FAITHFUL
from app.physics_engine.eqpet_benchmark.gamow import analytic_bare_coulomb_gamma, bare_coulomb_limit_gate

from .potentials import EV_TO_MEV, bare_coulomb_spec, constant_shift_spec, dielectric_spec, yukawa_spec
from .wkb import evaluate_barrier, geometric_gamma

BARE_LIMIT_REL_TOL = 1.0e-4
FAMILY_LIMIT_REL_TOL = 1.0e-5
SOMMERFELD_REL_TOL = 1.0e-6
TURNING_ANALYTIC_REL_TOL = 1.0e-9
TURNING_SCAN_AGREEMENT_REL_TOL = 1.0e-6
#: Probe values for the closed-form family checks; not scenario inputs.
GATE_PROBE_EPSILON_R = 2.0
GATE_PROBE_SHIFT_U_E_EV = 100.0
YUKAWA_LIMIT_LENGTH_OVER_B = 1.0e6


def _rel(a: float, b: float) -> float:
    return abs(a - b) / max(abs(b), 1.0e-300)


def bare_coulomb_limit_gates(
    energies_ev: Sequence[float],
    *,
    coulomb: float,
    r0_fm: float,
    reduced_mass_amu: float,
    n_fine: int,
    sommerfeld_eta,
) -> Dict[str, object]:
    rows: List[Dict[str, object]] = []
    bare = bare_coulomb_spec(coulomb)
    for energy_ev in energies_ev:
        energy = energy_ev * EV_TO_MEV
        b_bare = coulomb / energy
        analytic = analytic_bare_coulomb_gamma(energy, r0_fm, reduced_mass_amu, CORRECTED, coulomb_mev_fm=coulomb)
        numeric = geometric_gamma(bare["potential"], r0_fm, b_bare, energy, reduced_mass_amu, n_fine, CORRECTED)
        lam = YUKAWA_LIMIT_LENGTH_OVER_B * b_bare
        yuk = evaluate_barrier(yukawa_spec(lam, coulomb), energy, r0_fm=r0_fm,
                               reduced_mass_amu=reduced_mass_amu, mode=CORRECTED, n_mesh=n_fine // 4)
        eps1 = geometric_gamma(dielectric_spec(1.0, coulomb)["potential"], r0_fm, b_bare, energy,
                               reduced_mass_amu, n_fine, CORRECTED)
        shift0 = geometric_gamma(constant_shift_spec(0.0, coulomb, "gate_probe")["potential"], r0_fm, b_bare,
                                 energy, reduced_mass_amu, n_fine, CORRECTED)
        u_probe = GATE_PROBE_SHIFT_U_E_EV * EV_TO_MEV
        shift = constant_shift_spec(GATE_PROBE_SHIFT_U_E_EV, coulomb, "gate_probe")
        shift_numeric = geometric_gamma(shift["potential"], r0_fm, coulomb / (energy + u_probe), energy,
                                        reduced_mass_amu, n_fine, CORRECTED)
        shift_closed = analytic_bare_coulomb_gamma(energy + u_probe, r0_fm, reduced_mass_amu, CORRECTED,
                                                   coulomb_mev_fm=coulomb)
        diel = dielectric_spec(GATE_PROBE_EPSILON_R, coulomb)
        diel_numeric = geometric_gamma(diel["potential"], r0_fm, b_bare / GATE_PROBE_EPSILON_R, energy,
                                       reduced_mass_amu, n_fine, CORRECTED)
        diel_closed = analytic_bare_coulomb_gamma(energy, r0_fm, reduced_mass_amu, CORRECTED,
                                                  coulomb_mev_fm=coulomb / GATE_PROBE_EPSILON_R)
        point_charge = analytic_bare_coulomb_gamma(energy, 0.0, reduced_mass_amu, CORRECTED, coulomb_mev_fm=coulomb)
        pi_eta = math.pi * sommerfeld_eta(energy_ev)
        checks = {
            "geometric_mesh_vs_analytic": _rel(numeric["gamma"], analytic["gamma"]),
            "yukawa_long_length_vs_bare": _rel(float(yuk["gamma"]), numeric["gamma"]),
            "dielectric_eps1_vs_bare": _rel(eps1["gamma"], numeric["gamma"]),
            "shift_zero_vs_bare": _rel(shift0["gamma"], numeric["gamma"]),
            "shift_closed_form": _rel(shift_numeric["gamma"], shift_closed["gamma"]),
            "dielectric_closed_form": _rel(diel_numeric["gamma"], diel_closed["gamma"]),
            "point_charge_gamma_equals_pi_eta": _rel(point_charge["gamma"], pi_eta),
        }
        tolerances = {
            "geometric_mesh_vs_analytic": BARE_LIMIT_REL_TOL,
            "yukawa_long_length_vs_bare": FAMILY_LIMIT_REL_TOL,
            "dielectric_eps1_vs_bare": 1.0e-12,
            "shift_zero_vs_bare": 1.0e-12,
            "shift_closed_form": BARE_LIMIT_REL_TOL,
            "dielectric_closed_form": BARE_LIMIT_REL_TOL,
            "point_charge_gamma_equals_pi_eta": SOMMERFELD_REL_TOL,
        }
        rows.append({
            "energy_ev": energy_ev,
            "analytic_gamma": analytic["gamma"],
            "numeric_gamma": numeric["gamma"],
            "relative_errors": checks,
            "tolerances": tolerances,
            "passed": all(checks[key] <= tolerances[key] for key in checks),
        })
    eqpet_uniform = {mode: bare_coulomb_limit_gate(mode=mode) for mode in (LISTING_FAITHFUL, CORRECTED)}
    passed = all(row["passed"] for row in rows) and all(item["passed"] for item in eqpet_uniform.values())
    return {"passed": passed, "per_energy": rows, "eqpet_uniform_mesh_gate": eqpet_uniform}


def turning_point_gate(evaluations: Sequence[Dict[str, object]]) -> Dict[str, object]:
    rows: List[Dict[str, object]] = []
    for item in evaluations:
        result = item["result"]
        if result["status"] != "integrated":
            rows.append({"id": item["id"], "energy_ev": item["energy_ev"], "status": result["status"],
                         "passed": result["status"] == "barrier_vanishes"})
            continue
        log_tp = float(result["turning_point_log_scan_fm"])
        uniform_tp = result["turning_point_uniform_scan_fm"]
        scans_agree = uniform_tp is not None and _rel(float(uniform_tp), log_tp) <= TURNING_SCAN_AGREEMENT_REL_TOL
        analytic = item.get("analytic_turning_point_fm")
        analytic_rel = None if analytic is None else _rel(log_tp, float(analytic))
        analytic_ok = analytic_rel is None or analytic_rel <= TURNING_ANALYTIC_REL_TOL
        rows.append({
            "id": item["id"],
            "energy_ev": item["energy_ev"],
            "turning_point_fm": log_tp,
            "analytic_turning_point_fm": analytic,
            "analytic_relative_error": analytic_rel,
            "uniform_scan_fm": uniform_tp,
            "scans_agree": scans_agree,
            "passed": bool(scans_agree and analytic_ok),
        })
    return {"passed": all(row["passed"] for row in rows), "rows": rows}


def mesh_gate(evaluations: Sequence[Dict[str, object]]) -> Dict[str, object]:
    rows = [
        {"id": item["id"], "energy_ev": item["energy_ev"], **item["result"]["mesh"]}
        for item in evaluations
        if item["result"]["mesh"] is not None
    ]
    return {"passed": bool(rows) and all(row["passed"] for row in rows), "rows": rows}
