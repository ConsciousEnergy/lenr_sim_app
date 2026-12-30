# LENR Unified Framework Paper — Issue Ledger

**Source:** [A_Unified_Theoretical_Framework_for_LENR.md](A_Unified_Theoretical_Framework_for_LENR.md)  
**Audit date:** 2025-02-15  
**Status:** Atomic issues for Tier A (hard blockers) and Tier B (speculative / needs-derivation)  
**Current status sync:** 2026-12-30. Companion markers stay `0.4.4-beta`. `lenr_proved` stays false. All five `EQ-OPEN-*` obligations remain OPEN. Status lines below record the current paper text; they do not close an obligation or raise a claim tier.

---

## Issue IL-001: Casimir magnitude conflict

| Field | Content |
|-------|---------|
| **Location** | Section 2.5; later LaTeX section 2.6 |
| **Quote** | Early: "F_Casimir ≈ -1.3 mN (not -10⁻⁷ N)"; later: "this force can reach 10⁻⁷ N" for A=1 µm², d=1 nm |
| **Claim** | Casimir force for A=1 µm², d=1 nm is ~10⁻⁷ N |
| **Re-derivation** | F = -π²ℏc/(240) × A/d⁴; ℏ≈1.055e-34 J·s, c≈3e8 m/s, A=1e-12 m², d=1e-9 m → F ≈ -1.3e-3 N (mN). For |F|=10⁻⁷ N, need d≈10.68 nm or A≈7.69e-17 m² (F04; prior inverse values 3.16 nm / 7.7e-16 m² were incorrect). |
| **Why it matters** | Wrong magnitude affects coupling estimates and pressure confinement claims. |
| **Severity** | **Tier A** |
| **Required assumption** | Pick one: either correct numerical result (mN) or different geometry (d or A) that yields 10⁻⁷ N. |
| **Falsify/validate** | Recompute Casimir force for stated A,d; compare with simulation geometry. |
| **Simulation impact** | Casimir-induced pressure in nanogaps must use consistent F/A. |
| **Status (2026 rigor review)** | **RESOLVED** — paper reconciled to -1.3 mN (RR-003); independently verified via WolframAlpha (1.3 mN for A=1 µm², d=1 nm). |
| **Status (2026-12-30)** | **Current text matches the earlier resolution** — canonical §2.5 still computes \(F \approx -1.3 \times 10^{-3}\,\mathrm{N}\) for \(A=1\,\mu\mathrm{m}^2\), \(d=1\,\mathrm{nm}\). That is an ideal-plate identity, not a measured confinement pressure. |

---

## Issue IL-002: Tunneling enhancement conflict

| Field | Content |
|-------|---------|
| **Location** | Abstract, §2.8, §5.1; LaTeX abstract, §3.2, §5.4 |
| **Quote** | "tunneling enhancements exceeding 10⁸" (abstract) vs "revise estimates downward to 10³–10⁵" (LaTeX abstract) |
| **Claim** | Tunneling probability boosted by 10⁸ (early) vs 10³–10⁵ (revised) |
| **Re-derivation** | N/A — internal contradiction. |
| **Why it matters** | Rate scaling R ∝ f_enhancement; 10⁸ vs 10⁵ changes reaction-rate predictions by 10³. |
| **Severity** | **Tier A** |
| **Required assumption** | Adopt single range (10³–10⁵) and remove/annotate 10⁸ claim; explain revision rationale. |
| **Falsify/validate** | Monte Carlo propagation with f_enhancement ∈ [10³, 10⁵] vs [10⁵, 10⁸]; compare to experimental bounds. |
| **Simulation impact** | Simulation must use one consistent f_enhancement prior/range. |
| **Status (2026 rigor review)** | **RESOLVED** — abstract adopts 10³–10⁵ (RR-001); reaction-rate UQ uses a 1e3–1e5 enhancement prior (reaction_rate_uq.py). |
| **Status (2026-12-30)** | **Current text matches the earlier resolution** — the adopted tunneling-enhancement band remains \(10^3\)–\(10^5\). The band is a scenario policy, not a measured reaction rate. |

