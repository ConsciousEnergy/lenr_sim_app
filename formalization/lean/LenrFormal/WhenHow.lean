import LenrFormal.RateBudget
import LenrFormal.Miles

/-!
WhenHow — EQ-WHEN-THRESH-01 / EQ-WHEN-DUTY-01 / EQ-MECH-PATH-01

Predicates for occurrence anchoring, threshold crossing, and mechanism paths.
Duty is licensed only on [0, 1] (hundredths 0..100). Values above 100 are
undefined. Definitions only; no `theorem lenr_occurs`.
-/

namespace LenrFormal.WhenHow

open LenrFormal.RateBudget
open LenrFormal.Miles

/-- Miles-band Q (MeV/He) is in [20, 28] when both heat and He rates are positive. -/
def milesBandAnchored (qHundredths : Nat) : Prop :=
  2000 ≤ qHundredths ∧ qHundredths ≤ 2800

/-- Threshold crossed when volumetric rate floor is met (integer bookkeeping). -/
def thresholdCrossed (rateFloor rateMode : Nat) : Prop :=
  rateMode ≥ rateFloor

/-- Duty hundredths are inside the closed unit interval. -/
def dutyLicensed (dutyHundredths : Nat) : Prop :=
  dutyHundredths ≤ 100

instance (dutyHundredths : Nat) : Decidable (dutyLicensed dutyHundredths) :=
  inferInstanceAs (Decidable (dutyHundredths ≤ 100))

/-- Active time over a licensed duty fraction. Duty above 100 is undefined.
    Integer division truncates toward zero; the remainder is strictly less
    than 100 ticks of the hundredths scale. -/
def dutyCycleYield (totalTime dutyHundredths : Nat) : Option Nat :=
  if dutyHundredths ≤ 100 then
    some ((totalTime * dutyHundredths) / 100)
  else
    none

/-- 2 cycles at 20 kHz is 100 µs; 50% duty leaves 50 µs = 50000 ns. -/
def bridgeActiveNs : Nat := (2 * (1000000000 / 20000) * 50) / 100

theorem bridge_two_cycles_20khz_half_duty : bridgeActiveNs = 50000 := by
  decide

inductive MechanismPath where
  | trappedState
  | phononCascade
  | threeBody
  deriving DecidableEq, Repr

def occurrenceAnchored (qHundredths : Nat) : Prop :=
  milesBandAnchored qHundredths

theorem anchored_in_band_implies_occurrence
    (q : Nat)
    (h : milesBandAnchored q) :
    occurrenceAnchored q :=
  h

theorem threshold_implies_crossed
    (floor mode : Nat)
    (h : thresholdCrossed floor mode) :
    mode ≥ floor :=
  h

theorem duty_above_one_undefined :
    dutyCycleYield 10 101 = none := rfl

theorem full_duty_is_total (totalTime : Nat) :
    dutyCycleYield totalTime 100 = some totalTime := by
  simp [dutyCycleYield, Nat.mul_div_cancel totalTime (by decide : 0 < 100)]

theorem zero_duty_is_zero (totalTime : Nat) :
    dutyCycleYield totalTime 0 = some 0 := by
  simp [dutyCycleYield]

end LenrFormal.WhenHow
