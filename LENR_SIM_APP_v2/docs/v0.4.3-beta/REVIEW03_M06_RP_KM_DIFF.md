# Review 03 M06: Rayleigh-Plesset vs Keller-Miksis, old → new diff note

Review ID: **Review 03 §3 / M06** (Dynamics, RP/KM comparison: matched inputs and convergence table).
Markers stay `0.4.3-beta`. `lenr_proved` stays `false`. All `EQ-OPEN-*` stay OPEN. No golden or fixture was edited.

## What this change does

1. Adds `app/physics_engine/rp_km_comparison.py` and `app/physics_engine/collapse_extrema.py`. They run RP and KM from one set of inputs (only `bubble_dynamics_mode` differs, checked as `inputs_identical`). Each model is run at three step/tolerance levels. The comparison reports:
   - minimum and maximum radius, peak inward and outward wall velocity, peak wall speed, peak Mach, wall velocity at minimum radius, collapse time and the mechanical energy residual;
   - each extremum with **its own time**, taken from the integrator's steps and dense output rather than the output grid;
   - the relative change between refinement levels.
2. Reports the production (`simulate_collapse`) extrema next to the resolved ones, so the gap between them is visible.
3. Shows whether the route's RP → KM auto-switch (peak Mach ≥ 0.3) would flip once the extrema are resolved.
4. Integrates the bubble-lattice mechanism enhancement of both models over **one shared timeline**. That timeline is the union of both models' integrator steps and event times.
5. Separates **simulated duration**, **event times** and **animation time** (`time_basis`).
6. Fixes the KG-RP time basis and returns the KG-RP locking block as a **separate scenario with its own inputs**.

The API exposes the comparison only on request, through `include_dynamics_comparison: true` on `POST /api/unified/bubble-lattice`, which adds about 4–5 s.

## Old → new values on existing outputs

Method: the same four `/api/unified/bubble-lattice` requests (default, Pd-D review, Ni-H review, Pd-D with 1 cycle) were run on `dev@484936a` and on this branch, and every field was compared. The integrated trajectories, every value in `collapse_results`, the peak conditions, the enhancement timeline and the rate were **bitwise unchanged**: a SHA-256 over the trajectories, the 50 timeline instants and the phase conditions matched for both models in both scenarios. Only the fields below changed.

### KG-RP block (`reaction_rate_engine.kgrp`): time-basis fix

The 50-point enhancement timeline spans the whole simulated duration (`num_cycles` drive periods), but the KG-RP block mapped it onto **one** drive period. That multiplied the collapse frequency and wall speed by `num_cycles`. The block also used a 1500 m/s sound speed, while the solver used the request's 1481 m/s.

| Request | Field | Old | New |
|---|---|---:|---:|
| Default / Pd-D (2 cycles, 20 kHz) | `collapse_frequency_hz` | 19,600 | 9,800 |
| | `locking_ratio` | 0.98 | 0.49 |
| | `nearest_integer_harmonic` | 1 | 0 |
| | `detuning` | 0.02 | 1.0 (sentinel when no n ≥ 1 is near) |
| | `is_locked` | **true** | **false** |
| | `mach_invariant` | 0.01551 | 0.00785 |
| Ni-H (2 cycles, 25 kHz, KM) | `collapse_frequency_hz` | 49,000 | 24,500 |
| | `locking_ratio` | 1.96 | 0.98 |
| | `nearest_integer_harmonic` | 2 | 1 |
| | `detuning` | 0.04 | 0.02 |
| | `is_locked` | true | true |
| | `mach_invariant` | 0.03031 | 0.01535 |
| Pd-D, 1 cycle | `mach_invariant` | 0.003428 | 0.003472 (sound speed 1500 → 1481 m/s only) |

`compression_invariant` is unchanged, because max/min radius does not depend on the time mapping. New additive keys on the block are `scenario`, `inputs` (drive frequency, simulated duration, sound speed, sample count, trace source) and `not_main_solver_extrema`.

### Downstream: open-question oracle (default and Pd-D requests only)

`kgrp_locked` feeds `decision_oracle`. With the corrected time basis the Pd-D KG-RP block is no longer "locked", so the phonon/KG-RP hypothesis loses its locking evidence bonus:

| Field | Old | New |
|---|---:|---:|
| `open_questions.determination.oracle_b.hypotheses[3].log_evidence` | −1.0 | −1.5 |
| `…hypotheses[3].log10_bayes_vs_null` | −0.651 | −0.869 |
| `…hypotheses[3].log10_bayes_vs_two_body` | 39.566 | 39.349 |
| `…hypotheses[3].posterior`, `how.mechanism_paths[1].posterior` | 6.19e−301 | 3.75e−301 |
| `…oracle_b.bayes_factor_phonon_vs_two_body` | 3.68e39 | 2.23e39 |

Ni-H is unaffected because it stays locked (now 1:1 rather than 2:1). No `EQ-OPEN-*` status changes.

### Additive fields (no existing value changes)

- `collapse_results.bubble_dynamics`: `peak_wall_speed_time_s`, `collapse_time_s` and `extrema_basis: "output_grid_samples"`. `peak_mach` now has a stated time; it was previously reported without one, next to a minimum radius from a different instant.
- `collapse_results.time_basis`: `simulated_duration_s`, `drive_period_s`, `num_cycles`, `collapse_event_time_s`, `peak_wall_speed_time_s`, the enhancement-timeline basis and the animation-time note.
- `dynamics_comparison`: `{}` unless requested.

## Matched-input comparison (new diagnostic; production values unchanged)

