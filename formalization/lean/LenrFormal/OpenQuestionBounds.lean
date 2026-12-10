import LenrFormal.OpenObligations
import LenrFormal.Branching
import LenrFormal.RateBudget
import LenrFormal.NBody
import LenrFormal.WeakInteraction
import LenrFormal.YieldAccounting

/-!
OpenQuestionBounds — would-close-if bookkeeping for paper §5A.

These lemmas do **not** discharge EQ-OPEN-*. There is no theorem lenr_occurs.
Named MeV-gap hypotheses are labels, not proofs.

Pass 2 (`EQ-OPEN-AFFIRM-01`): runway-accurate affirmative underwrites require
IR `still_missing` witnesses beside the numeric half; legacy numeric halves
alone are not Eligible; even Eligible underwrites keep `lenr_proved` false.

Pass 3: constructive Eligible constructors for Q2/Q3/Q5 (parity with Q1/Q4)
plus Eligible ⇒ still_missing witness projections — lake-checkable would-close-if
paths; still does **not** discharge any EQ-OPEN-*.

Pass 4: `Decidable` instances for Q1–Q5 affirmative Eligible (and Q2 lattice /
detector paths) so concrete underwrites are `decide`-checkable.

Pass 5 (F13 residual densify): Eligible Bool fields are **caller assertions**
shaped like IR `still_missing`, **not** verified laboratory evidence. Source
hashes, typed SI units, calibration provenance, and signed review remain
**unbound** on these Eligible structures (FORM-IMPORT). A separate Python
evidence attest path (`ImportSource` + digest/signer gate) may authenticate
artifact assertion/provenance — it does **not** bind Eligible here, does
**not** prove physical correctness, and still does **not** discharge any
EQ-OPEN-*.
-/

namespace LenrFormal.OpenQuestionBounds

open LenrFormal.OpenObligations
open LenrFormal.Branching
open LenrFormal.RateBudget
open LenrFormal.NBody

/-- Named (unproved) research hypotheses for Q1. Not theorems of nature. -/
inductive MeVGapHypothesis where
  | hagelsteinPhonon
  | dickeSuperradiance
  | becCoherence

/-! ### EQ-MEV-LABEL-NC-01 — named WH labels ⇏ Q1

Affirmative EQ-OPEN-MEV-01 needs a constrained phonon→nuclear matrix element
and occupation probability. Named Hagelstein / Dicke / BEC hypotheses are
**labels only** until those witnesses are experimentally constrained. -/

/-- Q1 channel underwrite: hypothesis label plus constraint flags. -/
structure MeVChannelUnderwrite where
  hypothesis : MeVGapHypothesis
  matrixElementConstrained : Bool
  occupationConstrained : Bool

/-- Eligible only when both matrix element and occupation are constrained. -/
def MeVChannelUnderwrite.Eligible (u : MeVChannelUnderwrite) : Prop :=
  u.matrixElementConstrained = true ∧ u.occupationConstrained = true

/-- Label-only posture (no constrained |M|² / occupation). -/
def labeledHypothesisOnly (h : MeVGapHypothesis) : MeVChannelUnderwrite :=
  { hypothesis := h
    matrixElementConstrained := false
    occupationConstrained := false }

theorem labeled_hypothesis_not_Eligible (h : MeVGapHypothesis) :
    ¬ (labeledHypothesisOnly h).Eligible := by
  intro he
  unfold MeVChannelUnderwrite.Eligible labeledHypothesisOnly at he
  exact Bool.noConfusion he.1

/-- Ineligible label-only channel ⇏ Q1 closed. -/
theorem ineligible_mev_channel_does_not_close_q1
    (u : MeVChannelUnderwrite)
    (h : ¬ u.Eligible)
    (openRemainder : Nat) :
    ¬ (u.Eligible ∧ q1MeVEnergyGapClosed openRemainder) := by
  intro ⟨he, _⟩
  exact h he

theorem labeled_hypothesis_does_not_close_q1
    (h : MeVGapHypothesis)
    (openRemainder : Nat) :
    ¬ ((labeledHypothesisOnly h).Eligible ∧ q1MeVEnergyGapClosed openRemainder) :=
  ineligible_mev_channel_does_not_close_q1
    (labeledHypothesisOnly h)
    (labeled_hypothesis_not_Eligible h)
    openRemainder

/-- Q1 would close if the unallocated remainder is identically zero. -/
def q1WouldCloseIf (openRemainder : Nat) : Prop :=
  q1MeVEnergyGapClosed openRemainder

theorem q1_closes_when_remainder_zero : q1WouldCloseIf 0 := rfl

/-- Occupancy input for the Q3 would-close-if product (RateBudget). -/
def occupancyInput : Nat := 1

/-- Collective-factor cap matching the engine clamp (not a fitted occupancy). -/
def collectiveFactorCap : Nat := 1000000

theorem q3_would_close_if_occupancy_and_fusion
    {nOcc fNuc n0 f0 : Nat}
    (hn : n0 ≤ nOcc)
    (hf : f0 ≤ fNuc) :
    n0 * f0 ≤ rateProduct nOcc fNuc :=
  would_close_if hn hf

theorem q3_collective_cap_matches_engine :
    collective occupancyInput ≤ collectiveFactorCap := by
  native_decide

/-- Q2: lattice phonon/gamma ratio meets the 10^11 bookkeeping target. -/
def q2WouldCloseIf (phononOverGamma : Nat) : Prop :=
  latticeGammaTarget ≤ phononOverGamma

theorem q2_would_close_if_ratio_meets_target
    {ratio : Nat} (h : latticeGammaTarget ≤ ratio) :
    q2WouldCloseIf ratio := h

theorem q2_target_is_1e11 : latticeGammaTarget = 100000000000 := rfl

/-- Stated double-layer energy 0.1 eV in millielectronvolts. -/
def doubleLayer_meV : Nat := 100

/-- Electron-capture threshold 0.782 MeV in millielectronvolts. -/
def ecThreshold_meV : Nat := 782000000

theorem q4_deficit_factor :
    ecThreshold_meV / doubleLayer_meV = 7820000 := by
  native_decide

theorem q4_double_layer_deficit :
    1000000 * doubleLayer_meV < ecThreshold_meV := by
  native_decide

theorem q4_stated_numbers_do_not_close :
    ¬ q4ElectronCaptureSourceClosed doubleLayer_meV ecThreshold_meV :=
  energy_deficit_implies_q4_not_closed (by native_decide)

