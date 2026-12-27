"""Selected branch, table candidate, and heat scenario stay separate."""

from __future__ import annotations

import pytest

from app.physics_engine.reaction_identity_records import (
    build_reaction_identity_records,
    inject_table_candidate,
    lookup_exploratory_table,
    product_identity_matches,
)
from app.physics_engine.unified_lenr_model.reaction_identity import (
    reaction_identity_for_request,
)


def _pd_d(loading: float = 0.9):
    identity = reaction_identity_for_request(
        host_material="palladium", reactant="deuterium", loading_ratio=loading
    )
    table = lookup_exploratory_table("palladium", "deuterium")
    rate_block = {
        "rate": {
            "rate_status": identity.rate_status,
            "rate_per_m3_s": 1.0e-20,
            "reaction": identity.as_dict(),
        }
    }
    return build_reaction_identity_records(
        identity=identity,
        rate_block=rate_block,
        transmutation_validation=table,
        loading_ratio=loading,
        rate_basis="collapse_peak",
    )


def test_pd_d_selected_branch_is_neutron_channel() -> None:
    records = _pd_d()
    selected = records["selected_rate_branch"]
    assert selected["reaction_id"] == "D(d,n)He3"
    assert selected["q_value_mev"] == pytest.approx(3.269)
    symbols = {(row["symbol"], row["A"]) for row in selected["products"]}
    assert symbols == {("He", 3), ("n", 1)}
    assert "n" in selected["emitted_particles"]


def test_pd_d_helium4_row_is_only_a_table_candidate() -> None:
    records = _pd_d()
    table = records["exploratory_table_candidate"]
    primary = table["primary"]
    products = {(row["symbol"], row["A"]) for row in primary["products"]}
    assert products == {("He", 4)}
    assert primary["energy_mev"] == pytest.approx(23.847)
    assert table["implies_reactant_inventory"] is False
    assert table["feeds_production_rate_is_not_this_rate"] is True
    assert records["candidate_substitution"]["product_identity_matches"] is False
    assert records["candidate_substitution"]["heat_substitution_allowed"] is False
    assert "refuse" in records["candidate_substitution"]["reason"]
    assert "He-3 + n" in records["candidate_substitution"]["reason"]
    assert "n-1" not in records["candidate_substitution"]["reason"]
    heat = records["hypothetical_heat_scenario"]
    assert heat["selected_branch_q_mev"] == pytest.approx(3.269)
    assert heat["q_mev"] == pytest.approx(23.8)
    assert heat["is_selected_branch_verdict"] is False
    assert heat["peak_rate_needs_time_model"] is True


def test_loading_zero_may_list_candidate_without_inventory() -> None:
    records = _pd_d(loading=0.0)
    assert records["exploratory_table_candidate"]["primary"] is not None
    assert records["exploratory_table_candidate"]["implies_reactant_inventory"] is False
    assert records["selected_rate_branch"]["pair_density_m3"] == pytest.approx(0.0)


def test_ni_h_unsupported_rate_is_not_a_measured_limit() -> None:
    identity = reaction_identity_for_request(
        host_material="nickel", reactant="hydrogen", loading_ratio=0.85
    )
    table = lookup_exploratory_table("nickel", "hydrogen")
    records = build_reaction_identity_records(
        identity=identity,
        rate_block={
            "rate": {
                "rate_status": "unsupported_channel",
                "rate_per_m3_s": 0.0,
                "provenance": {"rate_value_status": "unsupported"},
            }
        },
        transmutation_validation=table,
        loading_ratio=0.85,
    )
    selected = records["selected_rate_branch"]
    assert selected["reaction_id"] == "p(p,e+nu)d"
    assert selected["rate_status"] == "unsupported_channel"
    assert selected["rate_per_m3_s"] is None
    primary = records["exploratory_table_candidate"]["primary"]
    products = {(row["symbol"], row["A"]) for row in primary["products"]}
    assert products == {("Cu", 59)}
    assert records["candidate_substitution"]["heat_substitution_allowed"] is False


def test_injecting_a_different_candidate_changes_only_the_candidate_view() -> None:
    records = _pd_d()
    injected = inject_table_candidate(
        records,
        {
            "reactants": [{"symbol": "D", "A": 2}, {"symbol": "D", "A": 2}],
            "products": [{"symbol": "T", "A": 3}, {"symbol": "H", "A": 1}],
            "energy_mev": 4.033,
            "feeds_production_rate": True,
        },
    )
    assert injected["selected_rate_branch"] == records["selected_rate_branch"]
    assert injected["hypothetical_heat_scenario"] == records["hypothetical_heat_scenario"]
    assert injected["exploratory_table_candidate"]["primary"]["energy_mev"] == pytest.approx(
        4.033
    )
    assert injected["candidate_substitution"]["product_identity_matches"] is False
    assert injected["candidate_substitution"]["fit_substitution_allowed"] is False
    assert "Product identity differs" in injected["candidate_substitution"]["reason"]


def test_matching_products_still_do_not_substitute_table_q() -> None:
    assert product_identity_matches(
        [{"symbol": "He", "A": 3}, {"symbol": "n", "A": 1}],
        [{"symbol": "n", "A": 1}, {"symbol": "He", "A": 3}],
    )
    records = _pd_d()
    injected = inject_table_candidate(
        records,
        {
            "products": [{"symbol": "He", "A": 3}, {"symbol": "n", "A": 1}],
            "energy_mev": 3.269,
        },
    )
    assert injected["candidate_substitution"]["product_identity_matches"] is True
    assert injected["candidate_substitution"]["heat_substitution_allowed"] is False
    assert injected["hypothetical_heat_scenario"]["q_mev"] == pytest.approx(23.8)
