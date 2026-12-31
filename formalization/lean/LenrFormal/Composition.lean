import LenrFormal.Constants

/-!
Composition — EQ-COMP-01/02, EQ-BBL-COMP-01, EQ-PRED-01/02,
and EQ-TUN-BAND-01.

Pipeline selection uses confidence: unique max of
`factor * max(confidence, 1e-6)`, eligibility first, unresolved ties
withhold the group. Bubble-lattice composition remains a separate engine.
-/

namespace LenrFormal.Composition

open LenrFormal.Constants

def maxScore : List Nat → Nat
  | [] => 1
  | x :: xs => List.foldl Nat.max x xs

def productScores (scores : List Nat) : Nat :=
  scores.foldl (· * ·) 1

def composeCapped (groupWinners : List Nat) : Nat :=
  Nat.min (productScores groupWinners) maxEnhancementFactor

theorem composeCapped_le_max (groupWinners : List Nat) :
    composeCapped groupWinners ≤ maxEnhancementFactor := by
  simp [composeCapped]
  exact Nat.min_le_right _ _

theorem intra_group_is_max (a b : Nat) :
    maxScore [a, b] = Nat.max a b := by
  simp [maxScore, List.foldl]

theorem intra_group_not_product
    (a b : Nat)
    (ha : 1 < a)
    (hb : 1 < b) :
    maxScore [a, b] < a * b := by
  have hmax : maxScore [a, b] = Nat.max a b := intra_group_is_max a b
  rw [hmax]
  cases Nat.le_total a b with
  | inl hab =>
      have hm : Nat.max a b = b := Nat.max_eq_right hab
      rw [hm]
      have : 1 * b < a * b := Nat.mul_lt_mul_of_pos_right ha (Nat.zero_lt_of_lt hb)
      simpa using this
  | inr hba =>
      have hm : Nat.max a b = a := Nat.max_eq_left hba
      rw [hm]
      have : a * 1 < a * b := Nat.mul_lt_mul_of_pos_left hb (Nat.zero_lt_of_lt ha)
      simpa using this

theorem empty_compose_le :
    composeCapped [] ≤ maxEnhancementFactor :=
  composeCapped_le_max []

theorem cap_value : maxEnhancementFactor = 100000 := rfl

/-! ### D8 confidence-weighted selection (EQ-COMP-01 / EQ-COMP-02)

Confidence is stored in millionths. The selection floor is 1 (= 10^{-6}).
A unique maximum of `factor * max(confidenceMicro, 1)` wins. A tied
maximum withholds the group (`none`). Ineligible contributions are skipped.
-/

/-- Confidence floor in millionths, matching Python `max(confidence, 1e-6)`. -/
def confidenceFloorMicro : Nat := 1

structure Contribution where
  factor : Nat
  confidenceMicro : Nat
  eligible : Bool
  deriving DecidableEq, Repr

def selectionScore (c : Contribution) : Nat :=
  c.factor * Nat.max c.confidenceMicro confidenceFloorMicro

def eligibleContributions (cs : List Contribution) : List Contribution :=
  cs.filter (fun c => c.eligible)

def maxSelectionScore : List Contribution → Nat
  | [] => 0
  | c :: rest =>
      rest.foldl (fun m x => Nat.max m (selectionScore x)) (selectionScore c)

def tiedWinners (cs : List Contribution) : List Contribution :=
  let eligible := eligibleContributions cs
  let best := maxSelectionScore eligible
  eligible.filter (fun c => selectionScore c = best)

/-- Unique winner factor, or `none` on an empty eligible set or a tie. -/
def selectGroupFactor (cs : List Contribution) : Option Nat :=
  match tiedWinners cs with
  | [winner] => some winner.factor
  | _ => none

/-- Product of unique group winners. A withheld group is skipped (factor 1),
    matching Python which continues without multiplying a tied group. -/
def composeSelected (groups : List (List Contribution)) : Nat :=
  let factors := groups.filterMap selectGroupFactor
  composeCapped factors

theorem confidence_floor_raises_zero :
    selectionScore { factor := 10, confidenceMicro := 0, eligible := true }
      = 10 := by
  decide

