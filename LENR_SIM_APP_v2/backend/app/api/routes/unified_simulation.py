"""
Unified LENR Simulation API Routes

Provides endpoints for the unified LENR theory simulation,
implementing all mechanisms from the theoretical framework paper.
"""

from fastapi import APIRouter, HTTPException, Query, WebSocket, WebSocketDisconnect, Request
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
import logging
import asyncio
import json
import math
import time
from app.core.config import settings
from app.core.compute_guard import heavy_compute_slot, run_in_threadpool
from app.physics_engine.scientific_guardrails import (
    build_electrolyte_diagnostics,
    classify_molarity_window,
    check_species_family_consistency,
    compute_alkali_activity_factor,
    compute_electrolyte_activity_multiplier,
    get_electrolyte_evidence_weight,
)
from app.physics_engine.electrolyte_resolution import (
    require_predictive_electrolyte,
    resolve_electrolyte_blocks,
    resolve_request_electrolyte,
)
from app.physics_engine.reaction_identity_records import (
    build_reaction_identity_records,
    lookup_exploratory_table,
    stamp_exploratory_candidate,
    stamp_shell_pairing_exploratory,
)
from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR
from app.physics_engine.bubble_mechanism_composition import build_prediction_report
from app.physics_engine.enhancement_saturation import build_saturation_report
from app.physics_engine.miles_heat_scale import scale_summary_from_contribution_observables
from app.physics_engine.success_odds_margins import build_success_odds_margins
from app.physics_engine.pressure_fields import PressureFieldsInput, build_pressure_fields
from app.physics_engine.unified_lenr_model.reaction_identity import (
    reaction_identity_for_request,
    resolve_reaction_identity,
)

_REACTION_SPEC_DESCRIPTION = (
    "Additive reaction identity (reaction-spec-v1, Review 03 P0-02): host and "
    "loaded isotope kept separate, the channel chosen by the loaded isotope only, "
    "mass convention, Z1/Z2, reduced mass, populations, pair density "
    "n1*n2/(1+delta12), S-factor source, Q, deposition model and a typed "
    "rate_status (computed / unsupported_channel / population_unknown)."
)


def _reaction_spec_block(identity: Any, requested_reactant: str) -> Dict[str, Any]:
    return {**identity.as_dict(), "requested_reactant": requested_reactant}


def _attach_identity_records(
    *,
    identity: Any,
    rate_block: Dict[str, Any],
    transmutation_validation: Dict[str, Any],
    loading_ratio: float,
    rate_basis: Optional[str],
    open_questions: Dict[str, Any],
) -> tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
    records = build_reaction_identity_records(
        identity=identity,
        rate_block=rate_block,
        transmutation_validation=transmutation_validation,
        loading_ratio=loading_ratio,
        rate_basis=rate_basis,
        open_questions=open_questions,
    )
    stamped_table = stamp_exploratory_candidate(
        transmutation_validation,
        selected_reaction_id=identity.spec.reaction_id,
    )
    stamped_rate = stamp_shell_pairing_exploratory(rate_block, records)
    return records, stamped_table, stamped_rate


def _hip04_transparency_fields(
    *,
    request: "SimulationRequest",
    result: Any,
    model: Any,
) -> Dict[str, Any]:
    """Additive HIP-04 Miles scale + non-saturating margin stamps."""
    pipeline = getattr(model, "last_pipeline_result", None) or getattr(
        model, "_last_pipeline_result", None
    )
    miles_scale: Dict[str, Any] = {}
    if pipeline is not None:
        for contrib in getattr(pipeline, "contributions", None) or []:
            if getattr(contrib, "theory_id", "") != "miles_heat_helium":
                continue
            miles_scale = scale_summary_from_contribution_observables(
                getattr(contrib, "observables", None) or {}
            )
            miles_scale["module_energy_output_watts"] = float(
                getattr(contrib, "energy_output_watts", 0.0) or 0.0
            )
            miles_scale["claim_tier"] = getattr(
                contrib, "claim_tier", "empirical_lenr_correlation"
            )
            break

    enhancement_total = float(getattr(result, "total_enhancement", 0.0) or 0.0)
    log10_raw = None
    is_saturated = None
    if pipeline is not None:
        raw_log = getattr(pipeline, "log10_combined_enhancement_raw", None)
        if isinstance(raw_log, (int, float)) and math.isfinite(float(raw_log)):
            log10_raw = float(raw_log)
            is_saturated = bool(getattr(pipeline, "combined_is_saturated", False))
        elif enhancement_total >= MAX_ENHANCEMENT_FACTOR * (1.0 - 1e-9):
            # Display ceiling hides the uncapped product; residual stays unavailable.
            is_saturated = True
            log10_raw = None
        elif enhancement_total > 0:
            log10_raw = math.log10(enhancement_total)
            is_saturated = False
    elif enhancement_total > 0:
        is_saturated = enhancement_total >= MAX_ENHANCEMENT_FACTOR * (1.0 - 1e-9)
        if not is_saturated:
            log10_raw = math.log10(enhancement_total)

    margins = build_success_odds_margins(
        reaction_rate=float(getattr(result, "reaction_rate", 0.0) or 0.0),
        helium4_rate=float(getattr(result, "helium4_rate", 0.0) or 0.0),
        excess_heat_watts=float(getattr(result, "excess_heat_watts", 0.0) or 0.0),
        loading_ratio=float(request.lattice.loading_ratio),
        enhancement_factor=enhancement_total,
        log10_enhancement_raw=log10_raw,
        enhancement_is_saturated=is_saturated,
        literature_id=getattr(request, "literature_id", None),
        confidence=float(getattr(result, "confidence", 0.0) or 0.0),
        host_material=getattr(getattr(request, "material", None), "host_material", None),
        reactant=getattr(getattr(request, "material", None), "reactant", None),
    )
    return {
        "miles_heat_scale": miles_scale,
        "success_odds_margins": margins,
    }


def _canonical_nuclear_watts(quantity_results: Dict[str, Any]) -> Optional[float]:
    heat = ((quantity_results or {}).get("quantities") or {}).get("nuclear_heat") or {}
    if heat.get("status") not in {"finite", "exact_zero"}:
        return None
    value = heat.get("value")
    if value is None:
        return None
    return float(value)


def _literature_heat_comparison_stamp(
    *,
    request: Any,
    result: Any = None,
    simulated_watts: Optional[float] = None,
    bridged: Optional[bool] = None,
) -> Dict[str, Any]:
    """Additive literature Q beside model watts; never a fit target."""
    from app.data.literature_heat_comparison import associate_run_literature_heat

    heating_mode = None
    stimulation = getattr(request, "stimulation", None)
    if stimulation is not None:
        heating_mode = getattr(stimulation, "heating_mode", None)
    coupled: Dict[str, Any] = {}
    bridge = getattr(result, "observables_bridge", None) if result is not None else None
    if not isinstance(bridge, dict):
        bridge = {}
    coupled = bridge.get("coupled_heat_he") or {}
    if not heating_mode:
        heating_mode = coupled.get("heating_mode") or (
            (bridge.get("excess_heat") or {}).get("heating_mode")
        )
    watts = simulated_watts
    # Canonical nuclear heat only. Pipeline and legacy scenario watts are not stamped.
    if bridged is None and coupled:
        bridged = bool(coupled.get("bridged"))
    material = getattr(request, "material", None)
    lattice = getattr(request, "lattice", None)
    return associate_run_literature_heat(
        literature_id=getattr(request, "literature_id", None),
        host_material=getattr(material, "host_material", None),
        reactant=getattr(material, "reactant", None),
        radiant=bool(getattr(lattice, "radiant_calorimetry", False)),
        heating_mode=heating_mode,
        simulated_watts=watts,
        bridged=bridged,
        enabled_theories=getattr(request, "enabled_theories", None),
    )


def _bubble_lattice_literature_heat_stamp(request: Any) -> Dict[str, Any]:
    """Stamp literature comparison on the Unified bubble-lattice route."""
    # Bubble-lattice has no event-ledger heat. Pipeline watts stay unstamped.
    return _literature_heat_comparison_stamp(
        request=request,
        simulated_watts=None,
        bridged=False,
    )


def _finalize_enhancement_breakdown(
    raw_breakdown: Dict[str, Any],
    ceiling: float = MAX_ENHANCEMENT_FACTOR,
    mechanism_raw_log10: Optional[Dict[str, float]] = None,
    mechanism_annotations: Optional[Dict[str, Dict[str, Any]]] = None,
) -> tuple[Dict[str, Any], Dict[str, Any]]:
    """Apply saturation reporting and the three-tier prediction block."""
    capped, saturation = build_saturation_report(
        raw_breakdown,
        ceiling,
        mechanism_raw_log10=mechanism_raw_log10,
        mechanism_annotations=mechanism_annotations,
    )
    capped["saturation"] = saturation
    capped["prediction"] = build_prediction_report(raw_breakdown, ceiling=ceiling)
    return capped, saturation

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/unified", tags=["unified-simulation"])

# Canonical response contract token for every unified surface (/simulate,
# /bubble-lattice HTTP, and the physics-update websocket). Derived from
# APP_VERSION so a version bump updates all surfaces in lockstep and cannot
# drift (CI version-consistency stays authoritative).
CONTRACT_VERSION = f"v{settings.APP_VERSION}-science-gate-1"

# Production hardening caps for unauthenticated compute surfaces.
MAX_UNCERTAINTY_SAMPLES = 512
MAX_WS_NUM_CYCLES = 10
MAX_WS_CONNECTIONS = 8
_WS_ACTIVE_CONNECTIONS = 0
_EXPORT_RATE_LIMIT_PER_MINUTE = 10
_EXPORT_CLIENT_MAX_ENTRIES = 4096
_export_clients: Dict[str, tuple] = {}


def _uncertainty_scenario_field() -> Any:
    return Field(
        default=None,
        max_length=64,
        description=(
            "Named UQ scenario (Review 03 P0-01). Default: none for two_body (no "
            "case-specific priors), the exploratory scan for trapped_state / "
            "three_body. A scenario whose model differs from the point is returned "
            "as exploratory_uncertainty, never as the point's interval."
        ),
    )


def _uncertainty_vary_field() -> Any:
    return Field(
        default=None,
        max_length=8,
        description="Optional subset of the scenario's priors to vary; the rest are held at the point.",
    )


def _client_safe_error(log_message: str, exc: Exception, *, status_code: int = 500) -> HTTPException:
    """Log full exception server-side; return a generic client-facing detail."""
    logger.error("%s: %s", log_message, exc, exc_info=True)
    if status_code == 400:
        return HTTPException(status_code=400, detail="Invalid request parameters.")
    return HTTPException(status_code=500, detail="Simulation failed. Please check parameters and try again.")


def _enforce_export_rate_limit(request: Request) -> None:
    """Stricter per-IP budget for /export (full simulate + envelope)."""
    if not settings.ENABLE_RATE_LIMITING:
        return
    from app.security.client_ip import client_ip_from_request

    client_ip = client_ip_from_request(request)
    if client_ip in settings.RATE_LIMIT_WHITELIST_IPS:
        return

    now = time.time()
    # Drop expired windows so the table cannot grow without bound over uptime.
    expired = [
        ip for ip, (_count, window_start) in _export_clients.items()
        if now - window_start >= 60
    ]
    for ip in expired:
        _export_clients.pop(ip, None)
    if len(_export_clients) >= _EXPORT_CLIENT_MAX_ENTRIES and client_ip not in _export_clients:
        # Evict the oldest window when at capacity (rare; scan-defense).
        oldest_ip = min(_export_clients.items(), key=lambda item: item[1][1])[0]
        _export_clients.pop(oldest_ip, None)

    count, window_start = _export_clients.get(client_ip, (0, now))
    if now - window_start >= 60:
        _export_clients[client_ip] = (1, now)
        return
    if count >= _EXPORT_RATE_LIMIT_PER_MINUTE:
        raise HTTPException(
            status_code=429,
            detail="Too Many Requests - export rate limit exceeded",
            headers={"Retry-After": str(max(1, int(60 - (now - window_start))))},
        )
    _export_clients[client_ip] = (count + 1, window_start)


# Request/Response Models
class MaterialConfig(BaseModel):
    """Material system configuration"""
    host_material: str = Field(
        default="palladium",
        description="Host material: palladium, nickel, titanium, lithium, "
        "graphite, silicon_carbide, zirconium, or constantan. "
        "Unknown hosts are withheld; they are not palladium.",
    )
    reactant: str = Field(default="deuterium", description="Reactant: deuterium, hydrogen")


class EnvironmentalConfig(BaseModel):
    """Environmental conditions"""
    temperature: float = Field(default=300.0, ge=1, le=2000, description="Temperature in Kelvin")
    pressure: float = Field(default=101325.0, ge=1, description="Pressure in Pascal")
    pressure_quantity: Optional[str] = Field(
        default=None,
        description=(
            "Quantity the pressure field represents. Acoustic drive amplitude is "
            "not a gas partial pressure. Omitted means unspecified_ambient."
        ),
    )
    electric_field: float = Field(default=1e6, ge=0, description="Electric field in V/m")


class LatticeConfig(BaseModel):
    """Lattice properties configuration"""
    loading_ratio: float = Field(default=0.9, ge=0, le=2, description="H/M loading ratio")
    defect_density: float = Field(default=1e16, ge=0, description="Defect density in m^-3")
    grain_size: float = Field(default=50e-9, ge=1e-12, description="Grain size in meters")
    surface_roughness: float = Field(default=5e-9, ge=1e-12, description="Surface roughness in meters")
    electrolyte_family: str = Field(default="li", description="li, na, k, rb, cs, mixed, other")
    electrolyte_species: Optional[str] = Field(default=None, description="lioh, li2co3, naoh, na2co3, koh, k2co3, mixed, other")
    electrolyte_molarity_mol_l: float = Field(default=0.3, ge=0.0, description="Electrolyte molarity mol/L")
    solvent_type: str = Field(default="d2o", description="Electrolyte solvent type: d2o, h2o, mixed")
    ph_proxy: Optional[float] = Field(default=None, ge=0.0, le=14.0, description="Optional bounded pH proxy (0-14)")
    ionic_strength_proxy: Optional[float] = Field(default=None, ge=0.0, description="Optional bounded ionic-strength proxy")
    h2_absorb_pressure_pa: Optional[float] = Field(
        default=None, ge=0.0,
        description="Optional H2/D2 absorb pressure (Pa) for gas-loading / desorption protocols.",
    )
    desorption_heater_voltage_v: Optional[float] = Field(
        default=None, ge=0.0,
        description="Optional heater voltage for radiant-desorption calorimetry.",
    )
    multilayer_stack: Optional[str] = Field(
        default=None,
        description="Optional multilayer description, e.g. NiCu 6x(Cu 3.8 nm / Ni 20 nm).",
    )
    radiant_calorimetry: bool = Field(
        default=False,
        description="If true, treat heat flow as radiant-spectrum calorimetry (Kasagi BREMS).",
    )
    beam_energy_kev: Optional[float] = Field(
        default=None, ge=0.0,
        description="Optional accelerator beam energy (keV) for thermal-spike / ion-track theories.",
    )
    molecular_beam_species: Optional[str] = Field(
        default=None,
        description="Optional molecular projectile label: D1, D2, or D3.",
    )


class QuantumEffectsConfig(BaseModel):
    """Quantum effects toggles"""
    enable_screening: bool = Field(default=True, description="Enable electron screening")
    enable_qed: bool = Field(default=True, description="Enable double-layer QED effects")
    enable_casimir: bool = Field(default=True, description="Enable Casimir force effects")
    enable_coherence: bool = Field(default=True, description="Enable quantum coherence")
    enable_bubble_dynamics: bool = Field(default=True, description="Enable bubble collapse dynamics")
    enable_rydberg: bool = Field(default=True, description="Enable Rydberg matter effects")


class ElectrolyteConfig(BaseModel):
    """Electrolyte and alkali-ion context for electrolytic LENR runs."""
    family: str = Field(default="li", description="li, na, k, rb, cs, mixed, other")
    species: Optional[str] = Field(default=None, description="Electrolyte species, e.g. lioh, k2co3")
    molarity_mol_l: float = Field(
        default=0.3,
        ge=0.0,
        description="Electrolyte molarity (mol/L), recommended 0.01-1.0.",
    )
    solvent_type: str = Field(default="d2o", description="Electrolyte solvent type: d2o, h2o, mixed")
    ph_proxy: Optional[float] = Field(default=None, ge=0.0, le=14.0, description="Optional bounded pH proxy (0-14)")
    ionic_strength_proxy: Optional[float] = Field(default=None, ge=0.0, description="Optional bounded ionic-strength proxy")


