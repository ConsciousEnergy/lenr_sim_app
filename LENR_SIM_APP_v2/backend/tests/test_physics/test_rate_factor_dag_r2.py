"""Review 02 R2-08 / F12 — rate-factor DAG honesty fixtures.

MATH-R2-08: endpoint products of §2.8 component ranges ≈ 10^2.5–10^5.5,
not identical to the adopted 10^3–10^5 scenario policy band.

Executable checks:
- shared-latent grouped composition prevents silent double-counting
- sensitivity floor/cap disclosed as scenario policy (not physics bound)
- claim-bearing totals never exceed MAX_ENHANCEMENT_FACTOR
- honesty locks: lenr_proved false; EQ-OPEN stay open; no RH/theta
"""

from __future__ import annotations

import math

import pytest

from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR
from app.physics_engine.rate_factor_dag import (
    HONESTY_LOCKS,
    PAPER_FACTOR_LOG10_RANGES,
    SCENARIO_POLICY_CAP,
    SCENARIO_POLICY_FLOOR,
    apply_scenario_policy,
    compose_rate_factors,
    dag_governed_product,
    factor_dag_summary_for_open_questions,
    monte_carlo_policy_hit_fraction,
    naive_product,
    paper_endpoint_products,
    scenario_policy_metadata,
)

pytestmark = [pytest.mark.physics, pytest.mark.unit]

REL_TOL = 1.0e-9


def test_endpoint_products_match_review_r2_08_arithmetic() -> None:
    """Component-range corners ≈ 316 … 3.16e5; ≠ adopted 1e3–1e5 band."""
    endpoints = paper_endpoint_products()
    assert endpoints["log10_lo"] == pytest.approx(2.5)
    assert endpoints["log10_hi"] == pytest.approx(5.5)
    assert endpoints["linear_lo"] == pytest.approx(10.0**2.5, rel=REL_TOL)
    assert endpoints["linear_hi"] == pytest.approx(10.0**5.5, rel=REL_TOL)
    assert endpoints["linear_lo"] == pytest.approx(316.22776601683796, rel=1e-9)
    assert endpoints["linear_hi"] == pytest.approx(316227.7660168379, rel=1e-9)
    assert endpoints["endpoint_equals_adopted_band"] is False
    assert endpoints["adopted_scenario_floor"] == SCENARIO_POLICY_FLOOR
    assert endpoints["adopted_scenario_cap"] == SCENARIO_POLICY_CAP


def test_scenario_policy_is_not_physics_bound() -> None:
    meta = scenario_policy_metadata()
    assert meta["kind"] == "scenario_policy"
    assert meta["is_physics_bound"] is False
    assert meta["is_confidence_interval"] is False
    assert meta["floor"] == pytest.approx(1e3)
    assert meta["cap"] == pytest.approx(MAX_ENHANCEMENT_FACTOR)
    assert meta["cap"] == pytest.approx(1e5)
    assert "R2-08" in meta["review_ids"]


def test_shared_latent_dag_prevents_double_counting() -> None:
    """Screening+field share interface_field; coherence+phonon share lattice."""
    factors = {
        "screening": 100.0,
        "field": 10.0,
        "coherence": 100.0,
        "phonon": 3.0,
    }
    naive = naive_product(factors)
    dag_raw, groups = dag_governed_product(factors)

    # Naive four-factor product double-counts shared causes.
    assert naive == pytest.approx(100.0 * 10.0 * 100.0 * 3.0)

    # DAG: max(screening, field) * max(coherence, phonon) = 100 * 100.
    assert dag_raw == pytest.approx(100.0 * 100.0)
    assert dag_raw < naive

    by_group = {row["group"]: row for row in groups}
    assert by_group["electronic_interface"]["selected"] == "screening"
    assert "field" in by_group["electronic_interface"]["excluded_overlap"]
    assert by_group["lattice_collective"]["selected"] == "coherence"
    assert "phonon" in by_group["lattice_collective"]["excluded_overlap"]


