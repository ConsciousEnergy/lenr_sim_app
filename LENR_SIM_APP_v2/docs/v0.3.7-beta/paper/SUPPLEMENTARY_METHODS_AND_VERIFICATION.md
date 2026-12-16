# Supplementary Methods and Verification — Unified Theoretical Framework for LENR

**Companion to:** [`A_Unified_Theoretical_Framework_for_LENR.md`](./A_Unified_Theoretical_Framework_for_LENR.md)  
**Pack path:** `LENR_SIM_APP_v2/docs/v0.3.7-beta/paper/SUPPLEMENTARY_METHODS_AND_VERIFICATION.md`  
**Version label:** `v0.3.7-beta-2026-12-10-r2-paper-ux-appendix`  
**Companion software train:** 0.4.3-beta (markers unchanged; no Path B from this document alone)

**Revision note (2026-12-16, Review 03 manuscript wording).** Diadon adopted the Review 03 §4 title and abstract on 2026-12-16 PT. Canonical MD now uses the title *A Computational Framework for Evaluating Proposed Low-Energy Nuclear Reaction Mechanisms in Hydrogen-Loaded Condensed Matter* and the Review 03 abstract. The phrase *Coupling is all you need* is outreach copy, not a scientific subtitle. Gamow notation is written \(\exp[-\sqrt{(E_G/E)}]\). The ideal Rayleigh collapse expression defines \(\Delta P = P_{\infty} - P_{\text{cavity}}\). Implemented equations, sensitivity scenarios, and planned continuum solvers are listed separately in §3. No claim-tier raise; `lenr_proved` remains false; all five `EQ-OPEN-*` stay OPEN; markers stay 0.4.3-beta.

## Purpose

Review 02 §11 asked that release notes, governance vocabulary, and implementation chronology not obscure the scientific argument. This versioned supplementary methods / verification document preserves that chronology. It is **not** a claim-tier upgrade, an `EQ-OPEN-*` closure, a `lenr_proved` flip, or a Path B / promote authorization.

## Honest non-claims (binding)

- `lenr_proved` remains **false**
- All five `EQ-OPEN-*` remain **OPEN**
- RH / theta-lift stay aspirational mathematical formalism only — never discovery scoring
- Prefer-merge tip-`dev` academic syncs do **not** auto-deploy; Path B remains separately authorized
- Quantitative bands unchanged unless a scientific tip note below says otherwise (tunneling \(10^{3}\)–\(10^{5}\); Casimir \(-1.3\,\mathrm{mN}\); Miles \(24\pm4\,\mathrm{MeV}\))

## Readable no-result posture

When companion-software rate bookkeeping yields a negative determination (for example UI `BUDGET_DOES_NOT_CLOSE` / two-body \(\log_{10}N_{\mathrm{events}}\approx-40\)), that outcome is a **readable scientific result**: the named mechanism form does not close under stated caps. It is not a blank screen, not a software failure, and not empirical proof that LENR is impossible in every mechanism class. Schematic / offline fallbacks must never be labeled measured or quantitative solver output.

## Contribution / verification disclosure

Human author accountability remains with Diadon Acs (Conscious Energies). AI systems listed on the manuscript are disclosed as tools under human direction — not independent authors. Venue policies on AI disclosure should be followed at submission time; this appendix retains the transparent record without treating Prefer-merge chronology as scientific evidence.

## BEC / coherence thermo caveats (R2-09 pointer)

Ideal Bose-gas \(T_c\) examples in the core manuscript are **comparators only** (see F03/F04 arithmetic tip). They do not establish a lattice condensate, do not license thermodynamic equilibrium claims for driven electrochemical cells, and do not close any `EQ-OPEN-*`. Coherence / BEC language elsewhere remains hypothesis-conditioned.

## Release / governance revision chronology

Moved from the core manuscript front matter (Review 02 P2 paper/UX). Newest first.

