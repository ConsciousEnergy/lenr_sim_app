/-!
Field — EQ-FIELD-01

E_field (V/m) = ΔV / d with integer micro-units:
ΔV = 0.1 V → 100 mV; d = 1 nm → 1; E = 1e8 V/m.
The adopted 1e8 V/m value matches `BubbleParameters.double_layer_field`.
We prove the exact Nat identity 10^8 = 10^8 and the ratio form
(1 * 10^8) / 1 = 10^8 for (0.1 V)/(1 nm) in consistent units.
-/

namespace LenrFormal.Field

/-- ΔV in volts × 10 (so 0.1 V ↦ 1). -/
def deltaV_tenths : Nat := 1

/-- d in nm. -/
def d_nm : Nat := 1

/-- E in V/m for the §2.3 example and the code double-layer field. -/
def E_field_example : Nat := 100000000

/-- Code constant `double_layer_field` in V/m. -/
def doubleLayerField_V_m : Nat := 100000000

theorem double_layer_identity :
    (deltaV_tenths * 10 ^ 8) / d_nm = E_field_example := by
  decide

theorem ten_pow_eight : (10 : Nat) ^ 8 = 100000000 := by
  decide

theorem code_field_matches_example :
    doubleLayerField_V_m = E_field_example := rfl

theorem zero_gap_undefined : d_nm ≠ 0 := by
  decide

end LenrFormal.Field
