/-!
Assenbaum — EQ-ASSEN-01 / EQ-ASSEN-DOM-01 / EQ-ASSEN-ACC-01

applicable := U_e < E_kin (energies in milli-eV).
accuracyLicensed := 10 * U_e ≤ E_kin  (ε_ALR = 0.1 model assumption for ≪).
-/

namespace LenrFormal.Assenbaum

def applicable (U_e E_kin : Nat) : Prop := U_e < E_kin

def formulaClaimed (U_e E_kin : Nat) : Prop := applicable U_e E_kin

/-- Review 02 F07: U_e/E ≤ 1/10 ⇔ 10·U_e ≤ E_kin (Nat, milli-eV). -/
def accuracyLicensed (U_e E_kin : Nat) : Prop := 10 * U_e ≤ E_kin

/-- Physical Assenbaum output only when accuracy-licensed. -/
def physicalOutputLicensed (U_e E_kin : Nat) : Prop := accuracyLicensed U_e E_kin

theorem not_applicable_implies_not_claimed
    (U_e E_kin : Nat)
    (h : ¬ applicable U_e E_kin) :
    ¬ formulaClaimed U_e E_kin := h

theorem not_accuracy_implies_no_physical_output
    (U_e E_kin : Nat)
    (h : ¬ accuracyLicensed U_e E_kin) :
    ¬ physicalOutputLicensed U_e E_kin := h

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
  · exact (Nat.not_le.mpr (by decide : 100 < 10 * 20))

theorem accuracy_boundary_licensed :
    accuracyLicensed 10 100 := by
  exact (by decide : 10 * 10 ≤ 100)

theorem applicable_mono_energy
    {U_e E₁ E₂ : Nat}
    (hApp : applicable U_e E₁)
    (hLe : E₁ ≤ E₂) :
    applicable U_e E₂ :=
  Nat.lt_of_lt_of_le hApp hLe

end LenrFormal.Assenbaum
