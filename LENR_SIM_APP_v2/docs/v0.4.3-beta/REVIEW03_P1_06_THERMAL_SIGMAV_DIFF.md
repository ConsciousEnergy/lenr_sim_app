# Review 03 P1-06: Maxwellian ⟨σv⟩ in log space for the two-body reference, old → new diff note

Review ID: **Review 03 P1-06** (plan todo `p1-r3-06-thermal-sigmav-log-rates`). Base: `dev@d1fe857` (#617).
Markers stay `0.4.3-beta`. `lenr_proved` stays `false`. All five `EQ-OPEN-*` stay OPEN. No claim tier changes. No golden or fixture was edited.
The P0-01 evaluator, P0-02 `ReactionSpec`, P0-03 densities, P0-04 ULM threshold and P0-05 screening fields are unchanged and are what this change calls.

## What Review 03 found

1. The two-body "thermonuclear" rate was σ(E = kT)·v̄: the cross section at one energy times the mean speed. For bare D + D at room temperature the Maxwellian integrand peaks at the Gamow peak E0 ≈ 200 kT, so the single energy misses the thermal rate by more than two thousand decades.
2. `_resolve_enhancement_factor` read an enhancement below 1 as a legacy probability P_gamow·f and divided it by the bare Gamow factor. At 1e7 K, f = 0.5 returned 1e5 times the f = 1 rate.
3. The legacy `observables.reaction_rate` ran on the same kernel but had no model ID (left to this todo by #617).

## What this change does

### Maxwellian ⟨σv⟩ (`unified_lenr_model/thermal_sigmav.py`)

```
⟨σv⟩ = sqrt(8/(πμ)) · (kT)^(−3/2) · ∫_0^∞ E σ(E + U_e) e^(−E/kT) dE  =  v̄ · ∫_0^∞ x e^(−x) σ(x·kT + U_e) dx
σ(E) = S(E)/E · exp(−sqrt(E_G/E)),   E_G = 2μc²(παZ1Z2)²,   1 keV·b = 1e3 · e · 1e-28 J·m² = 1.602176634e-44 J·m²
```

- **Quadrature.** Trapezoid in u = ln x, summed with `scipy.special.logsumexp`. A 4001-node coarse grid over x ∈ [1e-15, max(1e3, 50·E0/kT)] finds the peak; a 2001-node fine grid covers every node within e^-60 of it. ln⟨σv⟩ is finite where ⟨σv⟩ underflows. `quadrature.log10_step_halving_delta` compares the fine sum with every other node (≤ 5e-14 dex for every tested case); `window_at_grid_edge` flags a truncated window. Cost ≈ 0.2 ms per evaluation, so a 256-draw scenario adds ≈ 60 ms.
- **Carried logs.** `log10_sigmav_m3_s`, `log10_penetration_at_peak` (= −sqrt(E_G/E)/ln 10 at the integrand peak), `log10_cross_section_at_peak_m2`, `log10_rate_per_m3_s`, plus `gamow_energy_keV`, `gamow_peak_keV`, `integrand_peak_keV` and `integrand_window_keV` (where E σ e^(−E/kT) is within e^-10 of its maximum).
- **Value statuses.** `finite`, `underflow` (log kept, linear value 0.0, never a subnormal float), `exact_zero` (f = 0, zero pair density, or S ≤ 0), `invalid` (negative or nonfinite f, T ≤ 0, negative shift), `unsupported` (no tabulated channel; was `not_computed`), `missing` (population or loaded isotope unknown; was `not_computed`).
- **S-factor range.** `ReactionSpec` gains `s_factor_energy_range_source`; D(d,n)³He declares 0.5–4900 keV (Bosch & Hale 1992 fit window, doi:10.1088/0029-5515/32/4/I07). Each ⟨σv⟩ reports `s_factor_form` (`constant_S0`), `s_factor_energy_range_keV`, `s_factor_range_status` (`within` / `below` / `above` / `straddles_declared_range_edge` / `range_undeclared`) for σ's argument E + U_e over the integrand window, and `s_factor_extrapolated`.
- **Mass convention.** μ comes from `ReactionSpec` (neutral-atom masses, #617). With bare-nucleus masses E_G is 2.7e-4 lower and log10 ⟨σv⟩ at 300 K is 0.025 higher; the reference module quotes this gap.

### Rate path

- `RateModel` two-body energy distribution is now `maxwellian_sigmav`. `single_energy_kT_proxy` stays selectable as a separate model (its own model ID) and is computed by `two_body_rate_terms`, which keeps its code and is relabelled as the proxy. Each Maxwellian two-body result carries the proxy under `provenance.single_energy_proxy`. A mode accepts only its own energy distributions (trapped state: `localized_trap_wkb`; three body: `fixed_1MeV_weak_scenario`).
- `calculate_reaction_rate(config, enhancement, *, screening_energy_keV)` returns n1·n2/(1+δ12)·⟨σv⟩·f. `compute_reaction_rate` / `compute_two_body_rate` rename `tunneling_prob` to `enhancement`. Positional calls are unchanged; the old keyword now raises `TypeError` rather than silently changing meaning.
- `_resolve_enhancement_factor` is removed. f is always a multiplier ≥ 0, capped at `MAX_ENHANCEMENT_FACTOR`; f < 1 suppresses the rate. `tunneling_probability` stays in provenance as a diagnostic because `open_questions` reads it.
- `screening_kernel.thermal_energy_ev` (1.5 kT) is documented as a single-energy proxy and the report adds `thermal_energy_basis: "single_energy_1.5kT_proxy"`. The screening numbers are unchanged.
- The kT proxy `two_body_rate_terms` uses the same statuses as the thermal path. A negative or nonfinite f is `invalid` (it was clamped to 0 and reported `exact_zero`). A subnormal proxy rate is reported as `underflow` with linear value 0.0 (it kept the subnormal float). The only app caller is `two_body_result`, which `evaluate_rate` reaches after rejecting negative and nonfinite parameters, so no caller depended on the clamp.
- The localized R = n_sites·P_occ·Γ (trapped state) is a separate path and is not touched; its seeded UQ is byte-identical.

### Legacy `observables.reaction_rate`

`UnifiedLENRModel.run_simulation` now evaluates the observable with `legacy_observable_point` and the P0-01 evaluator:

| Route | Model |
|---|---|
| theory pipeline | the route point model (`screening=none`, `factors=composed_enhancement`) |
| legacy, U_e > 0 | `screening=constant_energy_shift`, `factors=legacy_enhancement_ex_screening`, `dag_policy=flag` |
| legacy, U_e = 0 | `screening=none`, `factors=legacy_enhancement_ex_screening` |

`legacy_enhancement_ex_screening` claims `field`, `coherence` and `phonon` (Double-Layer QED, Quantum Coherence with its phonon factor, Casimir, Rydberg, electrolyte multiplier). With a shift, the #595 DAG finds the shared `interface_field` latent (shift and Double-Layer QED). The model is built with `dag_policy="flag"`: its ID ends in `|dag=flagged`, and `model.dag_duplicates` lists the duplicate. Scenarios always force `dag_policy="reject"`.

Additive response field: `SimulationResponse.observables_provenance.reaction_rate` = {`model_id`, `model`, `claim_tier`, `rate_status`, `rate_per_m3_s`, `log10_rate_per_m3_s`, `rate_value_status`, `energy_distribution`, `enhancement`, `screening_shift_eV`, `s_factor_range_status`, `s_factor_extrapolated`, `units`}. `UnifiedSimulationResult.reaction_rate_model` carries the same dict. `contract_version` and `lenr-run-export-v1` are unchanged.

Example model IDs (D(d,n)He3):

| Point | `model_id` |
|---|---|
| Bare reference | `rate-model-v1\|two_body\|D(d,n)He3\|maxwellian_sigmav\|screening=none\|factors=none\|structure=none\|units=reactions_per_m3_per_s` |
| kT proxy (selectable) | `…\|single_energy_kT_proxy\|screening=none\|factors=none\|…` |
| Legacy observable (Pd, legacy route) | `…\|maxwellian_sigmav\|screening=constant_energy_shift\|factors=legacy_enhancement_ex_screening\|structure=none\|units=reactions_per_m3_per_s\|dag=flagged` |

## Old → new values (Pd-D, D/Pd 0.9 unless stated)

### Bare two-body reference (direct evaluator)

| T (K) | Old: σ(kT)·v̄, log10 rate (status) | New: Maxwellian, rate (m⁻³ s⁻¹) | New log10 rate | New log10 ⟨σv⟩ (m³/s) |
|---:|---:|---:|---:|---:|
| 300 | −2643.168 (underflow) | 1.4997e−236 | −235.824 | −293.0959 |
| 320 | −2558.013 (underflow) | 1.0901e−230 | −229.963 | −287.2344 |
| 380 | −2344.222 (underflow) | 1.1013e−215 | −214.958 | −272.2300 |
| 1e5 | −109.186 | 8.519e−2 | −1.070 | −58.3415 |
| 1e7 | 22.031 | 7.345e28 | 28.866 | −28.4059 |
| 1.16045e8 | 31.876 | 9.116e32 | 32.960 | −24.3121 |

Screened ⟨σv⟩ at 380 K (log10, m³/s): U_e = 250 eV −49.4945 (`below_declared_range`), 800 eV −37.9748 (`within`), 18 000 eV −27.2949 (`within`).

### Enhanced point and the multiplier

| Case | Old | New |
|---|---|---|
| 380 K, f = 40.3, log10 rate | −2342.617 (underflow, rate 0) | −213.353 (rate 4.438e−214) |
| 380 K, f = 0.5, log10 rate | −2344.523 | −215.259 |
| 1e7 K, `calculate_reaction_rate(cfg, 0.5)` | 1.0729e27 (read as P_gamow·f: 1e5 × the f = 1 value) | 3.6726e28 (= 0.5 × 7.3452e28) |
| 1e7 K, `calculate_reaction_rate(cfg, 1.0)` | 1.0729e22 | 7.3452e28 |

### API and legacy model

| Route / field | Old | New |
|---|---|---|
| `/simulate` 320 K `reaction_rate_engine.rate` | 0.0, log10 −2557.703 (underflow) | 2.2225e−230, log10 −229.653 (finite) |
| `/simulate` 380 K `reaction_rate_engine.rate` | 0.0, log10 −2343.920 | 2.2087e−215, log10 −214.656 |
| `/bubble-lattice` default two_body rate | 0.0, log10 −2350.123 | 1.3011e−214, log10 −213.886 |
| `/simulate` 320 K `observables.reaction_rate` (legacy, U_e = 800 eV, f = 2.0389) | 3.70499e19, no model ID | 3.70711e19 (+5.7e−4 rel.), model above, log10 19.5690 |
| `/simulate` 320 K `observables.excess_heat_watts` | 1.76578e−14 | 1.76679e−14 |
| `/simulate` 380 K `observables.reaction_rate` | 3.97179e19 | 3.97448e19 |
| Theory-pipeline `UnifiedLENRModel` 320 K `reaction_rate` (f = 1e5) | 0.0 | 1.0901e−225 |
| Theory-pipeline excess heat / ⁴He rate | 2.14 W / 5.6282e11 | unchanged (pipeline-coupled, not from this rate) |

The legacy observable moves by only 5.7e−4 because U_e = 800 eV ≫ kT = 0.028 eV: σ(E + U_e) is nearly constant over the Maxwellian, so ⟨σv⟩ ≈ σ(U_e)·v̄, which is close to σ(kT + U_e)·v̄.

### Seeded snapshot (`docs/v0.4.4-beta/baseline-2026-12-12/seeded_uq_snapshot.py`, 256 draws; p05 / p50 / p95; old = `d1fe857`)

| Case | Old | New |
|---|---|---|
| T380 L0.9 two_body seed 12345 | 2.0295e21 / 9.3209e28 / 8.2354e29 | 2.0304e21 / 9.3211e28 / 8.2354e29 |
| T380 L0.9 two_body seed 7 | 3.8556e21 / 9.1630e28 / 8.2088e29 | 3.8571e21 / 9.1631e28 / 8.2088e29 |
| T300 L0.8 two_body seed 12345 | 1.4247e21 / 6.5437e28 / 5.7816e29 | 1.4252e21 / 6.5437e28 / 5.7816e29 |
| T300 L0.8 two_body seed 7 | 2.7066e21 / 6.4328e28 / 5.7629e29 | 2.7074e21 / 6.4329e28 / 5.7629e29 |
| trapped_state and three_body, all eight cases | — | byte-identical |

The two-body scenarios are the shift scan (U_e ≥ 250 eV), so the change is ≤ 4.3e−4 relative. Their extrapolation flag `single_energy_kT_proxy_not_maxwellian` is replaced by `constant_s_factor_may_be_extrapolated_below_declared_range`.

### Review 03 reproducer (`review03_reproducer.py`)

| Line | Old | New |
|---|---|---|
| `diagnostic path` (passes P(f = 40.3)) | 0.0: P was turned back into f = 40.3, then the proxy underflowed | 0.0: P underflows to 0.0 in float and is now a zero multiplier (`exact_zero`) |
| shift 0.0, f = 40.3 | 0.0 | 4.4384e−214 |
| shift 0.8 keV, f = 40.3 | 7.98114e20 | 7.98655e20 |
| UQ line | 2.0295e21 / 9.3209e28 / 8.2354e29 | 2.0304e21 / 9.3211e28 / 8.2354e29 |

All other reproducer lines are unchanged.

## Acceptance → tests

The independent side is `tests/test_physics/maxwellian_reference.py`: the formula and inputs in its docstring, mpmath at 30 digits, no app imports, and a literal table `REFERENCE_LOG10_SIGMAV` that a second reader can recompute.

| Acceptance | Test |
|---|---|
| Maxwellian ⟨σv⟩ from the stated integral, log-sum-exp | `test_engine_matches_independent_maxwellian` (10 cases, 300 K–1.16e8 K, U_e 0–18 keV, ≤ 1e-9 dex; observed ≤ 2e-13); `test_mpmath_reference_reproduces_its_literal_table`; `test_reference_agrees_with_gamow_peak_saddle_point` |
| Constant σ gives the analytic mean speed | `test_constant_cross_section_gives_analytic_mean_speed` |
| E_G, Gamow peak, keV·b → SI | `test_gamow_energy_and_peak_match_formula`; `test_kev_barn_conversion`; `test_neutral_atom_mass_convention_gap_is_quoted` |
| Log penetration, log σ, log rate carried | `test_log_penetration_and_cross_section_are_carried_where_values_underflow` |
| Statuses exact_zero, underflow, invalid, unsupported, missing | `test_rate_value_statuses`; `test_subnormal_sigmav_is_reported_as_underflow_zero` (240, 250, 257 K); `test_first_finite_sigmav_matches_its_log` (258 K); `test_kt_proxy_statuses_match_the_thermal_path`; `test_unsupported_channel_is_not_computed_with_no_log_rate`; `test_point_log_rate_is_bare_plus_log_f_finite_or_underflowed` |
| S-factor range and extrapolation flags | `test_s_factor_range_flags` |
| σ(kT)·v̄ relabelled as a single-energy proxy | `test_two_body_default_is_maxwellian_and_the_kt_proxy_is_a_separate_model`; `test_pd_d_rate_is_pair_density_sigma_v_and_diff_note_ratio` |
| Probability-vs-multiplier ambiguity removed | `test_enhancement_is_always_a_multiplier`; `test_enhancement_below_one_is_a_multiplier` |
| Legacy observable has a model ID | `test_legacy_observable_point_has_a_model_id_and_flags_its_dag_duplicate`; `test_legacy_observable_reaction_rate_reports_its_model` (API) |
| Localized path separate | seeded snapshot: trapped_state byte-identical; `test_speculative_points_match_the_direct_kernel` |

## Decisions and follow-ups (not changed here)

- **Legacy observable DAG duplicate (decision for Diadon).** The legacy route combines σ(E + U_e) with Double-Layer QED, which share `interface_field`. This change records the duplicate (`dag=flagged`) instead of changing the legacy numbers. Rejecting it would require dropping either the shift or Double-Layer QED from the legacy product.
- **Constant S0.** The engine uses S0 = 52.9 keV·b at all energies (Bosch & Hale A1 = 53.7 keV·b; their S(E) rises to ≈ 85 keV·b at 100 keV). At lattice temperatures the integrand sits at 4–8 eV, below the 0.5 keV fit window, so the bare value is an extrapolation and is flagged. An energy-dependent S(E) is a separate change.
- **Enhanced two-body point tier.** It keeps `established_reference`, as in P0-01 (gate: claim tiers unchanged).
- **Second ⟨σv⟩ integrator.** `app/physics/reaction_rates.thermal_average_cross_section` (legacy subsystem, cm³/s, linear quadrature) underflows at lattice temperatures and is not on the unified-model path. Consolidating it onto `thermal_sigmav` is a separate cleanup.
- **Integrand peak is a grid node.** `integrand_peak_keV` is the argmax of the 2001-node fine grid, within 3e-5 to 6e-3 relative of the continuous maximum, so the peak log penetration and log σ can differ from their continuous-peak values by up to 0.03 dex (100 K). They are exact at the reported energy, and ⟨σv⟩ is unaffected. Not changed here.
- **Unchanged by scope.** UQ audit (P1-07), Lean L03, consistency calculator, TSC work, Theory Paper text (no served doc describes σ(kT)·v̄, so the runtime manifest lock is unchanged).

## Gates

- Backend: `pytest -o addopts= tests app/tests`: 2036 passed, 9 skipped (base 2000 passed, 9 skipped). New: `test_thermal_sigmav.py` (33), plus new cases in `test_rate_evaluator.py` and `test_unified_evaluator_api.py`.
- IR: `check_ir`, `check_typed_proxies`, `diff_code_literals` pass.
- Frontend: no UI change; `ReactionRateGovernancePanel` reads `rate_value_status == 'underflow'` and model IDs as strings.
