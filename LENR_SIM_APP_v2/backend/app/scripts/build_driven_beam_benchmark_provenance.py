"""Build F08 driven-beam MH benchmark provenance JSON (synthetic primary arrays).

Usage (from LENR_SIM_APP_v2/backend):
    python -m app.scripts.build_driven_beam_benchmark_provenance

Honesty: arrays are synthetic forward fixtures with a frozen generative model.
They are **not** digitized Nature / Nat Commun tables. DOIs are domain context
only. External-drive ≠ ambient-heat likelihood. No σ_Q. No enhancement-cap
inflation. lenr_proved stays false; EQ-OPEN-* stay OPEN.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List

from app.data.dataset_io import datasets_root
from app.data.driven_beam_benchmark import (
    DATASET_NAME,
    NORMALIZE_AT_KEV,
    SCHEMA,
    UNSCREENED_B_SQRT_KEV,
    UNSCREENED_S0_KEV_B,
    loading_relative_rate,
    normalized_unscreened_yield,
    primary_arrays_for_hash,
    sha256_hex,
)

logger = logging.getLogger(__name__)

DISCLAIMER = (
    "F08 driven-beam MH numerical benchmark provenance. Primary arrays are "
    "synthetic forward fixtures for held-out residual tests — not digitized "
    "publisher yield tables. Literature DOIs provide domain context only. "
    "External-drive data must not enter ambient-heat likelihood or inflate "
    "MAX_ENHANCEMENT_FACTOR. No fabricated calorimetric σ_Q. lenr_proved "
    "false; EQ-OPEN-* stay OPEN."
)


def _subkev_arrays() -> Dict[str, Any]:
    # Domain context from Nat Commun 2026 reported E_cm study window.
    energies = [0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.5]
    # Train on mid/high; hold out low-energy extremes + one mid point.
    split = [
        "held_out",
        "train",
        "train",
        "held_out",
        "train",
        "train",
        "held_out",
        "train",
        "train",
        "train",
    ]
    yields = [normalized_unscreened_yield(e) for e in energies]
    # Relative 1σ uncertainty envelope (synthetic; not publisher errors).
    unc = [0.15 if e < 1.0 else 0.08 if e < 3.0 else 0.05 for e in energies]
    return {
        "e_cm_keV": energies,
        "relative_yield": yields,
        "relative_uncertainty": unc,
        "split": split,
        "units": {
            "e_cm": "keV",
            "relative_yield": "normalized_to_Y(6.5keV)=1",
            "relative_uncertainty": "relative_1sigma_synthetic",
        },
    }


def _loading_arrays() -> Dict[str, Any]:
    loadings = [0.50, 0.60, 0.70, 0.80, 0.85, 0.90]
    split = ["train", "train", "held_out", "train", "held_out", "train"]
    rates = [loading_relative_rate(x) for x in loadings]
    unc = [0.10, 0.09, 0.08, 0.08, 0.07, 0.07]
    return {
        "loading_ratio": loadings,
        "relative_rate": rates,
        "relative_uncertainty": unc,
        "split": split,
        "units": {
            "loading_ratio": "atomic_D_per_metal",
            "relative_rate": "normalized_to_loading_0.5",
            "relative_uncertainty": "relative_1sigma_synthetic",
        },
    }


def _with_hash(arrays: Dict[str, Any]) -> str:
    return sha256_hex(
        {
            "e_cm_keV": arrays.get("e_cm_keV"),
            "loading_ratio": arrays.get("loading_ratio"),
            "relative_yield": arrays.get("relative_yield"),
            "relative_rate": arrays.get("relative_rate"),
            "relative_uncertainty": arrays.get("relative_uncertainty"),
            "split": arrays.get("split"),
            "units": arrays.get("units"),
        }
    )


def build_payload() -> Dict[str, Any]:
    subkev = _subkev_arrays()
    loading = _loading_arrays()
    benchmarks: List[Dict[str, Any]] = [
        {
            "benchmark_id": "f08-subkev-yield-synthetic-forward-v1",
            "paired_literature_id": "natcommun-2026-subkev-mh-yield-plateau",
            "origin": "synthetic_forward_fixture",
            "not_digitized_from_doi": True,
            "domain_context_doi": "10.1038/s41467-026-74421-1",
            "extraction_method": "synthetic_generative_model_v1",
            "license": "project_fixture_cc0_equivalent",
            "observable": "normalized_yield_vs_e_cm",
            "drive_regime": "external_beam_sub_keV",
            "usable_for_ambient_heat_likelihood": False,
            "usable_for_empirical_likelihood": False,
            "enhancement_cap_inflation_forbidden": True,
            "validity_domain": {
                "e_cm_keV": {"min": 0.25, "max": 6.5},
                "note": (
                    "Domain window matches the Nat Commun 2026 reported "
                    "center-of-mass study range used as context only; numeric "
                    "arrays are synthetic, not publisher tables."
                ),
            },
            "acquisition_conditions": {
                "regime": "external_beam",
                "material_context": "palladium_metal_hydride",
                "temperature_K_nominal": 300.0,
            },
            "frozen_model": {
                "id": "unscreened_constant_s_gamow_v1",
                "description": (
                    "Constant-S Gamow-like unscreened DD yield proxy, "
                    f"normalized so Y({NORMALIZE_AT_KEV} keV)=1."
                ),
                "parameters": {
                    "S0_keV_b": UNSCREENED_S0_KEV_B,
                    "b_Gamow_sqrt_keV": UNSCREENED_B_SQRT_KEV,
                    "normalize_at_keV": NORMALIZE_AT_KEV,
                },
                "label": "model_assumption_fixture",
            },
            "source_hash_sha256": _with_hash(subkev),
            "primary_arrays": subkev,
            "acceptance": {
                "held_out_max_abs_log10_residual": 1.0e-9,
                "criterion": (
                    "frozen generative model must reproduce synthetic held-out "
                    "points within machine tolerance; wrong model must fail"
                ),
            },
        },
        {
            "benchmark_id": "f08-loading-rate-synthetic-forward-v1",
            "paired_literature_id": "nature-2025-electrochemical-loading-dd",
            "origin": "synthetic_forward_fixture",
            "not_digitized_from_doi": True,
            "domain_context_doi": "10.1038/s41586-025-09042-7",
            "extraction_method": "synthetic_generative_model_v1",
            "license": "project_fixture_cc0_equivalent",
            "observable": "relative_rate_vs_loading",
            "drive_regime": "external_drive_with_electrochemical_loading",
            "usable_for_ambient_heat_likelihood": False,
            "usable_for_empirical_likelihood": False,
            "enhancement_cap_inflation_forbidden": True,
            "validity_domain": {
                "loading_ratio": {"min": 0.5, "max": 0.9},
                "note": (
                    "Loading domain is a synthetic fixture span inspired by "
                    "driven electrochemical-loading context; not a publisher "
                    "digitization."
                ),
            },
            "acquisition_conditions": {
                "regime": "external_drive_with_electrochemical_loading",
                "material_context": "palladium",
                "temperature_K_nominal": 300.0,
            },
            "frozen_model": {
                "id": "loading_quadratic_v1",
                "description": "Synthetic quadratic relative-rate vs loading.",
                "parameters": {"form": "1 + 2.5*(x-0.5)^2"},
                "label": "model_assumption_fixture",
            },
            "source_hash_sha256": _with_hash(loading),
            "primary_arrays": loading,
            "acceptance": {
                "held_out_max_abs_log10_residual": 1.0e-9,
                "criterion": (
                    "frozen generative model must reproduce synthetic held-out "
                    "points within machine tolerance; wrong model must fail"
                ),
            },
        },
    ]
    # Sanity: hashes match helper used at runtime.
    for row in benchmarks:
        digest = sha256_hex(primary_arrays_for_hash(row))
        if digest != row["source_hash_sha256"]:
            raise RuntimeError(f"hash mismatch while building {row['benchmark_id']}")

    return {
        "schema": SCHEMA,
        "id": "driven_beam_mh_benchmark_provenance.v1",
        "review_finding": "F08",
        "anchor_date": "2026-12-09",
        "companion_of": "literature_driven_beam_mh.v1",
        "disclaimer": DISCLAIMER,
        "lenr_proved": False,
        "usable_for_ambient_heat_likelihood": False,
        "enhancement_cap_inflation_forbidden": True,
        "thermal_governance_ceiling": 1e5,
        "note": (
            "Upgrade cite-gated F08 pack to numerical benchmark provenance: "
            "primary arrays + source hash + domain + uncertainties + held-out "
            "residuals. Synthetic fixtures only until licensed publisher tables "
            "are ingested under F13 attestation."
        ),
        "benchmarks": benchmarks,
    }


def write_payload(payload: Dict[str, Any]) -> Path:
    out = datasets_root() / DATASET_NAME
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return out


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    path = write_payload(build_payload())
    logger.info("Wrote %s", path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
