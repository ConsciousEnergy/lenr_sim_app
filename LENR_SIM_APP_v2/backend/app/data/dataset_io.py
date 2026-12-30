"""Load versioned JSON application datasets under LENR_SIM_APP_v2/datasets/."""

from __future__ import annotations

import json
import uuid
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List

SCHEMA = "lenr-app-dataset-v1"
BASELINE_NS = uuid.UUID("6ba7b810-9dad-11d1-80b4-00c04fd430c8")


def datasets_root() -> Path:
    """Return LENR_SIM_APP_v2/datasets, walking parents if layout differs."""
    here = Path(__file__).resolve()
    direct = here.parents[3] / "datasets"
    marker = "literature_baselines.v1.json"
    if (direct / marker).is_file():
        return direct
    for parent in here.parents:
        for candidate in (
            parent / "LENR_SIM_APP_v2" / "datasets",
            parent / "datasets",
        ):
            if (candidate / marker).is_file():
                return candidate
    raise FileNotFoundError(
        "Could not locate LENR_SIM_APP_v2/datasets/literature_baselines.v1.json"
    )


def load_dataset(name: str) -> Dict[str, Any]:
    """Load one JSON dataset file (``name`` includes the .json suffix)."""
    path = datasets_root() / name
    with path.open(encoding="utf-8") as handle:
        payload = json.load(handle)
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def stable_baseline_id(literature_id: str) -> str:
    """Deterministic UUID so seeds do not change on every process start."""
    return str(uuid.uuid5(BASELINE_NS, f"lenr-baseline:{literature_id}"))


@lru_cache(maxsize=8)
def literature_baselines() -> Dict[str, Any]:
    return load_dataset("literature_baselines.v1.json")


@lru_cache(maxsize=8)
def literature_baselines_holdout_source() -> Dict[str, Any]:
    """Frozen scoring inputs for the holdout split (pinned before provenance edits)."""
    return load_dataset("literature_baselines.holdout_source.v1.json")


@lru_cache(maxsize=8)
def screening_priors() -> Dict[str, Any]:
    return load_dataset("screening_priors.v1.json")


@lru_cache(maxsize=8)
def literature_acquisition() -> Dict[str, Any]:
    """Fixed acquisition queue outcomes: acquired, unavailable, or rejected."""
    return load_dataset("literature_acquisition.v1.json")


@lru_cache(maxsize=8)
def literature_prospective() -> Dict[str, Any]:
    """Prospective literature rows. Not part of the frozen holdout or the 26-row corpus."""
    return load_dataset("literature_prospective.v1.json")


@lru_cache(maxsize=8)
def screening_measured() -> Dict[str, Any]:
    """Measured accelerator Ue observations. Does not replace engine screening priors."""
    return load_dataset("screening_measured.v1.json")


@lru_cache(maxsize=8)
def parkhomov_curated() -> Dict[str, Any]:
    return load_dataset("parkhomov_curated.v1.json")


@lru_cache(maxsize=8)
def open_question_register() -> Dict[str, Any]:
    return load_dataset("open_question_register.v1.json")


@lru_cache(maxsize=8)
def testable_predictions() -> Dict[str, Any]:
    return load_dataset("testable_predictions.v1.json")


@lru_cache(maxsize=8)
def experiment_coverage() -> Dict[str, Any]:
    """Laboratory experiment coverage matrix (Phase 5). Read-only."""
    return load_dataset("experiment_coverage.v1.json")


@lru_cache(maxsize=8)
def literature_iccf27() -> Dict[str, Any]:
    return load_dataset("literature_iccf27.v1.json")


@lru_cache(maxsize=8)
def literature_exploratory_moe() -> Dict[str, Any]:
    return load_dataset("literature_exploratory_moe.v1.json")


@lru_cache(maxsize=8)
def literature_driven_beam_mh() -> Dict[str, Any]:
    return load_dataset("literature_driven_beam_mh.v1.json")


@lru_cache(maxsize=8)
def driven_beam_mh_benchmark_provenance() -> Dict[str, Any]:
    """F08 numerical benchmark provenance (synthetic primary arrays + hashes)."""
    return load_dataset("driven_beam_mh_benchmark_provenance.v1.json")


def iccf27_literature_records() -> List[Dict[str, Any]]:
    records = literature_iccf27().get("records") or []
    if not isinstance(records, list):
        raise ValueError("literature_iccf27.v1.json records must be a list")
    return records


def exploratory_moe_literature_records() -> List[Dict[str, Any]]:
    """Exploratory instrument-precision companions (never discovery-grade)."""
    records = literature_exploratory_moe().get("records") or []
    if not isinstance(records, list):
        raise ValueError("literature_exploratory_moe.v1.json records must be a list")
    return records


def driven_beam_mh_literature_records() -> List[Dict[str, Any]]:
    """F08 driven-beam MH cite-gates + no-drive null (never discovery σ_Q)."""
    records = literature_driven_beam_mh().get("records") or []
    if not isinstance(records, list):
        raise ValueError("literature_driven_beam_mh.v1.json records must be a list")
    return records


def curated_literature_corpus_records() -> List[Dict[str, Any]]:
    """Locked baselines + ICCF-27 + exploratory MoE companions (governed corpus).

    Driven-beam MH (F08) stays on ``driven_beam_mh_literature_records`` — it is
    a separate cite-gated benchmark track, not calorimetry MoE discovery corpus
    and must not enter ambient-heat likelihood.
    """
    return (
        list(literature_records())
        + list(iccf27_literature_records())
        + list(exploratory_moe_literature_records())
    )


def prospective_literature_records() -> List[Dict[str, Any]]:
    records = literature_prospective().get("records") or []
    if not isinstance(records, list):
        raise ValueError("literature_prospective.v1.json records must be a list")
    return records


def literature_records() -> List[Dict[str, Any]]:
    records = literature_baselines().get("records") or []
    if not isinstance(records, list):
        raise ValueError("literature_baselines.v1.json records must be a list")
    return records
