# Baseline freeze 2026-12-28 (v0.4.4-beta finalization)

Frozen on tip-dev `3327559b1cc649e4947070a766923bc1c0cebfe2` (markers `0.4.4-beta`). No production code or physics changed. `lenr_proved` stays false and all five `EQ-OPEN-*` rows stay OPEN.

The goldens in `../baseline-2026-12-12/` remain the numeric reference. This snapshot separates changes made by the finalization from earlier drift.

## Files

| File | Contents |
|---|---|
| `reference_contract.json` | Target run record, typed `quantity_results` block, event ledger, planned interfaces, model choices, and six reference cases |
| `before_fix_snapshot.json` | Reference cases, five comparison conditions, data coverage, and experiment coverage at the frozen revision |
| `before_fix_snapshot.py` | Regenerates the snapshot |
| `acceptance_cases.json` | The 34 review acceptance cases, unchanged |
| `acceptance_status.json` | State of each case on the frozen revision and the work item that owns it |

Regenerate the snapshot from `LENR_SIM_APP_v2/backend`:

```bash
PYTHONPATH=. LENR_ENVIRONMENT=test python ../docs/v0.4.4-beta/baseline-2026-12-28/before_fix_snapshot.py /tmp/snapshot.json
```

## Reference contract

`quantity_results` is an additive response block with `schema` `quantity-results-v1` and `semantics_revision` `v044-finalization-1`. Each quantity carries value, log10 value, unit, status, model ID, branch ID, domain, source, input reference, and comparison eligibility. The primary reaction rate is `reaction_rate_engine.bare_reference`. Nuclear heat, ⁴He, and neutrons come from the event ledger. Other heat and rate values are labelled scenarios.

`planned_interfaces` fixes the names the acceptance tests call. A later PR that needs a different name updates the contract and the test together.

The reference cases are Pd-D, unsupported Ni-H, copper, true zero loading, missing detector efficiency, and a forced rate-engine failure.

## Baseline values

| Measure | Value |
|---|---|
| Curated rows | 26 |
| Numeric fields in curated rows | 253, none with field-level provenance |
| Rows with MoE provenance | 7 |
| Rows with a DOI | 10 |
| Citation keys found in the paper or references | 20 of 64 |
| Computable holdout rows | 0 of 5 (`insufficient_holdout_data`) |
| Theory modules with a specific falsifier | 17 of 30 (11 structured) |
| Coverage matrix | Not built |
| Default Pd-D `observables.reaction_rate` | 3.6 × 10¹⁹ m⁻³ s⁻¹ |
| Same response, engine rate / bare reference | log10 −235.51 / −235.82 |
| Pipeline watts on Pd-D ambient | 2.14 W from four components |
| Modules at the 10⁵ cap on Pd-D ambient | `electron_screening`, `hagelstein_phonon`, `iwamura_transmutation`, `vysotskii_ccs` |
| PRED-03 / PRED-04 recomputed at 1 W | 2.63 γ/s / 263 tritium atoms/s |

The citation count uses a case-insensitive substring match over every non-assumption key in the IR and dataset files. The planning estimate of 23 of 61 used a different filter, so later passes compare against this method.

## Acceptance cases

Tests live in `LENR_SIM_APP_v2/backend/tests/test_v044_acceptance/`.

| State | Cases |
|---|---|
| Passing | R03, R04, H05, T09 |
| Partial | R02, R05, H06, T04, T08 |
| Expected failure | R01, R06–R08, H01–H04, E01, E02, E04–E08, T01, T02, T05–T07, X01–X03 |
| Pending an owner decision | E03 (Kasagi scope), T03 (scenario-range thresholds) |

Known gaps use `xfail(strict=True, raises=AssertionError)`. The PR that fixes a gap removes its marker. `test_model_mismatches.py` holds the same kind of test for the seven model-to-Lean mismatches: composition, overlap, phonon, branching, yield, decision, and field.

X02 covers the backend surfaces. The frontend Analytics view is checked when that view is changed.

## Rules for later PRs

Every numeric change ships an old → new diff note. Do not regenerate these files to make tests pass.
