"""
Theory Pipeline Orchestrator for LENR Theory Testbed

Maintains a registry of TheoryModule instances and provides methods to:
- List registered theories with metadata
- Run a subset of theories against a set of physical conditions
- Combine contributions: multiplicative for enhancement factors,
  additive for energy outputs
- Validate conditions against theory applicability

This module is consumed by the API layer (``api/routes/physics.py``) and
by the frontend via the ``/api/physics/theories`` endpoints.
"""

from __future__ import annotations

import logging
from typing import Dict, Any, List, Optional

from app.physics_engine.theory_protocol import (
    TheoryContribution,
    TheoryMetadata,
    TheoryModule,
)
from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR, MILES_HEAT_HELIUM_RATE
from app.physics_engine.heating_mode import resolve_heating_mode
from app.physics_engine.scientific_guardrails import (
    build_confidence_breakdown,
    build_falsification_conditions,
    build_observables_bridge,
    build_uncertainty_interval,
    classify_evidence_tier,
    resolve_claim_tier,
    resolve_evidence_class,
)
from app.physics_engine.workbench_enrichment import (
    enrich_contribution_dict,
    enrich_metadata_dict,
)
from app.core.config import settings
from app.utils.json_safe import to_json_safe

logger = logging.getLogger(__name__)


def _merge_module_provenance(
    module_provenance: Optional[Dict[str, Any]],
    *,
    pipeline_source: str,
    is_applicable: bool,
    claim_tier_resolution: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Preserve module fidelity fields; overlay pipeline bookkeeping keys."""
    merged: Dict[str, Any] = dict(module_provenance or {})
    merged["source"] = pipeline_source
    merged["validation_status"] = "applicable" if is_applicable else "not_applicable"
    merged["model_version"] = settings.APP_VERSION
    if claim_tier_resolution is not None:
        merged["claim_tier_resolution"] = claim_tier_resolution
    return merged


THEORY_COMPOSITION_GROUPS: Dict[str, str] = {
    "electron_screening": "screening",
    "quantum_tunneling": "screening",
    # Coherent many-body accounts of barrier suppression. Del Giudice coherent
    # QED domains, Vysotskii correlated coherent states, Kim nano-grain BEC and
    # Takahashi's 4D tetrahedral condensate are *competing* explanations of the
    # same coherence, so at most one may contribute. Multiplying them together
    # would compound alternative descriptions of one effect.
    "coherent_qed": "coherence",
    "vysotskii_ccs": "coherence",
    "kim_bec": "coherence",
    "holmlid_udh": "ultra_dense",  # Holmlid H(0)/D(0) — distinct from Kim BECNF
    "null_recombination": "null_control",
    "takahashi_tsc": "coherence",
    # Vacuum-force confinement. bubble_mhd's sigma_screened/sigma_bare ratio is
    # reported as a diagnostic (gamow_enhancement observable), not multiplied
    # here, so it does not compound with the "screening" group.
    "bubble_mhd_confinement": "confinement",
    "casimir_confinement": "confinement",
    # Active-site / surface geometry accounts.
    "nae_model": "surface_activation",
    "swartz_nanor": "surface_activation",
    "hydroton": "surface_activation",
    "phonon_coupling_legacy": "phonon_transfer",
    "hagelstein_phonon": "phonon_transfer",
    # Weak-interaction / neutron-mediated routes. Widom-Larsen (ULM neutrons)
    # and Chubb's ion-band state are rival single-mechanism accounts of the same
    # "three miracles", so they share a group.
    "widom_larsen": "weak_interaction",
    "chubb_ion_band": "weak_interaction",
    # Transmutation-observable accounts: these predict the same product spectra
    # by different routes and must not multiply.
    "iwamura_transmutation": "transmutation_route",
    "matsumoto_enc": "transmutation_route",
    "shoulders_evo": "transmutation_route",  # Shoulders EVOs — phenomenological stub
    # Empirical calorimetric / stimulation correlations. These are observations
    # rather than independent barrier mechanisms, so one representative applies.
    "miles_heat_helium": "empirical_correlation",
    "letts_laser": "empirical_correlation",
    "piantelli_ni_h": "empirical_correlation",
    # Kasagi radiant BREMS / spectral calorimetry (HIP-05 / ENG-HS-07).
    # Own group so multilayer/pressure-coupled heat is not collapsed into
    # electrolytic Miles / Piantelli seed energy.
    "kasagi_radiant": "radiant_calorimetry",
    # Thermodynamic framing, not an independent enhancement channel.
    "non_equilibrium_thermo": "thermodynamic_framing",
    # v0.3.6-beta: stellar-scaling context line is isolated in its own
    # group so that grouped_max_confidence_product composition never lets
    # it dominate empirically-grounded LENR tracks.
    "stellar_scaling_mhd": "context_line",
    # Accelerator ion-track thermal spike (Czerski). Complements screening
    # rather than multiplying with Debye/Thomas-Fermi U_e.
    "czerski_thermal_spike": "ion_track",
    # Schwinger NEAL — historical-control lattice coupling (scaffold).
    "schwinger_lattice": "historical_lattice",
    # Santilli ICNF — arc / warm D+C→N hadronic-synthesis path (phenomenological).
    # Distinct from lattice D+D and lattice-transmutation routes; keep isolated.
    "santilli_icnf": "hadronic_synthesis",
    # Liquid-phase Pd/Ni materials / heating helpers (Phase B). Share the
    # screening composition group so exploratory melt / thermionic factors
    # never multiply with electron_screening / quantum_tunneling; Pd≠Ni host
    # exclusivity remains via max-within-group.
    "liquid_phase_pd": "screening",
    "liquid_phase_ni": "screening",
}

DEFAULT_COMBINATION_RULE = "grouped_max_confidence_product"

# Any theory without an explicit group falls here. Members of this group each
# multiply into the combined enhancement, so an unassigned theory silently
# compounds. Keep it empty: run() warns when it is not.
UNGROUPED_FALLBACK_GROUP = "independent"


class TheoryPipelineResult:
    """Unified result from running one or more theories."""

    def __init__(
        self,
        contributions: List[TheoryContribution],
        combined_enhancement: float,
        combined_reaction_rate_modifier: float,
        total_energy_watts: float,
        conditions: Dict[str, float],
        enabled_theories: List[str],
        combination_rule: str = DEFAULT_COMBINATION_RULE,
        applied_groups: Optional[List[Dict[str, Any]]] = None,
        excluded_theories: Optional[List[Dict[str, str]]] = None,
        ungrouped_theories: Optional[List[str]] = None,
        multiplier_stack_warning: str = "",
    ):
        self.contributions = contributions
        self.combined_enhancement = combined_enhancement
        self.combined_reaction_rate_modifier = combined_reaction_rate_modifier
        self.total_energy_watts = total_energy_watts
        self.conditions = conditions
        self.enabled_theories = enabled_theories
        self.combination_rule = combination_rule
        self.applied_groups = applied_groups or []
        self.excluded_theories = excluded_theories or []
        self.ungrouped_theories = ungrouped_theories or []
        self.multiplier_stack_warning = multiplier_stack_warning or ""

    def to_dict(self) -> Dict[str, Any]:
        """Serialise to a JSON-friendly dictionary."""
        # Miles heat-helium cross-check (Phase 5.1)
        # 1 W excess heat ≈ 2.6×10^11 He-4 atoms/s
        expected_he4_rate = self.total_energy_watts * MILES_HEAT_HELIUM_RATE

        per_theory = []
        for c in self.contributions:
            prov = getattr(c, "provenance", None) or {}
            control_role = str(prov.get("control_role", "") or "")
            row = {
                "theory_id": c.theory_id,
                "theory_name": c.theory_name,
                "enhancement_factor": float(c.enhancement_factor),
                "reaction_rate_modifier": float(c.reaction_rate_modifier),
                "energy_output_watts": float(c.energy_output_watts),
                "observables": to_json_safe(c.observables),
                "parameters_used": to_json_safe(c.parameters_used),
                "is_applicable": bool(c.is_applicable),
                "confidence": float(c.confidence),
                "confidence_breakdown": to_json_safe(c.confidence_breakdown),
                "uncertainty_interval": to_json_safe(c.uncertainty_interval),
                "falsification_conditions": list(c.falsification_conditions),
                "evidence_class": c.evidence_class,
                "reproducibility_tier": c.reproducibility_tier,
                "claim_tier": c.claim_tier,
                "provenance": to_json_safe(c.provenance),
                "references": list(c.references),
                "primary_sources": list(getattr(c, "primary_sources", None) or []),
                "theory_model_version": getattr(c, "theory_model_version", "") or "",
                "author_equations_vs_simulator_approximations": to_json_safe(
                    getattr(c, "author_equations_vs_simulator_approximations", None) or {}
                ),
                "free_or_fitted_parameters": to_json_safe(
                    getattr(c, "free_or_fitted_parameters", None) or []
                ),
                "source_domain_limits": list(getattr(c, "source_domain_limits", None) or []),
                "model_fidelity": getattr(c, "model_fidelity", "approximate") or "approximate",
                "empirical_support": getattr(c, "empirical_support", "speculative")
                or "speculative",
                "control_role": control_role,
                "predicted_signatures": list(
                    getattr(c, "predicted_signatures", None) or []
                ),
                "falsifiers": list(getattr(c, "falsifiers", None) or []),
                "taxonomy_kind": getattr(c, "taxonomy_kind", "") or "",
                "equation_citations": list(
                    getattr(c, "equation_citations", None) or []
                ),
                "identifiability_warnings": list(
                    getattr(c, "identifiability_warnings", None) or []
                ),
                "historical_parents": list(
                    getattr(c, "historical_parents", None) or []
                ),
                "display_model_version": getattr(c, "display_model_version", "") or "",
            }
            per_theory.append(enrich_contribution_dict(row, control_role=control_role))
        miles_contrib = next(
            (c for c in self.contributions if c.theory_id == "miles_heat_helium"),
            None,
        )
        miles_obs = (miles_contrib.observables if miles_contrib else None) or {}
        miles_validation: Dict[str, Any] = {
            "expected_he4_rate_per_s": expected_he4_rate,
            "rate_constant": MILES_HEAT_HELIUM_RATE,
            "note": (
                "He/W rate uses Miles correlation (≈2.6e11 He-4/s per W). "
                "Module excess-heat watts use an explicit scale switch "
                "(definition 1.0 W vs literature peak 0.52 W); see "
                "per_theory miles_heat_helium observables.excess_heat_scale."
            ),
        }
        if miles_contrib is not None:
            miles_validation.update(
                {
                    "excess_heat_scale": miles_obs.get("excess_heat_scale"),
                    "q_is_seed_scale": miles_obs.get("q_is_seed_scale"),
                    "heat_scale_claim_tier": miles_obs.get("heat_scale_claim_tier"),
                    "module_energy_output_watts": float(miles_contrib.energy_output_watts),
                    "literature_peak_excess_power_W": miles_obs.get(
                        "literature_peak_excess_power_W"
                    ),
                }
            )
        payload = {
            "combined_enhancement": float(self.combined_enhancement),
            "combined_reaction_rate_modifier": float(self.combined_reaction_rate_modifier),
            "total_energy_watts": float(self.total_energy_watts),
            "conditions": to_json_safe(self.conditions),
            "enabled_theories": self.enabled_theories,
            "contract_version": f"v{settings.APP_VERSION}-science-gate-1",
            "validation": {
                "miles_heat_helium": miles_validation,
            },
            "observables_bridge": build_observables_bridge(
                total_energy_watts=self.total_energy_watts,
                expected_he4_rate_per_s=expected_he4_rate,
                heating_mode=resolve_heating_mode(self.conditions),
            ),
            "analytics_transparency": {
                "confidence_weights": to_json_safe(
                    per_theory[0]["confidence_breakdown"].get("weights", {}) if per_theory else {}
                ),
                "normalization": "All rubric dimensions normalized to [0, 1]. Weighted sum forms confidence score.",
                "sensitivity_note": "Parameter proximity contributes strongest penalties when outside validated regimes.",
            },
            "composition_provenance": {
                "combination_rule": self.combination_rule,
                "applied_groups": to_json_safe(self.applied_groups),
                "excluded_theories": to_json_safe(self.excluded_theories),
                "ungrouped_theories": list(self.ungrouped_theories),
                "multiplier_stack_warning": self.multiplier_stack_warning,
                # Stated on the response so a client cannot treat this total and
                # the bubble-lattice peak enhancement as factors of one product.
                "not_combinable_with": [
                    "bubble_lattice.peak_conditions.enhancement_factor",
                ],
                "note": (
                    "combined_enhancement is the product of one winner per "
                    "composition group (max enhancement x confidence within a "
                    "group). It is a separate engine from the bubble-lattice "
                    "mechanism product; the two must never be multiplied."
                ),
            },
            "per_theory": per_theory,
        }
        hag = None
        for contrib in self.contributions:
            if contrib.theory_id == "hagelstein_phonon":
                hag = contrib.observables
                break
        try:
            from app.physics_engine.open_questions import safe_build_open_questions

            payload["open_questions"] = safe_build_open_questions(
                route_mode="theory_pipeline",
                rate_mode="two_body",
                pipeline_combined_enhancement=float(self.combined_enhancement),
                enabled_theories=list(self.enabled_theories or []),
                hagelstein_observables=hag,
            )
        except Exception:
            logger.exception("open_questions omitted from theory pipeline payload")
            payload["open_questions"] = {}
        return payload


class TheoryPipeline:
    """Orchestrator that manages and runs theory modules."""

    def __init__(self) -> None:
        self._registry: Dict[str, TheoryModule] = {}

    # ------------------------------------------------------------------
    # Registry management
    # ------------------------------------------------------------------

    def register(self, module: TheoryModule) -> None:
        """Register a theory module."""
        tid = module.theory_id
        if tid in self._registry:
            logger.warning("Overwriting theory module '%s'", tid)
        self._registry[tid] = module
        logger.info("Registered theory module '%s' (%s)", tid, module.theory_name)

    def unregister(self, theory_id: str) -> None:
        """Remove a theory module from the registry."""
        self._registry.pop(theory_id, None)

    def get_module(self, theory_id: str) -> Optional[TheoryModule]:
        """Return a single module by id, or ``None``."""
        return self._registry.get(theory_id)

    @property
    def registered_ids(self) -> List[str]:
        return list(self._registry.keys())

    # ------------------------------------------------------------------
    # Metadata / listing
    # ------------------------------------------------------------------

    def list_theories(self) -> List[Dict[str, Any]]:
        """Return metadata for every registered theory (JSON-serialisable)."""
        results: List[Dict[str, Any]] = []
        for module in self._registry.values():
            meta = module.get_metadata()
            row = {
                "theory_id": meta.theory_id,
                "theory_name": meta.theory_name,
                "description": meta.description,
                "configurable_parameters": meta.configurable_parameters,
                "references": meta.references,
                "category": meta.category,
                "primary_sources": list(getattr(meta, "primary_sources", None) or []),
                "theory_model_version": getattr(meta, "theory_model_version", "") or "",
                "model_fidelity": getattr(meta, "model_fidelity", "approximate")
                or "approximate",
                "empirical_support": getattr(meta, "empirical_support", "speculative")
                or "speculative",
                "control_role": getattr(meta, "control_role", "") or "",
                "predicted_signatures": list(
                    getattr(meta, "predicted_signatures", None) or []
                ),
                "falsifiers": list(getattr(meta, "falsifiers", None) or []),
                "taxonomy_kind": getattr(meta, "taxonomy_kind", "") or "",
                "equation_citations": list(
                    getattr(meta, "equation_citations", None) or []
                ),
                "identifiability_warnings": list(
                    getattr(meta, "identifiability_warnings", None) or []
                ),
                "historical_parents": list(
                    getattr(meta, "historical_parents", None) or []
                ),
                "display_model_version": getattr(meta, "display_model_version", "") or "",
            }
            results.append(enrich_metadata_dict(row))
        return results

    # ------------------------------------------------------------------
    # Execution
    # ------------------------------------------------------------------

    def _combine_contributions(
        self,
        contributions: List[TheoryContribution],
        combination_rule: str,
    ) -> Dict[str, Any]:
        grouped: Dict[str, List[TheoryContribution]] = {}
        ungrouped: List[str] = []
        for contribution in contributions:
            if not contribution.is_applicable:
                continue
            group = THEORY_COMPOSITION_GROUPS.get(contribution.theory_id)
            if group is None:
                group = UNGROUPED_FALLBACK_GROUP
                ungrouped.append(contribution.theory_id)
            grouped.setdefault(group, []).append(contribution)

        if ungrouped:
            # Every member of the fallback group multiplies into the combined
            # enhancement, so an unassigned theory silently compounds with
            # unrelated mechanisms. Assign it in THEORY_COMPOSITION_GROUPS.
            logger.warning(
                "Theories without a composition group will each multiply into the "
                "combined enhancement: %s",
                ", ".join(sorted(ungrouped)),
            )

        combined_enhancement = 1.0
        combined_rate_modifier = 1.0
        total_energy = 0.0
        applied_groups: List[Dict[str, Any]] = []
        excluded_theories: List[Dict[str, str]] = []

        for group_name, group_contributions in grouped.items():
            selected = max(
                group_contributions,
                key=lambda item: float(item.enhancement_factor) * max(float(item.confidence), 1e-6),
            )
            selected.provenance = {
                **(selected.provenance or {}),
                "composition_group": group_name,
                "composition_status": "applied",
            }
            for contribution in group_contributions:
                if contribution is selected:
                    continue
                contribution.provenance = {
                    **(contribution.provenance or {}),
                    "composition_group": group_name,
                    "composition_status": "excluded_overlap",
                }
                excluded_theories.append(
                    {
                        "theory_id": contribution.theory_id,
                        "group": group_name,
                        "excluded_by": selected.theory_id,
                    }
                )

            combined_enhancement *= selected.enhancement_factor
            combined_rate_modifier *= selected.reaction_rate_modifier
            total_energy += selected.energy_output_watts
            applied_groups.append(
                {
                    "group": group_name,
                    "selected_theory": selected.theory_id,
                    "rule": "max(enhancement_factor * confidence)",
                    "candidates": [item.theory_id for item in group_contributions],
                }
            )

        return {
            "combined_enhancement": min(combined_enhancement, MAX_ENHANCEMENT_FACTOR),
            "combined_reaction_rate_modifier": combined_rate_modifier,
            "total_energy_watts": total_energy,
            "applied_groups": applied_groups,
            "excluded_theories": excluded_theories,
            "combination_rule": combination_rule,
            "ungrouped_theories": sorted(ungrouped),
            "multiplier_stack_warning": (
                "Multiple composition groups multiply into combined_enhancement; "
                "this can double-count related physics. Prefer single-mechanism "
                "runs for fidelity audits (LENR-ARA P0)."
                if len(applied_groups) > 1
                else ""
            ),
        }

    def run(
        self,
        conditions: Dict[str, float],
        enabled_theories: Optional[List[str]] = None,
        theory_configs: Optional[Dict[str, Dict[str, Any]]] = None,
    ) -> TheoryPipelineResult:
        """Run selected (or all) theories and combine their contributions.

        Args:
            conditions: Physical conditions (temperature, pressure, etc.).
            enabled_theories: List of ``theory_id`` strings to run.  If
                ``None``, all registered theories are run.
            theory_configs: Optional per-theory configuration overrides,
                keyed by ``theory_id``.

        Returns:
            A :class:`TheoryPipelineResult` with per-theory breakdown and
            combined totals.
        """
        if enabled_theories is None:
            enabled_theories = list(self._registry.keys())

        theory_configs = theory_configs or {}

        contributions: List[TheoryContribution] = []

        for tid in enabled_theories:
            module = self._registry.get(tid)
            if module is None:
                logger.warning("Theory '%s' not found in registry -- skipping", tid)
                continue

            config = theory_configs.get(tid)

            try:
                contribution = module.calculate(conditions, config)
                try:
                    meta = module.get_metadata()
                    control_role = getattr(meta, "control_role", "") or ""
                    if control_role:
                        contribution.provenance = {
                            **(contribution.provenance or {}),
                            "control_role": control_role,
                        }
                    # Copy workbench fields from metadata when contribution left them empty.
                    for _wb_key in (
                        "predicted_signatures",
                        "falsifiers",
                        "taxonomy_kind",
                        "equation_citations",
                        "identifiability_warnings",
                        "historical_parents",
                        "display_model_version",
                    ):
                        cur = getattr(contribution, _wb_key, None)
                        meta_val = getattr(meta, _wb_key, None)
                        if not cur and meta_val:
                            setattr(contribution, _wb_key, meta_val)
                except Exception:
                    logger.debug("Workbench metadata copy skipped for %s", tid, exc_info=True)
                electrolyte_family = str(conditions.get("electrolyte_family", "li")).lower()
                electrolyte_molarity_mol_l = float(conditions.get("electrolyte_molarity_mol_l", 0.3))
                loading_ratio = float(conditions.get("loading_ratio", 0.9))
                confidence_breakdown = build_confidence_breakdown(
                    confidence=contribution.confidence,
                    is_applicable=contribution.is_applicable,
                    loading_ratio=loading_ratio,
                    electrolyte_family=electrolyte_family,
                    electrolyte_molarity_mol_l=electrolyte_molarity_mol_l,
                )
                weighted_score = float(confidence_breakdown.get("weighted_score", contribution.confidence))
                rubric_evidence_class, rubric_claim_tier = classify_evidence_tier(weighted_score)
                # Preserve the module's own declaration where it is stronger
                # evidence about provenance than a score can be. Overwriting it
                # erased cross_regime_extrapolation (0.2x) by promoting it to
                # speculative_exploratory (0.3x).
                declared_claim_tier = contribution.claim_tier
                declared_evidence_class = contribution.evidence_class
                resolved_claim_tier = resolve_claim_tier(declared_claim_tier, rubric_claim_tier)
                resolved_evidence_class = resolve_evidence_class(
                    declared_evidence_class, rubric_evidence_class
                )
                contribution.confidence = weighted_score
                contribution.confidence_breakdown = confidence_breakdown
                contribution.uncertainty_interval = build_uncertainty_interval(weighted_score)
                module_falsifiers = list(contribution.falsification_conditions or [])
                pipeline_falsifiers = build_falsification_conditions(contribution.theory_id)
                contribution.falsification_conditions = list(
                    dict.fromkeys([*module_falsifiers, *pipeline_falsifiers])
                )
                contribution.evidence_class = resolved_evidence_class
                contribution.reproducibility_tier = resolved_evidence_class
                contribution.claim_tier = resolved_claim_tier
                contribution.provenance = _merge_module_provenance(
                    contribution.provenance,
                    pipeline_source="theory_pipeline",
                    is_applicable=bool(contribution.is_applicable),
                    claim_tier_resolution={
                        "declared_by_module": declared_claim_tier,
                        "rubric_classification": rubric_claim_tier,
                        "resolved": resolved_claim_tier,
                        "policy": "rubric may downgrade a declared tier, never upgrade it",
                    },
                )
                contributions.append(contribution)
            except Exception:
                logger.exception("Error running theory '%s'", tid)
                # Append a neutral contribution so the caller sees the error
                contributions.append(
                    TheoryContribution(
                        theory_id=tid,
                        theory_name=module.theory_name,
                        is_applicable=False,
                        confidence=0.0,
                    )
                )

        composition_rule = str(conditions.get("theory_combination_rule", DEFAULT_COMBINATION_RULE))
        combined = self._combine_contributions(
            contributions=contributions,
            combination_rule=composition_rule,
        )

        return TheoryPipelineResult(
            contributions=contributions,
            combined_enhancement=combined["combined_enhancement"],
            combined_reaction_rate_modifier=combined["combined_reaction_rate_modifier"],
            total_energy_watts=combined["total_energy_watts"],
            conditions=conditions,
            enabled_theories=enabled_theories,
            combination_rule=combined["combination_rule"],
            applied_groups=combined["applied_groups"],
            excluded_theories=combined["excluded_theories"],
            ungrouped_theories=combined["ungrouped_theories"],
            multiplier_stack_warning=combined.get("multiplier_stack_warning", ""),
        )

    def run_single(
        self,
        theory_id: str,
        conditions: Dict[str, float],
        config: Optional[Dict[str, Any]] = None,
    ) -> TheoryContribution:
        """Run a single theory in isolation.

        Raises:
            KeyError: If the theory is not registered.
        """
        module = self._registry.get(theory_id)
        if module is None:
            raise KeyError(f"Theory '{theory_id}' not found in registry")

        return module.calculate(conditions, config)

    # -- Coupled pipeline (v0.3.3-beta) ------------------------------------

    def run_coupled(
        self,
        conditions: Dict[str, float],
        enabled_theories: Optional[List[str]] = None,
        theory_configs: Optional[Dict[str, Dict[str, Any]]] = None,
    ) -> TheoryPipelineResult:
        """Run theories in dependency order, injecting outputs downstream.

        Uses the :class:`TheoryGraph` topological sort to determine
        execution order.  After each theory runs, its observable outputs
        are merged into the conditions dict so downstream theories can
        use them.  Namespaced as ``{theory_id}__{key}`` to avoid
        collisions, with select high-value keys also promoted to the
        top-level conditions.

        Returns a standard :class:`TheoryPipelineResult` whose
        ``.conditions`` contains the fully enriched dict.
        """
        from app.physics_engine.theory_relationships import TheoryGraph

        if enabled_theories is None:
            enabled_theories = list(self._registry.keys())

        theory_configs = theory_configs or {}

        graph = TheoryGraph()
        execution_order = graph.topological_sort(enabled_theories)

        # Filter to only registered theories (in order)
        execution_order = [
            tid for tid in execution_order if tid in self._registry
        ]

        enriched = dict(conditions)
        contributions: List[TheoryContribution] = []

        # Key observables that are promoted to top-level conditions
        # so downstream theories can consume them without knowing
        # which upstream produced them.
        PROMOTED_KEYS = {
            "screening_potential_eV",
            "T_peak_K",
            "P_peak_Pa",
            "B_compressed_T",
            "he4_production_rate",
            "excess_power_W",
            "effective_site_density_m2",
            "correlation_coefficient",
        }

        for tid in execution_order:
            module = self._registry.get(tid)
            if module is None:
                continue

            config = theory_configs.get(tid)

            try:
                contrib = module.calculate(enriched, config)
                electrolyte_family = str(enriched.get("electrolyte_family", "li")).lower()
                electrolyte_molarity_mol_l = float(enriched.get("electrolyte_molarity_mol_l", 0.3))
                loading_ratio = float(enriched.get("loading_ratio", 0.9))
                confidence_breakdown = build_confidence_breakdown(
                    confidence=contrib.confidence,
                    is_applicable=contrib.is_applicable,
                    loading_ratio=loading_ratio,
                    electrolyte_family=electrolyte_family,
                    electrolyte_molarity_mol_l=electrolyte_molarity_mol_l,
                )
                weighted_score = float(confidence_breakdown.get("weighted_score", contrib.confidence))
                evidence_class, claim_tier = classify_evidence_tier(weighted_score)
                contrib.confidence = weighted_score
                contrib.confidence_breakdown = confidence_breakdown
                contrib.uncertainty_interval = build_uncertainty_interval(weighted_score)
                module_falsifiers = list(contrib.falsification_conditions or [])
                pipeline_falsifiers = build_falsification_conditions(contrib.theory_id)
                contrib.falsification_conditions = list(
                    dict.fromkeys([*module_falsifiers, *pipeline_falsifiers])
                )
                contrib.evidence_class = evidence_class
                contrib.reproducibility_tier = evidence_class
                contrib.claim_tier = claim_tier
                contrib.provenance = _merge_module_provenance(
                    contrib.provenance,
                    pipeline_source="theory_pipeline_coupled",
                    is_applicable=bool(contrib.is_applicable),
                )
            except Exception:
                logger.exception("Coupled pipeline: error in '%s'", tid)
                contrib = TheoryContribution(
                    theory_id=tid,
                    theory_name=module.theory_name,
                    is_applicable=False,
                    confidence=0.0,
                )

            contributions.append(contrib)

            # Inject outputs into enriched conditions for downstream use
            if contrib.is_applicable:
                for key, value in contrib.observables.items():
                    if isinstance(value, (int, float)):
                        enriched[f"{tid}__{key}"] = value
                        if key in PROMOTED_KEYS:
                            enriched[key] = value

        composition_rule = str(enriched.get("theory_combination_rule", DEFAULT_COMBINATION_RULE))
        combined = self._combine_contributions(
            contributions=contributions,
            combination_rule=composition_rule,
        )

        return TheoryPipelineResult(
            contributions=contributions,
            combined_enhancement=combined["combined_enhancement"],
            combined_reaction_rate_modifier=combined["combined_reaction_rate_modifier"],
            total_energy_watts=combined["total_energy_watts"],
            conditions=enriched,
            enabled_theories=execution_order,
            combination_rule=combined["combination_rule"],
            applied_groups=combined["applied_groups"],
            excluded_theories=combined["excluded_theories"],
            multiplier_stack_warning=combined.get("multiplier_stack_warning", ""),
        )


# ---------------------------------------------------------------------------
# Singleton pipeline with auto-registration of built-in theories
# ---------------------------------------------------------------------------

_default_pipeline: Optional[TheoryPipeline] = None


def get_default_pipeline() -> TheoryPipeline:
    """Return (and lazily create) the default pipeline with all built-in theories."""
    global _default_pipeline
    if _default_pipeline is not None:
        return _default_pipeline

    pipeline = TheoryPipeline()

    # Import and register each built-in theory module
    try:
        from app.physics_engine.theories.electron_screening import ElectronScreeningTheory
        pipeline.register(ElectronScreeningTheory())
    except Exception:
        logger.exception("Failed to register ElectronScreeningTheory")

    try:
        from app.physics_engine.theories.coherent_qed import CoherentQEDTheory
        pipeline.register(CoherentQEDTheory())
    except Exception:
        logger.exception("Failed to register CoherentQEDTheory")

    if getattr(settings, "ENABLE_LEGACY_HYDROTON", False):
        try:
            from app.physics_engine.theories.hydroton import HydrotonTheory
            pipeline.register(HydrotonTheory())
        except Exception:
            logger.exception("Failed to register HydrotonTheory")

    try:
        from app.physics_engine.theories.nae_model import NAEModelTheory
        pipeline.register(NAEModelTheory())
    except Exception:
        logger.exception("Failed to register NAEModelTheory")

    try:
        from app.physics_engine.theories.bubble_mhd_confinement import BubbleMHDConfinementTheory
        pipeline.register(BubbleMHDConfinementTheory())
    except Exception:
        logger.exception("Failed to register BubbleMHDConfinementTheory")

    try:
        from app.physics_engine.theories.casimir_confinement import CasimirConfinementTheory
        pipeline.register(CasimirConfinementTheory())
    except Exception:
        logger.exception("Failed to register CasimirConfinementTheory")

    try:
        from app.physics_engine.theories.quantum_tunneling_theory import QuantumTunnelingTheory
        pipeline.register(QuantumTunnelingTheory())
    except Exception:
        logger.exception("Failed to register QuantumTunnelingTheory")

    # --- Phase 1A: Core New Theories ---

    try:
        from app.physics_engine.theories.takahashi_tsc import TakahashiTSCTheory
        pipeline.register(TakahashiTSCTheory())
    except Exception:
        logger.exception("Failed to register TakahashiTSCTheory")

    try:
        from app.physics_engine.theories.hagelstein_phonon import HagelsteinPhononTheory
        pipeline.register(HagelsteinPhononTheory())
    except Exception:
        logger.exception("Failed to register HagelsteinPhononTheory")

    try:
        from app.physics_engine.theories.vysotskii_ccs import VysotskiiCCSTheory
        pipeline.register(VysotskiiCCSTheory())
    except Exception:
        logger.exception("Failed to register VysotskiiCCSTheory")

    try:
        from app.physics_engine.theories.swartz_nanor import SwartzNanorTheory
        pipeline.register(SwartzNanorTheory())
    except Exception:
        logger.exception("Failed to register SwartzNanorTheory")

    try:
        from app.physics_engine.theories.miles_heat_helium import MilesHeatHeliumTheory
        pipeline.register(MilesHeatHeliumTheory())
    except Exception:
        logger.exception("Failed to register MilesHeatHeliumTheory")

    try:
        from app.physics_engine.theories.kasagi_radiant import KasagiRadiantTheory
        pipeline.register(KasagiRadiantTheory())
    except Exception:
        logger.exception("Failed to register KasagiRadiantTheory")

    # --- Phase 1B: Complementary Theories ---

    try:
        from app.physics_engine.theories.widom_larsen import WidomLarsenTheory
        pipeline.register(WidomLarsenTheory())
    except Exception:
        logger.exception("Failed to register WidomLarsenTheory")

    try:
        from app.physics_engine.theories.kim_bec import KimBECTheory
        pipeline.register(KimBECTheory())
    except Exception:
        logger.exception("Failed to register KimBECTheory")

    try:
        from app.physics_engine.theories.holmlid_udh import HolmlidUDHTheory
        pipeline.register(HolmlidUDHTheory())
    except Exception:
        logger.exception("Failed to register HolmlidUDHTheory")

    try:
        from app.physics_engine.theories.null_recombination import NullRecombinationTheory
        pipeline.register(NullRecombinationTheory())
    except Exception:
        logger.exception("Failed to register NullRecombinationTheory")

    try:
        from app.physics_engine.theories.matsumoto_enc import MatsumotoENCTheory
        pipeline.register(MatsumotoENCTheory())
    except Exception:
        logger.exception("Failed to register MatsumotoENCTheory")

    try:
        from app.physics_engine.theories.shoulders_evo import ShouldersEVOTheory
        pipeline.register(ShouldersEVOTheory())
    except Exception:
        logger.exception("Failed to register ShouldersEVOTheory")

    try:
        from app.physics_engine.theories.schwinger_lattice import SchwingerLatticeTheory
        pipeline.register(SchwingerLatticeTheory())
    except Exception:
        logger.exception("Failed to register SchwingerLatticeTheory")

    try:
        from app.physics_engine.theories.santilli_icnf import SantilliICNFTheory
        pipeline.register(SantilliICNFTheory())
    except Exception:
        logger.exception("Failed to register SantilliICNFTheory")

    try:
        from app.physics_engine.theories.liquid_phase_pd import LiquidPhasePdTheory
        pipeline.register(LiquidPhasePdTheory())
    except Exception:
        logger.exception("Failed to register LiquidPhasePdTheory")

    try:
        from app.physics_engine.theories.liquid_phase_ni import LiquidPhaseNiTheory
        pipeline.register(LiquidPhaseNiTheory())
    except Exception:
        logger.exception("Failed to register LiquidPhaseNiTheory")

    # --- Phase 1C: Extended Theories ---

    try:
        from app.physics_engine.theories.chubb_ion_band import ChubbIonBandTheory
        pipeline.register(ChubbIonBandTheory())
    except Exception:
        logger.exception("Failed to register ChubbIonBandTheory")

    try:
        from app.physics_engine.theories.piantelli_ni_h import PiantelliNiHTheory
        pipeline.register(PiantelliNiHTheory())
    except Exception:
        logger.exception("Failed to register PiantelliNiHTheory")

    try:
        from app.physics_engine.theories.iwamura_transmutation import IwamuraTransmutationTheory
        pipeline.register(IwamuraTransmutationTheory())
    except Exception:
        logger.exception("Failed to register IwamuraTransmutationTheory")

    try:
        from app.physics_engine.theories.letts_laser import LettsLaserTheory
        pipeline.register(LettsLaserTheory())
    except Exception:
        logger.exception("Failed to register LettsLaserTheory")

    # --- Phase 2: Legacy Module Wrappers (v0.3.3-beta) ---

    try:
        from app.physics_engine.theories.phonon_coupling_legacy import PhononCouplingLegacyTheory
        pipeline.register(PhononCouplingLegacyTheory())
    except Exception:
        logger.exception("Failed to register PhononCouplingLegacyTheory")

    try:
        from app.physics_engine.theories.non_equilibrium_thermo import NonEquilibriumThermoTheory
        pipeline.register(NonEquilibriumThermoTheory())
    except Exception:
        logger.exception("Failed to register NonEquilibriumThermoTheory")

    # --- Phase 3: v0.3.6-beta context/comparison tracks ---
    # Stellar-scaling MHD line is a claim-tier down-weighted context track
    # used to expose the quantitative gap between astrophysical plasma
    # regimes and LENR conditions.  See docs/THEORY_OVERVIEW.md.
    try:
        from app.physics_engine.theories.stellar_scaling_mhd import StellarScalingMHDTheory
        pipeline.register(StellarScalingMHDTheory())
    except Exception:
        logger.exception("Failed to register StellarScalingMHDTheory")

    try:
        from app.physics_engine.theories.czerski_thermal_spike import (
            CzerskiThermalSpikeTheory,
        )
        pipeline.register(CzerskiThermalSpikeTheory())
    except Exception:
        logger.exception("Failed to register CzerskiThermalSpikeTheory")

    _default_pipeline = pipeline
    logger.info(
        "Default pipeline initialised with %d theories: %s",
        len(pipeline.registered_ids),
        pipeline.registered_ids,
    )
    return _default_pipeline
