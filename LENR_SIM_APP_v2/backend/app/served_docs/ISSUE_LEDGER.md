# LENR Unified Framework Paper — Issue Ledger

**Purpose:** Atomic tracking of every mathematical claim, numerical estimate, and theoretical assertion in the unified LENR framework paper. Each entry is independently verifiable.

**Severity Scale:** C = Critical (invalidates claim), M = Major (significantly impacts framework), m = Minor (editorial/clarity)

**Status:** FIXED = corrected in paper *text*, ADDRESSED = a §5A section was written, OPEN = needs further work, NOTED = acknowledged as limitation.

**Epistemic note (2026-08-26):** For Q1–Q5, ADDRESSED/FIXED means a paper section exists. It does **not** mean the formal obligation is discharged. `EQ-OPEN-*` remain `OPEN` in Lean, the virtual lab, and `open_question_register.v1.json`. Extra campaign rows are model outputs.

**ID naming:** Canonical in-app IDs are severity tags (**C1… / M1… / m1…**). Legacy framework ledger IDs **IL-001…IL-018** (`docs/LENR_FRAMEWORK_ISSUE_LEDGER.md`) are aliases only — see the Packet ↔ ledger / PRED / EQ-OPEN crosswalk on `/docs/reviewer-packets`. Mapping never discharges EQ-OPEN or sets `lenr_proved`.

---

## Critical Issues

### C1 — Thomas-Fermi Screening Enhancement
| Field | Value |
|-------|-------|
| **Location** | Section 2.1, lines 76-96 |
| **Original Claim** | f_screening ≈ exp(0.1-1) ≈ 1.1-2.7 |
| **Re-derivation** | Exponent = k_e × e² × k_TF / E = 8.988e9 × (1.602e-19)² × 10^10 / (0.1 × 1.602e-19) = 143.99. f = exp(144) ~ 10^62.5 |
| **Severity** | C — 60 orders of magnitude error; invalidates quantitative screening model |
| **Assumptions** | Salpeter weak-screening limit requires U_s/E << 1; violated catastrophically |
| **Falsifiability** | Direct numerical calculation; WolframAlpha verified |
| **Simulation Impact** | Code uses Debye screening (correct approach); paper must align |
| **Status** | FIXED — Replaced with strong-screening formalism (DeWitt-Graboske-Cooper) |

### C2 — Halo Electron Nuclear Radius
| Field | Value |
|-------|-------|
| **Location** | Section 2.2, lines 100-131 |
| **Original Claim** | r_0 = 0.1 nm, P_overlap ≈ 4.6 × 10^-3 |
| **Re-derivation** | r_0 ~ 5 fm. Normalized 1s comparator P_1s ≈ **1.125×10^-15** (MATH-R2-03 / R2-05); cubic proxy ≈ 8.435×10^-16 is order-of-magnitude only (ratio → 4/3). Alternate 10^-10–10^-12 band needs separate contact density — not a smaller radius at fixed a. |
| **Severity** | C — 13 orders of magnitude overestimate of overlap probability |
| **Assumptions** | 0.1 nm is atomic scale, not nuclear; hydrogenic 1s is a comparator only |
| **Falsifiability** | Compare with known nuclear radii from electron scattering data |
| **Simulation Impact** | Code already corrected: NUCLEAR_RADIUS_M = 5e-15 in constants.py |
| **Status** | FIXED (2026-12-09) — Nuclear radius 5 fm; normalized comparator + proxy rename; nonzero overlap ≠ EC kinematic closure |

### C3 — Neutron Formation Cross-Section
| Field | Value |
|-------|-------|
| **Location** | Section 2.4, lines 199-239 |
| **Original Claim** | σ_0 ~ 10^-21 m² (electromagnetic scale) for p + e- → n + ν_e |
| **Re-derivation** | p + e- → n + ν_e is weak interaction. σ ~ G_F²E_ν²/(πℏ⁴c⁴) ~ 10^-47 m² |
| **Severity** | C — 26 orders of magnitude overestimate; wrong interaction type |
| **Assumptions** | The process is weak, not electromagnetic. Also double-counted spatial overlap |
| **Falsifiability** | Compare with measured inverse beta decay cross-sections |
| **Simulation Impact** | Formula removed; rate equation corrected to R = n_p × n_e × <σv> |
| **Status** | FIXED — Weak interaction cross-section with Fermi coupling constant |