theorem ecThreshold_meV_matches_weak_interaction :
    ecThreshold_meV = WeakInteraction.threshold_meV := rfl

theorem doubleLayer_meV_is_weak_band_lo :
    doubleLayer_meV = WeakInteraction.doubleLayerLo_meV := rfl

/-- The stated 0.1 eV deficit is one instance of the EQ-OPEN-EC-BOUND-01
    family; still does not close Q4. -/
theorem q4_stated_numbers_instance_of_cm_family :
    ¬ q4ElectronCaptureSourceClosed doubleLayer_meV ecThreshold_meV :=
  WeakInteraction.double_layer_band_does_not_close
    (Nat.le_trans (Nat.le_of_eq doubleLayer_meV_is_weak_band_lo)
      WeakInteraction.double_layer_band_ordered)

/-- Instantaneous Miles EMP band (~2×) as integer factors. -/
def milesInstantaneousBandLo : Nat := 1
def milesInstantaneousBandHi : Nat := 3

/-- Integrated yield discrepancy remainder band (paper §5A.5 / §5.2.2). -/
def integratedYieldDiscrepancyLo : Nat := 100
def integratedYieldDiscrepancyHi : Nat := 10000

def q5InstantaneousMilesInBand (factor : Nat) : Prop :=
  milesInstantaneousBandLo ≤ factor ∧ factor ≤ milesInstantaneousBandHi

def q5WouldCloseIf (integratedRemainder : Nat) : Prop :=
  q5IntegratedYieldClosed integratedRemainder

theorem q5_integrated_band_is_open_remainder :
    integratedYieldDiscrepancyLo ≤ integratedYieldDiscrepancyHi := by
  native_decide

theorem q5_would_close_if_zero_remainder : q5WouldCloseIf 0 := rfl

/-- Integrated remainder lies in the reported 100–10000 band (DEF, not a measurement). -/
def q5IntegratedRemainderInBand (integratedRemainder : Nat) : Prop :=
  integratedYieldDiscrepancyLo ≤ integratedRemainder ∧
    integratedRemainder ≤ integratedYieldDiscrepancyHi

theorem q5_integrated_band_lo_in_band :
    q5IntegratedRemainderInBand integratedYieldDiscrepancyLo :=
  ⟨Nat.le_refl _, by decide⟩

/-- EQ-OPEN-YIELD-NC-01: any remainder in the integrated band leaves Q5 not closed. -/
theorem q5_integrated_band_remainder_not_closed
    {integratedRemainder : Nat}
    (h : q5IntegratedRemainderInBand integratedRemainder) :
    ¬ q5WouldCloseIf integratedRemainder :=
  positive_yield_discrepancy_implies_q5_not_closed
    (Nat.lt_of_lt_of_le (by decide) h.1)

/--
EQ-OPEN-YIELD-NC-01 honesty lock: instantaneous Miles EMP band membership does
not discharge Q5 over the integrated band. The `factor` hypothesis is unused by
design — it carries no information about the integrated remainder.
-/
theorem instantaneous_miles_band_does_not_discharge_q5
    {factor : Nat}
    (_hMiles : q5InstantaneousMilesInBand factor) :
    ¬ (∀ integratedRemainder, q5IntegratedRemainderInBand integratedRemainder →
        q5WouldCloseIf integratedRemainder) := fun hAll =>
  q5_integrated_band_remainder_not_closed q5_integrated_band_lo_in_band
    (hAll _ q5_integrated_band_lo_in_band)

/-- EQ-OPEN-YIELD-NC-01: Miles band membership does not imply `q5IntegratedYieldClosed`. -/
theorem miles_band_does_not_imply_q5_closed :
    ¬ (∀ factor integratedRemainder, q5InstantaneousMilesInBand factor →
        q5IntegratedYieldClosed integratedRemainder) := fun hAll =>
  q5_integrated_band_remainder_not_closed q5_integrated_band_lo_in_band
    (hAll milesInstantaneousBandLo integratedYieldDiscrepancyLo
      ⟨Nat.le_refl _, by decide⟩)

/-! ### EQ-YIELD-MILES-EMP-NC-01 — Miles EMP ~2× heat/He ⇏ integrated yield (BDS-395) -/

/-- Canonical ~2× instantaneous Miles EMP heat/He factor (inside [1,3] band). -/
def milesEmpApproxTwoFactor : Nat := 2

theorem miles_emp_approx_two_in_band :
    q5InstantaneousMilesInBand milesEmpApproxTwoFactor := by
  unfold milesEmpApproxTwoFactor q5InstantaneousMilesInBand
    milesInstantaneousBandLo milesInstantaneousBandHi
  exact ⟨by decide, by decide⟩

/-- Provenance kind for Miles heat/He EMP vs integrated yield surfaces. -/
inductive MilesEmpEvidenceKind where
  /-- Instantaneous Miles EMP heat↔He correlation band (~2×; miles1993). -/
  | instantaneousHeatHeBand
  /-- Duty-cycle expected-yield bookkeeping (EQ-YIELD-ACCT-01; no observed ΔN). -/
  | expectedDutyCycleBookkeeping
  /-- Cite-gated time-resolved simultaneous heat+He with calibrated efficiencies. -/
  | calibratedSimultaneousIntegratedYield
  deriving DecidableEq, Repr

/-- UNDISHARGED: integrated ⁴He/heat yield discharge requires calibrated
    simultaneous integrated provenance. Instantaneous Miles EMP never inhabits it. -/
def IntegratedYieldDischarge (kinds : List MilesEmpEvidenceKind) : Prop :=
  kinds ≠ [] ∧
    ∀ k ∈ kinds, k = MilesEmpEvidenceKind.calibratedSimultaneousIntegratedYield

/-- Hard honesty: nature-proof token stays false on YIELD / Miles EMP surfaces. -/
def lenrProved : Bool := false

theorem yield_lenr_proved_false : lenrProved = false := rfl

/-- Instantaneous Miles EMP ~2× is never itself integrated-yield discharge. -/
def milesEmpIsIntegratedYieldDischarge : Bool := false

theorem miles_emp_is_not_integrated_yield_discharge :
    milesEmpIsIntegratedYieldDischarge = false := rfl

/-- EQ-YIELD-MILES-EMP-NC-01: a bag containing instantaneous Miles EMP heat/He
    band evidence is not integrated-yield discharge. -/