class StimulationConfig(BaseModel):
    """Optional stimulation gates for when/how virtual lab (never auto-flips rate_mode)."""
    letts_laser: bool = Field(
        default=False,
        description="Arm Letts dual-laser / photonic path (ENG-HS-03). Off by default.",
    )
    acoustic_drive: bool = Field(default=False)
    heating_mode: Optional[str] = Field(
        default=None,
        description="Optional joule|resistive|photonic|radiant override (HIP-01).",
    )
    p_joule_watts: Optional[float] = Field(
        default=None, ge=0.0, description="Electrolytic joule drive watts (P_joule)."
    )
    p_resistive_watts: Optional[float] = Field(
        default=None, ge=0.0, description="Resistive/gaseous heater watts (P_resistive)."
    )
    p_photonic_watts: Optional[float] = Field(
        default=None, ge=0.0, description="Absorbed laser watts (P_photonic)."
    )


class SimulationRequest(BaseModel):
    """Full simulation request"""
    material: MaterialConfig = Field(default_factory=MaterialConfig)
    environmental: EnvironmentalConfig = Field(default_factory=EnvironmentalConfig)
    lattice: LatticeConfig = Field(default_factory=LatticeConfig)
    quantum_effects: QuantumEffectsConfig = Field(default_factory=QuantumEffectsConfig)
    electrolyte: ElectrolyteConfig = Field(default_factory=ElectrolyteConfig)
    use_theory_pipeline: bool = Field(default=False, description="Enable theory-pipeline execution path")
    enabled_theories: Optional[List[str]] = Field(default=None, description="Optional list of theory IDs")
    theory_configs: Optional[Dict[str, Dict[str, Any]]] = Field(default=None, description="Optional per-theory config overrides")
    time_steps: int = Field(default=100, ge=10, le=1000)
    total_time: float = Field(default=10.0, ge=0.1, le=1000)
    # --- Additive reaction-rate engine / UQ controls (Phase 8, RR-006). ---
    # Defaults preserve legacy behaviour: conservative two_body mode, no UQ.
    rate_mode: str = Field(
        default="two_body",
        description="Reaction-rate formalism: 'two_body' (reference baseline), "
        "'trapped_state' (speculative TSC), or 'three_body' (speculative "
        "p+e+d cavitation chain).",
    )
    include_uncertainty: bool = Field(
        default=False,
        description="If true, run Sobol UQ on the reaction rate and return credible intervals.",
    )
    uncertainty_scenario: Optional[str] = _uncertainty_scenario_field()
    uncertainty_vary: Optional[List[str]] = _uncertainty_vary_field()
    uncertainty_samples: int = Field(default=256, ge=16, le=MAX_UNCERTAINTY_SAMPLES)
    random_seed: Optional[int] = Field(default=None, description="Deterministic UQ seed.")
    experimental_band: Optional[List[float]] = Field(
        default=None,
        description="Optional [low, high] rate band (m^-3 s^-1) for Bayesian posterior weighting.",
    )
    # Optional lab ingest for Oracle B. None defaults; never auto-flips rate_mode.
    excess_power_W: Optional[float] = Field(default=None, ge=0)
    sigma_Q_W: Optional[float] = Field(default=None, ge=0)
    he4_atoms_per_s: Optional[float] = Field(default=None, ge=0)
    gamma_cps_ul: Optional[float] = Field(default=None, ge=0)
    gamma_efficiency: Optional[float] = Field(default=None, ge=0, le=1)
    p_4_occupation: Optional[float] = Field(default=None, ge=0, le=1)
    observation_lineage: Optional[Dict[str, Any]] = Field(
        default=None,
        description=(
            "Per-observable lineage for Oracle B (import_source, source_id, "
            "optional derived_from). Additive; omitted lineage cannot anchor occurrence."
        ),
    )
    duty_fraction: Optional[float] = Field(
        default=None, ge=0, le=1,
        description="Fraction of total_time with active stimulation (when block).",
    )
    active_volume_m3: Optional[float] = Field(
        default=None,
        gt=0,
        description=(
            "Active volume (m^3) for expected-event bookkeeping. "
            "Required, with duty and duration, before N is estimated."
        ),
    )
    geometry_mode: Optional[str] = Field(
        default=None,
        description="Trap geometry rival: 'fcc_tetrahedral' or 'trap_25pm'.",
    )
    formation_model: Optional[str] = Field(
        default=None,
        description=(
            "Trapped-state formation model: 'legacy_n_sites_p_occ_inv_tau' "
            "(named legacy default) or 'q_tsc_times_eta' (R = Q_tsc · η; "
            "not_computable until q_tsc_m3_s is supplied)."
        ),
    )
    q_tsc_m3_s: Optional[float] = Field(
        default=None,
        ge=0,
        description=(
            "Explicit TSC formation-rate density Q_tsc (m⁻³ s⁻¹). Unconstrained "
            "model assumption; no default. Selecting this (or formation_model="
            "q_tsc_times_eta) uses R = Q_tsc · η."
        ),
    )
    yield_model: Optional[str] = Field(
        default=None,
        description=(
            "Per-cluster yield η model: 'legacy_wkb_rectangle' (default "
            "bookkeeping) or 'unit_yield_paper_estimate' (η = 1 paper estimate)."
        ),
    )
    stimulation: Optional[StimulationConfig] = Field(
        default=None,
        description="Optional laser/acoustic stimulation flags for when block.",
    )
    persist_session_id: Optional[str] = Field(
        default=None,
        description="Optional analytics session id for auto-persist. Additive.",
    )
    persist_source: Optional[str] = Field(
        default=None,
        description="Optional persist source label (auto_persist or simulation_campaign).",
    )
    campaign_preset: Optional[str] = Field(
        default=None,
        description="Optional campaign preset name stored on persisted rows. Additive.",
    )
    campaign_tag: Optional[str] = Field(
        default=None,
        description="Optional campaign cell tag stored as parameters.tag. Additive.",
    )
    literature_id: Optional[str] = Field(
        default=None,
        description="Optional literature_baselines id for Q-anchored campaign cells. Additive.",
    )
    claim_tag: Optional[str] = Field(
        default=None,
        description="Optional EMP/null/disputed/contested/speculative literature tag. Additive.",
    )
    open_question_ids: Optional[List[str]] = Field(
        default=None,
        description="Optional EQ-OPEN-* ids this cell is meant to stress. Additive.",
    )
    parent_execution_id: Optional[str] = Field(
        default=None,
        description=(
            "Execution this export recomputes or derives from. Distinct from "
            "bubble_lattice_run_id, which is an input hash. Additive."
        ),
    )


class EnhancementFactor(BaseModel):
    """Single enhancement factor result"""
    name: str
    value: float
    threshold_met: bool
    equation: str
    category: str
    # Numeric diagnostics plus string provenance (e.g. screening_model id).
    parameters: Dict[str, Any]


def _jsonable_mechanism_parameters(parameters: Dict[str, Any]) -> Dict[str, Any]:
    """Coerce mechanism parameter values for JSON without dropping provenance strings.

    The /mechanisms endpoint previously forced every value through ``float()``,
    which 500'd as soon as a mechanism reported a model identifier.
    """
    out: Dict[str, Any] = {}
    for key, value in (parameters or {}).items():
        if isinstance(value, bool):
            out[key] = value
            continue
        if isinstance(value, (int, float)):
            out[key] = float(value)
            continue
        if isinstance(value, str):
            try:
                out[key] = float(value)
            except ValueError:
                out[key] = value
            continue
        out[key] = value
    return out


class SimulationResponse(BaseModel):
    """Simulation response"""
    success: bool
    enhancement: Dict[str, Any]
    observables: Dict[str, float]
    thresholds: Dict[str, bool]
    time_series: Dict[str, List[float]]
    confidence: float
    contract_version: str
    validation: Dict[str, Any]
    analytics_transparency: Dict[str, Any]
    uncertainty_interval: Dict[str, float]
    falsification_conditions: List[str]
    observables_bridge: Dict[str, Any]
    computation_time: float
    transmutation_validation: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Parkhomov (2018) database lookup for the host/reactant "
            "transmutation pathway. See parkhomov_validation.py."
        ),
    )
    reaction_rate_engine: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Selectable reaction-rate formalism result (claim-tier labelled), "
            "optional Sobol/Bayesian uncertainty summary, and shell-pairing "
            "branching prior. Additive; empty unless requested. See "
            "reaction_rate_engine.py / reaction_rate_uq.py / shell_pairing_prior.py."
        ),
    )
    open_questions: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive researcher virtual lab (lenr-open-questions-v1): two-oracle "
            "determination, Q1–Q5 ledger, three-engine composition. Does not "
            "change contract_version. Never LENR_PROVED."
        ),
    )
    reaction_spec: Dict[str, Any] = Field(
        default_factory=dict, description=_REACTION_SPEC_DESCRIPTION
    )
    reaction_identity_records: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Selected rate branch, exploratory table candidate, and hypothetical "
            "heat scenario as separate records. A table row does not authenticate "
            "the calculated branch. lenr_proved stays false."
        ),
    )
    observables_provenance: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive (Review 03 P1-06): rate-model ID, energy distribution, "
            "log10 rate and value status behind observables.reaction_rate."
        ),
    )
    quantity_results: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive typed results (quantity-results-v1, semantics "
            "v044-finalization-1). Primary reaction_rate is the bare two-body "
            "reference. Unavailable, exact zero, and underflow stay distinct. "
            "Legacy observables keys are unchanged."
        ),
    )


class MechanismResponse(BaseModel):
    """Response for mechanism breakdown"""
    mechanisms: List[Dict[str, Any]]
    total_enhancement: float
    thresholds: Dict[str, bool]


class CompareRequest(BaseModel):
    """Request to compare two systems"""
    system1: str = Field(default="pd_d", description="First system: pd_d, ni_h, ti_d")
    system2: str = Field(default="ni_h", description="Second system: pd_d, ni_h, ti_d")
    temperature: float = Field(default=300.0)
    pressure: float = Field(default=101325.0)


class CompareResponse(BaseModel):
    """Comparison response"""
    system1: Dict[str, Any]
    system2: Dict[str, Any]
    comparison: Dict[str, Any]


# Helper function to create simulation config
def create_simulation_config(request: SimulationRequest) -> Dict[str, Any]:
    """Convert API request to simulation config dict."""
    resolved = require_predictive_electrolyte(resolve_request_electrolyte(request))
    logger.info(
        "Electrolyte source=%s family=%s species=%s molarity=%s solvent=%s",
        resolved.source,
        resolved.family,
        resolved.species,
        resolved.molarity_mol_l,
        resolved.solvent_type,
    )
    electrolyte_family = resolved.family
    electrolyte_species = resolved.species
    electrolyte_molarity = resolved.molarity_mol_l
    return {
        "host_material": request.material.host_material,
        "reactant": request.material.reactant,
        "temperature": request.environmental.temperature,
        "pressure": request.environmental.pressure,
        "electric_field": request.environmental.electric_field,
        "loading_ratio": request.lattice.loading_ratio,
        "defect_density": request.lattice.defect_density,
        "grain_size": request.lattice.grain_size,
        "surface_roughness": request.lattice.surface_roughness,
        "enable_screening": request.quantum_effects.enable_screening,
        "enable_qed": request.quantum_effects.enable_qed,
        "enable_casimir": request.quantum_effects.enable_casimir,
        "enable_coherence": request.quantum_effects.enable_coherence,
        "enable_bubble_dynamics": request.quantum_effects.enable_bubble_dynamics,
        "enable_rydberg": request.quantum_effects.enable_rydberg,
        "electrolyte_family": electrolyte_family,
        "electrolyte_species": electrolyte_species,
        "electrolyte_molarity_mol_l": electrolyte_molarity,
        "electrolyte_solvent_type": resolved.solvent_type,
        "electrolyte_ph_proxy": resolved.ph_proxy,
        "electrolyte_ionic_strength_proxy": resolved.ionic_strength_proxy,
        "use_theory_pipeline": request.use_theory_pipeline,
        "enabled_theories": request.enabled_theories,
        "theory_configs": request.theory_configs,
        "time_steps": request.time_steps,
        "total_time": request.total_time
    }


