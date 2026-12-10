# Review 02 — Independent validation (human gate)

**Package id:** `review/review02-independent-validation`  
**Train:** tip-`dev` Prefer-merge only (post–0.4.3 Path B)  
**Audience:** Diadon Acs — domain experts, proof-statement review, frozen benchmark replay

## What this pointer is

A repo discoverability stub for the Diadon-ready independent-validation pack scheduled as Prefer-merge item 8 after Review 02 science packages. The executable checklists, proof prompts, frozen-replay steps, and blank results ledger live in the **LENR-SIM Project store** (user-facing docs), not as inventable CI green checks.

## Honesty locks

- `lenr_proved` remains **false**
- All `EQ-OPEN-*` remain **OPEN**
- No RH / theta scoring or claim-tier inflation
- **No** Path B / marker bump from this gate
- **Do not invent expert results** — human execution stays with Diadon
- Multiple AI reviewers of the same shared context are **not** independent evidence

## Prefer-merge science prerequisites (tip-`dev`)

| Package | Scope |
|---------|-------|
| `data/review02-typed-null-and-origin` | R2-03 typed nulls / origin (#585) |
| `formal/review02-typed-proxies` | F01 typed proxy quarantine (#584) |
| `science/review02-paper-units-and-channel` | R2-01 / R2-02 / R2-05 / R2-06 (#586) |

Re-pin the freeze SHA when later armed packages Prefer-merge (`stats/…`, `science/review02-joint-observation-mvp`, `data/review02-benchmark-provenance`, `release/review02-runtime-manifest`).

## Local gates that support replay (not a substitute for experts)

```bash
# tip-dev checkout at the Diadon-pinned full SHA
cd LENR_SIM_APP_v2/backend
python -m pytest tests/test_physics/test_paper_units_channels_r2.py -q
python -m pytest tests/test_integration/test_driven_beam_typed_null_roundtrip.py -q
cd ../../formalization && python scripts/check_typed_proxies.py
cd lean && lake build
```

Passing these does **not** close EQ-OPEN, certify LENR, or replace named domain-expert / proof-statement review.

## Related

- Canonical paper: [`docs/A_Unified_Theoretical_Framework_for_LENR.md`](../../../docs/A_Unified_Theoretical_Framework_for_LENR.md)
- Proof matrix: [`../v0.3.7-beta/PROOF_MATRIX.md`](../v0.3.7-beta/PROOF_MATRIX.md)
- Axiom inventory: [`../../../docs/FORMALIZATION/AXIOM_INVENTORY.md`](../../../docs/FORMALIZATION/AXIOM_INVENTORY.md)
- Driven-beam dataset: [`../../datasets/literature_driven_beam_mh.v1.json`](../../datasets/literature_driven_beam_mh.v1.json)
