# Review 03 p1-tsc-langevin-base-reproduction: old → new diff note

Review ID: **Review 03 p1-tsc-langevin-base-reproduction** (Diadon TSC scope option B — this PR only; Paper benchmark UI, DDL2 end-state reproduction, and screened-WKB are separate).
Markers stay `0.4.3-beta`. `lenr_proved` stays `false`. All five `EQ-OPEN-*` stay undischarged. No claim tier raised.

## What this change does

1. Adds `backend/app/physics_engine/langevin_benchmark/`, a standalone pure-function port of the published deterministic base Langevin code. It is **not** registered in the 30-theory pipeline. The ARA P1 target `langevin_tsc_condensation_trajectory` is implemented here as a benchmark. `takahashi_tsc` provenance stays `started_scaffold` and the scored surrogate is unchanged.
2. The JCF14 listing was read from the public PDF viXra:1401.0202v1. It is not in the Project uploads. Execution follows BASIC line-number order: line 315 is overwritten by line 320; print line 920 sets `T(1)=TDT`. Velocity Verlet, the step schedule, `EK`, `Nf`/`Ne`, `fmrev = 4.77e4`, `R0 = 74 pm`, `V0 = 1 pm/fs`, and the conceptual 1 fm stop are the listing. The DIM 2000 cap is a PC-memory limit and is not a stop.
3. Always reports two force modes:
   - `listing_faithful`: printed `FJD` / `FKD` / `FDD`. Line 390 writes `FDD = -6.3e-3*(y+y^3)*exp(-y)` and line 400 adds `(FJ+FK)*FDD`. That term is not `dVs1/dR`.
   - `gradient_consistent`: analytic derivative of the listed `Vs1`.
4. Diadon decisions: both face rules side by side; reproduction tolerance ±5% on times and ±2% on lengths. Default comparison uses ACS 2008 Fig. 12 `BA = 0.846`. The listing comment recommends `0.91`. `TDT = 0.1 fs` makes listing line 325 equal the abstract finest step `0.001 as`. The 1.4 fs and 3.6 fs figures do not print `TDT`. `TDT` was not chosen to hit those times.
5. Gates: step-halving, `solve_ivp` DOP853 from the listing first-row state with printed-clock time `event + TDT`, a sensitivity table over BA / R0 / V0 / face rule (plus TDT rows), and an explicit mass convention. `ED = V^2/(2*fmrev)` uses the full deuteron or proton mass. Deterministic only.
6. Every output is tagged `paper_model_estimate` and `not_a_measurement`. Mismatches are recorded with `tuned_to_paper = false`.

## Old → new values

This module is new. No existing scored rate, golden simulation output, or API contract changes. Default inputs: `BA = 0.846`, `TDT = 0.1 fs`, `V0 = 1 pm/fs`, `R0 = 74 pm`.

| Quantity | Paper | listing_faithful | gradient_consistent |
|---|---|---|---|
| Old face Vs1(2,2), Nf=6, 74 pm → 20 fm | JCF14 1.4 fs; ACS 2008 Fig. 12 1.4007 fs | 1.450 fs (inside ±5%) | 1.745 fs (recorded miss) |
| New face Vs1(1,1), Nf=4, 74 pm → 20 fm | JCF14 3.6 fs; ACS 2008 Fig. 13 3.02095 fs | 2.809 fs (recorded miss) | 3.154 fs (recorded miss) |
| Muonic dd late midpoint | JCF14 0.79 pm | 0.700 pm (recorded miss; geometry is a labelled 2D+ assumption, k=0, Ne=1, Nf=1) | 49.16 pm; does not condense in the 12 fs window |
| D3+ late midpoint, R0=138 pm | JCF14 ca. 85 pm; ACS 2009 80 pm | 79.5 pm (recorded miss vs 85) | 90.7 pm (recorded miss vs 85) |
| z=1.41 first 10 printed rows, shared force only | 3 significant figures | lengths inside ±2%; worst relative error 0.317% on `Vs` at 0.48 fs, from print rounding. Not a DDL2 reproduction. | Balance row 1 is 2.15 vs printed 30.6 (about 93% off) |
| Listed / analytic DVS, Vs1(1,1) at 74 pm | plan: about 10× too small | 0.101 | — |
| Step-halving, old face, 20 fm | gate ±5% | relative change 3.4% | relative change 2.8% |
| DOP853 printed clock vs Verlet, old face, 20 fm | gate ±5% | 1.448 vs 1.450 fs | within 5% |

A collapse run can jump from about 2.3 fm through zero in one scheduled step. That status is `jumped_through_floor`. The 20 fm crossing is still recorded. The array cap is not applied; the muonic window uses more than 2000 steps.

## What this does **not** do

- No Paper benchmark UI panel.
- No DDL2 end-state reproduction. FDDL2, the 5.64 fm cap, the 2.4 fm floor, and the velocity clamp are not applied. The first 10 z=1.41 rows are a shared-force fixture only. `ms = min(138/R, 1000)` and the DDL2 `Vs1` formula without the JCF14 constant term are used only for that fixture, from the uploaded DDL2 listing.
- No screened-WKB comparison.
- No stochastic `f(t)` sampling.
- No scoring, EQ-OPEN discharge, claim-tier raise, or `lenr_proved` flip.
- No marker bump, promote, Path B, or API contract change.
- The independent cross-check file `internal/science/langevin-independent-port.md` was not present when this note was written. The report records that absence. Disagreements are recorded if the file appears before the PR is opened; paper times are not retuned to match either port.
