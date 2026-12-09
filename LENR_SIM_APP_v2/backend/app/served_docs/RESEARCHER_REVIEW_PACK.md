# Researcher review pack (v0.4.3-beta)

How to collect, inspect, **import**, and export **model-output** rows for other researchers.
Extra simulations do **not** prove LENR, close `EQ-OPEN-*`, or raise `claim_tier`.

## Model Q ≠ literature Q (heat-bridge honesty)

Unified `/simulate` heat/He are **model_output** only. Do **not** read them as
cite-gated literature calorimetry:

| Case | Honest reading |
|------|----------------|
| Pipeline path (HIP-01 bridge) | Non-zero watts may appear from theory-pipeline energy × Miles He/W — still **model Q**, not Miles/Kasagi literature Q |
| Legacy / unbridged volumetric path | `excess_heat_watts ≈ 0` on literature-positive Miles/Kasagi-class cells is an **algebraic / uncomputed null**, not a measured residual of zero and not literature Q |
| `letts_laser` | Gated off non-photonic regimes so off-protocol laser watts cannot dominate radiant / electrolytic / resistive rankings |

UI chips: `model Q ≠ literature Q`, `unified null ≠ literature residual`,
`letts off-protocol gated`. Honesty labels only — **no fake heat bridge**, no
invented σ_Q, `lenr_proved: false`, all five `EQ-OPEN-*` stay **OPEN**.

**Do not conflate surfaces**

| Surface | What it is | Where |
|---------|------------|-------|
| **Paper packets A–E** | Markdown checklists for the Unified Theory paper | `/docs/reviewer-packets` |
| **Campaign JSON packs** | `lenr-reviewer-pack-v1` model-output SQL hydrate/export | `LENR_SIM_APP_v2/datasets/reviewer_packs/` |
| **This page — Researcher review pack** | Operator seed / hydrate / export how-to | `/docs/researcher-review-pack` |

In-app: `/docs/reviewer-packets` also renders a **read-only** campaign pack manifest index
(`GET /api/docs/campaign-packs`) with honesty chips (`lenr_proved: false`, EQ-OPEN OPEN)
and **Zip** downloads for every committed pack (honesty modal first).

## How reviewers open the data (no SSH)

| Step | Surface |
|------|---------|
| 1. Pack index | In-app `/docs/reviewer-packets` → campaign pack table, or `GET /api/docs/campaign-packs` |
| 2. Zip download | UI **Zip** (honesty modal) → `GET /api/docs/campaign-packs/{pack_id}/download` |
| 3. UMLENR P1–P6 pack | Unified Theory **P1–P6 benchmark pack** or `GET /api/benchmark-packs/umlenr-p1-p6-v1/download` |
| 4. Honesty doc | `/docs/researcher-review-pack` (this page) |
| 5. Optional SQL hydrate | CLI below — local Analytics only; production writes stay token-gated |

**EMP vs `model_output`:** EMP / cite-gated rows carry literature MoE only when corpus-sourced
(`literature_reported` or exploratory instrument_precision / floor). Campaign cells are
`is_model_output: true`. Eligible / `discovery_grade_eligible` is analytics bookkeeping —
**not** EQ-OPEN closed and **not** `lenr_proved`. Never invent σ_Q.

## Clone ≠ 150 Analytics rows

`git pull` of the `0.4.3-beta` train ships **code** and literature JSON, not
the cloud agent's SQLite. App startup creates tables only.

| After | Analytics Total Records | What it is |
|-------|-------------------------|------------|
| Pull and start | 0 | Empty sqlite |
| `seed_database` | ~17 | Literature baselines (includes Miles 1993). Old DBs without `--force` stay at 16 |
| Seed + a couple of UI runs | ~18 | The usual “I synced but I am not on 150” state |
| Import `q_campaign_demo` or `--hydrate-demo` | ~150 | 17 Baseline + Campaign model-output rows (includes association_screen and testbed_review) |
| `--hydrate-high-prob` | baselines + Kasagi MoE + high-prob / ICCF / F08 MH packs | Cite-gated EMP + model-output open-review hydrate |
| Re-run campaign presets including testbed_review | ~150+ | Live physics; same honest N, slower |

Point `LENR_SQLITE_PATH` at the **same** file the API uses. A second sqlite
(`/tmp/lenr_reviewer.db`) will look like 16–18 forever.

Analytics Overview does **not** show a CLI hydrate warning. Seed-only vs campaign
N is in the caption. Use the commands below (from `LENR_SIM_APP_v2/backend`).

```bash
# Match the cloud/PR Analytics screenshot (from LENR_SIM_APP_v2/backend)
python -m app.scripts.seed_database --force --hydrate-demo
# High-prob EMP + ICCF + F08 driven-beam MH open-review packs (no fabricated σ_Q):
python -m app.scripts.seed_database --force --hydrate-high-prob
# equivalent demo import:
python -m app.scripts.import_reviewer_pack --in ../datasets/reviewer_packs/q_campaign_demo
```

