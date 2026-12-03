import LenrFormal.OpenObligations

/-!
LiquidPhaseHonesty — Phase B `liquid_phase_pd` / `liquid_phase_ni` materials
helpers ⇏ EQ-OPEN / discovery / `lenr_proved`.

Locks the Prefer-merge-registered liquid-phase TheoryModules: heating-mode +
melt-fraction helpers with zero invented nuclear rate, zero watts, no discovery
MoE. Solid interstitial \(Z^*\) values are **model assumptions** (Pd: Verbruggen
Hall is not a total-\(Z^*\) measurement; Ni: Lodder-class placeholder). Liquid
\(Z^*\) / liquid surface \(W_f\) stay GAP-refused. Hosts never blend.

**Claim tier:** AX honesty / non-closure bookkeeping only. Does **not** prove
LENR occurs. Does **not** close any `EQ-OPEN-*`.
-/

namespace LenrFormal.LiquidPhaseHonesty

open LenrFormal.OpenObligations

/-- Global nature-proof token (module-local; stays false). -/
def lenrProved : Bool := false

theorem lenr_proved_false : lenrProved = false := rfl

/--
Bookkeeping mirror of a liquid-phase materials-helper contribution.
Bool / Nat fields only — matches Python honesty provenance.
-/
structure LiquidPhaseMaterialsHelper where
  /-- Registry `theory_id`. -/
  theoryId : String
  /-- True only if an invented rate law were present (must stay false). -/
  hasInventedRateLaw : Bool
  /-- Reported energy output in milli-watts (helper locks 0). -/
  energyOutputMilliWatts : Nat
  /-- Discovery-grade MoE underwrite flag (must stay false). -/
  discoveryMoe : Bool
  /-- Solid \(Z^*\) × 1000 (1.0 → 1000); model-assumption scalar. -/
  solidZStarMilli : Nat
  /-- Solid total \(Z^*\) labelled model assumption (not measured total). -/
  solidZStarIsModelAssumption : Bool
  /-- Liquid \(Z^*\) GAP refuse armed when \(f_L > 0\). -/
  liquidZStarRefused : Bool
  /-- Contribution-local `lenr_proved` provenance bit. -/
  contributionLenrProved : Bool
  /-- Contribution-local `eq_open_closed` provenance bit. -/
  contributionEqOpenClosed : Bool
  deriving DecidableEq, Repr

/--
Pd liquid-phase helper as Prefer-merge-locked on tip:
no invented rate, zero watts, no discovery MoE, solid \(Z^*=1\) model assumption.
-/
def liquidPhasePdHelper : LiquidPhaseMaterialsHelper :=
  { theoryId := "liquid_phase_pd"
    hasInventedRateLaw := false
    energyOutputMilliWatts := 0
    discoveryMoe := false
    solidZStarMilli := 1000
    solidZStarIsModelAssumption := true
    liquidZStarRefused := true
    contributionLenrProved := false
    contributionEqOpenClosed := false }

theorem liquid_phase_pd_id :
    liquidPhasePdHelper.theoryId = "liquid_phase_pd" := rfl

theorem liquid_phase_pd_has_no_invented_rate :
    liquidPhasePdHelper.hasInventedRateLaw = false := rfl

theorem liquid_phase_pd_zero_watts :
    liquidPhasePdHelper.energyOutputMilliWatts = 0 := rfl

theorem liquid_phase_pd_not_discovery_moe :
    liquidPhasePdHelper.discoveryMoe = false := rfl

theorem liquid_phase_pd_solid_zstar_milli :
    liquidPhasePdHelper.solidZStarMilli = 1000 := rfl

theorem liquid_phase_pd_solid_zstar_is_model_assumption :
    liquidPhasePdHelper.solidZStarIsModelAssumption = true := rfl

theorem liquid_phase_pd_liquid_zstar_refused :
    liquidPhasePdHelper.liquidZStarRefused = true := rfl

theorem liquid_phase_pd_contribution_not_lenr_proved :
    liquidPhasePdHelper.contributionLenrProved = false := rfl

theorem liquid_phase_pd_contribution_eq_open_not_closed :
    liquidPhasePdHelper.contributionEqOpenClosed = false := rfl

/--
Ni liquid-phase helper as Prefer-merge-locked on tip:
same honesty locks; solid \(Z^*=1\) Lodder-class model assumption; never Pd.
-/
def liquidPhaseNiHelper : LiquidPhaseMaterialsHelper :=
  { theoryId := "liquid_phase_ni"
    hasInventedRateLaw := false
    energyOutputMilliWatts := 0
    discoveryMoe := false
    solidZStarMilli := 1000
    solidZStarIsModelAssumption := true
    liquidZStarRefused := true
    contributionLenrProved := false
    contributionEqOpenClosed := false }

theorem liquid_phase_ni_id :
    liquidPhaseNiHelper.theoryId = "liquid_phase_ni" := rfl

theorem liquid_phase_ni_has_no_invented_rate :
    liquidPhaseNiHelper.hasInventedRateLaw = false := rfl

theorem liquid_phase_ni_zero_watts :
    liquidPhaseNiHelper.energyOutputMilliWatts = 0 := rfl

