"""Build the high-probability association / EMP hydrate pack.

Usage (from LENR_SIM_APP_v2/backend):
    python -m app.scripts.build_high_prob_association_pack

Assembles cite-gated Kasagi MoE, Miles exploratory MoE, McKubre instrument-floor
metadata, Celani exploratory MoE, plus a curated association_screen /
iccf27 model-output subset. Never invents literature_reported σ_Q.
Does not prove LENR. EQ-OPEN-* stay OPEN.
"""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

from app.data.dataset_io import (
    datasets_root,
    exploratory_moe_literature_records,
    iccf27_literature_records,
    literature_records,
    stable_baseline_id,
)
from app.services.literature_moe_persistence import (
    literature_moe_columns_from_record,
    merge_bayesian_into_results,
)
from app.services.reviewer_pack import PACK_SCHEMA, _git_sha, _load_invariants
from app.services.simulation_persistence import DISCLAIMER

logger = logging.getLogger(__name__)

OPEN_IDS = [
    "EQ-OPEN-MEV-01",
    "EQ-OPEN-RAD-01",
    "EQ-OPEN-RATE-01",
    "EQ-OPEN-EC-01",
    "EQ-OPEN-YIELD-01",
]

PACK_DIRNAME = "high_prob_association_v1"
PRESET = "high_prob_association_v1"

CITE_GATED_KASAGI = (
    "kasagi-nicu-radiant-2026",
    "kasagi-ni-radiant-2026",
)
MILES_ID = "miles-1993"
MCKUBRE_ID = "mckubre-sri-p13-p14-1992"
CELANI_ID = "celani-constantan-2019"

# Representative association_screen tags from q_campaign_demo (model output).
ASSOC_TAGS: Set[str] = {
    "association_screen:miles-1993:T300:L0.95",
    "association_screen:miles-1993:T350:L0.95",
    "association_screen:mckubre-sri-p13-p14-1992:T300:L0.95",
    "association_screen:mckubre-sri-p13-p14-1992:T280:L0.85",
    "association_screen:berlinguette-arpa-e-2019:T300:L0.85",
    "association_screen:berlinguette-arpa-e-2019:T300:L0.95",
}

_TAG_LIT_RE = re.compile(r"^association_screen:([^:]+):")


def _iccf_by_id() -> Dict[str, Dict[str, Any]]:
    return {
        str(row["literature_id"]): row
        for row in iccf27_literature_records()
        if row.get("literature_id")
    }


def _baseline_by_id() -> Dict[str, Dict[str, Any]]:
    return {
        str(row["literature_id"]): row
        for row in literature_records()
        if row.get("literature_id")
    }


def _exploratory_by_id() -> Dict[str, Dict[str, Any]]:
    return {
        str(row["literature_id"]): row
        for row in exploratory_moe_literature_records()
        if row.get("literature_id")
    }


def _corpus_row(
    *,
    lit_id: str,
    record: Dict[str, Any],
    columns: Dict[str, Any],
    pack_slot: str,
    corpus_source: str,
    discovery_eligible: bool,
    refuse_fabricated_sigma: bool = False,
) -> Dict[str, Any]:
    results = merge_bayesian_into_results(
        {
            "is_model_output": True,
            "lenr_proved": False,
            "tag": f"high_prob:{lit_id}",
            "open_ids": list(OPEN_IDS),
            "corpus_moe_overlay": True,
            "corpus_moe_source": corpus_source,
            "high_prob_regime": True,
        },
        columns,
    )
    results["lenr_proved"] = False
    results["discovery_grade_eligible"] = bool(discovery_eligible)
    if refuse_fabricated_sigma:
        results["discovery_refuse"] = "REFUSE_FABRICATED_SIGMA_Q_discovery_flip"

    row: Dict[str, Any] = {
        "id": f"high-prob-{pack_slot}-{stable_baseline_id(lit_id)[:8]}",
        "name": record.get("name") or lit_id,
        "description": record.get("description"),
        "type": record.get("experiment_type") or "lenr",
        "status": "completed",
        "is_baseline": False,
        "source": record.get("source") or corpus_source,
        "source_url": record.get("source_url"),
        "sourceClass": "Campaign",
        "material": record.get("material") or "palladium",
        "temperature_k": float(record.get("temperature_k") or 300.0),
        "pressure_bar": float(record.get("pressure_bar") or 1.0),
        "loading_ratio": record.get("loading_ratio"),
        "enhancement_factor": record.get("enhancement_factor"),
        "energy_output_kev": record.get("energy_output_kev"),
        "excess_heat_watts": record.get("excess_heat_watts"),
        "duration_seconds": record.get("duration_seconds"),
        "literature_id": lit_id,
        "claim_tag": record.get("claim_tag"),
        "citation_key": record.get("citation_key"),
        "doi": record.get("doi"),
        "open_question_ids": list(record.get("open_question_ids") or []),
        "discovery_grade_eligible": bool(discovery_eligible),
        "parameters": dict(record.get("parameters") or {}),
        "results": results,
    }
    if columns.get("sigma_q_w") is not None:
        row["sigma_Q_W"] = columns.get("sigma_q_w")
        row["moe_provenance"] = columns.get("moe_provenance")
        row["moe_citation_keys"] = columns.get("moe_citation_keys")
        row["moe_notes"] = columns.get("moe_notes")
        row["moe_sigma_q_pairing_verified"] = columns.get(
            "moe_sigma_q_pairing_verified"
        )
        row["s_heat"] = columns.get("s_heat")
    else:
        # Instrument-floor / null-σ honesty — never invent σ_Q.
        if columns.get("moe_provenance"):
            row["moe_provenance"] = columns.get("moe_provenance")
            row["moe_notes"] = columns.get("moe_notes")
            row["moe_citation_keys"] = columns.get("moe_citation_keys")
    return row


