/-!
Overlap — EQ-OVERLAP-01 / EQ-OVERLAP-02 bookkeeping (paper §2.2).

Halo / interface electron–nucleus overlap is a **model construct**.
The D8 comparator is the hydrogenic 1s probability
\(P_{1s}=1-e^{-2x}(1+2x+2x^{2})\) with \(x=r_0/a\). Lengths in fm and pm
are converted to attometres before any division. The cubic skeleton
\((r_0/a)^3\) and the unlicensed screening factor stay labelled proxies.

At the paper scale \(a=529\) pm and \(r_0=5\) fm the small-x series
\((4/3)x^3\) scaled by \(10^{18}\) is 1125. That number does not show the
orbital exists in the material or that overlap starts a nuclear process.

**Claim tier:** DEF / AX honesty only.
Does **not** prove electron capture, LENR, or discharge any `EQ-OPEN-*`.
There is no `theorem lenr_occurs`.
-/

namespace LenrFormal.Overlap

/-- Nuclear interaction radius in fm (`constants.NUCLEAR_RADIUS_FM` = 5). -/
def nuclearRadius_fm : Nat := 5

/-- Paper orbital scale \(a = 10\,a_0 \approx 0.529\,\mathrm{nm}\) in pm. -/
def orbitalScale_pm : Nat := 529

/-- 1 fm = 1000 am; 1 pm = 1_000_000 am. Convert before dividing. -/
def fmToAttometre (fm : Nat) : Nat := fm * 1000

def pmToAttometre (pm : Nat) : Nat := pm * 1000000

def nuclearRadius_am : Nat := fmToAttometre nuclearRadius_fm

def orbitalScale_am : Nat := pmToAttometre orbitalScale_pm

/-- Small-x 1s comparator scaled by 10^18: floor((4/3) (r0/a)^3 * 10^18).
    `a_am = 0` is undefined. -/
def comparatorScaled_1e18 (r0_am a_am : Nat) : Option Nat :=
  if a_am = 0 then none
  else some ((4 * r0_am * r0_am * r0_am * 1000000000000000000) / (3 * a_am * a_am * a_am))

/-- Labelled cubic skeleton \((r_0/a)^3\), not the comparator. -/
def cubicProxyScaled_1e18 (r0_am a_am : Nat) : Option Nat :=
  if a_am = 0 then none
  else some ((r0_am * r0_am * r0_am * 1000000000000000000) / (a_am * a_am * a_am))

theorem nuclear_radius_is_five_fm : nuclearRadius_fm = 5 := rfl

theorem lengths_share_attometre_units :
    nuclearRadius_am = 5000 ∧ orbitalScale_am = 529000000 := by
  decide

theorem orbital_scale_pos : 0 < orbitalScale_pm := by decide

theorem comparator_undefined_zero_orbital :
    comparatorScaled_1e18 nuclearRadius_am 0 = none := rfl

theorem zero_radius_zero_comparator :
    comparatorScaled_1e18 0 orbitalScale_am = some 0 := by
  decide

theorem paper_comparator_scaled :
    comparatorScaled_1e18 nuclearRadius_am orbitalScale_am = some 1125 := by
  decide

theorem cubic_proxy_is_not_comparator :
    cubicProxyScaled_1e18 nuclearRadius_am orbitalScale_am = some 844 := by
  decide

theorem comparator_differs_from_cubic_proxy :
    comparatorScaled_1e18 nuclearRadius_am orbitalScale_am
      ≠ cubicProxyScaled_1e18 nuclearRadius_am orbitalScale_am := by
  decide

/-- Historical cubic bookkeeping kept only as a labelled proxy. -/
structure OverlapRatio where
  numerator : Nat
  denominator : Nat

def overlapVolumeNum (r0Scaled : Nat) : Nat :=
  r0Scaled * r0Scaled * r0Scaled

def overlapVolumeDen (aScaled : Nat) : Nat :=
  aScaled * aScaled * aScaled

def overlapRatioBookkeeping (r0Scaled aScaled : Nat) : OverlapRatio :=
  { numerator := overlapVolumeNum r0Scaled
    denominator := overlapVolumeDen aScaled }

theorem overlap_ratio_num (r0 a : Nat) :
    (overlapRatioBookkeeping r0 a).numerator = r0 * r0 * r0 := rfl

theorem overlap_ratio_den (r0 a : Nat) :
    (overlapRatioBookkeeping r0 a).denominator = a * a * a := rfl

theorem zero_radius_zero_overlap_num (a : Nat) :
    (overlapRatioBookkeeping 0 a).numerator = 0 := by
  simp [overlapRatioBookkeeping, overlapVolumeNum]

/-! ### EQ-OVERLAP-02 — ensemble product is an upper-bound count, not a rate -/

inductive OverlapProductKind where
  | upperBoundCount
  | nuclearRate
  deriving DecidableEq, Repr

def ensembleProductKind : OverlapProductKind := .upperBoundCount

theorem ensemble_product_is_upper_bound_count :
    ensembleProductKind = OverlapProductKind.upperBoundCount := rfl

theorem ensemble_product_not_nuclear_rate :
    ensembleProductKind ≠ OverlapProductKind.nuclearRate := by
  intro h
  cases h

def lenrProved : Bool := false

theorem lenr_proved_false : lenrProved = false := rfl

end LenrFormal.Overlap
