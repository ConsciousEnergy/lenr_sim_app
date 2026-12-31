# Avenue ranking (Phase B) — lab informativeness over campaign packs

**Status:** Science-train module on `dev`. Does **not** prove LENR, does **not**
close any `EQ-OPEN-*`, and never sets `lenr_proved: true`.

## Purpose

Rank which **physical-experiment avenues** look most informative next, given:

1. Campaign / reviewer-pack model outputs (`smoke`, `q_campaign_demo`, and any
   future `cavitation_collapse_campaign` pack from Phase A).
2. Existing **reaction-rate UQ** reweighted against a model-scenario band
   ([`reaction_rate_uq.py`](../../backend/app/physics_engine/unified_lenr_model/reaction_rate_uq.py)).
   The `experimental_band` argument receives a band built from the pack cell's
   own model rate (one decade either side) or a labelled default band. It is
   not a measurement, and the reweighted interval is a scenario interval, not
   a laboratory posterior. Each `rate_uq` row carries `band_kind`,
   `band_source`, and `band_is_measurement: false`.
3. **Collapse UQ** scenario percentile intervals (p05–p95 of the propagated
   model draws; [`collapse_uq.py`](../../backend/app/physics_engine/collapse_uq.py)).
4. **Decision-oracle** priors and the fixed `next_measurement` list
   ([`decision_oracle.py`](../../backend/app/physics_engine/decision_oracle.py)).
   The Miles-band oracle inputs used for hypothesis separation are fixed
   scenario values with simulated lineage, so `occurrence_anchored` stays
   `false` on this path.

This is a **decision aid for lab design**, not a posterior over “LENR is true.”

### Cross-links (Analytics / §5B / runway)

| Surface | Role |
|---------|------|
| [`EQ_OPEN_CLOSURE_RUNWAY.md`](./EQ_OPEN_CLOSURE_RUNWAY.md) | Draft discharge criteria for each stressed OPEN row (still OPEN) |
| `/analytics` Overview §5B panel | Avenue ↔ EQ-OPEN linkage chips + unmet ≥5σ missing-requirements list |
| Theory Paper §5B | Same linkage + `five_sigma_role` tags per avenue |
| `discovery_grade_gap.py` | Cite-gated σ_Q gap bookkeeping for `calorimetry_sigma_q` / YIELD heat language |
| `sigma_distance.py` | Quantitative shortfall to ≥5σ + corpus MoE/pairing coverage counts (analytics only) |
| Lean `EQ-HEAT-SIG-*` / `EQ-BBL-HEAT-NC-01` | Analytics bar lock + collapse UQ ≠ cite-gated discovery MoE (non-closure) |

Informativeness scores are **not** ≥5σ discovery claims. The `calorimetry_sigma_q` avenue is the primary heat-MoE stress path; clearing BDS-302 analytics gates still does not flip `lenr_proved` or close EQ-OPEN-*. See [`EQ_OPEN_CLOSURE_RUNWAY.md`](./EQ_OPEN_CLOSURE_RUNWAY.md) § “Quantitative distance to ≥5σ” for distance_status vocabulary (`undefined` / `below_bar` / `at_or_above_bar_gates_blocked` / `at_or_above_bar_gates_clear`).

**Next lab / MoE targets (BDS-346 / BDS-348):** served UI `NEXT_LAB_MOE_TARGETS` maps each primary avenue to a concrete `blocked_awaiting_lab` ask (governed heat+He cite-gated MoE; broader calorimetry beyond Kasagi 2/25; efficiency-corrected 23.8 MeV γ UL; measured p₄/collective caps; Tennfors-domain EC path ≥0.782 MeV). BDS-348 densifies each row with `lab_acceptance` / `still_does_not_discharge` / `corpus_gap_now` / planned `daq_observables`. Decision aids only — Lean `discovery_grade_analytics_does_not_close_any_eq_open` and `lab_ask_proxies_do_not_discharge_eq_open` keep all five EQ-OPEN open even under cleared analytics or all five asks notionally met.

