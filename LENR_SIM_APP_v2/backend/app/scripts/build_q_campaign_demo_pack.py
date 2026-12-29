"""Build the refreshed q_campaign_demo reviewer pack.

Usage (from LENR_SIM_APP_v2/backend):
    python -m app.scripts.build_q_campaign_demo_pack --out <dir>

Runs the five demo presets through the campaign runner helpers, then
write_refreshed_pack. Frozen q_campaign_demo stays read-only.
Does not prove LENR. EQ-OPEN-* stay OPEN.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any, Dict, List, Optional

from app.api.routes.unified_simulation import run_unified_simulation
from app.campaign.grid import iter_campaign_cases
from app.campaign.runner import _simulate_payload, campaign_input_record
from app.data.baseline_experiments import get_baseline_experiments
from app.physics_engine.theory_scoring import compute_theory_scores
from app.services.pack_refresh import (
    DEMO_PRESETS,
    parse_out_dir,
    stamp_cell_contract,
    write_refreshed_pack,
)
from app.services.reviewer_pack import write_pack, _git_sha
from app.models.database_models import Experiment, TheoryRun

logger = logging.getLogger(__name__)

FROZEN_ID = "q_campaign_demo"
PRESET = "q_campaign_demo"


def _score_case(case: Dict[str, Any]) -> Dict[str, Any]:
    conditions = {
        "temperature": float(case["temperature"]),
        "loading_ratio": float(case.get("loading_ratio") or 0.9),
        "host_material": case.get("host_material"),
    }
    try:
        scores = compute_theory_scores(conditions, skip_sensitivity=True)
    except Exception:
        return {}
    return {
        theory_id: {**entry, "score_formula": "five_factor_gm_x_claim_tier"}
        for theory_id, entry in scores.items()
        if isinstance(entry, dict)
    }


def _baseline_rows() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for record in get_baseline_experiments():
        lit_id = str(record.get("literature_id") or record.get("id"))
        rows.append(
            {
                "id": f"q-demo-v044-baseline-{lit_id}",
                "name": record.get("name"),
                "description": record.get("description"),
                "type": record.get("experiment_type") or "lenr",
                "status": record.get("status") or "completed",
                "is_baseline": True,
                "source": record.get("source"),
                "sourceClass": "Baseline",
                "material": record.get("material"),
                "temperature_k": record.get("temperature_k"),
                "pressure_bar": record.get("pressure_bar"),
                "loading_ratio": record.get("loading_ratio"),
                "enhancement_factor": record.get("enhancement_factor"),
                "fusion_rate": record.get("fusion_rate"),
                "energy_output_kev": record.get("energy_output_kev"),
                "excess_heat_watts": record.get("excess_heat_watts"),
                "duration_seconds": record.get("duration_seconds"),
                "literature_id": lit_id,
                "parameters": record.get("parameters") or {},
                "results": {
                    **(record.get("results") or {}),
                    "is_model_output": False,
                    "lenr_proved": False,
                    "physical_status": "literature_catalog",
                    "rate_status": "not_a_simulation",
                    "git_sha": _git_sha(),
                },
                "rate_status": "not_a_simulation",
                "physical_status": "literature_catalog",
                "simulated_duration_s": record.get("duration_seconds"),
                "reaction_identity": {},
                "interval_contract": {"scope": "measurement", "coverage_evidence": {}},
                "requested_versus_used": {},
                "heat_source": {
                    "source": record.get("import_source") or "LiteratureSummary",
                    "status": "literature_catalog",
                    "value": record.get("excess_heat_watts"),
                    "unit": "W",
                },
                "git_sha": _git_sha(),
            }
        )
    return rows


async def build_rows() -> tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    experiments = _baseline_rows()
    theory_runs: List[Dict[str, Any]] = []
    payloads: List[Dict[str, Any]] = []
    index = 0
    for preset in DEMO_PRESETS:
        for case in iter_campaign_cases(preset):
            index += 1
            request = _simulate_payload(case, "q_campaign_demo", preset)
            request.time_steps = 10
            request.total_time = 1.0
            request.persist_session_id = None
            request.persist_source = None
            response = await run_unified_simulation(request)
            body = response.model_dump() if hasattr(response, "model_dump") else dict(response)
            body["campaign_inputs"] = campaign_input_record(case)
            payloads.append(body)
            exp_id = f"q-demo-v044-{preset}-{index:03d}"
            exp = {
                "id": exp_id,
                "name": f"Campaign {case.get('tag') or preset}",
                "type": "unified_theory",
                "status": "completed",
                "is_baseline": False,
                "source": "simulation_campaign",
                "sourceClass": "Campaign",
                "material": case["host_material"],
                "temperature_k": case["temperature"],
                "loading_ratio": case.get("loading_ratio"),
                "literature_id": case.get("literature_id"),
                "claim_tag": case.get("claim_tag"),
                "parameters": {
                    "campaign_preset": preset,
                    "tag": case.get("tag"),
                    "literature_id": case.get("literature_id"),
                    "rate_mode": case.get("rate_mode"),
                    "reactant": case.get("reactant"),
                },
                "results": {
                    "is_model_output": True,
                    "lenr_proved": False,
                    "campaign_preset": preset,
                    "tag": case.get("tag"),
                    "open_ids": [
                        "EQ-OPEN-MEV-01",
                        "EQ-OPEN-RAD-01",
                        "EQ-OPEN-RATE-01",
                        "EQ-OPEN-EC-01",
                        "EQ-OPEN-YIELD-01",
                    ],
                },
            }
            experiments.append(
                stamp_cell_contract(
                    exp,
                    body,
                    requested_used=body["campaign_inputs"],
                    request_total_time=1.0,
                )
            )
            scores = _score_case(case)
            if scores:
                theory_runs.append(
                    {
                        "id": f"q-demo-v044-run-{index:03d}",
                        "experiment_id": exp_id,
                        "temperature_k": case["temperature"],
                        "loading_ratio": case.get("loading_ratio"),
                        "conditions": {
                            "temperature": case["temperature"],
                            "loading_ratio": case.get("loading_ratio"),
                            "host_material": case.get("host_material"),
                        },
                        "theory_scores": scores,
                        "is_empirical_confidence": False,
                        "combined_enhancement": None,
                        "git_sha": experiments[-1].get("git_sha"),
                    }
                )
    return experiments, theory_runs, payloads


def _orm_rows(
    experiments: List[Dict[str, Any]],
    runs: List[Dict[str, Any]],
) -> tuple[List[Experiment], List[TheoryRun]]:
    exp_objs = []
    for row in experiments:
        exp_objs.append(
            Experiment(
                id=row["id"],
                name=row.get("name") or row["id"],
                experiment_type=row.get("type") or "unified_theory",
                status=row.get("status") or "completed",
                is_baseline=bool(row.get("is_baseline")),
                source=row.get("source"),
                material=row.get("material") or "palladium",
                temperature_k=float(row.get("temperature_k") or 300.0),
                pressure_bar=float(row.get("pressure_bar") or 1.0),
                loading_ratio=row.get("loading_ratio"),
                parameters_json=row.get("parameters") or {},
                results_json=row.get("results") or {},
                enhancement_factor=row.get("enhancement_factor"),
                fusion_rate=row.get("fusion_rate"),
                excess_heat_watts=row.get("excess_heat_watts"),
                duration_seconds=row.get("simulated_duration_s") or row.get("duration_seconds"),
            )
        )
    run_objs = []
    for row in runs:
        run_objs.append(
            TheoryRun(
                id=row["id"],
                temperature_k=float(row.get("temperature_k") or 300.0),
                loading_ratio=float(row.get("loading_ratio") or 0.9),
                conditions=row.get("conditions") or {},
                theory_scores=row.get("theory_scores") or {},
                combined_enhancement=row.get("combined_enhancement"),
                total_energy_watts=row.get("total_energy_watts"),
                top_theory_score=row.get("top_theory_score"),
            )
        )
    return exp_objs, run_objs


async def _async_main(argv: Optional[list[str]] = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    out_dir = parse_out_dir(FROZEN_ID, argv)
    experiments, runs, payloads = await build_rows()
    # write_pack records the envelope from ORM rows; refreshed writer stamps
    # semantics, invariants, and versioned counts after the same rows.
    exp_objs, run_objs = _orm_rows(experiments, runs)
    write_pack(out_dir, exp_objs, run_objs, preset=PRESET)
    write_refreshed_pack(
        out_dir,
        experiments,
        runs,
        preset=PRESET,
        invariant_payloads=payloads,
        extra_manifest={
            "frozen_predecessor": FROZEN_ID,
            "demo_presets": list(DEMO_PRESETS),
            "note": (
                "Refreshed q_campaign_demo from literature_grid, question_theories, "
                "association_screen, testbed_review, and all_claims plus catalog "
                "baselines. Frozen q_campaign_demo size lock is unchanged. "
                "Does not prove LENR."
            ),
        },
    )
    logger.info("Wrote %s (%s experiments, %s theory_runs)", out_dir, len(experiments), len(runs))
    return 0


def main(argv: Optional[list[str]] = None) -> int:
    return asyncio.run(_async_main(argv))


if __name__ == "__main__":
    raise SystemExit(main())