def _compute_unified_simulation(request: SimulationRequest):
    """Synchronous, CPU-bound part of ``/simulate`` (runs in the threadpool).

    Returns ``(response, model)`` so the async endpoint can attach persistence
    without blocking the event loop during the physics run.
    """
    try:
        require_predictive_electrolyte(resolve_request_electrolyte(request))
        from app.physics_engine.unsupported_host import (
            maybe_withhold_simulate,
            withheld_simulate_fields,
        )
        withheld, support = maybe_withhold_simulate(request)
        if withheld:
            fields = withheld_simulate_fields(request, support)
            response = SimulationResponse(
                contract_version=CONTRACT_VERSION,
                **fields,
            )
            return response, None
        # Import here to avoid circular imports
        from app.physics_engine.unified_lenr_model import (
            UnifiedLENRModel, SimulationConfig, MaterialProperties, ReactantProperties
        )
        
        # Create configuration
        config = SimulationConfig()
        
        # Set material
        config.host_material = MaterialProperties.from_name(request.material.host_material)
        
        # Set reactant
        if request.material.reactant.lower() == "deuterium":
            config.reactant = ReactantProperties.deuterium()
        else:
            config.reactant = ReactantProperties.hydrogen()
        
        # Set environmental conditions
        config.temperature = request.environmental.temperature
        config.pressure = request.environmental.pressure
        config.pressure_quantity = (
            request.environmental.pressure_quantity or "unspecified_ambient"
        )
        config.electric_field = request.environmental.electric_field
        
        # Set lattice properties
        config.loading_ratio = request.lattice.loading_ratio
        config.defect_density = request.lattice.defect_density
        config.grain_size = request.lattice.grain_size
        config.surface_roughness = request.lattice.surface_roughness
        config.beam_energy_kev = request.lattice.beam_energy_kev
        config.molecular_beam_species = request.lattice.molecular_beam_species
        config.h2_absorb_pressure_pa = request.lattice.h2_absorb_pressure_pa
        config.radiant_calorimetry = bool(request.lattice.radiant_calorimetry)
        config.multilayer_stack = request.lattice.multilayer_stack
        config.desorption_heater_voltage_v = request.lattice.desorption_heater_voltage_v

        # Set quantum effect toggles
        config.enable_screening = request.quantum_effects.enable_screening
        config.enable_qed = request.quantum_effects.enable_qed
        config.enable_casimir = request.quantum_effects.enable_casimir
        config.enable_coherence = request.quantum_effects.enable_coherence
        config.enable_bubble_dynamics = request.quantum_effects.enable_bubble_dynamics
        config.enable_rydberg = request.quantum_effects.enable_rydberg
        
        # Set simulation parameters
        config.time_steps = request.time_steps
        config.total_time = request.total_time
        resolved = require_predictive_electrolyte(resolve_request_electrolyte(request))
        config.electrolyte_family = resolved.family
        config.electrolyte_species = resolved.species
        config.electrolyte_molarity_mol_l = resolved.molarity_mol_l
        config.use_theory_pipeline = request.use_theory_pipeline
        config.enabled_theories = request.enabled_theories
        config.theory_configs = request.theory_configs
        stim = request.stimulation
        if stim is not None:
            config.letts_laser = bool(stim.letts_laser)
            config.acoustic_drive = bool(stim.acoustic_drive)
            if stim.heating_mode:
                config.heating_mode = str(stim.heating_mode).strip().lower()
            config.p_joule_watts = stim.p_joule_watts
            config.p_resistive_watts = stim.p_resistive_watts
            config.p_photonic_watts = stim.p_photonic_watts
            # Explicit photonic watts also arm the Letts gate when mode unset.
            if stim.p_photonic_watts is not None and float(stim.p_photonic_watts) > 0.0:
                config.letts_laser = True
                if not config.heating_mode:
                    config.heating_mode = "photonic"
        electrolyte_diagnostics = build_electrolyte_diagnostics(
            electrolyte_family=config.electrolyte_family,
            electrolyte_species=config.electrolyte_species,
            electrolyte_molarity_mol_l=config.electrolyte_molarity_mol_l,
        )
        electrolyte_diagnostics.update(resolved.diagnostics_fields())
        
        # Run simulation
        model = UnifiedLENRModel(config)
        result = model.run_simulation()
        
        # Format response - ensure all numpy types are converted to Python native types
        enhancement_breakdown = {}
        for e in result.enhancement_breakdown:
            enhancement_breakdown[e.name] = {
                "value": float(e.value),
                "threshold_met": bool(e.threshold_met),
                "equation": str(e.equation),
                "category": str(e.category),
                "parameters": {
                    k: (float(v) if isinstance(v, (int, float)) else v)
                    for k, v in e.parameters.items()
                },
            }
        
        # Convert thresholds to Python bools
        thresholds = {k: bool(v) for k, v in result.thresholds_met.items()}

        # Exploratory table candidate. Not the selected rate branch.
        transmutation_validation = lookup_exploratory_table(
            request.material.host_material, request.material.reactant
        )

        # Additive reaction-rate engine + optional UQ + shell-pairing branching.
        # Non-fatal: a failure here must not break the core simulation response.
        reaction_rate_engine_block = _build_rate_engine_block(
            config, float(result.total_enhancement), request,
            transmutation_validation,
        )
        route_mode = "theory_pipeline" if config.use_theory_pipeline else "legacy_unified_model"
        open_questions = _build_simulate_open_questions(
            request=request,
            model=model,
            result=result,
            rate_block=reaction_rate_engine_block,
            route_mode=route_mode,
        )
        simulate_identity = resolve_reaction_identity(config)
        (
            reaction_identity_records,
            transmutation_validation,
            reaction_rate_engine_block,
        ) = _attach_identity_records(
            identity=simulate_identity,
            rate_block=reaction_rate_engine_block,
            transmutation_validation=transmutation_validation,
            loading_ratio=float(request.lattice.loading_ratio),
            rate_basis="uniform_on_state",
            open_questions=open_questions,
        )

        hip04_fields = _hip04_transparency_fields(
            request=request,
            result=result,
            model=model,
        )
        from app.physics_engine.quantity_results import build_quantity_results

        observables = {
            "excess_heat_watts": float(result.excess_heat_watts),
            "tunneling_probability": float(result.tunneling_probability),
            "reaction_rate": float(result.reaction_rate),
            "helium4_rate": float(result.helium4_rate),
            "neutron_rate": float(result.neutron_rate),
        }
        observables_provenance = {"reaction_rate": dict(result.reaction_rate_model)}
        reaction_spec = _reaction_spec_block(
            simulate_identity, request.material.reactant
        )
        try:
            pipeline = getattr(model, "last_pipeline_result", None)
            quantity_results = build_quantity_results(
                rate_block=reaction_rate_engine_block,
                observables=observables,
                observables_provenance=observables_provenance,
                reaction_spec=reaction_spec,
                host_material=request.material.host_material,
                reactant=request.material.reactant,
                temperature_k=float(config.temperature),
                loading_ratio=float(request.lattice.loading_ratio),
                engine_failed=not bool(reaction_rate_engine_block.get("bare_reference")),
                active_volume_m3=request.active_volume_m3,
                duty_fraction=request.duty_fraction,
                pipeline_contributions=getattr(pipeline, "contributions", None),
            )
        except Exception as exc:  # pragma: no cover - additive block must not 500
            logger.warning("Typed quantity_results block skipped: %s", exc)
            quantity_results = build_quantity_results(
                rate_block={},
                observables=observables,
                observables_provenance=observables_provenance,
                reaction_spec=reaction_spec,
                host_material=request.material.host_material,
                reactant=request.material.reactant,
                temperature_k=float(config.temperature),
                loading_ratio=float(request.lattice.loading_ratio),
                engine_failed=True,
                active_volume_m3=request.active_volume_m3,
                duty_fraction=request.duty_fraction,
            )
        observables_provenance = {
            **observables_provenance,
            "excess_heat_watts": {
                "legacy_value_is_scenario": True,
                "canonical_source": "quantity_results.quantities.nuclear_heat",
                "canonical_status": (
                    (quantity_results.get("quantities") or {}).get("nuclear_heat") or {}
                ).get("status"),
            },
            "time_series_kind": "schematic",
        }
        response = SimulationResponse(
            success=True,
            enhancement={
                "total": float(result.total_enhancement),
                "breakdown": enhancement_breakdown
            },
            observables=observables,
            observables_provenance=observables_provenance,
            thresholds=thresholds,
            time_series={
                "time": [float(x) for x in result.time_points],
                "heat_output": [float(x) for x in result.heat_output],
                "enhancement": [float(x) for x in result.enhancement_history]
            },
            confidence=float(result.confidence),
            contract_version=CONTRACT_VERSION,
            validation={
                "route_mode": "theory_pipeline" if config.use_theory_pipeline else "legacy_unified_model",
                "enabled_theories": config.enabled_theories or [],
                "electrolyte_species_family_consistent": electrolyte_diagnostics["species_family_consistent"],
                "electrolyte_support_level": electrolyte_diagnostics["support_level"],
                "heating_mode": result.observables_bridge.get("coupled_heat_he", {}).get(
                    "heating_mode"
                )
                or result.observables_bridge.get("excess_heat", {}).get("heating_mode"),
                "coupled_heat_he_bridged": bool(
                    result.observables_bridge.get("coupled_heat_he", {}).get("bridged")
                ),
                "heat_he_honesty_class": result.observables_bridge.get("excess_heat", {}).get(
                    "honesty_class", "model_output"
                ),
                "model_q_ne_literature_q": bool(
                    result.observables_bridge.get("coupled_heat_he", {}).get(
                        "model_q_ne_literature_q", True
                    )
                ),
                "unified_null_not_literature_residual": bool(
                    result.observables_bridge.get("coupled_heat_he", {}).get(
                        "unified_null_not_literature_residual", False
                    )
                ),
                "letts_off_protocol_dominance_gated": bool(
                    result.observables_bridge.get("coupled_heat_he", {}).get(
                        "letts_off_protocol_dominance_gated",
                        result.observables_bridge.get("coupled_heat_he", {}).get(
                            "letts_gated_off_non_laser", False
                        ),
                    )
                ),
                "miles_heat_scale": hip04_fields.get("miles_heat_scale"),
                "literature_heat_comparison": _literature_heat_comparison_stamp(
                    request=request,
                    result=result,
                    simulated_watts=_canonical_nuclear_watts(quantity_results),
                ),
            },
            analytics_transparency={
                "model_version": settings.APP_VERSION,
                "electrolyte_family": config.electrolyte_family,
                "electrolyte_species": config.electrolyte_species,
                "electrolyte_molarity_mol_l": float(config.electrolyte_molarity_mol_l),
                "electrolyte_diagnostics": electrolyte_diagnostics,
                "is_model_output": True,
                "coupled_heat_he": result.observables_bridge.get("coupled_heat_he", {}),
                "heat_bridge_honesty": result.observables_bridge.get("coupled_heat_he", {}).get(
                    "honesty_labels", {}
                ),
                "model_q_ne_literature_q": True,
                "lenr_proved": False,
                "literature_heat_comparison": _literature_heat_comparison_stamp(
                    request=request,
                    result=result,
                    simulated_watts=_canonical_nuclear_watts(quantity_results),
                ),
                **hip04_fields,
            },
            uncertainty_interval=result.uncertainty_interval,
            falsification_conditions=result.falsification_conditions,
            observables_bridge=result.observables_bridge,
            computation_time=float(result.computation_time),
            transmutation_validation=transmutation_validation,
            reaction_rate_engine=reaction_rate_engine_block,
            open_questions=open_questions,
            reaction_spec=reaction_spec,
            reaction_identity_records=reaction_identity_records,
            quantity_results=quantity_results,
        )
        response.quantity_results = {
            **quantity_results,
            "eligible_for_ranking": True,
            "host_support": support,
        }
        return response, model

    except HTTPException:
        raise
    except Exception as e:
        raise _client_safe_error("Unified simulation error", e)


@router.post("/simulate", response_model=SimulationResponse)
async def run_unified_simulation(request: SimulationRequest):
    """
    Run unified LENR theory simulation.
    
    Calculates all enhancement factors and observables based on
    the unified theoretical framework.
    """
    async with heavy_compute_slot("unified/simulate"):
        response, model = await run_in_threadpool(_compute_unified_simulation, request)
    try:
        from app.services.persist_runs import persist_unified_simulation
        persistence = await persist_unified_simulation(
            request,
            response,
            getattr(model, "last_pipeline_result", None),
            session_id=request.persist_session_id,
            source=request.persist_source or "auto_persist",
        )
        if persistence:
            transparency = dict(response.analytics_transparency or {})
            transparency["persistence"] = persistence
            response.analytics_transparency = transparency
        return response
    except HTTPException:
        raise
    except Exception as e:
        raise _client_safe_error("Unified simulation error", e)

def _build_simulate_open_questions(
    *,
    request: "SimulationRequest",
    model: Any,
    result: Any,
    rate_block: Dict[str, Any],
    route_mode: str,
) -> Dict[str, Any]:
    """Additive virtual lab for /simulate. Empty dict on failure."""
    from app.physics_engine.open_questions import (
        observations_from_obj,
        safe_build_open_questions,
    )

    pipe = getattr(model, "last_pipeline_result", None)
    pipe_enh = float(pipe.combined_enhancement) if pipe is not None else None
    legacy = None if pipe is not None else float(result.total_enhancement)
    enabled = list(request.enabled_theories or [])
    if not enabled and pipe is not None:
        enabled = list(pipe.enabled_theories or [])
    hag = None
    if pipe is not None:
        for contrib in pipe.contributions:
            if getattr(contrib, "theory_id", "") == "hagelstein_phonon":
                hag = contrib.observables
                break
    return safe_build_open_questions(
        route_mode=route_mode,
        rate_mode=request.rate_mode,
        pipeline_combined_enhancement=pipe_enh,
        legacy_geometric_mean=legacy,
        rate_block=rate_block,
        two_body_reference=rate_block.get("two_body_reference"),
        enabled_theories=enabled,
        hagelstein_observables=hag,
        observations=observations_from_obj(request),
        loading_ratio=float(request.lattice.loading_ratio),
        total_time=float(request.total_time),
        duty_fraction=request.duty_fraction,
        active_volume_m3=request.active_volume_m3,
        time_basis_supplied=True,
        geometry_mode=request.geometry_mode,
        stimulation=(
            request.stimulation.model_dump() if request.stimulation else None
        ),
    )


def _compose_rate_block(
    config: Any,
    enhancement: float,
    *,
    mode: str,
    include_uncertainty: bool,
    uncertainty_samples: int,
    random_seed: Optional[int],
    experimental_band: Optional[List[float]],
    material_key: str,
    transmutation_validation: Dict[str, Any],
    geometry_mode: Optional[str] = None,
    p4_occupation: Optional[float] = None,
    uncertainty_scenario: Optional[str] = None,
    uncertainty_vary: Optional[List[str]] = None,
    formation_model: Optional[str] = None,
    q_tsc_m3_s: Optional[float] = None,
    yield_model: Optional[str] = None,
) -> Dict[str, Any]:
    """Shared reaction-rate engine core (RORO), reused by /simulate and /bubble-lattice.

    The point, references and optional UQ all come from the shared rate
    evaluator (Review 03 P0-01; ``enhancement`` is the run's composed f), plus
    the shell-pairing branching prior over matched transmutation products.
    Raises on failure so callers can apply their own defensive fallback.
    """
    from app.physics_engine.unified_lenr_model.rate_block import build_rate_block
    from app.physics_engine.shell_pairing_prior import annotate_branching

    block = build_rate_block(
        config,
        enhancement,
        mode=mode,
        include_uncertainty=include_uncertainty,
        uncertainty_samples=uncertainty_samples,
        random_seed=random_seed,
        experimental_band=experimental_band,
        material_key=material_key,
        geometry_mode=geometry_mode,
        p4_occupation=p4_occupation,
        uncertainty_scenario=uncertainty_scenario,
        uncertainty_vary=uncertainty_vary,
        formation_model=formation_model,
        q_tsc_m3_s=q_tsc_m3_s,
        yield_model=yield_model,
    )

    # Shell-pairing branching prior over the matched transmutation products.
    matches = (transmutation_validation or {}).get("matching_reactions", [])
    if matches:
        block["shell_pairing_branching"] = annotate_branching(matches)

    return block


def _build_rate_engine_block(
    config: Any,
    enhancement: float,
    request: "SimulationRequest",
    transmutation_validation: Dict[str, Any],
) -> Dict[str, Any]:
    """Build the additive reaction-rate-engine response block for /simulate (RORO).

    Returns an empty dict on any failure so the core response is never affected.
    """
    try:
        return _compose_rate_block(
            config,
            enhancement,
            mode=request.rate_mode,
            include_uncertainty=request.include_uncertainty,
            uncertainty_samples=request.uncertainty_samples,
            random_seed=request.random_seed,
            experimental_band=request.experimental_band,
            material_key=(request.material.host_material or "palladium").lower(),
            transmutation_validation=transmutation_validation,
            geometry_mode=request.geometry_mode,
            p4_occupation=request.p_4_occupation,
            uncertainty_scenario=request.uncertainty_scenario,
            uncertainty_vary=request.uncertainty_vary,
            formation_model=request.formation_model,
            q_tsc_m3_s=request.q_tsc_m3_s,
            yield_model=request.yield_model,
        )
    except Exception as exc:  # pragma: no cover - defensive, must not break core
        logger.warning("Reaction-rate engine block skipped: %s", exc)
        return {}


def _kgrp_block_from_timeline(
    timeline: List[Dict[str, Any]],
    drive_frequency_hz: float,
    *,
    simulated_duration_s: Optional[float] = None,
    sound_speed_m_s: float = 1481.0,
) -> Dict[str, Any]:
    """KG-RP harmonic-locking diagnostics (6a) from the collapse timeline (RORO).

    The timeline's normalized_time in [0, 1] spans the whole simulated duration
    (num_cycles drive periods), so it is mapped onto that duration; mapping it
    onto one period multiplied the collapse frequency and wall speed by
    num_cycles (Review 03 M06). The block is a separate scenario on a decimated
    trace: its compression and Mach are not the main solver's extrema, so its
    own inputs are returned with it. Returns an empty dict if diagnostics cannot
    be computed.
    """
    try:
        import numpy as np
        from app.physics_engine.cavitation_kgrp import compute_kgrp_diagnostics

        if not timeline or len(timeline) < 4 or drive_frequency_hz <= 0:
            return {}
        duration_s = float(simulated_duration_s or 1.0 / float(drive_frequency_hz))
        times = np.array(
            [float(p.get("normalized_time", 0.0)) * duration_s for p in timeline]
        )
        radii_m = np.array(
            [float(p.get("radius_um", 0.0)) * 1e-6 for p in timeline]
        )
        diagnostics = compute_kgrp_diagnostics(
            times, radii_m, float(drive_frequency_hz), sound_speed_m_s=float(sound_speed_m_s)
        )
        from app.physics_engine.waveform_decision import sampled_compression_readout

        return {
            **diagnostics.as_dict(),
            "scenario": "kgrp_harmonic_locking_separate",
            "inputs": {
                "drive_frequency_hz": float(drive_frequency_hz),
                "simulated_duration_s": duration_s,
                "sound_speed_m_s": float(sound_speed_m_s),
                "sample_count": int(times.size),
                "trace_source": "enhancement_timeline (uniform normalized_time samples)",
            },
            "not_main_solver_extrema": True,
            "compression_readout": sampled_compression_readout(
                compression_invariant=float(diagnostics.compression_invariant),
                sample_count=int(times.size),
            ),
        }
    except Exception as exc:  # pragma: no cover - defensive, must not break core
        logger.warning("KG-RP diagnostics skipped: %s", exc)
        return {}


def _waveform_decision_block(
    timeline: List[Dict[str, Any]],
    collapse_result: Any,
    collapse_extrema_readout: Dict[str, Any],
    *,
    initial_radius_um: float,
) -> Dict[str, Any]:
    """Timeline cannot override solver minima. Returns {} if the block fails."""
    try:
        from app.physics_engine.waveform_decision import build_waveform_decision

        resolved = (collapse_extrema_readout or {}).get("resolved") or {}
        resolved_min = resolved.get("min_radius_m") or {}
        return build_waveform_decision(
            timeline,
            production_min_radius_um=float(collapse_result.min_radius) * 1e6,
            production_min_time_s=float(collapse_result.collapse_time),
            resolved_min_radius_um=(
                float(resolved_min["value_um"]) if resolved_min.get("value_um") is not None else None
            ),
            resolved_min_time_s=(
                float(resolved_min["time_s"]) if resolved_min.get("time_s") is not None else None
            ),
            initial_radius_um=float(initial_radius_um),
            compression_ratio=float(collapse_result.compression_ratio),
        )
    except Exception as exc:  # pragma: no cover - defensive, must not break core
        logger.warning("Waveform decision block skipped: %s", exc)
        return {}