theorem miles_emp_band_does_not_entail_integrated_yield_discharge
    {kinds : List MilesEmpEvidenceKind}
    (h : MilesEmpEvidenceKind.instantaneousHeatHeBand ∈ kinds) :
    ¬ IntegratedYieldDischarge kinds := by
  intro hDisc
  have : MilesEmpEvidenceKind.instantaneousHeatHeBand =
      MilesEmpEvidenceKind.calibratedSimultaneousIntegratedYield :=
    hDisc.2 _ h
  cases this

/-- Expected-yield duty bookkeeping likewise never underwrites discharge. -/
theorem expected_duty_bookkeeping_does_not_entail_integrated_yield_discharge
    {kinds : List MilesEmpEvidenceKind}
    (h : MilesEmpEvidenceKind.expectedDutyCycleBookkeeping ∈ kinds) :
    ¬ IntegratedYieldDischarge kinds := by
  intro hDisc
  have : MilesEmpEvidenceKind.expectedDutyCycleBookkeeping =
      MilesEmpEvidenceKind.calibratedSimultaneousIntegratedYield :=
    hDisc.2 _ h
  cases this

/-- Instantiation: Miles EMP ~2× alone keeps Q5 open / `lenr_proved` false. -/
theorem miles_emp_approx_two_alone_keeps_yield_open :
    q5InstantaneousMilesInBand milesEmpApproxTwoFactor
      ∧ ¬ IntegratedYieldDischarge
          [MilesEmpEvidenceKind.instantaneousHeatHeBand]
      ∧ milesEmpIsIntegratedYieldDischarge = false
      ∧ ¬ q5IntegratedYieldClosed integratedYieldDiscrepancyLo
      ∧ lenrProved = false := by
  refine ⟨miles_emp_approx_two_in_band, ?_,
    miles_emp_is_not_integrated_yield_discharge, ?_, yield_lenr_proved_false⟩
  · exact miles_emp_band_does_not_entail_integrated_yield_discharge (by simp)
  · exact q5_integrated_band_remainder_not_closed q5_integrated_band_lo_in_band

/-- Mixed bag: Miles EMP band + expected-yield bookkeeping still ⇏ discharge. -/
theorem miles_emp_with_expected_bookkeeping_keeps_yield_open :
    ¬ IntegratedYieldDischarge
        [MilesEmpEvidenceKind.instantaneousHeatHeBand,
          MilesEmpEvidenceKind.expectedDutyCycleBookkeeping]
      ∧ ¬ q5IntegratedYieldClosed integratedYieldDiscrepancyLo
      ∧ lenrProved = false := by
  refine ⟨?_, q5_integrated_band_remainder_not_closed q5_integrated_band_lo_in_band,
    yield_lenr_proved_false⟩
  exact miles_emp_band_does_not_entail_integrated_yield_discharge (by simp)

/-- EQ-YIELD-MILES-EMP-NC-01 ∘ EQ-OPEN-YIELD-01: ~2× Miles EMP factor never
    closes Q5 for any integrated remainder in the open DEF band. -/
theorem miles_emp_approx_two_does_not_close_q5
    {integratedRemainder : Nat}
    (hBand : q5IntegratedRemainderInBand integratedRemainder) :
    q5InstantaneousMilesInBand milesEmpApproxTwoFactor
      ∧ ¬ IntegratedYieldDischarge
          [MilesEmpEvidenceKind.instantaneousHeatHeBand]
      ∧ ¬ q5IntegratedYieldClosed integratedRemainder
      ∧ milesEmpIsIntegratedYieldDischarge = false
      ∧ lenrProved = false := by
  refine ⟨miles_emp_approx_two_in_band, ?_,
    q5_integrated_band_remainder_not_closed hBand,
    miles_emp_is_not_integrated_yield_discharge, yield_lenr_proved_false⟩
  exact miles_emp_band_does_not_entail_integrated_yield_discharge (by simp)

/-- Even a (hypothetical) calibrated integrated-yield discharge bag does not
    flip `lenr_proved`. Distinct from EQ-YIELD-EFF-NC-01 (efficiency provenance). -/
theorem integrated_yield_discharge_does_not_flip_lenr
    {kinds : List MilesEmpEvidenceKind}
    (_h : IntegratedYieldDischarge kinds) :
    lenrProved = false
      ∧ milesEmpIsIntegratedYieldDischarge = false :=
  ⟨yield_lenr_proved_false, miles_emp_is_not_integrated_yield_discharge⟩

/-! ### EQ-YIELD-EFF-NC-01 — retention/collection efficiency ⇏ Q5 -/

open LenrFormal.YieldAccounting

/-- EQ-YIELD-EFF-NC-01: ineligible efficiency provenance ⇏ Q5 closed. -/
theorem ineligible_he_efficiency_does_not_close_q5
    (p : HeYieldEfficiencyProvenance)
    (h : ¬ p.Eligible)
    (integratedRemainder : Nat) :
    ¬ (p.Eligible ∧ q5IntegratedYieldClosed integratedRemainder) := by
  intro ⟨he, _⟩
  exact h he

/-- Miles EMP without retention/collection efficiency never closes Q5. -/
theorem miles_emp_without_efficiency_does_not_close_q5
    (integratedRemainder : Nat) :
    ¬ (milesEmpLacksEfficiencyProvenance.Eligible ∧
        q5IntegratedYieldClosed integratedRemainder) :=
  ineligible_he_efficiency_does_not_close_q5
    milesEmpLacksEfficiencyProvenance
    miles_emp_lacks_efficiency_not_Eligible
    integratedRemainder

/-! ### EQ-YIELD-SIMULT-NC-01 — non-simultaneous / efficiency-less pairing ⇏ Q5 (BDS-400) -/

/-- EQ-YIELD-SIMULT-NC-01: non-simultaneous / efficiency-less pairing bag
    ⇏ Q5 closed. Distinct from EQ-YIELD-EFF-NC-01 / EQ-YIELD-MILES-EMP-NC-01. -/
theorem non_simultaneous_pairing_does_not_close_q5
    {kinds : List HeCaloPairingEvidenceKind}
    (h : ¬ SimultaneousPairedYieldDischarge kinds)
    (integratedRemainder : Nat) :
    ¬ (SimultaneousPairedYieldDischarge kinds ∧
        q5IntegratedYieldClosed integratedRemainder) := by
  intro ⟨hd, _⟩
  exact h hd