def _kasagi_rows() -> List[Dict[str, Any]]:
    by_id = _iccf_by_id()
    rows: List[Dict[str, Any]] = []
    for idx, lit_id in enumerate(CITE_GATED_KASAGI, start=1):
        record = by_id.get(lit_id)
        if record is None:
            raise RuntimeError(f"Kasagi missing from ICCF-27 corpus: {lit_id}")
        columns = literature_moe_columns_from_record(record)
        if columns.get("moe_provenance") != "literature_reported":
            raise RuntimeError(f"{lit_id} MoE provenance is not literature_reported")
        if columns.get("sigma_q_w") != 0.08:
            raise RuntimeError(f"{lit_id} unexpected sigma_q_w={columns.get('sigma_q_w')}")
        rows.append(
            _corpus_row(
                lit_id=lit_id,
                record=record,
                columns=columns,
                pack_slot=f"kasagi-{idx:02d}",
                corpus_source="literature_iccf27.v1",
                discovery_eligible=bool(columns.get("discovery_grade_eligible")),
            )
        )
    return rows


def _miles_row() -> Dict[str, Any]:
    record = _baseline_by_id().get(MILES_ID)
    if record is None:
        raise RuntimeError("miles-1993 missing from literature_baselines.v1")
    columns = literature_moe_columns_from_record(record)
    if columns.get("moe_provenance") != "literature_reported_instrument_precision":
        raise RuntimeError("Miles MoE must stay instrument_precision (exploratory)")
    # Peak Q for honesty ranking; seed definition scale remains in record.
    peak = (record.get("parameters") or {}).get("literature_peak_excess_power_W")
    out_record = dict(record)
    if peak is not None:
        out_record = {**record, "excess_heat_watts": float(peak)}
    return _corpus_row(
        lit_id=MILES_ID,
        record=out_record,
        columns=columns,
        pack_slot="miles-01",
        corpus_source="literature_baselines.v1",
        discovery_eligible=False,
        refuse_fabricated_sigma=True,
    )


def _mckubre_row() -> Dict[str, Any]:
    record = _baseline_by_id().get(MCKUBRE_ID)
    if record is None:
        raise RuntimeError("McKubre missing from literature_baselines.v1")
    columns = literature_moe_columns_from_record(record)
    if columns.get("sigma_q_w") is not None:
        raise RuntimeError("McKubre must not invent sigma_Q_W (instrument floor only)")
    return _corpus_row(
        lit_id=MCKUBRE_ID,
        record=record,
        columns=columns,
        pack_slot="mckubre-01",
        corpus_source="literature_baselines.v1",
        discovery_eligible=False,
        refuse_fabricated_sigma=True,
    )


def _celani_row() -> Dict[str, Any]:
    record = _exploratory_by_id().get(CELANI_ID)
    if record is None:
        raise RuntimeError("Celani missing from literature_exploratory_moe.v1")
    columns = literature_moe_columns_from_record(record)
    if columns.get("discovery_grade_eligible"):
        raise RuntimeError("Celani exploratory must stay non-discovery")
    return _corpus_row(
        lit_id=CELANI_ID,
        record=record,
        columns=columns,
        pack_slot="celani-01",
        corpus_source="literature_exploratory_moe.v1",
        discovery_eligible=False,
        refuse_fabricated_sigma=True,
    )


