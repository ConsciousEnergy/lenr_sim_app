# Physics maturity ledger — v0.3.7-beta (+ v0.3.8 fidelity axes)

**Narrative source of truth.** Machine twin: [`physics_maturity_ledger.json`](./physics_maturity_ledger.json).  
**Hard line:** Lean / algebra proving non-closure or bounds ≠ proving LENR in nature (`lenr_proved: false`).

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

Hard locks: markers **`0.4.1-beta`**; `lenr_proved` false; RH / theta never into scoring.
