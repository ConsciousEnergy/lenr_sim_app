"""Review 03 P0-01: one pure rate evaluator, model IDs and DAG factor rejection."""

import math
from dataclasses import replace

import pytest

from app.physics_engine.unified_lenr_model.config import ReactantProperties, SimulationConfig
from app.physics_engine.unified_lenr_model.cross_sections import (
    calculate_reaction_rate,
    calculate_tunneling_probability,
)
from app.physics_engine.unified_lenr_model.rate_evaluator import (
    COMPOSED_ENHANCEMENT,
    SCENARIO_CLASS_BARE,
    SCENARIO_CLASS_ENHANCED,
    SCREENING_CONSTANT_SHIFT,
    DuplicatedFactorError,
    RateFactor,
    RateInputError,
    bare_reference_point,
    build_rate_point,
    evaluate_point,
    evaluate_rate,
)
from app.physics_engine.unified_lenr_model.reaction_rate_engine import compute_reaction_rate


def _cfg(temperature: float = 380.0, loading: float = 0.9) -> SimulationConfig:
    return SimulationConfig(temperature=temperature, loading_ratio=loading)


def _log10(result) -> float:
    return result.provenance["log10_rate_per_m3_s"]


def test_bare_reference_is_zero_shift_and_unity_multiplier() -> None:
    cfg = _cfg()
    bare = bare_reference_point(cfg)
    assert bare.model.factors == () and bare.model.screening == "none"
    assert bare.model.scenario_class == SCENARIO_CLASS_BARE
    enhanced = build_rate_point(cfg, enhancement=1.0)
    shifted_model = replace(bare.model, screening=SCREENING_CONSTANT_SHIFT)
    bare_log = _log10(evaluate_point(cfg, bare))
    assert _log10(evaluate_point(cfg, enhanced)) == bare_log
    assert _log10(evaluate_rate(cfg, shifted_model, {"screening_shift_ev": 0.0})) == bare_log
    assert len({bare.model.model_id, enhanced.model.model_id, shifted_model.model_id}) == 3


def test_point_keeps_log_rate_where_the_diagnostic_path_rounded_to_zero() -> None:
    """380 K, D/Pd 0.9, f = 40.3: the clamped diagnostic route returned 0 with no log."""
    cfg = _cfg()
    diagnostic = compute_reaction_rate(cfg, calculate_tunneling_probability(cfg, 40.3))
    assert diagnostic.rate_per_m3_s == 0.0
    point = evaluate_point(cfg, build_rate_point(cfg, enhancement=40.3))
    bare = evaluate_point(cfg, bare_reference_point(cfg))
    assert point.rate_per_m3_s == 0.0
    assert point.provenance["rate_value_status"] == "underflow"
    assert _log10(point) == pytest.approx(_log10(bare) + math.log10(40.3), abs=1e-9)
    assert point.model["scenario_class"] == SCENARIO_CLASS_ENHANCED


@pytest.mark.parametrize("temperature", [300.0, 1e5, 1e7])
@pytest.mark.parametrize("enhancement,shift_ev", [(1.0, 0.0), (40.3, 0.0), (40.3, 800.0), (1e3, 18000.0)])
def test_evaluator_reproduces_the_two_body_kernel_bitwise(temperature, enhancement, shift_ev) -> None:
    cfg = _cfg(temperature)
    model = build_rate_point(cfg).model
    params = {"enhancement": enhancement}
    if shift_ev:
        model = replace(model, screening=SCREENING_CONSTANT_SHIFT, factors=())
        params = {"screening_shift_ev": shift_ev}
        expected = calculate_reaction_rate(cfg, 1.0, screening_energy_keV=shift_ev / 1000.0)
    else:
        expected = calculate_reaction_rate(cfg, enhancement)
    assert evaluate_rate(cfg, model, params).rate_per_m3_s == expected
    if expected > 0.0:
        assert _log10(evaluate_rate(cfg, model, params)) == pytest.approx(math.log10(expected), abs=1e-9)


