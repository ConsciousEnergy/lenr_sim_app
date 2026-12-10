"""F08 driven-beam benchmark provenance helpers.

Primary arrays are **synthetic forward fixtures** with a frozen generative
model — not digitized Nature / Nat Commun yield tables. Literature DOIs supply
domain context only. External-drive rows must never enter ambient-heat
likelihood or inflate thermal enhancement caps.
"""

from __future__ import annotations

import hashlib
import json
import math
from functools import lru_cache
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from app.data.dataset_io import load_dataset

SCHEMA = "lenr-driven-beam-benchmark-provenance-v1"
DATASET_NAME = "driven_beam_mh_benchmark_provenance.v1.json"

# Gamow-like unscreened DD yield proxy (model assumption; fixture only).
UNSCREENED_S0_KEV_B = 55.0
UNSCREENED_B_SQRT_KEV = 31.4
NORMALIZE_AT_KEV = 6.5

EXTERNAL_DRIVE_TOKENS = (
    "external",
    "external_drive",
    "external_beam",
    "external_drive_with_electrochemical_loading",
    "external_beam_sub_keV",
    "accelerator_driven",
)


def _as_mapping(value: Any) -> Dict[str, Any]:
    return dict(value) if isinstance(value, Mapping) else {}


def canonical_json_bytes(payload: Any) -> bytes:
    """Stable UTF-8 JSON for hashing (sorted keys, no insignificant whitespace)."""
    return json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")


def sha256_hex(payload: Any) -> str:
    return hashlib.sha256(canonical_json_bytes(payload)).hexdigest()


def unscreened_yield_proxy(e_cm_keV: float) -> float:
    """Relative unscreened yield proxy Y(E) ∝ (S0/E) exp(-b/√E)."""
    if e_cm_keV <= 0.0:
        return 0.0
    return (UNSCREENED_S0_KEV_B / e_cm_keV) * math.exp(
        -UNSCREENED_B_SQRT_KEV / math.sqrt(e_cm_keV)
    )


def normalized_unscreened_yield(e_cm_keV: float) -> float:
    """Normalize so Y(NORMALIZE_AT_KEV) == 1."""
    ref = unscreened_yield_proxy(NORMALIZE_AT_KEV)
    if ref <= 0.0:
        raise RuntimeError("unscreened reference at normalize energy must be > 0")
    return unscreened_yield_proxy(e_cm_keV) / ref


def loading_relative_rate(loading_ratio: float) -> float:
    """Synthetic relative rate vs loading (Nature 2025 domain context only)."""
    # Smooth monotone synthetic: 1 at x=0.5, rising toward high loading.
    x = max(0.0, min(1.0, float(loading_ratio)))
    return 1.0 + 2.5 * ((x - 0.5) ** 2)


@lru_cache(maxsize=4)
def driven_beam_benchmark_provenance() -> Dict[str, Any]:
    payload = load_dataset(DATASET_NAME)
    if payload.get("schema") != SCHEMA:
        raise ValueError(f"{DATASET_NAME} must use schema {SCHEMA}")
    return payload


def list_benchmarks() -> List[Dict[str, Any]]:
    rows = driven_beam_benchmark_provenance().get("benchmarks") or []
    if not isinstance(rows, list):
        raise ValueError(f"{DATASET_NAME} benchmarks must be a list")
    return list(rows)


def get_benchmark(benchmark_id: str) -> Dict[str, Any]:
    for row in list_benchmarks():
        if row.get("benchmark_id") == benchmark_id:
            return dict(row)
    raise KeyError(f"unknown driven-beam benchmark_id: {benchmark_id}")


def primary_arrays_for_hash(benchmark: Mapping[str, Any]) -> Dict[str, Any]:
    """Subset of primary arrays that enter the source hash."""
    arrays = _as_mapping(benchmark.get("primary_arrays"))
    return {
        "e_cm_keV": arrays.get("e_cm_keV"),
        "loading_ratio": arrays.get("loading_ratio"),
        "relative_yield": arrays.get("relative_yield"),
        "relative_rate": arrays.get("relative_rate"),
        "relative_uncertainty": arrays.get("relative_uncertainty"),
        "split": arrays.get("split"),
        "units": arrays.get("units"),
    }


def verify_source_hash(benchmark: Mapping[str, Any]) -> str:
    """Recompute sha256 of primary arrays; raise if it disagrees with the file."""
    expected = str(benchmark.get("source_hash_sha256") or "")
    digest = sha256_hex(primary_arrays_for_hash(benchmark))
    if not expected or digest != expected:
        raise ValueError(
            f"source_hash mismatch for {benchmark.get('benchmark_id')}: "
            f"file={expected!r} computed={digest!r}"
        )
    return digest


def drive_regime_of(record: Mapping[str, Any]) -> Optional[str]:
    params = _as_mapping(record.get("parameters") or record.get("parameters_json"))
    results = _as_mapping(record.get("results") or record.get("results_json"))
    raw = (
        params.get("drive_regime")
        or results.get("drive_regime")
        or record.get("drive_regime")
    )
    return str(raw) if raw is not None else None


def is_external_drive_regime(record: Mapping[str, Any]) -> bool:
    """True for externally driven beam / loading regimes (not ambient)."""
    drive = drive_regime_of(record)
    if drive is None:
        return False
    token = drive.strip()
    if token in EXTERNAL_DRIVE_TOKENS:
        return True
    return token.startswith("external")


