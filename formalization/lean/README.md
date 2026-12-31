# LenrFormal (Lean 4 pilot)

Mechanized **mathematical consistency** checks for the Unified LENR Theory
adopted core. This is **not** a proof that LENR occurs.

## Design note (mathlib)

The pilot builds on Lean 4 **without** a mathlib dependency so CI stays light
and deterministic. Algebra uses `Nat`/`Int` with explicit unit scales; Gamow
monotonicity and the FC \(e^{-S}\le1\) bridge use **exactly two** labelled
`RealShim` axioms (`expZ_strict_mono`, `expZ_zero`). `expZ : Int → Int` is an
ordering proxy — **not** a positive probability (see
`expZ_negative_argument_not_positive`). Gamow `penetration` returns
`TypedProxies.OrderingProxy` (non-probability / non-log-domain); there is **no**
coercion into `TypedProxies.Probability`. Per-theorem axiom rows:
`LenrFormal.AxiomManifest` + 
[`docs/FORMALIZATION/AXIOM_INVENTORY.md`](../../docs/FORMALIZATION/AXIOM_INVENTORY.md).
Full RealShim→mathlib migration stays parked; optional `atten`/`pAny` sketch
lives under [`../lean_mathlib/`](../lean_mathlib/) (not core CI) unless Diadon arms it.

## Build

```bash
# requires elan + Lean 4.14 (see lean-toolchain)
cd formalization/lean
lake build
python ../scripts/axiom_manifest.py --check   # CI gate; --write to refresh
```

`axiom_manifest.json` is the CI-generated `#print axioms` record for every
public theorem (from `scripts/AxiomReport.lean`). Custom axioms (RealShim pair
only), `sorryAx` and `native_decide` (`Lean.ofReduceBool`) are flagged
separately; the last two must stay empty. Prefer `decide` / `omega` over
`native_decide` for small Nat/Int claims.

## Modules

| Module | IR IDs | Role |
|--------|--------|------|
| `Constants` | — | Integer anchors / caps |
| `Rydberg` | EQ-RYD-01 | \(E_{10}=-136\,\mathrm{meV}\) |
| `Field` | EQ-FIELD-01 | \(E=\Delta V/d\) example |
| `Casimir` | EQ-CAS-01/02 | Check geometry + 1.3 mN band |
| `TypedProxies` | F01 Review 02 | `OrderingProxy` ⇏ `Probability` / `IntProxyBound`; absent Coe API |
| `Gamow` | EQ-GAMOW-01 | `penetration : OrderingProxy` anti-monotone in η |
| `AxiomManifest` | — | Per-theorem custom-axiom honesty rows (RealShim family) |
| `Assenbaum` | EQ-ASSEN-* | Domain predicate; accuracy license needs \(E_{\mathrm{kin}}>0\) (L01); licensed ⇒ applicable |
| `AssenbaumBoundary` | EQ-ASSEN-DOM/ACC-01 | **Generated** from `formalization/ir/boundary/assenbaum_accuracy.json` (`gen_assenbaum_boundary.py`); same rows as the backend pytest |
| `EquivalenceBoundary` | E1–E3 shared tables | **Generated** from `formalization/ir/boundary/*.json` (`gen_equivalence_boundary.py`); pytest reads the same rows |
| `Composition` | EQ-COMP-*, EQ-BBL-COMP-01, EQ-PRED-* | Cap ≤ 1e5; confidence-weighted unique max; tie withholds; bubble prediction envelope |
| `Miles` | EQ-QDD/MILES-CONV | Conversion identity band |
| `Phonon` | EQ-PHONON-N-01, EQ-NAIVE-GN-01 | 10 THz order identity; paper 50 meV identity kept separate; naive \(g^N\) in log10-milli |
| `RateBudget` | EQ-RATE-* | Two-body does-not-close; rival modes |
| `NBody` | EQ-TSC-*, EQ-TRAP-*, EQ-3B-*, EQ-NBODY-* | Geometry, FGR/trap bookkeeping (volumetric + linear collective), ULM domain |
| `Overlap` | EQ-OVERLAP-01, EQ-OVERLAP-02 | Hydrogenic 1s small-x comparator; cubic skeleton labelled proxy; ensemble count ≠ nuclear rate |
| `ScaleQED` | EQ-SCALE-MHD-DOM-01, EQ-QED-HE-NEG-01 | MHD domain; HE ≈ 1 |
| `Decision` | EQ-UQ-PRIOR-01, EQ-UQ-BF-01 | Five hypotheses including phonon_cascade prior 0; Bayes-factor bookkeeping |
| `WhenHow` / `Branching` | EQ-WHEN-*, EQ-MECH-PATH-01, EQ-BRANCH-* | Duty licensed on [0, 1]; branching upper bound in log10 or undefined |
| `RadiationBounds` | EQ-WH-FC-02, EQ-RAD-DET-01 | FC class bound \(S^N/N!<10^{-11}\) over the licensed \(S\)/\(N\) domain; \(e^{-S}\le1\) bridge; detector-UL flag mirrors; alias `harmonic_dos_non_closure`; does **not** close `EQ-OPEN-RAD-01` |
| `CollapseBounds` | EQ-BBL-LIM-01, EQ-BBL-BOUND-01, EQ-BBL-UQ-01, EQ-BBL-RP-DOM-01, EQ-BBL-CR-CAP-01 | Pointwise clamp; literature ceilings; UQ defs; RP/KM domain; CR hard-core cap |
| `PoissonSchrodinger` | EQ-PS-01, EQ-PS-POISSON-01, EQ-PS-SCHROD-01, EQ-PS-COUPLE-01, EQ-PS-DOM-01, EQ-PS-TOL-01, EQ-PS-NONDEPLOY-01 | Continuum PS DEF parent + discrete residual / domain / tolerance / non-deployment honesty (`ENG-ASPIRATIONAL-FEM-01`); **not** continuum FEM proof |
| `WeakInteraction` | EQ-EC-THRESH-01, EQ-EC-GF-01, EQ-EC-SIGMA-01, EQ-EC-RATE-01, EQ-OPEN-EC-BOUND-01 | Fermi \(G_F\), \(\sigma\) envelope, Boltzmann EC bound vs `weak_interaction.py`; CM energy-budget deficit family (BOUNDED, form-DISPROVEN under AX caps); **does not** close `EQ-OPEN-EC-01` |