**Revision note (2026-12-10, Review 02 paper/UX supplementary-methods split).** Separated core scientific argument from release changelog / Prefer-merge governance chronology into this versioned supplementary methods / verification companion. Core Date line slimmed; §6.1 pack label points here. No quantitative band changes; no new rates; markers stay **0.4.3-beta**; no Path B / promote; all five `EQ-OPEN-*` remain **OPEN**; `lenr_proved` remains false.

**Revision note (2026-12-09, Review 02 paper units and channels).** Manuscript + independent SciPy fixtures only (no new rates): (i) **R2-01** phonon coupling — \(g\) has units **energy**; at stated \(\omega=10^{13}\,\mathrm{rad/s}\) / bare \(m_d\), \(u_{\mathrm{zpf}}\approx 0.397\,\mathrm{Å}\), illustrative \(g\approx 0.397\)–\(3.97\,\mathrm{eV}\) for \(\partial V/\partial u=1\)–\(10\,\mathrm{eV/Å}\), \(\hbar\omega\approx 6.582\,\mathrm{meV}\) (the separate \(50\,\mathrm{meV}\) accounting example is a different frequency); distinguish `frequency_hz` vs `angular_frequency_rad_s`; (ii) **R2-02 / F14** OP entrance channel — §5.1.1 uses deuteron flux \(\Phi_d\), not neutron flux, for the stripping channel; (iii) **R2-05** normalized 1s comparator overlap \(P\approx 1.125\times 10^{-15}\) (cubic proxy \(\approx 8.435\times 10^{-16}\) is order-of-magnitude only); (iv) **R2-06** named `rate_mode` / energy definition for the \(10^{-40}\) bookkeeping comparator. Independent fixtures MATH-R2-01/02/03. No marker bump / Path B / promote; all five `EQ-OPEN-*` remain **OPEN**; `lenr_proved` remains false; tunneling \(10^{3}\)–\(10^{5}\) and Miles \(24\pm4\,\mathrm{MeV}\) unchanged.

**Revision note (2026-12-08, F03/F04 independent arithmetic).** Corrected ideal Bose-gas comparator \(T_c\approx 3.70\,\mathrm{K}\) (not \(7.9\,\mathrm{K}\)) at stated \(n=10^{28}\,\mathrm{m^{-3}}\) / bare deuteron mass, and Casimir inverse-geometry alternatives for \(|F|=10^{-7}\,\mathrm{N}\) to \(A\approx 7.69\times 10^{-17}\,\mathrm{m^{2}}\) / \(d\approx 10.68\,\mathrm{nm}\) (primary ideal-plate force remains \(-1.3\,\mathrm{mN}\)). Formula labelled **ideal-gas comparator only** — not a lattice condensate claim. Independent SciPy fixtures MATH-03/04. No marker bump / Path B / promote; all five `EQ-OPEN-*` remain **OPEN**; `lenr_proved` remains false; tunneling \(10^{3}\)–\(10^{5}\) and Miles \(24\pm4\,\mathrm{MeV}\) unchanged.

**Revision note (2026-12-06, Theme B multi-format honesty refresh).** Companion-software train synced to tip-`dev` **0.4.1-beta** (heading **0.4.2**; markers not bumped in this academic Prefer-merge): (i) Phase B ADR liquid-phase helpers `liquid_phase_pd` / `liquid_phase_ni` registered (materials helpers, 0 W, no nuclear rate; \(f_L\) / \(T_m\) remain **speculative_exploratory**; GAP refuse invented liquid \(W_f\) / H/D \(Z^*\); Lean `LiquidPhaseHonesty`); (ii) VIZ-12…16 host-keyed \(f_L\) film / heating-mode markers / thermionic–EM arrows ship as **schematic speculative overlays**—not nuclear proof, not invented melt morph; (iii) Lean AFFIRM `Eligible` constructors (`EQ-OPEN-AFFIRM-01`) are **bookkeeping only**—Eligible ⇒ `still_missing`; Eligible ⇏ OPEN closed; `affirmativeUnderwriteLenrProved=false`; (iv) heating-mode taxonomy + excess heat ≠ melt + Lab Ask densify from HIP-08 retained. No quantitative band changes (tunneling \(10^{3}\)–\(10^{5}\); Casimir \(-1.3\,\mathrm{mN}\); Miles \(24\pm4\,\mathrm{MeV}\)); no speculative→EMP upgrades; all five `EQ-OPEN-*` remain **OPEN**; `lenr_proved` remains false; RH/theta stay aspirational only—never discovery scoring. No Path B / promote / marker bump from this paper Prefer-merge alone.