def build_bubble_rate_engine_block(
    request: "BubbleLatticeRequest",
    collapse_result: Any,
    peak_enhancement: float,
    timeline: List[Dict[str, Any]],
    transmutation_validation: Dict[str, Any],
    *,
    electrolyte_family: str,
    electrolyte_species: Optional[str],
    electrolyte_molarity: float,
) -> Dict[str, Any]:
    """Build the additive reaction-rate-engine block for /bubble-lattice (RORO).

    Adapts the bubble-lattice request into a ``SimulationConfig`` evaluated at the
    LENR-active collapse instant (peak temperature + peak capped enhancement),
    passes that enhancement to ``_compose_rate_block`` (rate + UQ + shell-pairing;
    the diagnostic tunneling probability is recorded in ``inputs`` only) and
    appends KG-RP harmonic-locking diagnostics from the collapse timeline.

    Returns an empty dict on any failure so the core response is never affected.
    """
    try:
        from app.physics_engine.unified_lenr_model import (
            SimulationConfig, MaterialProperties, ReactantProperties,
        )
        from app.physics_engine.unified_lenr_model.cross_sections import (
            calculate_tunneling_probability,
        )

        config = SimulationConfig()
        hm = (request.material.host_material or "palladium").strip().lower()
        config.host_material = MaterialProperties.from_name(hm)

        reactant = (request.material.reactant or "deuterium").strip().lower()
        if reactant == "deuterium":
            config.reactant = ReactantProperties.deuterium()
        elif reactant == "proton":
            config.reactant = ReactantProperties.proton()
        else:
            config.reactant = ReactantProperties.hydrogen()

        # Evaluate the rate at the LENR-active collapse instant rather than at
        # ambient conditions: peak collapse temperature + peak capped enhancement.
        collapse_temperature_k = max(
            float(getattr(collapse_result, "max_temperature", 0.0)),
            float(request.bubble.ambient_temperature_k),
            1.0,
        )
        config.temperature = collapse_temperature_k
        config.loading_ratio = request.lattice.loading_ratio
        config.electrolyte_family = electrolyte_family
        config.electrolyte_species = electrolyte_species
        config.electrolyte_molarity_mol_l = electrolyte_molarity
        config.random_seed = request.random_seed
        config.beam_energy_kev = request.lattice.beam_energy_kev
        config.molecular_beam_species = request.lattice.molecular_beam_species
        config.h2_absorb_pressure_pa = request.lattice.h2_absorb_pressure_pa
        config.radiant_calorimetry = bool(request.lattice.radiant_calorimetry)
        config.multilayer_stack = request.lattice.multilayer_stack
        config.desorption_heater_voltage_v = request.lattice.desorption_heater_voltage_v

        enhancement = max(float(peak_enhancement), 1.0)
        tunneling_probability = float(calculate_tunneling_probability(config, enhancement))

        block = _compose_rate_block(
            config,
            enhancement,
            mode=request.rate_mode,
            include_uncertainty=request.include_uncertainty,
            uncertainty_samples=request.uncertainty_samples,
            random_seed=request.random_seed,
            experimental_band=request.experimental_band,
            material_key=hm,
            transmutation_validation=transmutation_validation,
            geometry_mode=request.geometry_mode,
            p4_occupation=request.p_4_occupation,
            uncertainty_scenario=request.uncertainty_scenario,
            uncertainty_vary=request.uncertainty_vary,
            formation_model=request.formation_model,
            q_tsc_m3_s=request.q_tsc_m3_s,
            yield_model=request.yield_model,
        )

        # Transparency: record the collapse-instant inputs used for the rate.
        block["inputs"] = {
            "evaluated_at": "collapse_peak",
            "temperature_k": collapse_temperature_k,
            "peak_enhancement": float(peak_enhancement),
            "enhancement": enhancement,
            "tunneling_probability": tunneling_probability,
        }

        # KG-RP harmonic-locking diagnostics (speculative_exploratory tier).
        drive_frequency_hz = request.bubble.frequency_khz * 1e3
        kgrp = _kgrp_block_from_timeline(
            timeline,
            drive_frequency_hz,
            simulated_duration_s=request.num_cycles / drive_frequency_hz,
            sound_speed_m_s=request.bubble.sound_speed_m_s,
        )
        if kgrp:
            block["kgrp"] = kgrp

        return block
    except Exception as exc:  # pragma: no cover - defensive, must not break core
        logger.warning("Bubble reaction-rate engine block skipped: %s", exc)
        return {}


def _seed_actually_used(request: SimulationRequest, results: Dict[str, Any]) -> Optional[int]:
    """Return the UQ seed the engine used, including the documented 12345 fallback."""
    engine = results.get("reaction_rate_engine") or {}
    for key in ("uncertainty", "exploratory_uncertainty"):
        block = engine.get(key) or {}
        if isinstance(block, dict) and block.get("seed") is not None:
            return int(block["seed"])
    if request.include_uncertainty:
        return 12345 if request.random_seed is None else int(request.random_seed)
    return request.random_seed


@router.post("/export")
async def export_unified_run(request: SimulationRequest, http_request: Request) -> Dict[str, Any]:
    """Run a simulation and return a reproducible ``lenr-run-export-v1`` envelope.

    Wraps the standard simulate response with seeds, claim tiers, an uncertainty
    summary, provenance, and a deduplicated per-run citation list (RR-017).
    """
    _enforce_export_rate_limit(http_request)
    from app.physics_engine.run_export import build_run_export

    response = await run_unified_simulation(request)
    try:
        env_value = settings.ENVIRONMENT.value  # EnvironmentType enum
    except AttributeError:
        env_value = str(getattr(settings, "ENVIRONMENT", "development"))

    results = response.model_dump()
    from app.services.runtime_manifest import runtime_provenance_block

    runtime = runtime_provenance_block()
    used_seed = _seed_actually_used(request, results)
    quantity_block = results.get("quantity_results") or {}
    execution_id = quantity_block.get("execution_id")
    input_hash = results.get("run_id") or results.get("bubble_lattice_run_id")
    return build_run_export(
        simulation_parameters=request.model_dump(),
        results=results,
        environment=env_value,
        system_preset=f"{request.material.host_material}_{request.material.reactant}",
        seed=used_seed,
        model_version=settings.APP_VERSION,
        execution_id=execution_id,
        parent_execution_id=request.parent_execution_id,
        extra_provenance={
            **runtime,
            "backend_revision": runtime.get("git_sha"),
            "dataset_version": runtime.get("dataset_manifest_hash"),
            "execution_id": execution_id,
            "parent_execution_id": request.parent_execution_id,
            "seed_requested": request.random_seed,
            "seed_used": used_seed,
            "input_hash_run_id": input_hash,
            "input_hash_is_recomputation_identity": False,
        },
    )


@router.get("/mechanisms", response_model=MechanismResponse)
async def get_mechanisms(
    host_material: str = Query(default="palladium"),
    reactant: str = Query(default="deuterium"),
    temperature: float = Query(default=300.0),
    loading_ratio: float = Query(default=0.9)
):
    """
    Get breakdown of all enhancement mechanisms.
    
    Returns detailed information about each mechanism's
    contribution to the total enhancement.
    """
    try:
        from app.physics_engine.unified_lenr_model import (
            UnifiedLENRModel, SimulationConfig, MaterialProperties, ReactantProperties
        )
        
        config = SimulationConfig()
        
        # Set material
        from app.physics_engine.unified_lenr_model.host_support import host_is_supported

        if not host_is_supported(host_material):
            raise HTTPException(
                status_code=400,
                detail="Unsupported host; mechanism summary is withheld.",
            )
        hm = host_material.lower()
        config.host_material = MaterialProperties.from_name(hm)
        
        # Set reactant
        if reactant.lower() == "deuterium":
            config.reactant = ReactantProperties.deuterium()
        else:
            config.reactant = ReactantProperties.hydrogen()
        
        config.temperature = temperature
        config.loading_ratio = loading_ratio
        
        model = UnifiedLENRModel(config)
        summary = model.get_mechanism_summary()
        
        # Convert numpy types to Python native types for JSON serialization
        mechanisms = [
            {
                "name": str(m["name"]),
                "value": float(m["value"]),
                "threshold_met": bool(m["threshold_met"]),
                "equation": str(m["equation"]),
                "category": str(m["category"]),
                "parameters": _jsonable_mechanism_parameters(m.get("parameters") or {}),
            }
            for m in summary["mechanisms"]
        ]
        thresholds = {k: bool(v) for k, v in summary["thresholds"].items()}
        
        return MechanismResponse(
            mechanisms=mechanisms,
            total_enhancement=float(summary["total_enhancement"]),
            thresholds=thresholds
        )

    except HTTPException:
        raise
    except Exception as e:
        raise _client_safe_error("Get mechanisms error", e)


@router.post("/compare", response_model=CompareResponse)
async def compare_systems(request: CompareRequest):
    """
    Compare two material systems.
    
    Useful for comparing Pd-D vs Ni-H or other system configurations.
    """
    try:
        from app.physics_engine.unified_lenr_model import create_simulation

        known_systems = {"pd_d", "ni_h", "ti_d", "pd_h", "ni_d", "li_h", "zro2_pd"}
        unknown = [
            name
            for name in (request.system1, request.system2)
            if str(name) not in known_systems
        ]
        if unknown:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown system type: {', '.join(unknown)}",
            )

        def _compare() -> CompareResponse:
            model1 = create_simulation(
                request.system1,
                temperature=request.temperature,
                pressure=request.pressure,
            )
            model2 = create_simulation(
                request.system2,
                temperature=request.temperature,
                pressure=request.pressure,
            )
            result1 = model1.run_simulation()
            result2 = model2.run_simulation()

            def format_result(result, system_name):
                return {
                    "system": system_name,
                    "total_enhancement": result.total_enhancement,
                    "excess_heat_watts": result.excess_heat_watts,
                    "tunneling_probability": result.tunneling_probability,
                    "confidence": result.confidence,
                }

            comparison = {
                "enhancement_ratio": result1.total_enhancement
                / max(result2.total_enhancement, 1e-10),
                "heat_ratio": result1.excess_heat_watts
                / max(result2.excess_heat_watts, 1e-10),
                "recommended_system": None,
                "recommendation_note": (
                    "No system is recommended. Legacy enhancement and scenario "
                    "heat are not a ranking of canonical nuclear rates."
                ),
            }
            return CompareResponse(
                system1=format_result(result1, request.system1),
                system2=format_result(result2, request.system2),
                comparison=comparison,
            )

        async with heavy_compute_slot("unified/compare"):
            return await run_in_threadpool(_compare)

    except HTTPException:
        raise
    except Exception as e:
        raise _client_safe_error("Compare systems error", e)


@router.get("/presets")
async def get_presets():
    """
    Get available preset configurations.
    
    Returns standard configurations for common LENR systems.
    """
    return {
        "presets": [
            {
                "id": "pd_d_standard",
                "name": "Palladium-Deuterium Standard",
                "description": "Classic Fleischmann-Pons configuration",
                "config": {
                    "host_material": "palladium",
                    "reactant": "deuterium",
                    "temperature": 300,
                    "loading_ratio": 0.9
                }
            },
            {
                "id": "ni_h_rossi",
                "name": "Nickel-Hydrogen (Rossi-type)",
                "description": "High-temperature Ni-H configuration",
                "config": {
                    "host_material": "nickel",
                    "reactant": "hydrogen",
                    "temperature": 600,
                    "loading_ratio": 0.85
                }
            },
            {
                "id": "pd_d_high_loading",
                "name": "High Loading Pd-D",
                "description": "Optimized for maximum loading ratio",
                "config": {
                    "host_material": "palladium",
                    "reactant": "deuterium",
                    "temperature": 350,
                    "loading_ratio": 0.95
                }
            },
            {
                "id": "ti_d_gas",
                "name": "Titanium-Deuterium Gas Loading",
                "description": "Gas-phase loading configuration",
                "config": {
                    "host_material": "titanium",
                    "reactant": "deuterium",
                    "temperature": 400,
                    "pressure": 500000
                }
            }
        ]
    }


@router.get("/equations")
async def get_equations():
    """
    Get all theoretical equations used in the model.
    
    Returns LaTeX-formatted equations with descriptions.
    """
    return {
        "equations": [
            {
                "id": "tunneling_wkb",
                "name": "WKB Tunneling Probability",
                "latex": r"P_{tunnel} = \exp\left(-\frac{2}{\hbar}\int_a^b\sqrt{2m(V(x)-E)}\,dx\right)",
                "description": "Semiclassical tunneling through Coulomb barrier"
            },
            {
                "id": "poisson",
                "name": "Poisson's Equation",
                "latex": r"\nabla^2\phi = -\frac{\rho}{\epsilon_0}",
                "description": "Electric potential from charge distribution"
            },
            {
                "id": "schrodinger",
                "name": "Schrödinger Equation",
                "latex": r"-\frac{\hbar^2}{2m}\nabla^2\psi + V(\mathbf{r})\psi = E\psi",
                "description": "Quantum state of particles"
            },
            {
                "id": "casimir",
                "name": "Casimir Force",
                "latex": r"F_{Casimir} = -\frac{\pi^2\hbar c}{240}\frac{A}{d^4}",
                "description": "Vacuum fluctuation force between surfaces"
            },
            {
                "id": "screening",
                "name": "Screening Enhancement",
                "latex": r"f_{screen} = \exp\left(\frac{\pi\eta U_s}{E}\right)",
                "description": "Electron screening enhancement factor"
            },
            {
                "id": "double_layer",
                "name": "Double Layer Field",
                "latex": r"E = \frac{\Delta V}{d}",
                "description": "Electric field in charge double layer"
            },
            {
                "id": "rydberg_energy",
                "name": "Rydberg Energy Levels",
                "latex": r"E_n = -\frac{13.6\,\text{eV}}{n^2}",
                "description": "Energy of excited atomic states"
            },
            {
                "id": "rayleigh_plesset",
                "name": "Rayleigh-Plesset Equation",
                "latex": r"R\ddot{R} + \frac{3}{2}\dot{R}^2 = \frac{1}{\rho}\left(P_b - P_\infty - \frac{2\sigma}{R}\right)",
                "description": "Bubble collapse dynamics"
            },
            {
                "id": "overlap_probability",
                "name": "Halo Electron Overlap",
                "latex": r"P_{overlap} = \int|\psi_{halo}(r)\psi_{nucleus}(r)|^2\,dr",
                "description": "Electron-nucleus wavefunction overlap"
            },
            {
                "id": "gamow_factor",
                "name": "Gamow Factor",
                "latex": r"G = \exp(-2\pi\eta)",
                "description": "Coulomb barrier penetration factor"
            }
        ]
    }


# ============================================================================
# Bubble-Lattice Unified Simulation Endpoints
# ============================================================================

class BubbleConfig(BaseModel):
    """Bubble parameters for collapse simulation."""
    initial_radius_um: float = Field(default=10.0, ge=0.1, le=100, description="Initial radius in micrometers")
    driving_pressure_bar: float = Field(default=1.5, ge=0.1, le=10, description="Driving pressure amplitude in bar")
    frequency_khz: float = Field(default=20.0, ge=1, le=100, description="Acoustic frequency in kHz")
    # Extended range to 2000 K to support high-temperature Ni-H and elevated experiments
    ambient_temperature_k: float = Field(default=298.0, ge=0, le=2000, description="Ambient temperature in Kelvin")
    # Additive, opt-in. Default keeps the incompressible Rayleigh-Plesset path so
    # every stored baseline stays valid; 'keller_miksis' adds acoustic radiation
    # damping, which matters once the peak wall Mach number approaches ~0.1
    # (reported under collapse_results.bubble_dynamics).
    bubble_dynamics_mode: str = Field(
        default="rayleigh_plesset",
        description="Bubble-dynamics model: 'rayleigh_plesset' (incompressible, "
        "default) or 'keller_miksis' (weakly compressible, retains acoustic "
        "radiation damping).",
    )
    sound_speed_m_s: float = Field(
        default=1481.0,
        gt=0,
        description="Speed of sound in the surrounding liquid (water at 20 C by default).",
    )
    # Additive, opt-in. Used only to classify phase feasibility in the reported
    # pressure_fields block; never fed to the solver. Left unset, phase is "unknown".
    static_pressure_bar: Optional[float] = Field(
        default=None,
        gt=0,
        le=1000,
        description="Declared static absolute pressure in bar (not the acoustic drive). Classification only.",
    )
    temperature_scope: Optional[str] = Field(
        default=None,
        description="What ambient_temperature_k describes: 'liquid', 'host' or 'both'. Unset leaves phase unknown.",
    )


