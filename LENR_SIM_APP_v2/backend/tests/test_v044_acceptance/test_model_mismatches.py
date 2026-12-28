"""The seven model-to-Lean mismatches recorded in the v0.4.4-beta baseline."""
from __future__ import annotations

import json

import pytest

from app.physics_engine.bubble_lattice_interaction import BubbleParameters
from app.physics_engine.constants import NUCLEAR_RADIUS_M
from app.physics_engine.decision_oracle import HYPOTHESES
from app.physics_engine.proton_phase_model import ProtonPhaseModel
from tests.test_physics.test_paper_units_channels_r2 import independent_normalized_1s_overlap
from tests.test_v044_acceptance.support import CONTRACT, REPO_ROOT, known_gap

pytestmark = pytest.mark.physics

LEAN = REPO_ROOT / "formalization" / "lean" / "LenrFormal"
IR = REPO_ROOT / "formalization" / "ir"
OWNER = "p3-lean-fidelity"


def _lean(module: str) -> str:
    return (LEAN / f"{module}.lean").read_text(encoding="utf-8")


def _ir(equation_id: str) -> str:
    return (IR / "equations" / f"{equation_id}.yaml").read_text(encoding="utf-8")


def _table(model: str) -> dict:
    path = IR / "boundary" / f"{model}.json"
    assert path.is_file(), f"no shared equivalence table for {model}"
    return json.loads(path.read_text(encoding="utf-8"))


@known_gap("composition", OWNER)
def test_composition_ir_and_lean_match_selection() -> None:
    assert "max_{i in g}(f_i * c_i)" not in _ir("EQ-COMP-01")
    assert "confidence" in _lean("Composition").lower()
    _table("composition")


@known_gap("overlap", OWNER)
def test_overlap_uses_normalized_comparator_at_shared_radius() -> None:
    radius = CONTRACT["model_choices"]["overlap_radius_m"]
    assert radius == NUCLEAR_RADIUS_M
    model = ProtonPhaseModel()
    unscreened = model.calculate_overlap_probability(0.0, 300.0)
    expected = independent_normalized_1s_overlap(r0_m=radius, a_m=10.0 * model.A0)
    assert unscreened == pytest.approx(expected, rel=1e-3, abs=0)
    assert "e^{-2r_0/a}" not in _ir("EQ-OVERLAP-01")


@known_gap("phonon", OWNER)
def test_phonon_order_is_not_a_fixed_energy_step() -> None:
    source = _lean("Phonon")
    assert "q_eV * 20" not in source
    assert "naiveHalfPowFloor (n : Nat) : Nat := 1 / (2 ^ n)" not in source
    _table("phonon")


@known_gap("branching", OWNER)
def test_branching_bound_represents_undefined_and_small_values() -> None:
    assert "if he4PerSec = 0 then 0 else" not in _lean("Branching")
    _table("branching")


@known_gap("yield", OWNER)
def test_duty_cycle_yield_is_bounded_and_unrounded() -> None:
    assert "totalTime * dutyHundredths / 100" not in _lean("WhenHow")
    _table("yield")


@known_gap("decision", OWNER)
def test_decision_priors_cover_every_hypothesis() -> None:
    table = _table("decision")
    assert set(table.get("hypotheses") or []) == set(HYPOTHESES)


@known_gap("field", OWNER)
def test_field_constant_is_bound_to_code() -> None:
    assert BubbleParameters().double_layer_field == 1e8
    source = _ir("EQ-FIELD-01")
    assert "paper_only: true" not in source
    assert "bubble_lattice_interaction.py" in source
