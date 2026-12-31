# Proof matrix — v0.3.7-beta

Crosswalk of claim status across **natural language**, **Markdown**, **JSON** /
**YAML**, **LaTeX**, and **Lean**. Nothing here closes an `EQ-OPEN-*` obligation.

**Current status (2026-12-30):** companion markers stay **`0.4.4-beta`**. `lenr_proved` stays false. All five `EQ-OPEN-*` rows stay **OPEN**. The v0.4.4 closeout did not raise a claim tier and did not change a proof-status cell in this matrix. Historical sections that name the 0.4.3 train stay as the record of those PRs.

| Layer | Artifact |
|-------|----------|
| NL + Markdown narrative | [PHYSICS_MATURITY_LEDGER.md](./PHYSICS_MATURITY_LEDGER.md) |
| JSON ledger twin | [physics_maturity_ledger.json](./physics_maturity_ledger.json) |
| YAML ledger twin | [physics_maturity_ledger.yaml](./physics_maturity_ledger.yaml) |
| Unified Theory Paper (MD/TXT/TeX/Lean) | [paper/](./paper/) — canonical MD [`docs/A_Unified_Theoretical_Framework_for_LENR.md`](../../../docs/A_Unified_Theoretical_Framework_for_LENR.md); provenance [`paper/PROVENANCE.md`](./paper/PROVENANCE.md) |
| Lean proof status table | [`docs/FORMALIZATION/FORMAL_PROOF_STATUS.md`](../../../docs/FORMALIZATION/FORMAL_PROOF_STATUS.md) |
| Equation IR rows | [`formalization/ir/equations/`](../../../formalization/ir/equations/) |
| Lean modules | [`formalization/lean/LenrFormal/`](../../../formalization/lean/LenrFormal/) (+ [`PaperCrosswalk.lean`](../../../formalization/lean/LenrFormal/PaperCrosswalk.lean)) |

