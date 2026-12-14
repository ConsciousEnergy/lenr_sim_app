# Review 03 P1-07: auditable reaction-rate uncertainty, old → new diff note

Review ID: **Review 03 P1-07** (plan todo `p1-r3-07-uq-audit`), extending #590. Base: `dev@375588f` (#618).
Markers stay `0.4.3-beta`. `lenr_proved` stays `false`. All five `EQ-OPEN-*` stay OPEN. No claim tier changes. No golden or fixture was edited.
The P0-01 evaluator and the P1-06 Maxwellian ⟨σv⟩ are unchanged; every draw still goes through `evaluate_rate`.
The default UQ display is unchanged: two-body still reports "Uncertainty not run" (`ROUTE_DEFAULT_SCENARIO` untouched), and trapped-state / three-body defaults are not switched (`decide-uq-default-and-epsilon` stays open).

## What Review 03 found (on `reaction_rate_uq.py`)

1. "Keep zeros": a draw whose rate was not computed (placeholder 0.0) was kept, and with no finite draw the summary became `rates = [0.0]`. A hydrogen case returned `status: "computed"` with a 0.0 … 0.0 interval.
2. The likelihood used `np.clip(rates, 1e-300)` and `sqrt(lo·hi)` in linear space, then fell back to uniform weights whenever every weight underflowed. Both a band far from the draws and a band below 1e-154 (where `lo·hi` underflows) silently returned the prior as if no band had been given.
3. There was no count of attempted, valid or excluded draws, no effective sample size, and no prior-only interval beside the weighted one.
4. The "sensitivity" scores were normalized |Pearson r| of unit inputs with log10 rate, displayed as "Dominant uncertainty drivers". They are not Sobol indices.

## What this change does

Modules: `reaction_rate_uq.py` (result, propagation, opt-in audits), `uq_sampling.py` (Sobol design, per-draw evaluation, summaries; `sample_rate_scenario` and `ScenarioDraws` stay importable from `reaction_rate_uq`), `uq_audit.py` (counts, likelihood, quantiles, correlation, components), `sobol_indices.py`.

### Draw accounting (`unified_lenr_model/uq_audit.py`)

Each draw is classified from the evaluator's own result:

| Class | Rule |
|---|---|
| valid | `rate_status == "computed"`, `rate_value_status` ∈ {`finite`, `underflow`, `exact_zero`}, finite rate |
| excluded | anything else; the reason is the rate status (e.g. `unsupported_channel`), the value status (`invalid` / `missing`), or `non_finite_rate` |
| out of domain | a valid draw whose ⟨σv⟩ reports `s_factor_extrapolated` or `quadrature.window_at_grid_edge`. Kept in the interval and counted. `null` (not 0) for models with no per-draw domain check (trapped state, three body) |

`counts` = {`attempted`, `valid`, `excluded`, `out_of_domain`, `excluded_reasons`, `out_of_domain_reasons`, `value_statuses`, `domain_checks`, `out_of_domain_policy`}. Quantiles use valid draws only; `n_samples` is the valid count.

**No valid draw → `status: "unavailable"`, `reason: "no_valid_draws"`, `interval_kind: "unavailable"`** and no `credible_interval`, `median`, `mean` or `sensitivity` keys. `rate_block` passes this through as an unavailable uncertainty with its counts; the UI says "Uncertainty unavailable: no draw produced a valid rate".

### Likelihood in log space

\[ z_i = \frac{\log_{10} R_i - \tfrac12(\log_{10} lo + \log_{10} hi)}{\sigma},\quad \sigma = \max\!\left(\tfrac12\log_{10}(hi/lo),\ 0.1\right)\ \text{dex} \]
\[ \ln L_i = -\tfrac12 z_i^2,\quad w_i = \exp\!\left(\ln L_i - \operatorname{logsumexp}(\ln L)\right),\quad \mathrm{ESS} = 1/\textstyle\sum_i w_i^2 \]

- Same Gaussian-in-log10 form, centre and σ as before; only the arithmetic moved to log space. log10 R comes from the evaluator (finite for underflowed rates), not from a 1e-300 clip. An exact zero has ln L = −∞.
- `likelihood` = {`status` (`not_supplied` / `applied` / `invalid_band`), `form`, `band`, `centre_log10`, `sigma_log10`, `sigma_floor_log10`, `units`, `normalization`, `effective_sample_size`, `effective_sample_fraction`, `ess_below_min` (ESS < 10), `min_abs_z`, `max_log_likelihood`, `incompatible_data`, `incompatible_reason`, `weighted_credible_interval`, `weighted_log10_credible_interval`}.
- **Incompatible data**: no draw within 3σ of the band centre (or no draw with a positive rate). The headline interval is then the prior-only one (`interval_kind: "predictive"`), and the weighted quantiles stay inspectable under `likelihood`. The 3σ and ESS-10 thresholds are labelled audit assumptions, not statistical standards.
- An invalid band (non-finite, ≤ 0, or hi < lo) is reported as `invalid_band` with a reason; previously it was ignored silently (and hi < lo was accepted).

