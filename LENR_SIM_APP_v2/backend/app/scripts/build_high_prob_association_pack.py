"""Build the refreshed high-probability association / EMP hydrate pack.

Usage (from LENR_SIM_APP_v2/backend):
    python -m app.scripts.build_high_prob_association_pack --out <dir>

Reads the refreshed q_campaign_demo.v044 and iccf27_hydration.v044 packs.
Literature calorimetry lives in a separate overlay with its own import_source.
Never invents literature_reported σ_Q. Frozen high_prob_association_v1 stays
read-only. Does not prove LENR. EQ-OPEN-* stay OPEN.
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
from app.services.literature_moe_persistence import literature_moe_columns_from_record
from app.services.pack_refresh import (
    apply_literature_overlay,
    literature_overlay_block,
    parse_out_dir,
    write_refreshed_pack,
)
from app.services.reviewer_pack import _git_sha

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
DEMO_SOURCE = "q_campaign_demo.v044"
ICCF_SOURCE = "iccf27_hydration.v044"

CITE_GATED_KASAGI = (
    "kasagi-nicu-radiant-2026",
    "kasagi-ni-radiant-2026",
)
MILES_ID = "miles-1993"
MCKUBRE_ID = "mckubre-sri-p13-p14-1992"
CELANI_ID = "celani-constantan-2019"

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


def _catalog_contract() -> Dict[str, Any]:
    return {
        "reaction_identity": {},
        "rate_status": "not_a_simulation",
        "simulated_duration_s": None,
        "physical_status": "literature_catalog",
        "interval_contract": {"scope": "measurement", "coverage_evidence": {}},
        "requested_versus_used": {},
        "heat_source": {
            "source": "literature_overlay",
            "status": "literature_catalog",
            "value": None,
            "unit": "W",
        },
        "git_sha": _git_sha(),
        "lenr_proved": False,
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
    overlay_record = dict(record)
    if lit_id == MILES_ID:
        peak = (record.get("parameters") or {}).get("literature_peak_excess_power_W")
        if peak is not None:
            overlay_record["excess_heat_watts"] = float(peak)
    overlay = literature_overlay_block(
        overlay_record,
        import_source=corpus_source,
        columns=columns if columns.get("sigma_q_w") is not None or columns.get("moe_provenance") else None,
    )
    overlay["discovery_grade_eligible"] = False
    overlay["literature_discovery_grade_eligible"] = bool(discovery_eligible)
    if refuse_fabricated_sigma:
        overlay["discovery_refuse"] = "REFUSE_FABRICATED_SIGMA_Q_discovery_flip"
    contract = _catalog_contract()
    contract["simulated_duration_s"] = record.get("duration_seconds")
    contract["heat_source"] = {
        "source": corpus_source,
        "status": "literature_catalog",
        "value": overlay.get("excess_heat_watts"),
        "unit": "W",
        "import_source": corpus_source,
    }
    row: Dict[str, Any] = {
        "id": f"high-prob-v044-{pack_slot}-{stable_baseline_id(lit_id)[:8]}",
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
        "enhancement_factor": None,
        "energy_output_kev": record.get("energy_output_kev"),
        "excess_heat_watts": None,
        "duration_seconds": record.get("duration_seconds"),
        "literature_id": lit_id,
        "claim_tag": record.get("claim_tag"),
        "citation_key": record.get("citation_key"),
        "doi": record.get("doi"),
        "open_question_ids": list(record.get("open_question_ids") or []),
        "discovery_grade_eligible": False,
        "parameters": dict(record.get("parameters") or {}),
        "results": {
            "is_model_output": False,
            "lenr_proved": False,
            "tag": f"high_prob:{lit_id}",
            "open_ids": list(OPEN_IDS),
            "high_prob_regime": True,
            **contract,
        },
        **{k: contract[k] for k in (
            "reaction_identity",
            "rate_status",
            "simulated_duration_s",
            "physical_status",
            "interval_contract",
            "requested_versus_used",
            "heat_source",
            "git_sha",
        )},
    }
    row = apply_literature_overlay(row, overlay)
    # Catalog rows are literature, not a simulation prediction.
    results = dict(row.get("results") or {})
    results["is_model_output"] = False
    results["simulation_prediction"] = {
        "enhancement_factor": None,
        "excess_heat_watts": None,
        "fusion_rate": None,
    }
    row["results"] = results
    row["excess_heat_watts"] = None
    row["enhancement_factor"] = None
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
    return _corpus_row(
        lit_id=MILES_ID,
        record=record,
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


def _copy_contract(cloned: Dict[str, Any], source: Dict[str, Any]) -> Dict[str, Any]:
    results = dict(cloned.get("results") or {})
    for key in (
        "reaction_identity",
        "rate_status",
        "simulated_duration_s",
        "physical_status",
        "interval_contract",
        "requested_versus_used",
        "heat_source",
        "git_sha",
        "semantics_revision",
    ):
        value = source.get(key)
        if value is None:
            value = results.get(key)
        cloned[key] = value
        results[key] = value
    cloned["results"] = results
    return cloned


def _association_screen_subset() -> List[Dict[str, Any]]:
    """Copy curated association_screen model-output cells; never invent σ_Q."""
    demo = datasets_root() / "reviewer_packs" / DEMO_SOURCE / "experiments.jsonl"
    if not demo.is_file():
        raise FileNotFoundError(f"refreshed demo pack missing: {demo}")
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
        cloned = dict(row)
        for key in ("sigma_Q_W", "s_heat", "discovery_grade_eligible", "moe_provenance"):
            cloned.pop(key, None)
        cloned["id"] = f"high-prob-v044-assoc-{len(out)+1:02d}"
        cloned["literature_id"] = lit_id
        cloned["sourceClass"] = "Campaign"
        cloned["is_baseline"] = False
        cloned["results"] = results
        cloned["discovery_grade_eligible"] = False
        out.append(_copy_contract(cloned, row))
    missing = ASSOC_TAGS - {_row_tag(r) for r in out}
    if missing:
        raise RuntimeError(
            f"association_screen tags missing from {DEMO_SOURCE}: {sorted(missing)}"
        )
    return out


def _iccf_kasagi_model_subset() -> List[Dict[str, Any]]:
    """Copy Kasagi hydrate model-output envelopes; overlay stays separate."""
    path = datasets_root() / "reviewer_packs" / ICCF_SOURCE / "experiments.jsonl"
    if not path.is_file():
        raise FileNotFoundError(f"refreshed ICCF pack missing: {path}")
    wanted = set(CITE_GATED_KASAGI)
    out: List[Dict[str, Any]] = []
    for row in _load_jsonl(path):
        lit_id = row.get("literature_id")
        if lit_id not in wanted:
            continue
        overlay = row.get("literature_overlay") or (row.get("results") or {}).get("literature_overlay")
        if not isinstance(overlay, dict):
            raise RuntimeError(f"iccf hydrate {lit_id} missing literature_overlay")
        if overlay.get("moe_provenance") != "literature_reported":
            raise RuntimeError(f"iccf hydrate {lit_id} missing literature_reported MoE")
        if overlay.get("sigma_Q_W") != 0.08:
            raise RuntimeError(f"iccf hydrate {lit_id} unexpected overlay sigma_Q_W")
        results = dict(row.get("results") or {})
        results["is_model_output"] = True
        results["lenr_proved"] = False
        results["high_prob_regime"] = True
        results["open_ids"] = list(OPEN_IDS)
        results["literature_overlay"] = dict(overlay)
        cloned = dict(row)
        cloned["id"] = f"high-prob-v044-iccf-{lit_id.split('-')[1]}-{len(out)+1:02d}"
        cloned["results"] = results
        cloned["sourceClass"] = "Campaign"
        cloned["literature_overlay"] = dict(overlay)
        out.append(_copy_contract(cloned, row))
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
    for row in experiments:
        lit = row.get("literature_id")
        overlay = row.get("literature_overlay") or (row.get("results") or {}).get("literature_overlay") or {}
        if lit in CITE_GATED_KASAGI:
            continue
        if overlay.get("moe_provenance") == "literature_reported":
            raise RuntimeError(
                f"{lit}: literature_reported MoE reserved for cite-gated Kasagi"
            )
        if row.get("discovery_grade_eligible") is True:
            raise RuntimeError(f"{lit}: discovery_grade_eligible must stay false")
    return experiments


def _write(experiments: List[Dict[str, Any]], *, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "README.md").write_text(
        (
            "# High-probability association pack (v0.4.4 refresh)\n\n"
            "Honesty-ranked EMP / association regimes for open review:\n\n"
            "- Cite-gated Kasagi NiCu / Ni radiant MoE (`literature_reported`) in a literature overlay\n"
            "- Miles exploratory instrument_precision MoE (gates blocked)\n"
            "- McKubre instrument-floor metadata (no invented σ_Q)\n"
            "- Celani exploratory instrument_precision MoE\n"
            "- Curated `association_screen` + ICCF Kasagi model-output cells from refreshed source packs\n\n"
            "`lenr_proved: false`. EQ-OPEN-* stay OPEN. Never fabricate σ_Q.\n"
            "Frozen `high_prob_association_v1` stays read-only.\n"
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
    return write_refreshed_pack(
        out_dir,
        experiments,
        [],
        preset=PRESET,
        extra_manifest={
            "frozen_predecessor": PACK_DIRNAME,
            "source_packs": [DEMO_SOURCE, ICCF_SOURCE],
            "hosts": sorted({str(row.get("material") or "unknown") for row in experiments}),
            "literature_ids": lit_ids,
            "cite_gated_moe_ids": list(CITE_GATED_KASAGI),
            "note": (
                "Refreshed high-prob EMP hydrate. Literature calorimetry is a "
                "separate overlay. Model-output cells come from "
                "q_campaign_demo.v044 and iccf27_hydration.v044. Never invents "
                "σ_Q. Does not prove LENR."
            ),
        },
    )


def main(argv: Optional[list[str]] = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    out_dir = parse_out_dir(PACK_DIRNAME, argv)
    experiments = build_experiments()
    out = _write(experiments, out_dir=out_dir)
    logger.info("Wrote %s (%s experiments)", out, len(experiments))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