theorem unique_confidence_winner :
    selectGroupFactor
      [ { factor := 10, confidenceMicro := 500000, eligible := true }
      , { factor := 8, confidenceMicro := 900000, eligible := true } ]
      = some 8 := by
  decide

theorem tied_maximum_withholds :
    selectGroupFactor
      [ { factor := 4, confidenceMicro := 500000, eligible := true }
      , { factor := 5, confidenceMicro := 400000, eligible := true } ]
      = none := by
  decide

theorem ineligible_is_skipped :
    selectGroupFactor
      [ { factor := 100, confidenceMicro := 1000000, eligible := false }
      , { factor := 3, confidenceMicro := 1000000, eligible := true } ]
      = some 3 := by
  decide

theorem empty_group_undefined :
    selectGroupFactor [] = none := rfl

theorem selected_product_respects_cap :
    composeSelected
      [ [ { factor := 200000, confidenceMicro := 1000000, eligible := true } ] ]
      = maxEnhancementFactor := by
  decide

/-- Mechanisms governed by the EQ-PRED-02 model-input bounds. -/
inductive Mechanism where
  | screening
  | phonon
  | qed
  | compression
  | casimir
  | rydberg
  | loading
  deriving DecidableEq, Repr

/-- EQ-PRED-02 model-assumption inputs, not derived physical limits. -/
def mechanismPhysicsBound : Mechanism → Nat
  | .screening => 100000
  | .phonon => 100
  | .qed => 2
  | .compression => 1000000
  | .casimir => 1000000
  | .rydberg => 10
  | .loading => 3

/-- Input property stating that a mechanism value respects its assumed bound. -/
def respectsPhysicsBound (mechanism : Mechanism) (value : Nat) : Prop :=
  value ≤ mechanismPhysicsBound mechanism

structure MechanismScore where
  raw : Nat
  bound : Nat

def boundedScore (score : MechanismScore) : Nat :=
  Nat.min score.raw score.bound

/-- EQ-BBL-COMP-01: max within a correlated mechanism group. -/
def bubbleGroupScore (scores : List MechanismScore) : Nat :=
  maxScore (scores.map boundedScore)

/-- EQ-BBL-COMP-01: multiply the independently grouped winners. -/
def bubblePhysicsGoverned (groups : List (List MechanismScore)) : Nat :=
  productScores (groups.map bubbleGroupScore)

def rawGroupProduct (scores : List MechanismScore) : Nat :=
  productScores (scores.map (fun score => score.raw))

/-- Naive exploratory product retained only as the EQ-PRED-01 sensitivity tier. -/
def bubbleSensitivityModel (groups : List (List MechanismScore)) : Nat :=
  productScores (groups.map rawGroupProduct)

/-- Global RR-001 display clamp, distinct from per-mechanism physics bounds. -/
def bubbleClaimTierDisplay (groups : List (List MechanismScore)) : Nat :=
  Nat.min (bubblePhysicsGoverned groups) maxEnhancementFactor

structure Prediction where
  sensitivityModel : Nat
  physicsGoverned : Nat
  claimTierDisplay : Nat

/-- EQ-PRED-01 three-tier report; no field is a theorem of nature. -/
def bubblePrediction (groups : List (List MechanismScore)) : Prediction :=
  {
    sensitivityModel := bubbleSensitivityModel groups
    physicsGoverned := bubblePhysicsGoverned groups
    claimTierDisplay := bubbleClaimTierDisplay groups
  }

theorem bubble_group_pair_is_max (a b : MechanismScore) :
    bubbleGroupScore [a, b] = Nat.max (boundedScore a) (boundedScore b) := by
  simp [bubbleGroupScore, maxScore, List.foldl]

theorem bubble_claim_tier_le_cap (groups : List (List MechanismScore)) :
    bubbleClaimTierDisplay groups ≤ maxEnhancementFactor := by
  exact Nat.min_le_right _ _

/-- Illegal product of two already-capped engine totals (EQ-COMP-03). Not physical. -/
theorem illegal_engine_product_at_cap :
    maxEnhancementFactor * maxEnhancementFactor = 10000000000 := by
  decide

theorem illegal_product_exceeds_single_cap :
    maxEnhancementFactor < maxEnhancementFactor * maxEnhancementFactor := by
  decide

end LenrFormal.Composition
