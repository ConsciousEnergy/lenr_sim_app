"""Fixed conditions and honesty locks for the computational comparison table.

The table is a model comparison. It is not a posterior, a laboratory result,
or a claim-tier change. ``lenr_proved`` stays false.
"""
from __future__ import annotations

from typing import Any, Dict, Tuple

SCHEMA = "computational-comparison-table-v1"
KIND = "model_comparison"

# Two-level RP/KM refinement matches the solver-switch tests. The production
# bubble-lattice path is unchanged; this table is a diagnostic consumer.
HYDRO_REFINEMENT_LEVELS: Tuple[Dict[str, Any], ...] = (
    {"label": "coarse", "rtol": 1e-6, "max_step_periods": 1.0 / 200.0},
    {"label": "medium", "rtol": 1e-8, "max_step_periods": 1.0 / 2000.0},
)

NAMED_CONSISTENCY_EPSILON = 1.0
NAMED_CONSISTENCY_POWER_W = 1.0
NAMED_CONSISTENCY_SINK = "lattice"
FREQUENCY_SWEEP_HZ = (20_000.0, 40_000.0)

HONESTY_LOCKS: Dict[str, Any] = {
    "kind": KIND,
    "is_posterior": False,
    "is_laboratory_measurement": False,
    "changes_claim_tiers": False,
    "lenr_proved": False,
    "eq_open_stay_open": True,
    "rh_theta_scoring": False,
    "one_theory_module_is_not_the_result": True,
    "combined_enhancement_is_not_the_result": True,
    "group_winner_is_not_the_result": True,
    "excluded_inputs": ["/api/unified/compare", "/api/fitting"],
}

# Plan Phase 4 condition set. Ni-H uses the Unified Theory named preset.
# Copper stays unsupported until it has its own host properties.
COMPARISON_CONDITIONS: Tuple[Dict[str, Any], ...] = (
    {
        "id": "pd_d_ambient",
        "label": "Pd-D ambient",
        "host_material": "palladium",
        "reactant": "deuterium",
        "material_system": "palladium_deuterium",
        "temperature_k": 300.0,
        "loading_ratio": 0.9,
        "initial_radius_m": 10e-6,
        "driving_pressure_pa": 1.5e5,
        "frequency_hz": 20_000.0,
        "num_cycles": 2,
        "electrolyte_family": "li",
    },
    {
        "id": "pd_d_warm",
        "label": "Pd-D warm",
        "host_material": "palladium",
        "reactant": "deuterium",
        "material_system": "palladium_deuterium",
        "temperature_k": 380.0,
        "loading_ratio": 0.9,
        "initial_radius_m": 10e-6,
        "driving_pressure_pa": 1.5e5,
        "frequency_hz": 20_000.0,
        "num_cycles": 2,
        "electrolyte_family": "li",
    },
    {
        "id": "ni_h",
        "label": "Ni-H",
        "host_material": "nickel",
        "reactant": "hydrogen",
        "material_system": "nickel_hydrogen",
        "temperature_k": 500.0,
        "loading_ratio": 0.85,
        "initial_radius_m": 8.3e-6,
        "driving_pressure_pa": 2.0e5,
        "frequency_hz": 25_000.0,
        "num_cycles": 2,
        "electrolyte_family": "k",
    },
    {
        "id": "unloaded_control",
        "label": "Unloaded Pd-D control",
        "host_material": "palladium",
        "reactant": "deuterium",
        "material_system": "palladium_deuterium",
        "temperature_k": 300.0,
        "loading_ratio": 0.0,
        "initial_radius_m": 10e-6,
        "driving_pressure_pa": 1.5e5,
        "frequency_hz": 20_000.0,
        "num_cycles": 2,
        "electrolyte_family": "li",
    },
    {
        "id": "copper_control",
        "label": "Copper control",
        "host_material": "copper",
        "reactant": "hydrogen",
        "material_system": "copper_hydrogen",
        "temperature_k": 300.0,
        "loading_ratio": 0.9,
        "initial_radius_m": 10e-6,
        "driving_pressure_pa": 1.5e5,
        "frequency_hz": 20_000.0,
        "num_cycles": 2,
        "electrolyte_family": "li",
    },
)

KNOWN_OPEN_TESTS: Tuple[str, ...] = (
    "EQ-OPEN-MEV-01",
    "EQ-OPEN-RAD-01",
    "EQ-OPEN-RATE-01",
    "EQ-OPEN-EC-01",
    "EQ-OPEN-YIELD-01",
    "RP versus KM collapse extrema",
    "Production grid versus resolved collapse",
    "Langevin paper-benchmark rows",
    "EQPET paper-benchmark rows",
    "Assenbaum screening omitted on the named case",
    "S-factor extrapolation below 0.5 keV",
    "Rate-mode spread",
    "Different kinds of watts",
    "D4 Kasagi pairing remains pending",
    "D21 threshold coverage remains pending",
    "D12 screened-WKB comparison panel remains deferred",
)
