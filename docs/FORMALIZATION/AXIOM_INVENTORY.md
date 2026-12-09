# Axiom inventory & paper crosswalk (RealShim / F01–F02 + Review 02 typed proxies)

**Date:** 2026-12-09 (America/Los_Angeles)  
**Scope:** Honesty-safe tip-`dev` Prefer-merge for Review 02 F01 residual  
  (`formal/review02-typed-proxies`). Docs + Lean typed quarantine — **no** full
  RealShim→mathlib migration (optional `atten`/`pAny` sketch parked under
  `formalization/lean_mathlib/`, not core CI).  
**Hard locks:** `lenr_proved = false`; all `EQ-OPEN-*` remain **OPEN**; RH/theta
never into discovery scoring; no Path B / marker bump from this package.

## Custom axioms (application-declared)

Pinned Lean module: [`formalization/lean/LenrFormal/RealShim.lean`](../../formalization/lean/LenrFormal/RealShim.lean).

| # | Fully-qualified name | Kind | Statement (short) | Role |
|---|----------------------|------|-------------------|------|
| 1 | `LenrFormal.RealShim.expZ_strict_mono` | `axiom` | \(x < y \Rightarrow \mathrm{expZ}\,x < \mathrm{expZ}\,y\) | Ordering bridge for abstract exponential |
| 2 | `LenrFormal.RealShim.expZ_zero` | `axiom` | \(\mathrm{expZ}\,0 = 1\) | Normalization bridge |

Supporting opaque (not an axiom, but part of the abstraction):

| Name | Type | Honesty |
|------|------|---------|
| `LenrFormal.RealShim.expZ` | `opaque Int → Int` | Integer **ordering proxy**, not `Real.exp`, not a probability |

**Count lock (F02):** the pilot declares **exactly two** labelled custom axioms.
Manuscript / served-doc language that said “one labelled bridge axiom” was
incorrect and remains corrected. Foundational Lean kernel / stdlib dependencies
from `lake build` are separate from these two application axioms; publish both
sets when quoting `#print axioms`.

## Typed quarantine (Review 02 F01 residual)

Pinned module: [`formalization/lean/LenrFormal/TypedProxies.lean`](../../formalization/lean/LenrFormal/TypedProxies.lean).

| Type | Role | Must not be read as |
|------|------|---------------------|
| `OrderingProxy` | Wraps Int rank from `expZ` / Gamow | `Probability`, physical magnitude |
| `Probability` | Core-only Nat-scale unit interval `num/den ∈ [0,1]` | Anything built from an ordering rank |
| `LogMagnitude` | Non-positive log-rank witness | `Probability` |
| `IntProxyBound` | Labels `expZ (-S)` Int upper bounds | Certified real enclosure / `Probability` |

**Absent API (executable quarantine):** no `Coe OrderingProxy Probability`, no
`Probability.ofOrderingProxy`, no `Probability.ofIntProxyBound`, no
`Probability.ofExpZ`. CI: `formalization/scripts/check_typed_proxies.py`.

Gamow `penetration : OrderingProxy` (not raw `Int`). Rank accessor
`penetrationRank` remains ordering algebra only.

## Paper / Lean crosswalk (F02)

| Surface | Prior claim | Correct claim |
|---------|-------------|---------------|
| Epistemic posture / Abstract / §6.1 / methods map | “one labelled bridge axiom `RealShim.expZ_strict_mono`” | **Two** labelled bridge axioms: `expZ_strict_mono` **and** `expZ_zero` |
| Gamow penetration | Int return | `OrderingProxy` return; non-probability |
| `FORMAL_PROOF_STATUS.md` | Labels / neg-arg | Plus typed quarantine + axiom manifest |
| `formalization/lean/README.md` | Int proxy notes | TypedProxies + parked `lean_mathlib/` |

Canonical paper MD: [`docs/A_Unified_Theoretical_Framework_for_LENR.md`](../A_Unified_Theoretical_Framework_for_LENR.md)  
Pack twins: [`LENR_SIM_APP_v2/docs/v0.3.7-beta/paper/`](../../LENR_SIM_APP_v2/docs/v0.3.7-beta/paper/)  
Lean section map: [`formalization/lean/LenrFormal/PaperCrosswalk.lean`](../../formalization/lean/LenrFormal/PaperCrosswalk.lean)  
Machine rows: [`formalization/lean/LenrFormal/AxiomManifest.lean`](../../formalization/lean/LenrFormal/AxiomManifest.lean)

