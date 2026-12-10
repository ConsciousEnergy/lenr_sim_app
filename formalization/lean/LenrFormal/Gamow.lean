import LenrFormal.RealShim
import LenrFormal.TypedProxies

/-!
Gamow — EQ-GAMOW-01

`penetration η` returns an `OrderingProxy` whose rank is `expZ (-2η)` on opaque
`expZ : Int → Int` (RealShim).

**Honesty labels (F01, Review 02 typed quarantine):**
- **Not** a physical Gamow / WKB penetration probability in \([0,1]\).
- **Not** a `TypedProxies.Probability` (no coercion from `OrderingProxy`).
- **Not** a log-domain magnitude (prefer log₁₀ / nat-log reporting in the
  Python engine for extremely small positive values).
- **Not** a certified real-valued enclosure; dependent upper bounds
  (`expZ_neg_le_one` / `IntProxyBound`) are Int-proxy bounds only.
- Under the Int proxy, `¬ (0 < expZ (-1))` (`expZ_negative_argument_not_positive`),
  so reading `penetration` as a positive probability is unsuitable.

What **is** proved: antitonicity in η (ordering only) via `expZ_strict_mono`.
What is **not** proved: positivity, probability magnitude, or physical rate.
Axiom inventory: `docs/FORMALIZATION/AXIOM_INVENTORY.md`.
-/

namespace LenrFormal.Gamow

open LenrFormal.RealShim
open LenrFormal.TypedProxies

/-- Ordering-proxy Gamow antitonicity witness.
    **Non-probability / non-log-domain:** do not interpret as \(P\in[0,1]\).
    Prefer `penetration` over raw `expZ` for consumers that might confuse
    Int ranks with `Probability`. -/
def penetration (eta : Int) : OrderingProxy :=
  OrderingProxy.ofExpZ (-(2 : Int) * eta)

/-- Raw Int rank accessor (ordering algebra only; still not a Probability). -/
def penetrationRank (eta : Int) : Int := (penetration eta).rank

/-- EQ-GAMOW-01: larger η ⇒ strictly smaller proxy (ordering only). -/
theorem penetration_strict_anti_mono
    {eta₁ eta₂ : Int}
    (h : eta₁ < eta₂) :
    penetration eta₂ < penetration eta₁ := by
  have h2 : (0 : Int) < 2 := by decide
  have hmul : (2 : Int) * eta₁ < (2 : Int) * eta₂ :=
    Int.mul_lt_mul_of_pos_left h h2
  have hneg : -(2 : Int) * eta₂ < -(2 : Int) * eta₁ := by
    have := Int.neg_lt_neg hmul
    simpa [Int.neg_mul] using this
  exact expZ_strict_mono hneg

/-- Rank form of EQ-GAMOW-01 (same axioms; still not Probability). -/
theorem penetrationRank_strict_anti_mono
    {eta₁ eta₂ : Int}
    (h : eta₁ < eta₂) :
    penetrationRank eta₂ < penetrationRank eta₁ :=
  (OrderingProxy.lt_iff _ _).mp (penetration_strict_anti_mono h)

end LenrFormal.Gamow