## v0.4.4 finalization note (oracle and saturation scoring)

- `decision_oracle.occurrence_anchored` requires heat and ⁴He with independent
  measured `observation_lineage`. Model heat with ⁴He derived from it, or
  values without lineage, no longer anchor occurrence.
- `oracle_b` is the exploratory scenario score under the default or user
  priors. `ANCHORED_PRIORS` appear only in the separate `empirical_update`
  block, which stays `evaluated: false` until independent lineage, a shared
  calibration record, and a prior frozen before viewing the data are recorded.
- An uncertainty (`sigma_Q_W`) alone is not an observation. The heat SNR keeps
  its sign.
- Zero-sum priors are rejected; a zero prior keeps zero posterior weight, so
  `phonon_cascade` stays at zero on unanchored runs.
- `success_odds_margins.discrimination_score` no longer reads enhancement, so
  the 10⁵ display ceiling cannot change it. The enhancement residual is
  reported with `is_diagnostic_only: true`.
- The 0.85 loading threshold is scoped to Pd–D.

## Honesty contract

| Field | Value |
|-------|--------|
| `schema` | `lenr-avenue-ranking-v1` |
| `kind` | `scenario_table_not_posterior` |
| `lenr_proved` | always `false` |
| `open_status[*]` | always `OPEN` for `EQ-OPEN-MEV/RAD/RATE/EC/YIELD-01` |
| `forbidden` | includes `LENR_PROVED`, `LENR_DISPROVED_AS_THEOREM` |

Contract tests:
[`test_avenue_ranking_contract.py`](../../backend/tests/test_integration/test_avenue_ranking_contract.py).

## Module map

| Path | Role |
|------|------|
| [`avenue_catalog.py`](../../backend/app/campaign/avenue_catalog.py) | Avenue → OPEN-id / ledger stress map |
| [`avenue_pack_io.py`](../../backend/app/campaign/avenue_pack_io.py) | Soft pack discovery + JSONL load |
| [`avenue_ranking.py`](../../backend/app/campaign/avenue_ranking.py) | Score table + honesty guard |

## Seed packs

```python
from app.campaign.avenue_ranking import rank_avenues

table = rank_avenues()  # prefers cavitation_collapse_campaign; else q_campaign_demo
```