**Revision note (2026-11-21, HIP-08 multi-format honesty fold-in).** Claim-tiered companion-software honesty synced across manuscript formats: (i) engineering heating-mode taxonomy \(P_{\mathrm{joule}}\) / \(P_{\mathrm{resistive}}\) / \(P_{\mathrm{photonic}}\) with explicit **excess heat ≠ host-melt switch**; (ii) Pd/Ni \(T_m\) (1828 K / 1728 K) + local enthalpy liquid fraction \(f_L\) as **speculative / future-work materials appendix only**—metallic liquid-phase TheoryModules and melt viz were then **ON HOLD** (out of the 0.3.9 / 0.4.0 product train; superseded for product status by the 2026-12-06 Theme B note above); (iii) 4D viz as an engine-sample player with quantitative vs schematic fidelity (no bare HUD nuclear claims); (iv) Laboratory Experiments / Lab Ask / NEXT_LAB path densified in §5A.6 (ask met ⇏ EQ-OPEN discharge; Lean `LabAskProxies`); (v) `santilli_icnf` remains `speculative_exploratory` (bib keys already present). No quantitative band changes; no speculative→EMP upgrades; all five `EQ-OPEN-*` remain **OPEN**; `lenr_proved` remains false; no version-marker bump / live Swarm ship / public flip. RH / theta-lift formalisms, if mentioned elsewhere, stay aspirational mathematical description only—never discovery scoring or σ_Q fabrication.

**Revision note (2026-11-12, unified submission structure).** Retired the dual Part 1 / Part 2 layout, the Document Structure reconciliation block, and the archival LaTeX-export appendix (overlapping equations deduplicated; quantitative bands unchanged). The manuscript is now one continuous outline (Abstract → §§1–8 → References). Companion LENR_SIM software train **0.3.9-beta**; rebuild all formats via `LENR_SIM_APP_v2/docs/v0.3.7-beta/paper/build_all.sh`. All five `EQ-OPEN-*` remain **OPEN**; `lenr_proved` remains false; tunneling \(10^{3}\)–\(10^{5}\); Casimir \(-1.3\,\mathrm{mN}\); Miles \(24\pm4\,\mathrm{MeV}\). No PaperCrosswalk claim changes; no version-marker bump / live Swarm ship / public flip.