/-- Non-simultaneous He+calo pairing never closes Q5. -/
theorem non_simultaneous_he_calo_does_not_close_q5
    (integratedRemainder : Nat) :
    ¬ (SimultaneousPairedYieldDischarge
          [HeCaloPairingEvidenceKind.nonSimultaneousHeCaloPairing] ∧
        q5IntegratedYieldClosed integratedRemainder) :=
  non_simultaneous_pairing_does_not_close_q5
    (non_simultaneous_pairing_does_not_entail_paired_yield_discharge (by simp))
    integratedRemainder

/-- Efficiency-less He+calo pairing never closes Q5. -/
theorem efficiency_less_he_calo_does_not_close_q5
    (integratedRemainder : Nat) :
    ¬ (SimultaneousPairedYieldDischarge
          [HeCaloPairingEvidenceKind.efficiencyLessHeCaloPairing] ∧
        q5IntegratedYieldClosed integratedRemainder) :=
  non_simultaneous_pairing_does_not_close_q5
    (efficiency_less_pairing_does_not_entail_paired_yield_discharge (by simp))
    integratedRemainder

/-- EQ-YIELD-SIMULT-NC-01 ∘ EQ-OPEN-YIELD-01: non-simultaneous + efficiency-less
    pairing never closes Q5 for any integrated remainder in the open DEF band. -/
theorem non_simultaneous_efficiency_less_do_not_close_q5
    {integratedRemainder : Nat}
    (hBand : q5IntegratedRemainderInBand integratedRemainder) :
    ¬ SimultaneousPairedYieldDischarge
        [HeCaloPairingEvidenceKind.nonSimultaneousHeCaloPairing,
          HeCaloPairingEvidenceKind.efficiencyLessHeCaloPairing]
      ∧ ¬ q5IntegratedYieldClosed integratedRemainder
      ∧ nonSimultaneousIsPairedYieldDischarge = false
      ∧ efficiencyLessIsPairedYieldDischarge = false
      ∧ yieldSimultLenrProved = false := by
  refine ⟨?_, q5_integrated_band_remainder_not_closed hBand,
    non_simultaneous_is_not_paired_yield_discharge,
    efficiency_less_is_not_paired_yield_discharge, yield_simult_lenr_proved_false⟩
  exact non_simultaneous_pairing_does_not_entail_paired_yield_discharge (by simp)

/-! ### Affirmative would-close-if underwrites (runway-accurate)

Legacy `qNWouldCloseIf` / numeric closure predicates encode only the
**identity** half of each EQ-OPEN (remainder = 0, ratio ≥ target, …).
`EQ_OPEN_CLOSURE_RUNWAY` affirmative drafts also require the IR
`still_missing` witnesses (constrained matrix/occupation, calibrated
efficiency+coincidence, experimentally constrained occupancy/collective,
independent EC measurement + mass-renorm gates, simultaneous heat+He with
efficiency). These underwrites densify that gap into clearer hypotheses:
partial numeric closure alone is **not** affirmative Eligible; even an
Eligible underwrite does **not** flip `lenr_proved` or discharge EQ-OPEN-*.

Honesty (F13): the Bool conjuncts on these structures are **caller
assertions**, not verified IR / lab evidence. Eligible provenance /
content-hash / typed units stay unbound here. FORM-IMPORT artifact
attestation (when present) authenticates assertion/provenance only —
never physical correctness, never EQ-OPEN discharge.
-/

/-- Module-local nature-proof token on affirmative underwrite surfaces. -/
def affirmativeUnderwriteLenrProved : Bool := false

theorem affirmative_underwrite_lenr_proved_false :
    affirmativeUnderwriteLenrProved = false := rfl

/-! #### Q1 — remainder zero ∧ constrained matrix ∧ constrained occupation -/

/-- Affirmative Q1 underwrite matching the runway draft for EQ-OPEN-MEV-01. -/
structure Q1AffirmativeUnderwrite where
  openRemainder : Nat
  matrixElementConstrained : Bool
  occupationConstrained : Bool
  deriving DecidableEq, Repr

/-- Eligible only when remainder is zero **and** both still_missing witnesses. -/
def Q1AffirmativeUnderwrite.Eligible (u : Q1AffirmativeUnderwrite) : Prop :=
  u.openRemainder = 0 ∧
    u.matrixElementConstrained = true ∧
    u.occupationConstrained = true

instance (u : Q1AffirmativeUnderwrite) : Decidable u.Eligible := by
  unfold Q1AffirmativeUnderwrite.Eligible
  infer_instance

/-- Remainder-zero identity alone (legacy `q1WouldCloseIf`) without matrix /
    occupation constraints. -/
def q1RemainderZeroOnly (openRemainder : Nat) : Q1AffirmativeUnderwrite :=
  { openRemainder := openRemainder
    matrixElementConstrained := false
    occupationConstrained := false }

theorem q1_remainder_zero_alone_not_Eligible :
    ¬ (q1RemainderZeroOnly 0).Eligible := by
  intro he
  unfold Q1AffirmativeUnderwrite.Eligible q1RemainderZeroOnly at he
  exact Bool.noConfusion he.2.1

/-- Intermediate: Eligible implies the numeric Q1 identity. -/
theorem q1_affirmative_implies_remainder_closed
    {u : Q1AffirmativeUnderwrite} (h : u.Eligible) :
    q1MeVEnergyGapClosed u.openRemainder :=
  h.1

/-- Intermediate: Eligible implies legacy would-close-if. -/
theorem q1_affirmative_implies_would_close_if
    {u : Q1AffirmativeUnderwrite} (h : u.Eligible) :
    q1WouldCloseIf u.openRemainder :=
  h.1

/-- Constructive would-close-if: all three conjuncts ⇒ Eligible. -/
theorem q1_affirmative_when_remainder_zero_and_constrained
    {u : Q1AffirmativeUnderwrite}
    (hr : u.openRemainder = 0)
    (hm : u.matrixElementConstrained = true)
    (ho : u.occupationConstrained = true) :
    u.Eligible :=
  ⟨hr, hm, ho⟩

/-- Intermediate: Eligible implies the MEV still_missing witnesses. -/
theorem q1_affirmative_implies_still_missing_witnesses
    {u : Q1AffirmativeUnderwrite} (h : u.Eligible) :
    u.matrixElementConstrained = true ∧ u.occupationConstrained = true :=
  ⟨h.2.1, h.2.2⟩

