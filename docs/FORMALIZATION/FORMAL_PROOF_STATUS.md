# Formal Proof Status — Unified LENR Theory

**Updated:** 2026-12-30  
**Current status (2026-12-30):** companion markers stay **`0.4.4-beta`**. The v0.4.4 closeout recorded shared E1–E3 equivalence tables and Lean/Python repairs as consistency checks only. `lenr_proved` stays **false**. All five `EQ-OPEN-*` obligations remain **OPEN**. Custom axiom count stays **two**.  
**Epistemic scope:** Lean certifies *mathematical consistency* of tagged claims under stated definitions and axioms. It does **not** prove that LENR occurs in nature, that contested experiments are correct, or that §5A open challenges are solved. `lenr_proved` stays **false**; no `EQ-OPEN-*` closures in this pass.

**RealShim / typed proxies (F01/F02 + Review 02 residual):** custom axiom count is **two** (`expZ_strict_mono`, `expZ_zero`) — not one. `expZ : Int → Int` cannot represent a positive probability at negative arguments (`expZ_negative_argument_not_positive`). Gamow `penetration` returns `TypedProxies.OrderingProxy` (non-probability / non-log-domain); **no** coercion into `TypedProxies.Probability`. Per-theorem axiom rows in `AxiomManifest.lean`; CI-generated `#print axioms` for every public theorem in `formalization/lean/axiom_manifest.json` (custom / `sorryAx` / `native_decide` flagged separately; 0 `sorryAx`, 0 `native_decide`). Full mathlib migration is **not** armed; optional `atten`/`pAny` sketch parked under `formalization/lean_mathlib/`. See [AXIOM_INVENTORY.md](AXIOM_INVENTORY.md).

## Oracle stack (siblings, not substitutes)

| Oracle | Role |
|--------|------|
| Lean `lake build` | Symbolic / proof gate for `THM` subset |
| Wolfram log (`PHYSICS_EQUATION_VERIFICATION.md`) | Numeric float oracle |
| Pytest experiment-anchored gates | Empirical falsifiers |
| Equation IR (`formalization/ir/`) | Shared machine-readable front-end |

## Pilot theorems (proved)

