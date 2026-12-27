"""Named interval contract for collapse-proxy ranges.

An estimate and any attached band share quantity_id, model_id, and run_id.
Collapse Sobol ranges are conditional_proxy: they are not laboratory
measurements and they are not predictive intervals. coverage_evidence stays
empty until a registered holdout exists.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, Mapping, Optional

from app.core.config import settings

COLLAPSE_UQ_MODEL_ID = "collapse_uq.closed_form_sobol"
BUBBLE_LATTICE_MODEL_ID = "bubble_lattice_legacy"
HEADLINE_QUANTITY_ID = "bubble_lattice.electrolyte_adjusted_enhancement"
PROXY_TOTAL_QUANTITY_ID = "collapse_uq.mechanism.total"
DEFAULT_COLLAPSE_UQ_SEED = 20260808
COLLAPSE_UQ_ROUTE_DRAW_CAP = 256

INTERVAL_SCOPES = (
    "conditional_proxy",
    "solver_ensemble",
    "measurement",
    "held_out_prediction",
)

OBSERVABLE_QUANTITY_IDS = {
    "peak_temperature_k": "bubble_lattice.peak_temperature_k",
    "peak_pressure_pa": "bubble_lattice.peak_pressure_pa",
    "min_radius_um": "bubble_lattice.min_radius_um",
    "peak_field_v_m": "bubble_lattice.peak_field_v_m",
}

MECHANISM_QUANTITY_IDS = {
    "screening": "collapse_uq.mechanism.screening",
    "phonon": "collapse_uq.mechanism.phonon",
    "qed": "collapse_uq.mechanism.qed",
    "casimir": "collapse_uq.mechanism.casimir",
    "rydberg": "collapse_uq.mechanism.rydberg",
    "compression": "collapse_uq.mechanism.compression",
    "loading": "collapse_uq.mechanism.loading",
    "total": PROXY_TOTAL_QUANTITY_ID,
}


def resolve_collapse_uq_seed(seed: Optional[int]) -> int:
    """Blank seed records the documented collapse-UQ default."""
    return DEFAULT_COLLAPSE_UQ_SEED if seed is None else int(seed)


def collapse_uq_used_draws(requested_draws: int, *, route_cap: int = COLLAPSE_UQ_ROUTE_DRAW_CAP) -> int:
    """Effective collapse draws after the route cap and the sampler floor."""
    requested = int(requested_draws)
    capped = min(requested, int(route_cap))
    return int(max(16, min(capped, 4096)))


def bubble_lattice_run_id(payload: Mapping[str, Any]) -> str:
    """Stable id from the inputs this path actually consumes.

    Unused lattice metadata (defects, grain, roughness) is omitted so a
    perturbation of those fields does not invent a new calculation identity.
    """
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]
    return f"bubble-lattice-{digest}"


def used_bubble_lattice_identity_payload(
    *,
    initial_radius_um: float,
    driving_pressure_bar: float,
    frequency_khz: float,
    ambient_temperature_k: float,
    host_material: str,
    reactant: str,
    loading_ratio: float,
    electrolyte_family: str,
    electrolyte_species: Optional[str],
    electrolyte_molarity_mol_l: float,
    solvent_type: str,
    num_cycles: int,
    rate_mode: str,
    enhancement_pressure_choice: str,
    include_uncertainty: bool,
    uncertainty_samples: int,
    random_seed: Optional[int],
) -> Dict[str, Any]:
    return {
        "model_id": BUBBLE_LATTICE_MODEL_ID,
        "app_version": settings.APP_VERSION,
        "initial_radius_um": float(initial_radius_um),
        "driving_pressure_bar": float(driving_pressure_bar),
        "frequency_khz": float(frequency_khz),
        "ambient_temperature_k": float(ambient_temperature_k),
        "host_material": str(host_material),
        "reactant": str(reactant),
        "loading_ratio": float(loading_ratio),
        "electrolyte_family": str(electrolyte_family),
        "electrolyte_species": electrolyte_species,
        "electrolyte_molarity_mol_l": float(electrolyte_molarity_mol_l),
        "solvent_type": str(solvent_type),
        "num_cycles": int(num_cycles),
        "rate_mode": str(rate_mode),
        "enhancement_pressure_choice": str(enhancement_pressure_choice),
        "include_uncertainty": bool(include_uncertainty),
        "uncertainty_samples": int(uncertainty_samples),
        "random_seed": None if random_seed is None else int(random_seed),
    }


def quantity_identity(
    *,
    quantity_id: str,
    model_id: str,
    run_id: str,
    scope: str = "conditional_proxy",
) -> Dict[str, str]:
    if scope not in INTERVAL_SCOPES:
        raise ValueError(f"unsupported interval scope: {scope}")
    return {
        "quantity_id": quantity_id,
        "model_id": model_id,
        "run_id": run_id,
        "scope": scope,
    }


def collapse_proxy_contract_fields(
    *,
    quantity_id: str,
    run_id: str,
    requested_draws: int,
    used_draws: int,
    seed: int,
    model_id: str = COLLAPSE_UQ_MODEL_ID,
    omitted: Optional[list] = None,
) -> Dict[str, Any]:
    """Fields every collapse-proxy band must carry."""
    omitted_fields = list(omitted or [
        "electrolyte_adjustment",
        "ode_reintegration",
        "instrument_error",
        "model_form_error",
        "chemistry",
    ])
    return {
        **quantity_identity(
            quantity_id=quantity_id,
            model_id=model_id,
            run_id=run_id,
            scope="conditional_proxy",
        ),
        "conditioned_on": {
            "ode_compression_ratio": "point solve of the production bubble solver",
            "pressure_basis": "closed-form adiabatic mapping used by simulate_collapse",
            "chemistry": "not applied; proxy mechanism product omits the headline electrolyte multiplier",
            "policy_caps": "reporting ceilings on peak temperature and pressure",
        },
        "varied": [
            "screening_potential_ev",
            "compression_ratio",
            "polytropic_index",
        ],
        "omitted": omitted_fields,
        "requested_draws": int(requested_draws),
        "used_draws": int(used_draws),
        "seed": int(seed),
        "coverage_evidence": {},
        "interval_kind": "conditional_proxy",
        "joinable_to_headline_enhancement": quantity_id == HEADLINE_QUANTITY_ID,
    }


def attach_contract_to_summary(
    summary: Dict[str, Any],
    *,
    quantity_id: str,
    run_id: str,
    requested_draws: int,
    used_draws: int,
    seed: int,
    model_id: str = COLLAPSE_UQ_MODEL_ID,
) -> Dict[str, Any]:
    attached = dict(summary)
    attached.update(
        collapse_proxy_contract_fields(
            quantity_id=quantity_id,
            run_id=run_id,
            requested_draws=requested_draws,
            used_draws=used_draws,
            seed=seed,
            model_id=model_id,
        )
    )
    attached["joinable_to_headline_enhancement"] = False
    return attached


def collapse_observable_estimate_identity(
    *,
    quantity_key: str,
    run_id: str,
) -> Dict[str, Any]:
    """Point estimate identity that an attached collapse-proxy band must match."""
    identity = quantity_identity(
        quantity_id=OBSERVABLE_QUANTITY_IDS[quantity_key],
        model_id=BUBBLE_LATTICE_MODEL_ID,
        run_id=run_id,
        scope="conditional_proxy",
    )
    identity["coverage_evidence"] = {}
    return identity


def headline_quantity_identity(run_id: str) -> Dict[str, Any]:
    identity = quantity_identity(
        quantity_id=HEADLINE_QUANTITY_ID,
        model_id=BUBBLE_LATTICE_MODEL_ID,
        run_id=run_id,
        scope="conditional_proxy",
    )
    identity["has_attached_collapse_proxy_band"] = False
    identity["note"] = (
        "The electrolyte-adjusted headline factor is not "
        "collapse_uncertainty.mechanisms.total. Those two fields are different "
        "quantities and must not be joined."
    )
    identity["coverage_evidence"] = {}
    return identity