### Prior-only beside weighted

`prior_credible_interval` and `prior_log10_credible_interval` are always present. Without a band they equal `credible_interval` / `log10_credible_interval`.

### Correlation scores renamed

`log_rate_correlation` = {`method: "abs_pearson_unit_input_vs_log10_rate_normalized"`, `not_sobol_indices: true`, `scores`, `n_draws_used`, `n_exact_zero_excluded`, `note`}. It now uses the evaluator's log10 rate (exact zeros excluded) instead of `log10(clip(rate, 1e-300))`. `sensitivity` stays in the payload and on `UQResult` as a deprecated alias of `scores`, with `sensitivity_is` saying so. The UI label "Dominant uncertainty drivers" becomes "Inputs most correlated with log₁₀ rate (not Sobol indices)".

### Optional replicated Sobol indices (`unified_lenr_model/sobol_indices.py`)

Opt-in: `propagate_rate_uncertainty(..., sobol_replicates=R, sobol_base_samples=N)`; default `{"status": "not_run"}`. Each replicate draws a scrambled Sobol design [A | B] (2d dims, 2^m points, scramble seed `seed + r`):

\[ S_i = \frac{\overline{f(B)\,(f(AB_i) - f(A))}}{V}\ \text{(Saltelli 2010)},\qquad S_{T,i} = \frac{\overline{(f(A) - f(AB_i))^2}}{2V}\ \text{(Jansen 1999)} \]

with f = log10 rate and V = Var([f(A), f(B)]). Reports mean, std, min and max across replicates; `unavailable` on a non-finite output (an exact zero or excluded draw) or zero variance. Cost is R·N·(d + 2) evaluations. Indices are with respect to the prior measure (log-uniform priors give log10-uniform inputs).

### Convergence across scrambled sequences

Opt-in: `convergence_replicates=R` re-runs the propagation with scramble seeds `seed + 1 … seed + R` and reports per-seed log10 p05 / p50 / p95, their spread (dex) for the prior and (when posterior) weighted layers, and `converged` (all spreads ≤ 0.1 dex, an audit assumption). Default `{"status": "not_run"}`.

### Four uncertainty components, never pooled