### C4 — Enhancement Factor Contradiction
| Field | Value |
|-------|-------|
| **Location** | Section 2.8 (Part 1) vs LaTeX abstract (Part 2) |
| **Original Claim** | Part 1: "exceeding 10^8"; Part 2: "10^3 to 10^5" |
| **Re-derivation** | Explicit per-mechanism budget: f_screen~10^1-2, f_field~10^0.5-1, f_coherence~10^1-2, f_phonon~10^0-0.5. Total: 10^3 to 10^5 |
| **Severity** | C — Internal contradiction; neither sufficient for observable rates from bare P ~ 10^-85 |
| **Assumptions** | Mechanisms multiply independently (may undercount collective effects) |
| **Falsifiability** | Monte Carlo uncertainty propagation on each factor |
| **Simulation Impact** | Code uses MAX_ENHANCEMENT_FACTOR = 1e5 (consistent with Part 2) |
| **Status** | FIXED — Revised to 10^3-10^5 with explicit budget table |

### C5 — QED Lagrangian Gauge Invariance
| Field | Value |
|-------|-------|
| **Location** | Section 2.3.1, lines 184-188 |
| **Original Claim** | L_int = g_{ph-γ} φ A_μ A^μ |
| **Re-derivation** | A_μ A^μ term violates U(1) gauge invariance (Proca mass term) |
| **Severity** | C — Violates fundamental symmetry of QED |
| **Assumptions** | QED interactions must preserve gauge invariance |
| **Falsifiability** | Apply gauge transformation A_μ → A_μ + ∂_μ χ and verify invariance |
| **Simulation Impact** | No direct code impact (Lagrangian not implemented numerically) |
| **Status** | FIXED — Replaced with gauge-invariant F_μν F^μν coupling |

### C6 — Multi-Phonon Probability
| Field | Value |
|-------|-------|
| **Location** | Section 2.8.1, lines 403-420 |
| **Original Claim** | N ~ 2×10^7 coherent phonons can bridge 1 MeV gap; g ≈ 0.1–1 eV/Å |
| **Re-derivation** | g has units **energy**: at ω=10^13 rad/s, u_zpf≈0.397 Å, g≈0.397–3.97 eV, ℏω≈6.582 meV (MATH-R2-01 / R2-01). 50 meV example is a different frequency. Schematic (g/ℏω)^N is not a licensed probability. |
| **Severity** | C — Probability indistinguishable from zero; mechanism self-disproves; units were wrong |
| **Assumptions** | Independent phonon coupling (may be bypassed by collective mechanisms) |
| **Falsifiability** | Calculate coupling ratio g_ph-nuc/(ℏω_ph) from ab initio methods; reject Hz↔rad/s interchange |
| **Simulation Impact** | Multi-phonon pathway not implemented in code (correctly) |
| **Status** | FIXED (2026-12-09) — Coupling energy units + ℏω corrected; schematic power law labelled non-probability; alternatives retained |

---

## Major Issues

### M1 — BEC Temperature vs LENR Conditions
| Field | Value |
|-------|-------|
| **Location** | Section 2.6, lines 287-330 |
| **Original Claim** | Equilibrium BEC at T_c ~ 7.9 K enables coherent effects at 300-800 K |
| **Re-derivation** | Ideal Bose-gas comparator at stated n / bare m_d is T_c ≈ **3.70 K** (not 7.9 K; F03 / MATH-03). LENR operates at 300-800 K (~80–200× above this comparator). Formula is an **ideal-gas comparator only** — not a lattice condensate claim. |
| **Severity** | M — Equilibrium ideal-gas condensation impossible at LENR T; arithmetic correction required |
| **Assumptions** | Speculative non-equilibrium multipliers (polaron / cooling / density) remain model assumptions, not condensate evidence |
| **Falsifiability** | Measure deuteron momentum distribution in PdD via neutron Compton scattering |
| **Simulation Impact** | Code must not treat ideal T_c as proof of condensate; Kim BEC module stays claim-tiered |
| **Status** | FIXED (2026-12-08) — Paper + fixtures corrected to ~3.70 K; illustrative T_c^eff ~ 85 K (×5×4.6), T_eff ~ 60 K; no condensate claim |

