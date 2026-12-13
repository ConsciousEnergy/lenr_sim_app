# Review 03 P0-03: separate host-site, electron and interstitial densities, old → new diff note

Review ID: **Review 03 P0-03** (densities divided electrons by Z; about 46× too low for Pd; the same helper fed `trapped_state` `n_sites`).
Markers stay `0.4.3-beta`. `lenr_proved` stays `false`. All `EQ-OPEN-*` stay OPEN. No claim tier changed. No golden or fixture was edited.
The P0-02 `ReactionSpec` behaviour is unchanged: the channel, μ, η and the pair-density formula n1·n2/(1+δ12) are the same, and only the populations fed into them change.

## What this change does

1. Adds `unified_lenr_model/host_densities.py`. `compute_host_densities` returns a frozen `HostDensities` holding four separate densities:

   | Field | Meaning | Source |
   |---|---|---|
   | `host_site_density_m3` | host formula units per m³ (the denominator of the loading ratio x) | the material's own crystal structure: formula units per conventional cell / cell volume |
   | `mobile_electron_density_m3` | conduction electrons used for screening and electron-capture bookkeeping | the host entry's existing `electron_density` (value unchanged, model input) |
   | `total_electron_density_m3` | every electron of the neutral loaded solid | electrons_per_formula_unit · n_host + Z_reactant · n_interstitial |
   | `occupied_interstitial_density_m3` | loaded H/D per m³ | x · f_active · n_host |

   Every site density is cross-checked against the bulk value ρ·N_A/M, with tolerance 2% (`site_density_cross_check`).
2. `MaterialProperties` gains `crystal_structure`, `lattice_constant_c`, `mass_density_kg_m3` and `electrons_per_formula_unit`. All four are optional, so existing constructors still work. There is **no fcc default**:

   | Host | Structure | Formula units / cell | n_host (crystal) m⁻³ | ρ·N_A/M m⁻³ | Rel. diff |
   |---|---|---:|---:|---:|---:|
   | Pd | fcc, a = 3.89 Å | 4 | 6.7953e28 | 6.8036e28 | −0.12% |
   | Ni | fcc, a = 3.52 Å | 4 | 9.1713e28 | 9.1404e28 | +0.34% |
   | Ti | hcp, a = 2.95, c = 4.68 Å | 2 | 5.6703e28 | 5.6686e28 | +0.03% |
   | Li | bcc, a = 3.51 Å | 2 | 4.6250e28 | 4.6338e28 | −0.19% |
   | Graphite | AB hexagonal, a = 2.46, c = 6.71 Å | 4 | 1.1375e29 | 1.1331e29 | +0.38% |
   | 3C-SiC | zincblende, a = 4.36 Å (formula units) | 4 | 4.8261e28 | 4.8207e28 | +0.11% |
   | Zr | hcp, a = 3.23, c = 5.15 Å | 2 | 4.2982e28 | 4.3042e28 | −0.14% |
   | Constantan | fcc, a = 3.58 Å (model assumption) | 4 | 8.7179e28 | 8.7548e28 | −0.42% |

   A host with no tabulated structure falls back to ρ·N_A/M (`site_density_source = bulk_density_rho_NA_over_M`). With neither, the density is `None`. In that case the two-body, trapped-state and three-body rates are 0.0 with `rate_status = population_unknown`, meaning "not computed", never a computed zero. `generic()` stays a labelled Pd proxy.
3. **Constantan `atomic_mass` 63.5 → 61.22 g/mol.** The cross-check found that 63.5 is copper's molar mass. Cu55Ni44Mn1 (wt %) has 1/Σ(w_i/M_i) = 61.22 g/mol. With 63.5 the ρ·N_A/M check was off by 3.3%; with 61.22 it is off by 0.4%. Nothing else in the app reads host `atomic_mass`.
4. `SimulationConfig` gains `lattice_expansion_ratio` (1.0), `porosity` (0.0) and `active_fraction` (1.0), plus `host_densities()`. Defaults are the identity, so the baseline is the ideal unloaded crystal:
   - **Lattice expansion:** isotropic a_loaded/a. n_host scales by ratio⁻³. For example, β-PdH_x has a ≈ 4.02–4.03 Å (ratio ≈ 1.035, n_host × ≈ 0.90). This is an example, not a default.
   - **Porosity φ:** per-sample-volume densities scale by (1 − φ).
   - **Active fraction:** the loaded fraction of host sites, with `loading_ratio` read as the local x. Keep it at 1 when x is a sample average, so the dilution is not counted twice.

   Out-of-range values raise `ValueError`. The API does not expose these fields yet.
