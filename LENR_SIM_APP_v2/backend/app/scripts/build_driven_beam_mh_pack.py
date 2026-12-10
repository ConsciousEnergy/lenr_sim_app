"""Build the F08 driven-beam metal-hydride reviewer pack.

Usage (from LENR_SIM_APP_v2/backend):
    python -m app.scripts.build_driven_beam_mh_pack

Cite-gated Nature 2025 / Nat Commun July 2026 metadata + explicit no-drive
null. Never invents calorimetric σ_Q. Never inflates MAX_ENHANCEMENT_FACTOR.
Does not prove LENR. EQ-OPEN-* stay OPEN.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List

from app.data.dataset_io import (
    datasets_root,
    driven_beam_mh_literature_records,
    stable_baseline_id,
)
from app.data.driven_beam_benchmark import (
    DATASET_NAME as BENCHMARK_PROVENANCE_DATASET,
    get_benchmark,
    list_benchmarks,
    verify_source_hash,
)
from app.data.observation_typing import (
    excess_heat_for_persistence,
    stamp_typed_null_fields,
)
from app.services.reviewer_pack import PACK_SCHEMA, _git_sha, _load_invariants
from app.services.simulation_persistence import DISCLAIMER

logger = logging.getLogger(__name__)

# Mirror of app.physics_engine.constants.MAX_ENHANCEMENT_FACTOR — keep local so
# this builder does not import the full physics stack (scipy) at pack-build time.
THERMAL_GOVERNANCE_CEILING = 1e5

OPEN_IDS = [
    "EQ-OPEN-MEV-01",
    "EQ-OPEN-RAD-01",
    "EQ-OPEN-RATE-01",
    "EQ-OPEN-EC-01",
    "EQ-OPEN-YIELD-01",
]

PACK_DIRNAME = "driven_beam_metal_hydride_v1"
PRESET = "driven_beam_metal_hydride_v1"

WANTED_IDS = (
    "nature-2025-electrochemical-loading-dd",
    "natcommun-2026-subkev-mh-yield-plateau",
    "driven-beam-mh-no-drive-null",
)


def _by_id() -> Dict[str, Dict[str, Any]]:
    return {
        str(row["literature_id"]): row
        for row in driven_beam_mh_literature_records()
        if row.get("literature_id")
    }


def build_experiments() -> List[Dict[str, Any]]:
    corpus = _by_id()
    experiments: List[Dict[str, Any]] = []
    for slot, lit_id in enumerate(WANTED_IDS, start=1):
        record = corpus.get(lit_id)
        if record is None:
            raise RuntimeError(f"driven-beam MH corpus missing {lit_id}")
        params = dict(record.get("parameters") or {})
        if params.get("enhancement_cap_inflation_forbidden") is not True:
            raise RuntimeError(f"{lit_id} must forbid enhancement-cap inflation")
        drive = params.get("drive_regime")
        results = {
            "is_model_output": True,
            "lenr_proved": False,
            "tag": f"driven_beam_mh:{lit_id}",
            "open_ids": list(OPEN_IDS),
            "corpus_source": "literature_driven_beam_mh.v1",
            "review_finding": "F08",
            "spontaneous_ambient_claim": False,
            "usable_for_ambient_heat_likelihood": False,
            "enhancement_cap_policy": {
                "thermal_governance_ceiling": float(THERMAL_GOVERNANCE_CEILING),
                "inflate_from_driven_beam": False,
            },
            **dict(record.get("results") or {}),
        }
        # Prefer corpus parameters.drive_regime (authoritative) over results prose.
        results["drive_regime"] = drive
        results["lenr_proved"] = False
        results["spontaneous_ambient_claim"] = False
        results["usable_for_ambient_heat_likelihood"] = False
        benchmark_id = params.get("benchmark_id")
        if benchmark_id:
            bench = get_benchmark(str(benchmark_id))
            digest = verify_source_hash(bench)
            results["benchmark_provenance"] = {
                "benchmark_id": str(benchmark_id),
                "dataset": BENCHMARK_PROVENANCE_DATASET,
                "source_hash_sha256": digest,
                "origin": bench.get("origin"),
                "not_digitized_from_doi": True,
                "usable_for_ambient_heat_likelihood": False,
            }
            params["benchmark_provenance"] = dict(results["benchmark_provenance"])
        typed = stamp_typed_null_fields(record)
        if typed.get("record_kind"):
            results["record_kind"] = typed["record_kind"]
        if typed.get("import_source"):
            results["import_source"] = typed["import_source"]
        if "usable_for_empirical_likelihood" in typed:
            results["usable_for_empirical_likelihood"] = typed[
                "usable_for_empirical_likelihood"
            ]
        if typed.get("observation"):
            results["observation"] = typed["observation"]
        if typed.get("model_expectation"):
            results["model_expectation"] = typed["model_expectation"]
        # R2-03: never coerce missing/not_measured heat to placeholder 0.0.
        heat = excess_heat_for_persistence(record)
        row: Dict[str, Any] = {
            "id": f"driven-beam-mh-{slot:02d}-{stable_baseline_id(lit_id)[:8]}",
            "name": record.get("name") or lit_id,
            "description": record.get("description"),
            "type": record.get("experiment_type") or "accelerator_driven",
            "status": "completed",
            "is_baseline": False,
            "source": record.get("source") or "literature_driven_beam_mh",
            "source_url": record.get("source_url"),
            "sourceClass": "Campaign",
            "material": record.get("material") or "palladium",
            "temperature_k": float(record.get("temperature_k") or 300.0),
            "pressure_bar": float(record.get("pressure_bar") or 1.0),
            "loading_ratio": record.get("loading_ratio"),
            "excess_heat_watts": heat,
            "duration_seconds": record.get("duration_seconds"),
            "literature_id": lit_id,
            "claim_tag": record.get("claim_tag"),
            "citation_key": record.get("citation_key"),
            "doi": record.get("doi"),
            "open_question_ids": list(record.get("open_question_ids") or []),
            # Honesty: no fabricated σ_Q on this track.
            "discovery_grade_eligible": False,
            "usable_for_ambient_heat_likelihood": False,
            "parameters": params,
            "results": results,
        }
        row.update(typed)
        experiments.append(row)
    return experiments


def _write(experiments: List[Dict[str, Any]]) -> Path:
    out = datasets_root() / "reviewer_packs" / PACK_DIRNAME
    out.mkdir(parents=True, exist_ok=True)
    (out / "experiments.jsonl").write_text(
        "\n".join(json.dumps(row) for row in experiments) + "\n",
        encoding="utf-8",
    )
    (out / "theory_runs.jsonl").write_text("", encoding="utf-8")
    benches = list_benchmarks()
    for bench in benches:
        verify_source_hash(bench)
    (out / "README.md").write_text(
        (
            "# Driven-beam metal-hydride pack (F08)\n\n"
            "Cite-gated Nature 2025 / Nat Commun July 2026 anchors plus an "
            "explicit **no-drive null**. Model-output hydrate only.\n\n"
            "- `lenr_proved: false`\n"
            "- EQ-OPEN-* stay OPEN\n"
            "- Do **not** invent calorimetric σ_Q\n"
            "- Do **not** inflate `MAX_ENHANCEMENT_FACTOR` (1e5) from beam "
            "relative enhancements\n"
            "- No-drive synthetic uses typed `not_measured` / `value_W: null` "
            "(R2-03); model expectation 0 W is not a measured zero\n"
            "- Numerical benchmark provenance: "
            f"`{BENCHMARK_PROVENANCE_DATASET}` (synthetic primary arrays + "
            "source hashes + held-out residuals; not digitized publisher "
            "tables)\n"
            "- External-drive ≠ ambient-heat likelihood\n"
            "- Not unassisted cold-fusion proof\n"
        ),
        encoding="utf-8",
    )
    manifest = {
        "schema": PACK_SCHEMA,
        "disclaimer": DISCLAIMER,
        "lenr_proved": False,
        "empirical_claim_tiers_raised": False,
        "git_sha": _git_sha(),
        "preset": PRESET,
        "n_experiments": len(experiments),
        "n_theory_runs": 0,
        "claim_tier_histogram": {},
        "source_class_counts": {"Campaign": len(experiments)},
        "open_ids": OPEN_IDS,
        "campaign_invariants": _load_invariants(),
        "score_formula": "five_factor_gm_x_claim_tier",
        "hosts": sorted({row["material"] for row in experiments}),
        "literature_ids": [row["literature_id"] for row in experiments],
        "review_finding": "F08",
        "enhancement_cap_inflation_forbidden": True,
        "usable_for_ambient_heat_likelihood": False,
        "benchmark_provenance_dataset": BENCHMARK_PROVENANCE_DATASET,
        "benchmark_ids": [b["benchmark_id"] for b in benches],
        "benchmark_source_hashes": {
            b["benchmark_id"]: b["source_hash_sha256"] for b in benches
        },
        "thermal_governance_ceiling": float(THERMAL_GOVERNANCE_CEILING),
        "note": (
            "F08 driven-beam MH track: Nature 2025 electrochemical loading "
            "(doi:10.1038/s41586-025-09042-7), Nat Commun July 2026 sub-keV "
            "yield plateau (doi:10.1038/s41467-026-74421-1), plus explicit "
            "no-drive null. Numerical provenance via "
            f"{BENCHMARK_PROVENANCE_DATASET} (synthetic forward fixtures + "
            "source hashes + held-out residuals). No fabricated σ_Q; beam "
            "relative enhancements must not lift MAX_ENHANCEMENT_FACTOR; "
            "external-drive ≠ ambient-heat likelihood. Does not prove LENR."
        ),
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    return out


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    experiments = build_experiments()
    out = _write(experiments)
    logger.info("Wrote %s (%s experiments)", out, len(experiments))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