def test_changing_prescription_or_structure_changes_the_model_id() -> None:
    cfg = _cfg()
    bare = bare_reference_point(cfg).model
    shifted = replace(bare, screening=SCREENING_CONSTANT_SHIFT)
    enhanced = build_rate_point(cfg, enhancement=40.3).model
    assert len({bare.model_id, shifted.model_id, enhanced.model_id}) == 3
    assert build_rate_point(cfg, enhancement=7.0).model.model_id == enhanced.model_id
    trapped_ids = {
        build_rate_point(cfg, mode="trapped_state").model.model_id,
        build_rate_point(cfg, mode="trapped_state", geometry_mode="fcc_tetrahedral").model.model_id,
        build_rate_point(cfg, mode="trapped_state", p4_occupation=0.2).model.model_id,
    }
    assert len(trapped_ids) == 3


def test_dag_rejects_a_shift_plus_composed_enhancement() -> None:
    bare = bare_reference_point(_cfg()).model
    with pytest.raises(DuplicatedFactorError) as exc:
        replace(bare, screening=SCREENING_CONSTANT_SHIFT, factors=(COMPOSED_ENHANCEMENT,))
    kinds = {(d["kind"], d["name"]) for d in exc.value.duplicates}
    assert ("mechanism", "screening") in kinds
    assert ("shared_latent", "interface_field") in kinds


def test_dag_rejects_repeated_and_latent_sharing_factors_only() -> None:
    bare = bare_reference_point(_cfg()).model
    field_only = RateFactor("field_only", "field_factor", ("field",), "test")
    coherence_only = RateFactor("coherence_only", "coherence_factor", ("coherence",), "test")
    with pytest.raises(DuplicatedFactorError):
        replace(bare, factors=(COMPOSED_ENHANCEMENT, COMPOSED_ENHANCEMENT))
    with pytest.raises(DuplicatedFactorError) as exc:
        replace(bare, screening=SCREENING_CONSTANT_SHIFT, factors=(field_only,))
    assert [d["name"] for d in exc.value.duplicates] == ["interface_field"]
    allowed = replace(bare, screening=SCREENING_CONSTANT_SHIFT, factors=(coherence_only,))
    assert "coherence_only" in allowed.model_id


def test_evaluate_rate_rejects_params_that_do_not_fit_the_model() -> None:
    cfg = _cfg()
    point = build_rate_point(cfg, enhancement=10.0)
    with pytest.raises(RateInputError):
        evaluate_rate(cfg, point.model, {})
    with pytest.raises(RateInputError):
        evaluate_rate(cfg, point.model, {"enhancement": 10.0, "screening_shift_ev": 800.0})
    for bad in (-1.0, float("nan"), float("inf")):
        with pytest.raises(RateInputError):
            evaluate_rate(cfg, point.model, {"enhancement": bad})
    hydrogen = _cfg()
    hydrogen.reactant = ReactantProperties.hydrogen()
    with pytest.raises(RateInputError):
        evaluate_rate(hydrogen, point.model, point.params)


@pytest.mark.parametrize("mode", ["trapped_state", "three_body"])
def test_speculative_points_match_the_direct_kernel(mode) -> None:
    cfg = _cfg()
    via_evaluator = evaluate_point(cfg, build_rate_point(cfg, mode=mode))
    direct = compute_reaction_rate(cfg, 1.0, mode=mode)
    assert via_evaluator.rate_per_m3_s == direct.rate_per_m3_s
    assert _log10(via_evaluator) == pytest.approx(math.log10(direct.rate_per_m3_s), abs=1e-12)
    assert via_evaluator.as_dict()["model_id"] == via_evaluator.model["model_id"]


def test_unsupported_channel_is_not_computed_with_no_log_rate() -> None:
    cfg = _cfg()
    cfg.reactant = ReactantProperties.hydrogen()
    result = evaluate_point(cfg, build_rate_point(cfg))
    assert result.rate_status != "computed"
    assert result.provenance["log10_rate_per_m3_s"] is None
    assert result.provenance["rate_value_status"] == "not_computed"