### M2 — Casimir Force Value Discrepancy
| Field | Value |
|-------|-------|
| **Location** | Section 2.5 (Part 1) vs LaTeX Section 2.6 (Part 2) |
| **Original Claim** | Part 1: ~1.3 mN (correct). Part 2: "10^-7 N" (wrong by 4 orders) |
| **Re-derivation** | Primary F = π²ℏcA/(240d⁴) ≈ 1.3e-3 N (stays). For \|F\|=10⁻⁷ N: A ≈ **7.69×10⁻¹⁷ m²** at d=1 nm, or d ≈ **10.68 nm** at A=1 µm² (not 7.7×10⁻¹⁶ m² / 3.16 nm; F04 / MATH-04) |
| **Severity** | M — Factor of 10,000 discrepancy between parts; inverse-geometry alternatives also mis-evaluated |
| **Assumptions** | Ideal Casimir formula at d=1 nm is at domain-of-validity edge |
| **Falsifiability** | Standard calculation; independent SciPy fixture + WolframAlpha |
| **Simulation Impact** | Code computes primary Casimir force correctly |
| **Status** | FIXED (2026-12-08) — Primary -1.3 mN retained; inverse geometries corrected; ideal-model caveat densified |

### M3 — Vacuum Polarization Negligible
| Field | Value |
|-------|-------|
| **Location** | Section 2.3.1, lines 172-178 |
| **Original Claim** | Vacuum polarization modifies ε_eff in LENR fields |
| **Re-derivation** | Δε = (2α/45π)(E/E_cr)² ~ 10^-4 × (10^8/1.3e18)² ~ 6e-25 |
| **Severity** | M — Effect is 6 parts in 10^25; completely negligible |
| **Assumptions** | E ~ 10^8 V/m; E_cr = 1.3e18 V/m |
| **Falsifiability** | Direct calculation of the correction magnitude |
| **Simulation Impact** | Code QED enhancement (~2x) may conflate vacuum polarization with barrier suppression; needs rename/refactor |
| **Status** | NOTED — QED section retained for completeness but noted as negligible. Code function may need renaming |

### M4 — Coherence Length Velocity Mismatch
| Field | Value |
|-------|-------|
| **Location** | Section 2.5.1, lines 272-305 |
| **Original Claim** | ξ ~ 6.6 nm using v_F ~ 10^6 m/s for deuteron coherence |
| **Re-derivation** | Electronic: ξ_e = ℏv_F/ΔE ~ 6.6 nm (correct for electrons). Nuclear: v_D = sqrt(k_BT/m_D) ~ 1100 m/s, ξ_D ~ 7.2 pm |
| **Severity** | M — Deuteron coherence length is sub-angstrom, not nanometric |
| **Assumptions** | BEC conditions could extend nuclear coherence to electronic scale |
| **Falsifiability** | Neutron scattering measurement of deuteron correlation length in PdD |
| **Simulation Impact** | Code lacks coherence length constraint on cluster size; needs implementing |
| **Status** | FIXED — Both electronic and nuclear coherence lengths now computed; simulation constraint noted |

### M5 — Energy Balance Equation
| Field | Value |
|-------|-------|
| **Location** | Section 7, line 844 |
| **Original Claim** | Q_nuclear = Q_input + Q_excess |
| **Re-derivation** | Correct: Q_output = Q_input + Q_nuclear; Q_excess = Q_output - Q_input |
| **Severity** | M — Dimensionally correct but physically backwards |
| **Assumptions** | None |
| **Falsifiability** | Definition consistency |
| **Simulation Impact** | No direct code impact (energy balance in calorimetry routines is correct) |
| **Status** | FIXED — Corrected to Q_output = Q_input + Q_nuclear |