def usable_for_ambient_heat_likelihood(record: Mapping[str, Any]) -> bool:
    """External-drive ≠ ambient-heat: refuse driven-beam EMP for heat likelihood."""
    if is_external_drive_regime(record):
        return False
    provenance = _as_mapping(record.get("benchmark_provenance"))
    if provenance.get("usable_for_ambient_heat_likelihood") is False:
        return False
    params = _as_mapping(record.get("parameters") or record.get("parameters_json"))
    if params.get("usable_for_ambient_heat_likelihood") is False:
        return False
    results = _as_mapping(record.get("results") or record.get("results_json"))
    if results.get("usable_for_ambient_heat_likelihood") is False:
        return False
    if results.get("spontaneous_ambient_claim") is False and is_external_drive_regime(
        record
    ):
        return False
    # Corpus / pack tag for F08 track.
    if str(results.get("review_finding") or params.get("review_finding") or "") == "F08":
        if is_external_drive_regime(record) or drive_regime_of(record) == "no_drive":
            return False
    return True


def point_indices(split: Sequence[str], role: str) -> List[int]:
    return [i for i, label in enumerate(split) if label == role]


def held_out_residuals(
    benchmark: Mapping[str, Any],
    *,
    model: Optional[str] = None,
) -> List[Dict[str, float]]:
    """Independently recompute held-out residuals against a frozen model.

    Residuals are log10(observed / model). The committed primary arrays are the
    generative truth for the matching model; a wrong model must fail acceptance.
    """
    arrays = _as_mapping(benchmark.get("primary_arrays"))
    split = list(arrays.get("split") or [])
    held = point_indices(split, "held_out")
    if not held:
        raise ValueError(f"{benchmark.get('benchmark_id')} has no held_out points")

    frozen = _as_mapping(benchmark.get("frozen_model"))
    model_id = model or str(frozen.get("id") or "")
    observable = str(benchmark.get("observable") or "")
    out: List[Dict[str, float]] = []

    if observable == "normalized_yield_vs_e_cm":
        energies = list(arrays.get("e_cm_keV") or [])
        observed = list(arrays.get("relative_yield") or [])
        for i in held:
            e = float(energies[i])
            y_obs = float(observed[i])
            if model_id == "unscreened_constant_s_gamow_v1":
                y_model = normalized_unscreened_yield(e)
            elif model_id == "wrong_flat_unity_v1":
                y_model = 1.0
            else:
                raise KeyError(f"unknown frozen model: {model_id}")
            if y_obs <= 0.0 or y_model <= 0.0:
                raise ValueError("yield residuals require positive values")
            residual = math.log10(y_obs / y_model)
            out.append(
                {
                    "index": float(i),
                    "e_cm_keV": e,
                    "observed": y_obs,
                    "model": y_model,
                    "log10_residual": residual,
                }
            )
        return out

    if observable == "relative_rate_vs_loading":
        loadings = list(arrays.get("loading_ratio") or [])
        observed = list(arrays.get("relative_rate") or [])
        for i in held:
            x = float(loadings[i])
            y_obs = float(observed[i])
            if model_id == "loading_quadratic_v1":
                y_model = loading_relative_rate(x)
            elif model_id == "wrong_flat_unity_v1":
                y_model = 1.0
            else:
                raise KeyError(f"unknown frozen model: {model_id}")
            if y_obs <= 0.0 or y_model <= 0.0:
                raise ValueError("rate residuals require positive values")
            residual = math.log10(y_obs / y_model)
            out.append(
                {
                    "index": float(i),
                    "loading_ratio": x,
                    "observed": y_obs,
                    "model": y_model,
                    "log10_residual": residual,
                }
            )
        return out

    raise ValueError(f"unsupported observable for residuals: {observable}")


def acceptance_holds(
    benchmark: Mapping[str, Any],
    *,
    model: Optional[str] = None,
) -> Tuple[bool, List[Dict[str, float]]]:
    """Evaluate predeclared held-out acceptance on independently computed residuals."""
    acceptance = _as_mapping(benchmark.get("acceptance"))
    frozen = _as_mapping(benchmark.get("frozen_model"))
    model_id = model or str(frozen.get("id") or "")
    tol = float(acceptance.get("held_out_max_abs_log10_residual") or 0.0)
    residuals = held_out_residuals(benchmark, model=model_id)
    ok = all(abs(float(row["log10_residual"])) <= tol for row in residuals)
    return ok, residuals


def refuse_ambient_heat_from_external_drive(
    records: Iterable[Mapping[str, Any]],
) -> List[Dict[str, Any]]:
    """Filter helper: drop external-drive / F08 rows from ambient-heat likelihood."""
    return [dict(row) for row in records if usable_for_ambient_heat_likelihood(row)]


__all__ = [
    "SCHEMA",
    "DATASET_NAME",
    "acceptance_holds",
    "driven_beam_benchmark_provenance",
    "get_benchmark",
    "held_out_residuals",
    "is_external_drive_regime",
    "list_benchmarks",
    "loading_relative_rate",
    "normalized_unscreened_yield",
    "primary_arrays_for_hash",
    "refuse_ambient_heat_from_external_drive",
    "sha256_hex",
    "unscreened_yield_proxy",
    "usable_for_ambient_heat_likelihood",
    "verify_source_hash",
]