| ledger_id | NL claim (do / do not) | Markdown | JSON / YAML id | LaTeX stub | Lean / IR (status) |
|-----------|------------------------|----------|----------------|------------|--------------------|
| EQ-OPEN-MEV-01 | Do **not** claim MeV channel closed; algebraic remainder=0 ≠ empirical equivalence band (F09) | Ledger + Open Questions UI | `EQ-OPEN-MEV-01` | [latex/eq_open_mev_01.tex](./latex/eq_open_mev_01.tex) | IR [`EQ-OPEN-MEV-01.yaml`](../../../formalization/ir/equations/EQ-OPEN-MEV-01.yaml), [`EQ-OPEN-AFFIRM-01.yaml`](../../../formalization/ir/equations/EQ-OPEN-AFFIRM-01.yaml), [`EQ-MEV-MATRIX-NC-01.yaml`](../../../formalization/ir/equations/EQ-MEV-MATRIX-NC-01.yaml), [`EQ-MEV-COLLAPSE-NC-01.yaml`](../../../formalization/ir/equations/EQ-MEV-COLLAPSE-NC-01.yaml), [`EQ-WH-PART-01.yaml`](../../../formalization/ir/equations/EQ-WH-PART-01.yaml), [`EQ-WH-NONCLOSE-01.yaml`](../../../formalization/ir/equations/EQ-WH-NONCLOSE-01.yaml); Lean `OpenObligations` / `OpenQuestionBounds` (constructive+Decidable Eligible) / `WorkingHypothesis*` / `MeVRemainderCaps` — **non-closure** ([FORMAL_PROOF_STATUS](../../../docs/FORMALIZATION/FORMAL_PROOF_STATUS.md)) |
| EQ-OPEN-RAD-01 | Do **not** claim radiation suppression solved; CR-39 pits under HER remain cavitation-confounded (Pyyhtiä 2026) | Ledger | `EQ-OPEN-RAD-01` | [latex/eq_open_rad_01.tex](./latex/eq_open_rad_01.tex) | IR [`EQ-OPEN-AFFIRM-01.yaml`](../../../formalization/ir/equations/EQ-OPEN-AFFIRM-01.yaml), [`EQ-WH-BOUND-01.yaml`](../../../formalization/ir/equations/EQ-WH-BOUND-01.yaml), [`EQ-WH-FC-01.yaml`](../../../formalization/ir/equations/EQ-WH-FC-01.yaml), [`EQ-RAD-COINC-NC-01.yaml`](../../../formalization/ir/equations/EQ-RAD-COINC-NC-01.yaml); Lean bounds + AFFIRM lattice/detector Eligible — **≠ closure** |
| EQ-OPEN-RATE-01 | Do **not** claim lattice rate budget closes; \(\log_{10} N\ge 0\) / one expected event ≠ detectability ≠ watt-level power ≠ empirical inference (F05) | Ledger + runway gate split | `EQ-OPEN-RATE-01` | [latex/eq_open_rate_01.tex](./latex/eq_open_rate_01.tex) | IR [`EQ-OPEN-RATE-01.yaml`](../../../formalization/ir/equations/EQ-OPEN-RATE-01.yaml), [`EQ-OPEN-AFFIRM-01.yaml`](../../../formalization/ir/equations/EQ-OPEN-AFFIRM-01.yaml), [`EQ-RATE-2B-NC-01.yaml`](../../../formalization/ir/equations/EQ-RATE-2B-NC-01.yaml), [`EQ-RATE-WITNESS-NC-01.yaml`](../../../formalization/ir/equations/EQ-RATE-WITNESS-NC-01.yaml); Lean `RateBudget` + AFFIRM Eligible — two-body **non-closure**; runway F05 gate split |
| EQ-OPEN-EC-01 | Do **not** claim EC energy path ≥0.782 MeV | Ledger | `EQ-OPEN-EC-01` | [latex/eq_open_ec_01.tex](./latex/eq_open_ec_01.tex) | IR [`EQ-OPEN-EC-01.yaml`](../../../formalization/ir/equations/EQ-OPEN-EC-01.yaml), [`EQ-OPEN-AFFIRM-01.yaml`](../../../formalization/ir/equations/EQ-OPEN-AFFIRM-01.yaml), [`EQ-EC-ENERGY-NC-01.yaml`](../../../formalization/ir/equations/EQ-EC-ENERGY-NC-01.yaml), [`EQ-OPEN-EC-DEFICIT-01.yaml`](../../../formalization/ir/equations/EQ-OPEN-EC-DEFICIT-01.yaml), [`EQ-EC-THRESH/GF/SIGMA/RATE-01`](../../../formalization/ir/equations/); Lean `OpenQuestionBounds` deficit/AFFIRM + `WeakInteraction` Fermi bounds — **≠ closure** |
| ENG-WEAK-01 | Do **not** treat Fermi \(G_F\)/σ/Boltzmann bookkeeping as Q4 closure or LENR proof | Ledger | `ENG-WEAK-01` | — | IR `EQ-EC-*`; Lean `WeakInteraction` — **PROVED** identities/bounds only; `lenr_proved` false |
| EQ-OPEN-YIELD-01 | Do **not** claim integrated yield discharge; exact algebraic \(\Delta N=0\) ≠ empirical tolerance/equivalence; null/underflow/uncomputed ≠ measured residual=0 (F09) | Ledger + runway | `EQ-OPEN-YIELD-01` | [latex/eq_open_yield_01.tex](./latex/eq_open_yield_01.tex) | IR [`EQ-OPEN-AFFIRM-01.yaml`](../../../formalization/ir/equations/EQ-OPEN-AFFIRM-01.yaml), [`EQ-YIELD-SIMULT-NC-01.yaml`](../../../formalization/ir/equations/EQ-YIELD-SIMULT-NC-01.yaml); Yield-band DEF + AFFIRM Eligible in FORMAL_PROOF_STATUS — **OPEN** (no discharge); F09 exact-zero vs tolerance |
| EQ-OPEN-AFFIRM-01 | Do **not** treat Eligible underwrites as EQ-OPEN discharge or `lenr_proved`; Eligible = caller assertion ≠ lab evidence; Eligible provenance/hash/units remain unbound on AFFIRM surfaces; FORM-IMPORT evidence path (`lenr-evidence-attest-v1` + `ImportSource`) authenticates assertion/provenance only (≠ physical correctness; Synthetic excluded by construction) | Ledger + runway | `EQ-OPEN-AFFIRM-01` | — | IR [`EQ-OPEN-AFFIRM-01.yaml`](../../../formalization/ir/equations/EQ-OPEN-AFFIRM-01.yaml); Lean `OpenQuestionBounds` constructive + Decidable Eligible — **DEF densification only** (F13 residual + attest path) |
| ENG-SANTILLI-ICNF-01 | Do **not** invent Santilli wattage / MoE from stub | Ledger | `ENG-SANTILLI-ICNF-01` | — | IR [`EQ-THEORY-STUB-NC-01.yaml`](../../../formalization/ir/equations/EQ-THEORY-STUB-NC-01.yaml); Lean `TheoryStubHonesty` milli-MeV `10339` + `IsHonestPhenomenologicalStub` — **PROVED honesty NC** |
| ENG-LIQUID-PHASE-PD/NI-01 | Do **not** treat liquid-phase helpers as nuclear rates or blend hosts | Ledger | `ENG-LIQUID-PHASE-*` | — | IR [`EQ-LIQUID-PHASE-PD-NC-01`](../../../formalization/ir/equations/EQ-LIQUID-PHASE-PD-NC-01.yaml) / [`EQ-LIQUID-PHASE-NI-NC-01`](../../../formalization/ir/equations/EQ-LIQUID-PHASE-NI-NC-01.yaml) / [`EQ-LIQUID-ZSTAR-NC-01`](../../../formalization/ir/equations/EQ-LIQUID-ZSTAR-NC-01.yaml); Lean `LiquidPhaseHonesty` — **PROVED honesty NC** |
| WH-ENP-01 | Exploratory bounds only | Ledger | `WH-ENP-01` | (see MEV/RAD/RATE stubs) | IR [`EQ-WH-ENP-01.yaml`](../../../formalization/ir/equations/EQ-WH-ENP-01.yaml), [`EQ-WH-PART-01`](../../../formalization/ir/equations/EQ-WH-PART-01.yaml), [`EQ-WH-DICKE-01`](../../../formalization/ir/equations/EQ-WH-DICKE-01.yaml), [`EQ-NBODY-FGR-01`](../../../formalization/ir/equations/EQ-NBODY-FGR-01.yaml), [`EQ-OVERLAP-01`](../../../formalization/ir/equations/EQ-OVERLAP-01.yaml); Lean WorkingHypothesis* / NBody / Overlap — **does not close OPEN** |
| ENG-BUBBLE-FUSION-01 | Approximate / schematic unless provenance=`physics_engine`; cite Pyyhtiä 2026 as CR-39 cavitation confounder peer (not nuclear proof) | Ledger + BUG_TRIAGE | `ENG-BUBBLE-FUSION-01` | [latex/eng_bubble_fusion_01.tex](./latex/eng_bubble_fusion_01.tex) | IR [`EQ-BBL-LIM-01`](../../../formalization/ir/equations/EQ-BBL-LIM-01.yaml) / [`EQ-BBL-BOUND-01`](../../../formalization/ir/equations/EQ-BBL-BOUND-01.yaml) / [`EQ-BBL-UQ-01`](../../../formalization/ir/equations/EQ-BBL-UQ-01.yaml) / [`EQ-BBL-CR-CAP-01`](../../../formalization/ir/equations/EQ-BBL-CR-CAP-01.yaml); Lean `CollapseBounds` — **DEF clamp/UQ/CR-cap bookkeeping only** (dynamics still approximate; does **not** close OPEN) |
| ENG-RP-KM-01 | **Approximate (live):** RP domain-limited; KM preferred at high Mach — do **not** treat as nuclear-rate proof | Ledger + PHYS verification | `ENG-RP-KM-01` | [latex/eng_rp_km_01.tex](./latex/eng_rp_km_01.tex) | IR [`EQ-BBL-RP-DOM-01`](../../../formalization/ir/equations/EQ-BBL-RP-DOM-01.yaml); Lean `CollapseBounds` RP/KM domain lemmas — **not** nuclear-rate proof; KM auto Mach≥0.3 on Unified + BF |
| ENG-WKB-01 | **Beta (live):** Established WKB/Gamow reference; screening domain-limited; \(U_e<E\) algebraic ≠ F07 accuracy license \(U_e/E\le\varepsilon\) | Ledger + runway ALR note | `ENG-WKB-01` | (existing PHYS docs) | Lean `Gamow` monotonicity **PROVED** (`EQ-GAMOW-01`); screening Assenbaum domain-limited (`EQ-ASSEN-DOM-01`); F07 `EQ-ASSEN-ACC-01` returns approximation-not-licensed / no physical Assenbaum outside accuracy regime |
| ENG-ASPIRATIONAL-FEM-01 | **Aspirational (NOT live):** COMSOL FEM / PS continuum — research roadmap only; never public-beta numerics | Theory Methods honesty + paper §3.1 | `ENG-ASPIRATIONAL-FEM-01` | — | IR `EQ-PS-01` + `EQ-PS-POISSON/SCHROD/COUPLE/DOM/TOL/NONDEPLOY-01`; Lean `PoissonSchrodinger` continuum DEF / residual / domain / tolerance / honesty **PROVED** — **≠** continuum FEM, **≠** nature proof, **≠** EQ-OPEN closure |