---

## Issue IL-003: Overlap probability conflict

| Field | Content |
|-------|---------|
| **Location** | §2.2 (halo, a=10a₀, r₀=0.1 nm) vs LaTeX §2.2 (interface, 1–5 pm decay, 1 fm nuclear) |
| **Quote** | "P_overlap ≈ 5×10⁻³" (halo model) vs "10⁻¹⁰ to 10⁻¹² per event" (interface model) |
| **Claim** | Two different overlap models yield vastly different P_overlap. |
| **Re-derivation** | Halo: (r₀/a)³ exp(-2r₀/a) with r₀=0.1 nm, a=0.529 nm → ~5×10⁻³. Interface: decay length 1–5 pm, nuclear 1 fm → overlap volume ratio ~(1 fm / 2 pm)³ ~ 10⁻⁷ scale, consistent with 10⁻¹⁰–10⁻¹². |
| **Why it matters** | Neutron formation rate ∝ P_overlap; 10⁷–10⁹ discrepancy. |
| **Severity** | **Tier A** |
| **Required assumption** | Either: (a) split regimes (halo vs interface) and label which applies where, or (b) adopt one model and remove the other. |
| **Falsify/validate** | Compare neutron-yield predictions using P_overlap=5×10⁻³ vs 10⁻¹¹; test against neutron-count data. |
| **Simulation impact** | Single P_overlap (or regime-dependent) must be used in reaction-rate formula. |
| **Status (2026-12-30)** | **Paper now labels the two regimes** — §2.2 uses \(P_{\mathrm{1s}} \approx 1.125\times 10^{-15}\) at the stated inputs and a separately specified contact-density band \(10^{-10}\)–\(10^{-12}\). The ensemble product is labelled an overlap count, not a rate. Neither band is a measured nuclear rate. |

---

## Issue IL-004: Thomas–Fermi screening exponent

| Field | Content |
|-------|---------|
| **Location** | §2.1, Eq. f_screening = exp(Z₁Z₂e²k_TF/(4πϵ₀E)) |
| **Quote** | "f_screening ≈ exp(0.1–1) ≈ 1.1–2.7" for D+D, E≈0.1 eV, k_TF≈10¹⁰ m⁻¹ |
| **Claim** | Exponent argument is 0.1–1 for stated parameters. |
| **Re-derivation** | Z₁=Z₂=1, e²/(4πϵ₀)≈1.44 eV·nm = 1.44×10⁻⁹ eV·m. Arg = 1×1×1.44e-9×1e10/E_eV = 14.4/E_eV. For E=0.1 eV → 144, not 0.1–1. Exponent would be enormous. |
| **Why it matters** | If exponent ~144, f_screening would be astronomically large (unphysical). The formula or parameter interpretation is likely wrong. |
| **Severity** | **Tier A** |
| **Required assumption** | Clarify whether E is in eV or other units; whether the formula applies to barrier reduction (Ue) not incident energy; or adopt a different screening model (e.g. adiabatic Ue). |
| **Falsify/validate** | Recompute with e²/(4πϵ₀) in SI; check dimension of E. |
| **Simulation impact** | Screening enhancement must use dimensionally correct expression. |
| **Status (2026 rigor review)** | **RESOLVED** — single scalar replaced by cited material-dependent range with adiabatic Ue floor (RR-007); see `unified_lenr_model/screening_data.py`. |
| **Status (2026-12-30)** | **Current text matches the earlier resolution** — screening uses the cited material-dependent range and the adiabatic \(U_e\) floor. Domain and accuracy licenses remain model assumptions. `EQ-OPEN-RATE-01` stays OPEN. |

---

## Issue IL-005: QED vacuum polarization at E~10⁸ V/m