### M6 — Thomas-Fermi Formula Units
| Field | Value |
|-------|-------|
| **Location** | Section 2.1, lines 70-71 |
| **Original Claim** | k_TF = sqrt(3e²n_e/(2E_F)) — missing ε_0 |
| **Re-derivation** | SI: k_TF = sqrt(3n_e e²/(2ε_0 E_F)). Missing ε_0 changes value by ~10^5.5 |
| **Severity** | M — Gaussian/SI mixing; quoted numerical value (10^10 m^-1) was correct |
| **Assumptions** | Formula transcribed from Gaussian units without conversion |
| **Falsifiability** | Dimensional analysis |
| **Simulation Impact** | Code uses scipy.constants and correct SI formulas |
| **Status** | FIXED — ε_0 included in SI formula |

### M7 — Bubble Collapse Temperature
| Field | Value |
|-------|-------|
| **Location** | Section 3.2 (Part 1) vs Section 2.7 (Part 2) |
| **Original Claim** | Part 1: ">10^5 K"; Part 2: "10^3-10^4 K" |
| **Re-derivation** | Sonoluminescence literature: ~10^4 K (single bubble); ~10^5 K (extreme multi-bubble/laser) |
| **Severity** | M — Regime-dependent; both can be correct but conditions must be specified |
| **Assumptions** | Depends on single vs multi-bubble, acoustic vs laser-driven cavitation |
| **Falsifiability** | Specify experimental regime and compare with literature |
| **Simulation Impact** | Simplified adiabatic model in code; full RP solver needed |
| **Status** | FIXED — Regime specification added; both values retained with conditions |

### M8 — Rayleigh-Plesset Electric Pressure
| Field | Value |
|-------|-------|
| **Location** | Section 3.2, lines 456-459 |
| **Original Claim** | Electric pressure ε_0E²/2 contributes to bubble collapse |
| **Re-derivation** | P_electric = ε_0(10^8)²/2 ≈ 4.4×10^4 Pa ≈ 0.044 MPa vs GPa collapse pressures |
| **Severity** | M — Electric pressure is ~0.004% of collapse pressure; negligible |
| **Assumptions** | E = 10^8 V/m; collapse pressures ~GPa |
| **Falsifiability** | Direct pressure comparison |
| **Simulation Impact** | Term retained in equation but its negligibility noted |
| **Status** | FIXED — Note added clarifying negligible contribution; affects initiation not peak collapse |

### M9 — Energy-Product Bookkeeping
| Field | Value |
|-------|-------|
| **Location** | Section 5.2.2 (new), lines 793-814 |
| **Original Claim** | He-4 yields of 10^11-10^13 atoms/W·hr |
| **Re-derivation** | For 1 W·hr from D+D→He-4: need 9.4×10^14 reactions. Miles correlation: 2.6±0.6×10^11 He-4/s/W (consistent with 23.8 MeV/reaction within factor of ~2) |
| **Severity** | M — Integrated yields 100-10,000× low; likely due to time-varying rates and collection efficiency |
| **Assumptions** | All heat from D+D→He-4 channel |
| **Falsifiability** | Time-resolved simultaneous heat + He-4 measurement |
| **Simulation Impact** | Code uses MILES_HEAT_HELIUM_RATE = 2.6e11 He-4/s/W (correct) |
| **Status** | FIXED — Energy-product reconciliation section added; Miles correlation validated |

### M10 — Cross-Section Formulation
| Field | Value |
|-------|-------|
| **Location** | Section 5.1.1, lines 702-708; unified_lenr_model.py |
| **Original Claim** | Constant nuclear cross-section σ = 1e-28 m² |
| **Re-derivation** | Standard: σ(E) = S(E)/E × exp(-2πη) where S(E) ~ 55 keV·b for D+D |
| **Severity** | M — Constant cross-section misses energy dependence critical for thermal averaging |
| **Assumptions** | S-factor approximately constant over narrow energy range (valid near Gamow peak) |
| **Falsifiability** | Compare with NACRE/ENDF cross-section databases |
| **Simulation Impact** | Code now uses _calculate_sfactor_cross_section() with S(E)/E × exp(-2πη) |
| **Status** | FIXED — S-factor cross-section implemented in unified_lenr_model.py |