class BubbleLatticeRequest(BaseModel):
    """Request for unified bubble-lattice simulation."""
    bubble: BubbleConfig = Field(default_factory=BubbleConfig)
    material: MaterialConfig = Field(default_factory=MaterialConfig)
    lattice: LatticeConfig = Field(default_factory=LatticeConfig)
    electrolyte: ElectrolyteConfig = Field(default_factory=ElectrolyteConfig)
    num_cycles: int = Field(default=2, ge=1, le=10, description="Number of acoustic cycles to simulate")
    # --- Additive reaction-rate engine / UQ controls (Phase 1, RR-006). ---
    # Defaults preserve legacy behaviour: conservative two_body mode, no UQ, and
    # an empty reaction_rate_engine block unless a non-default mode/UQ is requested.
    rate_mode: str = Field(
        default="two_body",
        description="Reaction-rate formalism: 'two_body' (reference baseline), "
        "'trapped_state' (speculative TSC), or 'three_body' (speculative "
        "p+e+d cavitation chain).",
    )
    include_uncertainty: bool = Field(
        default=False,
        description="If true, run Sobol UQ on the reaction rate and return credible intervals.",
    )
    uncertainty_scenario: Optional[str] = _uncertainty_scenario_field()
    uncertainty_vary: Optional[List[str]] = _uncertainty_vary_field()
    include_dynamics_comparison: bool = Field(
        default=False,
        description=(
            "If true, also run Rayleigh-Plesset and Keller-Miksis on these inputs "
            "with a step/tolerance refinement table (Review 03 M06). Adds several "
            "seconds; diagnostic only."
        ),
    )
    include_km_wall_term_study: bool = Field(
        default=False,
        description=(
            "If true, run the Review 06 opt-in Keller–Miksis wall-term derivative "
            "sensitivity on these inputs (gas-only vs wall-term local troughs, "
            "central-difference check, high-c limit, |M|>=0.1 rejection). "
            "Does not change the production KM derivative. Labelled sensitivity only; "
            "cannot choose a physically superior model without data."
        ),
    )
    enhancement_pressure_choice: str = Field(
        default="reporting_proxy",
        description=(
            "Versioned enhancement pressure choice (lenr-enhancement-pressure-choice-v1, "
            "Review 06 item 9). 'reporting_proxy' (default) keeps the legacy ambient-"
            "normalized proxy as the enhancement input. 'gas_law' opts into the solver "
            "polytropic gas-law pressure for enhancement only. Displayed pressure_bar "
            "and max_pressure_bar stay the reporting proxy. Does not replace the proxy "
            "globally; unknown values fall back to the default."
        ),
    )
    include_zero_drive_diagnostic: bool = Field(
        default=False,
        description=(
            "If true, run the Review 06 engine-only zero-drive initial-state "
            "diagnostic (no field / shipped state / hypothetical rebalanced gas "
            "inventory at Pa = 0). Does not lower the HTTP driving_pressure_bar "
            "floor (0.1 bar) and does not change production defaults. Field "
            "scaling, sign, and permittivity are labelled code assumptions."
        ),
    )
    uncertainty_samples: int = Field(default=256, ge=16, le=MAX_UNCERTAINTY_SAMPLES)
    random_seed: Optional[int] = Field(default=None, description="Deterministic UQ seed.")
    experimental_band: Optional[List[float]] = Field(
        default=None,
        description="Optional [low, high] rate band (m^-3 s^-1) for Bayesian posterior weighting.",
    )
    excess_power_W: Optional[float] = Field(default=None, ge=0)
    sigma_Q_W: Optional[float] = Field(default=None, ge=0)
    he4_atoms_per_s: Optional[float] = Field(default=None, ge=0)
    gamma_cps_ul: Optional[float] = Field(default=None, ge=0)
    gamma_efficiency: Optional[float] = Field(default=None, ge=0, le=1)
    p_4_occupation: Optional[float] = Field(default=None, ge=0, le=1)
    observation_lineage: Optional[Dict[str, Any]] = Field(
        default=None,
        description=(
            "Per-observable lineage for Oracle B (import_source, source_id, "
            "optional derived_from). Additive; omitted lineage cannot anchor occurrence."
        ),
    )
    duty_fraction: Optional[float] = Field(default=None, ge=0, le=1)
    active_volume_m3: Optional[float] = Field(
        default=None,
        gt=0,
        description=(
            "Active volume (m^3) for expected-event bookkeeping. "
            "Required, with duty and drive cycles, before N is estimated. "
            "Simulated duration is num_cycles / frequency_hz."
        ),
    )
    geometry_mode: Optional[str] = Field(default=None)
    formation_model: Optional[str] = Field(
        default=None,
        description=(
            "Trapped-state formation model: 'legacy_n_sites_p_occ_inv_tau' or "
            "'q_tsc_times_eta' (not_computable until q_tsc_m3_s is supplied)."
        ),
    )
    q_tsc_m3_s: Optional[float] = Field(
        default=None,
        ge=0,
        description="Explicit TSC formation-rate density Q_tsc (m⁻³ s⁻¹); no default.",
    )
    yield_model: Optional[str] = Field(
        default=None,
        description="Per-cluster yield η model: legacy_wkb_rectangle or unit_yield_paper_estimate.",
    )
    stimulation: Optional[StimulationConfig] = Field(default=None)
    persist_session_id: Optional[str] = Field(
        default=None,
        description="Optional analytics session id for auto-persist. Additive.",
    )
    persist_source: Optional[str] = Field(
        default=None,
        description="Optional persist source label (auto_persist or simulation_campaign).",
    )
    literature_id: Optional[str] = Field(
        default=None,
        description="Optional literature_baselines id stored on persisted rows. Additive.",
    )
    campaign_preset: Optional[str] = Field(
        default=None,
        description="Optional campaign preset name stored on persisted rows. Additive.",
    )
    campaign_tag: Optional[str] = Field(
        default=None,
        description="Optional campaign cell tag stored as parameters.tag. Additive.",
    )
    claim_tag: Optional[str] = Field(
        default=None,
        description="Optional EMP/null/disputed/contested/speculative literature tag. Additive.",
    )
    open_question_ids: Optional[List[str]] = Field(
        default=None,
        description="Optional EQ-OPEN-* ids this cell is meant to stress. Additive.",
    )
    theory_result: Optional[Dict[str, Any]] = Field(
        default=None,
        description=(
            "Optional Theory Testbed result already computed in the client. "
            "Persisted as labeled pipeline_scores; not multiplied into peak enhancement."
        ),
    )
    pipeline_scores: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Optional pre-built pipeline_scores. Not multiplied into peak enhancement.",
    )


class BubbleLatticeResponse(BaseModel):
    """Response from bubble-lattice simulation."""
    success: bool
    contract_version: str = Field(
        default=CONTRACT_VERSION,
        description="Canonical response contract version for unified bubble-lattice payload.",
    )
    collapse_results: Dict[str, Any]
    proton_phases: Dict[str, float]
    enhancement_timeline: List[Dict[str, Any]]
    spacetime_sample_buffer: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive compact spacetime sample buffer (R, T, E, enhancement, "
            "optional occupancy) for the 3D viz engine-sample player "
            "(lenr-spacetime-sample-v1). Does not invent host-melt channels."
        ),
    )
    viz_channels: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive optional viz channel map for HUD bindings (VIZ-03). "
            "Melt / P_* heating modes stay null until Prefer-merged."
        ),
    )
    pressure_fields: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive separated pressure fields (static absolute, acoustic amplitude, "
            "internal gas, vapor) with the 500 K-style temperature reference and a "
            "phase verdict that stays 'unknown' when underspecified (Review 03 M05)."
        ),
    )
    collapse_trajectory: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive downsampled Rayleigh-Plesset trajectory (time, radius, "
            "wall velocity) from the integrated solution the peak conditions "
            "came from. Previously the series never left the engine, so no "
            "client could plot the actual collapse curve. Endpoints, radius "
            "extrema, signed wall-speed extrema, and fitted vertices are kept "
            "before the stride fills the budget (Review 06/07 retention)."
        ),
    )
    pressure_trace: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive per-sample pressure trace on the retained collapse grid "
            "(Review 06): solver gas law, reporting proxy, and wall terms. "
            "Blank cells are JSON null. Not an enhancement input."
        ),
    )
    pressure_basis: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive names and laws for each pressure series, including which "
            "quantity enhancement currently consumes."
        ),
    )
    schedule_provenance: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive presentation-schedule provenance: phase names, MINIMUM "
            "anchoring, and timeline seconds. Phase names are not motion labels."
        ),
    )
    collapse_uncertainty: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive, opt-in Sobol conditional model ranges for the collapse "
            "observables and the mechanism breakdown. Populated only when "
            "include_uncertainty is true. These ranges are not measurement "
            "coverage and are not predictive intervals."
        ),
    )
    run_id: str = Field(
        default="",
        description=(
            "Additive calculation identity shared by estimates and any attached "
            "bands on this bubble-lattice response."
        ),
    )
    quantity_identity: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive quantity_id / model_id / run_id / scope for the "
            "electrolyte-adjusted headline factor. Not joinable to "
            "collapse_uncertainty.mechanisms.total."
        ),
    )
    model_dependencies: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive Used-by map for controls on this bubble-lattice path."
        ),
    )
    rate_observation_window: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive startup maximum, per-cycle statistic, integrated count, "
            "and named observation window for the reported peak rate."
        ),
    )
    dynamics_comparison: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive, opt-in RP vs KM comparison on identical inputs "
            "(rp-km-comparison-v1, Review 03 M06): resolved extrema with their own "
            "times, refinement table, energy residual, solver-switch check and a "
            "synchronized rate timeline. Populated only when "
            "include_dynamics_comparison is true."
        ),
    )
    km_wall_term_study: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive, opt-in Keller–Miksis wall-term derivative study "
            "(km-wall-term-study-v1, Review 06 §03). Populated only when "
            "include_km_wall_term_study is true. Production KM stays gas-term only."
        ),
    )
    enhancement_pressure_choice: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive versioned enhancement pressure-choice provenance "
            "(lenr-enhancement-pressure-choice-v1, Review 06 item 9). Names the "
            "active enhancement input; default remains reporting_proxy."
        ),
    )
    zero_drive_diagnostic: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive, opt-in Review 06 engine-only zero-drive initial-state "
            "diagnostic (zero-drive-initial-state-v1). Populated only when "
            "include_zero_drive_diagnostic is true. Uses Pa = 0 inside the "
            "diagnostic only; HTTP driving_pressure_bar floor stays 0.1 bar."
        ),
    )
    peak_conditions: Dict[str, Any]  # Changed from Dict[str, float] to allow enhancement_breakdown dict
    electrolyte_diagnostics: Dict[str, Any] = {}
    validation: Dict[str, Any] = {}
    observables_bridge: Dict[str, Any] = {}
    regime_validity_flags: Dict[str, bool] = {}
    unsupported_extrapolation_flags: Dict[str, bool] = {}
    transmutation_validation: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Parkhomov (2018) database lookup for the host/reactant "
            "transmutation pathway."
        ),
    )
    reaction_rate_engine: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive collapse-instant reaction-rate result (claim-tier "
            "labelled), optional Sobol/Bayesian uncertainty summary, shell-pairing "
            "branching prior, and KG-RP harmonic-locking diagnostics. Empty unless "
            "the engine could be evaluated. See build_bubble_rate_engine_block."
        ),
    )
    open_questions: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additive researcher virtual lab (lenr-open-questions-v1). "
            "Does not change contract_version. Never LENR_PROVED."
        ),
    )
    reaction_spec: Dict[str, Any] = Field(
        default_factory=dict, description=_REACTION_SPEC_DESCRIPTION
    )
    reaction_identity_records: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Selected rate branch, exploratory table candidate, and hypothetical "
            "heat scenario as separate records. A table row does not authenticate "
            "the calculated branch. lenr_proved stays false."
        ),
    )


@router.post("/bubble-lattice", response_model=BubbleLatticeResponse)
async def run_bubble_lattice_simulation(request: BubbleLatticeRequest):
    """
    Run unified bubble-lattice interaction simulation.
    
    Models electrodynamic ionic double-layer bubble collapse onto lattice-loaded
    materials, with proton phase transitions through force regimes.
    
    This endpoint simulates the core LENR mechanism where acoustic cavitation
    creates extreme conditions at bubble collapse, potentially enabling
    nuclear reactions through multiple enhancement mechanisms.
    
    ## Request Parameters
    
    ### Bubble Configuration (bubble)
    - **initial_radius_um** (float, 0.1-100): Initial bubble radius in micrometers.
      Typical values: 5-20 μm for sonoluminescence.
    - **driving_pressure_bar** (float, 0.1-10): Acoustic driving pressure amplitude.
      Higher values = more violent collapse.
    - **frequency_khz** (float, 1-100): Acoustic frequency. 20-40 kHz typical for LENR.
    - **ambient_temperature_k** (float, 0-2000): Ambient liquid temperature in Kelvin.
      Supports room temperature through high-temperature Ni-H / Rossi-type experiments.
    
    ### Material Configuration (material)
    - **host_material** (str): supported host key; unknown hosts are withheld and are not palladium
    - **reactant** (str): "deuterium", "hydrogen", or "proton"
    
    ### Lattice Configuration (lattice)
    - **loading_ratio** (float, 0-1): H/M or D/M atomic ratio. 0.9+ for LENR activity.
    - **defect_density** (float, ≥0): Defect density in m⁻³. Higher = more reaction sites.
    - **grain_size** (float, ≥1e-12): Grain size in meters.
    - **surface_roughness** (float, ≥1e-12): Surface roughness in meters.
    
    ### Simulation Parameters
    - **num_cycles** (int, 1-10): Number of acoustic cycles to simulate.
    
    ## Response Format
    
    ### collapse_results
    - **min_radius_um**: Minimum radius achieved during collapse (μm)
    - **max_temperature_k**: Peak temperature at collapse (K)
    - **max_pressure_bar**: Peak pressure at collapse (bar)
    - **compression_ratio**: Ratio of initial to minimum radius
    - **collapse_time_us**: Time to reach minimum radius (μs)
    - **peak_field_v_m**: Peak electric field at double layer (V/m)
    - **peak_enhancement**: Total enhancement factor at collapse
    
    ### proton_phases
    Distribution of protons across phase states:
    - **FREE**: Electromagnetic force dominant
    - **SCREENED**: Electron screening active
    - **CAPTURE_READY**: Strong force becoming significant
    - **NUCLEAR**: Nuclear reaction conditions met
    
    ### enhancement_timeline
    List of enhancement factors over the bubble cycle, each containing:
    - **time**: Time in seconds
    - **phase**: Current collapse phase (EXPANSION, COLLAPSE, MINIMUM, REBOUND; then repeats)
    - **radius**: Current bubble radius (m)
    - **total_enhancement**: Combined enhancement factor
    - **screening**, **qed**, **casimir**, **rydberg**, **compression**: Individual factors
    
    ### peak_conditions
    Conditions at the moment of maximum enhancement:
    - **temperature_k**, **pressure_gpa**, **electric_field_v_m**
    - **enhancement_factor**: Peak total enhancement
    - **enhancement_breakdown**: Detailed breakdown of all contributing factors
    """
    async with heavy_compute_slot("unified/bubble-lattice"):
        response = await run_in_threadpool(_compute_bubble_lattice_simulation, request)
    try:
        from app.services.persist_runs import persist_bubble_lattice
        persistence = await persist_bubble_lattice(
            request,
            response,
            session_id=request.persist_session_id,
            source=request.persist_source or "auto_persist",
        )
        if persistence:
            validation = dict(response.validation or {})
            validation["persistence"] = persistence
            response.validation = validation
        return response
    except HTTPException:
        raise
    except Exception as e:
        raise _client_safe_error("Bubble-lattice simulation error", e)


