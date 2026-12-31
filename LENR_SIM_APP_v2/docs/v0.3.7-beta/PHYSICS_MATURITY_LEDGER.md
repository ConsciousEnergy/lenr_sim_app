# Physics maturity ledger — v0.3.7-beta (+ v0.3.8 fidelity axes)

**Narrative source of truth.** Machine twin: [`physics_maturity_ledger.json`](./physics_maturity_ledger.json).  
**Hard line:** Lean / algebra proving non-closure or bounds ≠ proving LENR in nature (`lenr_proved: false`).  
**Current status (2026-12-30):** companion markers stay **`0.4.4-beta`**. `lenr_proved` stays false. All five `EQ-OPEN-*` rows stay OPEN. The v0.4.4 closeout did not raise a claim tier and did not edit the JSON/YAML ledger twins. Historical review notes below that recorded markers `0.4.3-beta` stay as the record of those trains.

**Closure runway (draft only):** what would later discharge or falsify each
`EQ-OPEN-*` — rows stay **OPEN** — see
[`../v0.3.9-beta/EQ_OPEN_CLOSURE_RUNWAY.md`](../v0.3.9-beta/EQ_OPEN_CLOSURE_RUNWAY.md).

## Independent maturity axes (do not collapse)

| Axis | Meaning | Where surfaced |
|------|---------|----------------|
| `model_fidelity` | How faithfully the module represents named author equations / phenomenology | Theory list/run `per_theory`, Theory Testbed chips |
| `empirical_support` | Evidence class for the *claim*, independent of simulator fidelity | Same; never fused with fidelity into one score |
| `claim_tier` | Existing governance scoring weight | Theory Testbed / analytics |
| Established-physics compatibility | Conventional baselines and nulls | `quantum_tunneling`, `null_recombination`, screening-as-shared |

Fidelity ≠ validity. `EQ-OPEN-*` remain OPEN.