**Revision note (2026-11-11, EQ-OPEN Lean bounds peer-review refresh).** Manuscript peer-review language synced to tip-`dev` EQ-OPEN bound swarm (#356 / #350): §5A conclusions cite BOUNDED / form-DISPROVEN / class-DISPROVEN / proved-GAP results under stated assumptions (`EQ-WH-MEV-CAP-01`, `EQ-WH-FC-02`, `EQ-RATE-CAP-NC-01/02`, `EQ-RATE-CAP-GAP-01`, `EQ-BBL-NR-01`, `EQ-OPEN-EC-BOUND-01`, `EQ-OPEN-YIELD-NC-01`); methods separate models vs conjectures vs Lean theorems vs DEF bookkeeping; abstract / epistemic posture / §6.1 restated for reviewers. All five `EQ-OPEN-*` remain **OPEN**; `lenr_proved` remains false; hydro≠nuclear; no band changes; no version-marker bump / live Swarm ship / public flip.

**Revision note (2026-11-11, multidisciplinary coherence pass).** Academic + experimental + software claim-tier voice aligned across the manuscript: §5.2 retitled away from “Validation”; experimental reports vs modelled hydro vs aspirational FEM labeled explicitly; Pyyhtiä 2026 kept beside Taleyarkhan / Mulnix / SPAWAR without nuclear overclaim; §1.2 / §6 future directions de-emphasize commercial scaling (GOALS permanent non-goal). No quantitative band changes; `lenr_proved` remains false; all `EQ-OPEN-*` stay OPEN. No version-marker bump / live Swarm ship / public flip.

**Revision note (2026-11-10, Pyyhtiä CR-39 cavitation cite).** Adds Pyyhtiä et al. (*J. Electroanal. Chem.* 1013, 120104; DOI 10.1016/j.jelechem.2026.120104; key `pyyhtia2026`) beside Taleyarkhan / Mulnix / SPAWAR CR-39 peers: electrolytic HER nanobubble cavitation damages CR-39 and confounds pit=nuclear interpretations. Cavitation–collapse nuclear pathway remains **modelled enhancement / contested hydro**. Does **not** close any `EQ-OPEN-*` or set `lenr_proved`. No version-marker bump / live ship.

**Revision note (2026-11-10, WS findings refresh).** Manuscript prose/math citations synced to tip-`dev` WS1–WS10 honesty after #326–#334: subtitle **Coupling is all you need**; WeakInteraction Fermi \(G_F\)/σ/Boltzmann identities ≠ `EQ-OPEN-EC-01` closure; neutron detector UL / PRED-08/09/10 falsifiers ≠ RAD/RATE closure; Assenbaum domain `formula_claimed=false` outside validity; CollapseBounds clamp/UQ/RP-domain/CR-cap only; rate UQ `EQ-UQ-BF-01` ExpHom algebra ≠ empirical Bayes; theory weights Approximate/Aspirational (not lab posteriors); Overlap DEF ensemble ≠ rate; FEM continuum DEF aspirational (`EQ-PS-01`/`EQ-PS-TOL-01`). No quantitative band changes; `lenr_proved` remains false; all `EQ-OPEN-*` stay OPEN. No live Swarm ship / public flip / invites.

**Revision note (2026-11-05, Phase D honesty sync).** Labels cavitation–collapse (ENC / bubble-lattice hydro) as **modelled enhancement / contested hydro**—not an empirically validated nuclear pathway. Points §3.2 / §3.8 / §6.1 at companion-software campaign + collapse UQ evidence and Lean clamp / non-closure language (`CollapseBounds` / `EQ-BBL-LIM-01`, WH-ENP-01 non-closure). No quantitative band changes; `lenr_proved` remains false; all `EQ-OPEN-*` stay OPEN. No Theory Paper frontend changes in this sync.

**Revision note (2026-09-25, v0.3.7-beta).** Companion-software sync with the v0.3.7-beta governance train: §3.2 documents Rayleigh–Plesset vs Keller–Miksis auto-select (Mach ≥ 0.3) and engine/schematic provenance; §3.8 cites pinned reviewer-pack simulation evidence; §6.1 points at the multi-format paper pack (`.md` / `.txt` / `.tex` / `.lean`) under `LENR_SIM_APP_v2/docs/v0.3.7-beta/paper/`. Prior WH-ENP-01 / v2 bounds in §5A retained. No quantitative band changes (tunneling \(10^{3}\)–\(10^{5}\); Casimir \(-1.3\,\mathrm{mN}\); Miles \(24\pm4\,\mathrm{MeV}\)); `lenr_proved` remains false; all `EQ-OPEN-*` stay OPEN.

## Pack rebuild

Rebuild multi-format twins from the canonical MD via `LENR_SIM_APP_v2/docs/v0.3.7-beta/paper/build_all.sh`. Keep this supplementary file byte-synced between `docs/` and the paper pack directory.

## 2026-12-10 — Review 02 R2-08 / F12 rate-factor DAG

Science Prefer-merge (not Path B): §2.8 / §5.1.1 disclose component-range endpoint products ≈10^2.5–10^5.5 vs adopted 10^3–10^5 **scenario policy** band; shared-latent `rate_factor_dag` prevents silent multiplicative double-counting; claim totals cap at 1e5 without floor inflation. `lenr_proved` false; EQ-OPEN remain OPEN; markers stay 0.4.3-beta.
