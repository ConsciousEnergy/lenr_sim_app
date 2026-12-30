# Application datasets (v1)

Versioned JSON tables consumed by the LENR_SIM_APP loaders. Python modules
remain the runtime API; these files are the citable source of truth.

**Epistemic rule:** rows tagged `EMP` / `null` / `disputed` / `contested` are
literature anchors for campaigns and opt-in scoring. Extra model-output
simulations do not raise `claim_tier` or close `EQ-OPEN-*`.

| File | Rows | Loaded by |
|------|------|-----------|
| `literature_baselines.v1.json` | 19 | `app.data.baseline_experiments` |
| `literature_iccf27.v1.json` | 6 | `app.campaign.iccf27` (extension; does not replace the 19) |
| `literature_exploratory_moe.v1.json` | exploratory MoE | Celani companions (never discovery) |
| `literature_driven_beam_mh.v1.json` | 3 | F08 Nature 2025 / Nat Commun 2026 + no-drive typed null (R2-03 `not_measured`); external-drive ≠ ambient-heat |
| `driven_beam_mh_benchmark_provenance.v1.json` | 2 benches | F08 synthetic primary arrays + source hashes + held-out residuals (not digitized publisher tables) |
| `holdout_split.v1.json` | 19 assignments | Review 03 M12 frozen train/holdout split of `literature_baselines.v1` by lab (`app.data.holdout_split`); predeclared exclusions; chemical/thermal null residuals; fit rows never reused as validation; a holdout pass is not experimental proof |
| `literature_baselines.holdout_source.v1.json` | 19 frozen scoring inputs | Snapshot taken before field-provenance edits. Holdout residuals read this file. Live baseline ids must still match. New rows do not enter this split. |
| `citation_registry.v1.json` | citation keys | One registry keyed by citation key. A catalog-source-only or unresolved row is not a recovered bibliography. |
| `joint_observation_mvp.v1.json` | synthetic events | Review 02 F15 joint ledger MVP — shared event_id heat/He/radiation; missing≠0; H0/H1/H2; not empirical |
| `literature_acquisition.v1.json` | acquisition attempts | Fixed queue outcomes: `acquired`, `unavailable`, or `rejected`. Extracted values stay in this ledger. Catalog seed values are not rewritten. |
| `literature_prospective.v1.json` | prospective rows | Huang 2024, Fomitchev-Zamilov 2024 neutron row, and Guffey 2016 null. Not in the 26-row corpus and not in the frozen holdout. Detector rows stay detector-only. |
| `screening_measured.v1.json` | measured Ue observations | Accelerator Ue for hosts whose engine priors are estimates or theoretical. `screening_priors.v1.json` typicals are unchanged. |
| `screening_priors.v1.json` | 9 hosts | `unified_lenr_model.screening_data` |
| `parkhomov_curated.v1.json` | curated subset | `parkhomov_validation.py` |
| `open_question_register.v1.json` | Q1–Q5 | campaigns / docs / Lean IR |
| `testable_predictions.v1.json` | Predictions 1–10 | virtual-lab crosswalk |
| `experiment_coverage.v1.json` | coverage matrix rows | `GET /api/physics/experiment-coverage` / `/lab-experiments` |
| `reviewer_packs/` | export envelopes | `export_reviewer_pack` / `GET /api/docs/campaign-packs` |
| `reviewer_packs/*.v044/` | refreshed v0.4.4 packs | Seed `--hydrate-demo` / `--hydrate-high-prob`; frozen sibling packs stay read-only |

Optional cite-gated calorimetry MoE on EMP rows: `sigma_Q_W`,
`sigma_Q_statistical_W`, `sigma_Q_systematic_W`,
`sigma_Q_instrument_floor_W`, `sigma_Q_relative_fraction`,
`moe_provenance` (`literature_reported` |
`literature_reported_instrument_precision` |
`literature_reported_instrument_floor` | `model_assumption`),
`moe_citation_keys`, `moe_notes`. Refuse fabricated `literature_reported`
σ_Q; instrument-floor rows may omit `sigma_Q_W` until Pin-scaled. Analytics
`S_heat = Q/σ_Q` and `discovery_grade_eligible` never close `EQ-OPEN-*` or
set `lenr_proved` (see `app.physics_engine.calorimetry_significance`).

Curated literature rows carry `study_id`, `import_source`, and optional
`field_provenance` for each numeric field (`unit`, `citation_key`, `locator`,
`uncertainty_status`, `usable_for`). Catalog `defect_density` values 0.05 and
0.08 are unitless fractions and are not seeded into the m⁻³ column. Q and
`sigma_Q` pairing requires a boolean `true` and a `pairing_record` naming the
run or condition. Same-envelope inference is not used. Existing baseline SQL
rows change only when seed is run with `--force`. Hydration of
`q_campaign_demo.v044` and `high_prob_association_v1.v044` /
`iccf27_hydration.v044` does not rewrite existing baseline SQL rows.

Alembic `003` persists first-class SQL columns on `experiments`
(`literature_id`, `claim_tag`, `citation_key`, MoE fields, `s_heat`,
`discovery_grade_eligible`, `bayesian_summary`) plus optional
`analytics_snapshots.bayesian_summary`. Seed / ORM wiring mirrors MoE into
those columns without inventing σ_Q; Miles `instrument_precision` remains
non-discovery.

The full Parkhomov SQLite (~519k rows, ~161 MB) is **not** shipped.