## Negative theorem note (F01 / MATH-01)

Under the two axioms and `Int` codomain:

1. \(-1 < 0\) ⇒ `expZ (-1) < expZ 0` (`expZ_strict_mono`)
2. `expZ 0 = 1` ⇒ `expZ (-1) < 1`
3. Integrality ⇒ `expZ (-1) ≤ 0`
4. Therefore `¬ (0 < expZ (-1))`

Mechanized as:

- `LenrFormal.RealShim.expZ_neg_one_nonpos`
- `LenrFormal.RealShim.expZ_negative_argument_not_positive`
- `LenrFormal.TypedProxies.expZ_neg_one_proxy_not_positive`
- `LenrFormal.TypedProxies.int_proxy_bound_at_one_not_positive`

**Interpretation:** this is a modeling defect **if** `expZ` / Gamow
`penetration` are treated as positive probabilities. It is **not** a Lean
kernel unsoundness claim. Ordering / antitonicity theorems remain valid *under
the abstraction*; they do not certify physical probability magnitudes.

## Per-theorem axiom manifest (custom-axiom consumers)

Reproduce with `cd formalization/lean && lake build` then `#print axioms <name>`.
Expected **application** custom axioms for the RealShim/Gamow/FC/TypedProxies
family (also mirrored in `LenrFormal.AxiomManifest.realShimFamily`):

| Theorem / def | Module | Custom axioms expected | Class | What it certifies | What it does **not** certify |
|---------------|--------|------------------------|-------|-------------------|------------------------------|
| `expZ_mono` | `RealShim` | mono | ordering | Non-strict mono | Probability |
| `expZ_neg_le_one` | `RealShim` | mono + zero | bound | Int upper bound ≤ 1 for \(S\ge 0\) | Real enclosure / positivity of \(e^{-S}\) |
| `expZ_neg_mul_le` | `RealShim` | mono + zero | bound | Multiplicative Int transfer | Physical Poisson weight |
| `expZ_neg_one_nonpos` | `RealShim` | mono + zero | ordering | F01 nonpositivity at −1 | Mathlib repair |
| `expZ_negative_argument_not_positive` | `RealShim` | mono + zero | ordering | F01 ¬(0 < expZ(−1)) | Mathlib repair |
| `OrderingProxy.ofExpZ` | `TypedProxies` | (uses `expZ`) | policy | Quarantine wrap | Probability |
| `IntProxyBound.ofExpZNeg_le_one` | `TypedProxies` | mono + zero | bound | IntProxyBound ≤ 1 | Probability / real enclosure |
| `expZ_neg_one_proxy_not_positive` | `TypedProxies` | mono + zero | policy | Proxy rank not positive | Probability construction |
| `Gamow.penetration` | `Gamow` | (uses `expZ`) | naming | OrderingProxy only | **Not** \(P\in[0,1]\); **not** log-domain |
| `penetration_strict_anti_mono` | `Gamow` | mono | ordering | Antitonicity in η | Probability magnitude |
| `poisson_exp_neg_le_one` | `RadiationBounds` | mono + zero | bound | FC Int bridge | `EQ-OPEN-RAD-01` closure |
| `poisson_weight_factor_mul_le` | `RadiationBounds` | mono + zero | bound | FC Int bridge | Empirical γ suppression |

Other LenrFormal theorems that do not import `RealShim` should list **no**
RealShim custom axioms (stdlib / `native_decide` trust remains separately
labelled).

## Optional mathlib target (parked)

[`formalization/lean_mathlib/`](../../formalization/lean_mathlib/) holds the
Review 02 `atten` / `pAny` / real `Probability` sketch as an **uncompiled**
example. It is **not** part of core `lake build` or required CI. Do not treat
landing the sketch as a RealShim→mathlib migration.

## Explicitly out of scope

- Full RealShim → mathlib `Real.exp` migration / building `lean_mathlib` in CI
- Claiming repaired positive real probabilities in the core-only pilot
- Closing any `EQ-OPEN-*` or flipping `lenr_proved`
- RH/theta scoring, Path B, marker bump, promote

## How to refresh this inventory

```bash
cd formalization/lean && lake build
python formalization/scripts/check_typed_proxies.py
# Then, for each public theorem ID, inspect:
#   #print axioms <Fully.Qualified.Name>
```

Keep this file, `AxiomManifest.lean`, `FORMAL_PROOF_STATUS.md`, and
`RealShim.lean` / `TypedProxies.lean` headers in sync on every release that
touches bridge axioms or the quarantine API.