| Field | Content |
|-------|---------|
| **Location** | §2.3.1, ε_eff = 1 + (2α/45π)(E/E_cr)² |
| **Quote** | "vacuum polarization in strong fields (E~10⁸ V/m) modifies effective dielectric constant" |
| **Claim** | QED correction is significant at 10⁸ V/m. |
| **Re-derivation** | E_cr ≈ 1.3×10¹⁸ V/m. (E/E_cr)² = (10⁸/1.3e18)² ≈ 6×10⁻²¹. Correction ≈ 10⁻²², negligible. |
| **Why it matters** | Paper may imply QED effects are large; they are not at 10⁸ V/m. |
| **Severity** | **Tier A** |
| **Required assumption** | Do not rely on vacuum polarization for barrier modification; remove or qualify the claim. |
| **Falsify/validate** | Compute (E/E_cr)² for any claimed E; ensure it is not overstated. |
| **Simulation impact** | No need to include ε_eff QED correction in field solvers. |
| **Status (2026-12-30)** | **OPEN as a paper-qualification gap** — §2.3.1 still states the vacuum-polarization formula at \(E \sim 10^8\,\mathrm{V/m}\) and does not quantify that \((E/E_{\mathrm{cr}})^2\) makes the correction about \(10^{-22}\). The ledger re-derivation is not yet written into that paragraph. |

---

## Issue IL-006: Rayleigh–Plesset electric pressure term

| Field | Content |
|-------|---------|
| **Location** | §3.2, term ε₀E²/2 |
| **Quote** | Electric field term in modified Rayleigh–Plesset |
| **Claim** | E² contribution affects bubble dynamics. |
| **Re-derivation** | ε₀E²/2 at E=10⁸ V/m → ~4.4×10⁴ Pa (~0.04 MPa). Collapse pressures are GPa-scale; electric term is ~10⁻⁵ of that. |
| **Why it matters** | Overstating electric contribution to collapse severity. |
| **Severity** | **Tier B** |
| **Required assumption** | Treat electric term as minor unless E >> 10⁸ V/m (e.g. 10⁹ V/m → ~4 MPa). |
| **Falsify/validate** | Compare ε₀E²/2 vs typical P_bubble, P_∞ in simulation. |
| **Simulation impact** | Include only if E is in high-enhancement regime; document as secondary. |
| **Status (2026-12-30)** | **Paper now qualifies the electric term** — §3.2 notes \(\epsilon_0 E^2/2 \approx 4.4\times 10^4\,\mathrm{Pa}\) at \(10^8\,\mathrm{V/m}\) is negligible compared with GPa collapse pressures. That is a model qualification, not a measured collapse pressure. |

---

## Issue IL-007: Electron capture p+e⁻→n+νe energy requirement

| Field | Content |
|-------|---------|
| **Location** | §2.4, §6.1 |
| **Quote** | "σ = σ₀×P_overlap = 10⁻²¹×10⁻³ = 10⁻²⁴ m²" and "p+e⁻→n+νe (ΔE ≈ 0.78 MeV) exceed energy density localizable… capped at 10–100 eV/atom" |
| **Claim** | Neutron formation via electron capture is possible at low energy. |
| **Re-derivation** | Inverse beta decay requires Q≈0.782 MeV (endothermic). Condensed-matter mechanisms cap at 10–100 eV/atom. Paper itself states this exceeds localizable energy. |
| **Why it matters** | p+e⁻→n+νe cannot proceed without ~0.78 MeV input; "base cross-section" approach is not physically justified. |
| **Severity** | **Tier A** |
| **Required assumption** | Either: (a) drop p+e⁻→n as primary neutron source, or (b) specify an alternative path (e.g. Widom–Larsen surface plasmon) with explicit energy source. |
| **Falsify/validate** | Check neutron production pathways; require energy budget for any weak-process route. |
| **Simulation impact** | Do not use σ=σ₀×P_overlap for p+e⁻→n without energy-source model. |
| **Status (2026-12-30)** | **OPEN** — the Q4 conclusion keeps `EQ-OPEN-EC-01` OPEN. The 0.782 MeV threshold remains. Lean form-DISPROVEN under the assumed 10–100 eV/atom cap does not close the obligation. |

---

## Issue IL-008: D+D→He-4 gamma suppression

