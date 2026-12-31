"""Build the detector/weak-screen reviewer pack (model-output only).

Usage (from LENR_SIM_APP_v2/backend):
    python -m app.scripts.build_detector_weak_screen_pack --out <dir>

Runs each cell through the unified simulator. Does not prove LENR.
EQ-OPEN-* stay OPEN. Dual score/final_score preserved.
The frozen detector_weak_screen pack is read-only.
"""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.api.routes.unified_simulation import run_unified_simulation
from app.campaign.detector_weak_screen import (
    detector_weak_screen_count,
    iter_detector_weak_screen_cases,
)
from app.campaign.runner import _simulate_payload, campaign_input_record
from app.physics_engine.theory_scoring import compute_theory_scores
from app.services.pack_refresh import (
    OPEN_IDS,
    parse_out_dir,
    stamp_cell_contract,
    write_refreshed_pack,
)

logger = logging.getLogger(__name__)

PRESET = "detector_weak_screen"
FROZEN_ID = "detector_weak_screen"


def _score_row(case: Dict[str, Any]) -> Dict[str, Any]:
    conditions = {
        "temperature": float(case["temperature"]),
        "loading_ratio": float(case["loading_ratio"]),
        "pressure": 101325.0,
        "electron_density": 6.8e28,
        "host_material": case.get("host_material"),
    }
    enabled = case.get("enabled_theories")
    scores = compute_theory_scores(
        conditions,
        enabled_theories=list(enabled) if enabled else None,
        skip_sensitivity=True,
    )
    enriched: Dict[str, Any] = {}
    for theory_id, entry in scores.items():
        if not isinstance(entry, dict):
            continue
        row = dict(entry)
        if "score" not in row and row.get("confidence") is not None:
            row["score"] = round(float(row["confidence"]), 4)
        row["score_formula"] = "five_factor_gm_x_claim_tier"
        row["parameter_sensitivity"] = 0.5
        enriched[theory_id] = row
    return enriched


async def build_rows() -> tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    experiments: List[Dict[str, Any]] = []
    theory_runs: List[Dict[str, Any]] = []
    payloads: List[Dict[str, Any]] = []
    for index, case in enumerate(iter_detector_weak_screen_cases(), start=1):
        exp_id = f"detector-weak-v044-{index:02d}"
        request = _simulate_payload(case, "detector_weak_screen", PRESET)
        request.time_steps = 10
        request.total_time = 1.0
        request.persist_session_id = None
        request.persist_source = None
        response = await run_unified_simulation(request)
        body = response.model_dump() if hasattr(response, "model_dump") else dict(response)
        body["campaign_inputs"] = campaign_input_record(case)
        payloads.append(body)
        exp = {
            "id": exp_id,
            "name": f"Detector/weak screen {case.get('tag')}",
            "type": "unified_theory",
            "status": "completed",
            "is_baseline": False,
            "source": "simulation_campaign",
            "sourceClass": "Campaign",
            "material": case["host_material"],
            "temperature_k": case["temperature"],
            "loading_ratio": case["loading_ratio"],
            "literature_id": case.get("literature_id"),
            "claim_tag": case.get("claim_tag"),
            "parameters": {
                "open_question_ids": list(case.get("open_question_ids") or []),
                "campaign_preset": PRESET,
                "tag": case.get("tag"),
            },
            "results": {
                "is_model_output": True,
                "lenr_proved": False,
                "tag": case.get("tag"),
                "campaign_preset": PRESET,
                "scenario_kind": "scenario_table_not_posterior",
                "open_question_ids": list(case.get("open_question_ids") or []),
                "open_ids": OPEN_IDS,
                "citation_key": case.get("citation_key"),
                "enabled_theories": case.get("enabled_theories"),
            },
        }
        stamped = stamp_cell_contract(
            exp,
            body,
            requested_used=body["campaign_inputs"],
            request_total_time=1.0,
        )
        if stamped.get("rate_status") == "unsupported_channel":
            stamped["excess_heat_watts"] = None
            stamped["fusion_rate"] = None
            results = dict(stamped.get("results") or {})
            results["withheld"] = True
            results["lenr_proved"] = False
            stamped["results"] = results
        experiments.append(stamped)
        scores = _score_row(case)
        if scores:
            theory_runs.append(
                {
                    "id": f"detector-weak-v044-run-{index:02d}",
                    "experiment_id": exp_id,
                    "session_id": "simulation_campaign",
                    "temperature_k": case["temperature"],
                    "loading_ratio": case["loading_ratio"],
                    "theory_scores": scores,
                    "is_empirical_confidence": False,
                    "combined_enhancement": None,
                    "git_sha": experiments[-1].get("git_sha"),
                }
            )
    return experiments, theory_runs, payloads


def write_pack(
    experiments: List[Dict[str, Any]],
    runs: List[Dict[str, Any]],
    *,
    out_dir: Path,
    payloads: Optional[List[Dict[str, Any]]] = None,
) -> Path:
    expected = detector_weak_screen_count()
    if len(experiments) != expected:
        raise RuntimeError(
            f"pack size {len(experiments)} != detector_weak_screen_count {expected}"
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
            "frozen_predecessor": FROZEN_ID,
            "literature_ids": literature_ids,
            "kind": "scenario_table_not_posterior",
            "note": (
                "Refreshed detector/weak screen. Each cell ran through the "
                "unified simulator. Frozen detector_weak_screen bytes are unchanged. "
                "Does not prove LENR; EQ-OPEN-* stay OPEN."
            ),
        },
    )


async def _async_main(argv: Optional[list[str]] = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    out_dir = parse_out_dir(FROZEN_ID, argv)
    experiments, runs, payloads = await build_rows()
    out = write_pack(experiments, runs, out_dir=out_dir, payloads=payloads)
    logger.info("Wrote %s (%s experiments, %s theory_runs)", out, len(experiments), len(runs))
    return 0


def main(argv: Optional[list[str]] = None) -> int:
    return asyncio.run(_async_main(argv))


if __name__ == "__main__":
    raise SystemExit(main())