| id | module path | UI surface | claim_tier | model_fidelity | empirical_support | proof_status | artifacts | beta_label | R&D_next | priority |
|----|-------------|------------|------------|----------------|-------------------|--------------|-----------|------------|----------|----------|
| EQ-OPEN-MEV-01 | `backend/app/physics_engine/open_questions.py` | Open Questions / WH lab | speculative_exploratory | n/a (open Q) | speculative | **OPEN** — Lean partition/non-closure + `EQ-OPEN-AFFIRM-01` constructive/Decidable Eligible (remainder=0 alone ⇏ Eligible; needs constrained \|M\|² + occupation `still_missing`) | md,json,lean,tex | Speculative | Analytical phonon→nuclear channel | P0 |
| EQ-OPEN-RAD-01 | `open_questions.py`, `many_body/wh_bounds.py` | Open Questions | speculative_exploratory | n/a | speculative | **OPEN** — Lean harmonic/FC bounds ≠ closure; AFFIRM lattice/detector Eligible constructors + Decidable (ratio-alone / bare UL ⇏ Eligible) | md,json,lean,tex | Speculative | Analytical Γ_ph/Γ_γ | P0 |
| EQ-OPEN-RATE-01 | `open_questions.py`, `unified_lenr_model/reaction_rate_engine.py` | Open Questions / Unified | speculative_exploratory | n/a | speculative | **OPEN** — Lean two-body log₁₀N non-closure; AFFIRM Eligible needs experimentally constrained occupancy/collective (log≥0 alone ⇏ Eligible); F05 gate split: nonzero ≠ detectability ≠ power ≠ empirical | md,json,lean,tex | Speculative | Lattice rate under engine caps | P0 |
| EQ-OPEN-EC-01 | `open_question_details.py`, `theories/widom_larsen.py`, `physics/weak_interaction.py` | Open Questions / Theory | speculative_exploratory | n/a | speculative | **OPEN** — Lean deficit + WeakInteraction \(G_F\)/σ/Boltzmann bounds only; AFFIRM E≥threshold alone ⇏ Eligible (≠ closure) | md,json,lean,tex | Speculative | Condensed-matter ≥0.782 MeV path | P0 |
| EQ-OPEN-YIELD-01 | `open_question_details.py` | Open Questions | empirical_lenr_correlation | n/a | empirical_band | **OPEN** — EMP band DEF, not discharge; AFFIRM ΔN=0 alone ⇏ Eligible (needs simultaneous heat+He + efficiency); F09 exact algebraic zero ≠ empirical tolerance; null/underflow/uncomputed ≠ measured residual=0 | md,json,lean,tex | Beta | Duty-cycle vs Miles band | P0 |
| WH-ENP-01 | `working_hypothesis.py`, `many_body/wh_bounds*.py` | Open Questions WH | speculative_exploratory | exploratory | speculative | Does not close OPEN | md,json,lean | Speculative | Keep exploratory; no UI closure | P0 |
| ENG-BUBBLE-FUSION-01 | `backend/app/physics/bubble_fusion.py` + Bubble Fusion UI | `/bubble-fusion` | approximate | approximate | contested | Clamp/UQ/CR-cap DEF Lean (`EQ-BBL-LIM/BOUND/UQ/CR-CAP-01`); dynamics still approximate — **not** nature proof | md,json,tex,lean | Approximate / Beta | Keep EQ-OPEN-* open; EOS/FEM still deferred | P1 |
| ENG-RP-KM-01 | `physics_engine/bubble_solver.py`, `bubble_lattice_interaction.py` | Unified `/unified-theory` + BF | approximate | approximate | established_hydro | **Approximate (live):** RP low-Mach; KM auto when Mach≥0.3 — domain lemmas `EQ-BBL-RP-DOM-01`; hydro ODE, **not** nuclear-rate proof | md,json,lean,tex | Approximate | Monitor domain limits; keep EQ-OPEN-* open; EOS/FEM still aspirational | P1 |
| ENG-WKB-01 | `physics/wkb_tunneling.py`, Quantum Tunneling UI | `/quantum-tunneling` | established_reference | high | established | **Beta (live):** WKB/Gamow algebraically verified (`EQ-GAMOW-01`); screening domain-limited; F07 accuracy license `EQ-ASSEN-ACC-01` (\(U_e/E\le\varepsilon\)); no physical Assenbaum outside license | md,json,lean | Beta | Domain badges for screening | P1 |
| ENG-THEORY-PIPELINE-01 | `theory_protocol.py` + theories/* + `theory_scoring.py` / avenue ranking | Theory Methods / Unified | speculative_exploratory (default) | per-theory | per-theory | Per-theory analytics + WeightHonesty DEF (`EQ-WT-TIER-01` / `EQ-WT-SCENARIO-01`); Lean `TheoryStubHonesty` ARA P0 registry + `holmlid_udh_not_kim_bec`; null controls; scores ≠ lab posteriors; **Widom ARA P1 partial** (`widom_larsen_p1_v1`: β₀/Q/EC benchmarks + free `ULM_CHAIN_*` isolation; speculative; ⇏ EQ-OPEN-EC-01); **Hagelstein ARA P1 partial** (`hagelstein_phonon_p1_v1`: Q/\(N=Q/\hbar\omega\) energy accounting + free coupling/branching bridges; no rates from phonon count; speculative; ⇏ EQ-OPEN-MEV-01) | md,json,lean | Speculative | Keep axes separate; never flip OPEN via score; Widom/Hagelstein free bridges stay free | P1 |
| ENG-SCREEN-CASIMIR-01 | screening / Casimir / CR² composition | Unified / Theory | approximate | approximate | domain_limited | Domain validity gaps (§9C) | md,json | Approximate | Domain gates in UI | P2 |
| ENG-STUB-EM-MHD-01 | EM PML, MHD two-fluid TODO, heat grid, n/γ | Advanced / internal | stub | incomplete | n/a | Incomplete solvers | md,json | Beta | Finish or hide from public beta | P2 |
| ENG-ASPIRATIONAL-FEM-01 | FEM / Poisson–Schrödinger / COMSOL-class | Theory Methods / paper §3.1 | aspirational | aspirational | n/a | **Aspirational (NOT live):** continuum DEF `EQ-PS-01` + residual/domain/tolerance/non-deploy Lean (`EQ-PS-*`); never public-beta numerics; does **not** close EQ-OPEN-* | md,json,lean | Aspirational | Keep Methods honesty alert; Phase C roadmap only | P3 |
| ENG-WEAK-01 | `physics/weak_interaction.py` Fermi \(G_F\) / σ / Boltzmann EC | Open Questions / paper §2.4 | established_reference (Fermi bookkeeping) | high (PDG/Fermi algebra) | n/a (not a LENR claim) | **PROVED identities only:** `EQ-EC-THRESH/GF/SIGMA/RATE-01` in `WeakInteraction.lean`; **does not** close `EQ-OPEN-EC-01`; `lenr_proved` false | md,json,lean | Reference bookkeeping | Keep Q4 OPEN; no Widom SPEC promotion | P1 |
| ENG-SANTILLI-ICNF-01 | `theories/santilli_icnf.py` D+C→N arc stub | Theory Methods / `/models/santilli_icnf.html` | speculative_exploratory | phenomenological | speculative | **PROVED honesty NC:** `EQ-THEORY-STUB-NC-01` (`TheoryStubHonesty.lean`) — decidable `IsHonestPhenomenologicalStub`; ARA P0 registry; milli-MeV `10339` agreement lock; no invented rate; 0 W; claimed ~10.339 MeV **label** only; ⇏ discovery MoE / `lenr_proved` / any EQ-OPEN-*; cite `kadeisvili2013` (related `santilli2007` not modeled) | md,json,lean | Speculative stub | Keep stub; refuse fabricated MoE; magnecule / Lie-admissible deferred | P2 |
| ENG-LIQUID-PHASE-PD-01 | `theories/liquid_phase_pd.py` Phase B materials helper | Theory Methods / liquid-phase overlays | speculative_exploratory | phenomenological | speculative | **PROVED honesty NC:** `EQ-LIQUID-PHASE-PD-NC-01` / `EQ-LIQUID-ZSTAR-NC-01` (`LiquidPhaseHonesty.lean`) — 0 W; solid \(Z^*\) model assumption; liquid \(Z^*\) GAP refuse; ⇏ `lenr_proved` / EQ-OPEN-* | md,json,lean | Speculative helper | Keep helper; refuse liquid \(Z^*\) wattage; never blend Ni | P2 |
| ENG-LIQUID-PHASE-NI-01 | `theories/liquid_phase_ni.py` Phase B materials helper | Theory Methods / liquid-phase overlays | speculative_exploratory | phenomenological | speculative | **PROVED honesty NC:** `EQ-LIQUID-PHASE-NI-NC-01` / `EQ-LIQUID-ZSTAR-NC-01` (`LiquidPhaseHonesty.lean`) — 0 W; solid \(Z^*\) model assumption; never blends Pd; ⇏ `lenr_proved` / EQ-OPEN-* | md,json,lean | Speculative helper | Keep helper; refuse liquid \(Z^*\) wattage; never blend Pd | P2 |


## Seed sources

- `LENR_SIM_APP_v2/backend/app/physics_engine/open_questions.py`
- `docs/FORMALIZATION/FORMAL_PROOF_STATUS.md`
- `LENR_SIM_APP_v2/docs/PHYSICS_EQUATION_VERIFICATION.md`
- Theory Methods honesty alert on `TheoryPage.jsx`
- `docs/v0.3.8-beta/CMNS_MODEL_FIDELITY_RESPONSE.md`

## Literature honesty notes (cite-only; status unchanged)

- **EQ-OPEN-RAD-01:** Pyyhtiä et al. 2026 (`pyyhtia2026`, DOI 10.1016/j.jelechem.2026.120104) strengthens experimental support that electrolytic HER nanobubble cavitation damages CR-39 and confounds SPAWAR/Mosier-Boss-class pit=nuclear interpretations. Obligation remains **OPEN**; `lenr_proved` false.
- **ENG-BUBBLE-FUSION-01:** Cite Pyyhtiä 2026 beside Taleyarkhan / Mulnix cavitation peers as electrolytic cavitation / detector-confounder evidence. Nuclear pathway remains **modelled enhancement / contested hydro**; clamp/UQ Lean DEFs unchanged; EQ-OPEN-* stay OPEN.
- **Widom ARA P1 (ENG-THEORY-PIPELINE-01 / EQ-OPEN-EC-01):** tip-`dev` `widom_larsen_p1_v1` adds author-faithful β₀≈2.531 / Q≈1.293 MeV / kinetic-EC≈0.782 MeV bookkeeping, AuthorYear cites (`widomlarsen2006`, `tennfors2013`), and isolates `ULM_CHAIN_RATE_TO_ENHANCEMENT` as free. Speculative tier unchanged; **EQ-OPEN-EC-01 stays OPEN**; `lenr_proved` false.
- **Hagelstein ARA P1 (ENG-THEORY-PIPELINE-01 / EQ-OPEN-MEV-01):** tip-`dev` `hagelstein_phonon_p1_v1` adds author-faithful Q≈23.8 MeV / \(N\approx5.75\times10^{8}\) at 10 THz energy accounting, AuthorYear cites (`hagelstein2012`, `hagelstein2015`, `guffey2016`), and isolates `coupling_strength` + `BRANCHING_TO_ENHANCEMENT` as free (no rates from phonon count). Speculative tier unchanged; **EQ-OPEN-MEV-01 stays OPEN**; `lenr_proved` false.
- **ENG heat-bridge honesty (ENG-HS-01/03 labels):** unified null on unbridged literature-positive Miles/Kasagi-class cells ≠ measured residual=0 ≠ literature Q; `letts_laser` off-protocol dominance stays gated. Labels only — **no fake heat bridge**, no invented rates, `lenr_proved` false, EQ-OPEN stay OPEN.
- **Joint observation MVP (F05/F09/F10/F15, R2-11):** synthetic shared event ledger (`datasets/joint_observation_mvp.v1.json` + `physics_engine/joint_observation_ledger.py`) links heat/He/radiation to one `event_id`; typed instrument nulls (missing ≠ 0); exact algebraic vs empirical equivalence predicates; H0/H1/H2 discrimination design. **Not** calibrated lab likelihood, **not** mechanism ID from RAD OR alone, **not** EQ-OPEN discharge; `lenr_proved` false.

## Lean computable honesty (tip-`dev` #549–#553; status unchanged)

Lean now *computably* densifies would-close-if and stub honesty without discharging obligations:

| Surface | What Lean proves more accurately | Still OPEN / locked |
|---------|----------------------------------|---------------------|
| `EQ-OPEN-AFFIRM-01` (`OpenQuestionBounds`) | Constructive Eligible constructors Q1–Q5; Eligible ⇒ `still_missing` witnesses; `Decidable` Eligible + `decide` smoke; legacy numeric halves alone ⇏ Eligible; Eligible = caller assertion ≠ lab evidence; Eligible provenance/hash/units unbound on AFFIRM; FORM-IMPORT attest path + `ImportSource` sum type (Synthetic excluded by construction; auth ≠ physical correctness) (F13) | All five `EQ-OPEN-*` stay **OPEN**; `affirmativeUnderwriteLenrProved = false` |
| `TheoryStubHonesty` | Santilli milli-MeV `10339`; `IsHonestPhenomenologicalStub`; ARA P0 registry; Holmlid ≠ `kim_bec` | Stubs stay phenomenological; ⇏ discovery MoE / EQ-OPEN |
| `LiquidPhaseHonesty` (#549) | Pd/Ni helpers 0 W; solid \(Z^*\) model assumption; hosts never blend | Liquid \(Z^*\) GAP; ⇏ EQ-OPEN / `lenr_proved` |

## Review 03 densify (tip-`dev` #602–#627; honesty only)

Plain-language record of what the Review 03 train changed on `dev`. No row above
moved tier. Every item is either a bug fix that makes an output more honest, a
label change, or a standalone paper-reproduction tool that scoring does not read.
Diff notes with old → new values are in
[`../v0.4.3-beta/`](../v0.4.3-beta/) (`REVIEW03_*`). The JSON and YAML ledger
twins were not edited: no row, tier or `proof_status` field changed.

| Ledger row touched | What changed (PR) | What it does **not** change |
|--------------------|-------------------|------------------------------|
| ENG-THEORY-PIPELINE-01 (rate path) | One rate evaluator now serves both the point rate and its uncertainty, with model IDs (#617). Reaction identity (host vs loaded isotope, one μ/η/pair-density derivation) is explicit and typed (#613). Host-site, electron and interstitial densities are separate; Pd loaded density ×45.97 and two-body n² ×2113 (#614). Thermal ⟨σv⟩ is a Maxwellian average in log space; D+D at 320 K moved from log₁₀ −2558 (underflow) to −229.96 (#618). Rate uncertainty reports valid/excluded counts, says "unavailable" instead of 0.0 … 0.0, and no longer claims a default two-body interval (#619, #617). | Tiers, scoring weights, `EQ-OPEN-RATE-01` (stays **OPEN**). A finite log rate is not a detectable rate. |
| EQ-OPEN-EC-01 / ENG-WEAK-01 | One shared mass threshold `(m_n − m_p)/m_e = 2.531` replaces a 3.531 in the three-body engine; sub-threshold Boltzmann factors are kept in log₁₀ with a status instead of an exp(−700) clamp; the fixed 1 MeV weak σ is labelled a scenario assumption (#615). | Mass enhancement stays speculative. `EQ-OPEN-EC-01` stays **OPEN**. Opening a channel in the code is not evidence it operates in nature. |
| ENG-WKB-01 (screening) | Screening keeps three separate numbers: the uncapped physical value, the chart ceiling and the scenario constraint. `declared_approximation_relative_error` is now `expansion_parameter` (U_e/E is a small parameter, not an error bound; the probe at x = 0.099 is 0.4011). Unlicensed screening is reported as omitted, not as 1.0 applied (#616). Lean `Assenbaum.accuracyLicensed` now requires E_kin > 0 (#604, #611). | The accuracy license (`EQ-ASSEN-ACC-01`, ε = 0.1) is still a model assumption. No tier change. |
| ENG-WKB-01 (new comparison tool) | `screened_wkb` harness (#627) compares bare Coulomb, Thomas–Fermi, Yukawa, constant shift, dielectric and the EQPET Vs1 potential for D+D. Gates run first (bare-Coulomb limit, turning points, mesh convergence); if any fails, comparisons are withheld. EQPET rows are labelled `author_hypothesis_unconfirmed`. | Barrier factors at fixed energy, not rates. D+D only. No default dielectric constant, so that row is `not_computable` until one is supplied. Not in the 30-theory registry; nothing in `app/` imports it. Static Thomas–Fermi stays far below the cited Pd screening range (anomalous-screening gap is **not** closed). |
| ENG-RP-KM-01 | RP and KM now run side by side on identical inputs at three step/tolerance levels, with each extremum carrying its own time (#610). The KG-RP block's time basis was wrong by a factor of `num_cycles`; Pd-D flipped from "locked" to unlocked, and the open-question oracle's phonon-hypothesis log-evidence moved −1.0 → −1.5. Pressure is reported as separate fields (static, acoustic, internal gas, vapor) that are never summed, and phase stays `unknown` unless declared (#608). | **Open finding, not fixed:** the production minimum radius comes from a 1000-points-per-cycle output grid and misses the sharp collapse (Pd-D RP 8.21 µm vs 0.077 µm resolved). At their own resolved peak Mach, both RP and KM leave their validity band in both review scenarios. Correcting production extrema waits on a re-baseline decision. ENG-RP-KM-01 stays **Approximate**. |
| ENG-THEORY-PIPELINE-01 (`takahashi_tsc`) | Labels only (#607): the E_G/(4·coherence) barrier is a simulator surrogate, the exp(−200) clamp status is shown, the 4-sites-per-cell count, 1 cm³ reference volume, 0.85 weight and 25 pm trap are labelled assumptions, products are stated as the hypothesis's claim. Rate is now formation density `Q_tsc` times per-cluster yield `η`; **no default `Q_tsc`** (status `not_computable` until supplied) (#623). | Tier stays speculative. The author's ≈6×10¹⁹ TSC s⁻¹ mol⁻¹ Ni is documentation only, not a default. |
| ENG-THEORY-PIPELINE-01 (`takahashi_tsc` paper benchmarks) | Three standalone reproduction tools, outside the 30-theory registry, each reporting `listing_faithful` and corrected modes side by side and tagged `paper_model_estimate` / `not_a_measurement`: EQPET/GWF2/HMEQPET barrier benchmark (#624); deterministic base Langevin (#625); and the interactive `Paper benchmark — Takahashi TSC` panel at `/paper-benchmark-tsc` with a required-rate calculator on the 47.6 MeV channel (#626). | **Recorded misses stay misses.** Against Diadon's ±5% (times) and ±2% (lengths): listing-faithful old face 1.450 fs is inside 5% of 1.4 fs; new face 2.809 fs vs 3.6 fs, muonic midpoint 0.700 pm vs 0.79 pm, and D3+ midpoint 79.5 pm vs 85 pm are **recorded misses**, not retuned and not a successful reproduction. The gradient-consistent mode misses the old face (1.745 fs), the new face (3.154 fs) and D3+ (90.7 pm) too. The z=1.41 shared-force rows agree to 0.317% worst case (print rounding) and are **not** a DDL2 reproduction. DDL2 end-state reproduction stays parked. Nothing here feeds scoring, `EQ-OPEN-*` or tiers. |
| Consistency calculator (M07) and rate budget (L03) | Forward and inverse `P/(εQ)` calculator with explicit ε (no default) and per-channel Q (#620). The −40 paper-benchmark comparator is labelled "Paper benchmark" and kept separate from the active expected-event count (#621). | `EQ-OPEN-RATE-01` stays **OPEN**. Outputs are conditional requirements, not predicted yields. |
| Honesty of badges and views | Unified Theory badges now name the predicate they test (#606). Results lead with a scientific conclusion, with AFFIRM / EQ-OPEN / provenance behind expanders (#622). WebGL failure shows synchronized 2-D plots (#605). | Wording and layout only. |
| Validation corpus (M12) | Frozen lab-level train/holdout split with predeclared exclusions, null residuals against the chemical/thermal null, and guards so fitting data is never reused as validation (#609). | **Current holdout result: 0 computable residuals, so `insufficient_holdout_data`.** That is the honest state of the corpus. A pass would be a model check on a frozen split, not experimental proof. Independent lab reproduction (`EQ-REP-01`) stays a human gate. |
| Test and baseline support | Pre-Review 03 baselines and goldens frozen (#602); independent first-principles fixtures written without importing the implementation (#612). | No physics change. |

Verification of the constants these items lean on is in
[`PHYSICS_EQUATION_VERIFICATION.md`](../PHYSICS_EQUATION_VERIFICATION.md) §9E.
Those rows are marked **WOLFRAM PENDING**: only a local CODATA recomputation was
possible, and one listing constant (`fmrev` = 4.77e4) differs from it by −0.45%.

Hard locks at that train: markers **`0.4.3-beta`**; `lenr_proved` false; all five `EQ-OPEN-*` OPEN; no claim tier raised; RH / theta never into scoring.

## Review 06/07 densify (tip-`dev` #638–#647; display honesty only)

Plain-language record of the Review 06/07 hydro-display train. No row above moved
tier and no JSON/YAML twin field changed. Nothing here is a new physics result.

| Ledger row touched | What changed (PR) | What it does **not** change |
|--------------------|-------------------|------------------------------|
| ENG-RP-KM-01 (retained grid) | The 200-sample collapse curve keeps endpoints, min/max radius, signed wall-speed extrema and fitted vertices from the full solver output. At 1.5 bar the shown max wall speed is 324.253 m/s (was 81.041) and the curve ends at 100 µs (was 99.550) (#640). | Solver, enhancement inputs and default pressure are unchanged. Status stays **Approximate**. |
| ENG-RP-KM-01 (pressure) | Opt-in enhancement pressure choice `lenr-enhancement-pressure-choice-v1`: `reporting_proxy` (default) or `gas_law` (#639). Opt-in engine-only zero-drive diagnostic comparing no field, shipped E0 = 1e8 V/m (about 44,270.94 Pa Maxwell stress) and a hypothetical rebalanced gas inventory; the field scaling, sign and vacuum permittivity are code assumptions (#638). | No default numeric change. The 0.1 bar API floor stays. The diagnostic is not a prediction about any device. |
| Display and export honesty (no engine row) | One shared stored-sample clock (#641); Illustration vs Inspect toggle (#642); completed runs frozen under a run ID (#643); preview/fallback output labelled and kept out of scientific exports (#644); CSV quoting and "unavailable" instead of 0 (#645); engine-driven chart titles, µs axis and "simulated, not laboratory" badges (#646); Export menu, blank-capture refusal, mobile layout and a11y wording (#647). | Wording, layout and file-naming only. Companion-software output stays model output, never an observation. |

Hard locks at that train: markers **`0.4.3-beta`**; `lenr_proved` false; all five `EQ-OPEN-*` OPEN; no claim tier raised; RH / theta never into scoring.

Current hard locks (2026-12-30): markers **`0.4.4-beta`**; `lenr_proved` false; all five `EQ-OPEN-*` OPEN; no claim tier raised; RH / theta never into scoring.
