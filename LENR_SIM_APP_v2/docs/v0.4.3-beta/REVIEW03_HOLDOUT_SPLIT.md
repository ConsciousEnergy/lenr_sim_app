# Review 03 M12 — frozen train/holdout split

**Package:** `p2-m12-holdout-datasets` (builds on #587 independent-validation gate and #591 F08 held-out residuals)
**Train:** tip-`dev`, markers stay `0.4.3-beta`
**Files:** [`datasets/holdout_split.v1.json`](../../datasets/holdout_split.v1.json), `backend/app/data/holdout_split.py`, `backend/tests/test_physics/test_holdout_split.py`

## What is frozen

- **Source:** the 19 rows of `literature_baselines.v1.json`. Every row is assigned exactly once; adding a baseline row fails the coverage check until the split is re-frozen in a reviewed PR.
- **Split unit = lab.** Each row carries `lab_id` (author group from the source citation) and `experiment_id`. No lab and no experiment may appear in both train and holdout, so correlated publications from one group (SRI ×2, Iwamura ×2, SPAWAR ×2) stay together.
- **Partition rule (predeclared):** holdout when `int(sha256("lenr-holdout-split-v1:" + lab_id)[:8], 16) / 2^32 < 0.35`, else train. The rule was fixed before any residual was computed and is never re-salted to change an outcome.
- **Predeclared exclusions:** theory/model rows (`experiment_type = quantum_tunneling`), the CR-39 cavitation detector control (`detector_honesty`), and any externally driven regime (F08).
- **Hash:** `assignments_sha256` covers the rule, exclusions, null model, acceptance and every assignment. Editing any of them without updating the hash fails `verify_assignment_hash`.

## Fitting data never reused as validation

- `assert_fit_rows_allowed` refuses any holdout or excluded row in a fit.
- `assert_no_fit_validation_reuse` refuses a validation set that shares a row **or a lab** with the fitting set.
- `holdout_null_residual_report(fit_ids=…)` runs both guards before it scores anything.

## Null residuals

Null model `chemical_thermal_null_v1`: expected excess power is zero once chemical, thermal and instrument baselines are accounted for. Residual `z = (Q_obs − 0) / σ_Q`. Rows without measured Q (`not_measured`), with seed-scale Q (`seed_scale_q_not_a_measurement`) or without a cited σ_Q (`missing_sigma_q`) get a typed status and no number. `|z| ≥ 3` is an exploratory null departure (the Oracle B bar), not discovery grade. Fewer than 3 computable holdout rows gives `insufficient_holdout_data`.

**Current result:** the frozen holdout (Fleischmann–Pons 1989, SPAWAR ×2, Taleyarkhan 2002, Berlinguette 2019) has **0** computable residuals, so the verdict is `insufficient_holdout_data`. That is the honest state of the corpus, not a gap to fill with invented σ_Q.

Analytics Evidence and `GET /api/analytics/holdout-status-board` show all 19 baseline rows with frozen partition (`train` / `holdout` / `excluded`), typed residual status, and this verdict. `insufficient_holdout_data` is not a null result about nature and not a positive LENR result.

## Honesty locks

- A holdout pass (or departure) is a model check on a frozen split. It is **not experimental proof**.
- `lenr_proved` stays **false**; all `EQ-OPEN-*` stay **OPEN**; no `claim_tier` change.
- Independent laboratory reproduction (`EQ-REP-01`) remains a human gate (see [`REVIEW02_INDEPENDENT_VALIDATION.md`](REVIEW02_INDEPENDENT_VALIDATION.md)).

## Limitations

- `lab_id` is the author group named in the source citation; institutional affiliations are not independently verified.
- The corpus is small (16 included rows over 13 labs) and mostly seed-scale; the split guards leakage but cannot create statistical power.
- The F08 driven-beam benchmark keeps its own point-level `held_out` split inside one synthetic fixture (#591); it is not part of this lab-level split.
