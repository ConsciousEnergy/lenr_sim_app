# Review 03 p1-tsc-formation-yield-split: Q_tsc × η, old → new diff note

Review ID: **Review 03 p1-tsc-formation-yield-split** (Diadon TSC scope option B — this PR only; EQPET / Langevin / Paper benchmark panel are separate).
Markers stay `0.4.3-beta`. `lenr_proved` stays `false`. All five `EQ-OPEN-*` stay OPEN. No claim tier raised. RH/theta never scored.

## What this change does

1. Adds `unified_lenr_model/tsc_formation_yield.py`. Trapped-state rates are decomposed as **R = Q_tsc · η**:
   - **Q_tsc** (m⁻³ s⁻¹): unconstrained model assumption (Takahashi 2014: no formation-rate formula). Typed; **no default**.
   - **η**: named per-cluster yield (`legacy_wkb_rectangle` bookkeeping, or `unit_yield_paper_estimate` η = 1).
2. Two formation models on `trapped_state`:
   | Model | Behaviour |
   |---|---|
   | `legacy_n_sites_p_occ_inv_tau` (default; named legacy) | Keeps the RR-006 volumetric formula. Provenance reports implied `Q_tsc = n_sites · P_occ / τ`. |
   | `q_tsc_times_eta` | `R = Q_tsc · η`. Status `not_computable` until `q_tsc_m3_s` is supplied. |
3. Consistency calculator inverse gains optional `per_cluster_yield` (η): **Q_tsc,req = P/(ε·Q·η)** in s⁻¹. 4D/TSC uses 47.6 MeV per event. Outputs remain conditional requirements.
4. Author speculation ≈ 6×10¹⁹ TSC s⁻¹ mol⁻¹ Ni (2rev deck p.9) is **documentation only** in provenance / channels metadata. `is_default = false`, `is_preset = false`. Not used as volumetric Q_tsc.
5. Additive API fields: `formation_model`, `q_tsc_m3_s`, `yield_model` on `/simulate` and `/bubble-lattice`; `per_cluster_yield` on the consistency calculator. `contract_version` and `lenr-run-export-v1` unchanged.
6. Import-boundary test: `tsc_formation_yield` is not imported by `theory_scoring`, `decision_oracle` or `open_questions`.

## Old → new values

Method: tip-`dev` @ `0e761e2` vs this branch. Legacy default path is numerically unchanged.

| Output (Pd-D, 380 K, x = 0.9, defaults) | Old | New |
|---|---:|---:|
| `trapped_state` rate (m⁻³ s⁻¹) | 2.084053e12 | 2.084053e12 (legacy mode) |
| implied Q_tsc = n_sites·P_occ/τ (m⁻³ s⁻¹) | (hidden) | **3.057903e48** (reported) |
| Plan pre-P0-03 figure at same defaults | 6.65e46 | kept as `implied_legacy_q_tsc_pre_p0_03_m3_s` |
| `formation_model=q_tsc_times_eta`, no Q_tsc | n/a | rate 0.0, `rate_status=not_computable` |
| `q_tsc=1e20`, legacy η | n/a | R = 1e20 · η |
| Inverse 1 W, ε=1, η=1, channel `tsc_4d_2he4_47p6_mev` | event rate 1.311e11/s | same + `required_formation_rate_s` = 1.311e11/s |

## What this does **not** do

- No EQPET / GWF2 / HMEQPET benchmark.
- No Langevin reproduction.
- No Paper benchmark UI panel.
- No scoring, EQ-OPEN discharge, claim-tier raise, or `lenr_proved` flip.
- No marker bump / promote / Path B.
