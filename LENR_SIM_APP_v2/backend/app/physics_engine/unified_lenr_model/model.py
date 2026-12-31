"""
Core UnifiedLENRModel class - comprehensive LENR physics model.
"""
import numpy as np
import logging
import time
from typing import Dict, Any, Optional, List, Tuple

from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR
from app.physics_engine.rate_availability import serialized_rate_per_m3_s
from app.physics_engine.coupled_heat_he import couple_pipeline_heat_he
from app.physics_engine.heating_mode import resolve_heating_mode
from app.physics_engine.scientific_guardrails import (
    build_observables_bridge,
    build_uncertainty_interval,
    compute_electrolyte_activity_multiplier,
)

from .config import (
    SimulationConfig,
    EnhancementResult,
    UnifiedSimulationResult,
    MaterialProperties,
    ReactantProperties,
)
from .screening import calculate_electron_screening
from .cross_sections import calculate_tunneling_probability
from .rate_evaluator import evaluate_point, legacy_observable_point
from . import enhancements

logger = logging.getLogger(__name__)


def _observable_rate_provenance(result) -> Dict[str, Any]:
    """Model ID, log10 rate and status of ``observables.reaction_rate`` (Review 03 P1-06)."""
    provenance = result.provenance
    return {
        "observable": "observables.reaction_rate",
        "model_id": result.model.get("model_id"),
        "model": dict(result.model),
        "claim_tier": result.claim_tier,
        "rate_status": result.rate_status,
        "rate_per_m3_s": serialized_rate_per_m3_s(
            {
                "rate_status": result.rate_status,
                "rate_per_m3_s": result.rate_per_m3_s,
                "provenance": provenance,
            }
        ),
        "log10_rate_per_m3_s": provenance.get("log10_rate_per_m3_s"),
        "rate_value_status": provenance.get("rate_value_status"),
        "energy_distribution": provenance.get("energy_distribution"),
        "enhancement": provenance.get("enhancement"),
        "screening_shift_eV": provenance.get("screening_shift_eV"),
        "s_factor_range_status": provenance.get("s_factor_range_status"),
        "s_factor_extrapolated": provenance.get("s_factor_extrapolated"),
        "units": "reactions_per_m3_per_s",
    }