### M11 — Thermal vs Trapped-State Rate Comparator (R2-06)
| Field | Value |
|-------|-------|
| **Location** | Section 5A.3 |
| **Original Claim** | 10^-40 expected-event bookkeeping from “thermal bare” D+D probability × enhancement |
| **Re-derivation** | Named `rate_mode` must discriminate free-scattering (`two_body`), confined-pair (`trapped_state`), and unlicensed scenario. The 10^-40 figure is internally consistent arithmetic under chosen inputs only — not a universal physical reference. |
| **Severity** | M — Mixing thermal Gamow with trapped-state separation silently mislabels the comparator |
| **Assumptions** | Stated P_bare ~ 10^-85, f_total ~ 10^5, N_sites/f/t product as written |
| **Falsifiability** | Reproduce N_events from named equations; refuse absolute rate for unlicensed mode |
| **Simulation Impact** | Keep `two_body` default beside `trapped_state`; no new rates from this honesty pass |
| **Status** | FIXED (2026-12-09) — Manuscript names rate_mode / energy definition; fixtures do not invent rates |

### M12 — Covariance / Sparse-Count Likelihood (R2-04 / F06 / F11)
| Field | Value |
|-------|-------|
| **Location** | Section 5.1.1 error propagation + statistical significance |
| **Original Claim** | Independent RSS δR/R; Gaussian score (n−b)/√b as general Poisson criterion |
| **Re-derivation** | Var(ln R)≈1ᵀCov(z)1; common 10% density → 20% first-order (not √2×10%). Exact Poisson p(n=6,b=1)≈5.94e-4 (~3.24σ). Structural zero ≠ censor ≠ measured zero. No fabricated σ. |
| **Severity** | M — Independent RSS and Gaussian sparse-count overstate / mis-state uncertainty |
| **Assumptions** | Small-error log-linearization for positive factors; known-background Poisson for sparse counts |
| **Falsifiability** | MATH-R2-04/05/06 fixtures + synthetic UL coverage; refuse missing provenance σ |
| **Simulation Impact** | `rate_uncertainty.py`, `poisson_sparse_count.py`, `uncertainty_likelihood` facade; `error_propagation(..., identical_densities=)` |
| **Status** | FIXED (2026-12-09) — tip-`dev` Prefer-merge stats package; EQ-OPEN remain OPEN |

### M13 — Rate-Factor DAG / Sensitivity Band Policy (R2-08 / F12)
| Field | Value |
|-------|-------|
| **Location** | Section 2.8 overall enhancement; §5.1.1 enhancement decomposition |
| **Original Claim** | Four-factor product yields 10^3–10^5 band; factors treated as independent multipliers |
| **Re-derivation** | Component-range endpoints ≈10^2.5–10^5.5 (~316–3.16e5), not identical to adopted 10^3–10^5. Adopted band is **scenario policy** (governance floor/cap), not a physics bound or CI. Shared latents (interface_field, phonon_occupation, …) require a DAG: max within shared-cause groups, multiply across; naive product is disclosure-only. Cap claim totals at 1e5; do not floor-inflate small products. |
| **Severity** | M — Silent multiplicative stack double-counts correlated causes; band misread as physics |
| **Assumptions** | Paper log10 ranges as stated; grouped shared-cause partition for electronic vs lattice |
| **Falsifiability** | MATH-R2-08 endpoint arithmetic; DAG product < naive when overlaps; policy metadata flags |
| **Simulation Impact** | `rate_factor_dag.py`; `EnhancementFactors.total` DAG-capped; `open_questions.composition.rate_factor_dag` |
| **Status** | FIXED (2026-12-10) — tip-`dev` Prefer-merge science package; EQ-OPEN remain OPEN; `lenr_proved` false |

---

## Minor Issues

### m1 — "Halo Electrons" Terminology
| Field | Value |
|-------|-------|
| **Location** | Section 2.2, line 100-102 |
| **Original Claim** | "Halo electrons" (citing Meng et al. 2013, ref [12]) |
| **Re-derivation** | Meng et al. discusses halo nuclei (e.g., ^11Li), not electrons |
| **Severity** | m — Misleading terminology; not standard physics |
| **Status** | FIXED — Renamed "Delocalized Interface Electrons (Extended Electronic States)" |