def _compute_bubble_lattice_simulation(request: BubbleLatticeRequest) -> BubbleLatticeResponse:
    """Synchronous, CPU-bound part of ``/bubble-lattice`` (runs in the threadpool)."""
    require_predictive_electrolyte(resolve_request_electrolyte(request))
    # Log incoming request for debugging
    logger.info(f"Bubble-lattice request received:")
    logger.info(f"  Bubble: radius={request.bubble.initial_radius_um}μm, pressure={request.bubble.driving_pressure_bar}bar, freq={request.bubble.frequency_khz}kHz, temp={request.bubble.ambient_temperature_k}K")
    logger.info(f"  Material: host={request.material.host_material}, reactant={request.material.reactant}")
    logger.info(f"  Lattice: loading={request.lattice.loading_ratio}, defects={request.lattice.defect_density}, roughness={request.lattice.surface_roughness}")
    logger.info(f"  Cycles: {request.num_cycles}")
    
    try:
        # Input validation
        if request.bubble.initial_radius_um <= 0 or request.bubble.initial_radius_um > 1000:
            raise HTTPException(
                status_code=400,
                detail="Initial bubble radius must be between 0 and 1000 μm"
            )
        
        if request.bubble.driving_pressure_bar < 0 or request.bubble.driving_pressure_bar > 10:
            raise HTTPException(
                status_code=400,
                detail="Driving pressure must be between 0 and 10 bar"
            )
        
        if request.bubble.frequency_khz < 1 or request.bubble.frequency_khz > 100:
            raise HTTPException(
                status_code=400,
                detail="Frequency must be between 1 and 100 kHz"
            )
        
        if request.bubble.ambient_temperature_k < 0 or request.bubble.ambient_temperature_k > 2000:
            raise HTTPException(
                status_code=400,
                detail="Temperature must be between 0 and 2000 K"
            )
        
        if request.lattice.loading_ratio < 0 or request.lattice.loading_ratio > 1:
            raise HTTPException(
                status_code=400,
                detail="Loading ratio must be between 0 and 1"
            )
        
        if request.lattice.defect_density < 0:
            raise HTTPException(
                status_code=400,
                detail="Defect density must be non-negative"
            )
        
        if request.lattice.surface_roughness < 0:
            raise HTTPException(
                status_code=400,
                detail="Surface roughness must be non-negative"
            )
        
        hm = request.material.host_material.strip().lower()
        if not hm:
            raise HTTPException(
                status_code=400,
                detail="Host material is required"
            )
        from app.physics_engine.unified_lenr_model.host_support import host_is_supported

        if not host_is_supported(hm):
            raise HTTPException(
                status_code=400,
                detail="Unsupported host; bubble-lattice rate is withheld and palladium is not substituted.",
            )
        
        if request.material.reactant not in ['deuterium', 'hydrogen', 'proton']:
            raise HTTPException(
                status_code=400,
                detail="Reactant must be one of: deuterium, hydrogen, proton"
            )
        
        from app.physics_engine.bubble_lattice_interaction import (
            SCHWINGER_CRITICAL_FIELD_V_M,
            BubbleLatticeInteraction,
            BubbleParameters,
            LatticeParameters,
        )

        # Create bubble parameters
        # An unrecognised mode falls back to the incompressible default rather than
        # erroring, matching how rate_mode handles bad input.
        requested_dynamics_mode = str(request.bubble.bubble_dynamics_mode or "").lower()
        dynamics_mode = (
            requested_dynamics_mode
            if requested_dynamics_mode in {"rayleigh_plesset", "keller_miksis"}
            else "rayleigh_plesset"
        )
        bubble_params = BubbleParameters(
            initial_radius=request.bubble.initial_radius_um * 1e-6,
            driving_pressure=request.bubble.driving_pressure_bar * 1e5,
            frequency=request.bubble.frequency_khz * 1e3,
            ambient_temperature=request.bubble.ambient_temperature_k,
            bubble_dynamics_mode=dynamics_mode,
            sound_speed=request.bubble.sound_speed_m_s,
        )
        phase_solvent = require_predictive_electrolyte(
            resolve_request_electrolyte(request)
        ).solvent_type
        phase_fields = build_pressure_fields(
            PressureFieldsInput(
                ambient_temperature_k=float(request.bubble.ambient_temperature_k),
                acoustic_amplitude_pa=float(bubble_params.driving_pressure),
                solver_static_pressure_pa=float(bubble_params.ambient_pressure),
                initial_gas_pressure_pa=float(
                    bubble_params.ambient_pressure
                    + 2.0 * bubble_params.surface_tension / bubble_params.initial_radius
                ),
                solvent_type=str(phase_solvent or "unknown"),
                declared_static_pressure_pa=(
                    None
                    if request.bubble.static_pressure_bar is None
                    else float(request.bubble.static_pressure_bar) * 1e5
                ),
                temperature_scope=(request.bubble.temperature_scope or "").strip().lower() or None,
            )
        )
        from app.physics_engine.pressure_fields import phase_support_verdict

        phase_verdict = phase_support_verdict(phase_fields.get("phase"))
        if phase_verdict["solvent_below_saturation"]:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Declared solvent would boil below saturation; "
                    "bubble-lattice rate is withheld. Host phase is unmodelled."
                ),
            )
        from app.physics_engine.bubble_simulated_duration import simulated_duration_s

        drive_frequency_hz = float(bubble_params.frequency)
        run_duration_s = simulated_duration_s(request.num_cycles, drive_frequency_hz)
        if run_duration_s is None:
            raise HTTPException(
                status_code=400,
                detail="Drive cycles and frequency must give a positive simulated duration",
            )
        
        # Create lattice parameters from the supported host table.
        # bulk_modulus must be copied through: Casimir strain is P/K, and Li's K is
        # ~16x softer than Pd — dropping it silently forced every host onto Pd.
        base = LatticeParameters.for_material(request.material.host_material)
        reaction_identity = reaction_identity_for_request(
            host_material=request.material.host_material,
            reactant=request.material.reactant,
            loading_ratio=request.lattice.loading_ratio,
        )
        lattice_params = LatticeParameters(
            host_material=request.material.host_material,
            loading_ratio=request.lattice.loading_ratio,
            defect_density=request.lattice.defect_density,
            surface_roughness=request.lattice.surface_roughness,
            lattice_constant=base.lattice_constant,
            electron_density=base.electron_density,
            debye_temperature=base.debye_temperature,
            work_function=base.work_function,
            fermi_energy=base.fermi_energy,
            screening_potential=base.screening_potential,
            bulk_modulus=base.bulk_modulus,
            reaction=reaction_identity.spec if reaction_identity.spec.has_kinematics else None,
        )
        
        # Run bubble collapse simulation. When the caller left the default
        # Rayleigh-Plesset mode and peak Mach exceeds the compressibility
        # threshold, re-run with Keller-Miksis so bounds and peak conditions
        # reflect acoustic radiation damping (EQ-BBL-LIM-01 / §9C.11).
        from app.physics_engine.rp_km_comparison import (
            KM_AUTO_MACH_THRESHOLD as _KM_AUTO_MACH_THRESHOLD,
        )
        model = BubbleLatticeInteraction(bubble_params, lattice_params)
        collapse_result = model.simulate_collapse(num_cycles=request.num_cycles)
        bounds_solver_used = dynamics_mode
        km_auto_selected = False
        # Keep the Rayleigh-Plesset run so sampled and resolved RP Mach survive a switch.
        rp_model = model
        rp_collapse_result = collapse_result
        if dynamics_mode != "rayleigh_plesset":
            rp_params = BubbleParameters(
                initial_radius=bubble_params.initial_radius,
                driving_pressure=bubble_params.driving_pressure,
                frequency=bubble_params.frequency,
                ambient_temperature=bubble_params.ambient_temperature,
                bubble_dynamics_mode="rayleigh_plesset",
                sound_speed=bubble_params.sound_speed,
            )
            rp_model = BubbleLatticeInteraction(rp_params, lattice_params)
            rp_collapse_result = rp_model.simulate_collapse(num_cycles=request.num_cycles)
        if (
            dynamics_mode == "rayleigh_plesset"
            and float(collapse_result.bubble_dynamics.get("peak_mach", 0.0)) >= _KM_AUTO_MACH_THRESHOLD
        ):
            bubble_params.bubble_dynamics_mode = "keller_miksis"
            model = BubbleLatticeInteraction(bubble_params, lattice_params)
            collapse_result = model.simulate_collapse(num_cycles=request.num_cycles)
            bounds_solver_used = "keller_miksis"
            km_auto_selected = True
        bubble_dynamics_report = dict(collapse_result.bubble_dynamics or {})
        bubble_dynamics_report["bounds_solver_used"] = bounds_solver_used
        bubble_dynamics_report["km_auto_selected"] = km_auto_selected
        from app.physics_engine.solver_gas_labels import attach_solver_gas_labels

        # Additive labels only. Do not set gas_type from the reactant, and do
        # not replace compressibility_regime or production solver selection.
        bubble_dynamics_report = attach_solver_gas_labels(
            bubble_dynamics_report,
            bubble_params,
            bounds_solver_used,
        )
        
        # Clamp peak enhancement to the theory-level cap (constants.py)
        # Absent/empty top-level chemistry inherits the legacy lattice block.
        # A populated top-level block owns the whole chemistry record.
        resolved = require_predictive_electrolyte(resolve_request_electrolyte(request))
        logger.info(
            "Bubble-lattice electrolyte source=%s family=%s species=%s molarity=%s solvent=%s",
            resolved.source,
            resolved.family,
            resolved.species,
            resolved.molarity_mol_l,
            resolved.solvent_type,
        )
        family = resolved.family
        species = resolved.species
        molarity = float(resolved.molarity_mol_l)
        solvent_type = resolved.solvent_type
        ph_proxy = resolved.ph_proxy
        ionic_strength_proxy = resolved.ionic_strength_proxy
        evidence_weight = get_electrolyte_evidence_weight(family)
        alkali_activity_factor = compute_alkali_activity_factor(molarity)
        electrolyte_multiplier = compute_electrolyte_activity_multiplier(family, molarity, species)
        species_family_consistent = check_species_family_consistency(family, species)
        electrolyte_diagnostics = build_electrolyte_diagnostics(
            electrolyte_family=family,
            electrolyte_species=species,
            electrolyte_molarity_mol_l=molarity,
        )
        electrolyte_diagnostics.update({
            "solvent_type": solvent_type,
            "ph_proxy": ph_proxy,
            "ionic_strength_proxy": ionic_strength_proxy,
            **resolved.diagnostics_fields(),
        })

        from app.physics_engine.pressure_choice import (
            build_enhancement_pressure_choice,
            normalize_enhancement_pressure_choice,
            resolve_enhancement_pressure_pa,
        )

        pressure_choice = normalize_enhancement_pressure_choice(
            request.enhancement_pressure_choice
        )
        enhancement_pressure_choice_block = build_enhancement_pressure_choice(
            pressure_choice
        )
        # Peak display pressure (max_pressure_bar) stays the reporting proxy.
        # Enhancement may opt into the solver gas law via the versioned choice.
        peak_conditions_for_choice = model.conditions_at_radius(
            float(collapse_result.min_radius)
        )
        peak_enhancement_pressure_pa = resolve_enhancement_pressure_pa(
            model, peak_conditions_for_choice, pressure_choice
        )
        if pressure_choice == "reporting_proxy":
            peak_enhancement_pressure_pa = float(collapse_result.max_pressure)

        # Calculate enhancement breakdown at peak conditions. Fold the electrolyte
        # multiplier into the same product as the other mechanisms so
        # peak_conditions.enhancement_factor and enhancement_breakdown.total agree.
        peak_enhancement_breakdown = model._calculate_enhancement_breakdown(
            collapse_result.max_temperature,
            peak_enhancement_pressure_pa,
            collapse_result.double_layer_field_peak,
            collapse_result.compression_ratio
        )
        peak_enhancement_breakdown["electrolyte"] = float(electrolyte_multiplier)

        # Mechanism-level provenance: which screening kernel and cited potential
        # were used, and whether the Casimir term is inside its continuum domain.
        # Both were previously unreported, so a client could not tell that every
        # host screened identically or that Casimir was being extrapolated.
        from app.physics_engine.screening_kernel import (
            compute_screening_enhancement,
            screening_omission_annotation,
        )

        peak_screening = compute_screening_enhancement(
            temperature_k=collapse_result.max_temperature,
            material=request.material.host_material,
            screening_potential_ev=lattice_params.screening_potential,
            reaction=lattice_params.reaction,
        )
        mechanism_provenance = {
            "screening": {
                "model": peak_screening["model"],
                "screening_potential_ev": peak_screening["screening_potential_ev"],
                "screening_potential_range_ev": peak_screening["screening_potential_range_ev"],
                "thermal_energy_ev": peak_screening["thermal_energy_ev"],
                "sommerfeld_parameter": peak_screening["sommerfeld_parameter"],
                # Uncapped magnitude in log space: exp() of the raw exponent
                # overflows float64 at collapse temperatures.
                "log10_enhancement_raw": peak_screening["log10_enhancement_raw"],
                "is_saturated": peak_screening["is_saturated"],
                # EQ-ASSEN-DOM-01 / Lean Assenbaum.applicable — distinct from
                # exceeds_adiabatic_limit (RR-007 metal vs gas-target floor).
                "assenbaum_applicable": peak_screening["assenbaum_applicable"],
                "formula_claimed": peak_screening["formula_claimed"],
                "domain_equation_id": peak_screening["domain_equation_id"],
                # F07 accuracy license: U_e/E ≤ ε; no physical Assenbaum outside.
                "ue_over_e": peak_screening["ue_over_e"],
                "accuracy_licensed": peak_screening["accuracy_licensed"],
                "accuracy_max_ue_over_e": peak_screening["accuracy_max_ue_over_e"],
                "approximation_license": peak_screening["approximation_license"],
                "expansion_parameter": peak_screening["expansion_parameter"],
                # Review 03 P0-05: uncapped physical value, its status, and the
                # presentation ceiling / scenario constraint kept apart.
                "physical_enhancement": peak_screening["physical_enhancement"],
                "physical_log10_enhancement": peak_screening["physical_log10_enhancement"],
                "physical_status": peak_screening["physical_status"],
                "presentation_ceiling": peak_screening["presentation_ceiling"],
                "scenario_constraint_id": peak_screening["scenario_constraint_id"],
                "scenario_max_enhancement": peak_screening["scenario_max_enhancement"],
                "physical_exceeds_scenario_max": peak_screening[
                    "physical_exceeds_scenario_max"
                ],
                "accuracy_equation_id": peak_screening["accuracy_equation_id"],
                "exceeds_adiabatic_limit": peak_screening["exceeds_adiabatic_limit"],
                "citations": peak_screening["citations"],
                "reaction_id": peak_screening["reaction_id"],
                "reaction_source": peak_screening["reaction_source"],
                "reduced_mass_amu": peak_screening["reduced_mass_amu"],
            },
            "casimir": model.casimir_domain_validity(collapse_result.max_pressure),
            "qed": {
                "model": "heisenberg_euler_weak_field",
                "critical_field_v_m": SCHWINGER_CRITICAL_FIELD_V_M,
                "note": (
                    "eps_eff = 1 + (2 alpha / 45 pi)(E/E_cr)^2 with E_cr the "
                    "Schwinger limit; negligible at attainable collapse fields."
                ),
            },
            "rydberg": {
                "model": "log_bounded_orbital_overlap",
                "max_enhancement": BubbleLatticeInteraction.RYDBERG_MAX_ENHANCEMENT,
            },
        }
        # Apply the theory display ceiling, but keep the raw value and an explicit
        # saturation flag per mechanism. Clamping alone made unrelated mechanisms
        # (qed/casimir/rydberg/compression) all print the ceiling, erasing the
        # breakdown's information content.
        peak_enhancement_breakdown, peak_saturation = _finalize_enhancement_breakdown(
            peak_enhancement_breakdown,
            MAX_ENHANCEMENT_FACTOR,
            mechanism_raw_log10={
                "screening": peak_screening["log10_enhancement_raw"],
            },
            mechanism_annotations={
                "screening": screening_omission_annotation(peak_screening),
            },
        )
        capped_enhancement = float(
            peak_enhancement_breakdown.get("prediction", {})
            .get("claim_tier_display", {})
            .get("total", peak_enhancement_breakdown.get("total", MAX_ENHANCEMENT_FACTOR))
        )
        corrected_proton_phases = model._calculate_proton_phases(
            collapse_result.max_temperature,
            collapse_result.double_layer_field_peak,
            capped_enhancement,
        )
        nuclear_fraction = float(corrected_proton_phases.get("NUCLEAR", 0.0))
        contradiction_reason_code = "none"
        has_contradiction = False
        if capped_enhancement >= MAX_ENHANCEMENT_FACTOR and nuclear_fraction <= 0.0:
            contradiction_reason_code = "threshold_boundary"
            has_contradiction = True
        elif "NUCLEAR" not in corrected_proton_phases:
            contradiction_reason_code = "missing_phase_data"
            has_contradiction = True
        elif not species_family_consistent:
            contradiction_reason_code = "inconsistent_mode"
            has_contradiction = True
        
        # Generate enhancement timeline with breakdown
        import numpy as np
        
        def sanitize_float(value, default=0.0):
            """Sanitize float values to ensure JSON compatibility."""
            if value is None or (isinstance(value, float) and (math.isnan(value) or math.isinf(value))):
                return default
            return float(value)
        
        def sanitize_dict(d, default=0.0):
            """Recursively sanitize a dict of float values.

            Nested dicts must be walked too, otherwise a non-finite float inside
            a sub-dict (e.g. the saturation report) reaches the JSON encoder and
            fails the response.
            """
            sanitized = {}
            for k, v in d.items():
                if isinstance(v, dict):
                    sanitized[k] = sanitize_dict(v, default)
                elif isinstance(v, bool) or not isinstance(v, (int, float)):
                    sanitized[k] = v
                else:
                    sanitized[k] = sanitize_float(v, default)
            return sanitized
        
        timeline = []
        timeline_duration_s = float(run_duration_s)
        for t in np.linspace(0, 1, 50):
            instant = model.calculate_instantaneous_enhancement(
                t, pressure_choice=pressure_choice
            )
            # Display pressure_bar stays the reporting proxy (Review 06 labels).
            # Enhancement uses the versioned pressure choice (default: proxy).
            display_pressure_pa = float(
                instant["conditions"].get("pressure")
                or (
                    bubble_params.ambient_pressure
                    * instant["conditions"]["compression"]
                    ** (3.0 * bubble_params.polytropic_index)
                )
            )
            pressure_pa = float(
                instant.get("enhancement_pressure_pa") or display_pressure_pa
            )
            instant_breakdown = model._calculate_enhancement_breakdown(
                instant["conditions"]["temperature"],
                pressure_pa,
                instant["conditions"]["electric_field"],
                instant["conditions"]["compression"]
            )
            instant_breakdown["electrolyte"] = float(electrolyte_multiplier)
            instant_screening = compute_screening_enhancement(
                temperature_k=instant["conditions"]["temperature"],
                material=request.material.host_material,
                screening_potential_ev=lattice_params.screening_potential,
                reaction=lattice_params.reaction,
            )
            capped_instant_breakdown, instant_saturation = _finalize_enhancement_breakdown(
                instant_breakdown,
                MAX_ENHANCEMENT_FACTOR,
                mechanism_raw_log10={
                    "screening": instant_screening["log10_enhancement_raw"],
                },
                mechanism_annotations={
                    "screening": screening_omission_annotation(instant_screening),
                },
            )
            capped_instant_enhancement = float(
                capped_instant_breakdown.get("prediction", {})
                .get("claim_tier_display", {})
                .get("total", capped_instant_breakdown.get("total", MAX_ENHANCEMENT_FACTOR))
            )
            timeline.append({
                "normalized_time": sanitize_float(t, 0.0),
                # Absolute seconds on the simulated span. Additive; normalized_time stays.
                "time_s": sanitize_float(float(t) * timeline_duration_s, 0.0),
                "reaction_id": reaction_identity.spec.reaction_id,
                "phase": instant["phase"],
                "enhancement": sanitize_float(capped_instant_enhancement, 1.0),
                # Uncapped magnitude, so a timeline plot is not a flat line at the
                # display ceiling. Additive.
                "enhancement_log10_raw": sanitize_float(
                    instant_saturation.get("mechanisms", {})
                    .get("total", {})
                    .get("log10_value_raw", instant.get("enhancement_log10_raw")),
                    0.0,
                ),
                "enhancement_is_saturated": bool(
                    instant_saturation.get("mechanisms", {})
                    .get("total", {})
                    .get("is_saturated", instant.get("enhancement_is_saturated", False))
                ),
                "collapse_model": instant["conditions"].get("source", "unknown"),
                "electrolyte_multiplier": sanitize_float(electrolyte_multiplier, 1.0),
                "enhancement_breakdown": sanitize_dict(capped_instant_breakdown, 1.0),
                "proton_distribution": instant["proton_distribution"],
                "radius_factor": sanitize_float(instant["conditions"]["radius_factor"], 1.0),
                # Canonical aliases for frontend consumers (avoid divergent field names).
                "radius_um": sanitize_float(
                    instant["conditions"]["radius_factor"] * request.bubble.initial_radius_um,
                    request.bubble.initial_radius_um,
                ),
                "temperature": sanitize_float(instant["conditions"]["temperature"], 300.0),
                "temperature_k": sanitize_float(instant["conditions"]["temperature"], 300.0),
                "electric_field": sanitize_float(instant["conditions"]["electric_field"], 0.0),
                "electric_field_v_m": sanitize_float(instant["conditions"]["electric_field"], 0.0),
                # Always the reporting proxy for display / CSV honesty labels.
                "pressure_bar": sanitize_float(display_pressure_pa / 1e5, 1.0),
                # Additive: which pressure fed this row's enhancement product.
                "enhancement_pressure_pa": sanitize_float(pressure_pa, 0.0),
                "enhancement_pressure_choice": pressure_choice,
            })

        # Compact spacetime buffer for UBLV scrub/player (HIP-06 / VIZ-02).
        # Additive; failure must not break the core bubble-lattice response.
        spacetime_sample_buffer: Dict[str, Any] = {}
        viz_channels: Dict[str, Any] = {}
        try:
            from app.physics_engine.spacetime_sample_buffer import (
                build_spacetime_sample_buffer,
                build_viz_channels_from_sample,
            )

            spacetime_sample_buffer = build_spacetime_sample_buffer(
                timeline, source="enhancement_timeline"
            )
            peak_sample = None
            samples = spacetime_sample_buffer.get("samples") or []
            if samples:
                peak_sample = max(
                    samples,
                    key=lambda s: float(s.get("enhancement") or 0.0),
                )
            viz_channels = build_viz_channels_from_sample(peak_sample)
        except Exception:
            logger.exception(
                "Spacetime sample buffer build failed; continuing without it"
            )
        
        from app.physics_engine.bubble_lattice_dependencies import (
            bubble_lattice_model_dependencies,
        )
        from app.physics_engine.interval_contract import (
            bubble_lattice_run_id,
            collapse_observable_estimate_identity,
            headline_quantity_identity,
            used_bubble_lattice_identity_payload,
        )
        from app.physics_engine.rate_observation_window import (
            build_rate_observation_window,
        )

        run_id = bubble_lattice_run_id(
            used_bubble_lattice_identity_payload(
                initial_radius_um=float(request.bubble.initial_radius_um),
                driving_pressure_bar=float(request.bubble.driving_pressure_bar),
                frequency_khz=float(request.bubble.frequency_khz),
                ambient_temperature_k=float(request.bubble.ambient_temperature_k),
                host_material=str(request.material.host_material),
                reactant=str(request.material.reactant),
                loading_ratio=float(request.lattice.loading_ratio),
                electrolyte_family=str(family),
                electrolyte_species=species,
                electrolyte_molarity_mol_l=float(molarity),
                solvent_type=str(solvent_type or "d2o"),
                num_cycles=int(request.num_cycles),
                rate_mode=str(request.rate_mode),
                enhancement_pressure_choice=str(pressure_choice),
                include_uncertainty=bool(request.include_uncertainty),
                uncertainty_samples=int(request.uncertainty_samples),
                random_seed=request.random_seed,
            )
        )
        quantity_identity = headline_quantity_identity(run_id)
        model_dependencies = bubble_lattice_model_dependencies()

        # Opt-in Sobol intervals for the collapse observables and mechanisms.
        # Non-fatal by construction: a UQ failure must not break the core response.
        collapse_uncertainty: Dict[str, Any] = {}
        if request.include_uncertainty:
            try:
                from app.physics_engine.collapse_uq import propagate_collapse_uncertainty

                collapse_uncertainty = sanitize_dict(
                    propagate_collapse_uncertainty(
                        model=model,
                        compression_ratio=collapse_result.compression_ratio,
                        temperature_ceiling=float(
                            (collapse_result.limits.get("temperature_k") or {}).get(
                                "ceiling", 2.0e6
                            )
                        ),
                        pressure_ceiling=float(
                            (collapse_result.limits.get("pressure_pa") or {}).get(
                                "ceiling", 1.0e10
                            )
                        ),
                        # Bounded independently of the rate-engine sample count: each
                        # sample re-evaluates the mechanism breakdown.
                        n_samples=min(request.uncertainty_samples, 256),
                        requested_draws=int(request.uncertainty_samples),
                        seed=request.random_seed,
                        material=request.material.host_material,
                        run_id=run_id,
                    ),
                    0.0,
                )
            except Exception:
                logger.exception("Collapse UQ failed; continuing without it")

        dynamics_comparison: Dict[str, Any] = {}
        if request.include_dynamics_comparison:
            try:
                from app.physics_engine.rp_km_comparison import compare_rp_km

                dynamics_comparison = compare_rp_km(
                    bubble_params, lattice_params, num_cycles=request.num_cycles
                )
            except Exception:
                logger.exception("RP/KM comparison failed; continuing without it")

        km_wall_term_study: Dict[str, Any] = {}
        if request.include_km_wall_term_study:
            try:
                from app.physics_engine.km_wall_term_study import run_km_wall_term_study

                km_wall_term_study = run_km_wall_term_study(
                    bubble_params, lattice_params, num_cycles=request.num_cycles
                )
            except Exception:
                logger.exception("KM wall-term study failed; continuing without it")

        zero_drive_diagnostic: Dict[str, Any] = {}
        if request.include_zero_drive_diagnostic:
            try:
                from app.physics_engine.initial_state import run_zero_drive_diagnostic

                zero_drive_diagnostic = run_zero_drive_diagnostic(
                    bubble_params, lattice_params
                )
            except Exception:
                logger.exception("Zero-drive diagnostic failed; continuing without it")

        collapse_extrema_readout: Dict[str, Any] = {}
        try:
            from app.physics_engine.collapse_extrema_readout import (
                build_collapse_extrema_readout,
            )

            collapse_extrema_readout = sanitize_dict(
                build_collapse_extrema_readout(
                    model, collapse_result, num_cycles=request.num_cycles
                ),
                0.0,
            )
        except Exception:
            logger.exception("Resolved collapse readout failed; continuing without it")

        solver_switch_stability: Dict[str, Any] = {}
        try:
            from app.physics_engine.collapse_extrema_readout import attach_rp_switch_mach
            from app.physics_engine.solver_switch_stability import (
                record_run_solver_switch,
                withhold_unqualified_comparison,
            )

            reused_refined = None
            if bounds_solver_used == "rayleigh_plesset":
                reused_refined = (
                    (collapse_extrema_readout.get("resolved") or {}).get("peak_mach") or {}
                ).get("value")
            solver_switch_stability = sanitize_dict(
                record_run_solver_switch(
                    rp_model=rp_model,
                    rp_collapse_result=rp_collapse_result,
                    num_cycles=request.num_cycles,
                    solver_used=bounds_solver_used,
                    km_auto_selected=km_auto_selected,
                    requested_mode=dynamics_mode,
                    refined_mach=reused_refined,
                ),
                0.0,
            )
            if collapse_extrema_readout:
                collapse_extrema_readout = attach_rp_switch_mach(
                    collapse_extrema_readout,
                    sampled_mach=solver_switch_stability.get("sampled_mach"),
                    refined_mach=solver_switch_stability.get("refined_mach"),
                )
            if dynamics_comparison:
                dynamics_comparison = withhold_unqualified_comparison(
                    dynamics_comparison, solver_switch_stability
                )
        except Exception:
            logger.exception("Solver-switch stability record failed; continuing without it")

        drive_period_s = 1.0 / bubble_params.frequency
        time_basis = {
            "simulated_duration_s": sanitize_float(run_duration_s, 0.0),
            "drive_period_s": sanitize_float(drive_period_s, 0.0),
            "num_cycles": int(request.num_cycles),
            "collapse_event_time_s": sanitize_float(collapse_result.collapse_time, 0.0),
            "peak_wall_speed_time_s": sanitize_float(
                bubble_dynamics_report.get("peak_wall_speed_time_s", 0.0), 0.0
            ),
            "enhancement_timeline_basis": "normalized_time in [0, 1] spans simulated_duration_s",
            "animation_time": (
                "Client playback is slowed and normalized; animation seconds are "
                "not physical seconds."
            ),
        }

        validated_window, soft_window, outside_supported_range = classify_molarity_window(molarity)

        # Exploratory table candidate. Not the selected rate branch.
        transmutation_validation = lookup_exploratory_table(
            request.material.host_material, request.material.reactant
        )

        # Additive reaction-rate engine + optional UQ + shell-pairing + KG-RP.
        # Non-fatal: a failure here must not break the core bubble-lattice response.
        reaction_rate_engine_block = build_bubble_rate_engine_block(
            request,
            collapse_result,
            capped_enhancement,
            timeline,
            transmutation_validation,
            electrolyte_family=family,
            electrolyte_species=species,
            electrolyte_molarity=molarity,
        )
        from app.physics_engine.open_questions import (
            observations_from_obj,
            safe_build_open_questions,
        )
        open_questions = safe_build_open_questions(
            route_mode="bubble_lattice_legacy",
            rate_mode=request.rate_mode,
            bubble_peak_enhancement=float(capped_enhancement),
            rate_block=reaction_rate_engine_block,
            two_body_reference=reaction_rate_engine_block.get("two_body_reference"),
            observations=observations_from_obj(request),
            loading_ratio=float(request.lattice.loading_ratio),
            total_time=float(run_duration_s),
            duty_fraction=request.duty_fraction,
            active_volume_m3=request.active_volume_m3,
            time_basis_supplied=True,
            rate_basis="collapse_peak",
            num_cycles=int(request.num_cycles),
            drive_frequency_hz=float(drive_frequency_hz),
            geometry_mode=request.geometry_mode,
            stimulation=(
                {**(request.stimulation.model_dump() if request.stimulation else {}),
                 "acoustic_drive": True}
            ),
            kgrp_locked=bool(
                (reaction_rate_engine_block.get("kgrp") or {}).get("is_locked")
            ),
        )
        (
            reaction_identity_records,
            transmutation_validation,
            reaction_rate_engine_block,
        ) = _attach_identity_records(
            identity=reaction_identity,
            rate_block=reaction_rate_engine_block,
            transmutation_validation=transmutation_validation,
            loading_ratio=float(request.lattice.loading_ratio),
            rate_basis="collapse_peak",
            open_questions=open_questions,
        )

        collapse_trajectory = model.get_collapse_trajectory()
        pressure_trace: Dict[str, Any] = {}
        pressure_basis: Dict[str, Any] = {}
        schedule_provenance: Dict[str, Any] = {}
        try:
            from app.physics_engine.pressure_trace import (
                build_pressure_basis,
                build_pressure_trace,
                build_schedule_provenance,
            )

            pressure_trace = build_pressure_trace(model, collapse_trajectory)
            pressure_basis = build_pressure_basis(
                enhancement_pressure_choice=pressure_choice
            )
            schedule_provenance = build_schedule_provenance(
                simulated_duration_s=float(time_basis["simulated_duration_s"]),
                num_cycles=int(request.num_cycles),
                frequency_hz=float(bubble_params.frequency),
            )
        except Exception:
            logger.exception("Pressure trace build failed; continuing without it")

        # Sanitize all float values to ensure JSON compliance
        response = BubbleLatticeResponse(
            success=True,
            contract_version=CONTRACT_VERSION,
            collapse_results={
                "min_radius_um": sanitize_float(collapse_result.min_radius * 1e6, 0.1),
                "max_temperature_k": sanitize_float(collapse_result.max_temperature, 300.0),
                "max_pressure_bar": sanitize_float(collapse_result.max_pressure / 1e5, 1.0),
                "compression_ratio": sanitize_float(collapse_result.compression_ratio, 1.0),
                "compression_readout": {
                    "kind": "initial_radius_over_minimum",
                    "label": "initial radius / minimum",
                    "resolution": "production_output_grid",
                    "initial_radius_um": sanitize_float(request.bubble.initial_radius_um, 10.0),
                    "minimum_radius_um": sanitize_float(collapse_result.min_radius * 1e6, 0.1),
                    "value": sanitize_float(collapse_result.compression_ratio, 1.0),
                },
                "collapse_time_us": sanitize_float(collapse_result.collapse_time * 1e6, 0.0),
                "peak_field_v_m": sanitize_float(collapse_result.double_layer_field_peak, 0.0),
                "peak_enhancement": sanitize_float(capped_enhancement, 1.0),
                # Which reporting ceilings bound this result (additive; see
                # REGIME_TEMPERATURE_PROVENANCE for the anchoring literature).
                "limits": sanitize_dict(collapse_result.limits or {}, 0.0),
                # Which screening kernel and cited potential produced the screening
                # term, and whether the Casimir term is inside its continuum domain.
                "mechanism_provenance": mechanism_provenance,
                # Solver, dynamics model and peak wall Mach number, so a client can
                # tell whether the incompressible model was admissible.
                "bubble_dynamics": sanitize_dict(bubble_dynamics_report, 0.0),
                # Simulated duration vs event times vs animation time (Review 03 M06).
                "time_basis": time_basis,
                # Additive dual readout. Production extrema stay on the output
                # grid; resolved integrator extrema sit beside them with their
                # own times. Peak T/P/field/enhancement still follow production.
                "collapse_extrema_readout": collapse_extrema_readout,
                # Additive interim D7 record. Production switch is unchanged.
                "solver_switch_stability": solver_switch_stability,
                "waveform_decision": sanitize_dict(
                    _waveform_decision_block(
                        timeline,
                        collapse_result,
                        collapse_extrema_readout,
                        initial_radius_um=float(request.bubble.initial_radius_um),
                    ),
                    0.0,
                ),
                "quantity_identity": {
                    "min_radius_um": collapse_observable_estimate_identity(
                        quantity_key="min_radius_um", run_id=run_id
                    ),
                    "max_temperature_k": collapse_observable_estimate_identity(
                        quantity_key="peak_temperature_k", run_id=run_id
                    ),
                    "peak_field_v_m": collapse_observable_estimate_identity(
                        quantity_key="peak_field_v_m", run_id=run_id
                    ),
                },
            },
            proton_phases=corrected_proton_phases,
            enhancement_timeline=timeline,
            spacetime_sample_buffer=spacetime_sample_buffer,
            viz_channels=viz_channels,
            # Additive: the integrated collapse curve behind the peak conditions.
            collapse_trajectory=collapse_trajectory,
            pressure_trace=pressure_trace,
            pressure_basis=pressure_basis,
            schedule_provenance=schedule_provenance,
            collapse_uncertainty=collapse_uncertainty,
            run_id=run_id,
            quantity_identity=quantity_identity,
            model_dependencies=model_dependencies,
            pressure_fields=sanitize_dict(
                build_pressure_fields(
                    PressureFieldsInput(
                        ambient_temperature_k=float(request.bubble.ambient_temperature_k),
                        acoustic_amplitude_pa=float(bubble_params.driving_pressure),
                        solver_static_pressure_pa=float(bubble_params.ambient_pressure),
                        initial_gas_pressure_pa=float(
                            bubble_params.ambient_pressure
                            + 2.0 * bubble_params.surface_tension / bubble_params.initial_radius
                        ),
                        solvent_type=str(solvent_type or "unknown"),
                        electrolyte_molarity_mol_l=molarity,
                        declared_static_pressure_pa=(
                            None
                            if request.bubble.static_pressure_bar is None
                            else float(request.bubble.static_pressure_bar) * 1e5
                        ),
                        temperature_scope=(request.bubble.temperature_scope or "").strip().lower() or None,
                        fluid_density_kg_m3=float(bubble_params.fluid_density),
                        dynamic_viscosity_pa_s=float(bubble_params.dynamic_viscosity),
                        surface_tension_n_m=float(bubble_params.surface_tension),
                        gas_type=str(bubble_params.gas_type),
                    )
                ),
                0.0,
            ),
            dynamics_comparison=dynamics_comparison,
            km_wall_term_study=km_wall_term_study,
            enhancement_pressure_choice=enhancement_pressure_choice_block,
            zero_drive_diagnostic=zero_drive_diagnostic,
            peak_conditions={
                "temperature_k": sanitize_float(collapse_result.max_temperature, 300.0),
                "pressure_gpa": sanitize_float(collapse_result.max_pressure / 1e9, 0.0001),
                "electric_field_v_m": sanitize_float(collapse_result.double_layer_field_peak, 0.0),
                "enhancement_factor": sanitize_float(capped_enhancement, 1.0),
                "quantity_identity": quantity_identity,
                "enhancement_pressure_pa": sanitize_float(
                    peak_enhancement_pressure_pa, 0.0
                ),
                "enhancement_pressure_choice": pressure_choice,
                "enhancement_breakdown": sanitize_dict(
                    {**peak_enhancement_breakdown, "saturation": peak_saturation}, 1.0
                ),
                "alkali_activity_factor": sanitize_float(alkali_activity_factor, 1.0),
                "electrolyte_multiplier": sanitize_float(electrolyte_multiplier, 1.0),
                "electrolyte_species": species,
                "electrolyte_family": family,
                "electrolyte_molarity_mol_l": molarity,
            },
            electrolyte_diagnostics=electrolyte_diagnostics,
            validation={
                "route_mode": "bubble_lattice_legacy",
                "literature_heat_comparison": _bubble_lattice_literature_heat_stamp(
                    request
                ),
                "contradiction": has_contradiction,
                "contradiction_reason_code": contradiction_reason_code,
                "nuclear_threshold_policy": "nuclear_fraction > 0 expected when enhancement_factor >= 1e5",
                # Composition contract: this route reports a phenomenological
                # product of bubble-lattice mechanisms. The theory pipeline
                # reports a grouped-winner product from a different engine.
                # Neither is a factor of the other.
                "composition_contract": {
                    "engine": "bubble_lattice_mechanism_product",
                    "combination_rule": "phenomenological_multiplicative",
                    "not_combinable_with": [
                        "theory_pipeline.combined_enhancement",
                    ],
                    "note": (
                        "peak_conditions.enhancement_factor is the product of "
                        "this route's mechanism breakdown (including the "
                        "electrolyte multiplier). Do not multiply it by the "
                        "theory pipeline's combined_enhancement."
                    ),
                },
            },
            observables_bridge={
                "electrolyte_family": family,
                "electrolyte_species": species,
                "electrolyte_molarity_mol_l": molarity,
                "electrolyte_solvent_type": solvent_type,
                "electrolyte_ph_proxy": ph_proxy,
                "electrolyte_ionic_strength_proxy": ionic_strength_proxy,
                "electrolyte_activity_multiplier": sanitize_float(electrolyte_multiplier, 1.0),
                "evidence_weight": sanitize_float(evidence_weight, 1.0),
                "alkali_activity_factor": sanitize_float(alkali_activity_factor, 1.0),
            },
            regime_validity_flags={
                "electrolyte_molarity_validated_window": validated_window,
                "electrolyte_molarity_soft_window": soft_window,
                "electrolyte_species_family_consistent": species_family_consistent,
                "electrolyte_ph_proxy_provided": ph_proxy is not None,
                "electrolyte_ionic_strength_proxy_provided": ionic_strength_proxy is not None,
            },
            unsupported_extrapolation_flags={
                "electrolyte_molarity_outside_supported_range": outside_supported_range,
                "low_support_alkali_family": bool(family in {"rb", "cs", "other"}),
                "inconsistent_electrolyte_species_family": not species_family_consistent,
            },
            transmutation_validation=transmutation_validation,
            reaction_rate_engine=reaction_rate_engine_block,
            open_questions=open_questions,
            reaction_spec=_reaction_spec_block(
                reaction_identity, request.material.reactant
            ),
            rate_observation_window=build_rate_observation_window(
                num_cycles=int(request.num_cycles),
                simulated_duration_s=float(run_duration_s),
                timeline=timeline,
                peak_enhancement=float(capped_enhancement),
                rate_block=reaction_rate_engine_block,
                open_questions=open_questions,
            ),
            reaction_identity_records=reaction_identity_records,
        )
        return response
        
    except HTTPException:
        # Re-raise HTTP exceptions (validation errors)
        raise
    except ValueError as e:
        raise _client_safe_error("Invalid physics parameters", e, status_code=400)
    except Exception as e:
        raise _client_safe_error("Bubble-lattice simulation error", e)


