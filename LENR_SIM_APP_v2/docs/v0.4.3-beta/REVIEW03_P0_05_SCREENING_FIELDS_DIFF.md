# Review 03 P0-05: screening fields, expansion parameter and omission status, old → new diff note

Review ID: **Review 03 P0-05** (backlog M03). This change amends the Review 02 F07 accuracy-license semantics introduced in #594. It does not add a parallel path.
Markers stay `0.4.3-beta`. `lenr_proved` stays `false`. All five `EQ-OPEN-*` stay OPEN. No claim tier changed. No golden or fixture was edited.
The P0-02 `ReactionSpec`, P0-03 density and P0-04 threshold behaviour are unchanged. Seeded UQ (`docs/v0.4.4-beta/baseline-2026-12-12/seeded_uq_snapshot.py`) is byte-identical to `dev@950c017`.

## What Review 03 found

1. The licensed branch of `compute_screening_enhancement` assigned the already capped presentation value to `physical_enhancement`. At E = 10 eV, U_e = 0.95 eV (D + D) the log10 enhancement is 6.478, yet the physical field returned 100,000. A chart ceiling of 10 made it return 10.
2. `declared_approximation_relative_error` reported x = U_e/E as a relative error bound. x is the expansion parameter, not a bound on the error of the exponential.
3. The bubble-lattice identity safeguard (identity when physical screening is unavailable) was already correct. Review 03 asked to keep it and to propagate the omission.

## What this change does

1. **Three separate field groups in `screening_kernel.py`:**

   | Group | Fields | Depends on the ceiling? |
   |---|---|---|
   | Uncapped log enhancement (sensitivity) | `exponent_raw`, `log10_enhancement_raw` | No |
   | Physical value (only when F07-licensed) | `physical_enhancement`, `physical_log10_enhancement`, `physical_status` | No |
   | Presentation | `presentation_ceiling`, `enhancement`, `exponent_applied`, `exponent_cap`, `is_saturated` | Yes, and only these |
   | Scenario constraint | `scenario_constraint_id = max_enhancement_factor`, `scenario_max_enhancement = 1e5`, `physical_exceeds_scenario_max` | No (fixed governance limit) |

   `physical_status` is `computed`, `omitted_not_licensed`, or `omitted_overflow`. The last means the factor is licensed with a finite log, but exp() exceeds float64. It needs an explicit U_e below about 0.5 meV and cannot occur with the cited material potentials. The scenario constraint is reported, not applied, here. Composers still apply it to their product: the bubble-lattice `total` is clamped at 1e5, and `bubble_mechanism_composition` bounds screening at 1e5.
2. **Rename.** `declared_approximation_relative_error` (function and field) becomes `expansion_parameter`. It is non-null under the same condition as before (F07-licensed). The old name is removed from the kernel, the unified wrapper, `/bubble-lattice` `mechanism_provenance.screening`, the UI panel, the paper page and the IR notes.
3. **Public-boundary validation.** `compute_screening_enhancement` raises `ValueError` for:
   - a negative or nonfinite `temperature_k` or `screening_potential_ev`;
   - a nonpositive or nonfinite `mass_amu`;
   - a negative charge;
   - a nonpositive or nonfinite `ceiling`.

   Before, a negative U_e was clamped to 0 and a negative T was floored, both silently. NaN propagated, and an infinite T returned 1.0. `ue_over_e`, `assenbaum_applicable` and `assenbaum_accuracy_licensed` return `None` / `False` for negative or nonfinite inputs (they are predicates, so they do not raise). T = 0 and U_e = 0 stay valid.
4. **Identity safeguard kept, omission propagated.** `BubbleLatticeInteraction._calculate_enhancement_breakdown` still multiplies by 1.0 unless `physical_status == "computed"`, now through `applied_screening_factor`. When it is computed, the uncapped physical factor enters the raw breakdown, which per `enhancement_saturation` carries uncapped mechanisms. `screening_omission_annotation` adds `physical_status`, `entered_product`, `applied_value` and `physical_log10_enhancement` to `saturation.mechanisms.screening` on:
   - the `/bubble-lattice` peak;
   - the HTTP timeline;
   - the websocket stream;
   - `calculate_instantaneous_enhancement`, which also returns it as `screening`.

   The unified-model wrapper (`unified_lenr_model/screening.py`) uses the same helper and passes the new fields through `EnhancementResult.parameters`.