def _load_jsonl(path: Path) -> List[Dict[str, Any]]:
    if not path.is_file():
        return []
    rows: List[Dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rows.append(json.loads(line))
    return rows


def _row_tag(row: Dict[str, Any]) -> str:
    params = row.get("parameters") or {}
    results = row.get("results") or {}
    return str(params.get("tag") or results.get("tag") or "")


def _association_screen_subset() -> List[Dict[str, Any]]:
    """Copy curated association_screen model-output cells; never invent σ_Q."""
    demo = datasets_root() / "reviewer_packs" / "q_campaign_demo" / "experiments.jsonl"
    out: List[Dict[str, Any]] = []
    for row in _load_jsonl(demo):
        tag = _row_tag(row)
        if tag not in ASSOC_TAGS:
            continue
        match = _TAG_LIT_RE.match(tag)
        lit_id = match.group(1) if match else row.get("literature_id")
        results = dict(row.get("results") or {})
        results["is_model_output"] = True
        results["lenr_proved"] = False
        results["open_ids"] = list(OPEN_IDS)
        results["high_prob_regime"] = True
        results["campaign_preset"] = "association_screen"
        results["tag"] = tag
        # Strip any accidental invented discovery MoE on model-output screens.
        cloned = dict(row)
        cloned.pop("sigma_Q_W", None)
        cloned.pop("s_heat", None)
        cloned.pop("discovery_grade_eligible", None)
        cloned.pop("moe_provenance", None)
        cloned["id"] = f"high-prob-assoc-{len(out)+1:02d}"
        cloned["literature_id"] = lit_id
        cloned["sourceClass"] = "Campaign"
        cloned["is_baseline"] = False
        cloned["results"] = results
        cloned["discovery_grade_eligible"] = False
        out.append(cloned)
    missing = ASSOC_TAGS - {_row_tag(r) for r in out}
    if missing:
        raise RuntimeError(
            f"association_screen tags missing from demo pack: {sorted(missing)}"
        )
    return out


def _iccf_kasagi_model_subset() -> List[Dict[str, Any]]:
    """Copy Kasagi hydrate model-output envelopes (MoE already corpus-gated)."""
    path = (
        datasets_root() / "reviewer_packs" / "iccf27_hydration" / "experiments.jsonl"
    )
    wanted = set(CITE_GATED_KASAGI)
    out: List[Dict[str, Any]] = []
    for row in _load_jsonl(path):
        lit_id = row.get("literature_id")
        if lit_id not in wanted:
            continue
        if row.get("moe_provenance") != "literature_reported":
            raise RuntimeError(f"iccf hydrate {lit_id} missing literature_reported MoE")
        if row.get("sigma_Q_W") != 0.08:
            raise RuntimeError(f"iccf hydrate {lit_id} unexpected sigma_Q_W")
        results = dict(row.get("results") or {})
        results["is_model_output"] = True
        results["lenr_proved"] = False
        results["high_prob_regime"] = True
        results["open_ids"] = list(OPEN_IDS)
        cloned = dict(row)
        cloned["id"] = f"high-prob-iccf-{lit_id.split('-')[1]}-{len(out)+1:02d}"
        cloned["results"] = results
        cloned["sourceClass"] = "Campaign"
        out.append(cloned)
    if len(out) != 2:
        raise RuntimeError(f"expected 2 Kasagi iccf hydrate rows, got {len(out)}")
    return out


def build_experiments() -> List[Dict[str, Any]]:
    experiments: List[Dict[str, Any]] = []
    experiments.extend(_kasagi_rows())
    experiments.append(_miles_row())
    experiments.append(_mckubre_row())
    experiments.append(_celani_row())
    experiments.extend(_association_screen_subset())
    experiments.extend(_iccf_kasagi_model_subset())
    # Guard: never advertise fabricated discovery σ on non-Kasagi rows.
    for row in experiments:
        lit = row.get("literature_id")
        if lit in CITE_GATED_KASAGI:
            continue
        if row.get("moe_provenance") == "literature_reported":
            raise RuntimeError(
                f"{lit}: literature_reported MoE reserved for cite-gated Kasagi"
            )
        if row.get("discovery_grade_eligible") is True:
            raise RuntimeError(f"{lit}: discovery_grade_eligible must stay false")
    return experiments


def _write(experiments: List[Dict[str, Any]]) -> Path:
    out = datasets_root() / "reviewer_packs" / PACK_DIRNAME
    out.mkdir(parents=True, exist_ok=True)
    (out / "experiments.jsonl").write_text(
        "\n".join(json.dumps(row) for row in experiments) + "\n",
        encoding="utf-8",
    )
    (out / "theory_runs.jsonl").write_text("", encoding="utf-8")
    (out / "README.md").write_text(
        (
            "# High-probability association pack (v1)\n\n"
            "Honesty-ranked EMP / association regimes for open review:\n\n"
            "- Cite-gated Kasagi NiCu / Ni radiant MoE (`literature_reported`)\n"
            "- Miles exploratory instrument_precision MoE (gates blocked)\n"
            "- McKubre instrument-floor metadata (no invented σ_Q)\n"
            "- Celani exploratory instrument_precision MoE\n"
            "- Curated `association_screen` + ICCF Kasagi model-output cells\n\n"
            "`lenr_proved: false`. EQ-OPEN-* stay OPEN. Never fabricate σ_Q.\n"
        ),
        encoding="utf-8",
    )
    lit_ids = sorted(
        {
            str(row["literature_id"])
            for row in experiments
            if row.get("literature_id")
        }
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
        "hosts": sorted({str(row.get("material") or "unknown") for row in experiments}),
        "literature_ids": lit_ids,
        "cite_gated_moe_ids": list(CITE_GATED_KASAGI),
        "note": (
            "High-prob EMP hydrate: Kasagi cite-gated MoE + Miles/Celani "
            "exploratory MoE + McKubre instrument-floor + association_screen / "
            "iccf27 model-output subset. Never invents σ_Q. Does not prove LENR."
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
