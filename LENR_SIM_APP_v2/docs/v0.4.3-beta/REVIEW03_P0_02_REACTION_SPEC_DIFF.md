# Review 03 P0-02: immutable ReactionSpec, old → new diff note

Review ID: **Review 03 P0-02** (reaction identity: host vs loaded isotope, one derivation of μ, η and pair density, typed channel status).
Markers stay `0.4.3-beta`. `lenr_proved` stays `false`. All `EQ-OPEN-*` stay OPEN. No claim tier changed. No golden or fixture was edited.

## What this change does

1. Adds `unified_lenr_model/reaction_spec.py`, which defines a frozen `ReactionSpec` (schema `reaction-spec-v1`). Each spec holds:
   - projectile and target nuclides, with Z and mass;
   - the mass convention (`neutral_atom_amu`; D = 2.01410177811 u, the value σ(E) in `nuclear_force_coupling` already used, and H-1 = 1.00782503223 u from AME2020);
   - the branch, the S-factor source and its declared energy range, Q, and the deposition model.

   The spec derives the reduced mass μ = m1·m2/(m1+m2), the Sommerfeld parameter η = Z1·Z2·α·√(μc²/2E) and the pair density n1·n2/(1+δ12). Every caller now gets these three values from this one place.
2. Adds `unified_lenr_model/reaction_identity.py`. A `ReactionIdentity` keeps the **host** and the **loaded isotope** separate. Only the loaded isotope selects the channel; the host only sets the number density. The populations carry a status, and an unknown inventory is `None` rather than `0`.
3. Typed channel status (`rate_status`):

   | Loaded isotope | Primary channel | `rate_status` |
   |---|---|---|
   | D | `D(d,n)He3` | `computed` |
   | H / protium / proton | `p(p,e+nu)d` | `unsupported_channel` (no tabulated S-factor; the rate is not computed) |
   | (secondary, H-loaded) | `p(d,gamma)He3` | `population_unknown` (the D inventory of an H-loaded host is not specified) |
   | unrecognised label | `unresolved` | `loaded_isotope_unknown` (the API already rejects such labels with HTTP 400) |

4. `cross_sections.py`: the `reactant.name == "deuterium" else p(d,gamma)` fallback is removed. The rate is `identity.pair_density · σ(E; spec kinematics) · v̄(μ_spec) · f`, and it is 0.0 (not computed) whenever `rate_status != computed`.
5. `screening_kernel.py`: `compute_screening_enhancement(..., reaction=spec)` takes Z1, Z2 and μ from the spec. Every report now says where the pair came from, in `reaction_source`:
   - `reaction_spec`;
   - `explicit_arguments`;
   - `legacy_default_dd`, for calls with no arguments, which behave exactly as before.

   The bubble-lattice route, its timeline, the WebSocket stream and the legacy `calculate_electron_screening` all pass the run's spec.
6. `reaction_rate_engine.compute_two_body_rate` attaches `rate_status` and the full `reaction` identity. When a channel is not computed, two-body UQ returns `{"status": "unavailable", "reason": <rate_status>}` instead of an interval of placeholder zeros.

## Old → new values on existing outputs