/-- Positive remainder blocks affirmative Eligible (clearer deficit ⇒ ¬closed). -/
theorem q1_positive_remainder_not_affirmative
    {u : Q1AffirmativeUnderwrite} (h : 0 < u.openRemainder) :
    ¬ u.Eligible := by
  intro he
  exact (Nat.ne_of_gt h) he.1

/-- Label-only MeV channel (EQ-MEV-LABEL-NC-01) never underwrites affirmative Q1. -/
theorem labeled_hypothesis_not_q1_affirmative
    (h : MeVGapHypothesis) :
    ¬ (q1RemainderZeroOnly 0).Eligible ∧
      ¬ (labeledHypothesisOnly h).Eligible ∧
      affirmativeUnderwriteLenrProved = false :=
  ⟨q1_remainder_zero_alone_not_Eligible,
    labeled_hypothesis_not_Eligible h,
    affirmative_underwrite_lenr_proved_false⟩

/-- Even a (hypothetical) Eligible Q1 underwrite does not flip `lenr_proved`. -/
theorem q1_affirmative_does_not_flip_lenr
    {u : Q1AffirmativeUnderwrite} (_h : u.Eligible) :
    affirmativeUnderwriteLenrProved = false ∧ lenrProved = false :=
  ⟨affirmative_underwrite_lenr_proved_false, yield_lenr_proved_false⟩

/-! #### Q2 — lattice ratio under cited absorption **or** BR≤UL with coincidence -/

/-- Affirmative Q2 underwrite matching the runway draft for EQ-OPEN-RAD-01. -/
structure Q2AffirmativeUnderwrite where
  phononOverGamma : Nat
  absorptionModelCited : Bool
  measuredBrMilli : Nat
  detectorUlMilli : Nat
  efficiencyCalibrated : Bool
  geometryDocumented : Bool
  heatCoincidence : Bool
  deriving DecidableEq, Repr

/-- Lattice path: ratio meets target under a cited absorption model. -/
def Q2AffirmativeUnderwrite.LatticeEligible (u : Q2AffirmativeUnderwrite) : Prop :=
  latticeGammaTarget ≤ u.phononOverGamma ∧ u.absorptionModelCited = true

instance (u : Q2AffirmativeUnderwrite) : Decidable u.LatticeEligible := by
  unfold Q2AffirmativeUnderwrite.LatticeEligible
  infer_instance

/-- Detector path: measured BR_γ ≤ UL with efficiency / geometry / coincidence. -/
def Q2AffirmativeUnderwrite.DetectorEligible (u : Q2AffirmativeUnderwrite) : Prop :=
  u.measuredBrMilli ≤ u.detectorUlMilli ∧
    0 < u.detectorUlMilli ∧
    u.efficiencyCalibrated = true ∧
    u.geometryDocumented = true ∧
    u.heatCoincidence = true

instance (u : Q2AffirmativeUnderwrite) : Decidable u.DetectorEligible := by
  unfold Q2AffirmativeUnderwrite.DetectorEligible
  infer_instance

/-- Affirmative Eligible via either runway path. -/
def Q2AffirmativeUnderwrite.Eligible (u : Q2AffirmativeUnderwrite) : Prop :=
  u.LatticeEligible ∨ u.DetectorEligible

instance (u : Q2AffirmativeUnderwrite) : Decidable u.Eligible := by
  unfold Q2AffirmativeUnderwrite.Eligible
  infer_instance

/-- Ratio-only legacy `q2WouldCloseIf` without absorption / detector provenance. -/
def q2RatioOnly (phononOverGamma : Nat) : Q2AffirmativeUnderwrite :=
  { phononOverGamma := phononOverGamma
    absorptionModelCited := false
    measuredBrMilli := 1000
    detectorUlMilli := 0
    efficiencyCalibrated := false
    geometryDocumented := false
    heatCoincidence := false }

theorem q2_ratio_alone_not_Eligible
    (ratio : Nat) :
    ¬ (q2RatioOnly ratio).Eligible := by
  intro he
  cases he with
  | inl hLat =>
    unfold Q2AffirmativeUnderwrite.LatticeEligible q2RatioOnly at hLat
    exact Bool.noConfusion hLat.2
  | inr hDet =>
    unfold Q2AffirmativeUnderwrite.DetectorEligible q2RatioOnly at hDet
    exact Nat.lt_irrefl 0 hDet.2.1

/-- Intermediate: lattice Eligible implies legacy would-close-if. -/
theorem q2_lattice_affirmative_implies_would_close_if
    {u : Q2AffirmativeUnderwrite} (h : u.LatticeEligible) :
    q2WouldCloseIf u.phononOverGamma :=
  h.1

/-- Intermediate: detector Eligible implies numeric Q2 closed. -/
theorem q2_detector_affirmative_implies_br_closed
    {u : Q2AffirmativeUnderwrite} (h : u.DetectorEligible) :
    q2RadiationSuppressionClosed u.measuredBrMilli u.detectorUlMilli :=
  h.1

/-- Constructive lattice path: ratio≥target ∧ cited absorption ⇒ LatticeEligible. -/
theorem q2_affirmative_when_lattice_cited
    {u : Q2AffirmativeUnderwrite}
    (hR : latticeGammaTarget ≤ u.phononOverGamma)
    (hA : u.absorptionModelCited = true) :
    u.LatticeEligible :=
  ⟨hR, hA⟩

/-- Constructive detector path: BR≤UL ∧ UL>0 ∧ efficiency ∧ geometry ∧
    heat coincidence ⇒ DetectorEligible. -/
theorem q2_affirmative_when_detector_calibrated
    {u : Q2AffirmativeUnderwrite}
    (hBr : u.measuredBrMilli ≤ u.detectorUlMilli)
    (hUl : 0 < u.detectorUlMilli)
    (hEff : u.efficiencyCalibrated = true)
    (hGeom : u.geometryDocumented = true)
    (hCoin : u.heatCoincidence = true) :
    u.DetectorEligible :=
  ⟨hBr, hUl, hEff, hGeom, hCoin⟩

/-- LatticeEligible lifts to affirmative Eligible (left runway path). -/
theorem q2_lattice_eligible_is_Eligible
    {u : Q2AffirmativeUnderwrite} (h : u.LatticeEligible) :
    u.Eligible :=
  Or.inl h

/-- DetectorEligible lifts to affirmative Eligible (right runway path). -/
theorem q2_detector_eligible_is_Eligible
    {u : Q2AffirmativeUnderwrite} (h : u.DetectorEligible) :
    u.Eligible :=
  Or.inr h