def test_compose_caps_without_floor_inflation() -> None:
    # Low product stays low — floor is band bookkeeping, not a rate lifter.
    low = compose_rate_factors(
        {"screening": 2.0, "field": 1.0, "coherence": 2.0, "phonon": 1.0}
    )
    # DAG raw = max(2,1)*max(2,1) = 4; claim total must not invent 1e3.
    assert low.dag_product_raw == pytest.approx(4.0)
    assert low.below_floor is True
    assert low.hit_floor is False
    assert low.dag_product_policy == pytest.approx(4.0)
    assert low.provenance["floor_applied_to_claim_total"] is False

    # Huge product → cap at 1e5; never above governance ceiling.
    high = compose_rate_factors(
        {
            "screening": 1e6,
            "field": 1e4,
            "coherence": 1e6,
            "phonon": 1e3,
        }
    )
    assert high.dag_product_raw == pytest.approx(1e6 * 1e6)
    assert high.above_cap is True
    assert high.hit_cap is True
    assert high.dag_product_policy == pytest.approx(SCENARIO_POLICY_CAP)
    assert high.dag_product_policy <= MAX_ENHANCEMENT_FACTOR
    assert high.provenance["inflates_claims"] is False
    assert high.provenance["claim_bearing_total"] == "dag_product_policy"
    assert high.provenance["naive_product_role"] == (
        "pedagogy_and_endpoint_disclosure_only"
    )


def test_apply_scenario_policy_discloses_band_membership() -> None:
    # Default: cap only — do not lift below-floor values.
    below = apply_scenario_policy(10.0)
    assert below["below_floor"] is True
    assert below["hit_floor"] is False
    assert below["value_policy"] == pytest.approx(10.0)

    above = apply_scenario_policy(1e9)
    assert above["above_cap"] is True
    assert above["hit_cap"] is True
    assert above["value_policy"] == pytest.approx(1e5)

    # Explicit floor apply is opt-in for sensitivity-band filters only.
    floored = apply_scenario_policy(10.0, apply_floor=True)
    assert floored["hit_floor"] is True
    assert floored["value_policy"] == pytest.approx(SCENARIO_POLICY_FLOOR)


def test_monte_carlo_reports_cap_hit_fraction_as_policy() -> None:
    report = monte_carlo_policy_hit_fraction(n_samples=500, seed=7, joint=True)
    assert report["n_samples"] == 500
    assert report["joint_sampling"] is True
    assert 0.0 <= report["fraction_hit_floor"] <= 1.0
    assert 0.0 <= report["fraction_hit_cap"] <= 1.0
    assert report["policy"]["is_physics_bound"] is False
    assert "not independent evidence" in report["note"]


def test_open_questions_summary_block() -> None:
    block = factor_dag_summary_for_open_questions()
    assert block["schema"] == "rate-factor-dag-v1"
    assert block["composition_rule"] == "shared_latent_grouped_max_product"
    assert "controlled_inputs" in block["dag_layers"]
    assert "interface_field" in block["shared_latents"]
    assert set(PAPER_FACTOR_LOG10_RANGES) == {
        "screening",
        "field",
        "coherence",
        "phonon",
    }


def test_honesty_locks_unchanged() -> None:
    assert HONESTY_LOCKS["lenr_proved"] is False
    assert HONESTY_LOCKS["eq_open_stay_open"] is True
    assert HONESTY_LOCKS["rh_theta_scoring"] is False
    assert HONESTY_LOCKS["closes_eq_open"] is False
    assert HONESTY_LOCKS["sensitivity_band_is_physics_bound"] is False
    assert HONESTY_LOCKS["sensitivity_band_kind"] == "scenario_policy"


def test_paper_factor_range_keys_stable() -> None:
    assert list(PAPER_FACTOR_LOG10_RANGES) == [
        "screening",
        "field",
        "coherence",
        "phonon",
    ]
    # Spot-check finite positive endpoints for every factor.
    for lo, hi in PAPER_FACTOR_LOG10_RANGES.values():
        assert math.isfinite(lo) and math.isfinite(hi)
        assert hi >= lo
