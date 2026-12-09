/-!
RealShim — bridge axioms for analysis facts used without mathlib.

**Honesty (F01/F02 + Review 02 typed quarantine):**
There are **exactly two** labelled custom axioms in this module
(`expZ_strict_mono`, `expZ_zero`). Paper / inventory must say **two**, not one.
`opaque expZ : Int → Int` is an integer ordering proxy, **not** `Real.exp`.
Under this Int codomain, strict mono + `expZ 0 = 1` force
`¬ (0 < expZ (-1))` (see `expZ_negative_argument_not_positive`). Therefore
`expZ` must **not** be read as a positive probability in \([0,1]\).

Prefer `LenrFormal.TypedProxies.OrderingProxy.ofExpZ` (and Gamow
`penetration : OrderingProxy`) over raw Int consumption where a caller might
confuse ranks with `TypedProxies.Probability` or a certified physical bound.
`expZ_neg_le_one` is an **Int proxy bound** only — see `IntProxyBound`.

Prefer log-domain magnitudes in the numerical engine.
Full RealShim→mathlib migration remains parked; optional `atten`/`pAny`
candidates live under `formalization/lean_mathlib/` (not core CI) unless
Diadon arms them. Inventory: `docs/FORMALIZATION/AXIOM_INVENTORY.md`.
-/

namespace LenrFormal.RealShim

/-- Abstract exponential on integers (proxy for Real.exp on a scaled domain).
    **Not** a physical probability; Int values on negative arguments are
    forced non-positive under the two bridge axioms (F01). -/
opaque expZ : Int → Int

/-- Strict monotonicity bridge (`Real.exp` is strictly monotone).
    Custom axiom #1 of 2 (F02). -/
axiom expZ_strict_mono : ∀ {x y : Int}, x < y → expZ x < expZ y

/-- Normalization bridge (`Real.exp_zero`: `exp 0 = 1`).
    Custom axiom #2 of 2 (F02) — paper must not claim a single bridge axiom. -/
axiom expZ_zero : expZ 0 = 1

/-- Non-strict monotonicity from the strict-mono bridge. -/
theorem expZ_mono {x y : Int} (h : x ≤ y) : expZ x ≤ expZ y := by
  by_cases hlt : x < y
  · exact Int.le_of_lt (expZ_strict_mono hlt)
  · have heq : x = y := Int.le_antisymm h (Int.not_lt.mp hlt)
    subst heq
    exact Int.le_refl _

/-- Analysis identity: `e^{-S} ≤ e^0` whenever `S ≥ 0`. -/
theorem expZ_neg_le_expZ_zero {S : Int} (hS : 0 ≤ S) : expZ (-S) ≤ expZ 0 :=
  expZ_mono (Int.neg_nonpos_of_nonneg hS)

/-- Analysis identity: `e^{-S} ≤ 1` whenever `S ≥ 0`
    (`Real.exp_neg_le_one_of_nonneg`). Ordering upper bound only under the
    Int proxy — not a certified real enclosure. -/
theorem expZ_neg_le_one {S : Int} (hS : 0 ≤ S) : expZ (-S) ≤ 1 := by
  have h := expZ_neg_le_expZ_zero hS
  rwa [expZ_zero] at h

/-- Multiplicative form used by the Poisson FC bridge:
    `e^{-S} · t ≤ t` for `S ≥ 0` and `t ≥ 0`. -/
theorem expZ_neg_mul_le {S t : Int} (hS : 0 ≤ S) (ht : 0 ≤ t) :
    expZ (-S) * t ≤ t := by
  calc
    expZ (-S) * t ≤ (1 : Int) * t :=
      Int.mul_le_mul_of_nonneg_right (expZ_neg_le_one hS) ht
    _ = t := Int.one_mul t

/-! ### F01 negative-argument honesty (Int proxy ≠ positive probability) -/

/-- F01 / MATH-01: under `expZ_strict_mono` + `expZ_zero`,
    `expZ (-1) < 1`, hence by integrality `expZ (-1) ≤ 0`. -/
theorem expZ_neg_one_nonpos : expZ (-1) ≤ 0 := by
  have hlt : expZ (-1) < 1 := by
    have h := expZ_strict_mono (by decide : (-1 : Int) < 0)
    rwa [expZ_zero] at h
  exact Int.le_of_lt_add_one hlt

/-- F01 / MATH-01: `expZ (-1)` is **not** strictly positive.
    Therefore the Int proxy cannot represent a positive probability at
    negative arguments. Does **not** arm mathlib; does **not** flip
    `lenr_proved` or close any `EQ-OPEN-*`. -/
theorem expZ_negative_argument_not_positive : ¬ (0 < expZ (-1)) := by
  intro hpos
  exact Int.not_lt.mpr expZ_neg_one_nonpos hpos

end LenrFormal.RealShim