| `CalorimetrySignificance` | EQ-HEAT-SIG-01 / EQ-HEAT-SIG-NC-01 | ≥5σ analytics bar; citationsNonempty + pairing + non-seed gates; Miles+Celani instrument_precision NC; LabAskProxies + planned DAQ sample-v1 ⇏ discharge; dual Kasagi ⇏ Q1–Q5 / YIELD / `lenr_proved` |
| `LiquidPhaseHonesty` | EQ-LIQUID-PHASE-PD-NC-01 / EQ-LIQUID-PHASE-NI-NC-01 / EQ-LIQUID-ZSTAR-NC-01 | Phase B `liquid_phase_pd` / `liquid_phase_ni` materials helpers (zero watts; solid \(Z^*\) model assumption; liquid \(Z^*\) GAP refuse; hosts never blend) ⇏ Q1–Q5 / `lenr_proved` |
| `TheoryStubHonesty` | EQ-THEORY-STUB-NC-01, EQ-SHOULDERS/HOLMLID/SCHWINGER-STUB-NC-01 | Phenomenological ARA P0 stubs: milli-MeV `10339` Santilli label; decidable `IsHonestPhenomenologicalStub`; Holmlid ≠ `kim_bec`; 0 W / no discovery MoE; ⇏ Q1–Q5 / `lenr_proved` |
| `OpenObligations` | EQ-OPEN-* | Undischarged Q1–Q5 predicates; non-closure implications only |
| `OpenQuestionBounds` | EQ-OPEN-AFFIRM-01, EQ-OPEN-EC-DEFICIT-01, EQ-OPEN-YIELD-BAND/NC-01, EQ-YIELD-MILES-EMP-NC-01 | Would-close-if + affirmative Eligible (constructive constructors Q1–Q5; Eligible ⇒ `still_missing`; Decidable `decide` smoke); legacy numeric halves alone ⇏ Eligible; ⇏ `lenr_proved` |
| `YieldAccounting` | EQ-YIELD-ACCT-01, EQ-YIELD-EFF-NC-01, EQ-YIELD-SIMULT-NC-01 | Expected He-4 duty bookkeeping; efficiency / simultaneous-pairing NC |
| `WeightHonesty` | EQ-WT-TIER-01, EQ-WT-SCENARIO-01 | Claim-tier multipliers + scenario-table ≠ lab posterior |
| `WorkingHypothesis` | EQ-WH-* | Coupled WH-ENP-01 identities; remainders; non-closure |
| `WorkingHypothesisBounds` | EQ-WH-FC-01, EQ-WH-PART-02, EQ-WH-DICKE-N-01, EQ-WH-CAP-01, EQ-WH-NONCLOSE-02 | WH-ENP-01 v2 bounds: Poisson multi-phonon tail, general partition, Dicke count, engine-cap product; v2 non-closure |
| `MeVRemainderCaps` | EQ-WH-MEV-CAP-01 | Q1 remainder floor \(R_{\min}\) under engine channel caps; collapse/ENC hydro allocate none of the MeV remainder; does **not** close `EQ-OPEN-MEV-01` |
| `PaperCrosswalk` | — | Paper § → Lean module map (documentation strings only) |
| `RealShim` | — | **Two** axioms (`expZ_strict_mono`, `expZ_zero`); `expZ_neg_le_one`; F01 `expZ_negative_argument_not_positive` (Int proxy ≠ positive probability); prefer `TypedProxies` for consumers |

## Hygiene

- File headers state claim-tier / non-claims.
- Speculative physics (MeV gap, TSC, Hagelstein, KG–RP) remains claim-tiered and unproved.
- There is no `theorem lenr_occurs`. `EQ-OPEN-*` rows stay open.

