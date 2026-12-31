import LenrFormal.NBody

/-!
Branching — EQ-BRANCH-LATTICE-01

Gamma_ph / Gamma_gamma open ratio target and detector upper-bound bookkeeping.
The detector bound is reported in integer log10 space. Zero He, zero
efficiency, or a non-positive branching ratio is undefined (`none`), matching
Python `detector_gamma_ul_log10`.
No measured branching fraction is asserted.
-/

namespace LenrFormal.Branching

open LenrFormal.NBody

/-- Paper §5A.2 open target: lattice phonon branch must dominate γ (not proved). -/
def latticeGammaTarget : Nat := 100000000000  -- 10^11 as Nat stand-in

/-- Bounded floor(log10 n) for n ≥ 1. Fuel 40 covers every table input. -/
def floorLog10Bounded : Nat → Nat → Nat
  | 0, _ => 0
  | fuel + 1, n => if n < 10 then 0 else floorLog10Bounded fuel (n / 10) + 1

def floorLog10 (n : Nat) : Nat := floorLog10Bounded 40 n

/-- Integer log10 of num/den, truncated toward −∞ on the absolute scale of
    the larger side. Undefined when either side is zero. -/
def log10RatioFloor (num den : Nat) : Option Int :=
  if num = 0 ∨ den = 0 then none
  else if den ≤ num then some (floorLog10 (num / den) : Int)
  else some (-(floorLog10 (den / num) : Int))

/-- Detector inequality in log10 space:
    BR_gamma < UL / (epsilon * N_He). Efficiency is in hundredths.
    Zero He, zero efficiency, or zero UL is undefined. -/
def gammaBranchingUpperBound
    (ulCps epsilonHundredths he4PerSec : Nat) : Option Int :=
  if he4PerSec = 0 ∨ epsilonHundredths = 0 ∨ ulCps = 0 then none
  else log10RatioFloor (ulCps * 100) (epsilonHundredths * he4PerSec)

theorem lattice_target_positive : 0 < latticeGammaTarget := by
  decide

theorem tsc_kin_no_primary_gamma : requiresPrimaryGamma true = false :=
  tsc_channel_kin

theorem branching_undefined_zero_he :
    gammaBranchingUpperBound 1 100 0 = none := rfl

theorem branching_undefined_zero_efficiency :
    gammaBranchingUpperBound 1 0 100000000000 = none := rfl

theorem branching_1e11_he_is_minus_11 :
    gammaBranchingUpperBound 1 100 100000000000 = some (-11) := by
  decide

end LenrFormal.Branching
