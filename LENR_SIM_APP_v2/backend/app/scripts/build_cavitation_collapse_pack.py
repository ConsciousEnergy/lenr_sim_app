"""Build the cavitation/collapse reviewer pack from live model-output cells.

Usage (from LENR_SIM_APP_v2/backend):
    python -m app.scripts.build_cavitation_collapse_pack --out <dir>

Theory rows are scored with compute_theory_scores. Frozen
cavitation_collapse_campaign bytes stay read-only.
Does not prove LENR. EQ-OPEN-* stay OPEN.
"""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import HTTPException

from app.api.routes.unified_simulation import run_bubble_lattice_simulation
from app.campaign.cavitation_collapse import iter_cavitation_collapse_cases
from app.campaign.runner import _bubble_lattice_payload, campaign_input_record
from app.physics_engine.discovery_grade_gap import (
    corpus_discovery_grade_gap,
    honest_closure_bookkeeping,
)
from app.physics_engine.theory_scoring import compute_theory_scores
from app.services.pack_refresh import (
    parse_out_dir,
    stamp_cell_contract,
    withheld_cell_contract,
    withheld_invariant_payload,
    write_refreshed_pack,
)

logger = logging.getLogger(__name__)

OPEN_IDS = [
    "EQ-OPEN-MEV-01",
    "EQ-OPEN-RAD-01",
    "EQ-OPEN-RATE-01",
    "EQ-OPEN-EC-01",
    "EQ-OPEN-YIELD-01",
]

PRESET = "cavitation_collapse"
PACK_DIRNAME = "cavitation_collapse_campaign"
# Pinned fixture: Sobol samples for committed JSONL (BDS-323 UQ deepen 16→32).
PACK_UQ_SAMPLES = 32


def _cells() -> List[Dict[str, Any]]:
    cells: List[Dict[str, Any]] = []
    for case in iter_cavitation_collapse_cases():
        packed = dict(case)
        if packed.get("include_uncertainty"):
            packed["uncertainty_samples"] = PACK_UQ_SAMPLES
        cells.append(packed)
    return cells


def _collapse_summary(body: Dict[str, Any]) -> Dict[str, Any]:
    collapse = body.get("collapse_results") if isinstance(body.get("collapse_results"), dict) else {}
    peak = body.get("peak_conditions") if isinstance(body.get("peak_conditions"), dict) else {}
    dynamics = collapse.get("bubble_dynamics") if isinstance(collapse.get("bubble_dynamics"), dict) else {}
    uq = body.get("collapse_uncertainty") if isinstance(body.get("collapse_uncertainty"), dict) else {}
    rate_uq = ((body.get("reaction_rate_engine") or {}).get("uncertainty") or {})
    observables = uq.get("observables") if isinstance(uq.get("observables"), dict) else {}
    temp_ci = (
        (observables.get("peak_temperature_k") or {}).get("credible_interval")
        if isinstance(observables.get("peak_temperature_k"), dict)
        else None
    )
    return {
        "min_radius_um": collapse.get("min_radius_um"),
        "max_temperature_k": collapse.get("max_temperature_k"),
        "max_pressure_bar": collapse.get("max_pressure_bar"),
        "peak_enhancement": peak.get("enhancement_factor") or collapse.get("peak_enhancement"),
        "dynamics_mode": dynamics.get("mode") or dynamics.get("bubble_dynamics_mode"),
        "peak_mach": dynamics.get("peak_mach"),
        "bounds_solver_used": dynamics.get("bounds_solver_used"),
        "km_auto_selected": dynamics.get("km_auto_selected"),
        "collapse_uq": {
            "peak_temperature_k": temp_ci,
            "n_samples": (uq.get("inputs") or {}).get("n_samples") if isinstance(uq.get("inputs"), dict) else None,
            "seed": (uq.get("inputs") or {}).get("seed") if isinstance(uq.get("inputs"), dict) else None,
        },
        "rate_uq": {
            "p05": (rate_uq.get("credible_interval") or {}).get("p05")
            if isinstance(rate_uq.get("credible_interval"), dict)
            else None,
            "p50": rate_uq.get("median")
            or (
                (rate_uq.get("credible_interval") or {}).get("p50")
                if isinstance(rate_uq.get("credible_interval"), dict)
                else None
            ),
            "p95": (rate_uq.get("credible_interval") or {}).get("p95")
            if isinstance(rate_uq.get("credible_interval"), dict)
            else None,
            "n_samples": rate_uq.get("n_samples"),
            "seed": rate_uq.get("seed"),
        },
    }


def _score_case(case: Dict[str, Any]) -> Dict[str, Any]:
    conditions = {
        "temperature": min(max(float(case["temperature"]), 1.0), 2000.0),
        "loading_ratio": min(max(float(case.get("loading_ratio") or 0.9), 0.0), 1.0),
        "host_material": case.get("host_material"),
    }
    try:
        scores = compute_theory_scores(conditions, skip_sensitivity=True)
    except Exception:
        return {}
    enriched: Dict[str, Any] = {}
    for theory_id, entry in scores.items():
        if not isinstance(entry, dict):
            continue
        row = dict(entry)
        row["score_formula"] = "five_factor_gm_x_claim_tier"
        enriched[theory_id] = row
    return enriched