### m2 — Oppenheimer-Phillips Neutron Bootstrap
| Field | Value |
|-------|-------|
| **Location** | Section 2.7 / §5.1.1 |
| **Original Claim** | OP process provides transmutation pathway; §5.1.1 used neutron flux Φ_n with OP |
| **Re-derivation** | OP is deuteron stripping (`entrance_channel=deuteron_stripping`); thin-target form uses Φ_d not Φ_n (R2-02 / F14). Priming neutrons for *other* channels remain a separate question. |
| **Severity** | m — Channel/flux typing contradiction; bootstrap circularity still noted for neutron-catalyzed chains |
| **Status** | FIXED (2026-12-09) for Φ_d / entrance-channel honesty; priming pathway still NOTED |

### m3 — Duplicate Document Structure
| Field | Value |
|-------|-------|
| **Location** | Lines 1-964 (Part 1, Markdown) vs lines 965-1831 (Part 2, LaTeX) |
| **Original Claim** | N/A |
| **Re-derivation** | Two complete paper versions with contradictory claims |
| **Severity** | m — Confusing; LaTeX version generally more conservative |
| **Status** | NOTED — Unification deferred to post-launch |

### m4 — Gamow Energy Formula Units
| Field | Value |
|-------|-------|
| **Location** | Section 5.1.1, line 708 |
| **Original Claim** | E_G = 2μ(Z₁Z₂e²/ℏ)² |
| **Re-derivation** | Uses Gaussian units (e² has units of energy×length). SI: e²/(4πε_0) replaces e² |
| **Severity** | m — Systemic Gaussian/SI mixing throughout paper |
| **Status** | NOTED — Part of broader unit consistency issue |

### m5 — ENC Model Free Parameter
| Field | Value |
|-------|-------|
| **Location** | Lines 1823-1831 (ENC section) |
| **Original Claim** | C_ENC ~ 30 (log-normal) multiplicative compression factor |
| **Re-derivation** | C_ENC is a tunable parameter that can produce any desired enhancement |
| **Severity** | m — Reduces predictive power |
| **Status** | NOTED — Needs independent constraint or removal |

### m6 — Symbol Overloading
| Field | Value |
|-------|-------|
| **Location** | Throughout paper |
| **Original Claim** | E = energy and electric field; σ = cross-section and surface tension; R = rate and radius; ρ = charge and fluid density |
| **Re-derivation** | N/A |
| **Severity** | m — Potential equation ambiguity |
| **Status** | NOTED — Glossary (Section 8) acknowledges; distinct symbols recommended |

---

## Fundamental Questions (not errors, but framework viability tests)

### Q1 — MeV Energy Gap
| **Summary** | How do meV phonons bridge to MeV nuclear processes? |
| **Status** | ADDRESSED — Dedicated section 5A.1 was written. Formal obligation `EQ-OPEN-MEV-01` remains OPEN. |

### Q2 — Radiation Suppression
| **Summary** | How is 23.8 MeV channeled to phonons instead of gamma radiation? |
| **Status** | ADDRESSED — Section 5A.2 was written. Formal obligation `EQ-OPEN-RAD-01` remains OPEN. |

### Q3 — Statistical Feasibility / Rate Closure
| **Summary** | Do the numbers close? (Single-pair: no. Collective: possibly.) |
| **Status** | ADDRESSED — Section 5A.3 was written; two-body \(\log_{10}N=-40\) is a non-closure theorem. Formal obligation `EQ-OPEN-RATE-01` remains OPEN. |

### Q4 — Electron Capture Energy Source
| **Summary** | Where do 0.782 MeV electrons come from? |
| **Status** | ADDRESSED — Section 5A.4 was written; Lean proves a stated ~10^7 deficit (`EQ-OPEN-EC-DEFICIT-01`) without closing Q4. Formal obligation `EQ-OPEN-EC-01` remains OPEN. |

### Q5 — Energy-Product Consistency
| **Summary** | Do He-4 yields match excess heat at 23.8 MeV/reaction? |
| **Status** | ADDRESSED (section written) — Section 5.2.2 / 5A.5: instantaneous Miles EMP is within ~2×; integrated yield discrepancy remains OPEN (`EQ-OPEN-YIELD-01`). "FIXED" previously meant the section was drafted, not that the obligation was discharged. |

---

*Last updated: 2026-08-26*
*Generated from: Consolidated Mathematical Review Plan (76bcec90)*