## Heat-bridge honesty densify (0.4.3 ENG-01/02; labels only)

| Surface | Honest claim | Still locked |
|---------|--------------|--------------|
| Unified unbridged / volumetric path | `excess_heat ≈ 0` on literature-positive Miles/Kasagi-class cells is algebraic/uncomputed null — **≠** measured residual=0 **≠** literature Q | No invented rates; `lenr_proved` false |
| Pipeline HIP-01 bridge | Non-zero model_output watts may appear — still **model Q ≠ literature Q** | No claim-tier raise; EQ-OPEN stay OPEN |
| `letts_laser` | Off-protocol dominance gated on non-photonic regimes | Photonic arm only |

## Joint observation MVP densify (Review 02 F15 + F05/F09/F10/R2-11; synthetic only)

| Surface | Honest claim | Still locked |
|---------|--------------|--------------|
| Shared event ledger | Heat / He / radiation observations share one `event_id` latent population | Synthetic fixture only — not real DAQ |
| Instrument nulls | `not_measured` / `missing` / `censored_below_lod` → value `null` (**≠** numeric 0) | Structural / measured zero stay distinct statuses |
| Exact vs empirical | `identity_consistent` (algebraic) ≠ `empirically_equivalent` (calibrated [L,U] + δ) | Wide CI containing zero fails equivalence |
| H0/H1/H2 | Conventional / named candidate / unexplained discrepancy design | Not a LENR posterior; no P(LENR) |
| R2-11 channel wording | Hypothesized heat–helium accounting channel; one expected event ≠ detectability | EQ-OPEN OPEN; `lenr_proved` false |