async def _run() -> tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    experiments: List[Dict[str, Any]] = []
    theory_runs: List[Dict[str, Any]] = []
    payloads: List[Dict[str, Any]] = []
    for index, case in enumerate(_cells(), start=1):
        bubble = case.get("bubble") or {}
        discovery_gap = corpus_discovery_grade_gap()
        honest_closure = honest_closure_bookkeeping(discovery_gap)
        body: Dict[str, Any] = {}
        withheld_reason = None
        try:
            request = _bubble_lattice_payload(case, session_id=None, preset=PRESET)
            response = await run_bubble_lattice_simulation(request)
            body = response.model_dump() if hasattr(response, "model_dump") else dict(response)
            body["campaign_inputs"] = campaign_input_record(case)
            payloads.append(body)
        except HTTPException as exc:
            withheld_reason = str(exc.detail)
            payloads.append(withheld_invariant_payload(withheld_reason))
        summary = _collapse_summary(body) if body else {}
        exp = {
            "id": f"cav-collapse-v044-{index:02d}",
            "name": f"Cavitation collapse {case.get('tag')}",
            "type": "bubble_fusion",
            "status": "completed",
            "is_baseline": False,
            "source": "simulation_campaign",
            "sourceClass": "Campaign",
            "material": case["host_material"],
            "temperature_k": case["temperature"],
            "loading_ratio": case["loading_ratio"],
            "literature_id": case.get("literature_id"),
            "claim_tag": case.get("claim_tag"),
            "discovery_grade_eligible": False,
            "discovery_grade_gap": discovery_gap,
            "honest_closure": honest_closure,
            "lenr_proved": False,
            "results": {
                "is_model_output": True,
                "lenr_proved": False,
                "discovery_grade_eligible": False,
                "discovery_grade_gap": discovery_gap,
                "honest_closure": honest_closure,
                "tag": case.get("tag"),
                "avenue_stress": case.get("avenue_stress"),
                "rate_mode": case.get("rate_mode"),
                "route": "bubble_lattice",
                "campaign_preset": PRESET,
                "bubble": {
                    "initial_radius_um": bubble.get("initial_radius_um"),
                    "driving_pressure_bar": bubble.get("driving_pressure_bar"),
                    "frequency_khz": bubble.get("frequency_khz"),
                    "bubble_dynamics_mode": bubble.get("bubble_dynamics_mode"),
                },
                "collapse": summary,
                "open_question_ids": list(case.get("open_question_ids") or []),
                "open_ids": OPEN_IDS,
                "citation_key": case.get("citation_key"),
            },
        }
        if body:
            exp = stamp_cell_contract(
                exp,
                body,
                requested_used=body.get("campaign_inputs"),
            )
        else:
            contract = withheld_cell_contract(withheld_reason or "unsupported_host")
            exp["results"].update(contract)
            exp.update({k: contract[k] for k in (
                "rate_status", "simulated_duration_s", "physical_status", "git_sha",
                "reaction_identity", "interval_contract", "requested_versus_used", "heat_source",
            )})
            exp["excess_heat_watts"] = None
            exp["enhancement_factor"] = None
        experiments.append(exp)
        scores = _score_case(case)
        if scores:
            theory_runs.append(
                {
                    "id": f"cav-collapse-v044-run-{index:02d}",
                    "experiment_id": exp["id"],
                    "temperature_k": case["temperature"],
                    "loading_ratio": min(max(float(case.get("loading_ratio") or 0.9), 0.0), 1.0),
                    "theory_scores": scores,
                    "is_empirical_confidence": False,
                    "git_sha": exp.get("git_sha"),
                    "combined_enhancement": None,
                    "top_theory_score": max(
                        (float(row.get("final_score")) for row in scores.values() if row.get("final_score") is not None),
                        default=None,
                    ),
                }
            )
        else:
            # Keep a scored-or-withheld theory row so pack counts stay aligned.
            theory_runs.append(
                {
                    "id": f"cav-collapse-v044-run-{index:02d}",
                    "experiment_id": exp["id"],
                    "theory_scores": {},
                    "is_empirical_confidence": False,
                    "withheld": True,
                    "git_sha": exp.get("git_sha"),
                }
            )
    return experiments, theory_runs, payloads


def _write(
    experiments: List[Dict[str, Any]],
    runs: List[Dict[str, Any]],
    *,
    out_dir: Path,
    payloads: Optional[List[Dict[str, Any]]] = None,
) -> Path:
    hosts = sorted({row["material"] for row in experiments})
    dynamics_modes = sorted(
        {
            str((row.get("results") or {}).get("bubble", {}).get("bubble_dynamics_mode"))
            for row in experiments
            if (row.get("results") or {}).get("bubble", {}).get("bubble_dynamics_mode")
        }
    )
    literature_ids = sorted(
        {str(row["literature_id"]) for row in experiments if row.get("literature_id")}
    )
    return write_refreshed_pack(
        out_dir,
        experiments,
        runs,
        preset=PRESET,
        invariant_payloads=payloads,
        extra_manifest={
            "frozen_predecessor": PACK_DIRNAME,
            "hosts": hosts,
            "dynamics_modes": dynamics_modes,
            "literature_ids": literature_ids,
            "uq_samples": PACK_UQ_SAMPLES,
            "note": (
                "Refreshed cavitation/collapse campaign. Theory rows are scored. "
                "Unsupported hosts are withheld rather than substituted. Frozen "
                "cavitation_collapse_campaign stays read-only. Does not prove LENR."
            ),
        },
    )


async def _async_main(argv: Optional[list[str]] = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    out_dir = parse_out_dir(PACK_DIRNAME, argv)
    experiments, runs, payloads = await _run()
    out = _write(experiments, runs, out_dir=out_dir, payloads=payloads)
    logger.info("Wrote %s (%s experiments, %s theory_runs)", out, len(experiments), len(runs))
    return 0


def main(argv: Optional[list[str]] = None) -> int:
    return asyncio.run(_async_main(argv))


if __name__ == "__main__":
    raise SystemExit(main())