## Old → new values

Method: the same calls on `dev@950c017` (#615) and on this branch. D + D legacy pair, E = 1.5 kT, default ceiling 1e5 unless stated.

| Case | x = U_e/E | η | Old `physical_enhancement` | New `physical_enhancement` | log10 (both) | New `physical_status` |
|---|---:|---:|---:|---:|---:|---|
| E 10 eV, U_e 0.95 eV | 0.095 | 49.975 | 1.0e5 (capped) | **3.003184e6** | 6.47758 | `computed` |
| same, ceiling 10 | 0.095 | 49.975 | **10.0** | **3.003184e6** (invariant) | 6.47758 | `computed` |
| E 100 eV, U_e 9.9 eV | 0.099 | 15.804 | 136.345 | 136.345 | 2.13464 | `computed` |
| same, ceiling 10 | 0.099 | 15.804 | **10.0** | **136.345** (invariant) | 2.13464 | `computed` |
| E 100 eV, U_e 10 eV (x = 0.1) | 0.1 | 15.804 | 143.285 | 143.285 | 2.15620 | `computed` |
| E 100 eV, U_e 10.000001 eV | 0.1+ | 15.804 | null | null | 2.15620 (sensitivity) | `omitted_not_licensed` |
| E 10 eV, U_e 1 eV (x = 0.1) | 0.1 | 49.975 | 1.0e5 (capped) | **6.584260e6**, `physical_exceeds_scenario_max: true` | 6.81851 | `computed` |
| Pd 300 K (cited 800 eV) | 20,630 | — | null | null | 2.2589e7 (sensitivity) | `omitted_not_licensed` |
| Pd 1e10 K, U_e 300 eV | 2.32e−4 | — | 1.0001 | 1.0001 | 4.40e−5 | `computed` |

The presentation `enhancement` is unchanged in every row. `expansion_parameter` equals the old `declared_approximation_relative_error` wherever the old field was non-null.

### Invalid inputs

| Input | Old | New |
|---|---|---|
| U_e = −1 eV, T 1000 K | clamped to 0; licensed; physical 1.0 | `ValueError` |
| U_e = ∞ | not licensed; `log10_enhancement_raw = inf` | `ValueError` |
| T = −5 K | floored to 1e−6 eV; log10 raw 1.7e14 | `ValueError` |
| T = NaN | NaN enhancement | `ValueError` |
| T = ∞ | enhancement 1.0 | `ValueError` |
| `assenbaum_accuracy_licensed(−1, 100)` | `True` | `False` |

### API (default `/bubble-lattice`, Pd-D, 380 K peak)

The peak `enhancement_factor` stays 40.4211, and the breakdown `total` and every mechanism value are unchanged. `saturation.mechanisms.screening` keeps its display value 1e5 and `log10_value_raw` 1.5996e7 (the sensitivity log, still equal to provenance per `test_screening_provenance_chain`). It gains `physical_status: omitted_not_licensed`, `entered_product: false`, `applied_value: 1.0` and `physical_log10_enhancement: null`. `mechanism_provenance.screening` drops `declared_approximation_relative_error`. It gains `expansion_parameter`, `physical_log10_enhancement`, `physical_status`, `presentation_ceiling`, `scenario_constraint_id`, `scenario_max_enhancement` and `physical_exceeds_scenario_max`. `contract_version` and `lenr-run-export-v1` are unchanged.

With the cited material potentials (U_e ≥ 80 eV, graphite) licensing needs E ≥ 800 eV (T ≳ 6×10⁶ K). The licensed D + D factor there is at most exp(1.755) ≈ 5.8, below the 1e5 ceiling. Default runs therefore do not move for any material.

## Truncation probe (documented, not emitted)

Hold the S-factor and prefactor aside. The linearized log penetration ratio is πηx. The exact log ratio for the same bare barrier with a constant energy shift U_e is 2πη[1 − (1 + x)^−1/2]. Their difference is Δ = (3/4)πηx² + O(x³), and the relative difference of the two ratios is expm1(Δ).

| E (eV) | U_e (eV) | x | η | expm1(Δ) |
|---:|---:|---:|---:|---:|
| 100 | 9.9 | 0.099 | 15.8036 | **0.40107** |
| 100 | 10 | 0.1 | 15.8036 | 0.41033 |
| 10 | 0.95 | 0.095 | 49.9753 | 1.67786 |
| 10 | 1 | 0.1 | 49.9753 | 1.96615 |

At the licensed x = 0.099 the truncation is about 4× x. This is why x is reported as an expansion parameter and not as an error bound. The probe isolates truncation error. It does not validate a shifted barrier in a metal, and it is not emitted in the payload, so it cannot be read as a bound either. A screened-WKB benchmark (bare Coulomb limit, turning points, mesh convergence) remains `p2` M11.

## Test gates

- `test_review03_implementation_gates.py`: all nine `p0-r3-05-screening-fields` strict xfails XPASS'd on the engine, so their markers and the now-unused `_gate` helpers were removed. The gates are: negative U_e licensed; five invalid public inputs; physical value invariant under the presentation ceiling; `expansion_parameter`; and no declared error bound below the probe. The Ue/E boundary-set gate (x = 0, 0.099, 0.1, 0.1+ at E = 10, 100, 1000 eV) and the shared L01 table (`test_assenbaum_boundary_table.py`) pass unchanged.
- New `test_review03_screening_fields.py`:
  - ceiling invariance at 10, 1e3, 1e5 and 1e9;
  - the scenario constraint reported, not applied;
  - unlicensed and overflow statuses;
  - the kernel boundary set across three η, with physical log10 = πηx/ln 10;
  - the 0.4011 probe > 4x, and the (3/4)πηx² leading order;
  - extra boundary rejections;
  - the bubble-lattice identity, uncapped licensed factor, instantaneous status, API saturation cell and unified-wrapper propagation.
- `test_assenbaum_accuracy_license.py`: renamed to `expansion_parameter` and adds `physical_status` checks. The semantics change is the point of this todo; no expected numeric value moved.
- Frontend `ScreeningProvenancePanel.test.jsx`:
  - "expansion parameter … not an error bound" copy;
  - physical log10 shown uncapped;
  - scenario-constraint note;
  - omission note ("omitted, not a measured absence").

## Lean, IR and docs

- Lean is unchanged. `Assenbaum.lean` has no error-bound statement, and the generated `AssenbaumBoundary.lean` regenerates byte-identically.
- `EQ-ASSEN-ACC-01.yaml` notes are reworded, which changes `equation_ir_hash`. `app/data/runtime_manifest_lock.json` was regenerated with `runtime_manifest_hashes.py write`. `check_ir` and `diff_code_literals` pass.
- Also updated: `PHYSICS_EQUATION_VERIFICATION.md` §9C.1 and §9C.14, the `EQ_OPEN_CLOSURE_RUNWAY.md` F07 paragraph (root `docs/`, `docs/v0.3.9-beta/`, `served_docs/`), the `TheoryPaperPage.jsx` screening note and `CHANGELOG.md`.

## Not changed / flagged for later todos

- **Flat breakdown display (flag for `p0-ui-badge-truth`).** `peak_conditions.enhancement_breakdown.screening` still shows the saturated sensitivity display value (1e5), because the saturation override uses the sensitivity log10. The omission is now on the saturation cell (`entered_product: false`, `applied_value: 1.0`), and the product total was always computed with the identity. Showing "screening approximation unavailable" and the exploratory sensitivity separately is Review 03 §3 badge work.
- The `1.5 kT` single-energy proxy (P1-06), the unified evaluator (P0-01, not started) and the screened-WKB harness (M11).
