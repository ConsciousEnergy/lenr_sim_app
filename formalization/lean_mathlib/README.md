# Optional mathlib target (parked)

**Status:** parked / not armed for core CI.  
**Purpose:** Review 02 F01 optional independent real formalization (`atten` /
`pAny` / real `Probability`) **without** destabilizing the core-only
`formalization/lean` pilot.

## Hard locks

- Core CI (`formalization/lean` + `lake build`) stays **mathlib-free**.
- This directory is **not** built by `.github/workflows/test.yml`.
- Full RealShim → mathlib migration is **not** claimed by landing docs here.
- Does **not** flip `lenr_proved` or close any `EQ-OPEN-*`.

## Candidate (uncompiled sketch)

See [`Review02Atten.lean.example`](Review02Atten.lean.example) for the Review 02
§5.2 attenuation / `pAny` / typed `OrderingProxy` vs `Probability` sketch.
Import/API names must be checked against a pinned mathlib revision before any
`lakefile` is added. Compile only after Diadon arms this optional target.

## Relation to core quarantine

Core typed separation lives in:

- `formalization/lean/LenrFormal/TypedProxies.lean`
- `formalization/lean/LenrFormal/Gamow.lean` (`penetration : OrderingProxy`)
- `docs/FORMALIZATION/AXIOM_INVENTORY.md` (per-theorem manifest)

Those modules intentionally define **no** coercion from `OrderingProxy` /
Int `expZ` into `Probability`.
