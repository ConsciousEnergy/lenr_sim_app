# Review 03 P0-01: one rate evaluator for the point and its uncertainty, old → new diff note

Review ID: **Review 03 P0-01** (plan todo `p0-r3-01-unified-evaluator`). Base: `dev@e79a011` (#616).
Markers stay `0.4.3-beta`. `lenr_proved` stays `false`. All five `EQ-OPEN-*` stay OPEN. No claim tier is raised. No golden or fixture was edited.
The P0-02 `ReactionSpec`, P0-03 densities, P0-04 ULM threshold and P0-05 screening fields are unchanged and are what the evaluator calls.

## What Review 03 found

1. The point path built a diagnostic penetration × enhancement, which rounds to 0 below exp(−700), and passed it to the rate. `_resolve_enhancement_factor` then recovered f = 0 from it. The cross section used kT with no screening shift.
2. The two-body uncertainty path was a different model. It passed f directly, sampled a Pd energy shift of 250–18,000 eV and independently a multiplier of 1e3–1e5, and evaluated σ(E + U_e). Its interval was attached to the point and labelled `established_reference`.
3. Trapped-state uncertainty ignored the case's geometry and P4 occupancy, and its Sobol sample carried two dimensions the kernel never used.

## What this change does

### One kernel, one evaluator

- **Kernel.** `cross_sections.two_body_rate_terms(identity, T, enhancement=f, screening_shift_keV=U)` returns the rate and its terms: σ, log10 σ, v̄, E_cm, E_eff, η, log10 rate and `rate_value_status` (`finite` / `underflow` / `exact_zero` / `not_computed`). log10 σ is computed from log10 S − 2πη/ln 10 − log10 E_eff, so it stays finite where σ underflows. `calculate_reaction_rate` keeps its signature and delegates. Its output is bitwise identical (same multiplication order; locked by `test_evaluator_reproduces_the_two_body_kernel_bitwise`).
- **Evaluator.** `unified_lenr_model/rate_evaluator.py`. `RateModel` declares the rate mode (the existing `rate_mode` field), reaction, energy distribution, screening prescription, independent factors, structural choices and units. `model_id` is a readable string built from all of them. `evaluate_rate(config, model, params)` is pure. It validates the parameters, checks that the model's reaction is the case's reaction, and dispatches to the three existing kernels. It attaches `model_id`, `model` and a log10 rate.
- **Duplicated factors.** `RateModel` raises `DuplicatedFactorError` when two terms claim the same #595 `PAPER_FACTOR_LOG10_RANGES` mechanism or `SHARED_LATENTS` latent, or when a factor is repeated. The composed enhancement f claims all four mechanisms. Per EQ-TUN-BAND-01, f ∈ [1e3, 1e5] is the total §2.8 tunnelling enhancement, which already includes screening. A constant energy shift claims `screening`. A factor that claims only `field` is also rejected next to a shift, through the shared `interface_field` latent. A `coherence`-only factor is allowed.
- **Bare reference.** `bare_reference_point(config)` is zero shift and no factor (unity multiplier). Every rate block now carries it as `bare_reference`.

Example model IDs (D(d,n)He3, the `SimulationConfig` default):

| Point | `model_id` |
|---|---|
| Bare reference | `rate-model-v1\|two_body\|D(d,n)He3\|single_energy_kT_proxy\|screening=none\|factors=none\|structure=none\|units=reactions_per_m3_per_s` |
| Enhanced two-body (route) | `…\|screening=none\|factors=composed_enhancement\|structure=none\|…` |
| Shift scan | `…\|screening=constant_energy_shift\|factors=none\|structure=none\|…` |
| Trapped state, explicit separation | `rate-model-v1\|trapped_state\|like_pair:deuterium\|localized_trap_wkb\|screening=none\|factors=none\|structure=separation=explicit;p_occ=unity_default\|…` |
| Three body | `rate-model-v1\|three_body\|p+e->n+nu_e;n+d->products\|fixed_1MeV_weak_scenario\|…` |

### Point path

`rate_block.build_rate_block` builds the point with `build_rate_point` and evaluates it with `evaluate_rate`. `/simulate` passes `total_enhancement` and `/bubble-lattice` passes `max(peak_enhancement, 1)` directly as f, so the clamped diagnostic probability is no longer on the rate path. It stays in provenance as `tunneling_probability` because `open_questions` reads it for Γ_tun. For trapped-state and three-body modes, `two_body_reference` is the enhanced two-body point from the same evaluator.

### Uncertainty path

`unified_lenr_model/uq_scenarios.py` holds named scenarios. Each one carries, for every prior: its source, support, units and bare value, plus correlations, extrapolation flags, references, kind (`exploratory`), `case_specific: false` and claim tier (`speculative_exploratory`).

| Scenario | Mode | Priors | Model vs route point |
|---|---|---|---|
| `two_body_screening_shift_scan_v1` | two_body | U_e ~ U[min, max] of the material's cited range (Pd 250–18,000 eV) | different (shift, no factor) |
| `two_body_enhancement_band_scan_v1` | two_body | f ~ logU[1e3, 1e5] (EQ-TUN-BAND-01) | same |
| `two_body_broad_scan_legacy_v1` | two_body | shift × band (the old scan) | **rejected** by the DAG |
| `trapped_state_exploratory_scan_v1` | trapped_state | separation logU(1e-12, 1e-10) m, lifetime logU(1e-21, 1e-19) s, P_fus logU(1e-6, 1) | same |
| `three_body_exploratory_scan_v1` | three_body | the old four priors, in the old Sobol order | same |

`sample_rate_scenario` calls `evaluate_rate` once per draw with the scenario's model. The Sobol dimension is the number of free priors. `vary` restricts the free priors so one mechanism can be varied at a time; the rest are held at the point. Priors the model does not use, such as separation for a named trapped geometry, are listed as `inapplicable_priors` and not sampled. Case inputs (geometry, P4 occupancy, n_coherent) come from the point. `point_outside_prior_support` lists free priors whose point value lies outside the prior's support; a same-model interval need not contain such a point.

### Attachment rule

`uncertainty` is attached to the rate block only when the scenario's `model_id` equals the point's. Otherwise:

| Case | `uncertainty` | Separate block |
|---|---|---|
| two_body with no `uncertainty_scenario` | `unavailable`, `no_case_specific_priors`, `available_scenarios` | — |
| scenario model ≠ point model (e.g. shift scan) | `unavailable`, `scenario_model_differs_from_point`, `scenario_model_id` | `exploratory_uncertainty` (full payload) |
| DAG rejects the scenario model | `unavailable`, `duplicated_factor` | `exploratory_uncertainty` with `status: rejected` and the duplicates |
| unknown name / mode mismatch / bad `vary` | `unavailable`, `unknown_scenario` / `scenario_mode_mismatch` / `invalid_scenario_request` | — |
| rate not computed (P0-02) | `unavailable`, the rate status | — |

`interval_kind` is `unavailable` in every case above. Changing the screening prescription therefore changes the model ID, and the interval is not shown under the old point.

### API, export and UI (additive)

- Requests: optional `uncertainty_scenario` and `uncertainty_vary` on `/simulate` and `/bubble-lattice`. `rate_mode` is reused.
- Responses: `rate.model_id`, `rate.model`, and `rate.provenance.log10_rate_per_m3_s` / `rate_value_status`. The block gains `bare_reference` and, when relevant, `exploratory_uncertainty`. Computed UQ gains `status`, `scenario_id`, `scenario`, `model_id`, `point_model_id`, `model_matches_point`, `varied_parameters`, `held_parameters`, `inapplicable_priors`, `point_outside_prior_support` and `log10_credible_interval`. `contract_version` and `lenr-run-export-v1` are unchanged.
- Run export: the uncertainty summary adds `status`, `reason`, `model_id`, `scenario_id` and an `exploratory` summary.
- Avenue ranking: the rate-UQ entry adds `scenario_id` and `model_id`.
- `ReactionRateGovernancePanel` shows the model ID, scenario class and the log10 rate when the linear rate underflows. It shows an interval only when its model ID matches the point's (`utils/rateUncertainty.ts`), and the exploratory scenario separately as a different model. The Review 03 "Confidence band" badge uses the same rule. Theory Paper §6.14 says how intervals attach.

## Old → new values

### Point rates (API, Pd-D, D/Pd 0.9; `/simulate` 320 K, `/bubble-lattice` default collapse peak)

| Route : mode | Rate, old = new (m⁻³ s⁻¹) | New log10 rate |
|---|---:|---:|
| `/simulate` two_body | 0.0 | −2557.70 (underflow) |
| `/simulate` trapped_state | 2.08405e12 | 12.3189 |
| `/simulate` three_body | 6.21173e9 | 9.7932 |
| `/bubble-lattice` two_body | 0.0 | −2350.12 (underflow) |
| `/bubble-lattice` trapped_state | 2.08405e12 | 12.3189 |
| `/bubble-lattice` three_body | 6.74781e9 | 9.8292 |

`/simulate` `observables.reaction_rate` (legacy path) is unchanged at 3.70499e19.

Direct evaluator probe, 380 K, D/Pd 0.9: the bare reference has log10 −2344.22. f = 40.3 gives −2342.62, which is bare + log10 40.3. The old route path gave exactly 0 with no log. Its diagnostic probability rounded to 0, so f was recovered as 0.

### Default route UQ (64 draws, seed 12345; p05 / p50 / p95)

| Route : mode | Old | New |
|---|---|---|
| `/simulate` two_body | 5.65e25 / 5.53e32 / 2.52e34, `established_reference` | not run: `no_case_specific_priors` |
| `/bubble-lattice` two_body | 6.13e25 / 6.01e32 / 2.74e34, `established_reference` | not run: `no_case_specific_priors` |
| trapped_state (both routes) | 7.68e−21 / 1.18e21 / 1.56e39 | 2.05e−18 / 5.44e22 / 6.11e37 (two phantom dimensions removed) |
| `/simulate` three_body | 0 / 3.32e9 / 3.66e15 | identical |
| `/bubble-lattice` three_body | 0 / 3.60e9 / 3.97e15 | identical |

### Seeded snapshot (`docs/v0.4.4-beta/baseline-2026-12-12/seeded_uq_snapshot.py`, 256 draws; p05 / p50 / p95)

`propagate_rate_uncertainty` with no `scenario` uses the exploratory default for the mode: the shift scan for two_body.

| Case | Old (`e79a011`) | New |
|---|---|---|
| T380 L0.9 two_body seed 12345 | 2.451e25 / 6.380e32 / 2.594e34 | 2.030e21 / 9.321e28 / 8.235e29 |
| T380 L0.9 two_body seed 7 | 5.805e25 / 6.451e32 / 2.739e34 | 3.856e21 / 9.163e28 / 8.209e29 |
| T300 L0.8 two_body seed 12345 | 1.721e25 / 4.479e32 / 1.821e34 | 1.425e21 / 6.544e28 / 5.782e29 |
| T300 L0.8 two_body seed 7 | 4.075e25 / 4.529e32 / 1.923e34 | 2.707e21 / 6.433e28 / 5.763e29 |
| T380 L0.9 trapped_state seed 12345 | 5.107e−20 / 5.608e22 / 1.037e38 | 9.156e−20 / 1.882e22 / 6.535e37 |
| T380 L0.9 trapped_state seed 7 | 3.060e−20 / 2.476e22 / 1.434e38 | 6.257e−21 / 2.209e22 / 3.235e37 |
| T300 L0.8 trapped_state seed 12345 | 4.540e−20 / 4.985e22 / 9.221e37 | 8.139e−20 / 1.673e22 / 5.809e37 |
| T300 L0.8 trapped_state seed 7 | 2.720e−20 / 2.201e22 / 1.275e38 | 5.562e−21 / 1.964e22 / 2.875e37 |
| three_body, all four cases | — | byte-identical |

Two-body tier: `established_reference` → `speculative_exploratory`. This is a correction of the UQ label for a speculative scenario; no point tier changes. The two-body numbers are lower because the joint shift × band scan, which counted screening twice, is no longer run.

### Two-body scenarios at the enhanced point (380 K, D/Pd 0.9, f = 40.3, 256 draws, seed 12345; log10 p05 / p50 / p95)

| Scenario | Same model as point | log10 interval |
|---|---|---|
| band scan | yes; `point_outside_prior_support: [enhancement]` | −2341.13 / −2340.22 / −2339.32 |
| shift scan | no, shown only as exploratory | 21.32 / 28.97 / 29.92 |
| legacy broad scan | rejected | duplicates: mechanism `screening`; latents `electron_density`, `interface_field` |

### Review 03 reproducer (`review03_reproducer.py`)

Only the UQ line changes, from 2.451e25 / 6.380e32 / 2.594e34 to 2.030e21 / 9.321e28 / 8.235e29 (the shift scan). The first line, "diagnostic path 0.0", still prints 0.0: it calls the legacy kernel entry with a diagnostic probability, and that entry is unchanged. The routes no longer use it.

## Acceptance → tests

| Acceptance | Test |
|---|---|
| Collapsed priors reproduce the point in log space | `test_collapsed_priors_reproduce_the_point_in_log_space` (two_body band at f = 40.3; trapped default; trapped fcc + P4; three_body). Every draw equals the point's log10 exactly. |
| One mechanism varied at a time | `test_one_mechanism_varied_at_a_time` (rate·τ and rate/η constant across draws); `test_vary_rejects_names_that_are_not_free_priors`; `test_uncertainty_vary_holds_other_priors_at_the_point` (API) |
| Prescription change changes the model ID; no interval for a stale model | `test_changing_prescription_or_structure_changes_the_model_id`; `test_no_interval_is_reported_for_a_stale_model`; `test_shift_scan_is_exploratory_and_never_attached_to_the_point` (API); Jest "an interval for a different or unknown model is withheld" |
| Duplicated factors rejected (#595 DAG) | `test_dag_rejects_a_shift_plus_composed_enhancement`; `test_dag_rejects_repeated_and_latent_sharing_factors_only`; `test_legacy_broad_scan_is_rejected_by_the_rate_factor_dag`; `test_legacy_broad_scan_request_is_rejected` (API) |
| Bare reference = zero shift, unity multiplier | `test_bare_reference_is_zero_shift_and_unity_multiplier` |
| Named exploratory scenario with source, support, correlations, flags | `test_scenarios_carry_source_support_correlations_and_flags` |
| Trapped-state UQ receives case inputs | `test_trapped_state_uq_receives_case_inputs` (P4 0.01 scales every draw by 0.01; fcc makes the separation prior inapplicable); `test_trapped_state_uncertainty_uses_case_inputs` (API) |
| Point path no longer loses f | `test_point_keeps_log_rate_where_the_diagnostic_path_rounded_to_zero`; `test_bubble_lattice_point_uses_the_enhancement_directly` (API) |
| Same-model interval need not bracket the point | `test_point_outside_prior_support_is_flagged` |

Interval containment is not used as a test, because a point may lie outside a genuine predictive interval (the band scan above is an example).

## Decisions and follow-ups (not changed here)

- **Joint broad scan (decision for Diadon).** The old shift × band scan is now registered but rejected, because f already includes screening (EQ-TUN-BAND-01). Making a joint scan runnable needs a new residual factor prior whose mechanisms exclude screening and its latents. That prior would have to be identified and cited, not derived from the band.
- **Enhanced two-body point tier.** It keeps `established_reference` because this todo's gate is "claim tiers unchanged". Its f is phenomenological (EQ-TUN-BAND-01). Relabelling is a separate tier decision.
- **Legacy `observables.reaction_rate`.** It is computed with σ(E + U_e) at the cited material U_e and f excluding Electron Screening. It runs on the same kernel but has no model ID. If its enhancement is ever below 1, `_resolve_enhancement_factor` reads it as a probability. Both points belong to P1-06, which owns removing that ambiguity; the evaluator path takes f directly and cannot hit it.
- **Trapped-state and three-body defaults.** These routes still attach their exploratory scan by default (same model, `speculative_exploratory`). `decide-uq-default-and-epsilon` may extend "not run" to them.
- **Unchanged by scope.** The single-energy kT proxy and Maxwellian ⟨σv⟩ (P1-06), the UQ audit (P1-07), the trapped-state exp(−700) clamp (TSC track) and Lean L03.
- **Visualization.** `synchronizedCollapse2DPlots.pickScalarLogRate` reads `rate.log10_reaction_rate`, which no payload has. It could now read `rate.provenance.log10_rate_per_m3_s`; that change is left to a visualization todo.

## Gates

- Backend: physics suite + rate API slices (1047 passed); new `test_rate_evaluator.py` and `test_rate_uq_scenarios.py`; integration `test_unified_evaluator_api.py`; full `tests/` run listed in the PR.
- IR: `check_ir`, `check_typed_proxies`, `diff_code_literals` pass. No IR, paper or served doc changed, so the runtime manifest lock is unchanged.
- Frontend: `npm ci`, `npm run lint`, `npm test`, `npm run build`.
