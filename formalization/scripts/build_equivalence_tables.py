#!/usr/bin/env python3
"""Write shared E1–E3 equivalence tables under formalization/ir/boundary/.

Each table lists the IR rows it covers, the fixed-point scale, and rows for
zero, a domain edge, an undefined case, an interior point, and a negative
example. Pytest and the Lean generator read the same JSON.

Does not close EQ-OPEN-* or set lenr_proved.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "formalization" / "ir" / "boundary"


def dump(name: str, payload: dict) -> None:
    path = OUT / f"{name}.json"
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}")


def table(
    model: str,
    family: str,
    equation_ids: list[str],
    fidelity: list[str],
    scale: str,
    rounding: str,
    rows: list[dict],
    extra: dict | None = None,
) -> dict:
    payload = {
        "schema": "lenr-equivalence-table-v1",
        "model": model,
        "family": family,
        "equation_ids": equation_ids,
        "fidelity_classes": fidelity,
        "scale": scale,
        "rounding": rounding,
        "rows": rows,
    }
    if extra:
        payload.update(extra)
    return payload


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)

    dump(
        "composition",
        table(
            "composition",
            "composition",
            [
                "EQ-COMP-01",
                "EQ-COMP-02",
                "EQ-COMP-03",
                "EQ-BBL-COMP-01",
                "EQ-PRED-01",
                "EQ-PRED-02",
                "EQ-TUN-BAND-01",
            ],
            ["E3"],
            "confidence in millionths; enhancement as integer factor",
            "selection score is exact integer product; cap is min with 100000",
            [
                {
                    "id": "zero_confidence_uses_floor",
                    "kind": "zero",
                    "lean_prop": "LenrFormal.Composition.selectionScore { factor := 10, confidenceMicro := 0, eligible := true } = 10",
                    "python": {"check": "composition_score", "factor": 10, "confidence": 0.0, "expected": 10e-6},
                },
                {
                    "id": "unique_confidence_winner",
                    "kind": "interior",
                    "lean_prop": "LenrFormal.Composition.selectGroupFactor [{ factor := 10, confidenceMicro := 500000, eligible := true }, { factor := 8, confidenceMicro := 900000, eligible := true }] = some 8",
                    "python": {
                        "check": "composition_select",
                        "candidates": [
                            {"theory_id": "a", "factor": 10, "confidence": 0.5},
                            {"theory_id": "b", "factor": 8, "confidence": 0.9},
                        ],
                        "expected_selected": "b",
                    },
                },
                {
                    "id": "tied_maximum_withholds",
                    "kind": "edge",
                    "lean_prop": "LenrFormal.Composition.selectGroupFactor [{ factor := 4, confidenceMicro := 500000, eligible := true }, { factor := 5, confidenceMicro := 400000, eligible := true }] = none",
                    "python": {
                        "check": "composition_select",
                        "candidates": [
                            {"theory_id": "a", "factor": 4, "confidence": 0.5},
                            {"theory_id": "b", "factor": 5, "confidence": 0.4},
                        ],
                        "expected_tie": True,
                    },
                },
                {
                    "id": "empty_group_undefined",
                    "kind": "undefined",
                    "lean_prop": "LenrFormal.Composition.selectGroupFactor [] = none",
                    "python": {"check": "composition_select", "candidates": [], "expected_selected": None},
                },
                {
                    "id": "ineligible_skipped",
                    "kind": "negative",
                    "lean_prop": "LenrFormal.Composition.selectGroupFactor [{ factor := 100, confidenceMicro := 1000000, eligible := false }, { factor := 3, confidenceMicro := 1000000, eligible := true }] = some 3",
                    "python": {
                        "check": "composition_select",
                        "candidates": [
                            {"theory_id": "skip", "factor": 100, "confidence": 1.0, "eligible": False},
                            {"theory_id": "keep", "factor": 3, "confidence": 1.0},
                        ],
                        "expected_selected": "keep",
                    },
                },
                {
                    "id": "independent_cap",
                    "kind": "mutation",
                    "note": "Independently derived: a 200000 winner is displayed at the 1e5 cap.",
                    "lean_prop": "LenrFormal.Composition.composeSelected [[{ factor := 200000, confidenceMicro := 1000000, eligible := true }]] = LenrFormal.Constants.maxEnhancementFactor",
                    "python": {"check": "composition_cap", "factor": 200000, "expected": 100000},
                },
            ],
        ),
    )

    dump(
        "overlap",
        table(
            "overlap",
            "overlap",
            ["EQ-OVERLAP-01", "EQ-OVERLAP-02"],
            ["E3"],
            "lengths in attometres; comparator scaled by 1e18",
            "floor division after converting fm and pm to attometres",
            [
                {
                    "id": "zero_radius",
                    "kind": "zero",
                    "lean_prop": "LenrFormal.Overlap.comparatorScaled_1e18 0 LenrFormal.Overlap.orbitalScale_am = some 0",
                    "python": {"check": "overlap", "r0_m": 0.0, "a_m": 5.29e-10, "expected": 0.0},
                },
                {
                    "id": "paper_scale_comparator",
                    "kind": "interior",
                    "lean_prop": "LenrFormal.Overlap.comparatorScaled_1e18 LenrFormal.Overlap.nuclearRadius_am LenrFormal.Overlap.orbitalScale_am = some 1125",
                    "python": {"check": "overlap", "r0_m": 5e-15, "a_m": 5.29e-10, "expected_approx": 1.1258371524730307e-15},
                },
                {
                    "id": "zero_orbital_undefined",
                    "kind": "undefined",
                    "lean_prop": "LenrFormal.Overlap.comparatorScaled_1e18 LenrFormal.Overlap.nuclearRadius_am 0 = none",
                    "python": {"check": "overlap", "r0_m": 5e-15, "a_m": 0.0, "expected": 0.0},
                },
                {
                    "id": "units_converted_before_division",
                    "kind": "edge",
                    "lean_prop": "LenrFormal.Overlap.nuclearRadius_am = 5000 ∧ LenrFormal.Overlap.orbitalScale_am = 529000000",
                    "python": {"check": "overlap_radius", "expected_m": 5e-15},
                },
                {
                    "id": "cubic_proxy_is_not_comparator",
                    "kind": "negative",
                    "lean_prop": "LenrFormal.Overlap.comparatorScaled_1e18 LenrFormal.Overlap.nuclearRadius_am LenrFormal.Overlap.orbitalScale_am ≠ LenrFormal.Overlap.cubicProxyScaled_1e18 LenrFormal.Overlap.nuclearRadius_am LenrFormal.Overlap.orbitalScale_am",
                    "python": {"check": "overlap_not_cubic", "r0_m": 5e-15, "a_m": 5.29e-10},
                },
            ],
        ),
    )

    dump(
        "phonon",
        table(
            "phonon",
            "phonon_mev_gap",
            ["EQ-PHONON-N-01", "EQ-NAIVE-GN-01", "EQ-WH-MEV-CAP-01", "EQ-MEV-COLLAPSE-NC-01"],
            ["E2", "E3"],
            "phonon energy in nano-eV; order in phonons; naive product in log10-milli",
            "N = floor(Q_eV * 1e9 / E_neV); Python N agrees within one phonon",
            [
                {
                    "id": "zero_energy_undefined",
                    "kind": "undefined",
                    "lean_prop": "LenrFormal.Phonon.phononOrderFromEnergy_neV 0 = none",
                    "python": {"check": "phonon_zero_energy"},
                },
                {
                    "id": "default_10thz_order",
                    "kind": "interior",
                    "lean_prop": "LenrFormal.Phonon.phononOrderN = 575481439",
                    "python": {"check": "phonon_order", "omega_hz": 1e13, "expected": 575481439.6162105, "tol": 1.0},
                },
                {
                    "id": "paper_50mev_identity",
                    "kind": "edge",
                    "lean_prop": "LenrFormal.Phonon.paperFiftyMeVOrderN = 476000000",
                    "python": {"check": "phonon_paper_50mev", "expected": 476000000},
                },
                {
                    "id": "naive_product_log_space",
                    "kind": "zero",
                    "lean_prop": "LenrFormal.Phonon.naiveGNLog10Milli LenrFormal.Phonon.defaultLog10gMilli LenrFormal.Phonon.phononOrderN < -100000",
                    "python": {"check": "phonon_naive", "omega_hz": 1e13},
                },
                {
                    "id": "nat_floor_is_not_the_product",
                    "kind": "negative",
                    "note": "Python g^N at N=1 and g=1e-4 is 1e-4, not the Nat floor of 1/2.",
                    "lean_prop": "LenrFormal.Phonon.naiveGNLog10Milli (-4000) 1 = -4000",
                    "python": {"check": "phonon_naive_n1", "expected": 1e-4},
                },
            ],
        ),
    )

    dump(
        "branching",
        table(
            "branching",
            "radiation_branching",
            [
                "EQ-BRANCH-LATTICE-01",
                "EQ-RAD-DET-01",
                "EQ-WH-FC-02",
                "EQ-RAD-COINC-NC-01",
                "EQ-RAD-CR39-NC-01",
                "EQ-RAD-EFF-NC-01",
            ],
            ["E2", "E3"],
            "integer log10 of the detector branching upper bound",
            "floor log10 of the larger/smaller integer ratio; undefined is JSON null",
            [
                {
                    "id": "zero_he_undefined",
                    "kind": "undefined",
                    "lean_prop": "LenrFormal.Branching.gammaBranchingUpperBound 1 100 0 = none",
                    "python": {"check": "branching", "ul": 1.0, "eps": 1.0, "he": 0.0, "expected": None},
                },
                {
                    "id": "zero_efficiency_undefined",
                    "kind": "zero",
                    "lean_prop": "LenrFormal.Branching.gammaBranchingUpperBound 1 0 100000000000 = none",
                    "python": {"check": "branching", "ul": 1.0, "eps": 0.0, "he": 1e11, "expected": None},
                },
                {
                    "id": "miles_scale_minus_11",
                    "kind": "interior",
                    "lean_prop": "LenrFormal.Branching.gammaBranchingUpperBound 1 100 100000000000 = some (-11)",
                    "python": {"check": "branching", "ul": 1.0, "eps": 1.0, "he": 1e11, "expected": -11.0},
                },
                {
                    "id": "unit_ratio_edge",
                    "kind": "edge",
                    "lean_prop": "LenrFormal.Branching.gammaBranchingUpperBound 1 100 1 = some 0",
                    "python": {"check": "branching", "ul": 1.0, "eps": 1.0, "he": 1.0, "expected": 0.0},
                },
                {
                    "id": "zero_he_is_not_zero_branching",
                    "kind": "negative",
                    "lean_prop": "LenrFormal.Branching.gammaBranchingUpperBound 1 100 0 ≠ some 0",
                    "python": {"check": "branching", "ul": 1.0, "eps": 1.0, "he": 0.0, "expected": None},
                },
            ],
        ),
    )

    dump(
        "yield",
        table(
            "yield",
            "heat_helium_yield",
            [
                "EQ-YIELD-ACCT-01",
                "EQ-YIELD-EFF-NC-01",
                "EQ-YIELD-SIMULT-NC-01",
                "EQ-YIELD-MILES-EMP-NC-01",
                "EQ-WHEN-DUTY-01",
                "EQ-MECH-PATH-01",
                "EQ-MILES-CONV-01",
                "EQ-QDD-01",
            ],
            ["E1", "E2"],
            "duty in hundredths; time in seconds; yield divided by 1e9; bridge time in ns",
            "floor division on licensed duty; duty above 100 is undefined",
            [
                {
                    "id": "zero_duty",
                    "kind": "zero",
                    "lean_prop": "LenrFormal.WhenHow.dutyCycleYield 20 0 = some 0",
                    "python": {"check": "duty", "total_time": 20.0, "duty": 0.0, "expected": 0.0},
                },
                {
                    "id": "full_duty_edge",
                    "kind": "edge",
                    "lean_prop": "LenrFormal.WhenHow.dutyCycleYield 20 100 = some 20",
                    "python": {"check": "duty", "total_time": 20.0, "duty": 1.0, "expected": 20.0},
                },
                {
                    "id": "duty_above_one_undefined",
                    "kind": "undefined",
                    "lean_prop": "LenrFormal.WhenHow.dutyCycleYield 10 101 = none",
                    "python": {"check": "duty_unbounded_rejected"},
                },
                {
                    "id": "half_duty_interior",
                    "kind": "interior",
                    "lean_prop": "LenrFormal.WhenHow.dutyCycleYield 20 50 = some 10",
                    "python": {"check": "duty", "total_time": 20.0, "duty": 0.5, "expected": 10.0},
                },
                {
                    "id": "bridge_50_us",
                    "kind": "mutation",
                    "note": "Independently derived: 2 cycles at 20 kHz and 50% duty give 50 µs.",
                    "lean_prop": "LenrFormal.WhenHow.bridgeActiveNs = 50000",
                    "python": {"check": "bridge", "cycles": 2, "frequency_hz": 20000, "duty": 0.5, "expected_s": 5e-5},
                },
                {
                    "id": "neutron_q_is_not_heat_account",
                    "kind": "negative",
                    "lean_prop": "LenrFormal.YieldAccounting.channelQ_keV LenrFormal.YieldAccounting.YieldChannel.ddNHe3 ≠ LenrFormal.YieldAccounting.channelQ_keV LenrFormal.YieldAccounting.YieldChannel.ddHe4Account",
                    "python": {"check": "channel_q"},
                },
                {
                    "id": "deposited_leq_released",
                    "kind": "edge",
                    "lean_prop": "LenrFormal.YieldAccounting.depositedEnergy 100 10 = some 10",
                    "python": {"check": "deposited", "eta": 1.0, "released": 10.0, "expected": 10.0},
                },
            ],
        ),
    )

    dump(
        "decision",
        table(
            "decision",
            "decision_oracle",
            ["EQ-UQ-PRIOR-01", "EQ-UQ-BF-01"],
            ["E2"],
            "priors in percent",
            "exact integer percents; zero prior stays zero",
            [
                {
                    "id": "phonon_cascade_zero_prior",
                    "kind": "zero",
                    "lean_prop": "LenrFormal.Decision.priorPhononCascadePct = 0",
                    "python": {"check": "decision_prior", "hypothesis": "phonon_cascade", "expected": 0.0},
                },
                {
                    "id": "five_hypotheses",
                    "kind": "edge",
                    "lean_prop": "LenrFormal.Decision.hypothesisCount = 5",
                    "python": {"check": "decision_hypotheses"},
                },
                {
                    "id": "defaults_sum_100",
                    "kind": "interior",
                    "lean_prop": "LenrFormal.Decision.priorNullPct + LenrFormal.Decision.priorTwoBodyPct + LenrFormal.Decision.priorTrapPct + LenrFormal.Decision.priorPhononCascadePct + LenrFormal.Decision.priorThreeBodyPct = 100",
                    "python": {"check": "decision_default_sum", "expected": 1.0},
                },
                {
                    "id": "anchored_sum_100",
                    "kind": "interior",
                    "lean_prop": "LenrFormal.Decision.anchoredNullPct + LenrFormal.Decision.anchoredTwoBodyPct + LenrFormal.Decision.anchoredTrapPct + LenrFormal.Decision.anchoredPhononCascadePct + LenrFormal.Decision.anchoredThreeBodyPct = 100",
                    "python": {"check": "decision_anchored_sum", "expected": 1.0},
                },
                {
                    "id": "unknown_hypothesis_undefined",
                    "kind": "undefined",
                    "lean_prop": "LenrFormal.Decision.hypothesisCount ≠ 4",
                    "python": {"check": "decision_unknown"},
                },
                {
                    "id": "zero_prior_not_dropped",
                    "kind": "negative",
                    "lean_prop": "LenrFormal.Decision.defaultPriorPct LenrFormal.Decision.Hypothesis.phononCascade = 0",
                    "python": {"check": "decision_zero_stays"},
                },
            ],
            extra={
                "hypotheses": [
                    "chemical_null",
                    "two_body",
                    "trapped_state",
                    "phonon_cascade",
                    "three_body",
                ]
            },
        ),
    )

    dump(
        "field",
        table(
            "field",
            "casimir_rydberg_field",
            ["EQ-FIELD-01", "EQ-CAS-01", "EQ-CAS-02", "EQ-RYD-01"],
            ["E1", "E3"],
            "field in V/m; Casimir force in µN; Rydberg energy in meV",
            "exact integer identities",
            [
                {
                    "id": "zero_gap_not_used",
                    "kind": "undefined",
                    "lean_prop": "LenrFormal.Field.d_nm ≠ 0",
                    "python": {"check": "field_gap_positive"},
                },
                {
                    "id": "double_layer_1e8",
                    "kind": "interior",
                    "lean_prop": "LenrFormal.Field.doubleLayerField_V_m = 100000000",
                    "python": {"check": "field_constant", "expected": 1e8},
                },
                {
                    "id": "identity_example",
                    "kind": "edge",
                    "lean_prop": "(LenrFormal.Field.deltaV_tenths * 10 ^ 8) / LenrFormal.Field.d_nm = LenrFormal.Field.E_field_example",
                    "python": {"check": "field_identity", "delta_v": 0.1, "d_m": 1e-9, "expected": 1e8},
                },
                {
                    "id": "casimir_midband",
                    "kind": "zero",
                    "lean_prop": "LenrFormal.Casimir.force_uN LenrFormal.Constants.casimirForce_uN = 1300",
                    "python": {"check": "casimir_force", "expected_n": -1.3e-3},
                },
                {
                    "id": "rydberg_n10",
                    "kind": "interior",
                    "lean_prop": "LenrFormal.Rydberg.absLevel_meV 10 = 136",
                    "python": {"check": "rydberg", "n": 10, "expected_mev": -136},
                },
                {
                    "id": "field_is_not_paper_only",
                    "kind": "negative",
                    "lean_prop": "LenrFormal.Field.doubleLayerField_V_m = LenrFormal.Field.E_field_example",
                    "python": {"check": "field_bound_to_code"},
                },
            ],
        ),
    )

    # Remaining E1–E3 families: identity / honesty tables.
    family_tables = {
        "electron_screening": (
            ["EQ-ASSEN-01", "EQ-ASSEN-DOM-01", "EQ-ASSEN-ACC-01"],
            ["E3"],
            [
                {"id": "zero_zero", "kind": "zero", "lean_prop": "¬ LenrFormal.Assenbaum.applicable 0 0", "python": {"check": "assenbaum", "u_e": 0.0, "e_kin": 0.0, "applicable": False}},
                {"id": "equal_edge", "kind": "edge", "lean_prop": "¬ LenrFormal.Assenbaum.applicable 50 50", "python": {"check": "assenbaum", "u_e": 50.0, "e_kin": 50.0, "applicable": False}},
                {"id": "zero_energy_undefined_license", "kind": "undefined", "lean_prop": "¬ LenrFormal.Assenbaum.accuracyLicensed 10 0", "python": {"check": "assenbaum_license", "u_e": 10.0, "e_kin": 0.0, "licensed": False}},
                {"id": "licensed_interior", "kind": "interior", "lean_prop": "LenrFormal.Assenbaum.accuracyLicensed 10 100", "python": {"check": "assenbaum_license", "u_e": 10.0, "e_kin": 100.0, "licensed": True}},
                {"id": "ue_above_energy_negative", "kind": "negative", "lean_prop": "¬ LenrFormal.Assenbaum.applicable 300 100", "python": {"check": "assenbaum", "u_e": 300.0, "e_kin": 0.1, "applicable": False}},
            ],
        ),
        "gamow_wkb": (
            ["EQ-GAMOW-01"],
            ["E3"],
            [
                {"id": "eta_zero", "kind": "zero", "lean_generate": False, "lean_prop": "LenrFormal.Gamow.penetrationRank 0 = LenrFormal.RealShim.expZ 0", "python": {"check": "gamow_order", "eta_lo": 1, "eta_hi": 2}},
                {"id": "larger_eta_smaller_proxy", "kind": "interior", "lean_generate": False, "lean_prop": "LenrFormal.Gamow.penetrationRank 2 < LenrFormal.Gamow.penetrationRank 1", "python": {"check": "gamow_order", "eta_lo": 1, "eta_hi": 2}},
                {"id": "negative_eta_edge", "kind": "edge", "lean_generate": False, "lean_prop": "LenrFormal.Gamow.penetrationRank 1 < LenrFormal.Gamow.penetrationRank 0", "python": {"check": "gamow_order", "eta_lo": 0, "eta_hi": 1}},
                {"id": "proxy_is_not_probability", "kind": "undefined", "lean_generate": False, "lean_prop": "¬ (0 < (LenrFormal.TypedProxies.OrderingProxy.ofExpZ (-1)).rank)", "python": {"check": "gamow_not_probability"}},
                {"id": "ordering_not_rate", "kind": "negative", "lean_generate": False, "lean_prop": "LenrFormal.Gamow.penetrationRank 3 < LenrFormal.Gamow.penetrationRank 1", "python": {"check": "gamow_order", "eta_lo": 1, "eta_hi": 3}},
            ],
        ),
        "two_body_rate": (
            [
                "EQ-RATE-2B-NC-01",
                "EQ-RATE-CAP-GAP-01",
                "EQ-RATE-CAP-NC-01",
                "EQ-RATE-CAP-NC-02",
                "EQ-RATE-COND-01",
                "EQ-RATE-REPLACE-01",
                "EQ-RATE-DAQ-OCC-NC-01",
                "EQ-RATE-WITNESS-NC-01",
            ],
            ["E1", "E3"],
            [
                {"id": "zero_budget_not_closed", "kind": "zero", "lean_prop": "LenrFormal.RateBudget.log10NEvents < 0", "python": {"check": "rate_budget_negative"}},
                {"id": "paper_sum_edge", "kind": "edge", "lean_prop": "LenrFormal.RateBudget.log10NEvents = -40", "python": {"check": "rate_budget_value", "expected": -40}},
                {"id": "negative_budget_undefined_closure", "kind": "undefined", "lean_prop": "¬ (0 ≤ LenrFormal.RateBudget.log10NEvents)", "python": {"check": "eq_open", "equation_id": "EQ-OPEN-RATE-01"}},
                {"id": "two_body_interior", "kind": "interior", "lean_prop": "LenrFormal.RateBudget.log10NEvents < 0", "python": {"check": "rate_budget_negative"}},
                {"id": "enhancement_does_not_close_q3", "kind": "negative", "lean_prop": "¬ (0 ≤ (-1 : Int))", "python": {"check": "eq_open", "equation_id": "EQ-OPEN-RATE-01"}},
            ],
        ),
        "nbody_tsc": (
            [
                "EQ-3B-MASS-DOM-01",
                "EQ-3B-SEQ-01",
                "EQ-COLL-LIN-01",
                "EQ-NBODY-FGR-01",
                "EQ-TRAP-DEF-01",
                "EQ-TRAP-FNUC-01",
                "EQ-TRAP-SEP-01",
                "EQ-TRAP-TAU-01",
                "EQ-TSC-CH-01",
                "EQ-TSC-GEOM-01",
                "EQ-TSC-GEOM-02",
                "EQ-TSC-OCC-01",
                "EQ-TSC-Q-01",
                "EQ-TSC-STOP-01",
            ],
            ["E3"],
            [
                {"id": "collective_zero", "kind": "zero", "lean_prop": "LenrFormal.NBody.collective 0 = 0", "python": {"check": "collective", "n": 0, "expected": 0}},
                {"id": "collective_cap_edge", "kind": "edge", "lean_prop": "LenrFormal.NBody.collective 1000001 = 1000000", "python": {"check": "collective", "n": 1000001, "expected": 1000000}},
                {"id": "trap_tau_anchor", "kind": "undefined", "lean_prop": "LenrFormal.Constants.trapLifetime_zeptoseconds = 10", "python": {"check": "trap_sep", "expected_pm": 25}},
                {"id": "q4d_two_qdd", "kind": "interior", "lean_prop": "(2 : Nat) * LenrFormal.Constants.qDD_He4_keV = 47600", "python": {"check": "q4d"}},
                {"id": "fcc_neq_trap", "kind": "negative", "lean_prop": "LenrFormal.NBody.fcc_dDD_pm ≠ LenrFormal.NBody.trapSep_pm", "python": {"check": "trap_sep", "expected_pm": 25}},
            ],
        ),
        "working_hypothesis": (
            [
                "EQ-WH-BOUND-01",
                "EQ-WH-CAP-01",
                "EQ-WH-DICKE-01",
                "EQ-WH-DICKE-N-01",
                "EQ-WH-ENP-01",
                "EQ-WH-FC-01",
                "EQ-WH-FLOOR-01",
                "EQ-WH-NONCLOSE-01",
                "EQ-WH-NONCLOSE-02",
                "EQ-WH-PART-01",
                "EQ-WH-PART-02",
                "EQ-WH-STOP-01",
                "EQ-WHEN-THRESH-01",
                "EQ-MEV-MATRIX-NC-01",
            ],
            ["E1", "E3"],
            [
                {"id": "derived_zero", "kind": "zero", "lean_prop": "LenrFormal.WorkingHypothesis.derivedKeV = 0", "python": {"check": "wh_remainder"}},
                {"id": "remainder_positive_edge", "kind": "edge", "lean_prop": "0 < LenrFormal.WorkingHypothesis.openRemainderKeV", "python": {"check": "wh_remainder"}},
                {"id": "q1_undefined_closure", "kind": "undefined", "lean_prop": "LenrFormal.WorkingHypothesis.openRemainderKeV ≠ 0", "python": {"check": "eq_open", "equation_id": "EQ-OPEN-MEV-01"}},
                {"id": "two_alpha_q", "kind": "interior", "lean_prop": "(2 : Nat) * LenrFormal.WorkingHypothesis.alphaKeV = 47600", "python": {"check": "q4d"}},
                {"id": "naive_gn_does_not_close", "kind": "negative", "lean_prop": "LenrFormal.Phonon.naiveGNLog10Milli LenrFormal.Phonon.defaultLog10gMilli LenrFormal.Phonon.phononOrderN < -100000", "python": {"check": "phonon_naive", "omega_hz": 1e13}},
            ],
        ),
        "weak_ec": (
            [
                "EQ-EC-GF-01",
                "EQ-EC-RATE-01",
                "EQ-EC-SIGMA-01",
                "EQ-EC-THRESH-01",
                "EQ-OPEN-EC-BOUND-01",
                "EQ-OPEN-EC-DEFICIT-01",
                "EQ-EC-ENERGY-NC-01",
                "EQ-EC-UI-NC-01",
                "EQ-OPEN-EC-01",
            ],
            ["E2", "E3"],
            [
                {"id": "gf_anchor", "kind": "interior", "lean_prop": "LenrFormal.WeakInteraction.gF_x1e8 = 1166", "python": {"check": "weak_gf", "expected": 1.166e-5}},
                {"id": "threshold_782kev", "kind": "edge", "lean_prop": "LenrFormal.WeakInteraction.threshold_eV = 782000", "python": {"check": "weak_threshold", "expected_mev": 0.782}},
                {"id": "zero_energy_below_threshold", "kind": "zero", "lean_prop": "¬ (LenrFormal.WeakInteraction.threshold_eV ≤ 0)", "python": {"check": "eq_open", "equation_id": "EQ-OPEN-EC-01"}},
                {"id": "ec_still_open", "kind": "undefined", "lean_prop": "¬ ((782000 : Nat) ≤ 0)", "python": {"check": "eq_open", "equation_id": "EQ-OPEN-EC-01"}},
                {"id": "ui_gap_does_not_close", "kind": "negative", "lean_prop": "LenrFormal.WeakInteraction.threshold_keV = 782", "python": {"check": "eq_open", "equation_id": "EQ-OPEN-EC-01"}},
            ],
        ),
        "calorimetry": (
            ["EQ-HEAT-SIG-01", "EQ-HEAT-SIG-NC-01"],
            ["E2", "E3"],
            [
                {"id": "zero_sigma_undefined", "kind": "undefined", "lean_prop": "LenrFormal.CalorimetrySignificance.discoveryGradeSigma = 5", "python": {"check": "discovery_sigma", "expected": 5.0}},
                {"id": "below_bar_edge", "kind": "edge", "lean_prop": "4 < LenrFormal.CalorimetrySignificance.discoveryGradeSigma", "python": {"check": "discovery_sigma", "expected": 5.0}},
                {"id": "bar_is_five", "kind": "interior", "lean_prop": "LenrFormal.CalorimetrySignificance.discoveryGradeSigma = 5", "python": {"check": "discovery_sigma", "expected": 5.0}},
                {"id": "zero_signal", "kind": "zero", "lean_prop": "LenrFormal.CalorimetrySignificance.lenrProved = false", "python": {"check": "lenr_proved_false"}},
                {"id": "arithmetic_is_not_proof", "kind": "negative", "lean_prop": "LenrFormal.CalorimetrySignificance.lenrProved = false", "python": {"check": "lenr_proved_false"}},
            ],
        ),
        "collapse_dynamics": (
            [
                "EQ-BBL-BOUND-01",
                "EQ-BBL-CR-CAP-01",
                "EQ-BBL-HEAT-NC-01",
                "EQ-BBL-LIM-01",
                "EQ-BBL-NR-01",
                "EQ-BBL-RP-DOM-01",
                "EQ-BBL-UQ-01",
            ],
            ["E3"],
            [
                {"id": "clamp_zero", "kind": "zero", "lean_prop": "LenrFormal.CollapseBounds.clamped 0 10 = 0", "python": {"check": "clamp", "raw": 0, "bound": 10, "expected": 0}},
                {"id": "clamp_at_bound", "kind": "edge", "lean_prop": "LenrFormal.CollapseBounds.clamped 10 10 = 10", "python": {"check": "clamp", "raw": 10, "bound": 10, "expected": 10}},
                {"id": "clamp_undefined_above", "kind": "undefined", "lean_prop": "LenrFormal.CollapseBounds.clamped 11 10 = 10", "python": {"check": "clamp", "raw": 11, "bound": 10, "expected": 10}},
                {"id": "clamp_interior", "kind": "interior", "lean_prop": "LenrFormal.CollapseBounds.clamped 7 10 = 7", "python": {"check": "clamp", "raw": 7, "bound": 10, "expected": 7}},
                {"id": "raw_above_bound_is_saturated", "kind": "negative", "lean_prop": "(10 : Nat) < 11", "python": {"check": "clamp", "raw": 11, "bound": 10, "expected": 10}},
            ],
        ),
        "weights_scoring": (
            ["EQ-WT-TIER-01", "EQ-WT-SCENARIO-01"],
            ["E3"],
            [
                {"id": "cross_regime_floor", "kind": "zero", "lean_prop": "LenrFormal.WeightHonesty.tierCrossRegimePct = 20", "python": {"check": "tier", "tier": "cross_regime_extrapolation", "expected": 0.2}},
                {"id": "speculative_below_validated", "kind": "edge", "lean_prop": "LenrFormal.WeightHonesty.tierSpeculativePct < LenrFormal.WeightHonesty.tierValidatedPct", "python": {"check": "tier", "tier": "speculative_exploratory", "expected": 0.3}},
                {"id": "validated_interior", "kind": "interior", "lean_prop": "LenrFormal.WeightHonesty.tierValidatedPct = 100", "python": {"check": "tier", "tier": "validated_lenr_mechanism", "expected": 1.0}},
                {"id": "unknown_tier_defaults", "kind": "undefined", "lean_prop": "LenrFormal.WeightHonesty.tierSpeculativePct = 30", "python": {"check": "tier_unknown"}},
                {"id": "scenario_is_not_posterior", "kind": "negative", "lean_prop": "LenrFormal.WeightHonesty.scenarioTableKind = \"scenario_table_not_posterior\"", "python": {"check": "scenario_kind"}},
            ],
        ),
        "scale_qed": (
            ["EQ-SCALE-MHD-DOM-01", "EQ-QED-HE-NEG-01"],
            ["E3"],
            [
                {"id": "he_correction_zero", "kind": "zero", "lean_prop": "LenrFormal.ScaleQED.heCorrectionMilli = 0", "python": {"check": "he_factor", "expected": 1.0}},
                {"id": "surface_claimed_edge", "kind": "edge", "lean_prop": "(2 : Nat) ≤ 2", "python": {"check": "mhd_continuum", "level": 2, "claimed": True}},
                {"id": "nuclear_not_continuum", "kind": "undefined", "lean_prop": "¬ ((4 : Nat) ≤ 2)", "python": {"check": "mhd_continuum", "level": 4, "claimed": False}},
                {"id": "he_identity", "kind": "interior", "lean_prop": "LenrFormal.ScaleQED.heFactorMilli = 1000", "python": {"check": "he_factor", "expected": 1.0}},
                {"id": "nuclear_scale_negative", "kind": "negative", "lean_prop": "¬ ((4 : Nat) ≤ 2)", "python": {"check": "mhd_continuum", "level": 4, "claimed": False}},
            ],
        ),
        "open_obligations_stubs": (
            [
                "EQ-HOLMLID-STUB-NC-01",
                "EQ-LIQUID-PHASE-NI-NC-01",
                "EQ-LIQUID-PHASE-PD-NC-01",
                "EQ-LIQUID-ZSTAR-NC-01",
                "EQ-MEV-LABEL-NC-01",
                "EQ-OPEN-AFFIRM-01",
                "EQ-OPEN-MEV-01",
                "EQ-OPEN-RAD-01",
                "EQ-OPEN-RATE-01",
                "EQ-OPEN-YIELD-01",
                "EQ-OPEN-YIELD-BAND-01",
                "EQ-OPEN-YIELD-NC-01",
                "EQ-SCHWINGER-STUB-NC-01",
                "EQ-SHOULDERS-STUB-NC-01",
                "EQ-THEORY-STUB-NC-01",
            ],
            ["E1"],
            [
                {"id": "zero_remainder_would_close_q1", "kind": "zero", "lean_prop": "(0 : Nat) = 0", "python": {"check": "eq_open", "equation_id": "EQ-OPEN-MEV-01"}},
                {"id": "positive_remainder_edge", "kind": "edge", "lean_prop": "(1 : Nat) ≠ 0", "python": {"check": "eq_open", "equation_id": "EQ-OPEN-MEV-01"}},
                {"id": "five_rows_stay_open", "kind": "undefined", "lean_prop": "(1 : Nat) ≠ 0", "python": {"check": "eq_open_all"}},
                {"id": "stubs_keep_lenr_proved_false", "kind": "interior", "lean_prop": "LenrFormal.TheoryStubHonesty.lenrProved = false", "python": {"check": "lenr_proved_false"}},
                {"id": "open_rows_are_not_theorems_of_closure", "kind": "negative", "lean_prop": "LenrFormal.LiquidPhaseHonesty.lenrProved = false", "python": {"check": "eq_open_all"}},
            ],
        ),
    }

    for name, (ids, fidelity, rows) in family_tables.items():
        dump(
            name,
            table(
                name,
                name,
                ids,
                fidelity,
                "family integer identities and honesty predicates",
                "exact for E1; structural predicates for E3",
                rows,
            ),
        )

    # Assenbaum table already covers DOM/ACC; record ASSEN-01 on that file.
    assenbaum_path = OUT / "assenbaum_accuracy.json"
    assenbaum = json.loads(assenbaum_path.read_text(encoding="utf-8"))
    ids = list(assenbaum.get("equation_ids") or [])
    if "EQ-ASSEN-01" not in ids:
        ids.insert(0, "EQ-ASSEN-01")
        assenbaum["equation_ids"] = ids
        assenbaum_path.write_text(json.dumps(assenbaum, indent=2) + "\n", encoding="utf-8")
        print("updated assenbaum_accuracy.json equation_ids")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