/-- Intermediate: lattice Eligible implies the absorption still_missing witness. -/
theorem q2_lattice_affirmative_implies_absorption_cited
    {u : Q2AffirmativeUnderwrite} (h : u.LatticeEligible) :
    u.absorptionModelCited = true :=
  h.2

/-- Intermediate: detector Eligible implies efficiency / geometry / coincidence. -/
theorem q2_detector_affirmative_implies_still_missing_witnesses
    {u : Q2AffirmativeUnderwrite} (h : u.DetectorEligible) :
    u.efficiencyCalibrated = true ∧
      u.geometryDocumented = true ∧
      u.heatCoincidence = true :=
  ⟨h.2.2.1, h.2.2.2.1, h.2.2.2.2⟩

/-- Bare detector-UL posture (no efficiency / geometry / coincidence; UL=0)
    never underwrites affirmative Q2 — densifies EQ-RAD-EFF/COINC still_missing
    on the would-close-if surface without importing RadiationBounds. -/
def q2BareDetectorUlOnly (measuredBrMilli ulMilli : Nat) : Q2AffirmativeUnderwrite :=
  { phononOverGamma := 0
    absorptionModelCited := false
    measuredBrMilli := measuredBrMilli
    detectorUlMilli := ulMilli
    efficiencyCalibrated := false
    geometryDocumented := false
    heatCoincidence := false }

theorem q2_bare_ul_not_Eligible
    (measuredBrMilli ulMilli : Nat) :
    ¬ (q2BareDetectorUlOnly measuredBrMilli ulMilli).Eligible := by
  intro he
  cases he with
  | inl hLat =>
    unfold Q2AffirmativeUnderwrite.LatticeEligible q2BareDetectorUlOnly at hLat
    exact Bool.noConfusion hLat.2
  | inr hDet =>
    unfold Q2AffirmativeUnderwrite.DetectorEligible q2BareDetectorUlOnly at hDet
    exact Bool.noConfusion hDet.2.2.1

/-- FC / harmonic ratio floor 0 never underwrites affirmative Q2. -/
theorem q2_zero_ratio_not_affirmative :
    ¬ (q2RatioOnly 0).Eligible ∧
      ¬ q2WouldCloseIf 0 ∧
      ¬ (q2BareDetectorUlOnly 1000 0).Eligible ∧
      affirmativeUnderwriteLenrProved = false := by
  refine ⟨q2_ratio_alone_not_Eligible 0, ?_,
    q2_bare_ul_not_Eligible 1000 0,
    affirmative_underwrite_lenr_proved_false⟩
  intro h
  unfold q2WouldCloseIf latticeGammaTarget at h
  exact Nat.not_le.mpr (by decide : (0 : Nat) < 100000000000) h

theorem q2_affirmative_does_not_flip_lenr
    {u : Q2AffirmativeUnderwrite} (_h : u.Eligible) :
    affirmativeUnderwriteLenrProved = false :=
  affirmative_underwrite_lenr_proved_false

/-! #### Q3 — nonnegative log budget ∧ experimentally constrained factors -/

/-- Affirmative Q3 underwrite matching the runway draft for EQ-OPEN-RATE-01. -/
structure Q3AffirmativeUnderwrite where
  log10Events : Int
  occupancyExperimentallyConstrained : Bool
  collectiveExperimentallyConstrained : Bool
  namedRateModeAttested : Bool
  deriving DecidableEq, Repr

/-- Eligible only with nonnegative log budget **and** constrained occupancy /
    collective **and** a named attested rate mode. -/
def Q3AffirmativeUnderwrite.Eligible (u : Q3AffirmativeUnderwrite) : Prop :=
  q3RateBudgetClosed u.log10Events ∧
    u.occupancyExperimentallyConstrained = true ∧
    u.collectiveExperimentallyConstrained = true ∧
    u.namedRateModeAttested = true

instance (u : Q3AffirmativeUnderwrite) : Decidable u.Eligible := by
  unfold Q3AffirmativeUnderwrite.Eligible q3RateBudgetClosed
  infer_instance

/-- Nonnegative log alone without experimental constraints (free-cap posture). -/
def q3LogNonnegOnly (log10Events : Int) : Q3AffirmativeUnderwrite :=
  { log10Events := log10Events
    occupancyExperimentallyConstrained := false
    collectiveExperimentallyConstrained := false
    namedRateModeAttested := false }

theorem q3_log_nonneg_alone_not_Eligible :
    ¬ (q3LogNonnegOnly 0).Eligible := by
  intro he
  unfold Q3AffirmativeUnderwrite.Eligible q3LogNonnegOnly at he
  exact Bool.noConfusion he.2.1

/-- Intermediate: Eligible implies numeric Q3 closed. -/
theorem q3_affirmative_implies_rate_closed
    {u : Q3AffirmativeUnderwrite} (h : u.Eligible) :
    q3RateBudgetClosed u.log10Events :=
  h.1

/-- Constructive would-close-if: nonnegative log ∧ constrained occupancy /
    collective ∧ named attested rate mode ⇒ Eligible. -/
theorem q3_affirmative_when_log_and_constrained
    {u : Q3AffirmativeUnderwrite}
    (hLog : q3RateBudgetClosed u.log10Events)
    (hOcc : u.occupancyExperimentallyConstrained = true)
    (hColl : u.collectiveExperimentallyConstrained = true)
    (hMode : u.namedRateModeAttested = true) :
    u.Eligible :=
  ⟨hLog, hOcc, hColl, hMode⟩

/-- Intermediate: Eligible implies the RATE still_missing witnesses. -/
theorem q3_affirmative_implies_still_missing_witnesses
    {u : Q3AffirmativeUnderwrite} (h : u.Eligible) :
    u.occupancyExperimentallyConstrained = true ∧
      u.collectiveExperimentallyConstrained = true ∧
      u.namedRateModeAttested = true :=
  ⟨h.2.1, h.2.2.1, h.2.2.2⟩

/-- Negative log budget blocks affirmative Eligible. -/
theorem q3_negative_log_not_affirmative
    {u : Q3AffirmativeUnderwrite} (h : u.log10Events < 0) :
    ¬ u.Eligible := by
  intro he
  exact negative_log_budget_implies_q3_not_closed h he.1

