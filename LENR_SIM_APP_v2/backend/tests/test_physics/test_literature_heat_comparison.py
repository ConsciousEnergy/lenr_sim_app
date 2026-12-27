"""Literature heat comparison catalog: Miles two scales, Kasagi pairs, McKubre seed."""

from __future__ import annotations

from app.data.literature_heat_comparison import (
    BOARD_SCHEMA,
    COMPARISON_IDS,
    associate_run_literature_heat,
    associated_families,
    comparison_catalog,
    family_for_literature_id,
    literature_heat_comparison_board,
)


def test_catalog_covers_miles_kasagi_mckubre_rows() -> None:
    rows = {row["literature_id"]: row for row in comparison_catalog()}
    assert list(rows) == list(COMPARISON_IDS)
    board = literature_heat_comparison_board()
    assert board["schema"] == BOARD_SCHEMA
    assert board["n_rows"] == 5
    assert board["lenr_proved"] is False
    assert board["closes_eq_open"] is False
    assert board["claim_tier_raised"] is False
    assert board["engine_fitted_to_literature_watts"] is False
    assert all(status == "OPEN" for status in board["eq_open_status"].values())
    honesty = board["honesty"]
    assert "Two entries from one study meet the catalog filter" in honesty
    assert "Point-specific uncertainty and replication are unconfirmed" in honesty
    assert "discovery-grade" not in honesty


def test_miles_shows_seed_and_literature_peak_as_two_scales() -> None:
    miles = {row["literature_id"]: row for row in comparison_catalog()}["miles-1993"]
    assert miles["miles_two_scales"] is True
    assert miles["definition_scale_w"] == 1.0
    assert miles["seed_scale_w"] == 1.0
    assert miles["literature_peak_w"] == 0.52
    assert miles["literature_q_w"] == 0.52
    assert miles["q_source"] == "literature_peak_excess_power_W"
    assert miles["q_is_seed_scale"] is False
    assert miles["moe_provenance"] == "literature_reported_instrument_precision"
    assert miles["pairing_status"] == "unverified"
    assert miles["moe_sigma_q_pairing_verified"] is False
    assert miles["sigma_q_w"] == 0.02
    assert miles["discovery_grade_eligible"] is False
    assert miles["discovery_grade_calorimetry_pair"] is False
    assert miles["miles_band_mev_per_he"] == "24±4"


def test_kasagi_rows_are_the_only_discovery_grade_calorimetry_pairs() -> None:
    board = literature_heat_comparison_board()
    rows = {row["literature_id"]: row for row in board["rows"]}
    nicu = rows["kasagi-nicu-radiant-2026"]
    nickel = rows["kasagi-ni-radiant-2026"]
    assert nicu["literature_q_w"] == 1.1
    assert nicu["sigma_q_w"] == 0.08
    assert nickel["literature_q_w"] == 0.9
    assert nickel["sigma_q_w"] == 0.08
    for row in (nicu, nickel):
        assert row["moe_provenance"] == "literature_reported"
        assert row["pairing_status"] == "verified"
        assert row["moe_sigma_q_pairing_verified"] is True
        assert row["discovery_grade_calorimetry_pair"] is True
        assert row["discovery_grade_eligible"] is True
        assert row["q_is_seed_scale"] is False
        assert row["lenr_proved"] is False
        assert row["closes_eq_open"] is False
    assert board["kasagi_discovery_grade_pair_ids"] == [
        "kasagi-nicu-radiant-2026",
        "kasagi-ni-radiant-2026",
    ]
    assert board["n_discovery_grade_calorimetry_pairs"] == 2
    others = [
        row
        for row in board["rows"]
        if row["literature_id"] not in board["kasagi_discovery_grade_pair_ids"]
    ]
    assert all(row["discovery_grade_calorimetry_pair"] is False for row in others)
    assert all(row["discovery_grade_eligible"] is False for row in others)


def test_mckubre_keeps_seed_watts_and_does_not_invent_sigma_q() -> None:
    rows = {row["literature_id"]: row for row in comparison_catalog()}
    p13 = rows["mckubre-sri-p13-p14-1992"]
    high = rows["mckubre-high-loading-1998"]
    assert p13["seed_scale_w"] == 15.0
    assert high["seed_scale_w"] == 25.0
    for row in (p13, high):
        assert row["q_is_seed_scale"] is True
        assert row["sigma_q_w"] is None
        assert row["pairing_status"] == "sigma_q_absent"
        assert row["moe_provenance"] == "literature_reported_instrument_floor"
        assert row["s_heat"] is None
        assert row["discovery_grade_eligible"] is False
        assert row["discovery_grade_calorimetry_pair"] is False


def test_association_prefers_literature_id_and_maps_pd_d_and_radiant() -> None:
    assert family_for_literature_id("miles-1993") == "miles"
    assert associated_families(literature_id="kasagi-ni-radiant-2026") == ["kasagi"]
    assert associated_families(literature_id="fleischmann-pons-1989") == []
    assert associated_families(
        host_material="palladium", reactant="deuterium"
    ) == ["miles", "mckubre"]
    assert associated_families(
        host_material="nickel", reactant="hydrogen", radiant=True
    ) == ["kasagi"]
    assert associated_families(host_material="nickel", reactant="hydrogen") == []


def test_run_stamp_keeps_model_watts_and_unbridged_null_honesty() -> None:
    stamp = associate_run_literature_heat(
        literature_id="miles-1993",
        host_material="palladium",
        reactant="deuterium",
        simulated_watts=0.0,
        bridged=False,
    )
    assert stamp["associated"] is True
    assert stamp["families"] == ["miles"]
    assert stamp["simulated_watts"] == 0.0
    assert stamp["simulated_watts_are_model_output"] is True
    assert stamp["model_q_ne_literature_q"] is True
    assert stamp["unified_null_not_literature_residual"] is True
    assert stamp["unified_null_on_literature_positive_cells"] is True
    assert stamp["engine_fitted_to_literature_watts"] is False
    assert stamp["lenr_proved"] is False
    assert stamp["closes_eq_open"] is False
    miles = stamp["rows"][0]
    assert miles["literature_peak_w"] == 0.52
    assert miles["definition_scale_w"] == 1.0
    unrelated = associate_run_literature_heat(
        literature_id="berlinguette-arpa-e-2019",
        host_material="palladium",
        reactant="deuterium",
        simulated_watts=1e-18,
        bridged=False,
    )
    assert unrelated["associated"] is False
    assert unrelated["rows"] == []