- **Preferred:** `datasets/reviewer_packs/cavitation_collapse_campaign/` (Phase A / PR #299)
  when present — including pack-embedded `collapse_uq` percentiles.
- **Fallback:** `q_campaign_demo` (then `smoke` if nothing else is on disk).
- Presence of the cavitation pack also soft-boosts the `cavitation_collapse_uq`
  avenue score. Honesty fields are unchanged either way.

## Scoring (toy, labelled)

Informativeness blends (weights fixed in code as Approximate coeffs —
`INFORM_W_ORACLE_RANK=0.35`, `INFORM_W_COVERAGE=0.25`, `INFORM_W_UQ_SHRINK=0.20`,
`INFORM_W_SEPARATION=0.15`, `INFORM_W_COLLAPSE=0.05`; optional
`CAVITATION_PACK_BOOST=0.15`):

1. Inverse `decision_oracle.next_measurement` rank (Miles heat–He first).
2. Pack coverage: fraction of cells tagging the avenue’s `EQ-OPEN-*` ids.
3. Rate-UQ **log-width shrink** when the model-scenario band is applied
   (cell `fusion_rate` / observables, else a labelled default band).
4. Oracle log10 hypothesis separation under Miles-band vs null scenario inputs.
5. Collapse-UQ scenario peak-temperature interval width (cavitation avenue).
6. Soft boost when the Phase A cavitation pack is among ranked pack sources
   (Slice C A-C4 — **not** a laboratory ranking proof).

Outputs remain `claim_tier: speculative_exploratory` at the table level.

## Avenue → OPEN / ledger stress (still OPEN)

| Avenue id | Stresses |
|-----------|----------|
| `miles_heat_helium_q` | `EQ-OPEN-MEV-01`, `EQ-OPEN-YIELD-01`, WH-ENP-01 |
| `gamma_ul_23p8` | `EQ-OPEN-RAD-01` |
| `calorimetry_sigma_q` | `EQ-OPEN-YIELD-01` |
| `p4_occupation` | `EQ-OPEN-MEV-01`, `EQ-OPEN-RATE-01` |
| `rate_budget_loading` | `EQ-OPEN-RATE-01` |
| `electron_capture_threshold` | `EQ-OPEN-EC-01` |
| `cavitation_collapse_uq` | `EQ-OPEN-RATE-01`, `EQ-OPEN-MEV-01`, `ENG-BUBBLE-FUSION-01`, `EQ-BBL-LIM-01` |

## Detector / weak screen pack → Q4 / RAD / RATE (Slice B note)

Reviewer pack
[`datasets/reviewer_packs/detector_weak_screen/`](../../datasets/reviewer_packs/detector_weak_screen/)
(`preset=detector_weak_screen`) is a **lab-design coverage seed**, not a
posterior:

| Pack cell family | Stresses (still OPEN) | Honesty |
|------------------|-----------------------|---------|
| Detector UL / Cd-ratio (SPAWAR, Taleyarkhan, Parkhomov Cd-wrapped SNM-14) | `EQ-OPEN-RAD-01`, and Parkhomov also `EQ-OPEN-RATE-01` | Contested / EMP anchors; Cd-wrap ≠ neutron proof |
| Weak EC-threshold (SAFIRE × Widom–Larsen) | `EQ-OPEN-EC-01` (Q4) | Contested SPEC path; deficit / bound companions stay OPEN |
| Moderator-null (ARPA-E) | `EQ-OPEN-RAD-01`, `EQ-OPEN-YIELD-01` | Negative-control style cell |

Re-ranking with `rank_avenues(pack_ids=["detector_weak_screen"])` may change
informativeness **ordering** among avenues that already stress these OPEN ids
(e.g. `gamma_ul_23p8`, `electron_capture_threshold`, `rate_budget_loading`).
That delta is a **design aid only** — it does **not** flip any `EQ-OPEN-*`
status, raise claim tiers, or set `lenr_proved`. Parkhomov detector-gas ν/ν̄
SPEC curated rows (`neutrino: anti-nu`, `feeds_production_rate: false`) never
enter production magnitudes or discharge Q4.

### Slice C — pack-growth informativeness delta (design aid)

Comparing `rank_avenues(pack_ids=["smoke"])` vs
`rank_avenues(pack_ids=["smoke", "detector_weak_screen"])` records a finite
per-avenue informativeness **delta**. Gate treats that delta as a **lab-design
coverage signal** only (Slice C A-C4 / A-C6 / A-C7):

| Lock | Value |
|------|--------|
| `kind` | `scenario_table_not_posterior` |
| `lenr_proved` | `false` |
| `open_status[*]` | stay `OPEN` |
| Cavitation boost | **off** unless `cavitation_collapse_campaign` is in `pack_sources` |
| SQL association | `mean_final_score` remains Approximate (`is_empirical_confidence=false`) |

Contract tests:
[`test_pack_growth_rerank_delta_is_design_aid_only`](../../backend/tests/test_integration/test_weight_surface_honesty.py),
[`test_dual_pack_rank_keeps_open_after_detector_weak_growth`](../../backend/tests/test_integration/test_avenue_ranking_contract.py).

## Phase A plug-in

Drop a reviewer pack at
`LENR_SIM_APP_v2/datasets/reviewer_packs/cavitation_collapse_campaign/`
(`manifest.json` + `experiments.jsonl`). Ranking discovers it automatically;
no API or schema break required.

## Non-goals

- Closing `EQ-OPEN-*` or flipping `lenr_proved`
- Claiming a laboratory Bayesian posterior from simulation packs alone
- Theory Paper frontend / Swarm ops changes
