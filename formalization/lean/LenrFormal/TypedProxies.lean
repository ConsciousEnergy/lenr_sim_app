import LenrFormal.RealShim

/-!
TypedProxies — F01 residual quarantine (Review 02 / `formal/review02-typed-proxies`).

**Goal:** separate integer *ordering* witnesses from *probability* and from
numeric *physical* bound claims by type, not by comment alone.

- `OrderingProxy` wraps an `Int` rank from `RealShim.expZ` / Gamow.
- `Probability` is a core-only Nat-scale unit interval (`num/den ∈ [0,1]`).
- `LogMagnitude` is a non-positive log-rank witness (still not `Probability`).
- `IntProxyBound` labels Int arithmetic upper bounds from the expZ bridge.
- There is **no** `Coe OrderingProxy Probability`, **no**
  `Probability.ofOrderingProxy`, and **no**
  `Probability.ofIntProxyBound`.

Does **not** arm mathlib. Real-valued `atten` / `pAny` live only under the
optional parked target `formalization/lean_mathlib/` (not core CI).
Does **not** flip `lenr_proved` or close any `EQ-OPEN-*`.
-/

namespace LenrFormal.TypedProxies

open LenrFormal.RealShim

/-- Integer ordering witness. Not a probability; not a physical magnitude. -/
structure OrderingProxy where
  rank : Int
  deriving DecidableEq, Repr

instance : LT OrderingProxy where
  lt a b := a.rank < b.rank

instance : LE OrderingProxy where
  le a b := a.rank ≤ b.rank

instance (a b : OrderingProxy) : Decidable (a < b) :=
  inferInstanceAs (Decidable (a.rank < b.rank))

instance (a b : OrderingProxy) : Decidable (a ≤ b) :=
  inferInstanceAs (Decidable (a.rank ≤ b.rank))

theorem OrderingProxy.lt_iff (a b : OrderingProxy) : a < b ↔ a.rank < b.rank :=
  Iff.rfl

theorem OrderingProxy.le_iff (a b : OrderingProxy) : a ≤ b ↔ a.rank ≤ b.rank :=
  Iff.rfl

/-- Quarantine surface: wrap `expZ` into an ordering proxy. -/
def OrderingProxy.ofExpZ (x : Int) : OrderingProxy := ⟨expZ x⟩

/-- Core-only unit-interval witness on a Nat scale (`num/den ∈ [0,1]`).
    Distinct from `OrderingProxy` — no accidental Int→probability coercion. -/
structure Probability where
  num : Nat
  den : Nat
  den_pos : 0 < den
  le_den : num ≤ den
  deriving Repr

namespace Probability

/-- Trivial unit probability `1 = 1/1` (construction demo only). -/
def one : Probability :=
  ⟨1, 1, Nat.zero_lt_one, Nat.le_refl 1⟩

/-- Trivial zero probability `0 = 0/1`. -/
def zero : Probability :=
  ⟨0, 1, Nat.zero_lt_one, Nat.zero_le 1⟩

/-- Build from a licensed Nat fraction in \([0,1]\). -/
def ofNatFraction (num den : Nat) (den_pos : 0 < den) (le_den : num ≤ den) :
    Probability :=
  ⟨num, den, den_pos, le_den⟩

end Probability

/-- Dimensionless log-domain magnitude with proof `logRank ≤ 0`.
    Structural zero (no finite log) is represented by `Option.none` at call
    sites; this type is still **not** a `Probability`. -/
structure LogMagnitude where
  logRank : Int
  nonpos : logRank ≤ 0
  deriving Repr

/-- Int arithmetic bound under the ordering-proxy bridge.
    Not a `Probability` and not a certified real enclosure. -/
structure IntProxyBound where
  value : Int
  deriving DecidableEq, Repr

/-- Wrap `expZ (-S)` as an Int proxy bound for `S ≥ 0`. -/
def IntProxyBound.ofExpZNeg (S : Int) (_hS : 0 ≤ S) : IntProxyBound :=
  ⟨expZ (-S)⟩

theorem IntProxyBound.ofExpZNeg_le_one (S : Int) (hS : 0 ≤ S) :
    (IntProxyBound.ofExpZNeg S hS).value ≤ 1 :=
  expZ_neg_le_one hS

/-! ### Explicitly absent API (F01 quarantine)

We deliberately do **not** define any of:

* `Coe OrderingProxy Probability`
* `Coe OrderingProxy LogMagnitude`
* `Coe IntProxyBound Probability`
* `Probability.ofOrderingProxy`
* `Probability.ofIntProxyBound`
* `Probability.ofExpZ`

Consumers that need a probability must construct `Probability` from a
licensed Nat-scale fraction (or, in the optional mathlib target, from a
real attenuation proof) — never from an ordering rank.
-/

/-- F01: `expZ (-1)` as `OrderingProxy` is not strictly positive, so it cannot
    inhabit a positive-probability reading. -/
theorem expZ_neg_one_proxy_not_positive :
    ¬ (0 < (OrderingProxy.ofExpZ (-1)).rank) :=
  expZ_negative_argument_not_positive

/-- F01: the Int proxy bound at `S = 1` is not strictly positive either. -/
theorem int_proxy_bound_at_one_not_positive :
    ¬ (0 < (IntProxyBound.ofExpZNeg 1 (by decide : (0 : Int) ≤ 1)).value) := by
  intro hpos
  exact expZ_negative_argument_not_positive hpos

/-- Absent-API lock string for docs / CI grep. Do not delete without replacing
    the typed quarantine. -/
def absentCoercionApiLock : String :=
  "no Coe OrderingProxy→Probability; no Probability.ofOrderingProxy; no Probability.ofIntProxyBound"

end LenrFormal.TypedProxies