| Field | Content |
|-------|---------|
| **Location** | §5.2.1, E_nuclear = E_phonon + E_electronic + E_recoil + E_γ; "E_γ ≪ E_nuclear" |
| **Quote** | "suppression of high-energy gamma emission" so energy goes to lattice/electronic |
| **Claim** | 23.8 MeV from D+D→⁴He can be channeled into phonons/electrons without gammas. |
| **Re-derivation** | D+D→⁴He+γ is highly suppressed (~10⁻⁵ branch); standard D+D branches are He³+n (2.45 MeV) and T+p (4.03 MeV). Direct ⁴He requires different reaction path. Need explicit mechanism (selection rules, recoil, screening) for gamma suppression. |
| **Why it matters** | Core LENR signature (heat without gammas) needs a clear nuclear-physics mechanism. |
| **Severity** | **Tier A** |
| **Required assumption** | Specify reaction path (e.g. lattice-coupled ⁴He formation, Widom–Larsen, or branching from standard D+D) and how momentum/energy are conserved without observable γ. |
| **Falsify/validate** | Predict gamma upper bound; compare to experiments. |
| **Simulation impact** | Model must specify branching and energy partition; gamma yield as output. |
| **Status (2026-12-30)** | **OPEN** — the Q2 conclusion keeps `EQ-OPEN-RAD-01` OPEN. Harmonic DOS and the named Franck–Condon class do not reach the suppression target. That is model-class non-closure, not a proof that suppression is impossible. |

---

## Issue IL-009: Multi-phonon coherence N~2×10⁷

| Field | Content |
|-------|---------|
| **Location** | §2.8.1, P_multi-phonon ∝ (g/(ℏω))^N, N = ΔE/(ℏω) |
| **Quote** | "N ~ 2×10⁷ phonons must act coherently" for ΔE~1 MeV, ℏω~50 meV |
| **Claim** | Coherent multi-phonon processes can supply 1 MeV. |
| **Re-derivation** | N = 1e6/50e-3 = 2e7. (g/(ℏω))^N with g~0.1–1 eV/Å, ℏω~50 meV → base <1, exponent 2e7 → vanishingly small unless nonstandard coherent mechanism. |
| **Why it matters** | Undermines phonon-nuclear coupling as main energy bridge unless alternative model. |
| **Severity** | **Tier B** |
| **Required assumption** | Either: (a) adopt coherent/squeezed-state model that circumvents simple product, or (b) treat phonon coupling as sub-MeV enhancer only, not full MeV supplier. |
| **Falsify/validate** | Compute P_multi-phonon with stated N; compare to required rate. |
| **Simulation impact** | Phonon coupling should not assume classical N-phonon independence; use explicit coherence model if kept. |
| **Status (2026-12-30)** | **OPEN for MeV supply** — the Q1 conclusion rules out naive \(g^N\) under the stated bounds. The derived remainder stays 23.8 MeV. `EQ-OPEN-MEV-01` stays OPEN. Phonon coupling is not a demonstrated MeV supplier. |

---

## Issue IL-010: Helium-4 yield vs heat

| Field | Content |
|-------|---------|
| **Location** | LaTeX §5.2(b), "10¹¹–10¹³ He-4 atoms/W·hr" |
| **Claim** | He-4 yield consistent with Arata–Zhang, Case–Miles. |
| **Re-derivation** | 1 W = 1 J/s. 1 W·hr = 3600 J. If heat from D+D→⁴He at 23.8 MeV/reaction: reactions = 3600/(23.8e6×1.6e-19) ≈ 9.4×10¹⁴ reactions per W·hr. So 10¹¹–10¹³ He atoms/W·hr implies only 10⁻¹–10⁻³ of heat from that channel, or detection/retention loss. |
| **Why it matters** | Either heat is not dominantly from D+D→⁴He, or yield is underestimated, or retention/fractionation applies. |
| **Severity** | **Tier A** |
| **Required assumption** | State explicitly: (a) He-4 is tracer not main heat channel, or (b) retention/detection factor, or (c) different Q-value. |
| **Falsify/validate** | Plot He-4 vs excess heat; require consistent slope with assumed Q and efficiency. |
| **Simulation impact** | Output He/reaction and heat/reaction; compare to observed He/W·hr. |
| **Status (2026-12-30)** | **OPEN** — the paper states reported \(^4\mathrm{He}\) yields of \(10^{11}\)–\(10^{13}\) atoms/W·hr are 100–10,000 below the theoretical yield if all heat is D+D→\(^4\mathrm{He}\). `EQ-OPEN-YIELD-01` stays OPEN. |

