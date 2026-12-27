"""Review 03 P0-01 / P1-06: one pure rate evaluator, model IDs, DAG rejection, thermal ⟨σv⟩."""

import math
from dataclasses import replace

import pytest

from app.physics_engine.unified_lenr_model.config import ReactantProperties, SimulationConfig
from app.physics_engine.unified_lenr_model.cross_sections import calculate_reaction_rate
from app.physics_engine.unified_lenr_model.rate_evaluator import (
    COMPOSED_ENHANCEMENT,
    DAG_FLAG,
    ENERGY_MAXWELLIAN,
    ENERGY_SINGLE_KT_PROXY,
    LEGACY_ENHANCEMENT,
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
    legacy_observable_point,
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


def test_point_log_rate_is_bare_plus_log_f_finite_or_underflowed() -> None:
    """380 K, D/Pd 0.9, f = 40.3: the Maxwellian point is finite (the kT proxy underflowed)."""
    cfg = _cfg()
    point = evaluate_point(cfg, build_rate_point(cfg, enhancement=40.3))
    bare = evaluate_point(cfg, bare_reference_point(cfg))
    assert point.provenance["rate_value_status"] == "finite"
    assert point.rate_per_m3_s == compute_reaction_rate(cfg, 40.3).rate_per_m3_s
    assert _log10(point) == pytest.approx(_log10(bare) + math.log10(40.3), abs=1e-9)
    assert point.model["scenario_class"] == SCENARIO_CLASS_ENHANCED
    cold = _cfg(100.0)
    cold_point = evaluate_point(cold, build_rate_point(cold, enhancement=40.3))
    assert cold_point.rate_per_m3_s == 0.0
    assert cold_point.provenance["rate_value_status"] == "underflow"
    assert _log10(cold_point) == pytest.approx(
        _log10(evaluate_point(cold, bare_reference_point(cold))) + math.log10(40.3), abs=1e-9
    )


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
    assert result.provenance["rate_value_status"] == "unsupported"
    assert result.as_dict()["rate_per_m3_s"] is None
    assert result.rate_per_m3_s == 0.0


def test_two_body_default_is_maxwellian_and_the_kt_proxy_is_a_separate_model() -> None:
    cfg = _cfg(320.0)
    bare = bare_reference_point(cfg)
    assert bare.model.energy_distribution == ENERGY_MAXWELLIAN
    proxy_model = replace(bare.model, energy_distribution=ENERGY_SINGLE_KT_PROXY)
    assert proxy_model.model_id != bare.model.model_id
    thermal = evaluate_point(cfg, bare)
    proxy = evaluate_rate(cfg, proxy_model, {})
    assert thermal.provenance["energy_distribution"] == ENERGY_MAXWELLIAN
    assert proxy.provenance["energy_distribution"] == ENERGY_SINGLE_KT_PROXY
    assert thermal.provenance["single_energy_proxy"]["log10_rate_per_m3_s"] == pytest.approx(_log10(proxy), abs=1e-12)
    # σ(kT)·v̄ misses the Gamow peak at ~200 kT by more than two thousand decades.
    assert _log10(thermal) - _log10(proxy) > 2000.0
    with pytest.raises(ValueError):
        replace(build_rate_point(cfg, mode="trapped_state").model, energy_distribution=ENERGY_MAXWELLIAN)


def test_legacy_observable_point_has_a_model_id_and_flags_its_dag_duplicate() -> None:
    cfg = _cfg(320.0)
    point = legacy_observable_point(cfg, enhancement=2.04, screening_shift_ev=313.0, pipeline=False)
    assert point.model.dag_policy == DAG_FLAG
    assert point.model.factors == (LEGACY_ENHANCEMENT,)
    assert point.model.model_id.endswith("|dag=flagged")
    model = point.model.as_dict()
    assert [d["name"] for d in model["dag_duplicates"]] == ["interface_field"]
    with pytest.raises(DuplicatedFactorError):
        replace(point.model, dag_policy="reject")
    expected = calculate_reaction_rate(cfg, 2.04, screening_energy_keV=0.313)
    assert evaluate_point(cfg, point).rate_per_m3_s == pytest.approx(expected, rel=1e-12)
    unshifted = legacy_observable_point(cfg, enhancement=2.04, screening_shift_ev=0.0, pipeline=False)
    assert unshifted.model.as_dict()["dag_duplicates"] == []
    pipeline = legacy_observable_point(cfg, enhancement=1e5, screening_shift_ev=313.0, pipeline=True)
    assert pipeline.model.model_id == build_rate_point(cfg).model.model_id