@router.websocket("/bubble-lattice/stream")
async def bubble_lattice_websocket(websocket: WebSocket):
    """
    WebSocket endpoint for real-time bubble-lattice simulation updates.
    
    Streams physics data (enhancement factors, phase transitions, field strengths)
    in real-time as the simulation progresses.
    
    Client should send initial parameters as JSON:
    {
        "bubble": {...},
        "material": {...},
        "lattice": {...},
        "num_cycles": 2
    }
    """
    global _WS_ACTIVE_CONNECTIONS

    # Reserve a slot before the awaitable accept() so concurrent connects
    # cannot race past MAX_WS_CONNECTIONS.
    if _WS_ACTIVE_CONNECTIONS >= MAX_WS_CONNECTIONS:
        await websocket.close(code=1013, reason="Too many concurrent streams")
        return

    _WS_ACTIVE_CONNECTIONS += 1
    try:
        await websocket.accept()
    except Exception:
        _WS_ACTIVE_CONNECTIONS = max(0, _WS_ACTIVE_CONNECTIONS - 1)
        raise

    logger.info(
        "WebSocket connection established for bubble-lattice simulation (%s/%s)",
        _WS_ACTIVE_CONNECTIONS,
        MAX_WS_CONNECTIONS,
    )
    
    try:
        # Receive initial parameters
        params = await websocket.receive_json()
        
        from app.physics_engine.bubble_lattice_interaction import (
            BubbleLatticeInteraction, BubbleParameters, LatticeParameters
        )
        
        # Create parameters
        bubble_params = BubbleParameters(
            initial_radius=params["bubble"]["initial_radius_um"] * 1e-6,
            driving_pressure=params["bubble"]["driving_pressure_bar"] * 1e5,
            frequency=params["bubble"]["frequency_khz"] * 1e3,
            ambient_temperature=params["bubble"]["ambient_temperature_k"]
        )
        
        from app.physics_engine.unified_lenr_model.host_support import host_is_supported

        stream_host = params["material"]["host_material"]
        if not host_is_supported(stream_host):
            await websocket.close(code=1008, reason="Unsupported host")
            return
        base = LatticeParameters.for_material(stream_host)
        stream_reaction = reaction_identity_for_request(
            host_material=params["material"]["host_material"],
            reactant=params["material"].get("reactant", "deuterium"),
            loading_ratio=params["lattice"]["loading_ratio"],
        ).spec
        lattice_params = LatticeParameters(
            host_material=params["material"]["host_material"],
            loading_ratio=params["lattice"]["loading_ratio"],
            defect_density=params["lattice"].get("defect_density", 1e16),
            surface_roughness=params["lattice"].get("surface_roughness", 5e-9),
            lattice_constant=base.lattice_constant,
            electron_density=base.electron_density,
            debye_temperature=base.debye_temperature,
            work_function=base.work_function,
            fermi_energy=base.fermi_energy,
            screening_potential=base.screening_potential,
            bulk_modulus=base.bulk_modulus,
            reaction=stream_reaction if stream_reaction.has_kinematics else None,
        )
        resolved = require_predictive_electrolyte(
            resolve_electrolyte_blocks(
                electrolyte=params.get("electrolyte"),
                lattice=params.get("lattice"),
            )
        )
        family = resolved.family
        species = resolved.species
        molarity = float(resolved.molarity_mol_l)
        electrolyte_multiplier = compute_electrolyte_activity_multiplier(family, molarity, species)
        
        # Create model
        model = BubbleLatticeInteraction(bubble_params, lattice_params)
        
        # Stream real-time updates — cap cycles to match HTTP BubbleLatticeRequest.
        num_points = 100  # Points per cycle
        try:
            requested_cycles = int(params.get("num_cycles", 2))
        except (TypeError, ValueError):
            requested_cycles = 2
        num_cycles = max(1, min(MAX_WS_NUM_CYCLES, requested_cycles))
        stream_duration_s = float(num_cycles) / float(bubble_params.frequency)
        
        for cycle in range(num_cycles):
            for i in range(num_points):
                normalized_time = (cycle * num_points + i) / (num_cycles * num_points)
                if normalized_time > 1.0:
                    normalized_time = normalized_time % 1.0
                
                # Calculate instantaneous conditions
                instant = model.calculate_instantaneous_enhancement(normalized_time)
                pressure_pa = float(
                    instant["conditions"].get("pressure")
                    or (
                        bubble_params.ambient_pressure
                        * instant["conditions"]["compression"]
                        ** (3.0 * bubble_params.polytropic_index)
                    )
                )
                breakdown = model._calculate_enhancement_breakdown(
                    instant["conditions"]["temperature"],
                    pressure_pa,
                    instant["conditions"]["electric_field"],
                    instant["conditions"]["compression"]
                )
                breakdown["electrolyte"] = float(electrolyte_multiplier)
                breakdown, breakdown_saturation = _finalize_enhancement_breakdown(
                    breakdown,
                    MAX_ENHANCEMENT_FACTOR,
                    mechanism_annotations={"screening": instant["screening"]},
                )
                
                # Send update
                # Additive fields matching the HTTP timeline contract so the
                # live stream can report saturation instead of clients
                # recomputing log10 from the already-capped display value.
                total_saturation = breakdown_saturation.get("mechanisms", {}).get("total", {})
                raw_log10 = total_saturation.get("log10_value_raw")
                if not isinstance(raw_log10, (int, float)) or not math.isfinite(raw_log10):
                    raw_log10 = None
                claim_total = (
                    breakdown.get("prediction", {})
                    .get("claim_tier_display", {})
                    .get("total", breakdown.get("total", MAX_ENHANCEMENT_FACTOR))
                )
                await websocket.send_json({
                    "type": "physics_update",
                    "contract_version": CONTRACT_VERSION,
                    "cycle": cycle,
                    "normalized_time": normalized_time,
                    "time_s": float(normalized_time) * stream_duration_s,
                    "reaction_id": stream_reaction.reaction_id,
                    "phase": instant["phase"],
                    "enhancement": float(claim_total),
                    "enhancement_log10_raw": raw_log10,
                    "enhancement_is_saturated": bool(
                        total_saturation.get("is_saturated", False)
                    ),
                    "enhancement_breakdown": breakdown,
                    "proton_distribution": instant["proton_distribution"],
                    "radius_um": float(instant["conditions"]["radius_factor"] * params["bubble"]["initial_radius_um"]),
                    "temperature_k": float(instant["conditions"]["temperature"]),
                    "electric_field_v_m": float(instant["conditions"]["electric_field"]),
                    "pressure_bar": float(pressure_pa / 1e5),
                    "conditions": {
                        "radius_factor": float(instant["conditions"]["radius_factor"]),
                        "compression": float(instant["conditions"]["compression"]),
                        "temperature": float(instant["conditions"]["temperature"]),
                        "pressure": float(pressure_pa),
                        "electric_field": float(instant["conditions"]["electric_field"])
                    }
                })
                
                # Small delay to prevent overwhelming the client
                await asyncio.sleep(0.05)  # ~20 updates per second
        
        # Send completion message
        await websocket.send_json({
            "type": "simulation_complete",
            "message": "Simulation finished"
        })
        
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected for bubble-lattice simulation")
    except HTTPException as exc:
        try:
            await websocket.send_json({
                "type": "error",
                "message": exc.detail,
            })
        except Exception:
            pass
    except Exception as e:
        logger.error("WebSocket error in bubble-lattice simulation: %s", e, exc_info=True)
        try:
            await websocket.send_json({
                "type": "error",
                "message": "Simulation stream failed. Please check parameters and try again."
            })
        except Exception:
            pass
    finally:
        _WS_ACTIVE_CONNECTIONS = max(0, _WS_ACTIVE_CONNECTIONS - 1)


