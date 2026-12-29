"""Unit-checked IR model specifications and the D8 overlap comparator."""
from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

import pytest
from scipy.special import gammainc

from app.physics_engine.constants import NUCLEAR_RADIUS_M
from app.physics_engine.proton_phase_model import (
    ProtonPhaseModel,
    cubic_overlap_proxy,
    hydrogenic_1s_overlap,
)
from app.physics_engine.theory_group_selection import SELECTION_RULE

pytestmark = pytest.mark.unit

REPO_ROOT = Path(__file__).resolve().parents[4]


def test_model_specs_and_declared_gaps_pass() -> None:
    result = subprocess.run(
        [sys.executable, str(REPO_ROOT / "formalization" / "scripts" / "check_model_specs.py")],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def _load_ir(path: Path) -> dict:
    scripts = REPO_ROOT / "formalization" / "scripts"
    if str(scripts) not in sys.path:
        sys.path.insert(0, str(scripts))
    from ir_yaml import load_ir_yaml

    data = load_ir_yaml(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def test_python_symbols_name_the_implementing_call() -> None:
    overlap = _load_ir(REPO_ROOT / "formalization" / "ir" / "equations" / "EQ-OVERLAP-01.yaml")
    symbols = {
        (item["path"], item["symbol"])
        for item in overlap["model_spec"]["python_code_symbols"]
    }
    assert (
        "LENR_SIM_APP_v2/backend/app/physics_engine/proton_phase_model.py",
        "calculate_overlap_probability",
    ) in symbols
    gamow = _load_ir(REPO_ROOT / "formalization" / "ir" / "equations" / "EQ-GAMOW-01.yaml")
    gamow_symbols = {item["symbol"] for item in gamow["model_spec"]["python_code_symbols"]}
    assert "_bare_gamow_factor" in gamow_symbols
    assert "_suppressed_fortran_stdout" not in gamow_symbols


def test_casimir_force_unit_follows_from_inputs() -> None:
    scripts = REPO_ROOT / "formalization" / "scripts"
    sys.path.insert(0, str(scripts))
    from si_units import evaluate_expression, parse_unit

    derived = evaluate_expression(
        "hbar * c * A / d^4",
        {"hbar": "J*s", "c": "m/s", "A": "m^2", "d": "m"},
    )
    assert derived == parse_unit("N")


def test_composition_selection_rule_is_the_d8_score() -> None:
    assert SELECTION_RULE == "max(enhancement_factor * max(confidence, 1e-6))"


def test_overlap_comparator_matches_normalized_1s_at_five_fm() -> None:
    model = ProtonPhaseModel()
    orbital = 10.0 * model.A0
    expected = float(gammainc(3, 2.0 * NUCLEAR_RADIUS_M / orbital))
    probability = model.calculate_overlap_probability(0.0, 300.0)
    assert NUCLEAR_RADIUS_M == 5.0e-15
    assert probability == pytest.approx(expected, rel=1e-6)
    assert probability == pytest.approx(1.12584e-15, rel=1e-3)
    assert model.last_overlap_comparator["radius_m"] == NUCLEAR_RADIUS_M
    assert model.last_overlap_screening["applied_to_comparator"] is False


def test_overlap_screening_scenario_stays_separate() -> None:
    model = ProtonPhaseModel()
    unscreened = model.calculate_overlap_probability(0.0, 320.0)
    screened = model.calculate_overlap_probability(10.0, 320.0)
    assert screened == pytest.approx(unscreened, rel=1e-12)
    assert model.last_overlap_screening["factor_applied"] > 1.0
    assert model.last_overlap_comparator["screening_scenario"] > unscreened


def test_cubic_proxy_is_not_the_comparator() -> None:
    model = ProtonPhaseModel()
    orbital = 10.0 * model.A0
    comparator = hydrogenic_1s_overlap(NUCLEAR_RADIUS_M, orbital)
    proxy = cubic_overlap_proxy(NUCLEAR_RADIUS_M, orbital)
    assert comparator / proxy == pytest.approx(4.0 / 3.0, rel=1e-3)
    assert model.calculate_overlap_probability(0.0, 300.0) == pytest.approx(comparator, rel=1e-9)


def test_zero_radius_overlap_is_zero() -> None:
    assert hydrogenic_1s_overlap(0.0, 5.29e-10) == 0.0
    assert cubic_overlap_proxy(0.0, 5.29e-10) == 0.0


def test_overlap_series_matches_closed_form_near_the_switch() -> None:
    a = 5.29e-10
    r0 = 1.0e-3 * a * 0.5
    closed = 1.0 - math.exp(-2.0 * (r0 / a)) * (1.0 + 2.0 * (r0 / a) + 2.0 * (r0 / a) ** 2)
    assert hydrogenic_1s_overlap(r0, a) == pytest.approx(closed, rel=1e-9)