/-- Two-body reference budget never underwrites affirmative Q3. -/
theorem two_body_not_q3_affirmative :
    ¬ (q3LogNonnegOnly log10NEvents).Eligible ∧
      ¬ q3RateBudgetClosed log10NEvents ∧
      affirmativeUnderwriteLenrProved = false :=
  ⟨by
      intro he
      unfold Q3AffirmativeUnderwrite.Eligible q3LogNonnegOnly at he
      exact Bool.noConfusion he.2.1,
    two_body_q3_not_closed,
    affirmative_underwrite_lenr_proved_false⟩

theorem q3_affirmative_does_not_flip_lenr
    {u : Q3AffirmativeUnderwrite} (_h : u.Eligible) :
    affirmativeUnderwriteLenrProved = false :=
  affirmative_underwrite_lenr_proved_false

/-! #### Q4 — E≥threshold ∧ independent measurement ∧ mass-renorm gates -/

/-- Q4 would close if supplied energy reaches the EC threshold (numeric half). -/
def q4WouldCloseIf (availableEnergy thresholdEnergy : Nat) : Prop :=
  q4ElectronCaptureSourceClosed availableEnergy thresholdEnergy

theorem q4_would_close_if_energy_meets_threshold
    {availableEnergy thresholdEnergy : Nat}
    (h : thresholdEnergy ≤ availableEnergy) :
    q4WouldCloseIf availableEnergy thresholdEnergy := h

/-- Affirmative Q4 underwrite matching the runway draft for EQ-OPEN-EC-01. -/
structure Q4AffirmativeUnderwrite where
  availableEnergy_meV : Nat
  independentMeasurement : Bool
  massRenormDomainGatesMet : Bool
  deriving DecidableEq, Repr

/-- Eligible only with E≥threshold **and** independent measurement **and**
    mass-renormalization domain gates met as physical claims. -/
def Q4AffirmativeUnderwrite.Eligible (u : Q4AffirmativeUnderwrite) : Prop :=
  q4WouldCloseIf u.availableEnergy_meV ecThreshold_meV ∧
    u.independentMeasurement = true ∧
    u.massRenormDomainGatesMet = true

instance (u : Q4AffirmativeUnderwrite) : Decidable u.Eligible := by
  unfold Q4AffirmativeUnderwrite.Eligible q4WouldCloseIf
    q4ElectronCaptureSourceClosed
  infer_instance

/-- Energy≥threshold alone without measurement / mass-renorm gates. -/
def q4EnergyOnly (availableEnergy_meV : Nat) : Q4AffirmativeUnderwrite :=
  { availableEnergy_meV := availableEnergy_meV
    independentMeasurement := false
    massRenormDomainGatesMet := false }

theorem q4_energy_alone_not_Eligible
    (availableEnergy_meV : Nat) :
    ¬ (q4EnergyOnly availableEnergy_meV).Eligible := by
  intro he
  unfold Q4AffirmativeUnderwrite.Eligible q4EnergyOnly at he
  exact Bool.noConfusion he.2.1

/-- Intermediate: Eligible implies numeric Q4 closed. -/
theorem q4_affirmative_implies_ec_closed
    {u : Q4AffirmativeUnderwrite} (h : u.Eligible) :
    q4ElectronCaptureSourceClosed u.availableEnergy_meV ecThreshold_meV :=
  h.1

/-- Intermediate: Eligible implies the EC still_missing witnesses. -/
theorem q4_affirmative_implies_still_missing_witnesses
    {u : Q4AffirmativeUnderwrite} (h : u.Eligible) :
    u.independentMeasurement = true ∧
      u.massRenormDomainGatesMet = true :=
  ⟨h.2.1, h.2.2⟩

/-- Double-layer stated energy never underwrites affirmative Q4. -/
theorem q4_double_layer_not_affirmative :
    ¬ (q4EnergyOnly doubleLayer_meV).Eligible ∧
      ¬ q4WouldCloseIf doubleLayer_meV ecThreshold_meV ∧
      affirmativeUnderwriteLenrProved = false :=
  ⟨q4_energy_alone_not_Eligible doubleLayer_meV,
    q4_stated_numbers_do_not_close,
    affirmative_underwrite_lenr_proved_false⟩

/-- CM-budget hi cap never underwrites affirmative Q4. -/
theorem q4_cm_budget_hi_not_affirmative :
    ¬ (q4EnergyOnly WeakInteraction.cmBudgetHi_meV).Eligible ∧
      ¬ q4WouldCloseIf WeakInteraction.cmBudgetHi_meV ecThreshold_meV ∧
      affirmativeUnderwriteLenrProved = false :=
  ⟨q4_energy_alone_not_Eligible WeakInteraction.cmBudgetHi_meV,
    WeakInteraction.cm_budget_does_not_close (Nat.le_refl _),
    affirmative_underwrite_lenr_proved_false⟩

/-- Constructive would-close-if: all three conjuncts ⇒ Eligible. -/
theorem q4_affirmative_when_measured_above_threshold
    {u : Q4AffirmativeUnderwrite}
    (hE : q4WouldCloseIf u.availableEnergy_meV ecThreshold_meV)
    (hM : u.independentMeasurement = true)
    (hR : u.massRenormDomainGatesMet = true) :
    u.Eligible :=
  ⟨hE, hM, hR⟩

theorem q4_affirmative_does_not_flip_lenr
    {u : Q4AffirmativeUnderwrite} (_h : u.Eligible) :
    affirmativeUnderwriteLenrProved = false ∧
      WeakInteraction.lenrProved = false :=
  ⟨affirmative_underwrite_lenr_proved_false, WeakInteraction.lenr_proved_false⟩

/-! #### Q5 — zero integrated remainder ∧ simultaneous heat+He ∧ efficiency -/

/-- Affirmative Q5 underwrite matching the runway draft for EQ-OPEN-YIELD-01. -/
structure Q5AffirmativeUnderwrite where
  integratedRemainder : Nat
  simultaneousHeatHe : Bool
  efficiencyProvenance : Bool
  deriving DecidableEq, Repr

/-- Eligible only with zero integrated discrepancy **and** simultaneous heat+He
    **and** retention/collection efficiency provenance. -/
def Q5AffirmativeUnderwrite.Eligible (u : Q5AffirmativeUnderwrite) : Prop :=
  q5WouldCloseIf u.integratedRemainder ∧
    u.simultaneousHeatHe = true ∧
    u.efficiencyProvenance = true

instance (u : Q5AffirmativeUnderwrite) : Decidable u.Eligible := by
  unfold Q5AffirmativeUnderwrite.Eligible q5WouldCloseIf q5IntegratedYieldClosed
  infer_instance

