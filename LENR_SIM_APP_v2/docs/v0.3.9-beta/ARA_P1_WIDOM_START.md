# ARA P1 — Widom–Larsen rebuild start (v0.3.9 → v0.4.2)

**Status:** **Partial fidelity** on tip-`dev` (`widom_larsen_p1_v1`).  
**Does not** close `EQ-OPEN-EC-01` or endorse the mechanism.  
**Does not** flip `lenr_proved` or raise claim tier above speculative.

## Scope (first rebuild)

1. Separate electroweak entrance-channel bookkeeping from the uncited
   `ULM_CHAIN_RATE_TO_ENHANCEMENT` simulator scale.
2. Expose sequence stages as first-class observables:
   SPP / mass renormalization → inverse β → ULM neutron → local capture.
3. Add paper-benchmark targets beyond the P0 Q-value / threshold falsifier.
4. Keep Tennfors critique citation visible.

## Scaffold in code

- Module: `theories/widom_larsen.py`
- `theory_model_version`: `widom_larsen_p1_v1`
- Provenance: `p1_rebuild_status: fidelity_partial`
- Named constants: `BETA_0_WL_2006` ≈ 2.531; `Q_INVERSE_BETA_MEV` ≈ 1.293;
  `KINETIC_EC_THRESHOLD_MEV` ≈ 0.782 (distinct bookkeeping paths)
- Branch naming (historical): `v039-p1-widom-*` topic branches;
  0.4.2 train: `ara-p1-widom-fidelity-*` topic branches

## Exit for this rebuild

- [x] Cited conversion path **or** explicit free-param isolation for rate→enhancement
  (isolation landed; no invented paper conversion)
- [x] ≥1 additional paper numeric/regime benchmark in CI
  (`BETA_0_WL_2006`; kinetic EC vs Q distinction; hard below-β₀ falsifier)
- [x] Maturity axes update (`model_fidelity` stays **approximate** — rate bridge
  still free; `empirical_support` stays **speculative**)
- [x] EQ-OPEN-* still OPEN; `lenr_proved` false

## Remaining (not required for 0.4.2 honesty bar)

- Full Standard-Model rate rebuild from Widom–Larsen 2007 if/when a cited
  conversion path exists without inventing rates
- Any claim-tier raise requires governed lab data (parked)
