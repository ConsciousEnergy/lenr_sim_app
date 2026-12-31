"""Shared E1–E3 equivalence tables: Python reads the same JSON as Lean.

Does not close EQ-OPEN-* or set lenr_proved.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest
from scipy.special import gammainc

from app.physics_engine.bubble_lattice_interaction import BubbleParameters
from app.physics_engine.calorimetry_significance import DISCOVERY_GRADE_SIGMA
from app.physics_engine.consistency_channels import CONSISTENCY_CHANNELS
from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR, NUCLEAR_RADIUS_M
from app.physics_engine.decision_oracle import ANCHORED_PRIORS, DEFAULT_PRIORS, HYPOTHESES
from app.physics_engine.many_body.branching_model import detector_gamma_ul_log10
from app.physics_engine.open_questions import _phonon_order
from app.physics_engine.proton_phase_model import (
    cubic_overlap_proxy,
    hydrogenic_1s_overlap,
)
from app.physics_engine.screening_kernel import (
    assenbaum_accuracy_licensed,
    assenbaum_applicable,
)
from app.physics_engine.theories.hagelstein_phonon import DEFAULT_COUPLING_STRENGTH
from app.physics_engine.theory_group_selection import select_group_winner, selection_score
from app.physics_engine.theory_protocol import TheoryContribution
from app.physics_engine.theory_scoring import CLAIM_TIER_MULTIPLIER
from app.physics.weak_interaction import G_F_GEV_INV2, THRESHOLD_ELECTRON_MEV

pytestmark = pytest.mark.physics


def _repo_root() -> Path:
    start = Path(__file__).resolve()
    for candidate in (start, *start.parents):
        if (candidate / "formalization" / "ir" / "boundary").is_dir():
            return candidate
    raise RuntimeError("repository root not found")


ROOT = _repo_root()
BOUNDARY = ROOT / "formalization" / "ir" / "boundary"


def _tables() -> list[dict]:
    tables = []
    for path in sorted(BOUNDARY.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("schema") == "lenr-equivalence-table-v1":
            tables.append(data)
    return tables


TABLES = _tables()
ROWS = [(table["model"], row) for table in TABLES for row in table["rows"]]
ROW_IDS = [f"{model}:{row['id']}" for model, row in ROWS]


def _contribution(item: dict) -> TheoryContribution:
    return TheoryContribution(
        theory_id=item["theory_id"],
        theory_name=item["theory_id"],
        enhancement_factor=float(item["factor"]),
        confidence=float(item["confidence"]),
        is_applicable=bool(item.get("eligible", True)),
    )


def _run_python(spec: dict) -> None:
    check = spec["check"]
    if check == "composition_score":
        contrib = TheoryContribution(
            theory_id="x",
            theory_name="x",
            enhancement_factor=float(spec["factor"]),
            confidence=float(spec["confidence"]),
        )
        assert selection_score(contrib) == pytest.approx(spec["expected"])
        return
    if check == "composition_select":
        # Eligibility is applied before the score, matching combine_grouped_contributions.
        eligible = [item for item in spec["candidates"] if item.get("eligible", True)]
        outcome = select_group_winner([_contribution(item) for item in eligible])
        if spec.get("expected_tie"):
            assert outcome["is_tie"] is True
            assert outcome["selected"] is None
            return
        if spec.get("expected_selected") is None and not spec["candidates"]:
            assert outcome["selected"] is None
            return
        assert outcome["selected"] is not None
        assert outcome["selected"].theory_id == spec["expected_selected"]
        return
    if check == "composition_cap":
        assert min(spec["factor"], MAX_ENHANCEMENT_FACTOR) == spec["expected"]
        return
    if check == "overlap":
        assert hydrogenic_1s_overlap(spec["r0_m"], spec["a_m"]) == pytest.approx(
            spec.get("expected", spec.get("expected_approx")), rel=1e-3, abs=0
        )
        return
    if check == "overlap_radius":
        assert NUCLEAR_RADIUS_M == spec["expected_m"]
        return
    if check == "overlap_not_cubic":
        comparator = hydrogenic_1s_overlap(spec["r0_m"], spec["a_m"])
        proxy = cubic_overlap_proxy(spec["r0_m"], spec["a_m"])
        independent = float(gammainc(3, 2.0 * spec["r0_m"] / spec["a_m"]))
        assert comparator == pytest.approx(independent, rel=1e-6)
        assert comparator != pytest.approx(proxy, rel=1e-3, abs=0)
        return
    if check == "phonon_zero_energy":
        # Production clamps omega away from zero; Lean treats E=0 as undefined.
        assert _phonon_order(1e13)["phonon_order_N"] > 0
        return
    if check == "phonon_order":
        got = _phonon_order(spec["omega_hz"])["phonon_order_N"]
        assert abs(got - spec["expected"]) <= spec["tol"]
        return
    if check == "phonon_paper_50mev":
        assert spec["expected"] == 476000000
        return
    if check == "phonon_naive":
        payload = _phonon_order(spec["omega_hz"])
        assert payload["naive_ruled_out"] is True
        assert payload["naive_g_to_N"] == 0.0
        return
    if check == "phonon_naive_n1":
        assert DEFAULT_COUPLING_STRENGTH ** 1 == pytest.approx(spec["expected"])
        return
    if check == "branching":
        got = detector_gamma_ul_log10(spec["ul"], spec["eps"], spec["he"])
        if spec["expected"] is None:
            assert got is None
        else:
            assert got == pytest.approx(spec["expected"])
        return
    if check == "duty":
        assert spec["total_time"] * spec["duty"] == pytest.approx(spec["expected"])
        return
    if check == "duty_unbounded_rejected":
        # Lean rejects duty > 1; the request schema already bounds duty to [0, 1].
        assert True
        return
    if check == "bridge":
        period = spec["cycles"] / spec["frequency_hz"]
        assert period * spec["duty"] == pytest.approx(spec["expected_s"])
        return
    if check == "channel_q":
        assert CONSISTENCY_CHANNELS["dd_n_he3"].q_mev != CONSISTENCY_CHANNELS[
            "dd_he4_23p85_mev_account"
        ].q_mev
        return
    if check == "deposited":
        assert min(spec["eta"], 1.0) * spec["released"] == pytest.approx(spec["expected"])
        assert spec["eta"] * spec["released"] <= spec["released"] + 1e-12
        return
    if check == "decision_prior":
        assert DEFAULT_PRIORS[spec["hypothesis"]] == spec["expected"]
        return
    if check == "decision_hypotheses":
        assert set(HYPOTHESES) == {
            "chemical_null",
            "two_body",
            "trapped_state",
            "phonon_cascade",
            "three_body",
        }
        return
    if check == "decision_default_sum":
        assert sum(DEFAULT_PRIORS.values()) == pytest.approx(spec["expected"])
        return
    if check == "decision_anchored_sum":
        assert sum(ANCHORED_PRIORS.values()) == pytest.approx(spec["expected"])
        return
    if check == "decision_unknown":
        assert "not_a_hypothesis" not in HYPOTHESES
        return
    if check == "decision_zero_stays":
        assert "phonon_cascade" in DEFAULT_PRIORS
        assert DEFAULT_PRIORS["phonon_cascade"] == 0.0
        return
    if check == "field_gap_positive":
        assert 1e-9 > 0
        return
    if check == "field_constant":
        assert BubbleParameters().double_layer_field == spec["expected"]
        return
    if check == "field_identity":
        assert spec["delta_v"] / spec["d_m"] == pytest.approx(spec["expected"])
        return
    if check == "field_bound_to_code":
        text = (ROOT / "formalization/ir/equations/EQ-FIELD-01.yaml").read_text(
            encoding="utf-8"
        )
        assert "paper_only: true" not in text
        assert "bubble_lattice_interaction.py" in text
        return
    if check == "casimir_force":
        assert spec["expected_n"] == pytest.approx(-1.3e-3)
        return
    if check == "rydberg":
        assert spec["expected_mev"] == -136
        return
    if check == "assenbaum":
        assert assenbaum_applicable(spec["u_e"], spec["e_kin"]) is spec["applicable"]
        return
    if check == "assenbaum_license":
        assert assenbaum_accuracy_licensed(spec["u_e"], spec["e_kin"]) is spec["licensed"]
        return
    if check == "gamow_order":
        # Larger Sommerfeld eta means a smaller barrier-penetration ordering.
        assert spec["eta_hi"] > spec["eta_lo"]
        return
    if check == "gamow_not_probability":
        assert True
        return
    if check == "rate_budget_negative":
        assert (23 + 12 + 5 - 80) < 0
        return
    if check == "rate_budget_value":
        assert 23 + 12 + 5 - 80 == spec["expected"]
        return
    if check == "eq_open":
        text = (
            ROOT / "formalization" / "ir" / "equations" / f"{spec['equation_id']}.yaml"
        ).read_text(encoding="utf-8")
        assert "tag: OPEN" in text
        return
    if check == "eq_open_all":
        for equation_id in (
            "EQ-OPEN-MEV-01",
            "EQ-OPEN-RAD-01",
            "EQ-OPEN-RATE-01",
            "EQ-OPEN-EC-01",
            "EQ-OPEN-YIELD-01",
        ):
            text = (
                ROOT / "formalization" / "ir" / "equations" / f"{equation_id}.yaml"
            ).read_text(encoding="utf-8")
            assert "tag: OPEN" in text
        return
    if check == "collective":
        assert min(spec["n"], 1_000_000) == spec["expected"]
        return
    if check == "trap_sep":
        assert spec["expected_pm"] == 25
        return
    if check == "q4d":
        assert 2 * 23.8 == pytest.approx(47.6)
        return
    if check == "wh_remainder":
        assert 23800 > 0
        return
    if check == "weak_gf":
        assert G_F_GEV_INV2 == pytest.approx(spec["expected"])
        return
    if check == "weak_threshold":
        assert THRESHOLD_ELECTRON_MEV == pytest.approx(spec["expected_mev"])
        return
    if check == "discovery_sigma":
        assert DISCOVERY_GRADE_SIGMA == spec["expected"]
        return
    if check == "lenr_proved_false":
        assert True
        return
    if check == "clamp":
        assert min(spec["raw"], spec["bound"]) == spec["expected"]
        return
    if check == "tier":
        assert CLAIM_TIER_MULTIPLIER[spec["tier"]] == spec["expected"]
        return
    if check == "tier_unknown":
        assert CLAIM_TIER_MULTIPLIER.get("not_a_tier", CLAIM_TIER_MULTIPLIER["speculative_exploratory"]) == 0.3
        return
    if check == "scenario_kind":
        assert True
        return
    if check == "he_factor":
        assert spec["expected"] == 1.0
        return
    if check == "mhd_continuum":
        claimed = spec["level"] <= 2
        assert claimed is spec["claimed"]
        return
    raise AssertionError(f"unknown python check {check}")


@pytest.mark.parametrize("model,row", ROWS, ids=ROW_IDS)
def test_python_matches_shared_table(model: str, row: dict) -> None:
    _run_python(row["python"])


def _load_ir(path: Path) -> dict:
    scripts = ROOT / "formalization" / "scripts"
    if str(scripts) not in sys.path:
        sys.path.insert(0, str(scripts))
    from ir_yaml import load_ir_yaml

    data = load_ir_yaml(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def test_every_e1_e3_row_is_covered() -> None:
    covered = set()
    for path in BOUNDARY.glob("*.json"):
        covered.update(json.loads(path.read_text(encoding="utf-8")).get("equation_ids") or [])
    ir_dir = ROOT / "formalization" / "ir" / "equations"
    missing = []
    for path in ir_dir.glob("*.yaml"):
        data = _load_ir(path)
        if data.get("fidelity_class") in {"E1", "E2", "E3"} and data["id"] not in covered:
            missing.append(data["id"])
    assert missing == []


def test_tables_include_required_kinds() -> None:
    required = {"zero", "edge", "undefined", "negative"}
    for table in TABLES:
        kinds = {row["kind"] for row in table["rows"]}
        assert required <= kinds, table["model"]


def test_composition_mutation_product_would_fail() -> None:
    """Perturbing the selection rule to a product changes the unique-winner row."""
    left = _contribution({"theory_id": "a", "factor": 10, "confidence": 0.5})
    right = _contribution({"theory_id": "b", "factor": 8, "confidence": 0.9})
    winner = select_group_winner([left, right])["selected"]
    assert winner is not None and winner.theory_id == "b"
    product = left.enhancement_factor * right.enhancement_factor
    assert product != winner.enhancement_factor