`uncertainty_components` = {`parameter` (propagated priors, varied / held), `measurement` (band enters only through the likelihood), `discretization` (`sampling` = the convergence report; `quadrature` = largest per-draw ⟨σv⟩ step-halving delta, two-body only), `model_structure` (`not_quantified`; model ID and the scenario's extrapolation flags)}.

### Audit block

`audit` = {`seed`, `sequence: "scipy.stats.qmc.Sobol(scramble=True)"`, `n_requested`, `n_drawn_power_of_two`, `balanced`, `priors` (pointer to `scenario.priors`, which carries distribution, support, units and source), `likelihood_form`, `units` (`reactions_per_m3_per_s`, `log10(reactions m^-3 s^-1)`)}.

## Old → new values (380 K, D/Pd 0.9, 256 draws, seed 12345; old = `375588f`)

| Case | Old | New |
|---|---|---|
| Any scenario, no band | quantiles as below | **byte-identical** quantiles and log10 quantiles (all three modes) |
| Hydrogen reactant, two-body shift scan, 64 draws | `computed`, interval 0.0 … 0.0, log10 all None | `unavailable` / `no_valid_draws`; counts 64 attempted, 0 valid, 64 excluded (`unsupported_channel`) |
| Two-body band scan (f 1e3–1e5), band 1e-211–1e-210 | `predictive` (sqrt(lo·hi) underflowed to 0 → all weights 0 → uniform), log10 p50 −210.959 | `posterior_credible`, log10 p50 −210.587, ESS 178.6 of 256 |
| Two-body band scan, band 1e10–1e12 | `predictive`, silently (weights underflowed) | `predictive` with `incompatible_data: true`, min abs z = 221, ESS 1.22; weighted log10 p50 −209.96 kept under `likelihood` |
| Trapped-state default scan, band 1e10–1e12 | `posterior_credible`, p05 / p50 / p95 = 1.1754e9 / 8.2946e10 / 2.5513e12 | identical to ≤ 2e-16 relative; now reports ESS 10.64 of 256 (4.2%) |
| Two-body band scan counts | — | 256 valid, 256 out of domain (`s_factor_below_declared_range`: constant S0 below the 0.5 keV fit window at 380 K) |
| Two-body shift scan counts | — | 256 valid, 3 out of domain (U_e near 250 eV) |
| Three-body counts | — | 256 valid (233 finite, 23 underflow); out of domain `null` (no per-draw check) |
| Three-body correlation scores (compression, conversion, proton fraction, m*/m_e) | 0.072 / 0.045 / 0.007 / 0.875 (underflowed draws clipped at log10 −300) | 0.044 / 0.008 / 0.008 / 0.941 (actual log10, down to ≈ −1.04e7) |
| Trapped-state and two-body correlation scores | — | unchanged (no clipped draws); T300 trapped-state differs in the last float digit (≤ 1e-17) because log10 now comes from the evaluator |

Seeded snapshot (`docs/v0.4.4-beta/baseline-2026-12-12/seeded_uq_snapshot.py`, all 12 cases): `credible_interval`, `log10_credible_interval`, `median`, `mean`, `interval_kind`, `n_samples` and `model_id` are identical. The payload gains the additive keys above; the three-body `sensitivity` values change as in the table (seed 7 at 380 K: 0.044 / 0.029 / 0.003 / 0.925 → 0.011 / 0.027 / 0.004 / 0.958).

### Sobol checks

| Model | Analytic | Estimated (mean ± std over replicates) |
|---|---|---|
| Ishigami (a = 7, b = 0.1), 8 × 4096 | S = 0.3139 / 0.4424 / 0; S_T = 0.5576 / 0.4424 / 0.2437 | S = 0.3127 ± 0.0025 / 0.4425 ± 0.0004 / −0.0011 ± 0.0021; S_T = 0.5576 ± 0.0008 / 0.4424 ± 0.0004 / 0.2436 ± 0.0005 |
| Trapped state, vary τ (2 decades) and P (6 decades), 4 × 256 | log10 R = c − log10 τ + log10 P, so S = S_T = 4/40 = 0.1 and 36/40 = 0.9 | S_τ 0.0992 ± 0.0014, S_T,τ 0.0999; S_P 0.9004 ± 0.0019, S_T,P 0.9005 |

Convergence, trapped-state default, 64 draws, 3 extra scrambles: prior log10 spread p05 / p50 / p95 = 0.14 / 0.23 / 0.32 dex → `converged: false`, which is what the audit is for.

Cost: the 4 × 256 trapped-state Sobol run plus 3 convergence replicates took 0.26 s; a two-body draw costs ≈ 0.2 ms (P1-06), so a 4 × 256 × 3 two-body Sobol run is ≈ 0.6 s.

## Acceptance → tests

| Acceptance | Test (`tests/test_physics/test_uq_audit.py` unless noted) |
|---|---|
| Attempted / valid / excluded / out-of-domain counts | `test_counts_report_attempted_valid_excluded_and_out_of_domain` |
| All-invalid → unavailable, never [0.0] | `test_all_invalid_draws_are_unavailable_never_a_zero_interval`; `test_rate_block_reports_an_unavailable_scenario_without_an_interval` |
| Log-space likelihood, ESS, incompatible flag | `test_likelihood_is_normalized_in_log_space_below_double_precision`; `test_incompatible_band_is_flagged_and_the_headline_stays_prior_only`; `test_effective_sample_size_bounds_and_exact_zeros`; `test_invalid_band_is_reported_not_silently_ignored` |
| Prior-only beside weighted | `test_prior_only_quantiles_are_reported_beside_weighted_ones` (also pins the pre-P1-07 posterior) |
| Correlation renamed, not Sobol | `test_correlation_scores_are_renamed_and_not_sobol_indices` |
| Replicated Sobol on a known interaction model | `test_sobol_indices_recover_the_ishigami_interaction_model`; `test_rate_sobol_indices_match_the_additive_log_rate_of_the_trapped_state`; `test_sobol_indices_report_non_finite_output_as_unavailable` |
| Convergence across scrambles | `test_convergence_across_scrambled_sequences` |
| Separate uncertainty components | `test_uncertainty_components_are_kept_separate` |
| Seed, priors, likelihood, units documented | `test_audit_documents_seed_sequence_likelihood_and_units`; this note |
| API payload | `tests/test_integration/test_unified_evaluator_api.py::test_uncertainty_payload_carries_the_p1_07_audit` |
| UI | `ReactionRateGovernancePanel.test.jsx` (no valid draws; counts / prior-only / ESS / correlation label; incompatible band and unchecked domain) |
| No-band numbers unchanged | existing `test_three_body_scan_draws_are_unchanged_from_e79a011` and the collapsed-prior tests in `test_rate_uq_scenarios.py` |

## Decisions and follow-ups (not changed here)

- **Default UQ display and calculator ε** stay with `decide-uq-default-and-epsilon`. Sobol indices and convergence are library opt-ins only; no API request field was added, so the route payload reports both as `not_run`.
- **Audit thresholds** (3σ incompatibility, ESS < 10, 0.1 dex convergence) are labelled assumptions; a reviewer may prefer other values or a Pareto-k diagnostic.
- **Out-of-domain draws are kept** in the interval (they are the model's output and the scenario flags the extrapolation). Excluding them instead would be a policy change.
- **Three-body correlation** is now dominated by 23 underflowed draws (log10 ≈ −1e7). That is the true log10 output under the prior, which is why the score is labelled a screen; the Sobol indices are the variance-based measure.
- **`collapse_uq.py`** (bubble-collapse UQ, `ResultsPanel.jsx`) has its own correlation "sensitivity" with the same caveat; it is not in Review 03 P1-07's line references and is not changed here.
- **Unchanged by scope.** Lean L03, consistency calculator, TSC work, claim tiers, `lenr_proved`, `EQ-OPEN-*`.