---

## Issue IL-011: BEC critical temperature for deuterons

| Field | Content |
|-------|---------|
| **Location** | §2.6, T_c = (2πℏ²/(mk_B))(n/ζ(3/2))^(2/3) |
| **Quote** | Prior: T_c ≈ 7.9 K for n=10²⁸ m⁻³ deuterons (arithmetic error) |
| **Claim** | Deuteron BEC possible in metal; "localized pockets" may reach BEC. |
| **Re-derivation** | Ideal Bose-gas evaluator at stated inputs is T_c ≈ **3.70 K** (F03 / MATH-03). Deuterons in Pd are not free; they are in periodic potential, screened, possibly paired. Ideal-gas T_c is a **comparator only**, not a condensate claim. |
| **Why it matters** | BEC claims for coherent nuclear effects need lattice-appropriate theory; wrong T_c also mis-scales illustrative non-equilibrium arithmetic (~85 K not ~182 K). |
| **Severity** | **Tier B** |
| **Required assumption** | Label T_c as ideal-gas comparator for unbound D; lattice invalidates treating it as condensation criterion. |
| **Falsify/validate** | Independent SciPy fixture MATH-03; compare to effective T_c in tight-binding or mean-field model for D in Pd. |
| **Simulation impact** | If BEC used, implement lattice-modulated density of states; never infer nuclear rates from ideal T_c alone. |
| **Status (2026-12-08 F03)** | **Arithmetic corrected** to ≈ 3.70 K; ideal-gas comparator label densified; no condensate claim. |
| **Status (2026-12-30)** | **Current text matches the earlier arithmetic correction** — the ideal-gas comparator remains \(T_c \approx 3.70\,\mathrm{K}\). No condensate claim. |

---

## Issue IL-012: Coherence length ξ

| Field | Content |
|-------|---------|
| **Location** | §2.5.1, ξ = ℏv_F/ΔE |
| **Quote** | ξ ≈ 6.6 nm for v_F≈10⁶ m/s, ΔE≈0.1 eV |
| **Claim** | Clusters < ξ maintain coherence for collective tunneling. |
| **Re-derivation** | ξ = 1.055e-34×1e6/(0.1×1.6e-19) ≈ 6.6e-9 m = 6.6 nm. Numerically consistent. ΔE interpretation (gap vs LENR scale) should be explicit. |
| **Why it matters** | Sets cluster size for coherent effects. |
| **Severity** | **Tier B** |
| **Required assumption** | Define ΔE clearly (superconducting gap, LENR activation energy, or other). |
| **Falsify/validate** | Vary ΔE, v_F; check sensitivity of rate to ξ. |
| **Simulation impact** | Use ξ as maximum coherent-cluster diameter in rate model. |
| **Status (2026-12-30)** | **Paper now separates the two scales** — §2.5.1 gives \(\xi_e \approx 6.6\,\mathrm{nm}\) and \(\xi_D \approx 7.2\,\mathrm{pm}\). Both are model scales, not measured cluster sizes. |

---

## Issue IL-013: Phonon-nuclear coupling g_ph-nuc units