The refinement levels are: coarse (rtol 1e−6, max step = period/200), medium (rtol 1e−8, the production rtol, period/2000) and fine (rtol 1e−10, period/8000). The integrator is LSODA. Values come from the fine level, and every extremum has its own time.

### Pd-D (300 K, loading 0.90, 1.5 bar, 20 kHz, R₀ 10 µm): review table row "RP"

| Quantity | Production RP (output grid) | Resolved RP | Resolved KM |
|---|---:|---:|---:|
| Minimum radius | 8.2052 µm @ 12.064 µs | 0.0765 µm @ 65.5439 µs | 0.6466 µm @ 56.5579 µs |
| Peak wall speed | 324.3 m/s @ 65.533 µs | 1.446e5 m/s @ 65.5439 µs | 2,500 m/s @ 56.5578 µs |
| Peak Mach (c = 1481 m/s) | 0.219 | 97.7 | 1.69 |
| Speed peak precedes minimum by | (different collapse) | 0.24 ps | 171 ps |
| Maximum radius | | 177.73 µm @ 100.00 µs | 89.76 µm @ 100.00 µs |
| Energy residual (coarse → fine) | | 5.4e−5 → 9.4e−7 | 0.566 at every level (radiation, see below) |
| Finest-level relative change, all metrics | | ≤ 1.2e−5 | ≤ 3.3e−7 |
| Validity at its own resolved Mach | | outside RP validity | outside KM validity (assumed limit Mach 1) |

The RP → KM switch decision is **not stable**. The production RP Mach of 0.219 is below 0.3, so the route does not switch, but the resolved RP Mach of 97.7 would switch.

On the synchronized timeline (11,406 shared instants, medium level), the time-averaged mechanism enhancement is 8.71 for RP and 12.81 for KM, so the ratio of KM to RP integrals is 1.47. RP reaches the 1e5 display cap (first at 56.495 µs). KM peaks at 3.41e4 @ 56.558 µs.

### Ni-H (500 K, loading 0.85, 2 bar, 25 kHz, R₀ 8.3 µm): review table row "KM"

| Quantity | Production KM (output grid) | Resolved KM | Resolved RP |
|---|---:|---:|---:|
| Minimum radius | 2.5476 µm @ 51.303 µs | 0.4002 µm @ 49.5136 µs | 0.0142 µm @ 49.4575 µs |
| Peak wall speed | 491.6 m/s @ 49.505 µs | 5,146 m/s @ 49.5135 µs | 3.66e6 m/s @ 49.4575 µs |
| Peak Mach | 0.332 | 3.47 | 2,470 |
| Maximum radius | | 115.99 µm @ 42.55 µs | 195.83 µm @ 80.00 µs |
| Energy residual (fine) | | 0.688 (radiation) | 5.3e−6 |
| Finest-level relative change | | ≤ 1.8e−7 | ≤ 5.1e−6 |

The switch decision is stable here: production RP Mach is 0.367, already above 0.3. The KM/RP enhancement-integral ratio is 1.37.

## Findings for the coordinator and Diadon (not fixed here)

1. **The production minimum radius is set by output sampling, not by the integrator.** `simulate_collapse` takes extrema over a fixed grid of 1000 points per cycle. Each model's sharp collapse falls between samples, so the reported minimum is a slow-oscillation trough:
   - Pd-D RP: 8.21 µm @ 12 µs, against a resolved 0.077 µm @ 65.5 µs;
   - Ni-H KM: 2.55 µm, against a resolved 0.40 µm.

   Peak temperature, pressure, field, enhancement and the auto-switch all derive from these values. Correcting them is a large numeric change to every bubble-lattice output and golden. It waits for `p0-baseline-freeze` and the `decide-fixture-rebaseline` decision, and is not done in this PR.
2. **At their own resolved peak Mach, both models leave their validity band in both review scenarios.** RP reaches Mach 98–2,470; KM reaches 1.7–3.5. Taking the hard-core gas law, KM radiation damping and a Mach < 1 KM limit as given, neither incompressible nor first-order compressible dynamics is admissible at the resolved collapse. A higher-order or full-compressible model would be needed for a physical peak.
3. **The KG-RP classifier only counts n:1 locks with n ≥ 1.** After the time-basis fix, Pd-D sits at a locking ratio of 0.49 (a 1:2 subharmonic), which is reported as unlocked with detuning 1.0. Whether subharmonic locking should count is a scientific decision for the KG-RP owner, not a solver fix.

## Assumptions and limits

- **KM validity bands** (valid below Mach 0.3, marginal from 0.3 to 1, outside from Mach 1) are a model assumption, not a cited bound. The RP bands reuse the engine's 0.01 / 0.1 compressibility thresholds.
- **Energy residual.** For RP, `d/dt(2πρR³Ṙ²) = 4πR²Ṙ(p_B − p_∞)` is exact, so the residual is integration plus quadrature error. KM radiates acoustic energy, which this balance omits, so its residual is a radiation-plus-error budget, not an accuracy check.
- **Synchronized enhancement integral.** It uses the capped `total` of the bubble-lattice breakdown at the adiabatic conditions for each instant's radius. It is a relative exposure on a base rate, not an event count or a predicted yield.
- **Animation time.** The client plays `normalized_time` ∈ [0, 1] over `simulated_duration_s`, slowed; animation seconds are not physical seconds. Two 20 kHz cycles span 100 µs.

## Reproduce

```bash
cd LENR_SIM_APP_v2/backend
python -m pytest tests/test_physics/test_rp_km_comparison.py tests/test_integration/test_rp_km_comparison_api.py -q
python -c "from app.physics_engine.rp_km_comparison import compare_rp_km; import json; print(json.dumps(compare_rp_km()['solver_switch'], indent=2))"
```