theorem liquid_phase_ni_not_discovery_moe :
    liquidPhaseNiHelper.discoveryMoe = false := rfl

theorem liquid_phase_ni_solid_zstar_milli :
    liquidPhaseNiHelper.solidZStarMilli = 1000 := rfl

theorem liquid_phase_ni_solid_zstar_is_model_assumption :
    liquidPhaseNiHelper.solidZStarIsModelAssumption = true := rfl

theorem liquid_phase_ni_liquid_zstar_refused :
    liquidPhaseNiHelper.liquidZStarRefused = true := rfl

theorem liquid_phase_ni_contribution_not_lenr_proved :
    liquidPhaseNiHelper.contributionLenrProved = false := rfl

theorem liquid_phase_ni_contribution_eq_open_not_closed :
    liquidPhaseNiHelper.contributionEqOpenClosed = false := rfl

/-- Hosts stay distinct — no blended `liquid_phase_pd_ni` registry id. -/
theorem liquid_phase_hosts_do_not_blend :
    liquidPhasePdHelper.theoryId ≠ liquidPhaseNiHelper.theoryId := by
  decide

/--
EQ-LIQUID-ZSTAR-NC-01: solid \(Z^*\) model-assumption scalar never drives
helper wattage when energy stays locked at 0.
-/
theorem solid_zstar_model_assumption_not_wattage_driver
    (h : LiquidPhaseMaterialsHelper)
    (hModel : h.solidZStarIsModelAssumption = true)
    (hWatts : h.energyOutputMilliWatts = 0)
    (_hZStarPos : 0 < h.solidZStarMilli) :
    h.energyOutputMilliWatts = 0 ∧ h.solidZStarIsModelAssumption = true :=
  ⟨hWatts, hModel⟩

theorem liquid_phase_pd_solid_zstar_not_wattage :
    liquidPhasePdHelper.energyOutputMilliWatts = 0
      ∧ liquidPhasePdHelper.solidZStarIsModelAssumption = true :=
  solid_zstar_model_assumption_not_wattage_driver
    liquidPhasePdHelper
    liquid_phase_pd_solid_zstar_is_model_assumption
    liquid_phase_pd_zero_watts
    (by native_decide : 0 < liquidPhasePdHelper.solidZStarMilli)

theorem liquid_phase_ni_solid_zstar_not_wattage :
    liquidPhaseNiHelper.energyOutputMilliWatts = 0
      ∧ liquidPhaseNiHelper.solidZStarIsModelAssumption = true :=
  solid_zstar_model_assumption_not_wattage_driver
    liquidPhaseNiHelper
    liquid_phase_ni_solid_zstar_is_model_assumption
    liquid_phase_ni_zero_watts
    (by native_decide : 0 < liquidPhaseNiHelper.solidZStarMilli)

/--
EQ-LIQUID-PHASE-NC-01: an applicable liquid-phase materials helper (no invented
rate, zero watts, no discovery MoE, solid \(Z^*\) model assumption, liquid
\(Z^*\) GAP refuse) never sets `lenr_proved` and never closes Q1–Q5 under open
witnesses. Heating / melt / EM helpers do not underwrite discharge.
-/
theorem liquid_phase_helper_does_not_discharge_eq_open
    (h : LiquidPhaseMaterialsHelper)
    (openRemainder gammaBranching gammaUpperBound : Nat)
    (log10Events : Int)
    (availableEnergy thresholdEnergy yieldDiscrepancy : Nat)
    (hNoRate : h.hasInventedRateLaw = false)
    (hZeroW : h.energyOutputMilliWatts = 0)
    (hNoMoe : h.discoveryMoe = false)
    (hModelZ : h.solidZStarIsModelAssumption = true)
    (hLiqRefuse : h.liquidZStarRefused = true)
    (hStubLenr : h.contributionLenrProved = false)
    (hStubEq : h.contributionEqOpenClosed = false)
    (hQ1 : 0 < openRemainder)
    (hQ2 : gammaUpperBound < gammaBranching)
    (hQ3 : log10Events < 0)
    (hQ4 : availableEnergy < thresholdEnergy)
    (hQ5 : 0 < yieldDiscrepancy) :
    lenrProved = false
      ∧ h.hasInventedRateLaw = false
      ∧ h.energyOutputMilliWatts = 0
      ∧ h.discoveryMoe = false
      ∧ h.solidZStarIsModelAssumption = true
      ∧ h.liquidZStarRefused = true
      ∧ h.contributionLenrProved = false
      ∧ h.contributionEqOpenClosed = false
      ∧ ¬ q1MeVEnergyGapClosed openRemainder
      ∧ ¬ q2RadiationSuppressionClosed gammaBranching gammaUpperBound
      ∧ ¬ q3RateBudgetClosed log10Events
      ∧ ¬ q4ElectronCaptureSourceClosed availableEnergy thresholdEnergy
      ∧ ¬ q5IntegratedYieldClosed yieldDiscrepancy :=
  ⟨lenr_proved_false,
    hNoRate,
    hZeroW,
    hNoMoe,
    hModelZ,
    hLiqRefuse,
    hStubLenr,
    hStubEq,
    positive_remainder_implies_q1_not_closed hQ1,
    gamma_above_bound_implies_q2_not_closed hQ2,
    negative_log_budget_implies_q3_not_closed hQ3,
    energy_deficit_implies_q4_not_closed hQ4,
    positive_yield_discrepancy_implies_q5_not_closed hQ5⟩