class UnifiedLENRModel:
    """
    Comprehensive LENR physics model implementing unified theoretical framework.
    Integrates mechanisms from the paper Sections 2.1-2.8.
    """
    def __init__(self, config: Optional[SimulationConfig] = None):
        self.config = config or SimulationConfig()
        if self.config.random_seed is not None:
            np.random.seed(self.config.random_seed)
            logger.info("Random seed set to %s for reproducibility", self.config.random_seed)
        self._enhancement_cache = {}
        self._cache_key = None
        self._last_pipeline_result = None
        logger.info("UnifiedLENRModel initialized with %s-%s system",
            self.config.host_material.name, self.config.reactant.name)

    def _get_cache_key(self) -> str:
        if self._cache_key is None:
            key_parts = (
                self.config.host_material.name,
                self.config.reactant.name,
                round(self.config.temperature, 2),
                round(self.config.pressure, 2),
                round(self.config.electric_field, 2),
                round(self.config.loading_ratio, 4),
                round(self.config.defect_density, 2),
                round(self.config.surface_roughness, 12),
                self.config.enable_screening,
                self.config.enable_qed,
                self.config.enable_casimir,
                self.config.enable_coherence,
                self.config.enable_bubble_dynamics,
                self.config.enable_rydberg,
                self.config.use_theory_pipeline,
                tuple(sorted(self.config.enabled_theories)) if self.config.enabled_theories else None,
                self.config.electrolyte_family,
                self.config.electrolyte_species,
                round(self.config.electrolyte_molarity_mol_l, 4),
                self.config.letts_laser,
                self.config.acoustic_drive,
                self.config.heating_mode,
                self.config.radiant_calorimetry,
                self.config.multilayer_stack,
                self.config.h2_absorb_pressure_pa,
                self.config.p_joule_watts,
                self.config.p_resistive_watts,
                self.config.p_photonic_watts,
            )
            self._cache_key = str(hash(key_parts))
        return self._cache_key

    @property
    def last_pipeline_result(self):
        return self._last_pipeline_result

    def run_simulation(self) -> UnifiedSimulationResult:
        start_time = time.time()
        enhancements_list = self._calculate_all_enhancements()
        total_enhancement = self._combine_enhancements(enhancements_list)
        thresholds = self._check_thresholds()
        tunneling_prob = calculate_tunneling_probability(self.config, total_enhancement)
        # Rate uses Gamow-free f_enh. On the legacy path, screening enters once
        # via σ(E+U_e) from cited screening_data; Electron Screening is excluded
        # from the f product below to avoid Assenbaum × (E+U_e) double-count.
        screening_kev = 0.0
        if not self.config.use_theory_pipeline:
            from .screening_data import get_screening_potential
            screening_kev = get_screening_potential(
                self.config.host_material.name
            ) / 1000.0
        rate_result = evaluate_point(
            self.config,
            legacy_observable_point(
                self.config,
                enhancement=total_enhancement,
                screening_shift_ev=1000.0 * screening_kev,
                pipeline=self.config.use_theory_pipeline,
            ),
        )
        reaction_rate = float(rate_result.rate_per_m3_s)
        volumetric_heat = self._calculate_excess_heat(reaction_rate)
        volumetric_he4 = self._calculate_helium4_rate(reaction_rate)
        volumetric_neutron = self._calculate_neutron_rate(reaction_rate)
        heating_mode = self._resolve_heating_mode()
        pipeline_energy = None
        letts_applicable = None
        if (
            self.config.use_theory_pipeline
            and self._last_pipeline_result is not None
        ):
            pipeline_energy = float(self._last_pipeline_result.total_energy_watts)
            letts_applicable = any(
                getattr(c, "theory_id", "") == "letts_laser" and bool(c.is_applicable)
                for c in (self._last_pipeline_result.contributions or [])
            )
        coupled = couple_pipeline_heat_he(
            pipeline_total_energy_watts=pipeline_energy,
            volumetric_excess_heat_watts=volumetric_heat,
            volumetric_helium4_rate=volumetric_he4,
            volumetric_neutron_rate=volumetric_neutron,
            heating_mode=heating_mode,
            letts_applicable=letts_applicable,
        )
        excess_heat = float(coupled["excess_heat_watts"])
        helium4_rate = float(coupled["helium4_rate"])
        neutron_rate = float(coupled["neutron_rate"])
        time_points, heat_output, enhancement_history = self._generate_time_series(
            excess_heat, total_enhancement)
        confidence = self._calculate_confidence(thresholds, enhancements_list)
        computation_time = time.time() - start_time
        uncertainty_interval = build_uncertainty_interval(confidence)
        falsification_conditions = [
            "Invalid if excess_heat_watts does not remain within the uncertainty-supported regime.",
            "Invalid if electrolyte parameters are outside validated range without confidence penalty.",
            "Coupled heat/He is model_output only; never treat as discovery-grade or EQ-OPEN discharge.",
        ]
        observables_bridge = build_observables_bridge(
            total_energy_watts=excess_heat,
            expected_he4_rate_per_s=helium4_rate,
            heating_mode=heating_mode,
            coupled_heat_he=coupled["bridge"],
        )
        observables_bridge["time_series_kind"] = "schematic"
        observables_bridge["legacy_heat_is_scenario"] = True
        observables_bridge["volumetric_heat_basis"] = self._volumetric_heat_basis()
        return UnifiedSimulationResult(
            total_enhancement=total_enhancement,
            enhancement_breakdown=enhancements_list,
            excess_heat_watts=excess_heat,
            tunneling_probability=tunneling_prob,
            reaction_rate=reaction_rate,
            reaction_rate_model=_observable_rate_provenance(rate_result),
            helium4_rate=helium4_rate,
            neutron_rate=neutron_rate,
            thresholds_met=thresholds,
            time_points=time_points,
            heat_output=heat_output,
            enhancement_history=enhancement_history,
            confidence=confidence,
            uncertainty_interval=uncertainty_interval,
            falsification_conditions=falsification_conditions,
            observables_bridge=observables_bridge,
            config=self.config,
            computation_time=computation_time,
        )

    def _calculate_all_enhancements(self) -> List[EnhancementResult]:
        cache_key = self._get_cache_key()
        if cache_key in self._enhancement_cache:
            logger.debug("Using cached enhancement results")
            return self._enhancement_cache[cache_key]
        if self.config.use_theory_pipeline:
            enhancements_list = self._calculate_enhancements_via_pipeline()
        else:
            enhancements_list = enhancements.calculate_enhancements_legacy(self.config)
        if len(self._enhancement_cache) > 100:
            oldest_key = next(iter(self._enhancement_cache))
            del self._enhancement_cache[oldest_key]
        self._enhancement_cache[cache_key] = enhancements_list
        return enhancements_list

    def _calculate_enhancements_via_pipeline(self) -> List[EnhancementResult]:
        from app.physics_engine.theory_pipeline import get_default_pipeline
        pipeline = get_default_pipeline()
        surface_roughness_nm = self.config.surface_roughness * 1e9
        gap_width_nm = max(0.5, surface_roughness_nm)
        conditions = {
            "temperature": self.config.temperature,
            "pressure": self.config.pressure,
            "electric_field": self.config.electric_field,
            "loading_ratio": self.config.loading_ratio,
            "defect_density": self.config.defect_density,
            "grain_size": self.config.grain_size,
            "surface_roughness": self.config.surface_roughness,
            "electron_density": self.config.host_material.electron_density,
            "debye_temperature": self.config.host_material.debye_temperature,
            "lattice_constant": self.config.host_material.lattice_constant,
            "atomic_mass": float(self.config.reactant.atomic_mass),
            "atomic_number": float(self.config.reactant.atomic_number),
            "gap_width_nm": gap_width_nm,
            "crack_width_nm": gap_width_nm,
            "electrolyte_family": self.config.electrolyte_family,
            "electrolyte_species": self.config.electrolyte_species,
            "electrolyte_molarity_mol_l": self.config.electrolyte_molarity_mol_l,
            "host_material": (self.config.host_material.name or "palladium").lower().replace(" ", "_"),
            "host_lattice_constant_m": float(self.config.host_material.lattice_constant),
            "host_debye_temperature_k": float(self.config.host_material.debye_temperature),
            "host_atomic_number": float(self.config.host_material.atomic_number),
            "host_atomic_mass": float(self.config.host_material.atomic_mass),
            "material_system": (
                f"{(self.config.host_material.name or 'palladium').lower().replace(' ', '_')}"
                f"_{(self.config.reactant.name or 'deuterium').lower()}"
            ),
            "pressure_quantity": self.config.pressure_quantity or "unspecified_ambient",
        }
        from app.physics_engine.unified_lenr_model.host_support import (
            module_allowed_on_host,
            route_pressure_conditions,
        )

        conditions = route_pressure_conditions(conditions)
        enabled = self.config.enabled_theories
        if enabled is None:
            enabled = list(pipeline.registered_ids)
        enabled = [
            theory_id
            for theory_id in enabled
            if module_allowed_on_host(theory_id, conditions.get("host_material"))
        ]
        if self.config.beam_energy_kev is not None:
            conditions["beam_energy_kev"] = float(self.config.beam_energy_kev)
        if self.config.molecular_beam_species:
            conditions["molecular_beam_species"] = self.config.molecular_beam_species
        if self.config.h2_absorb_pressure_pa is not None:
            conditions["h2_absorb_pressure_pa"] = float(self.config.h2_absorb_pressure_pa)
        conditions["radiant_calorimetry"] = 1.0 if self.config.radiant_calorimetry else 0.0
        if self.config.multilayer_stack:
            conditions["multilayer_stack"] = str(self.config.multilayer_stack)
        if self.config.desorption_heater_voltage_v is not None:
            conditions["desorption_heater_voltage_v"] = float(
                self.config.desorption_heater_voltage_v
            )
        conditions["letts_laser"] = 1.0 if self.config.letts_laser else 0.0
        conditions["acoustic_drive"] = 1.0 if self.config.acoustic_drive else 0.0
        if self.config.heating_mode:
            conditions["heating_mode"] = self.config.heating_mode
        if self.config.p_joule_watts is not None:
            conditions["P_joule"] = float(self.config.p_joule_watts)
        if self.config.p_resistive_watts is not None:
            conditions["P_resistive"] = float(self.config.p_resistive_watts)
        if self.config.p_photonic_watts is not None:
            conditions["P_photonic"] = float(self.config.p_photonic_watts)
        pipeline_result = pipeline.run(
            conditions=conditions,
            enabled_theories=enabled,
            theory_configs=self.config.theory_configs,
        )
        self._last_pipeline_result = pipeline_result
        enhancements_list = []
        for contrib in pipeline_result.contributions:
            if not contrib.is_applicable:
                continue
            enhancements_list.append(EnhancementResult(
                name=contrib.theory_name,
                value=contrib.enhancement_factor,
                threshold_met=contrib.confidence > 0.5,
                equation=f"TheoryPipeline/{contrib.theory_id}",
                parameters=contrib.parameters_used,
                category="primary" if contrib.confidence > 0.3 else "secondary",
            ))
        logger.info("TheoryPipeline returned %d applicable contributions", len(enhancements_list))
        return enhancements_list

    def _combine_enhancements(self, enhancements_list: List[EnhancementResult]) -> float:
        # Prefer the pipeline's already-composed product when that path ran
        # (avoids rebuilding/over-stacking multipliers from contribution list).
        if (
            self.config.use_theory_pipeline
            and self._last_pipeline_result is not None
        ):
            alkali_multiplier = self._compute_alkali_activity_multiplier()
            return min(
                float(self._last_pipeline_result.combined_enhancement) * alkali_multiplier,
                MAX_ENHANCEMENT_FACTOR,
            )
        if not enhancements_list:
            return 1.0
        # Bubble collapse: cavitation diagnostic (paper §3.2).
        # Electron Screening: Assenbaum ratio — screening enters σ(E+U_e) on
        # the legacy rate path instead (see run_simulation).
        _non_nuclear = {"Bubble Collapse", "Electron Screening"}
        rate_factors = [e for e in enhancements_list if e.name not in _non_nuclear]
        primary = [e for e in rate_factors if e.category == "primary"]
        secondary = [e for e in rate_factors if e.category == "secondary"]
        primary_product = np.prod([e.value for e in primary]) if primary else 1.0
        if secondary:
            secondary_contribution = np.exp(np.mean(np.log([e.value for e in secondary])))
        else:
            secondary_contribution = 1.0
        alkali_multiplier = self._compute_alkali_activity_multiplier()
        return min(primary_product * secondary_contribution * alkali_multiplier, MAX_ENHANCEMENT_FACTOR)

    def _compute_alkali_activity_multiplier(self) -> float:
        """
        Bounded electrolyte/alkali modifier for electrochemical boundary conditions.
        """
        return compute_electrolyte_activity_multiplier(
            self.config.electrolyte_family,
            self.config.electrolyte_molarity_mol_l,
            self.config.electrolyte_species,
        )

    def _resolve_heating_mode(self) -> str:
        """Resolve joule / resistive / photonic / radiant from config + flags."""
        bag: Dict[str, Any] = {
            "letts_laser": self.config.letts_laser,
            "radiant_calorimetry": self.config.radiant_calorimetry,
        }
        if self.config.heating_mode:
            bag["heating_mode"] = self.config.heating_mode
        if self.config.p_joule_watts is not None:
            bag["P_joule"] = float(self.config.p_joule_watts)
        if self.config.p_resistive_watts is not None:
            bag["P_resistive"] = float(self.config.p_resistive_watts)
        if self.config.p_photonic_watts is not None:
            bag["P_photonic"] = float(self.config.p_photonic_watts)
        return resolve_heating_mode(bag)

    def _check_thresholds(self) -> Dict[str, bool]:
        return {
            "loading_ratio_0.9": self.config.loading_ratio > 0.9,
            "surface_roughness_10nm": self.config.surface_roughness < 10e-9,
            "defect_density_1e16": self.config.defect_density > 1e16,
            "electric_field_1e8": self.config.electric_field > 1e8,
            "temperature_optimal": 200 < self.config.temperature < 1000,
        }

    def _selected_branch_q_joules(self) -> Optional[float]:
        from app.physics_engine.unified_lenr_model.reaction_identity import (
            resolve_reaction_identity,
        )

        identity = resolve_reaction_identity(self.config)
        q_mev = identity.spec.q_value_mev
        if identity.rate_status != "computed" or q_mev is None or float(q_mev) <= 0.0:
            return None
        return float(q_mev) * 1e6 * 1.602176634e-19

    def _volumetric_heat_basis(self) -> Dict[str, Any]:
        """Legacy volumetric diagnostic. Grain volume is not the ledger volume."""
        return {
            "volume_basis": "grain_size_cubed",
            "volume_m3": float(self.config.grain_size) ** 3,
            "q_basis": "selected_branch_q",
            "six_mev_withheld": self.config.reactant.name != "Deuterium",
            "deposition_23p8_mev": "scenario_only",
            "canonical": False,
        }

    def _calculate_excess_heat(self, reaction_rate: float) -> float:
        # Selected-branch Q only. 23.8 MeV and the unsourced 6 MeV stay out.
        q_joules = self._selected_branch_q_joules()
        if q_joules is None:
            return 0.0
        volume = self.config.grain_size**3
        return reaction_rate * q_joules * volume

    def _calculate_helium4_rate(self, reaction_rate: float) -> float:
        # D(d,n)He3 produces no He-4. Assumed He-4 branching is scenario-only.
        return 0.0

    def _calculate_neutron_rate(self, reaction_rate: float) -> float:
        if self._selected_branch_q_joules() is None:
            return 0.0
        if self.config.reactant.name != "Deuterium":
            return 0.0
        volume = self.config.grain_size**3
        return reaction_rate * volume

    def _generate_time_series(self, base_heat: float, base_enhancement: float
    ) -> Tuple[List[float], List[float], List[float]]:
        time_points = np.linspace(0, self.config.total_time, self.config.time_steps)
        noise = (1.0 + 0.1 * np.sin(2 * np.pi * time_points / 2) +
            0.05 * np.sin(4 * np.pi * time_points / 2) +
            0.03 * np.sin(6 * np.pi * time_points / 2) +
            0.02 * np.sin(8 * np.pi * time_points / 2))
        ramp = 1 - np.exp(-time_points / 2)
        heat_output = (base_heat * noise * ramp).tolist()
        enhancement_history = (base_enhancement * (0.9 + 0.1 * ramp)).tolist()
        return time_points.tolist(), heat_output, enhancement_history

    def _calculate_confidence(self, thresholds: Dict[str, bool],
        enhancements_list: List[EnhancementResult]) -> float:
        threshold_score = sum(thresholds.values()) / len(thresholds)
        enhancement_score = sum(1 for e in enhancements_list if e.threshold_met) / max(1, len(enhancements_list))
        return 0.5 * threshold_score + 0.5 * enhancement_score

    def get_mechanism_summary(self) -> Dict[str, Any]:
        enhancements_list = self._calculate_all_enhancements()
        return {
            "mechanisms": [{"name": e.name, "value": e.value, "threshold_met": e.threshold_met,
                "equation": e.equation, "category": e.category, "parameters": e.parameters}
                for e in enhancements_list],
            "total_enhancement": self._combine_enhancements(enhancements_list),
            "thresholds": self._check_thresholds(),
        }

    def clear_cache(self):
        self._enhancement_cache.clear()
        self._cache_key = None
        logger.debug("Enhancement cache cleared")