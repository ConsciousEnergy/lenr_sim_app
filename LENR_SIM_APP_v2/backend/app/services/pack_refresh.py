"""Versioned reviewer-pack refresh helpers (v0.4.4 semantics).

Old pack directories stay frozen. Builders write sibling ``*.v044`` packs.
Model output only. Does not prove LENR or close EQ-OPEN-*.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

from app.data.dataset_io import datasets_root
from app.services.campaign_invariants import evaluate_campaign
from app.services.reviewer_pack import PACK_SCHEMA, _git_sha, _load_invariants
from app.services.simulation_persistence import DISCLAIMER

PACK_REVISION = "v044"
SEMANTICS_REVISION = "v044-finalization-1"

FROZEN_PACK_IDS = (
    "cavitation_collapse_campaign",
    "iccf27_hydration",
    "detector_weak_screen",
    "high_prob_association_v1",
    "q_campaign_demo",
)

REFRESHED_PACK_IDS = {
    frozen: f"{frozen}.{PACK_REVISION}" for frozen in FROZEN_PACK_IDS
}

OPEN_IDS = [
    "EQ-OPEN-MEV-01",
    "EQ-OPEN-RAD-01",
    "EQ-OPEN-RATE-01",
    "EQ-OPEN-EC-01",
    "EQ-OPEN-YIELD-01",
]

DEMO_PRESETS = (
    "literature_grid",
    "question_theories",
    "association_screen",
    "testbed_review",
    "all_claims",
)


def refreshed_pack_id(frozen_id: str) -> str:
    return REFRESHED_PACK_IDS[frozen_id]


def default_out_dir(frozen_id: str) -> Path:
    return datasets_root() / "reviewer_packs" / refreshed_pack_id(frozen_id)


def parse_out_dir(frozen_id: str, argv: Optional[Sequence[str]] = None) -> Path:
    parser = argparse.ArgumentParser(description=f"Build refreshed {frozen_id} pack")
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output directory (default: sibling versioned pack; frozen pack is read-only)",
    )
    args = parser.parse_args(argv)
    out = Path(args.out) if args.out is not None else default_out_dir(frozen_id)
    frozen = (datasets_root() / "reviewer_packs" / frozen_id).resolve()
    if out.resolve() == frozen:
        raise SystemExit(f"refusing to overwrite frozen pack {frozen_id}")
    return out


def _optional_float(value: Any) -> Optional[float]:
    if value is None or value == "":
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number


def _quantity(body: Mapping[str, Any], name: str) -> Dict[str, Any]:
    block = body.get("quantity_results") if isinstance(body.get("quantity_results"), dict) else {}
    quantities = block.get("quantities") if isinstance(block.get("quantities"), dict) else {}
    row = quantities.get(name)
    return dict(row) if isinstance(row, dict) else {}


def reaction_identity_of(body: Mapping[str, Any]) -> Dict[str, Any]:
    records = body.get("reaction_identity_records")
    if not isinstance(records, dict):
        return {}
    selected = records.get("selected_rate_branch")
    if isinstance(selected, dict):
        return {
            "reaction_id": selected.get("reaction_id") or selected.get("branch"),
            "branch": selected.get("branch"),
            "rate_status": selected.get("rate_status"),
            "host_material": selected.get("host_material"),
            "loaded_isotope": selected.get("loaded_isotope"),
            "q_value_mev": selected.get("q_value_mev"),
        }
    return {"schema": records.get("schema")}


def rate_status_of(body: Mapping[str, Any]) -> Optional[str]:
    identity = reaction_identity_of(body)
    if identity.get("rate_status"):
        return str(identity["rate_status"])
    window = body.get("rate_observation_window")
    if isinstance(window, dict):
        peak = window.get("selected_peak") if isinstance(window.get("selected_peak"), dict) else {}
        if peak.get("rate_status"):
            return str(peak["rate_status"])
    typed = _quantity(body, "reaction_rate")
    if typed.get("status"):
        return str(typed["status"])
    return None


def physical_status_of(body: Mapping[str, Any]) -> Optional[str]:
    heat = _quantity(body, "nuclear_heat")
    if heat.get("status"):
        return str(heat["status"])
    rate = _quantity(body, "reaction_rate")
    if rate.get("status"):
        return str(rate["status"])
    status = rate_status_of(body)
    return status


def simulated_duration_of(body: Mapping[str, Any], request_total_time: Optional[float] = None) -> Optional[float]:
    window = body.get("rate_observation_window")
    if isinstance(window, dict) and window.get("simulated_duration_s") is not None:
        return _optional_float(window.get("simulated_duration_s"))
    time_basis = body.get("time_basis")
    if isinstance(time_basis, dict) and time_basis.get("simulated_duration_s") is not None:
        return _optional_float(time_basis.get("simulated_duration_s"))
    if body.get("simulated_duration_s") is not None:
        return _optional_float(body.get("simulated_duration_s"))
    return _optional_float(request_total_time)


def interval_contract_of(body: Mapping[str, Any]) -> Dict[str, Any]:
    identity = body.get("quantity_identity")
    if isinstance(identity, dict) and identity.get("quantity_id"):
        contract = dict(identity)
        collapse = body.get("collapse_uncertainty")
        if isinstance(collapse, dict):
            contract["collapse_uncertainty_scope"] = collapse.get("scope")
            contract["collapse_run_id"] = collapse.get("run_id")
        return contract
    qr = body.get("quantity_results") if isinstance(body.get("quantity_results"), dict) else {}
    rate = _quantity(body, "reaction_rate")
    engine = body.get("reaction_rate_engine") if isinstance(body.get("reaction_rate_engine"), dict) else {}
    uncertainty = engine.get("uncertainty") if isinstance(engine.get("uncertainty"), dict) else {}
    interval = uncertainty.get("credible_interval") if isinstance(uncertainty.get("credible_interval"), dict) else None
    return {
        "quantity_id": "reaction_rate",
        "model_id": rate.get("model_id"),
        "run_id": qr.get("execution_id") or body.get("run_id"),
        "scope": "conditional_proxy" if interval else "none",
        "interval": interval,
        "coverage_evidence": {},
        "semantics_revision": qr.get("semantics_revision") or SEMANTICS_REVISION,
    }


def heat_source_of(body: Mapping[str, Any]) -> Dict[str, Any]:
    heat = _quantity(body, "nuclear_heat")
    if heat:
        return {
            "source": heat.get("source") or "event_ledger",
            "status": heat.get("status"),
            "value": heat.get("value"),
            "unit": heat.get("unit") or "W",
            "model_id": heat.get("model_id"),
        }
    observables = body.get("observables") if isinstance(body.get("observables"), dict) else {}
    return {
        "source": "unavailable",
        "status": "unavailable",
        "value": None,
        "unit": "W",
        "legacy_observable_excess_heat_watts": observables.get("excess_heat_watts"),
    }


def canonical_heat_watts(body: Mapping[str, Any]) -> Optional[float]:
    heat = heat_source_of(body)
    if heat.get("status") in {"finite", "exact_zero"}:
        return _optional_float(heat.get("value"))
    return None


def stamp_cell_contract(
    row: Dict[str, Any],
    body: Mapping[str, Any],
    *,
    requested_used: Optional[Mapping[str, Any]] = None,
    request_total_time: Optional[float] = None,
) -> Dict[str, Any]:
    """Attach the v0.4.4 cell contract. Does not invent missing rates or heat."""
    out = dict(row)
    results = dict(out.get("results") or {})
    identity = reaction_identity_of(body)
    contract = {
        "reaction_identity": identity,
        "rate_status": rate_status_of(body),
        "simulated_duration_s": simulated_duration_of(body, request_total_time),
        "physical_status": physical_status_of(body),
        "interval_contract": interval_contract_of(body),
        "requested_versus_used": dict(requested_used or body.get("campaign_inputs") or {}),
        "heat_source": heat_source_of(body),
        "git_sha": _git_sha(),
        "semantics_revision": SEMANTICS_REVISION,
        "quantity_results": body.get("quantity_results") or {},
        "lenr_proved": False,
    }
    results.update(contract)
    out["results"] = results
    out.update({k: contract[k] for k in (
        "rate_status",
        "simulated_duration_s",
        "physical_status",
        "git_sha",
    )})
    out["reaction_identity"] = identity
    out["interval_contract"] = contract["interval_contract"]
    out["requested_versus_used"] = contract["requested_versus_used"]
    out["heat_source"] = contract["heat_source"]
    heat = canonical_heat_watts(body)
    out["excess_heat_watts"] = heat
    enhancement = None
    if isinstance(body.get("enhancement"), dict):
        enhancement = _optional_float(body["enhancement"].get("total"))
    peak = body.get("peak_conditions") if isinstance(body.get("peak_conditions"), dict) else {}
    if enhancement is None:
        enhancement = _optional_float(peak.get("enhancement_factor"))
    if enhancement is not None:
        out["enhancement_factor"] = enhancement
    elif "enhancement_factor" in out and out.get("enhancement_factor") in (1.0, 0.0):
        # Do not keep placeholder defaults when the simulator withheld a value.
        if body.get("withheld") or not body:
            out["enhancement_factor"] = None
    typed_rate = _quantity(body, "reaction_rate")
    if typed_rate:
        out["fusion_rate"] = typed_rate.get("value")
    if out.get("rate_status") == "unsupported_channel" or out.get("physical_status") == "unsupported_channel":
        out["enhancement_factor"] = None
        out["fusion_rate"] = None
        out["excess_heat_watts"] = None
        results = dict(out.get("results") or {})
        results["withheld"] = True
        out["results"] = results
    return out


def withheld_cell_contract(reason: str) -> Dict[str, Any]:
    return {
        "reaction_identity": {},
        "rate_status": "unsupported_channel",
        "simulated_duration_s": None,
        "physical_status": "unsupported_channel",
        "interval_contract": {
            "quantity_id": None,
            "scope": "none",
            "interval": None,
            "coverage_evidence": {},
        },
        "requested_versus_used": {},
        "heat_source": {"source": "unavailable", "status": "unsupported_channel", "value": None, "unit": "W"},
        "git_sha": _git_sha(),
        "semantics_revision": SEMANTICS_REVISION,
        "withheld": True,
        "withheld_reason": reason,
        "lenr_proved": False,
    }


def withheld_invariant_payload(reason: str) -> Dict[str, Any]:
    """Stand-in payload when the simulator raises before returning a body."""
    return {
        "withheld": True,
        "rate_status": "unsupported_channel",
        "physical_status": "unsupported_channel",
        "withheld_reason": reason,
        "lenr_proved": False,
    }


def literature_overlay_block(
    record: Mapping[str, Any],
    *,
    import_source: str,
    columns: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    """Literature calorimetry lives beside the simulation prediction."""
    overlay = {
        "import_source": import_source,
        "literature_id": record.get("literature_id"),
        "excess_heat_watts": record.get("excess_heat_watts"),
        "citation_key": record.get("citation_key"),
        "doi": record.get("doi"),
        "claim_tag": record.get("claim_tag"),
        "study_id": record.get("study_id"),
        "field_provenance": record.get("field_provenance"),
        "pairing_record": record.get("pairing_record"),
        "lenr_proved": False,
    }
    if columns:
        overlay.update(
            {
                "sigma_Q_W": columns.get("sigma_q_w"),
                "moe_provenance": columns.get("moe_provenance"),
                "moe_citation_keys": columns.get("moe_citation_keys"),
                "moe_notes": columns.get("moe_notes"),
                "moe_sigma_q_pairing_verified": columns.get("moe_sigma_q_pairing_verified"),
                "s_heat": columns.get("s_heat"),
                "discovery_grade_eligible": columns.get("discovery_grade_eligible"),
            }
        )
    return overlay


def apply_literature_overlay(row: Dict[str, Any], overlay: Mapping[str, Any]) -> Dict[str, Any]:
    """Attach overlay without rewriting simulation prediction fields."""
    out = dict(row)
    results = dict(out.get("results") or {})
    prediction = {
        "enhancement_factor": out.get("enhancement_factor"),
        "excess_heat_watts": out.get("excess_heat_watts"),
        "fusion_rate": out.get("fusion_rate"),
    }
    results["literature_overlay"] = dict(overlay)
    results["simulation_prediction"] = prediction
    results["is_model_output"] = True
    results["lenr_proved"] = False
    out["results"] = results
    out["literature_overlay"] = dict(overlay)
    # Keep pairing metadata visible for import without copying Q onto the prediction.
    if overlay.get("pairing_record") is not None:
        out["pairing_record"] = overlay.get("pairing_record")
    if overlay.get("sigma_Q_W") is not None:
        out["sigma_Q_W"] = overlay.get("sigma_Q_W")
        out["moe_provenance"] = overlay.get("moe_provenance")
        out["moe_citation_keys"] = overlay.get("moe_citation_keys")
        out["moe_notes"] = overlay.get("moe_notes")
        out["moe_sigma_q_pairing_verified"] = overlay.get("moe_sigma_q_pairing_verified")
        out["s_heat"] = overlay.get("s_heat")
    return out


def _is_withheld_payload(payload: Mapping[str, Any]) -> bool:
    if payload.get("withheld"):
        return True
    results = payload.get("results") if isinstance(payload.get("results"), dict) else {}
    if results.get("withheld"):
        return True
    if payload.get("rate_status") == "unsupported_channel":
        return True
    if results.get("rate_status") == "unsupported_channel":
        return True
    if rate_status_of(payload) == "unsupported_channel":
        return True
    qr = payload.get("quantity_results") if isinstance(payload.get("quantity_results"), dict) else {}
    quantities = qr.get("quantities") if isinstance(qr.get("quantities"), dict) else {}
    heat = quantities.get("nuclear_heat") if isinstance(quantities.get("nuclear_heat"), dict) else {}
    return heat.get("status") == "unsupported_channel"


def evaluate_pack_invariants(payloads: Iterable[Mapping[str, Any]]) -> Dict[str, Any]:
    rows = [payload for payload in payloads if isinstance(payload, Mapping) and payload]
    withheld = [payload for payload in rows if _is_withheld_payload(payload)]
    computed = [payload for payload in rows if not _is_withheld_payload(payload)]
    if not computed:
        return {
            "passed": True,
            "n_runs": 0,
            "n_failed_runs": 0,
            "n_withheld": len(withheld),
            "lenr_proved": False,
        }
    result = evaluate_campaign(list(computed))
    result["n_withheld"] = len(withheld)
    return result


def write_refreshed_pack(
    out_dir: Path,
    experiments: List[Dict[str, Any]],
    runs: List[Dict[str, Any]],
    *,
    preset: str,
    extra_manifest: Optional[Mapping[str, Any]] = None,
    invariant_payloads: Optional[Sequence[Mapping[str, Any]]] = None,
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "experiments.jsonl").write_text(
        "\n".join(json.dumps(row, default=str) for row in experiments) + ("\n" if experiments else ""),
        encoding="utf-8",
    )
    (out_dir / "theory_runs.jsonl").write_text(
        "\n".join(json.dumps(row, default=str) for row in runs) + ("\n" if runs else ""),
        encoding="utf-8",
    )
    histogram: Dict[str, int] = {}
    for run in runs:
        for rec in (run.get("theory_scores") or {}).values():
            if isinstance(rec, dict) and rec.get("claim_tier"):
                histogram[str(rec["claim_tier"])] = histogram.get(str(rec["claim_tier"]), 0) + 1
    invariants = evaluate_pack_invariants(invariant_payloads or [])
    if invariants.get("passed") is False:
        raise RuntimeError(f"campaign invariants failed for {preset}: {invariants.get('failed_run_indexes')}")
    source_counts: Dict[str, int] = {}
    for row in experiments:
        key = str(row.get("sourceClass") or "Campaign")
        source_counts[key] = source_counts.get(key, 0) + 1
    manifest = {
        "schema": PACK_SCHEMA,
        "disclaimer": DISCLAIMER,
        "lenr_proved": False,
        "empirical_claim_tiers_raised": False,
        "git_sha": _git_sha(),
        "preset": preset,
        "pack_revision": PACK_REVISION,
        "semantics_revision": SEMANTICS_REVISION,
        "n_experiments": len(experiments),
        "n_theory_runs": len(runs),
        "claim_tier_histogram": histogram,
        "source_class_counts": source_counts,
        "open_ids": list(OPEN_IDS),
        "campaign_invariants": _load_invariants(),
        "campaign_invariant_evaluation": {
            "passed": invariants.get("passed"),
            "n_runs": invariants.get("n_runs"),
            "n_failed_runs": invariants.get("n_failed_runs"),
            "n_withheld": invariants.get("n_withheld", 0),
        },
        "score_formula": "five_factor_gm_x_claim_tier",
        "frozen_predecessor": None,
    }
    if extra_manifest:
        manifest.update(dict(extra_manifest))
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return out_dir / "manifest.json"
