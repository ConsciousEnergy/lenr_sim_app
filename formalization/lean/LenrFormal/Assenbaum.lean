/-!
Assenbaum — EQ-ASSEN-01 / EQ-ASSEN-DOM-01 / EQ-ASSEN-ACC-01

applicable := U_e < E_kin (energies in milli-eV).
accuracyLicensed := 0 < E_kin ∧ 10 * U_e ≤ E_kin  (ε_ALR = 0.1 model assumption for ≪).

meV encoding (Review 03 L01): a Python eV value maps to Lean Nat meV with
U_e rounded **up** and E_kin rounded **down**. Every Lean `true` is then a
Python `true`, never the reverse. A positive E_kin below 1 meV floors to 0 meV
and is rejected here even where the real-valued Python predicate licenses it.
Shared rows: `formalization/ir/boundary/assenbaum_accuracy.json`
(generated `AssenbaumBoundary.lean`).
-/

namespace LenrFormal.Assenbaum

def applicable (U_e E_kin : Nat) : Prop := U_e < E_kin

def formulaClaimed (U_e E_kin : Nat) : Prop := applicable U_e E_kin

/-- Review 02 F07 + Review 03 L01: E_kin > 0 and U_e/E ≤ 1/10 ⇔ 10·U_e ≤ E_kin (Nat, milli-eV). -/
def accuracyLicensed (U_e E_kin : Nat) : Prop := 0 < E_kin ∧ 10 * U_e ≤ E_kin

/-- Physical Assenbaum output only when accuracy-licensed. -/
def physicalOutputLicensed (U_e E_kin : Nat) : Prop := accuracyLicensed U_e E_kin

instance decApplicable (U_e E_kin : Nat) : Decidable (applicable U_e E_kin) :=
  inferInstanceAs (Decidable (U_e < E_kin))

instance decAccuracyLicensed (U_e E_kin : Nat) : Decidable (accuracyLicensed U_e E_kin) :=
  inferInstanceAs (Decidable (0 < E_kin ∧ 10 * U_e ≤ E_kin))

instance decPhysicalOutputLicensed (U_e E_kin : Nat) :
    Decidable (physicalOutputLicensed U_e E_kin) :=
  inferInstanceAs (Decidable (accuracyLicensed U_e E_kin))

theorem not_applicable_implies_not_claimed
    (U_e E_kin : Nat)
    (h : ¬ applicable U_e E_kin) :
    ¬ formulaClaimed U_e E_kin := h

theorem not_accuracy_implies_no_physical_output
    (U_e E_kin : Nat)
    (h : ¬ accuracyLicensed U_e E_kin) :
    ¬ physicalOutputLicensed U_e E_kin := h

/-- Accuracy license is strictly stronger than the algebraic domain; positivity is in the definition. -/
theorem accuracy_licensed_implies_applicable
    (U_e E_kin : Nat)
    (h : accuracyLicensed U_e E_kin) :
    applicable U_e E_kin := by
  unfold applicable
  obtain ⟨hPos, hLe⟩ := h
  omega

theorem physical_output_implies_claimed
    (U_e E_kin : Nat)
    (h : physicalOutputLicensed U_e E_kin) :
    formulaClaimed U_e E_kin :=
  accuracy_licensed_implies_applicable U_e E_kin h

/-- Zero kinetic energy is never licensed, for any U_e. -/
theorem zero_energy_not_licensed (U_e : Nat) :
    ¬ accuracyLicensed U_e 0 :=
  fun h => Nat.lt_irrefl 0 h.1

/-- Review 03 L01 regression: `10 * 0 ≤ 0` no longer licenses physical output. -/
theorem zero_zero_physical_output_rejected :
    ¬ physicalOutputLicensed 0 0 :=
  zero_energy_not_licensed 0

/-- U_e = 300000 meV (300 eV), E_kin = 100 meV (0.1 eV). -/
theorem thermal_not_applicable :
    ¬ applicable 300000 100 := by
  intro h
  -- h : 300000 < 100
  exact (Nat.not_lt.mpr (by decide : 100 ≤ 300000)) h

/-- Algebraic U_e < E can hold while accuracy fails (U_e/E = 0.2). -/
theorem algebraic_ok_accuracy_fails_example :
    applicable 20 100 ∧ ¬ accuracyLicensed 20 100 := by
  constructor
  · exact (by decide : 20 < 100)
  · exact fun h => (Nat.not_le.mpr (by decide : 100 < 10 * 20)) h.2

theorem accuracy_boundary_licensed :
    accuracyLicensed 10 100 := by
  exact ⟨by decide, by decide⟩

theorem applicable_mono_energy
    {U_e E₁ E₂ : Nat}
    (hApp : applicable U_e E₁)
    (hLe : E₁ ≤ E₂) :
    applicable U_e E₂ :=
  Nat.lt_of_lt_of_le hApp hLe

end LenrFormal.Assenbaum
