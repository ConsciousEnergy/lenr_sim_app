# Axiom inventory & paper crosswalk (RealShim / F01–F02)

**Date:** 2026-12-08 (America/Los_Angeles)  
**Scope:** Honesty-safe 0.4.3 track for independent review F01/F02.  
**Mode:** Docs + Lean honesty only — **no** full RealShim→mathlib migration (Diadon default; not armed).  
**Hard locks:** `lenr_proved = false`; all `EQ-OPEN-*` remain **OPEN**; RH/theta never into discovery scoring.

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

**Count lock (F02):** the pilot declares **exactly two** labelled custom axioms. Manuscript / served-doc language that said “one labelled bridge axiom” was incorrect and is corrected in the same honesty pass. Foundational Lean kernel / stdlib dependencies from `lake build` are separate from these two application axioms; publish both sets when quoting `#print axioms`.

## Paper / Lean crosswalk (F02)

| Surface | Prior claim | Correct claim |
|---------|-------------|---------------|
| Epistemic posture / Abstract / §6.1 / methods map | “one labelled bridge axiom `RealShim.expZ_strict_mono`” | **Two** labelled bridge axioms: `expZ_strict_mono` **and** `expZ_zero` |
| `FORMAL_PROOF_STATUS.md` axioms table | Already listed both | Keep both; link this inventory |
| `formalization/lean/README.md` | Already listed both | Keep both |

Canonical paper MD: [`docs/A_Unified_Theoretical_Framework_for_LENR.md`](../A_Unified_Theoretical_Framework_for_LENR.md)  
Pack twins: [`LENR_SIM_APP_v2/docs/v0.3.7-beta/paper/`](../../LENR_SIM_APP_v2/docs/v0.3.7-beta/paper/)  
Lean section map: [`formalization/lean/LenrFormal/PaperCrosswalk.lean`](../../formalization/lean/LenrFormal/PaperCrosswalk.lean)

## Negative theorem note (F01 / MATH-01)

Under the two axioms and `Int` codomain:

1. \(-1 < 0\) ⇒ `expZ (-1) < expZ 0` (`expZ_strict_mono`)
2. `expZ 0 = 1` ⇒ `expZ (-1) < 1`
3. Integrality ⇒ `expZ (-1) ≤ 0`
4. Therefore `¬ (0 < expZ (-1))`

Mechanized as:

- `LenrFormal.RealShim.expZ_neg_one_nonpos`
- `LenrFormal.RealShim.expZ_negative_argument_not_positive`

**Interpretation:** this is a modeling defect **if** `expZ` / `Gamow.penetration` are treated as positive probabilities. It is **not** a Lean kernel unsoundness claim. Ordering / antitonicity theorems remain valid *under the abstraction*; they do not certify physical probability magnitudes.

## Dependent theorems (custom-axiom consumers)

Reproduce with `cd formalization/lean && lake build` then `#print axioms <name>` in a Lean session. Expected custom axioms for the RealShim/Gamow/FC bridge family:

| Theorem / def | Module | Custom axioms expected | What it certifies | What it does **not** certify |
|---------------|--------|------------------------|-------------------|------------------------------|
| `expZ_mono` | `RealShim` | mono (+ refl cases) | Non-strict mono | Probability |
| `expZ_neg_le_one` | `RealShim` | mono + zero | Int upper bound ≤ 1 for \(S\ge 0\) | Real enclosure / positivity of \(e^{-S}\) |
| `expZ_neg_mul_le` | `RealShim` | mono + zero | Multiplicative Int transfer | Physical Poisson weight |
| `expZ_neg_one_nonpos` | `RealShim` | mono + zero | F01 nonpositivity at −1 | Mathlib repair |
| `expZ_negative_argument_not_positive` | `RealShim` | mono + zero | F01 ¬(0 < expZ(−1)) | Mathlib repair |
| `Gamow.penetration` | `Gamow` | (uses `expZ`) | Naming only | **Not** \(P\in[0,1]\); **not** log-domain |
| `penetration_strict_anti_mono` | `Gamow` | mono | Antitonicity in η | Probability magnitude |
| `poisson_exp_neg_le_one` | `RadiationBounds` | mono + zero | FC Int bridge | `EQ-OPEN-RAD-01` closure |
| `poisson_weight_factor_mul_le` | `RadiationBounds` | mono + zero | FC Int bridge | Empirical γ suppression |

Other LenrFormal theorems that do not import `RealShim` should list **no** RealShim custom axioms (stdlib / `native_decide` trust remains separately labelled).

## Gamow penetration proxy — log-domain / non-probability labels

[`Gamow.lean`](../../formalization/lean/LenrFormal/Gamow.lean) header and `penetration` docstring state:

- **Non-probability:** integer ordering proxy only
- **Non-log-domain:** physical engines should report log-domain magnitudes for extremely small positive Gamow/WKB values; Lean Int `penetration` is not that representation
- EQ-GAMOW-01 proves antitonicity only

## Explicitly out of scope (parked)

- Full RealShim → mathlib `Real.exp` migration / optional `formalization/lean_mathlib/` target
- Claiming repaired positive real probabilities in the core-only pilot
- Closing any `EQ-OPEN-*` or flipping `lenr_proved`
- RH/theta scoring, Path B, marker bump, promote

## How to refresh this inventory

```bash
cd formalization/lean && lake build
# Then, for each public theorem ID, inspect:
#   #print axioms <Fully.Qualified.Name>
```

Keep this file, the paper axiom-count sentences, `FORMAL_PROOF_STATUS.md`, and `RealShim.lean` header in sync on every release that touches bridge axioms.