| Field | Content |
|-------|---------|
| **Location** | §2.8.1, g_ph-nuc = (∂V/∂u)·√(ℏ/(2Mω)) |
| **Quote** | g_ph-nuc ≈ 0.1–1 eV/Å |
| **Claim** | ∂V/∂u ≈ 1–10 eV/Å from lattice strain. |
| **Re-derivation** | √(ℏ/(2Mω)) has units √(J·s/(kg·s⁻¹)) = √(J·s²/kg) = m. ∂V/∂u has units eV/m. Product: eV/m × m = eV. Paper gives eV/Å—dimensionally inconsistent unless ∂V/∂u is in eV/Å. If ∂V/∂u in eV/Å, √ factor should be dimensionless or in Å. Need unit audit. |
| **Why it matters** | Coupling strength drives phonon-nuclear transfer; wrong units corrupt rates. |
| **Severity** | **Tier A** |
| **Required assumption** | Resolve dimensions: ensure g has units appropriate for Hamiltonian (energy or energy/length). |
| **Falsify/validate** | Write full Γ_transfer expression with explicit units. |
| **Simulation impact** | Use dimensionally consistent g in phonon-coupling module. |
| **Status (2026-12-30)** | **Paper now states energy units** — §2.8.1 says \(g_{\mathrm{ph-nuc}}\) has units of energy and gives an illustrative \(0.397\)–\(3.97\,\mathrm{eV}\) at the stated inputs. The earlier eV/Å label is not the current unit statement. The coupling remains a model assumption, not a nuclear matrix element. |

---

## Issue IL-014: Bubble collapse temperature 10⁵ K

| Field | Content |
|-------|---------|
| **Location** | §3.2, "Localized temperatures can exceed 10⁵ K" |
| **Claim** | Collapse can reach 10⁵ K. |
| **Re-derivation** | Sonoluminescence is typically 10⁴ K; 10⁵ K is extreme. Requires strong collapse, minimal heat loss. |
| **Why it matters** | Affects claim that collapse supports nuclear conditions. |
| **Severity** | **Tier B** |
| **Required assumption** | Document regime (bubble size, drive, surface proximity) where 10⁵ K is predicted; cite or derive. |
| **Falsify/validate** | Compare to MD or hydro simulations of collapse T. |
| **Simulation impact** | T_max as function of R, P_drive, γ; use conservative range if uncertain. |
| **Status (2026-12-30)** | **Paper now qualifies the temperature** — §3.2 says \(10^5\,\mathrm{K}\) applies to extreme regimes and that single-bubble sonoluminescence typically reaches about \(10^4\,\mathrm{K}\). The electrolysis regime is still to be specified when the estimate is applied. |

---

## Issue IL-015: Symbol overloading (E, σ, R)

| Field | Content |
|-------|---------|
| **Location** | Glossary §8 |
| **Quote** | E = energy or electric field; σ = cross-section or surface tension; R = reaction rate or bubble radius |
| **Claim** | Context clarifies usage. |
| **Re-derivation** | N/A |
| **Why it matters** | Simulation code and equations must disambiguate to avoid bugs. |
| **Severity** | **Tier B** |
| **Required assumption** | Use distinct symbols in equations (e.g. E_kin, E_field; σ_nuc, σ_surf; R_rate, R_bubble). |
| **Falsify/validate** | Audit all equations for symbol consistency. |
| **Simulation impact** | Enforce unique names in implementation. |
| **Status (2026-12-30)** | **Formal names now disambiguate the overloaded symbols** — the taxonomy and the paper symbol map distinguish `E_eigen` / `E_field` / `E_kin`, `n_prin` / `n_dens`, and `R_rate` / `R_bubble` / `R_overlap_count`. Those names do not by themselves prove every draft surface uses a unique symbol. |

---

## Issue IL-016: Gamow factor for D+D

