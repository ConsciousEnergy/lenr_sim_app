"""Computational comparison table: grouped engines, visible disagreement, withhold."""
from __future__ import annotations

import pytest

from app.physics_engine.computational_comparison import (
    build_computational_comparison_table,
    clear_comparison_table_cache,
)
from app.physics_engine.computational_comparison_conditions import COMPARISON_CONDITIONS
from app.physics_engine.computational_comparison_withhold import apply_solver_switch_withhold
from app.physics_engine.solver_switch_stability import assess_solver_switch
from app.physics_engine.theory_pipeline import THEORY_COMPOSITION_GROUPS

pytestmark = pytest.mark.physics


@pytest.fixture(scope="module")
def table():
    clear_comparison_table_cache()
    return build_computational_comparison_table()


def _condition(table, condition_id: str):
    return next(block for block in table["conditions"] if block["condition"]["id"] == condition_id)


def test_table_is_model_comparison_and_holds_honesty_locks(table) -> None:
    assert table["schema"] == "computational-comparison-table-v1"
    assert table["kind"] == "model_comparison"
    assert table["is_posterior"] is False
    assert table["changes_claim_tiers"] is False
    assert table["lenr_proved"] is False
    assert table["eq_open_stay_open"] is True
    assert table["ranking"] is None
    assert table["one_theory_module_is_not_the_result"] is True
    assert table["combined_enhancement_is_not_the_result"] is True
    assert "/api/unified/compare" in table["excluded_inputs"]
    assert "/api/fitting" in table["excluded_inputs"]
    assert [block["condition"]["id"] for block in table["conditions"]] == [
        item["id"] for item in COMPARISON_CONDITIONS
    ]
    for open_id in (
        "EQ-OPEN-MEV-01",
        "EQ-OPEN-RAD-01",
        "EQ-OPEN-RATE-01",
        "EQ-OPEN-EC-01",
        "EQ-OPEN-YIELD-01",
    ):
        assert open_id in table["open_tests"]


def test_copper_control_is_unsupported_and_not_palladium(table) -> None:
    copper = _condition(table, "copper_control")
    assert copper["host_support"]["supported"] is False
    assert copper["eligible_for_ranking"] is False
    assert copper["hydro"] is None
    assert copper["rates"] is None
    row = copper["rows"][0]
    assert row["comparison_withheld"] is True
    assert row["usable_for_comparison"] is False
    assert row["ranked"] is False
    assert row["substitute_pd"] is False
    assert row["withheld_reason"] == "unsupported_host"


def test_dependent_theory_modules_are_grouped_and_null_stays_visible(table) -> None:
    ambient = _condition(table, "pd_d_ambient")
    groups = {item["group"]: item for item in ambient["pipeline"]["groups"]}
    assert groups["coherence"]["counts_once"] is True
    coherence_ids = {member["theory_id"] for member in groups["coherence"]["members"]}
    assert "kim_bec" in coherence_ids
    assert "coherent_qed" in coherence_ids
    assert THEORY_COMPOSITION_GROUPS["kim_bec"] == "coherence"
    assert ambient["pipeline"]["null_recombination"]["theory_id"] == "null_recombination"
    assert ambient["pipeline"]["combined_enhancement_is_not_the_result"] is True
    assert ambient["pipeline"]["cap_ties_shown_as_ties"] is True
    assert ambient["assessment"]["ranking"] is None
    assert ambient["assessment"]["counts_once"] is True
    assert ambient["eligible_for_ranking"] is False


def test_unstable_solver_switch_withholds_usable_hydro_comparison(table) -> None:
    ambient = _condition(table, "pd_d_ambient")
    stability = ambient["solver_switch_stability"]
    assert stability["branch_stable"] is False
    assert stability["unqualified_comparison_allowed"] is False
    hydro_rows = [
        row for row in ambient["rows"] if row.get("depends_on_solver_branch")
    ]
    assert hydro_rows
    for row in hydro_rows:
        assert row["comparison_withheld"] is True
        assert row["usable_for_comparison"] is False
        assert row["scored"] is False
        assert row["ranked"] is False
        assert row["usable_value"] is None
        assert row["agreement_status"] == "withheld"
        assert row["result"]
    rp_km = next(row for row in hydro_rows if row["observable"] == "resolved_min_radius")
    assert rp_km["result"]["rayleigh_plesset_m"] != rp_km["result"]["keller_miksis_m"]
    assert ambient["hydro"]["dynamics_comparison"]["comparison_withheld"] is True


def test_withhold_helper_does_not_score_a_withheld_value() -> None:
    stability = assess_solver_switch(sampled_mach=0.219, refined_mach=97.7)
    row = apply_solver_switch_withhold(
        {
            "depends_on_solver_branch": True,
            "result": {"mach": 97.7},
            "agreement_status": "disagree",
        },
        stability,
    )
    assert row["usable_for_comparison"] is False
    assert row["ranked"] is False
    assert row["scored"] is False
    assert row["usable_value"] is None
    assert row["result"]["mach"] == 97.7


def test_ni_h_rate_stays_unsupported_and_unloaded_is_exact_zero(table) -> None:
    nickel = _condition(table, "ni_h")
    unloaded = _condition(table, "unloaded_control")
    assert nickel["rates"]["thermal_sigmav"]["rate_status"] == "unsupported_channel"
    assert nickel["rates"]["thermal_sigmav"]["rate_per_m3_s"] is None
    assert unloaded["rates"]["thermal_sigmav"]["rate_value_status"] == "exact_zero"


def test_known_disagreements_and_open_paper_rows_stay_visible(table) -> None:
    ambient = _condition(table, "pd_d_ambient")
    screening = next(
        row for row in ambient["rows"] if row["observable"] == "screening_physical_status"
    )
    assert screening["result"]["physical_status"] == "omitted_not_licensed"
    assert ambient["rates"]["thermal_sigmav"]["s_factor_extrapolated"] is True
    langevin = table["paper_benchmarks"]["langevin"]
    eqpet = table["paper_benchmarks"]["eqpet"]
    assert langevin["matched"] < langevin["rows"]
    assert eqpet["matched"] < eqpet["rows"]
    assert langevin["tuned_to_paper"] is False
    assert table["consistency"]["predicted_yield"] is False
    assert table["consistency"]["output_kind"] == "conditional_requirement"
    watts = ambient["pipeline"]["watt_components"]
    kinds = {item["watt_kind"] for item in watts}
    assert "null_control" in kinds
    assert ambient["pipeline"]["watt_kinds_are_not_one_quantity"] is True
    assert ambient["frequency_null"]["agreement_status"] == "null_coupling"


def test_stable_ni_h_branch_keeps_hydro_disagreement_usable(table) -> None:
    nickel = _condition(table, "ni_h")
    stability = nickel["solver_switch_stability"]
    assert stability["branch_stable"] is True
    assert stability["unqualified_comparison_allowed"] is True
    hydro_rows = [row for row in nickel["rows"] if row.get("depends_on_solver_branch")]
    assert hydro_rows
    for row in hydro_rows:
        assert row["comparison_withheld"] is False
        assert row["usable_for_comparison"] is True
        assert row["ranked"] is False
    rp_km = next(row for row in hydro_rows if row["observable"] == "resolved_min_radius")
    assert rp_km["agreement_status"] == "disagree"
