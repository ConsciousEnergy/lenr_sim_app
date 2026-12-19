# Review 03 P0-04: ULM threshold, log-space channel factor and named power Q, old → new diff note

Review ID: **Review 03 P0-04**. The three-body engine compared the total effective mass m\*/m_e with (m_n − m_p + m_e)/m_e ≈ 3.531, which counts the electron twice. Its sub-threshold Boltzmann factor was clamped at exp(−700).
Markers stay `0.4.3-beta`. `lenr_proved` stays `false`. All five `EQ-OPEN-*` stay OPEN, including EQ-OPEN-EC-01. No claim tier changed. The mass enhancement stays a speculative scenario input (EQ-WL-MASS-01 SPEC; Tennfors 2013 critique cited). No golden or fixture was edited.
The P0-02 `ReactionSpec` and P0-03 density behaviour are unchanged. The three-body `n_p`, `n_d` and `n_e` are computed exactly as on `dev@84b34ae`.

## What this change does

1. **One threshold function.** `app/physics/weak_interaction.py` gains `ulm_mass_threshold()`, computed once as `ULM_MASS_THRESHOLD`, plus `is_ulm_mass_sufficient(β)`. Both are derived from the CODATA masses in scipy, and three callers now use them:
   - `reaction_rate_engine.compute_three_body_rate`;
   - `theories/widom_larsen.py` (`BETA_0_WL_2006` is now an alias);
   - `open_question_details.build_electron_capture_question` (the Q4 row).

   | Field | Value (scipy 1.14.1, CODATA 2018) | Meaning |
   |---|---:|---|
   | `total_mass_ratio` | 2.5309883 | β₀ = (m_n − m_p)/m_e, the threshold on the total m\*/m_e (rest-energy balance m\* + m_p ≥ m_n) |
   | `added_mass_ratio` | 1.5309883 | (m_n − m_p − m_e)/m_e, the same threshold on the added mass (m\* − m_e)/m_e |
   | `rest_energy_deficit_mev` | 0.7823334 | (m_n − m_p − m_e)c². Rounded to keV it is the Lean-pinned `THRESHOLD_ELECTRON_MEV` = 0.782 |

   Review 03 quotes 2.53098857 (CODATA 2022). The 2.8 × 10⁻⁷ difference is the CODATA revision, inside the gate tolerance of 10⁻⁶.
2. **Log value and status instead of the −700 clamp.** `ulm_channel_factor(β, T)` and `boltzmann_ec_factor(T)` return `(log_value, value, status)`:
   - `threshold_met`: β ≥ β₀, so the factor is 1 and its log is 0;
   - `boltzmann_suppressed`: exp(−0.782 MeV/kT) is a normal float;
   - `underflow`: the factor is below the smallest normal float64, and the log is still finite and exact;
   - `exact_zero`: T ≤ 0, so there is no log (`None`, which keeps strict JSON valid).

   Three-body provenance gains `log10_channel_factor`, `channel_factor_status`, `log10_rate_per_m3_s` and `rate_value_status` (`finite`, `underflow` or `exact_zero`). The top-level `rate_status` stays `computed`, because an underflowed rate is a computed value whose float is 0.0, not "not computed".
3. **The fixed 1 MeV cross-section is a labelled scenario assumption.** `WEAK_CROSS_SECTION_SCENARIO_ENERGY_EV = 1e6` with basis `scenario_assumption_fixed_1_MeV`. It appears as:
   - three-body provenance `weak_cross_section_m2`, `weak_cross_section_energy_eV` and `weak_cross_section_energy_basis`;
   - Widom–Larsen observable `weak_cross_section_energy_eV`, an `author_equations_vs_simulator_approximations` entry and a `free_or_fitted_parameters` row.

   The σ value itself is unchanged (1.6851e−48 m²).
4. **Named Q channel for the power falsifier.** The new module `unified_lenr_model/power_q_channel.py` defines two channels. Both `trapped_state` and `three_body` (and `compute_reaction_rate`) take `power_q_channel`, and provenance reports `power_q_channel`, `power_q_MeV` and `power_q_basis` next to the existing `power_density_W_m3` and `unphysical`:

   | Channel | Q (MeV) | Basis | 1 W needs |
   |---|---:|---|---:|
   | `dd_he4_23p8_mev_proxy` (default) | 23.8 | scenario proxy, D + D → ⁴He deposited in the lattice (`reaction_spec.DEPOSITION_DD_HE4_Q_MEV`) | 2.62e11 events/s |
   | `tsc_4d_2he4_47p6_mev` | 47.6 | author hypothesis, Takahashi 4D → 2 ⁴He (`takahashi_tsc.Q_VALUE_4D_MEV`) | 1.31e11 events/s |

   The default keeps the legacy numbers. Choosing the TSC-matched channel for `trapped_state` is left to `p1-tsc-formation-yield-split`. The three-body chain's own n + d Q value is not modelled: either channel is falsifier bookkeeping, not that chain's energy release. An unknown channel raises `ValueError`. The API request does not expose the field yet.