| ID | Statement (short) | Lean module | Status |
|----|-------------------|-------------|--------|
| EQ-RYD-01 | \(E_{10}=-136\,\mathrm{meV}\) with \(E_0=13.6\,\mathrm{eV}\) | `Rydberg` | **PROVED** |
| EQ-FIELD-01 | Double-layer \(E=\Delta V/d\) example identity | `Field` | **PROVED** |
| EQ-CAS-01/02 | Check geometry exponent \(10^{24}\); \|F\| band around 1.3 mN | `Casimir` | **PROVED** |
| EQ-GAMOW-01 | `OrderingProxy` penetration strictly anti-monotone in η (ordering only; **not** a `Probability`) | `Gamow` (+ `RealShim` / `TypedProxies`) | **PROVED** |
| EQ-ASSEN-DOM-01 | Outside \(U_e < E_{\mathrm{kin}}\) formula not claimed | `Assenbaum` | **PROVED** |
| EQ-ASSEN-ACC-01 | Accuracy license needs \(E_{\mathrm{kin}}>0\) and \(10U_e\le E_{\mathrm{kin}}\) (meV; \(U_e\) ceil, \(E_{\mathrm{kin}}\) floor); `physicalOutputLicensed 0 0` rejected; licensed ⇒ applicable with no external premise; shared boundary table rows (`AssenbaumBoundary`, generated) | `Assenbaum`, `AssenbaumBoundary` | **PROVED** (DEF consistency, Review 03 L01; does **not** close any `EQ-OPEN-*`) |
| EQ-COMP-01 | Composed enhancement ≤ \(10^5\) | `Composition` | **PROVED** |
| EQ-COMP-02 | Intra-group selection is max, not product of rivals | `Composition` | **PROVED** |
| EQ-QDD-01 | Adopted Q = 23.8 MeV (keV scale lock) | `Miles` | **PROVED** |
| EQ-MILES-CONV-01 | Conversion / code rate in governance band | `Miles` | **PROVED** |
| EQ-HEAT-SIG-01 | Discovery-grade σ bar = 5; exploratory SNR = 3; milli-σ arithmetic shortfall identities; Kasagi NiCu + Ni control bar examples | `CalorimetrySignificance` | **PROVED** (DEF / analytics bar lock; not lab proof) |
| EQ-HEAT-SIG-NC-01 | Empty citations / unverified pairing / seed-scale Q / instrument-precision / instrument-floor ⇏ discovery analytics; cite-gated `DiscoveryGradeAnalytics` ⇏ Q5; dual Kasagi / `DiscoveryGradeAnalytics` ⇏ `lenr_proved` / **any of Q1–Q5**; `LabAskProxies` ⇏ EQ-OPEN discharge; soft chip ⇏ scientific discharge | `CalorimetrySignificance` | **PROVED** (non-closure / honesty BDS-344/BDS-346/BDS-348/BDS-362; does **not** close any `EQ-OPEN-*`) |
| EQ-THEORY-STUB-NC-01 | Phenomenological theory stub (no invented rate; zero watts; no discovery MoE; author mass-defect **label** only) ⇏ `lenr_proved` / any of Q1–Q5; Santilli ICNF v1 instantiation (`kadeisvili2013`); decidable `IsHonestPhenomenologicalStub` + ARA P0 registry + milli-MeV agreement lock | `TheoryStubHonesty` | **PROVED** (non-closure / honesty; does **not** close any `EQ-OPEN-*`) |
| EQ-SHOULDERS-STUB-NC-01 | Shoulders EVO P0 stub (no invented rate; zero watts; no discovery MoE; free `cluster_charge_q` ⇏ wattage) ⇏ `lenr_proved` / any of Q1–Q5 | `TheoryStubHonesty` | **PROVED** (non-closure / honesty; does **not** close any `EQ-OPEN-*`) |
| EQ-HOLMLID-STUB-NC-01 | Holmlid UDH P0 stub (≠ Kim BECNF; no invented rate; zero watts; free `internuclear_pm` ⇏ wattage) ⇏ `lenr_proved` / any of Q1–Q5 | `TheoryStubHonesty` | **PROVED** (non-closure / honesty; does **not** close any `EQ-OPEN-*`) |
| EQ-SCHWINGER-STUB-NC-01 | Schwinger NEAL P0 scaffold (no invented rate; zero watts; free `h_fraction_in_d2o` ⇏ wattage) ⇏ `lenr_proved` / any of Q1–Q5 | `TheoryStubHonesty` | **PROVED** (non-closure / honesty; does **not** close any `EQ-OPEN-*`) |
| EQ-LIQUID-PHASE-PD-NC-01 | Pd liquid-phase materials helper (no invented rate; zero watts; solid \(Z^*\) model assumption; liquid \(Z^*\) GAP refuse) ⇏ `lenr_proved` / any of Q1–Q5 | `LiquidPhaseHonesty` | **PROVED** (non-closure / honesty; does **not** close any `EQ-OPEN-*`) |
| EQ-LIQUID-PHASE-NI-NC-01 | Ni liquid-phase materials helper (no invented rate; zero watts; solid \(Z^*\) model assumption; never blends Pd) ⇏ `lenr_proved` / any of Q1–Q5 | `LiquidPhaseHonesty` | **PROVED** (non-closure / honesty; does **not** close any `EQ-OPEN-*`) |
| EQ-LIQUID-ZSTAR-NC-01 | Solid host–H total \(Z^*\) labelled model assumption ⇏ wattage / EQ-OPEN discharge; liquid \(Z^*\) GAP refuse | `LiquidPhaseHonesty` | **PROVED** (non-closure / honesty; does **not** close any `EQ-OPEN-*`) |
| EQ-PHONON-N-01 | \(N=Q/(\hbar\omega)\) at the 10 THz production default; paper 50 meV identity kept separate | `Phonon` | **PROVED** |
| EQ-NAIVE-GN-01 | \(\log_{10}(g^N)\) at \(g=10^{-4}\) stays far below \(-100\) | `Phonon` | **PROVED** |
| EQ-RATE-2B-NC-01 | Two-body \(\log_{10}N_{\mathrm{events}}=-40<0\) | `RateBudget` | **PROVED** |
| EQ-RATE-COND-01 | Occupation/fusion would-close-if product bound | `RateBudget` | **PROVED** |
| EQ-RATE-REPLACE-01 | Rival rate modes: max, not product | `RateBudget` | **PROVED** |
| EQ-RATE-CAP-NC-01 | FCC-lattice D–D `trapped_state`, all engine caps: \(\log_{10}N\le-15<0\) ⇒ ¬Q3 | `RateBudget` / `OpenObligations` | **PROVED** (scenario / cap bound; DISPROVEN under caps; does **not** close Q3) |
| EQ-RATE-CAP-NC-02 | Non-ULM `three_body`, all engine caps: \(\log_{10}N\le-266<0\) ⇒ ¬Q3 | `RateBudget` / `OpenObligations` | **PROVED** (scenario / cap bound; DISPROVEN under caps; does **not** close Q3) |
| EQ-RATE-CAP-GAP-01 | Caps do **not** certify non-closure for the assumed 25 pm trap (RR-006; not Takahashi's ~25 fm TSC minimum) / ULM `three_body`; demand \(P_{\text{occ}}f_{\text{nuc}}C_{\text{lin}}E_{\text{enh}}\le10^{-23}\) | `RateBudget` | **PROVED** honesty **gap** over **SPEC** inputs (25 pm / ULM) — **not** evidence those channels close; does **not** close Q3 |
| EQ-RATE-DAQ-OCC-NC-01 | Planned DAQ sample-v1 has no occupancy observables; ineligible `RateOccupancyUnderwrite` ⇏ Q3 / EQ-OPEN-RATE-01 (Nat `would_close_if` ≠ experimental constraint) | `RateBudget` / `OpenObligations` | **PROVED** (non-closure / honesty; does **not** close Q3) |
| EQ-RATE-WITNESS-NC-01 | Planned/ARA DAQ occupancy/collective witness inputs + free \(10^{6}\) cap ⇏ `FreeCapRateClosure`; ⇏ Q3 / `lenr_proved` (BDS-399) | `RateBudget` / `OpenObligations` | **PROVED** honesty implications over **AX**-tagged witness kinds (does **not** close EQ-OPEN-RATE-01; ≠ EQ-RATE-DAQ-OCC-NC-01) |
| EQ-BBL-NR-01 | Hydro / collapse enhancement or scenario prior in a rate scenario ⇒ not a nuclear-rate proof | `CollapseBounds` | **PROVED** honesty implications over **AX**-tagged provenance kinds (IR `tag: AX` for the provenance contract; does **not** close any `EQ-OPEN-*`) |
| EQ-BBL-HEAT-NC-01 | Collapse UQ / hydro / campaign / planned DAQ sample-v1 MoE kinds ⇏ discovery-grade heat MoE (`HeatDiscoveryProof`); BDS-384 schema `lenr-ara-daq-sample-v1` ↔ `HeatMoEKind.daqPlannedSketch` binding ⇏ discovery / Q5 / `lenr_proved`; reported T/P/CR ⇏ discovery; even `HeatDiscoveryProof` ⇏ Q5 / `lenr_proved`; UQ percentiles ⇏ Q5 closed | `CollapseBounds` | **PROVED** honesty implications over **AX**-tagged heat-MoE kinds (does **not** close EQ-OPEN-YIELD-01; aligns with EQ-HEAT-SIG-NC-01) |
| EQ-COMP-03 | Illegal product of two capped engine totals \(=10^{10}\) | `Composition` | **PROVED** |
| EQ-TSC-GEOM-01/02 | FCC \(d_{DD}\) identity; \(\neq 25\,\mathrm{pm}\) trap | `NBody` | **PROVED** |
| EQ-TSC-Q-01 | \(47.6=2\times 23.8\) keV conversion | `NBody` | **PROVED** |
| EQ-TSC-CH-01 | Two-alpha final state ⇒ no primary \(\gamma\) required | `NBody` | **PROVED** (kinematics only) |
| EQ-COLL-LIN-01 | \(C=\min(N,10^6)\le 10^6\) | `NBody` | **PROVED** |
| EQ-3B-MASS-DOM-01 | ULM claimed only if \(m^*/m_e\ge 2.53\) | `NBody` | **PROVED** (domain) |
| EQ-SCALE-MHD-DOM-01 | MHD formulas not claimed at nuclear fm | `ScaleQED` | **PROVED** |
| EQ-QED-HE-NEG-01 | Heisenberg–Euler milli-unit identity \(\equiv 1\) | `ScaleQED` | **PROVED** |
| EQ-BBL-COMP-01 | Intra-group max of per-mechanism clamps; groups multiply | `Composition` | **PROVED** (algebra) |
| EQ-BBL-RP-DOM-01 | RP domain \(\mathrm{Ma}<0.3\); KM preferred otherwise; RP claim needs mode∧domain | `CollapseBounds` | **PROVED** (domain; **not** dynamics / LENR) |
| EQ-PRED-01 | Three-tier bubble prediction envelope | `Composition` | **DEF** mechanized |
| EQ-UQ-BF-01 | Approximate Bayes factor from log-evidence difference; algebraic self/antisymm/cocycle + ExpHom multiplicative cocycle / reciprocal / swap identities | `Decision` | **DEF** + algebraic **THM** (not empirical) |
| EQ-OPEN-EC-DEFICIT-01 | 0.1 eV vs 0.782 MeV millielectronvolt deficit (\(\sim 10^7\)) | `OpenQuestionBounds` | **PROVED** (stated numbers; does **not** close Q4) |
| EQ-OPEN-YIELD-NC-01 | Miles instantaneous band membership \(\not\Rightarrow\) `q5IntegratedYieldClosed`; integrated-band remainder ⇒ Q5 not closed | `OpenQuestionBounds` | **PROVED** (honesty lock; does **not** close Q5) |
| EQ-YIELD-MILES-EMP-NC-01 | Miles EMP ~2× heat/He kinds ⇏ `IntegratedYieldDischarge`; \(f=2\in[1,3]\) ⇏ Q5 / `lenr_proved` (BDS-395) | `OpenQuestionBounds` | **PROVED** honesty implications over **AX**-tagged Miles EMP kinds (does **not** close EQ-OPEN-YIELD-01; ≠ EQ-YIELD-EFF-NC-01) |
| EQ-YIELD-EFF-NC-01 | Missing retention/collection efficiency provenance (Miles EMP alone) ⇏ Q5 / EQ-OPEN-YIELD-01 | `YieldAccounting` / `OpenQuestionBounds` | **PROVED** (non-closure / honesty; does **not** close Q5) |
| EQ-YIELD-SIMULT-NC-01 | Non-simultaneous / efficiency-less He+calorimetry pairing ⇏ `SimultaneousPairedYieldDischarge`; ⇏ Q5 / `lenr_proved` (BDS-400) | `YieldAccounting` / `OpenQuestionBounds` | **PROVED** honesty implications over **AX**-tagged pairing kinds (does **not** close EQ-OPEN-YIELD-01; ≠ EFF / ≠ Miles EMP) |
| EQ-RAD-EFF-NC-01 | Bare detector UL without efficiency/geometry/heat-coincidence provenance ⇏ Q2 / EQ-OPEN-RAD-01 | `RadiationBounds` | **PROVED** (non-closure / honesty; does **not** close Q2) |
| EQ-MEV-LABEL-NC-01 | Named Hagelstein/Dicke/BEC labels without constrained matrix element + occupation ⇏ Q1 / EQ-OPEN-MEV-01 | `OpenQuestionBounds` | **PROVED** (non-closure / honesty; does **not** close Q1) |
| EQ-WH-PART-01 | Derived + remainder = 23.8 MeV; remainder > 0; + FGR still leaves Q1/Q3 open | `WorkingHypothesis` | **PROVED** (does **not** close Q1/Q3) |
| EQ-WH-BOUND-01 | Harmonic \(\Gamma_{\mathrm{ph}}/\Gamma_\gamma=0<10^{11}\) | `WorkingHypothesis` | **PROVED** (does **not** close Q2) |
| EQ-WH-FC-02 | FC class: \(S^N/N!<10^{-11}\) for all \(S\le10^{4}\), \(N\ge300048\); \(e^{-S}\le1\) bridge; ratio floor \(0<10^{11}\); γ branching full; alias `harmonic_dos_non_closure` | `RadiationBounds` | **PROVED** (class bound; does **not** close Q2) |
| EQ-RAD-CR39-NC-01 | CR-39 / track-etch confounder kinds ⇏ `GammaSuppressionProof`; confounder bag ⇏ Q2 / `lenr_proved` (BDS-394; pyyhtia2026) | `RadiationBounds` | **PROVED** honesty implications over **AX**-tagged track-etch kinds (does **not** close EQ-OPEN-RAD-01) |
| EQ-RAD-COINC-NC-01 | Bare detector UL without efficiency/geometry/time-coincidence ⇏ `GammaBrDischarge`; ⇏ Q2 / `lenr_proved` (BDS-398) | `RadiationBounds` | **PROVED** honesty implications over **AX**-tagged coincidence kinds (does **not** close EQ-OPEN-RAD-01; ≠ EQ-RAD-EFF-NC-01) |
| EQ-WH-DICKE-01 | Paper domain does not license Dicke \(N^2\); engine stays linear \(C\) | `WorkingHypothesis` | **PROVED** (constraint; composed with EQ-COLL-LIN-01) |
| EQ-WH-STOP-01 | \(2\times 23.8=47.6\) MeV; stopping \(\neq\gamma\) | `WorkingHypothesis` | **PROVED** (does **not** close Q1) |
| EQ-WH-NONCLOSE-01 | WH does not discharge Q1–Q3 OPEN predicates | `WorkingHypothesis` | **PROVED** (non-closure) |
| EQ-OVERLAP-01 | \((r_0/a)^3\) overlap bookkeeping skeleton | `Overlap` | **DEF** mechanized |
| EQ-OVERLAP-02 | Ensemble product ≠ nuclear rate | `Overlap` | **AX** honesty tag (DEF module) |
| EQ-WH-FC-01 | Poisson tail \(S/(N+1)<1\) for \(N\ge S\); \(\log_{10}P_N\le-7\times10^{5}<-11\) on the scan grid | `WorkingHypothesisBounds` | **PROVED** (bound; does **not** close Q2) |
| EQ-WH-PART-02 | \(E_{\text{derived}}+(Q-E_{\text{derived}})=Q\); remainder \(=0\iff E_{\text{derived}}=Q\) | `WorkingHypothesisBounds` | **PROVED** (identity; does **not** close Q1) |
| EQ-WH-DICKE-N-01 | \(\lfloor n_D V_{\text{dicke}}\rfloor=0\); no \(N\ge2\) Dicke count licensed | `WorkingHypothesisBounds` | **PROVED** (bound) |
| EQ-WH-CAP-01 | Capped \(P_{\text{occ}}f_{\text{nuc}}C_{\text{lin}}\) product bound; demand above cap unmet | `WorkingHypothesisBounds` | **PROVED** (bound; does **not** close Q3) |
| EQ-WH-NONCLOSE-02 | WH v2 bounds do not discharge Q1–Q3 OPEN predicates | `WorkingHypothesisBounds` | **PROVED** (does **not** close) |
| EQ-WH-MEV-CAP-01 | Engine-capped licensed channels leave remainder \(\ge R_{\min}>0\) (\(\mathrm{BR}_\gamma\le0.998\)); \(\gamma\)-route closure fails Q2; collapse/ENC hydro allocate 0 | `MeVRemainderCaps` | **PROVED** (bound; EQ-OPEN-MEV-01 stays **OPEN**) |
| EQ-MEV-COLLAPSE-NC-01 | Collapse / bubble / ENC hydro heat ⇏ `MevRemainderAllocatorDischarge`; ⇏ Q1 / `lenr_proved` (BDS-401) | `MeVRemainderCaps` | **PROVED** honesty implications over **AX**-tagged hydro allocator kinds (does **not** close EQ-OPEN-MEV-01; ≠ EQ-MEV-LABEL-NC-01; ≠ EQ-MEV-MATRIX-NC-01) |
| EQ-MEV-MATRIX-NC-01 | WH / phonon→nuclear channel labels + unconstrained \|M\|² / Bernoulli \(P_{\mathrm{occ}}\) ⇏ `ConstrainedMevMatrixDischarge`; ⇏ Q1 / `lenr_proved` (BDS-396) | `WorkingHypothesis` | **PROVED** honesty implications over **AX**-tagged matrix/occupation kinds (does **not** close EQ-OPEN-MEV-01; ≠ EQ-MEV-LABEL-NC-01) |
| EQ-PS-COUPLE-01 | Coupling residual \(\max(r_P,r_S)=0\) iff both residuals vanish; positive residual ⇒ not self-consistent | `PoissonSchrodinger` | **PROVED** (residual algebra only; aspirational; does **not** deploy FEM) |
| EQ-PS-DOM-01 | Zero permittivity ⇒ Poisson formula not claimed | `PoissonSchrodinger` | **PROVED** (domain) |
| EQ-PS-NONDEPLOY-01 | `publicBetaDeployed=false`; `lenrProved=false` | `PoissonSchrodinger` | **PROVED** (honesty invariant; does **not** close OPEN) |
| EQ-PS-TOL-01 | Exact self-consistency ⇒ within any \(\tau\); \(r>0\) never silently equals exact | `PoissonSchrodinger` | **PROVED** (tolerance axiom bookkeeping; does **not** deploy FEM) |
| EQ-EC-THRESH-01 | \(p+e^-\to n+\nu_e\) threshold \(0.782\,\mathrm{MeV}\) (eV Nat lock) | `WeakInteraction` | **PROVED** (identity; does **not** close Q4) |
| EQ-EC-GF-01 | \(G_F\times 10^{8}=1166\) PDG lock; \(G_F^2\) Nat square | `WeakInteraction` | **PROVED** (constant lock) |
| EQ-EC-SIGMA-01 | \(\sigma(1\,\mathrm{MeV})\lesssim 10^{-47}\,\mathrm{m}^2\) envelope; \(\sigma\propto E^2\) mono | `WeakInteraction` | **PROVED** (envelope + mono; Python ~\(10^{-48}\)) |
| EQ-EC-RATE-01 | Room-T Boltzmann exponent \(\ge 3\times 10^{4}\) ⇒ thermal EC negligible | `WeakInteraction` | **PROVED** (bound; does **not** close Q4) |
| EQ-OPEN-EC-BOUND-01 | \(E\le\) cap \(<0.782\,\mathrm{MeV}\Rightarrow\neg Q_4\) for 0.1–1 eV double-layer, 26 meV \(k_BT\), and 10–100 eV/atom caps; closing needs \(\ge 7820\) concentrated budgets; Q4 not refuted outright | `WeakInteraction` | **BOUNDED** (form-DISPROVEN under AX caps; does **not** close Q4) |
| EQ-EC-ENERGY-NC-01 | UI cosmetics / unlicensed mass-renorm ⇏ `MeasuredEcEnergyDischarge`; ⇏ Q4 / `lenr_proved` (BDS-397) | `WeakInteraction` | **PROVED** honesty implications over **AX**-tagged available-energy kinds (does **not** close EQ-OPEN-EC-01; ≠ EQ-EC-UI-NC-01) |
| EQ-EC-UI-NC-01 | UI gap-to-threshold cosmetics / scaffold without independent measurement ⇏ Q4 / EQ-OPEN-EC-01 | `WeakInteraction` | **PROVED** (non-closure / honesty; does **not** close Q4) |


## Definitions mechanized in this pass (not nature theorems)

| ID | Lean module | What is encoded |
|----|-------------|-----------------|
| EQ-BBL-LIM-01 | `CollapseBounds` | Pointwise clamp \(\min(\mathrm{raw},\mathrm{bound})\); reported \(T\)/\(P\) saturation identities |
| EQ-BBL-BOUND-01 | `CollapseBounds` | Emission-band / Moss-ion / shock-pressure ceilings + Mach×10 regime selector (ENG-BUBBLE-FUSION-01) |
| EQ-BBL-UQ-01 | `CollapseBounds` | UQ percentile keys \(\{5,25,50,75,95\}\), CR/\(\gamma\) tolerance percents, Sobol dim count |
| EQ-BBL-RP-DOM-01 | `CollapseBounds` | RP domain / KM-preferred / `rpFormulaClaimed` Assenbaum-style lemmas (ENG-RP-KM-01; **not** dynamics proof) |
| EQ-BBL-CR-CAP-01 | `CollapseBounds` | Hard-core \(C_{\max}=1000\) reporting clamp |
| EQ-PS-01 | `PoissonSchrodinger` | Parent continuum PS / FEM coupling sketch DEF (`ENG-ASPIRATIONAL-FEM-01`; paper-only) |

| EQ-PS-POISSON-01 | `PoissonSchrodinger` | Discrete Poisson residual bookkeeping (`ENG-ASPIRATIONAL-FEM-01`) |
| EQ-PS-SCHROD-01 | `PoissonSchrodinger` | Discrete Schrödinger residual bookkeeping (`E_eigen`) |
| EQ-PS-TOL-01 | `PoissonSchrodinger` | Explicit residual tolerance axiom \(r\le\tau\) (never silent \(r=0\)) |
| EQ-PRED-02 | `Composition` | Per-mechanism bound table (model input) |
| EQ-3B-SEQ-01 | `NBody` | Sequential two-stage chain, not Faddeev |
| EQ-NBODY-FGR-01 | `NBody` | Volumetric FGR bookkeeping \(n P\Gamma f C_{\mathrm{lin}}/\tau\); zero-occ and linear-collective lemmas |
| EQ-TRAP-DEF-01 | `NBody` | Trapped-state bookkeeping; \(f_{\mathrm{nuc}}\) unconstrained |
| EQ-TSC-STOP-01 | `NBody` | Alpha stopping \(\neq\) prompt-photon transfer mode |
| EQ-TRAP-TAU-01 | `Constants` | \(\tau=10^{-20}\,\mathrm{s}\) integer-scaled input |
| EQ-OVERLAP-01 | `Overlap` | \((r_0/a)^3\) bookkeeping skeleton; nuclear-radius / orbital-scale anchors |
| EQ-OVERLAP-02 | `Overlap` | Ensemble product tagged upper-bound count \(\neq\) nuclear rate |
| EQ-OPEN-MEV-01 … EQ-OPEN-YIELD-01 | `OpenObligations` | Undischarged closure predicates + non-closure implications |
| EQ-RAD-DET-01 | `RadiationBounds` | Detector-UL flag mirrors (`detector_ul_not_proof`); UL flag falsifies assumed branch only |
| EQ-WT-TIER-01 | `WeightHonesty` | Claim-tier ×100 locks + five-factor \(W_*\) sum; Approximate scores ≠ lab posteriors |
| EQ-WT-SCENARIO-01 | `WeightHonesty` | `scenario_table_not_posterior` + `lenr_proved=false`; high `final_score` ⇏ nature proof |
| EQ-OPEN-YIELD-BAND-01 | `OpenQuestionBounds` | Instantaneous Miles EMP band vs integrated 100–\(10^4\) remainder |
| EQ-OPEN-AFFIRM-01 | `OpenQuestionBounds` | Runway-accurate affirmative would-close-if underwrites (Q1–Q5): numeric half ∧ still_missing; constructive Eligible constructors; Eligible ⇒ still_missing; Decidable Eligible + `decide` smoke; legacy numeric halves alone ⇏ Eligible; Eligible ⇏ `lenr_proved` |
| EQ-YIELD-ACCT-01 | `YieldAccounting` | Expected He-4 yield duty-cycle bookkeeping (no observed yield input) |
| EQ-YIELD-EFF-NC-01 | `YieldAccounting` / `OpenQuestionBounds` | Retention/collection efficiency provenance required; Miles EMP alone ⇏ Q5 |
| EQ-WH-ENP-01 | `WorkingHypothesis` | Coupled WH ledger (geometry, occupation, operator) |
| EQ-WH-FLOOR-01 | `WorkingHypothesis` | Floor identity \(R_{\mathrm{mode}}\ge R_{\mathrm{obs}}\) |

`OpenObligations.lean` proves only that *stated deficits imply non-closure* (positive remainder, two-body \(\log_{10}N<0\), energy deficit, yield discrepancy). `OpenQuestionBounds.lean` adds would-close-if lemmas, the Q4 millielectronvolt deficit identity, and (pass 2) runway-accurate `Q1`–`Q5` affirmative underwrites (`EQ-OPEN-AFFIRM-01`) so legacy numeric halves alone are not Eligible. `WorkingHypothesisBounds.lean` adds the WH-ENP-01 v2 bounds (Poisson multi-phonon tail, general partition, Dicke count, engine-cap product) as identities / bounds over integer-scaled inputs; the Franck–Condon displaced-oscillator model is a labelled model assumption and the \(-7\times10^{5}\) bound is a conservative integer cap on the Python `lgamma` value. None of these modules discharges any open obligation.

## Axioms / hypotheses (not theorems of nature)

| ID | Note |
|----|------|
| EQ-TUN-BAND-01 | Enhancement band / cap is a **model assumption** (RR-001) |
| EQ-MILES-EMP-01 | Miles heat–helium correlation remains `EMP` |
| EQ-TRAP-SEP-01 / EQ-TRAP-TAU-01 | 25 pm and \(10^{-20}\,\mathrm{s}\) are inputs, not derivations |
| EQ-UQ-PRIOR-01 / EQ-UQ-BF-01 | Oracle B priors and approximate Bayes factor are definitions; proved Int/Nat identities (self-zero, antisymm, cocycle, ExpHom multiplicative cocycle / reciprocal / swap) do **not** flip OPEN rows |
| `RealShim.expZ_strict_mono` / `expZ_zero` | **Exactly two** labelled analysis bridges (F02). Int proxy forces `¬ (0 < expZ (-1))` (F01). `TypedProxies.OrderingProxy` ⇏ `Probability`; per-theorem rows in `AxiomManifest`. See [AXIOM_INVENTORY.md](AXIOM_INVENTORY.md). Full mathlib upgrade **parked** (`formalization/lean_mathlib/` sketch only) unless Diadon arms it. |

## Open obligations (unchanged)

| ID | Topic |
|----|-------|
| EQ-OPEN-MEV-01 | MeV energy gap |
| EQ-OPEN-RAD-01 | Radiation suppression |
| EQ-OPEN-RATE-01 | Rate closure |
| EQ-OPEN-EC-01 | Electron-capture energy source |
| EQ-OPEN-YIELD-01 | Integrated yield discrepancy |

**New DEF/THM rows (reviewer-pack pass, still OPEN obligations):** `EQ-BRANCH-LATTICE-01`, `EQ-WHEN-THRESH-01`, `EQ-WHEN-DUTY-01`, `EQ-MECH-PATH-01`, `EQ-OPEN-EC-DEFICIT-01`, `EQ-OPEN-YIELD-BAND-01`, `EQ-OPEN-AFFIRM-01` — Lean `WhenHow.lean` / `Branching.lean` / `OpenQuestionBounds.lean`; no measured branching or nature theorem.

**Affirmative would-close-if pass (still OPEN Q1–Q5):** `EQ-OPEN-AFFIRM-01` — `OpenQuestionBounds.lean` densifies runway-accurate underwrites so remainder=0 / ratio≥target / log≥0 / E≥threshold / ΔN=0 alone are **not** affirmative Eligible. `Eligible` records **caller-asserted** Bool/Nat flags shaped like IR `still_missing` witnesses — Lean does **not** read or verify IR evidence behind those flags (Q1–Q4 same pattern; Q2 `LatticeEligible ∨ DetectorEligible`). Even Eligible underwrites keep `affirmativeUnderwriteLenrProved` / `lenrProved` false. Constructive Eligible constructors cover Q1–Q5 with Eligible ⇒ still_missing **flag** projections; Q2 projections are **branch-specific** (lattice Eligible projects absorption-cited; detector Eligible projects efficiency / geometry / heat-coincidence — a lattice-only Eligible record does **not** project detector flags). `Decidable` Eligible instances enable `decide` smoke locks — lake-checkable would-close-if; still does **not** discharge any `EQ-OPEN-*`.

**WeakInteraction pass (still OPEN Q4):** `EQ-EC-THRESH-01`, `EQ-EC-GF-01`, `EQ-EC-SIGMA-01`, `EQ-EC-RATE-01` — Lean `WeakInteraction.lean` locks Fermi \(G_F\), \(\sigma\) envelope, and Boltzmann thermal-rate bound against `weak_interaction.py`. These are honest identities / bounds only; they do **not** discharge `EQ-OPEN-EC-01`.

**Weight-honesty pass (still OPEN obligations):** `EQ-WT-TIER-01`, `EQ-WT-SCENARIO-01` — Lean `WeightHonesty.lean` locks claim-tier multipliers, five-factor \(W_*\) sum, and the `scenario_table_not_posterior` ranking envelope. DEF / Approximate bookkeeping only; high `final_score` does **not** prove LENR or flip any `EQ-OPEN-*`.

**EC bound pass (still OPEN Q4):** `EQ-OPEN-EC-BOUND-01` — `WeakInteraction.lean` proves that per-atom electrostatic / thermal reservoirs under the `EQ-CM-BUDGET-01` cap (10–100 eV/atom) and the 0.1–1 eV double-layer band cannot satisfy `q4ElectronCaptureSourceClosed` (`cm_budget_form_cannot_close`). This is BOUNDED / form-DISPROVEN under those `AX` caps, not CLOSED: `q4_not_refuted_outright` keeps the obligation logically open, Widom–Larsen mass renormalization stays SPEC, and `ec_bounds_keep_honesty_locks` keeps `condensedMatterPathToThreshold` and `lenrProved` false.

**RAD FC class pass (still OPEN Q2):** `EQ-WH-FC-02`, `EQ-RAD-DET-01` — Lean `RadiationBounds.lean` proves the displaced-oscillator FC tail below \(10^{-11}\) over the whole licensed \(S\)/\(N\) domain (deriving the EQ-WH-FC-01 cap and literals) and mirrors `branching_model.py` detector flags. The \(e^{-S}\le1\) bridge is mechanized (`RealShim.expZ_neg_le_one`, `poisson_exp_neg_le_one`). BOUNDED / class-DISPROVEN for harmonic + FC model classes only; does **not** discharge `EQ-OPEN-RAD-01`.

SPEC mechanisms (TSC, Hagelstein, KG–RP, Widom–Larsen mass renormalization) remain claim-tiered speculative modules — not Lean theorems. N-body IR (`EQ-TSC-*`, `EQ-TRAP-*`, `EQ-3B-*`, `EQ-NBODY-*`) does **not** change the OPEN table. There is no `theorem lenr_occurs`. Auto-persisted simulation campaigns (`formalization/predictions/campaign_invariants.json`) are **model outputs**; more runs do not discharge this table or set `lenr_proved`.

## How to reproduce

```bash
python formalization/scripts/check_ir.py
python formalization/scripts/diff_code_literals.py
python formalization/scripts/check_typed_proxies.py
cd formalization/lean && lake build
```

## Related docs

- [AXIOM_INVENTORY.md](AXIOM_INVENTORY.md) — RealShim F01/F02 custom-axiom count, paper crosswalk, negative-arg note
- [CLAIM_TAXONOMY.md](CLAIM_TAXONOMY.md)
- [MATH_AUDIT_2026.md](MATH_AUDIT_2026.md)
- [TRACEABILITY_MATRIX.md](../REVIEW_2026/TRACEABILITY_MATRIX.md)
- Paper appendix: mechanized consistency (Lean) in `A_Unified_Theoretical_Framework_for_LENR.md`