Committed demo pack: `LENR_SIM_APP_v2/datasets/reviewer_packs/q_campaign_demo/`
(150 experiments, 132 `theory_runs`, including association_screen and testbed_review). Smoke fixture N=1 remains for tests (**fixture** — not an external-review pack).
Do **not** git-add `reviewer_packs/local/` (export scratch).
Do **not** write campaign or UI model outputs into `literature_baselines.v1.json`
(cited literature only). Persist those rows in the app DB / demo pack.

### Committed campaign packs (honesty-locked)

| Pack dir | Role | Approx N exp / theory |
|----------|------|------------------------|
| `smoke/` | test fixture | 1 / 1 |
| `q_campaign_demo/` | demo hydrate | 150 / 132 |
| `cavitation_collapse_campaign/` | campaign | 22 / 22 |
| `detector_weak_screen/` | campaign | 19 / 19 |
| `iccf27_hydration/` | campaign | 14 / 14 |
| `celani_exploratory_moe/` | campaign | 1 / 0 |
| `high_prob_association_v1/` | campaign (Kasagi/Miles/McKubre/Celani + association_screen) | 13 / 0 |
| `driven_beam_metal_hydride_v1/` | campaign (F08 Nature 2025 / Nat Commun 2026 + no-drive null) | 3 / 0 |

Every committed `manifest.json` keeps `lenr_proved: false` and all five `EQ-OPEN-*` **OPEN**.
Driven-beam relative enhancements must **not** inflate `MAX_ENHANCEMENT_FACTOR` (1e5).

## Commands (from `LENR_SIM_APP_v2/backend`)

```bash
python -m app.scripts.run_simulation_campaign --preset literature_grid
python -m app.scripts.run_simulation_campaign --preset all_claims
python -m app.scripts.run_simulation_campaign --preset question_theories
python -m app.scripts.run_simulation_campaign --preset association_screen
python -m app.scripts.run_simulation_campaign --preset testbed_review
python -m app.scripts.export_reviewer_pack --out ../datasets/reviewer_packs/local
python -m app.scripts.report_open_question_stress --out ../datasets/reviewer_packs/local
python -m app.scripts.import_reviewer_pack --in ../datasets/reviewer_packs/q_campaign_demo
```

Do **not** run `--preset full` or full `--preset diverse` in CI. Optional
`--uq-samples 512` applies Sobol only to the first two cells (API cap 512;
default UQ stays off). Optional `--live-scores` on the stress report samples
five-factor vs literature-likelihood; it does not close `EQ-OPEN-*`.

Honest N: literature_grid (~16–32 designed cells, one per `literature_id` plus
negative controls) + all_claims (~6 unified + one run per registered theory) +
question_theories (~20–45 isolated theory×literature cells) + association_screen
(~18 Miles/McKubre/ARPA-E T×loading cells) + testbed_review (~24–30 isolated
theories + 3 literature cells) + optional diverse
(~237). That is a few hundred persisted model rows, not the paper’s Monte Carlo
aspiration of \(10^4\)–\(10^6\).

Smoke fixture (in git): `LENR_SIM_APP_v2/datasets/reviewer_packs/smoke/`.
Demo hydrate pack (in git): `LENR_SIM_APP_v2/datasets/reviewer_packs/q_campaign_demo/`.

## What N means

| Surface | What it shows | What it is not |
|---------|---------------|----------------|
| Analytics Overview | SQL `experiments` counts, completion vs scientific-positive | LENR proof |
| Relevance Map SQL mean | Mean five-factor `final_score` over persisted `theory_runs`, with N and percentile CI | Experimental confirmation |
| History Model association % | Mean `final_score` on that experiment’s `pipeline_scores` | P(LENR) or proof |
| Live scores | Heuristic at stated conditions; opt-in `score_mode=five_factor_plus_literature` | Auto-promote of claim tiers |
| Reviewer pack JSONL | Export of SQL rows + `campaign_invariants` | Discharge of Q1–Q5 |
| Open-question stress | N by `EQ-OPEN-*` from `parameters_json`, still_missing copied from the register | Discharge of Q1–Q5 |

`scientificPositiveRate` ≠ LENR proof. Persist stores `parameter_sensitivity = 0.5`
unless you click **Run live scores**.

## Datasets

Versioned JSON under `LENR_SIM_APP_v2/datasets/` (Python modules are loaders):

- `literature_baselines.v1.json` — 18 cited seeds (includes Miles 1993 EMP + contested Parkhomov Cd SNM-14), stable UUID5 ids
- `screening_priors.v1.json` — material \(U_e\) ranges
- `parkhomov_curated.v1.json` — curated subset; full ~519k SQLite is not shipped
- `open_question_register.v1.json` — Q1–Q5 still `OPEN`
- `testable_predictions.v1.json` — PRED-01…07 with falsifiers

## Lean

`formalization/lean/LenrFormal/OpenQuestionBounds.lean` adds **would-close-if**
lemmas. `EQ-OPEN-*` stay `OPEN`. There is no `theorem lenr_occurs`.
See `docs/FORMALIZATION/FORMAL_PROOF_STATUS.md`.