## Old → new values

Method: the same calls on `dev@84b34ae` (#614) and on this branch, using direct engine calls and `docs/v0.4.4-beta/baseline-2026-12-12/seeded_uq_snapshot.py`. The output went to scratch and was **not** written back to `goldens/seeded_uq.json`.

### Three-body (Pd, 380 K, x = 0.9, CR = 10, f_p = 0.1, η = 10⁻⁶)

| m\*/m_e | Old threshold / sufficient | Old rate (m⁻³ s⁻¹) | New threshold / sufficient | New rate | New log10 rate / status |
|---:|---|---:|---|---:|---|
| 2.0 | 3.5309883 / 0 | 6.674087e−295 (clamp floor) | 2.5309883 / 0 | 0.0 | −10371323.17 / `underflow` |
| 2.5309 (below) | 3.5309883 / 0 | 6.674087e−295 | 2.5309883 / 0 | 0.0 | −10371323.17 / `underflow` |
| 2.53098857 (at) | 3.5309883 / 0 | 6.674087e−295 | 2.5309883 / **1** | **6.769073e9** | 9.8305 / `finite` |
| 2.6 | 3.5309883 / 0 | 6.674087e−295 | 2.5309883 / **1** | **6.769073e9** | 9.8305 |
| **3.0** | 3.5309883 / 0 | 6.674087e−295 | 2.5309883 / **1** | **6.769073e9** | 9.8305 |
| 3.531, 4.0 (default) | 3.5309883 / 1 | 6.769073e9 | 2.5309883 / 1 | 6.769073e9 (unchanged) | 9.8305 |

- The channel factor below threshold was 9.859677e−305, i.e. exp(−700), at every T ≤ 1.29e7 K. At 380 K the true log10 factor is −1.0371e7. At 1e7 K (β = 2) the old rate was 1.08e−292 (floor) and the new one is 0.0 (`underflow`). At 1e9 K nothing changes: 1.257566e9, factor 1.145e−4, `boltzmann_suppressed`.
- Power falsifier at β ≥ β₀, default channel: 2.58117e−2 W/m³ (unchanged). With the 4D channel it is 5.16234e−2 W/m³. `unphysical` stays 0.
- The default β = 4 output is identical, so the default `/simulate` and `/export` three-body numbers do not move. Provenance gains the additive fields listed above.

### Trapped-state

The rate, the barrier and all other fields are unchanged. The power falsifier at Pd, 380 K and defaults is 7.94687 W/m³ (D+D 23.8 MeV proxy, unchanged) and 15.89374 W/m³ with `tsc_4d_2he4_47p6_mev`. `unphysical` stays 0. The `_gamow_penetration` exp(−700) clip is not active at any engine geometry: ln P = −195 at fcc, −83 at 25 pm and −167 at 100 pm. It is left to P1-06.

### Widom–Larsen theory module

`mass_sufficient`, the enhancement and all existing observables are unchanged (the module already used 2.531). It gains:
- observables `log10_boltzmann_suppression` (−1.3137e7 at 300 K), `mass_threshold_added_ratio` and `weak_cross_section_energy_eV`;
- provenance `mass_threshold` and `boltzmann_suppression_status` (`underflow` at 300 K).

### Seeded UQ (three_body only; two_body and trapped_state byte-identical)

The prior is m\*/m_e ~ U(2, 8). The share of draws below threshold falls from (3.531 − 2)/6 = 25.5% to (2.531 − 2)/6 = 8.85%. Those draws are now exact float zeros (log preserved in the point path), not values near 1e−298.

| Case | Old p05 / p25 / p50 / p95 | New p05 / p25 / p50 / p95 |
|---|---|---|
| T380, x 0.9, seed 12345 | 3.69e−298 / 2.62e−288 / 1.4993e8 / 1.0878e15 | 0.0 / 3.4360e6 / 3.6128e9 / 2.2465e15 |
| T380, x 0.9, seed 7 | 4.16e−298 / 8.85e−289 / 1.4261e8 / 2.5688e15 | 0.0 / 3.5449e6 / 1.9881e9 / 3.4552e15 |
| T300, x 0.8, seed 12345 | 2.92e−298 / 2.07e−288 / 1.1841e8 / 8.5917e14 | 0.0 / 2.7137e6 / 2.8534e9 / 1.7743e15 |
| T300, x 0.8, seed 7 | 3.29e−298 / 6.99e−289 / 1.1264e8 / 2.0288e15 | 0.0 / 2.7998e6 / 1.5702e9 / 2.7289e15 |

The means move by +3% to +8%. The correlation-based `sensitivity` scores change: for T380/seed 12345, `mass_renormalization` goes 0.964 → 0.875 and `compression_ratio` 0.0009 → 0.072. The reason is that `_first_order_sensitivity` takes log10 of rates clipped at 1e−300, so the exact zeros sit at that floor. That clip, the zero handling and the "sensitivity" label are Review 03 P1-07 and are unchanged here. The reproducer line "ULM `mass_threshold_ratio` 3.5310, `mass_sufficient` 0 at beta = 3" now reads 2.5310 / 1.

## Lean, IR and other surfaces checked

- **Lean `WeakInteraction.lean`:** its only threshold fixture is `threshold_eV = 782000` (the kinetic 0.782 MeV). It is unchanged and still agrees with `THRESHOLD_ELECTRON_MEV` (`test_lean_python_agreement.py`). There is no β₀ fixture there.
- **Lean `NBody.ulmApplicable`:** gates at 253 hundredths, and ⌊100·β₀⌋ = 253, so any β ≥ β₀ is ULM-applicable in Lean. The Lean gate is the conservative floor of the Python threshold (new test).
- **Lean `RateBudget.channelLog10CapNonUlm = −304`:** unchanged. Only its docstring changed. The true factor, now carried by the engine, is at most 10⁻³⁰⁴ for T ≤ 1.29e7 K. `test_rate_cap_bounds_agreement.py` previously took log10 of the clamped float rate. It now reads `log10_channel_factor` and `log10_rate_per_m3_s`, and the bound it checks (< −266) is the same.
- **IR `EQ-RATE-CAP-NC-02.yaml`:** the notes wording was changed, which changes `equation_ir_hash`. `app/data/runtime_manifest_lock.json` was regenerated with `runtime_manifest_hashes.py write`. `check_ir`, `check_typed_proxies` and `diff_code_literals` pass. `lake` was not run locally (docstring-only change); CI builds it.
- **Theory cards / workbench (`workbench_enrichment.py`) and `models/widom_larsen.html`:** they already state β₀ ≈ 2.531, so they are unchanged.
- **Q4 row (`open_question_details`):** same value, now from the shared function. `mass_threshold_source` names it.
- **Export:** additive provenance fields only. `contract_version` and `lenr-run-export-v1` are unchanged. A new API test checks the fields inside the `/export` envelope.

## Test gates

- `test_review03_implementation_gates.py`: the four `p0-r3-04-ulm-threshold-log-status` strict xfails (engine threshold ratio; `mass_sufficient` at, above and at β = 3) now XPASS'd on the engine, so their markers were removed. The P0-05 screening xfails are untouched.
- New `test_review03_ulm_threshold.py` covers:
  - the shared threshold against the independent reference, with total, added and deficit;
  - engine, Widom–Larsen and Q4 agreement below, at and above β₀ and at β = 3;
  - the Lean floor;
  - the log10 factor equal to −E_th/(kT ln 10), with `underflow`, `boltzmann_suppressed` and `exact_zero` statuses and log10 rate consistency;
  - removal of the exp(−700) floor;
  - strict-JSON output;
  - the σ label;
  - both Q channels in both modes (the 4D falsifier is 2× the proxy, and events/W match Review 03 §4);
  - rejection of an unknown channel;
  - the honesty locks.
- `test_rate_engine_api.py`: the three-body `/export` envelope carries the threshold, channel status, Q channel and σ label.

## Not changed / flagged for later todos

- **Widom–Larsen neutron production (flag).** `calculate_neutron_formation_rate` multiplies by exp(−0.782 MeV/kT) even when β ≥ β₀. At room temperature this makes `neutron_production_rate` = 0 and the enhancement 1, whereas the engine's three-body path sets the channel factor to 1 above threshold. The two speculative paths therefore disagree on what "threshold met" does. This change does not alter it (a rate-law change, not the threshold). It belongs with P0-01 (unified evaluator) or P1-06.
- P0-05 screening fields, the P0-01 unified evaluator, P1-06 typed log-rates beyond this channel, and the P1-07 UQ clip and labels.
- The trapped-state Q default, the formation-rate split and the TSC Q choice (`p1-tsc-formation-yield-split`).
