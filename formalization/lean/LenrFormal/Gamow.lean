import LenrFormal.RealShim

/-!
Gamow — EQ-GAMOW-01

`penetration η := expZ (-2η)` is an **integer ordering proxy** on opaque
`expZ : Int → Int` (RealShim).

**Honesty labels (F01, 0.4.3 scoped):**
- **Not** a physical Gamow / WKB penetration probability in \([0,1]\).
- **Not** a log-domain magnitude (prefer log₁₀ / nat-log reporting in the
  Python engine for extremely small positive values).
- **Not** a certified real-valued enclosure; dependent upper bounds
  (`expZ_neg_le_one`) are Int-proxy bounds only.
- Under the Int proxy, `¬ (0 < expZ (-1))` (`expZ_negative_argument_not_positive`),
  so reading `penetration` as a positive probability is unsuitable.

What **is** proved: antitonicity in η (ordering only) via `expZ_strict_mono`.
What is **not** proved: positivity, probability magnitude, or physical rate.
Axiom inventory: `docs/FORMALIZATION/AXIOM_INVENTORY.md`.
-/

namespace LenrFormal.Gamow

open LenrFormal.RealShim

/-- Integer ordering proxy for Gamow-like antitonicity.
    **Non-probability / non-log-domain label:** do not interpret as \(P\in[0,1]\). -/
def penetration (eta : Int) : Int := expZ (-(2 : Int) * eta)

/-- EQ-GAMOW-01: larger η ⇒ strictly smaller proxy value (ordering only). -/
theorem penetration_strict_anti_mono
    {eta₁ eta₂ : Int}
    (h : eta₁ < eta₂) :
    penetration eta₂ < penetration eta₁ := by
  have h2 : (0 : Int) < 2 := by decide
  have hmul : (2 : Int) * eta₁ < (2 : Int) * eta₂ :=
    Int.mul_lt_mul_of_pos_left h h2
  -- negate both sides: -2η₂ < -2η₁
  have hneg : -(2 : Int) * eta₂ < -(2 : Int) * eta₁ := by
    have := Int.neg_lt_neg hmul
    -- this : -(2*eta₂) < -(2*eta₁)
    simpa [Int.neg_mul] using this
  exact expZ_strict_mono hneg

end LenrFormal.Gamow