@router.get("/bubble-lattice/instant")
async def get_instant_conditions(
    normalized_time: float = Query(default=0.5, ge=0, le=1, description="Normalized time in cycle (0=start, 0.5=collapse, 1=recovery)"),
    initial_radius_um: float = Query(default=10.0, ge=0.1, le=100, description="Initial bubble radius in micrometers"),
    driving_pressure_bar: float = Query(default=1.5, ge=0.1, le=10, description="Acoustic driving pressure in bar"),
    frequency_khz: float = Query(default=20.0, ge=1, le=100, description="Acoustic frequency in kHz"),
    loading_ratio: float = Query(default=0.9, ge=0, le=1, description="H/M or D/M loading ratio")
):
    """
    Get instantaneous conditions at a specific point in the collapse cycle.
    
    Useful for real-time visualization updates without running a full simulation.
    Returns the bubble state, proton distribution, and enhancement factors
    at any point during the acoustic cycle.
    
    ## Query Parameters
    
    - **normalized_time** (float, 0-1): Position in the acoustic cycle
      - 0.0: Start of expansion phase
      - 0.3: Mid-expansion
      - 0.5: Peak collapse (minimum radius)
      - 0.7: Rebound phase
      - 1.0: Recovery (cycle complete)
    
    - **initial_radius_um** (float): Starting bubble radius in micrometers
    - **driving_pressure_bar** (float): Acoustic pressure amplitude
    - **frequency_khz** (float): Acoustic driving frequency
    - **loading_ratio** (float): Hydrogen/deuterium loading in the lattice
    
    ## Response Format
    
    ```json
    {
        "normalized_time": 0.5,
        "phase": "COLLAPSE",
        "enhancement": {
            "total": 1.5e6,
            "screening": 100,
            "qed": 15,
            "casimir": 1.2,
            "compression": 1000
        },
        "proton_distribution": {
            "FREE": 0.1,
            "SCREENED": 0.3,
            "CAPTURE_READY": 0.4,
            "NUCLEAR": 0.2
        },
        "conditions": {
            "radius_um": 0.5,
            "compression": 20.0,
            "electric_field": 1e9,
            "temperature": 5000,
            "is_critical": true
        }
    }
    ```
    """
    try:
        from app.physics_engine.bubble_lattice_interaction import (
            BubbleLatticeInteraction, BubbleParameters, LatticeParameters
        )
        
        bubble_params = BubbleParameters(
            initial_radius=initial_radius_um * 1e-6,
            driving_pressure=driving_pressure_bar * 1e5,
            frequency=frequency_khz * 1e3
        )
        
        lattice_params = LatticeParameters(loading_ratio=loading_ratio)
        
        model = BubbleLatticeInteraction(bubble_params, lattice_params)
        result = model.calculate_instantaneous_enhancement(normalized_time)
        
        return {
            "normalized_time": normalized_time,
            "phase": result["phase"],
            "enhancement": result["enhancement"],
            "proton_distribution": result["proton_distribution"],
            "conditions": {
                "radius_um": result["conditions"]["radius"] * 1e6,
                "compression": result["conditions"]["compression"],
                "electric_field": result["conditions"]["electric_field"],
                "temperature": result["conditions"]["temperature"],
                "is_critical": result["conditions"]["is_critical"]
            }
        }
        
    except ValueError as e:
        raise _client_safe_error("Invalid parameters for instant conditions", e, status_code=400)
    except Exception as e:
        raise _client_safe_error("Instant conditions error", e)
