# ARA P1 — Hagelstein phonon-nuclear rebuild start (v0.3.9 → tip-dev 0.4.2)

**Status:** **Partial fidelity** on tip-`dev` (`hagelstein_phonon_p1_v1`).  
**Does not** close `EQ-OPEN-MEV-01` or endorse the mechanism.  
**Does not** flip `lenr_proved` or raise claim tier above speculative.  
**Does not** invent rates or branching from the energy-equivalent phonon count.

## Scope (first rebuild)

1. Separate energy accounting \(N = Q/\hbar\omega\) from uncited
   `coupling_strength` and `BRANCHING_TO_ENHANCEMENT` simulator scales.
2. Expose phonon energy bookkeeping as first-class observables / provenance
   stages (Q, ℏω, N at 10 THz).
3. Add paper-benchmark targets beyond the P0 Q-value check.
4. Keep Guffey 2016 dual-laser non-replication critique visible.
5. Leave relativistic / lossy spin-boson matrix rebuild
   (`hagelstein2025`) and full excitation-transfer expansion as remaining.

## Scaffold in code

- Module: `theories/hagelstein_phonon.py`
- `theory_model_version`: `hagelstein_phonon_p1_v1`
- Provenance: `p1_rebuild_status: fidelity_partial`
- Named constants: `Q_VALUE_DD_HE4_MEV` = 23.8;
  `N_PHONONS_AT_10THZ` ≈ 5.75×10⁸; `DEBYE_TEMPERATURE_PD_K` = 274
- Topic-branch pattern: `ara-p1-hagelstein-fidelity-*`

## Exit for this rebuild

- [x] Cited conversion path **or** explicit free-param isolation for
  coupling + branching→enhancement (isolation landed; no invented rates
  from \(N\))
- [x] ≥1 additional paper numeric/regime benchmark in CI
  (`N_PHONONS_AT_10THZ`; Q; naive multiphonon + zero-coupling falsifiers)
- [x] Maturity axes update (`model_fidelity` stays **approximate** —
  matrix / excitation-transfer still open; `empirical_support` stays
  **speculative**)
- [x] EQ-OPEN-* still OPEN; `lenr_proved` false

## Remaining (not required for this honesty bar)

- Cited relativistic phonon–nuclear matrix element from `hagelstein2025`
  if/when a paper numeric can be locked without inventing rates
- Full excitation-transfer expansion
- Any claim-tier raise requires governed lab data (parked)