/-- Pd instantiation of EQ-LIQUID-PHASE-NC-01 / EQ-LIQUID-PHASE-PD-NC-01. -/
theorem liquid_phase_pd_does_not_discharge_eq_open
    (openRemainder gammaBranching gammaUpperBound : Nat)
    (log10Events : Int)
    (availableEnergy thresholdEnergy yieldDiscrepancy : Nat)
    (hQ1 : 0 < openRemainder)
    (hQ2 : gammaUpperBound < gammaBranching)
    (hQ3 : log10Events < 0)
    (hQ4 : availableEnergy < thresholdEnergy)
    (hQ5 : 0 < yieldDiscrepancy) :
    lenrProved = false
      ∧ liquidPhasePdHelper.hasInventedRateLaw = false
      ∧ liquidPhasePdHelper.energyOutputMilliWatts = 0
      ∧ liquidPhasePdHelper.discoveryMoe = false
      ∧ liquidPhasePdHelper.solidZStarIsModelAssumption = true
      ∧ liquidPhasePdHelper.liquidZStarRefused = true
      ∧ liquidPhasePdHelper.contributionLenrProved = false
      ∧ liquidPhasePdHelper.contributionEqOpenClosed = false
      ∧ ¬ q1MeVEnergyGapClosed openRemainder
      ∧ ¬ q2RadiationSuppressionClosed gammaBranching gammaUpperBound
      ∧ ¬ q3RateBudgetClosed log10Events
      ∧ ¬ q4ElectronCaptureSourceClosed availableEnergy thresholdEnergy
      ∧ ¬ q5IntegratedYieldClosed yieldDiscrepancy :=
  liquid_phase_helper_does_not_discharge_eq_open
    liquidPhasePdHelper
    openRemainder gammaBranching gammaUpperBound
    log10Events
    availableEnergy thresholdEnergy yieldDiscrepancy
    liquid_phase_pd_has_no_invented_rate
    liquid_phase_pd_zero_watts
    liquid_phase_pd_not_discovery_moe
    liquid_phase_pd_solid_zstar_is_model_assumption
    liquid_phase_pd_liquid_zstar_refused
    liquid_phase_pd_contribution_not_lenr_proved
    liquid_phase_pd_contribution_eq_open_not_closed
    hQ1 hQ2 hQ3 hQ4 hQ5

/-- Ni instantiation of EQ-LIQUID-PHASE-NC-01 / EQ-LIQUID-PHASE-NI-NC-01. -/
theorem liquid_phase_ni_does_not_discharge_eq_open
    (openRemainder gammaBranching gammaUpperBound : Nat)
    (log10Events : Int)
    (availableEnergy thresholdEnergy yieldDiscrepancy : Nat)
    (hQ1 : 0 < openRemainder)
    (hQ2 : gammaUpperBound < gammaBranching)
    (hQ3 : log10Events < 0)
    (hQ4 : availableEnergy < thresholdEnergy)
    (hQ5 : 0 < yieldDiscrepancy) :
    lenrProved = false
      ∧ liquidPhaseNiHelper.hasInventedRateLaw = false
      ∧ liquidPhaseNiHelper.energyOutputMilliWatts = 0
      ∧ liquidPhaseNiHelper.discoveryMoe = false
      ∧ liquidPhaseNiHelper.solidZStarIsModelAssumption = true
      ∧ liquidPhaseNiHelper.liquidZStarRefused = true
      ∧ liquidPhaseNiHelper.contributionLenrProved = false
      ∧ liquidPhaseNiHelper.contributionEqOpenClosed = false
      ∧ ¬ q1MeVEnergyGapClosed openRemainder
      ∧ ¬ q2RadiationSuppressionClosed gammaBranching gammaUpperBound
      ∧ ¬ q3RateBudgetClosed log10Events
      ∧ ¬ q4ElectronCaptureSourceClosed availableEnergy thresholdEnergy
      ∧ ¬ q5IntegratedYieldClosed yieldDiscrepancy :=
  liquid_phase_helper_does_not_discharge_eq_open
    liquidPhaseNiHelper
    openRemainder gammaBranching gammaUpperBound
    log10Events
    availableEnergy thresholdEnergy yieldDiscrepancy
    liquid_phase_ni_has_no_invented_rate
    liquid_phase_ni_zero_watts
    liquid_phase_ni_not_discovery_moe
    liquid_phase_ni_solid_zstar_is_model_assumption
    liquid_phase_ni_liquid_zstar_refused
    liquid_phase_ni_contribution_not_lenr_proved
    liquid_phase_ni_contribution_eq_open_not_closed
    hQ1 hQ2 hQ3 hQ4 hQ5

end LenrFormal.LiquidPhaseHonesty