## Lean computable densify (#549–#553 tip-`dev`; honesty only)

| Surface | Artifact | Status |
|---------|----------|--------|
| Affirmative Eligible | [`OpenQuestionBounds.lean`](../../../formalization/lean/LenrFormal/OpenQuestionBounds.lean), IR `EQ-OPEN-AFFIRM-01` | **on `dev`** (#550–#553; F13 residual densify + attest path) — constructive + Decidable Eligible; legacy halves ⇏ Eligible; Eligible = caller assertion ≠ lab evidence; Eligible hash/units unbound; FORM-IMPORT `ImportSource` + signed digest gate separate (auth ≠ nature); Eligible ⇏ `lenr_proved` |
| TheoryStubHonesty densify | [`TheoryStubHonesty.lean`](../../../formalization/lean/LenrFormal/TheoryStubHonesty.lean), IR `EQ-THEORY-STUB-NC-01` (+ Shoulders/Holmlid/Schwinger) | **on `dev`** (#552) — milli-MeV `10339`; `IsHonestPhenomenologicalStub`; ARA P0; Holmlid ≠ `kim_bec` |
| LiquidPhaseHonesty | [`LiquidPhaseHonesty.lean`](../../../formalization/lean/LenrFormal/LiquidPhaseHonesty.lean), IR `EQ-LIQUID-PHASE-*-NC-01` | **on `dev`** (#549) — 0 W helpers; solid \(Z^*\) model assumption |

## WS pack crosswalk (0.3.9 public-testing; honesty only)

| Surface | Artifact | Status |
|---------|----------|--------|
| Overlap DEF | [`Overlap.lean`](../../../formalization/lean/LenrFormal/Overlap.lean), IR `EQ-OVERLAP-01/02` | **on `dev`** (#330) — ensemble ≠ rate |
| CollapseBounds deepen | [`CollapseBounds.lean`](../../../formalization/lean/LenrFormal/CollapseBounds.lean), IR `EQ-BBL-RP-DOM/CR-CAP-01` | **on `dev`** (#328) — domain/clamp only |
| FEM continuum DEF | [`PoissonSchrodinger.lean`](../../../formalization/lean/LenrFormal/PoissonSchrodinger.lean), IR `EQ-PS-01`/`TOL` | **on `dev`** (#327) — aspirational |
| Weight surfaces | [`THEORY_WEIGHT_SURFACES.md`](../v0.3.9-beta/THEORY_WEIGHT_SURFACES.md), pack `detector_weak_screen/`, Lean `WeightHonesty` / IR `EQ-WT-TIER-01` + `EQ-WT-SCENARIO-01` | **on `dev`** (#331 + Slice A Cycle 1) — Approximate/Aspirational inventory + DEF locks; **≠** lab posterior |
| Detector RAD honesty | neutron UL / Cd / moderator PREDs + contested Parkhomov baseline | **on `dev`** (#329) — `detector_ul_not_proof`; **≠** RAD/RATE closure |
| Slice B campaign / curated | `detector_weak_screen` + Parkhomov Cd cells; SPEC `EQ-PHM-DET-*`; runway dual-counter note; avenue Q4/RAD/RATE note | **#388** — pack enrichment + docs only; **≠** OPEN flip; `lenr_proved` false |
| Slice C weight / SQL honesty | `GEOMETRIC_MEAN_FLOOR` + literature/avenue blend coeff locks; score-game contract tests A-C1…A-C9; pack-growth informativeness delta design aid | **this PR** — Approximate honesty only; **≠** OPEN flip; `lenr_proved` false; no TheoryModule |
| Pyyhtiä 2026 CR-39 cavitation confounder | DOI 10.1016/j.jelechem.2026.120104 (`pyyhtia2026`); baselines + paper §3.2 | **cite-only** — electrolytic HER cavitation damages CR-39; **≠** RAD closure; **≠** LENR proof |
| WeakInteraction | `WeakInteraction.lean`, IR `EQ-EC-*` | **on `dev`** (#332) — **≠** EC closure |
| Rate UQ floors | `Decision.lean` ExpHom identities | **on `dev`** (#334) — algebraic only |
| Paper provenance twin | [`paper/PROVENANCE.md`](./paper/PROVENANCE.md), [`simulation_evidence.json`](./paper/simulation_evidence.json) | WS10 refresh — pack landed |

## Lean result kinds (Review 03 L02)

A Lean “PROVED” status means different things depending on what the theorem is
about. Read every Lean cell above as one of these four kinds; none of them is a
statement about nature.

| Kind | What Lean checks | What Lean does **not** check | Examples |
|------|------------------|------------------------------|----------|
| **Definition** | The quantity is well-formed and identities about it reduce (`rfl` / `decide`) | That the definition is the physically right one | `RateBudget.log10NEvents` (+ `two_body_log10_value`), `Overlap` halo DEF, `PoissonSchrodinger` continuum DEF |
| **Conditional inequality** | Conclusion follows from stated hypotheses (and, where listed, the two RealShim axioms) | That the hypotheses hold in a real system | RateBudget would-close-if (\(n\ge n_0 \wedge f\ge f_0 \Rightarrow nf\ge n_0f_0\)), `RealShim.expZ_neg_le_one` (\(S\ge0\)), `Gamow.penetration_strict_anti_mono` (ordering proxy only) |
| **Numerical enclosure** | A bound on fixed integer-scaled constants, decided by the kernel | Real-number interval arithmetic, rounding of the scaled inputs, or model validity | `two_body_budget_does_not_close` (\(-40<0\)), `RadiationBounds` FC class bound over the licensed \(S\)/\(N\) domain, `Casimir` 1.3 mN band |
| **Empirical input** | Arithmetic on a literature / measured value entered as a constant | The measurement itself, its uncertainty, or its provenance | `Constants` anchors, `Miles` conversion band, `CalorimetrySignificance` citation gates |

Axiom dependencies for every public theorem are in the CI-generated
[`formalization/lean/axiom_manifest.json`](../../../formalization/lean/axiom_manifest.json)
(custom axioms, `sorryAx` and `native_decide` flagged separately; see
[`AXIOM_INVENTORY.md`](../../../docs/FORMALIZATION/AXIOM_INVENTORY.md)).
RealShim results remain ordering-proxy statements with no coercion into
`Probability`; a real-valued `exp` module stays parked.

## Review 03 crosswalk (tip-`dev` #602–#627; honesty only)

What each Review 03 item is backed by. "Python test" means a pytest gate; it
checks the code against stated numbers, not against nature. None of these rows
closes an `EQ-OPEN-*` row, raises a tier or sets `lenr_proved`.

| Surface | NL claim (do / do not) | Backing | Kind |
|---------|------------------------|---------|------|
| Assenbaum accuracy license (L01, #604, #611) | Do **not** license a physical screening value at E_kin = 0; sub-meV energies are rejected | Lean `Assenbaum.accuracyLicensed` (requires E_kin > 0), `accuracy_licensed_implies_applicable`; one boundary table `formalization/ir/boundary/assenbaum_accuracy.json` generates the Lean module and drives the Python test; `check_ir` fails if the generated module is stale | Definition + conditional inequality. eV → meV rounds U_e up and E_kin down. |
| Axiom manifest (L02, #603) | Do **not** read "PROVED" without the axiom list | CI-generated `axiom_manifest.json`; custom axioms limited to the two RealShim bridges; 0 compiler-trusted (`native_decide`) theorems; every module imported by the build root | Manifest of axioms. RealShim stays an ordering proxy with no coercion into `Probability`. |
| Paper-benchmark rate budget (L03, #621) | The −40 figure is a fixed literature comparator (`23+12+5−80`), not an active rate; do **not** compare it to a simulated rate without a stated time basis | Lean `PaperBudgetLogTerms` (five log terms, monotone in each); `decision_oracle.py` and `open_questions.py` keep fixed and active values separate | Definition + numerical enclosure on integer-scaled constants. `EQ-OPEN-RATE-01` stays **OPEN**. |
| Shared ULM threshold (P0-04, #615) | `(m_n − m_p)/m_e = 2.531` opens a channel in the code only; it is **not** evidence the channel operates | Python test `test_review03_ulm_threshold.py`; Lean `WeakInteraction` fixtures unchanged; independent fixture value 2.53098857 (CODATA 2022) with gate 1e-6 | Empirical input (constants). Constants check: `PHYSICS_EQUATION_VERIFICATION.md` §9E, **WOLFRAM PENDING**. |
| Screening fields (P0-05, #616) | Physical value, presentation ceiling and scenario constraint are separate; unlicensed screening is omitted, not 1.0 | Python tests; Lean boundary table above | Definition. |
| Unified rate evaluator, ⟨σv⟩, UQ audit (P0-01, P1-06, P1-07; #617–#619) | A model ID says which prescription made a number; an interval is attached only to the same model ID; an all-invalid draw set is "unavailable" | Python tests including an independent mpmath reference for ⟨σv⟩ (agrees to 2e−13 dex); Sobol check on the Ishigami function | Numerical reference. No Lean statement. |
| Consistency calculator `P/(εQ)` (M07, #620) | Outputs are conditional requirements, not predicted yields; ε has no default | Python tests; the §4 table reproduced as a named ε = 1 case | Definition. |
| EQPET / GWF2 / HMEQPET benchmark (#624) | Reproduces what the listings print, in two modes; a mismatch is recorded, never retuned | Python tests against printed tokens; gates: bare-Coulomb limit, turning points, mesh convergence | Empirical input (author listings). No Lean statement. Tagged `paper_model_estimate`. |
| Base Langevin benchmark (#625) | **Recorded misses stay misses:** new face 2.809 fs vs 3.6 fs, muonic 0.700 pm vs 0.79 pm and D3+ 79.5 pm vs 85 pm miss ±5% / ±2%; only the old face (1.450 fs vs 1.4 fs) is inside tolerance. The z=1.41 rows test the shared force only | Python tests; step-halving and DOP853 cross-check gates | Empirical input. No Lean statement. |
| Paper benchmark panel (#626) | A drawing of the paper models plus a calculator; formation rate `Q_tsc` has no default | Python and Playwright tests; chips "Paper model estimate — not a measurement", "Formation rate unconstrained", "Does not affect scoring or EQ-OPEN" | UI over the two benchmarks above. |
| Screened-WKB harness (M11, #627) | Compares screening potentials only after the gates pass; barrier factors at fixed energy, not rates; EQPET potential is an unconfirmed author hypothesis | Python tests; gates reuse the EQPET integrator; reproduces the 0.4011 Assenbaum truncation probe | Numerical reference. No Lean statement. D+D only. |
| RP vs KM comparison (M06, #610) | Production extrema come from a 1000-point output grid and can miss the collapse; both models leave their validity band at their own resolved peak Mach | Python tests at three refinement levels; energy residual shown (KM includes radiation loss) | Numerical reference. `ENG-RP-KM-01` stays **Approximate**. |
| Holdout split (M12, #609) | A frozen split guards leakage; with 0 computable holdout residuals the verdict is `insufficient_holdout_data` | Python tests; `assignments_sha256` hash check | Empirical input (literature rows). Not a proof of anything about nature. |

## Review 06/07 crosswalk (tip-`dev` #638–#647; honesty only)

None of these rows closes an `EQ-OPEN-*` row, raises a tier or sets `lenr_proved`.
There is no Lean statement for any of them; they are display and contract checks.

| Surface | NL claim (do / do not) | Backing | Kind |
|---------|------------------------|---------|------|
| Extrema/endpoint retention (#640) | The retained curve keeps the true ends and extrema; do **not** read a strided sample as the peak | Python tests on `lenr-trajectory-retention-v1` (max |U| 324.253 m/s, end 100 µs at 1.5 bar) | Numerical check against the solver's own full output. |
| Zero-drive diagnostic (#638) | Net drive at zero field is about 0; the shipped field alone pushes outward (about 44,270.94 Pa); field scaling is an assumption | Python tests; recomputed by hand: ε0·E0²/2 = 8.854e-12 × 1e16 / 2 = 44,270.9 Pa (`PHYSICS_EQUATION_VERIFICATION.md` §9F) | Definition + arithmetic. Not a device claim. |
| Pressure choice (#639) | Default stays the reporting proxy; `gas_law` is opt-in and shown pressure does not change | Python tests that default output is unchanged | Definition. |
| Shared clock, Illustration vs Inspect, run identity, preview boundaries (#641–#644) | One stored-sample time; illustration is not a measurement; a frozen run keeps its ID; previews never enter scientific exports | Vitest and Playwright tests | UI contract. |
| Data contract and CSV quoting (#645) | Commas are quoted; missing is "unavailable", not 0 | Python/Vitest tests with an independent RFC 4180 parser | Contract check. |
| Chart/source badges, mobile, capture, a11y (#646, #647) | Output is simulated model output, not laboratory observation; blank captures are refused | Playwright viewport checks 320–1440 px | UI contract. |

## Honesty rule

If Lean status is “PROVED” for an identity or non-closure lemma, UI claim_tier
remains `OPEN` / `speculative` for the scientific obligation. JSON field
`lenr_proved` must stay `false`. Proved IR rows that *document* non-closure do
**not** discharge the corresponding `EQ-OPEN-*` row.

## Closure runway (draft; status still OPEN)

Draft affirmative / falsification criteria, UMLENR → LENR-ARA data path, and
`lenr-ara-daq-sample-v1` ingest sketch (no row flips, `lenr_proved` remains
false): [`../v0.3.9-beta/EQ_OPEN_CLOSURE_RUNWAY.md`](../v0.3.9-beta/EQ_OPEN_CLOSURE_RUNWAY.md).