Method: the same requests and calls were run on `dev@07203b2` (#610) and on this branch.

### D + D: v̄ now uses the same deuteron mass as σ(E)

The thermal speed used μ = 1.007 u, built from the 2.014 u table value, while σ(E) used 2.01410177811 u. Both now use the spec's neutral-atom mass. As a result, every D + D two-body rate changes by the uniform factor √(2.014 / 2.01410177811) = **0.99997473** (−2.53e−5):

| Output | Old | New |
|---|---:|---:|
| `calculate_reaction_rate`, Pd-D, T = 1e7 K, f = 1 | 5.077700098642151e18 | 5.077571801935951e18 |
| `calculate_reaction_rate`, Ni-D, T = 1e7 K, f = 1 | 2.454322375209272e19 | 2.4542603625912406e19 |
| Reproducer, shift 0.8 keV | 3.77707372771561e17 | 3.7769782935409e17 |
| Reproducer UQ (two_body, 256 draws, seed 12345) p05 / p50 / p95 | 1.1602e22 / 3.0195e29 / 1.2277e31 | 1.1601e22 / 3.0194e29 / 1.2277e31 |

`goldens/seeded_uq.json` regenerated into a scratch file, **not** written back: every two_body entry (both seeds, both cases) changes by exactly the ratio 0.9999747333; the Sobol sensitivities change only at 1e−16. The three_body and trapped_state entries are byte-identical. The reproducer's two-body diagnostic path (0.0), its densities, ULM and screening lines are unchanged.

### H-loaded hosts: no longer reported as p(d,γ)

Old behaviour for any non-deuterium reactant:
- the channel was `p(d,gamma)He3`;
- the density was the identical-pair density n²/2, applied to a p + d pair;
- v̄ and the screening η used μ = m_H/2;
- σ used the p-d μ.

That is three different reduced masses for one rate, with a deuterium population nobody specified. Now the channel is `p(p,e+nu)d`, and its rate is not computed:

| Output | Old | New |
|---|---:|---:|
| `calculate_reaction_rate`, Ni-H, T = 1e7 K, f = 1 | 5.392497752804867e16 | 0.0 (`rate_status = unsupported_channel`) |
| `calculate_reaction_rate`, Pd-H, T = 1e7 K, f = 1 | 1.1156434316828538e16 | 0.0 (`unsupported_channel`) |
| `/simulate` graphite + hydrogen, `include_uncertainty` | credible interval (of p(d,γ)) | `uncertainty.status = unavailable`, `reason = unsupported_channel` |

The legacy `UnifiedLENRModel` excess heat follows the rate, so it is 0 for H-loaded runs. Read `reaction_spec.rate_status` before using that 0: it means "not computed", not "measured zero".

`tests/test_integration/test_iccf27_host_contract.py` asserted a credible interval for the graphite + hydrogen case. That interval came from the wrong channel, so the assertion now checks the typed `unavailable` status and the `p(p,e+nu)d` identity. This is an intended behaviour change, not a golden update.

### Bubble-lattice screening diagnostics

The screening kernel used the D + D pair (μ = 1.007 u) for every system. It now uses the run's spec. The reporting ceiling saturates `peak_enhancement`, the screening breakdown (1e5) and the rate (0.0 at these conditions), so **none of those changed**. Only the diagnostic fields move:

| Request (`/bubble-lattice`, 2 cycles) | Field | Old | New |
|---|---|---:|---:|
| Pd-D (R0 = 10 µm, 1.5 bar, 20 kHz, loading 0.9) | `mechanism_provenance.screening.sommerfeld_parameter` | 712.926715225929 | 712.9447289838618 |
| | `…log10_enhancement_raw` | 15836113.10 | 15836513.24 |
| Ni-H (same bubble, loading 0.85) | `…sommerfeld_parameter` | 712.926715225929 | 504.32178266467673 (× √(μ_pp/1.007) = 0.7074) |
| | `…log10_enhancement_raw` | 9897570.69 | 7001505.75 |

### Additive fields (no existing value changes)

- `SimulationResponse.reaction_spec` and `BubbleLatticeResponse.reaction_spec` contain the identity block:
  - host, requested reactant, loaded isotope, `channel_selected_by = loaded_isotope`, `reaction_id` and `rate_status`;
  - the spec, the populations and the pair density with its formula;
  - the secondary channels.

  The block is also carried through `/export` in `results.reaction_spec` (`lenr-run-export-v1`).
- `reaction_rate_engine.rate.rate_status` and `.reaction`.
- `mechanism_provenance.screening.reaction_id`, `.reaction_source` and `.reduced_mass_amu`.
- `enhancement_timeline[].reaction_id` and `physics_update.reaction_id` (WebSocket).
- UI changes:
  - the scenario-reference panel shows the reaction identity (`data-testid="reaction-identity"`);
  - the timeline CSV gains `Reactant`, `Loaded Isotope`, `Reaction` and `Rate Status` header lines and a `reaction_id` column;
  - the rate panel shows "Rate not computed: <rate_status>" instead of a zero point estimate.

`contract_version` and `lenr-run-export-v1` are unchanged.

## Round trip

Pd-D → Ni-H → Pd-D is tested through:
- `/bubble-lattice`: identity, timeline, screening provenance, rate;
- `/export`;
- the WebSocket frames;
- the page: payload and display;
- the CSV builder.

The two Pd-D runs are identical in each case (`test_review03_reaction_spec_roundtrip.py`, `UnifiedTheoryPage.reactionRoundTrip.test.jsx`, `timelineCsvExport.test.js`).

## Not in this change

- P0-03 densities: the engine still uses n_e/Z × loading.
- P0-04 threshold, P0-05 screening model, and the unified evaluator.
- The `/simulate`, `/mechanisms`, `/instant` and Parkhomov reactant mapping used for transmutation-database matching.
- A p + p S-factor. Adding one would let protium rates be computed, but it needs a cited weak-interaction S(E) and its energy range.

## Assumptions and edge cases

- Masses are neutral-atom AME values. The spec states this convention; using nuclear masses changes μ by about m_e/m_D ≈ 2.7e−4 (tested).
- `sommerfeld_parameter` rejects E ≤ 0 and non-finite E rather than returning 0 or ∞.
- `pair_density_m3` returns `None` when either population is unknown. Callers must not substitute 0.
- `s_factor_energy_range_kev = None` means the source does not declare a range. It does not mean the S-factor is valid at all energies.
