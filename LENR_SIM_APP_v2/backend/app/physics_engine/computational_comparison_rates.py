"""Rate, consistency, paper-benchmark, and frequency-null rows."""
from __future__ import annotations

from typing import Any, Dict, Mapping

from app.physics_engine.computational_comparison_conditions import (
    FREQUENCY_SWEEP_HZ,
    NAMED_CONSISTENCY_EPSILON,
    NAMED_CONSISTENCY_POWER_W,
    NAMED_CONSISTENCY_SINK,
)
from app.physics_engine.computational_comparison_pipeline import pipeline_conditions
from app.physics_engine.computational_comparison_withhold import apply_solver_switch_withhold
from app.physics_engine.consistency_calculator import inverse_required_rate
from app.physics_engine.consistency_channels import CHANNEL_DD_HE4_ACCOUNT, CHANNEL_DD_N_HE3
from app.physics_engine.eqpet_benchmark.report import eqpet_barrier_benchmark_report
from app.physics_engine.langevin_benchmark.report import langevin_base_benchmark_report
from app.physics_engine.theory_pipeline import get_default_pipeline
from app.physics_engine.unified_lenr_model.config import (
    MaterialProperties,
    ReactantProperties,
    SimulationConfig,
)
from app.physics_engine.unified_lenr_model.reaction_identity import reaction_identity_for_request
from app.physics_engine.unified_lenr_model.reaction_rate_engine import compute_reaction_rate
from app.physics_engine.unified_lenr_model.thermal_sigmav import thermal_rate_terms


def _reactant(label: str) -> ReactantProperties:
    if label == "hydrogen":
        return ReactantProperties.hydrogen()
    return ReactantProperties.deuterium()


def rate_block(condition: Mapping[str, Any], *, compression_ratio: float | None) -> Dict[str, Any]:
    identity = reaction_identity_for_request(
        host_material=str(condition["host_material"]),
        reactant=str(condition["reactant"]),
        loading_ratio=float(condition["loading_ratio"]),
    )
    terms = thermal_rate_terms(
        identity,
        float(condition["temperature_k"]),
        enhancement=1.0,
        screening_shift_ev=0.0,
    )
    config = SimulationConfig(
        host_material=MaterialProperties.from_name(str(condition["host_material"])),
        reactant=_reactant(str(condition["reactant"])),
        temperature=float(condition["temperature_k"]),
        loading_ratio=float(condition["loading_ratio"]),
    )
    modes = {}
    compress = float(compression_ratio) if compression_ratio else 1.0
    for mode in ("two_body", "trapped_state", "three_body"):
        modes[mode] = compute_reaction_rate(
            config,
            1.0,
            mode=mode,
            compression_ratio=compress,
            formation_model="q_tsc_times_eta",
        ).as_dict()
    two_body_status = terms.rate_value_status
    return {
        "engine_group": "two_body_rate",
        "identity": identity.as_dict(),
        "thermal_sigmav": {
            "rate_per_m3_s": None if two_body_status in {"unsupported", "missing"} else terms.rate_per_m3_s,
            "log10_rate_per_m3_s": terms.log10_rate_per_m3_s,
            "rate_value_status": two_body_status,
            "rate_status": identity.rate_status,
            "s_factor_range_status": terms.sigmav.s_factor_range_status,
            "s_factor_extrapolated": terms.sigmav.s_factor_extrapolated,
            "temperature_k": float(condition["temperature_k"]),
            "screening_shift_ev": 0.0,
        },
        "rate_modes": modes,
        "unsupported_zero_is_not_a_computed_zero": identity.rate_status != "computed",
    }


def consistency_block() -> Dict[str, Any]:
    he4 = inverse_required_rate(
        NAMED_CONSISTENCY_POWER_W,
        channel_id=CHANNEL_DD_HE4_ACCOUNT,
        deposited_fraction=NAMED_CONSISTENCY_EPSILON,
        energy_momentum_sink=NAMED_CONSISTENCY_SINK,
    )
    neutron = inverse_required_rate(
        NAMED_CONSISTENCY_POWER_W,
        channel_id=CHANNEL_DD_N_HE3,
        deposited_fraction=NAMED_CONSISTENCY_EPSILON,
        energy_momentum_sink=NAMED_CONSISTENCY_SINK,
    )
    return {
        "engine_group": "consistency_calculator",
        "output_kind": "conditional_requirement",
        "predicted_yield": False,
        "named_epsilon": NAMED_CONSISTENCY_EPSILON,
        "named_power_W": NAMED_CONSISTENCY_POWER_W,
        "named_sink": NAMED_CONSISTENCY_SINK,
        "dd_he4_account": he4,
        "dd_n_he3": neutron,
        "note": (
            "Required event rates are conditional on the named power, channel, "
            "and deposition fraction. They are not predicted yields."
        ),
    }


def paper_benchmark_block() -> Dict[str, Any]:
    langevin = langevin_base_benchmark_report()
    eqpet = eqpet_barrier_benchmark_report()
    lang_rows = list(langevin.get("mismatches") or [])
    eq_rows = list(eqpet.get("mismatches") or [])
    return {
        "engine_group": "paper_benchmark",
        "langevin": {
            "matched": sum(1 for row in lang_rows if row.get("matched_within_diadon_tolerance")),
            "rows": len(lang_rows),
            "tuned_to_paper": False,
            "mismatches": lang_rows,
        },
        "eqpet": {
            "matched": sum(1 for row in eq_rows if row.get("matched_within_2pct")),
            "rows": len(eq_rows),
            "tuned_to_paper": False,
            "mismatches": eq_rows,
        },
        "note": "A matched paper row is a reproduction check, not a laboratory result.",
    }


def frequency_null_block(
    condition: Mapping[str, Any],
    stability: Mapping[str, Any] | None,
) -> Dict[str, Any]:
    pipeline = get_default_pipeline()
    conditions = pipeline_conditions(condition)
    samples = []
    for frequency in FREQUENCY_SWEEP_HZ:
        contrib = pipeline.run_single(
            "bubble_mhd_confinement",
            conditions,
            {"driving_frequency_Hz": frequency},
        )
        samples.append(
            {
                "driving_frequency_Hz": frequency,
                "enhancement_factor": float(contrib.enhancement_factor),
                "is_applicable": bool(contrib.is_applicable),
            }
        )
    unchanged = samples[0]["enhancement_factor"] == samples[1]["enhancement_factor"]
    row = {
        "question": "Does bubble-MHD enhancement change when acoustic frequency changes?",
        "shared_assumptions": "The module stores driving_frequency_Hz and does not use it in the collapse arithmetic.",
        "observable": "bubble_mhd_enhancement",
        "unit": "1",
        "decision_criterion": "A frequency-insensitive module is a null-coupling check, not a resonance hunt.",
        "depends_on_solver_branch": False,
        "agreement_status": "null_coupling" if unchanged else "disagree",
        "result": {"samples": samples, "enhancement_unchanged": unchanged},
        "usable_for_comparison": True,
        "scored": False,
        "ranked": False,
    }
    return apply_solver_switch_withhold(row, stability)