5. `reaction_identity.loaded_number_density_m3` and `reaction_rate_engine._reactant_number_density` no longer compute `electron_density / Z`. They return the occupied-interstitial density. The trapped-state `n_sites = 0.5 · n_interstitial` and the three-body `n_p` and `n_d` follow. The three-body `n_e` is still the mobile-electron density.
6. Additive fields:
   - `reaction_spec.densities`, the full `HostDensities` block, in `/simulate`, `/bubble-lattice`, `/export` and `reaction_rate_engine.rate.reaction`;
   - `trapped_state.provenance.occupied_interstitial_density_m3`.

   `reaction_spec.populations.*.source` now names the interstitial formula. `contract_version` and `lenr-run-export-v1` are unchanged.

## Old → new values

Method: the same calls on `dev@c64ac51` (#613) and on this branch. The scripts are `docs/v0.4.4-beta/baseline-2026-12-12/review03_reproducer.py` and `seeded_uq_snapshot.py`, plus direct engine calls. `goldens/seeded_uq.json` was regenerated into a scratch file and **not** written back.

### Densities (×≈46 for Pd; host-dependent, because the old error was ÷Z)

| Host (x = 0.9) | Old n_D = n_e/Z·x | New n_D = n_host·x | Density × | n² (two-body) × |
|---|---:|---:|---:|---:|
| **Pd** | 1.3304e27 | 6.1158e28 | **45.97** | **2113.10** |
| Ni | 2.9250e27 | 8.2542e28 | 28.22 | 796.34 |
| Ti | 2.3318e27 | 5.1033e28 | 21.89 | 478.98 |
| Li | 1.4100e28 | 4.1625e28 | 2.95 | 8.71 |
| Graphite | 1.6950e28 | 1.0237e29 | 6.04 | 36.48 |
| 3C-SiC | 6.1714e27 | 4.3435e28 | 7.04 | 49.54 |
| Zr | 9.6750e26 | 3.8684e28 | 39.98 | 1598.66 |
| Constantan | 2.6069e27 | 7.8461e28 | 30.10 | 905.86 |

The Review 03 figures ≈46× and ≈2,113× apply to Pd: 6.7953e28 / (6.8e28/46) = 45.97, and 45.97² = 2113.1.

### Two-body (∝ n²)

| Output | Old | New |
|---|---:|---:|
| `calculate_reaction_rate`, Pd-D, T = 1e7 K, f = 1 | 5.077572e18 | 1.072942e22 |
| `calculate_reaction_rate`, Ni-D, T = 1e7 K, f = 1 | 2.454260e19 | 1.954420e22 |
| Reproducer, shift 0.8 keV | 3.7769782935409e17 | 7.98113582081672e20 |
| Reproducer UQ (two_body, 256 draws, seed 12345) p05 / p50 / p95 | 1.1601e22 / 3.0194e29 / 1.2277e31 | 2.4515e25 / 6.3803e32 / 2.5943e34 |
| Reproducer two-body diagnostic path (300 K) | 0.0 | 0.0 (Gamow underflow, unchanged) |

Seeded UQ, two_body, all four entries: every rate statistic is ×2113.1008. The sensitivities are unchanged.

### Trapped-state (∝ n, P0-03 propagates through `n_sites`)

| Output (Pd, 380 K, x = 0.9, defaults) | Old | New |
|---|---:|---:|
| `n_sites_m3` | 6.652174e26 | 3.057903e28 |
| rate (m⁻³ s⁻¹) | 4.533657e10 | 2.084053e12 |
| power-density falsifier (D+D 23.8 MeV proxy) | 0.173 W/m³ | 7.95 W/m³ (`unphysical` = 0) |
| rate, `geometry_mode = fcc_tetrahedral` | 9.574835e-39 | 4.401406e-37 |
| implied formation rate n_sites·P_occ/τ (Review 03 §5.2) | 6.65e46 | 3.06e48 m⁻³ s⁻¹ |

Seeded UQ, trapped_state: every rate statistic is ×45.9685. The sensitivities are unchanged.

### Three-body (∝ n_p, so ∝ n)

The rate, `n_p` and `n_d` are each ×45.9685; `n_e` is unchanged at 6.8e29. At Pd, 380 K and default β = 4 the rate goes from 1.472547e8 to 6.769073e9 m⁻³ s⁻¹.

In seeded UQ every rate statistic is ×45.9685. The correlation-based `sensitivity` indices shift, for example compression_ratio 5.7e-4 → 9.1e-4 and the others by under 3%. The reason is that `_first_order_sensitivity` takes log10 of rates clipped at 1e-300, and the ×46 moves some sub-threshold draws above that floor. That clip is Review 03 P1-07 territory and is unchanged here.

### Q3 closure demand (EQ-WH-CAP-01 scenario table), a recorded outcome that changes

`open_questions.working_hypothesis.q3.closure_demand` uses the engine's `n_sites`. At R_obs = 2.62e17 m⁻³ s⁻¹ (1 W/cm³ of D+D → ⁴He):

| Field | Old | New |
|---|---:|---:|
| `n_sites_per_m3` | 6.652e26 | 3.058e28 |
| `required_product` (s⁻¹) | 5.784e26 (> cap 1e26) | 1.258e25 (< cap 1e26) |
| `engine_cap.trap_25pm.r_max_per_m3_s` | 4.53e16 (≈5.8× short) | 2.08e18 (≈7.9× above) |
| `engine_cap.trap_25pm.crosses` | `false` | **`true`** |
| `engine_cap.fcc_tetrahedral.r_max_per_m3_s` | 9.6e-33 | 4.4e-31 (`crosses` stays `false`, ≈48 decades short) |
| grid max log10(R_mode/R_obs) at C_lin = 1 | −7.36 | −5.70 |
| `n_sites_convention` | "0.5 * (electron_density / Z) * loading" | "0.5 * host_site_density * loading …" |

**How to read this.** `engine_cap` sets every free factor at its ceiling: P_occ = f_nuc = 1, C_lin = 10⁶, τ = 10⁻²⁰ s, and a 25 pm trap. All of these are model assumptions (RR-006). Before the fix, the defective density made that ceiling fall short, which looked like the caps alone excluded 1 W/cm³ at 25 pm. With the correct site count the caps no longer exclude it. That removes a false exclusion. It is not evidence of closure.

Lean already says so: `trapped_25pm_caps_do_not_certify_non_closure` in `RateBudget.lean`, and EQ-WH-CAP-01 is generic in N_sites. Every status stays OPEN: `wh.status`, q1, q2 and q3. `lenr_proved` and `discharges_eq_open` stay false. EQ-OPEN-RATE-01 stays OPEN.

Three tests recorded the old outcome and were updated, with the reason stated in place: `test_wh_bounds.py` (2) and `test_open_questions_hypothesis_invariants.py` (1). Every OPEN / `lenr_proved` assertion in them is kept.

`frontend/tests/fixtures/open_questions_wh_v2.json` is a static render fixture and was not edited. Its `n_sites_convention` string and Q3 numbers still show the pre-P0-03 payload. No UI component reads the density fields, so the UI code is unchanged.

### Unchanged

- Screening, the double-layer potential and every other consumer of the mobile `electron_density`, whose values are unchanged.
- The ULM threshold (P0-04), the screening fields (P0-05) and the UQ model (P0-01).
- The Lean anchors: the new `n_sites` = 10^28.49 lies inside `[sitesLog10Floor = 26, sitesLog10Cap = 29]`. Only the `sitesLog10Floor` docstring was updated.

## Test gates

- `test_review03_implementation_gates.py`: the three `p0-r3-03-densities` strict xfails are now real passes, and the markers were removed:
  - fcc 4/a³;
  - ρ·N_A/M;
  - doubling mobile electrons leaves the host count and the two-body rate unchanged.
- `test_reaction_rate_engine.py::test_two_body_rate_uses_independent_pair_density`: the strict xfail is now a pass. The independent n_D²/2 · σv̄ with n_D = (4/a³)·x matches to 1e-3.
- New `test_review03_densities.py`:
  - each host's own structure, written out independently;
  - the ρ·N_A/M cross-check for all eight hosts;
  - bcc and hcp are not given 4/a³;
  - the four densities are separate;
  - doubling mobile electrons leaves sites, interstitials, total electrons, `n_sites` and `n_d` unchanged while `n_e` doubles;
  - lattice expansion, porosity and active fraction;
  - rejection of invalid values;
  - the bulk fallback;
  - the unknown-density statuses;
  - the export block.

## Assumptions and edge cases

- Lattice constants are room-temperature values for the unloaded metal. Loading expansion is opt-in (`lattice_expansion_ratio`), not modelled from x.
- Host "sites" are formula units. For SiC that is one Si–C pair (20 electrons), consistent with `atomic_mass` = 40.1. For constantan, electrons per atom are an atom-fraction mean (28.50), which is a model assumption.
- The mobile-electron values are the pre-existing entries, roughly one conduction electron per host atom. This change does not validate them; they need condensed-matter review before any screening claim relies on them.
- `n_sites = 0.5·n_interstitial` and τ = 10⁻²⁰ s are unchanged model assumptions. The Q_tsc split is `p1-tsc-formation-yield-split`.