| Field | Content |
|-------|---------|
| **Location** | LaTeX §2.4, P_tunnel ~ exp(-2π Z₁Z₂e²/(ℏv)); "P_tunnel ~ 10⁻⁸⁵ at thermal velocities" |
| **Claim** | Thermal D+D tunneling probability is ~10⁻⁸⁵. |
| **Re-derivation** | For D+D, Z₁=Z₂=1. At 300 K, v ~ √(2k_B T/m) ~ 2e4 m/s. Arg ≈ 2π×1.44e-9/(1.05e-34×2e4) ~ 4e21; exp(-4e21) is effectively zero. 10⁻⁸⁵ is plausible order of magnitude. |
| **Why it matters** | Baseline for enhancement; 10⁵ enhancement → 10⁻⁸⁰ still negligible without further mechanisms. |
| **Severity** | **Tier B** |
| **Required assumption** | Combine with f_enhancement and density/volume; ensure product can reach observable rates. |
| **Falsify/validate** | Full rate calculation R = n²⟨σv⟩×f_enhancement; compare to 1 reaction/s or similar. |
| **Simulation impact** | Implement Gamow factor and thermal average; multiply by f_enhancement. |
| **Status (2026-12-30)** | **Still an illustrative rate budget** — the paper keeps \(P_{\mathrm{bare}} \sim 10^{-85}\) and the \(10^3\)–\(10^5\) band. The product remains about \(10^{-80}\). The two-body bookkeeping conclusion keeps `EQ-OPEN-RATE-01` OPEN. |

---

## Issue IL-017: Energy gap "capped at 10–100 eV/atom"

| Field | Content |
|-------|---------|
| **Location** | §6.1, "exceed the energy density localizable… capped at 10–100 eV/atom" |
| **Claim** | Screening/coherence/interface mechanisms provide at most 10–100 eV/atom. |
| **Re-derivation** | Consistent with screening ~1–3, field effects on barrier, etc. 0.78 MeV for p+e⁻→n far exceeds this. |
| **Why it matters** | Puts upper bound on what condensed-matter effects can do; rules out direct p+e⁻→n. |
| **Severity** | **Tier A** |
| **Required assumption** | Use 10–100 eV/atom as cap for mechanism outputs; require alternative for MeV-scale needs. |
| **Falsify/validate** | Compare local energy density from Poisson–Schrödinger to 100 eV/atom. |
| **Simulation impact** | Flag any mechanism output > 100 eV/atom as speculative. |
| **Status (2026-12-30)** | **Cap remains an assumed bound** — 10–100 eV/atom is still the stated condensed-matter budget. Under that AX cap, Lean bounds the per-atom electron-capture form. `EQ-OPEN-EC-01` stays OPEN. |

---

## Issue IL-018: Casimir-induced pressure 0.1–1 GPa

| Field | Content |
|-------|---------|
| **Location** | LaTeX §5.1, "Casimir-Induced Pressures: Elevate confinement pressure in nanogaps to ~0.1–1 GPa" |
| **Claim** | Casimir force can produce 0.1–1 GPa pressure. |
| **Re-derivation** | P = F/A. For F ~ 1 mN, A ~ 1 µm²: P = 1e-3/1e-12 = 1e9 Pa = 1 GPa. So with corrected Casimir force (mN), 1 GPa is plausible for 1 µm². For 10⁻⁷ N: P = 100 kPa. |
| **Why it matters** | Links to IL-001: if Casimir is 10⁻⁷ N, pressure is 100× smaller. |
| **Severity** | **Tier A** (if Casimir kept at 10⁻⁷ N) |
| **Required assumption** | Resolve IL-001 first; then recompute P = F/A for actual F, A. |
| **Falsify/validate** | Use consistent F from IL-001. |
| **Simulation impact** | Pressure in nanogap model uses F/A from Casimir module. |
| **Status (2026-12-30)** | **Arithmetic now follows the corrected force; pressure is not measured** — with \(F \approx 1.3\,\mathrm{mN}\) and \(A=1\,\mu\mathrm{m}^2\), \(P=F/A \approx 1.3\,\mathrm{GPa}\). Canonical §2.5 states the corrected force and does not restate the older 0.1–1 GPa sentence. That pressure is ideal-plate geometry arithmetic, not a measured nanogap pressure. |

---

## Summary

| Severity | Count |
|----------|-------|
| Tier A | 12 |
| Tier B | 6 |

**Priority order for fixes:** IL-001, IL-002, IL-003, IL-004, IL-007, IL-008, IL-010, IL-013, IL-017, IL-018 (Tier A), then IL-006, IL-009, IL-011, IL-012, IL-014, IL-015, IL-016 (Tier B).
