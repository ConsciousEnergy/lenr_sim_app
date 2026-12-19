# Review 03 p2-tsc-paper-benchmark-panel: old → new diff note

Review ID: **Review 03 p2-tsc-paper-benchmark-panel** (Diadon TSC scope option B; Langevin land policy = recorded misses, not retuned).
Markers stay `0.4.3-beta`. `lenr_proved` stays `false`. All five `EQ-OPEN-*` stay OPEN. No claim tier raised. DDL2 stays parked. No metallic liquid-phase viz.

## What this change does

1. Adds `physics_engine/tsc_paper_benchmark_panel.py` and `/api/physics/takahashi-tsc-paper-benchmark` (GET payload, POST formation, POST required-rate). The panel is not in the 30-theory registry and is not imported by scoring, the decision oracle, open-question discharge, or the theory pipeline.
2. Interactive SPA route `/paper-benchmark-tsc` shows 2-D `Rdd(t)` and `ED(t)` plots for both face rules, using the M10 Recharts fallback pattern (no WebGL). Force mode `listing_faithful` is labelled `as published; see corrected mode`.
3. `Q_tsc` has no default. Formation stays `not_computable` until a volumetric value and η are supplied. The required-rate calculator uses the landed inverse `Q_tsc,req = P/(ε·Q·η)` on channel `tsc_4d_2he4_47p6_mev`. ε and η have no defaults.
4. Recorded Langevin misses stay labelled `recorded miss — not a successful reproduction`. Listing-faithful new-face time 2.809 fs, muonic midpoint 0.700 pm, and D3+ midpoint 79.5 pm miss Diadon ±5% / ±2%. Nothing is retuned.
5. Public `models/takahashi_tsc.html` and the static-page generator describe the panel, the chips, and the recorded misses.

## Old → new values

No scored rate, golden simulation output, or locked `contract_version` / `lenr-run-export-v1` field changes. The new API is additive.

| Quantity | Before | After |
|---|---|---|
| Paper benchmark UI | absent | `/paper-benchmark-tsc` |
| Default Q_tsc | none on the formation split | still none on the panel |
| Listing-faithful new face / muonic / D3+ | recorded in the Langevin module | shown as recorded misses on the panel |
| Public takahashi_tsc.html | surrogate model page only | adds the paper-benchmark section |

## What this does **not** do

- No Langevin retune.
- No DDL2 reproduction.
- No scoring, EQ-OPEN discharge, claim-tier raise, or `lenr_proved` flip.
- No marker bump, promote, Path B, or deploy.