/-- Zero-remainder identity alone without simultaneous / efficiency witnesses. -/
def q5RemainderZeroOnly (integratedRemainder : Nat) : Q5AffirmativeUnderwrite :=
  { integratedRemainder := integratedRemainder
    simultaneousHeatHe := false
    efficiencyProvenance := false }

theorem q5_remainder_zero_alone_not_Eligible :
    ¬ (q5RemainderZeroOnly 0).Eligible := by
  intro he
  unfold Q5AffirmativeUnderwrite.Eligible q5RemainderZeroOnly at he
  exact Bool.noConfusion he.2.1

/-- Intermediate: Eligible implies numeric Q5 closed. -/
theorem q5_affirmative_implies_yield_closed
    {u : Q5AffirmativeUnderwrite} (h : u.Eligible) :
    q5IntegratedYieldClosed u.integratedRemainder :=
  h.1

/-- Constructive would-close-if: zero integrated remainder ∧ simultaneous
    heat+He ∧ efficiency provenance ⇒ Eligible. -/
theorem q5_affirmative_when_remainder_zero_and_paired
    {u : Q5AffirmativeUnderwrite}
    (hR : q5WouldCloseIf u.integratedRemainder)
    (hSim : u.simultaneousHeatHe = true)
    (hEff : u.efficiencyProvenance = true) :
    u.Eligible :=
  ⟨hR, hSim, hEff⟩

/-- Intermediate: Eligible implies the YIELD still_missing witnesses. -/
theorem q5_affirmative_implies_still_missing_witnesses
    {u : Q5AffirmativeUnderwrite} (h : u.Eligible) :
    u.simultaneousHeatHe = true ∧ u.efficiencyProvenance = true :=
  ⟨h.2.1, h.2.2⟩

/-- Integrated-band remainder never underwrites affirmative Q5. -/
theorem q5_integrated_band_not_affirmative
    {integratedRemainder : Nat}
    (hBand : q5IntegratedRemainderInBand integratedRemainder) :
    ¬ (q5RemainderZeroOnly integratedRemainder).Eligible ∧
      ¬ q5WouldCloseIf integratedRemainder ∧
      affirmativeUnderwriteLenrProved = false :=
  ⟨by
      intro he
      unfold Q5AffirmativeUnderwrite.Eligible q5RemainderZeroOnly at he
      exact Bool.noConfusion he.2.1,
    q5_integrated_band_remainder_not_closed hBand,
    affirmative_underwrite_lenr_proved_false⟩

/-- Miles EMP ~2× never underwrites affirmative Q5. -/
theorem miles_emp_not_q5_affirmative :
    q5InstantaneousMilesInBand milesEmpApproxTwoFactor ∧
      ¬ (q5RemainderZeroOnly integratedYieldDiscrepancyLo).Eligible ∧
      ¬ IntegratedYieldDischarge
          [MilesEmpEvidenceKind.instantaneousHeatHeBand] ∧
      affirmativeUnderwriteLenrProved = false := by
  refine ⟨miles_emp_approx_two_in_band, ?_, ?_,
    affirmative_underwrite_lenr_proved_false⟩
  · intro he
    unfold Q5AffirmativeUnderwrite.Eligible q5RemainderZeroOnly at he
    exact Bool.noConfusion he.2.1
  · exact miles_emp_band_does_not_entail_integrated_yield_discharge (by simp)

theorem q5_affirmative_does_not_flip_lenr
    {u : Q5AffirmativeUnderwrite} (_h : u.Eligible) :
    affirmativeUnderwriteLenrProved = false ∧ lenrProved = false :=
  ⟨affirmative_underwrite_lenr_proved_false, yield_lenr_proved_false⟩

/-! #### Cross-Q: legacy numeric halves alone keep all five OPEN -/

/-- Instantiation: each legacy numeric half (remainder 0 / ratio-only /
    log≥0 / E≥threshold / ΔN=0) without still_missing witnesses leaves every
    affirmative underwrite ineligible and `lenr_proved` false. -/
theorem legacy_numeric_halves_not_affirmative_any_eq_open :
    ¬ (q1RemainderZeroOnly 0).Eligible ∧
      ¬ (q2RatioOnly latticeGammaTarget).Eligible ∧
      ¬ (q3LogNonnegOnly 0).Eligible ∧
      ¬ (q4EnergyOnly ecThreshold_meV).Eligible ∧
      ¬ (q5RemainderZeroOnly 0).Eligible ∧
      affirmativeUnderwriteLenrProved = false ∧
      lenrProved = false :=
  ⟨q1_remainder_zero_alone_not_Eligible,
    q2_ratio_alone_not_Eligible latticeGammaTarget,
    q3_log_nonneg_alone_not_Eligible,
    q4_energy_alone_not_Eligible ecThreshold_meV,
    q5_remainder_zero_alone_not_Eligible,
    affirmative_underwrite_lenr_proved_false,
    yield_lenr_proved_false⟩

/-! ### Decidable Eligible smoke locks (computable would-close-if)

Concrete legacy halves are `decide`-checkable as ¬Eligible once Decidable
instances land. Does **not** discharge any EQ-OPEN-*.
-/

theorem q1_remainder_zero_alone_not_Eligible_decide :
    ¬ (q1RemainderZeroOnly 0).Eligible := by
  decide

theorem q2_ratio_alone_not_Eligible_decide :
    ¬ (q2RatioOnly latticeGammaTarget).Eligible := by
  decide

theorem q3_log_nonneg_alone_not_Eligible_decide :
    ¬ (q3LogNonnegOnly 0).Eligible := by
  decide

theorem q4_energy_alone_not_Eligible_decide :
    ¬ (q4EnergyOnly ecThreshold_meV).Eligible := by
  decide

theorem q5_remainder_zero_alone_not_Eligible_decide :
    ¬ (q5RemainderZeroOnly 0).Eligible := by
  decide

/-- Decidable joint lock: all five legacy numeric halves fail Eligible. -/
theorem legacy_numeric_halves_not_Eligible_decide :
    ¬ (q1RemainderZeroOnly 0).Eligible ∧
      ¬ (q2RatioOnly latticeGammaTarget).Eligible ∧
      ¬ (q3LogNonnegOnly 0).Eligible ∧
      ¬ (q4EnergyOnly ecThreshold_meV).Eligible ∧
      ¬ (q5RemainderZeroOnly 0).Eligible := by
  decide

end LenrFormal.OpenQuestionBounds
