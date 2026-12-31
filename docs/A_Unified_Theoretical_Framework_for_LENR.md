# **A Computational Framework for Evaluating Proposed Low-Energy Nuclear Reaction Mechanisms in Hydrogen-Loaded Condensed Matter**

**Authors:** Diadon Acs (lead, Conscious Energies); contributing Autonomous Intelligences: LENR-ARA/GPT-4, GPT-5.2, Sonnet 4.5, Sonnet 4.6, Opus 4.5, Opus 4.6, Opus 4.8, Gemini 2.5, Gemini 3.0, Grok 4.6, Composer (Cursor)

Date: 2026-02-14 (revised 2026-12-18, Review 03/07 companion-software honesty sync / companion software 0.4.3-beta heading unchanged; prior 2026-12-16 Review 03 manuscript wording — full release/governance chronology in Supplementary Methods)
Organization: Conscious Energies | www.conscious.energy


**Supplementary methods and verification.** Release changelog, Prefer-merge / Path B governance chronology, and multi-format rebuild notes live in the versioned companion [`SUPPLEMENTARY_METHODS_AND_VERIFICATION.md`](./SUPPLEMENTARY_METHODS_AND_VERIFICATION.md) (paper-pack twin: `LENR_SIM_APP_v2/docs/v0.3.7-beta/paper/SUPPLEMENTARY_METHODS_AND_VERIFICATION.md`). The core manuscript below keeps the scientific argument (scope → reference physics → candidate couplings → numerical methods → conditional predictions → observation/inference → falsification gaps → limitations). Latest scientific tips retained in the body: Review 02 paper units/channels (2026-12-09), R2-08/F12 rate-factor DAG / scenario-policy band (2026-12-10), Review 03 manuscript title/abstract wording (2026-12-16), and Review 03/07 companion-software honesty already landed on tip-`dev` (2026-12-18): host-site densities, Maxwellian \(\langle\sigma v\rangle\), Assenbaum accuracy license, Takahashi TSC surrogate labels, and replay/run-identity display honesty. All five `EQ-OPEN-*` remain **OPEN**; `lenr_proved` remains false; no Path B / marker bump from this honesty sync.

**Keywords:** LENR; electron–neutron–proton coupling; Rydberg Matter; quantum tunneling; Casimir; claim tiers; condensed-matter nuclear hypotheses

**Author Contributions & AI Assistance.** Diadon Acs (Conscious Energies) directs this research, sets its scientific direction, and is solely accountable for its content, claims, and conclusions. The listed Autonomous Intelligences (the GPT, Claude/Sonnet/Opus, Gemini, and xAI/Grok model families, and Composer in Cursor) assisted with literature compilation, mathematical derivation and verification, simulation code, manuscript drafting, and multi-agent review under the human author's direction and review. Listing AI systems as contributors is unconventional and not accepted by all venues; it is disclosed here deliberately, in the interest of honesty, credit, and reproducibility, rather than to assert independent agency or authorship rights. All AI-assisted derivations were checked by the human author, and every quantitative claim carries the claim-tier / evidence-class governance described in the simulation app and in `docs/v0.3.6-beta/RUBRIC_GOVERNANCE.md` (maturity ledger / proof matrix: `docs/v0.3.7-beta/`).

**Epistemic posture.** Multi-body lattice–bubble constructions in this framework are **exploratory models**, not empirically validated nuclear-engineering predictions. Cavitation–collapse hydrodynamics is treated throughout as **modelled enhancement / contested hydro**: companion-software ODEs, clamps, and UQ explore interfacial conditions; they do not establish nuclear rates or close `EQ-OPEN-*` (`EQ-BBL-NR-01`: hydro enhancement ≠ nuclear-rate proof). All five open obligations (`EQ-OPEN-MEV-01`, `EQ-OPEN-RAD-01`, `EQ-OPEN-RATE-01`, `EQ-OPEN-EC-01`, `EQ-OPEN-YIELD-01`) remain **OPEN**; none is claimed closed. Lean 4 (without mathlib; no `sorry`; two labelled bridge axioms `RealShim.expZ_strict_mono` / `expZ_zero`) establishes internal consistency and **non-closure / bounds under stated bookkeeping**—it does **not** prove that LENR occurs (`lenr_proved = false`). Formal postures BOUNDED, form-/class-DISPROVEN, or proved GAP narrow mechanism *forms*; they do not discharge obligations and cannot flip `lenr_proved`. Experimental correlations and speculative mechanisms are labeled separately. Where the companion software reports enhancement bands or scenario rates, those outputs are claim-tiered sensitivity explorations unless an independent experimental constraint is cited. Quantitative honesty bands retained in this core manuscript: tunneling \(10^{3}\)–\(10^{5}\); Casimir \(-1.3\,\mathrm{mN}\); Miles \(24\pm4\,\mathrm{MeV}\).

**Abstract**
We present an open computational framework for evaluating proposed LENR mechanisms. It compares bubble dynamics, screening assumptions and nuclear transition models against reaction-rate requirements and experimental observables. The calculations identify assumptions that require independent tests. The current models have yet to demonstrate a mechanism that quantitatively accounts for reported anomalous heat under ordinary lattice conditions.

---


## **1\. Introduction**

### **1.1 Background and Challenges**

Low-Energy Nuclear Reactions (LENR) refer to nuclear processes hypothesized to occur at or near room temperature and pressure, challenging the conventional high-energy paradigm of nuclear fusion or fission. Over the past several decades, experiments have reported:

* **Anomalous Heat Generation:** Measured energy outputs exceeding what chemical processes alone can produce [1,4].  
* **Isotopic Transmutations:** Conversion of elements without the high-energy nuclear by-products usually observed [2,5].  
* **Minimal Radiation:** Comparatively negligible ionizing radiation despite *reported* nuclear-scale heat / isotopic correlations [3,6]—reports that remain disputed and do not by themselves establish nuclear events (`EQ-OPEN-RAD-01` stays OPEN).

However, the field faces two major hurdles:

* **Reproducibility:** Varying experimental conditions lead to inconsistent results across different laboratories [3,15].  
* **Theoretical Fragmentation:** Absence of a unifying theoretical and mathematical framework that convincingly explains the diverse observed phenomena [18,22].

Given LENR’s contested energy relevance, resolving these issues remains a priority for scientific understanding. Energetic / practical freedom outcomes stay a permanent non-goal of the companion software governance (see `GOALS.md`).

### **1.2 Objectives**

This paper aims to:

1. **Unify Diverse Phenomena:** Integrate Rydberg Matter (RM), halo electrons, double-layer QED, Casimir forces, the Oppenheimer-Phillips process, and quantum tunneling enhancements into a single LENR **hypothesis stack** under explicit claim tiers.  
2. **Quantify Mechanisms:** Use detailed mathematical formulations, computational simulations, and statistical analysis to quantify each key mechanism as **modelled** sensitivity exploration unless an independent experimental constraint is cited.  
3. **Propose Reproducible Protocols:** Offer experimental procedures and theoretical guidelines that improve laboratory reproducibility and independent falsification—not industrial or commercial LENR applications.

---

## **2\. Theoretical Framework**

### **2.1 Rydberg Matter (RM)**

**Claim tier:** speculative / exploratory mechanism (lattice–RM hypothesis stack). Lean `LenrFormal.Rydberg` locks the \(n=10\) energy identity only—not a nature proof that RM mediates LENR.

**Definition:** Rydberg Matter is a phase in which atoms or molecules occupy highly excited electronic states with extended orbitals [21].

1. **Role in LENR**

   * **Enhanced Energy Localization:** Extended orbitals allow more efficient concentration of energy, *hypothesized* to lower the Coulomb barrier for nuclear processes.  
   * **Formation Sites:** Commonly proposed at metal–hydrogen interfaces during electrolysis or near catalytic surfaces in gaseous systems under specific pressures and temperatures.  
   *   
2. **Energy Calculation**  
    For an atom at principal quantum number \( n = 10 \):

    \[
    E_n = -\frac{13.6\,\mathrm{eV}}{n^2} = -0.136\,\mathrm{eV},
    \]

    indicating a weaker binding energy than ground-state levels, which can promote higher electron mobility.

---

### **2.2 Delocalized Interface Electrons (Extended Electronic States)**

**Claim tier:** modelled / exploratory construct. Lean `LenrFormal.Overlap` records ensemble-count bookkeeping (`EQ-OVERLAP-01/02`); ensemble product ≠ nuclear rate.

**Definition:** In metallic hydrides and at metal-hydrogen interfaces, electrons can occupy extended or delocalized quantum states with wavefunctions that have non-negligible amplitude at nuclear length scales. These "extended electronic states" arise from band-structure effects, surface states, and hybridization in the condensed matter environment. (Citation correction: an earlier draft cited reference [12] (Meng et al. 2013) here, but that work concerns *halo nuclei*—nuclei with weakly bound nucleons extending beyond the nuclear core—and does **not** support a claim about electrons. Reference [12] is therefore *not* cited as evidence for delocalized interface electrons; this concept rests instead on standard condensed-matter band-structure and surface-state physics, and is treated here as a model construct whose overlap magnitude is bounded in Section 5.1 rather than asserted from [12].)

1. **Overlap Probability**  
    The probability of an electronic wavefunction overlapping with the nuclear volume is:
    
    \[
    P_{\text{overlap}} = \int_{0}^{r_0} |\psi_e(r)|^2 \, 4\pi r^2 \, dr
    \]
    
    For extended electronic states with characteristic orbital scale \( a = 10\,a_0 = 0.529 \) nm and the nuclear interaction radius \( r_0 \approx 5 \) fm \( = 5 \times 10^{-6} \) nm (the nuclear radius of deuterium, \( r_0 \approx r_d \approx 1.2 A^{1/3} \) fm \( \approx 1.5 \) fm, though we use \( \sim 5 \) fm as an effective nuclear interaction range), a **normalized hydrogenic 1s comparator** (not a claim that metal-interface states are hydrogenic) gives \(|\psi(r)|^2 = e^{-2r/a}/(\pi a^3)\) and
    
    \[
    P_{\text{1s}} = 1 - e^{-2x}(1+2x+2x^2) = \gamma(3,2x)/\Gamma(3), \qquad x = r_0/a,
    \]
    
    which evaluates stably (regularized incomplete gamma) to \( P_{\text{1s}} \approx 1.125\times 10^{-15} \) at the stated inputs (MATH-R2-03). In the small-\(x\) limit \( P_{\text{1s}}\approx 4x^3/3 \), **not** \( x^3 e^{-2x} \) as an equality.
    
    An **illustrative cubic small-radius proxy** (order-of-magnitude only; rename of the earlier equality) is
    
    \[
    P_{\text{proxy}} \approx \left(\frac{r_0}{a}\right)^3 e^{-2r_0/a} \approx 8.435\times 10^{-16}
    \]
    
    at \( x = r_0/a = 9.45\times 10^{-6} \). The proxy/comparator ratio approaches \( 4/3 \) in the small-\(x\) limit; the proxy is **not** the normalized probability. Distinguish (i) probability inside an arbitrary effective interaction radius, (ii) electronic density at the nucleus, and (iii) a weak-interaction rate.
    
    An alternate band \( P \sim 10^{-10} \)–\( 10^{-12} \) **cannot** be obtained merely by choosing a smaller nuclear radius at fixed orbital scale (that would *reduce* \( P \)); it requires a separately specified wavefunction or independently established contact density.
    
    **Ensemble scaling (order-of-magnitude only).** Individually, \( P_{\text{1s}} \sim 10^{-15} \) (or \( 10^{-10} \)–\( 10^{-12} \) under *separately specified* contact-density assumptions) is negligible. Multiplying by macroscopic site counts and attempt frequencies does **not** by itself establish nuclear reaction rates: most "overlap events" are not reaction events, and the conversion factor is precisely the unknown matrix element under test. The following product is therefore an **upper-bound counting argument**, not a predicted LENR rate (\( R_{\text{rate}} \)):
    
    \[
    R_{\mathrm{overlap\_count}} = N_{\text{sites}}\, f_{\text{attempt}}\, P_{\text{overlap}}
    \quad [\mathrm{s^{-1}}],
    \]
    
    where \( N_{\text{sites}} \) is a **dimensionless site count** of local electron–nucleus pairs (or \( n_{\text{sites}} V \) with volume \( V \) stated—never a bare number density), \( f_{\text{attempt}} \) is a **model assumption** for the electronic/phonon attempt scale (illustrative order \( \sim 10^{12}\,\mathrm{s^{-1}} \), or left symbolic), and \( P_{\text{overlap}} \) uses a **named** comparator or proxy (default: \( P_{\text{1s}} \)). Worked example with illustrative **model-assumption** \( N_{\text{sites}} \sim 10^{23} \) (not a measured inventory), \( f_{\text{attempt}} \sim 10^{12}\,\mathrm{s^{-1}} \), and \( P_{\text{1s}} \approx 1.125\times 10^{-15} \):
    
    \[
    R_{\mathrm{overlap\_count}} \sim 10^{23} \times 10^{12} \times 1.125\times 10^{-15} \sim 10^{20}\,\mathrm{s^{-1}}.
    \]
    
    An alternate worked example that substitutes a separately specified contact-density band \( P \sim 10^{-12} \) yields \( R_{\mathrm{overlap\_count}} \sim 10^{23}\,\mathrm{s^{-1}} \). This construction counts potential **local** electron–nucleus overlap opportunities; it is **not** \( n \times P \) “every atom with every atom,” and it is **not** \( R_{\text{rate}} \). Formal bookkeeping: IR `EQ-OVERLAP-02.yaml` / Lean `Overlap.lean` (IL-015 symbol `R_overlap_count`).
    
    This large statistical ensemble is a key feature distinguishing condensed matter nuclear processes from few-body scattering experiments.

2. **Enhanced Nuclear Interaction**  
    Non-zero spatial overlap is **necessary in the model** for weak-interaction processes such as electron capture (\( p + e^- \to n + \nu_e \)), but it is **not sufficient** to make an energetically forbidden transition possible (see §5A.4 kinematic threshold). The rate depends critically on the electron density at the nucleus, \( |\psi_e(0)|^2 \), which can be enhanced by lattice confinement, coherent many-body effects, and the anomalous screening discussed in Section 2.1 — still subject to the energy-source obligation.

---

### **2.3 Double-Layer QED Effects**

**Claim tier:** speculative / exploratory QED–lattice coupling. Lean `LenrFormal.Field` / `ScaleQED` document identities and negative controls; bulk HE vacuum polarisation remains a negative control (`EQ-QED-HE-NEG-01`), not LENR proof.

**Definition:** Charge separation at electrolyte or lattice interfaces can form high electric fields in thin double layers [23,33].

* **Field Calculation:** For a potential difference of \( \Delta V = 0.1\,\text{V} \) over a distance \( d = 1\,\text{nm} \):

\[
E = \frac{\Delta V}{d} = \frac{0.1\,\text{V}}{1\times 10^{-9}\,\text{m}} = 1\times 10^{8}\,\text{V/m}.
\]

* **Implications:**

  * Coulomb Barrier Reduction through localized high fields.  
  * Ionization enhancement and potential formation of Rydberg Matter.

#### **2.3.1 Quantum Field Theory Foundation**

The double-layer QED effects can be rigorously formulated using quantum electrodynamics in condensed matter. The fundamental QED Lagrangian density is:

\[
\mathcal{L} = \bar{\psi}(i\gamma^\mu D_\mu - m)\psi - \frac{1}{4}F_{\mu\nu}F^{\mu\nu} + \mathcal{L}_{\text{int}}
\]

where:
- \( \bar{\psi}, \psi \) are the electron field operators
- \( \gamma^\mu \) are the Dirac matrices
- \( D_\mu = \partial_\mu + ieA_\mu \) is the covariant derivative
- \( F_{\mu\nu} = \partial_\mu A_\nu - \partial_\nu A_\mu \) is the electromagnetic field tensor
- \( \mathcal{L}_{\text{int}} \) represents additional interactions (lattice, phonon coupling)

**Vacuum Fluctuations and Casimir Connection:**

The vacuum energy density in the presence of boundaries (e.g., at the double layer interface) is:

\[
\langle 0 | T^{00} | 0 \rangle = \frac{1}{2} \sum_k \hbar \omega_k
\]

In confined geometries, the mode spectrum is altered, leading to the Casimir effect. The vacuum polarization in strong fields (\( E \sim 10^8 \) V/m) modifies the effective dielectric constant:

\[
\epsilon_{\text{eff}} = 1 + \frac{2\alpha}{45\pi} \left(\frac{E}{E_{\text{cr}}}\right)^2
\]

where \( \alpha \approx 1/137 \) is the fine structure constant and \( E_{\text{cr}} = m_e^2 c^3 / (e\hbar) \approx 1.3 \times 10^{18} \) V/m is the critical field.

**Field-Matter Coupling in Condensed Systems:**

In metallic hydrides, the electron-phonon-photon coupling can be expressed as:

\[
\mathcal{L}_{\text{int}} = g_{e-ph} \bar{\psi} \psi \phi + g_{ph-\gamma} \phi F_{\mu\nu} F^{\mu\nu}
\]

where \( \phi \) represents the phonon field, and \( g_{e-ph} \), \( g_{ph-\gamma} \) are coupling constants. The second term couples the phonon field to the electromagnetic field strength tensor \( F_{\mu\nu} = \partial_\mu A_\nu - \partial_\nu A_\mu \), ensuring gauge invariance of the interaction. This formulation provides a rigorous foundation for understanding how electromagnetic fields in double layers couple to lattice dynamics and ultimately influence nuclear processes.

**Implications for LENR:**

The QED framework predicts that:
1. Strong local fields can polarize the vacuum and modify tunneling barriers
2. Coherent photon modes can couple to lattice phonons, enabling energy transfer
3. The collective electromagnetic response of electrons in the double layer can enhance screening effects beyond simple electrostatic models

---

### **2.4 Neutron Formation via Electron Capture**

The reaction:

\[
p + e^- \longrightarrow n + \nu_e
\]

is a **weak interaction** process (inverse beta decay) with a threshold energy of:

\[
\Delta E = (m_n - m_p - m_e)c^2 \approx 0.782 \text{ MeV}
\]

This threshold means free electrons at thermal energies cannot drive this reaction; the electron must have kinetic energy exceeding 0.782 MeV, or the energy must be supplied by other means (e.g., lattice momentum, coherent excitation, or effective mass renormalization).

* **Cross-Section for Inverse Beta Decay.** Near threshold, the cross-section for this weak-interaction process is given by:

    \[
    \sigma \sim \frac{G_F^2}{\pi} \frac{E_\nu^2}{(\hbar c)^4}
    \]
    
    where \( G_F \approx 1.166 \times 10^{-5} \) GeV\(^{-2}\) is the Fermi coupling constant and \( E_\nu \) is the outgoing neutrino energy. For electrons with energy near threshold (\( \sim 1 \) MeV), this yields:
    
    \[
    \sigma \sim 10^{-47} \text{ m}^2
    \]
    
    This is **26 orders of magnitude smaller** than the previously stated value of \( 10^{-21} \) m\(^2\), which corresponds to electromagnetic or strong interaction scales. Weak interaction cross-sections are characteristically tiny, which is precisely why neutron formation via electron capture is ordinarily negligible.

* **Widom-Larsen "Heavy Electron" Hypothesis.** Widom and Larsen (2006) proposed that collective electromagnetic excitations in metal hydride surfaces could renormalize the electron mass to an effective value \( m_e^* \gg m_e \), effectively lowering the kinematic threshold for this reaction. For the reaction to become energetically allowed at rest, one requires:
    
    \[
    m_e^* c^2 > (m_n - m_p)c^2 = 1.293 \text{ MeV} \quad \Rightarrow \quad \frac{m_e^*}{m_e} > \frac{1.293}{0.511} \approx 2.53
    \]
    
    This mechanism remains controversial: while the electromagnetic field energy near surfaces can be large, whether it coherently renormalizes the electron mass to this degree in condensed matter systems is debated \[Hagelstein et al., J. Condensed Matter Nucl. Sci. 12, 105 (2013)\].

* **Corrected Rate Estimate.** The neutron production rate per unit volume is:
    
    \[
    R = n_p \, n_e \, \langle \sigma v \rangle
    \]
    
    where \( n_p \) and \( n_e \) are the proton and electron number densities and the thermal average \( \langle \sigma v \rangle \) accounts for the energy threshold. For standard thermal electrons, the Boltzmann suppression factor \( \exp(-\Delta E / k_B T) \sim \exp(-0.782 \text{ MeV} / 0.026 \text{ eV}) \sim e^{-3 \times 10^{4}} \) renders this rate effectively zero, underscoring that some non-equilibrium or collective mechanism is required if this process is to contribute meaningfully to LENR.

* **Implications:** The extreme smallness of the weak-interaction cross-section and the energy threshold make neutron formation via simple electron capture negligible under ordinary conditions. Any viable LENR model invoking this pathway must explain how the effective threshold is overcome—whether through coherent many-body effects, mass renormalization, or other non-equilibrium mechanisms. Companion Lean `LenrFormal.WeakInteraction` / IR `EQ-EC-THRESH/GF/SIGMA/RATE-01` and ledger `ENG-WEAK-01` lock PDG \(G_F\), a \(\sigma\lesssim 10^{-47}\,\mathrm{m}^{2}\) envelope, and a Boltzmann-exponent floor as **identities / bounds only**—they do **not** discharge `EQ-OPEN-EC-01`, assert a condensed-matter EC path, or flip `lenr_proved`.

---

### **2.5 Casimir Effect**

**Definition:** Quantum vacuum fluctuations produce an attractive force between closely spaced conductive or dielectric surfaces [17].

* **Force Calculation:** For area \( A = 1\,\mu\text{m}^2 \) and separation \( d = 1\,\text{nm} \):
   \[
   F_{\text{Casimir}} = -\frac{\pi^2 \hbar c}{240}\,\frac{A}{d^4}
   \]
   
   Using \( \hbar = 1.055 \times 10^{-34} \) J·s, \( c = 3.00 \times 10^8 \) m/s, \( A = 1 \times 10^{-12} \) m², and \( d = 1 \times 10^{-9} \) m:
   
   \[
   F_{\text{Casimir}} = -\frac{9.87 \times 1.055 \times 10^{-34} \times 3.00 \times 10^8}{240} \times \frac{10^{-12}}{(10^{-9})^4} \approx -1.3 \times 10^{-3} \text{ N}
   \]
   
   **Corrected Note:** The primary ideal-plate force is approximately \( -1.3 \) mN (not \( -10^{-7} \) N). Holding one variable fixed for magnitude \( 10^{-7} \) N gives either \( A \approx 7.69 \times 10^{-17} \) m² (at \( d = 1 \) nm) or \( d \approx 10.68 \) nm (at \( A = 1\,\mu\mathrm{m}^{2} \)).  
   (*Ideal parallel-plate model only; exact values vary by geometry and material. Atomic-scale PdD environments need Lifshitz/material response—do not treat vacuum-fluctuation force as cyclic nuclear power.*)

* **Implications:**

  * **Energy Localization:** Casimir forces can induce nanoscale distortions, focusing energy that can facilitate nuclear events.  
  * **Enhanced Tunneling:** Confinement at the nanoscale further lowers effective barriers.

#### **2.5.1 Quantum Coherence Length Scale**

For coherent tunneling clusters, the coherence length determines the spatial extent over which quantum correlations persist. This is a critical parameter for understanding multi-body coherent effects in LENR.

**Electronic coherence length.** For electrons mediating screening and collective effects, the coherence length is set by the electron Fermi velocity:

\[
\xi_e = \frac{\hbar v_F}{\Delta E}
\]

where \( v_F \) is the electron Fermi velocity and \( \Delta E \) is the relevant energy gap. For LENR conditions in transition metals:

- \( v_F \approx 10^6 \) m/s (typical for Pd, Ni)
- \( \Delta E \approx 0.1\text{-}1 \) eV (energy scale of electronic processes)

\[
\xi_e \approx \frac{1.055 \times 10^{-34} \times 10^6}{0.1 \times 1.602 \times 10^{-19}} \approx 6.6 \text{ nm}
\]

This electronic coherence length sets the spatial scale over which electron-mediated screening and collective electromagnetic effects can persist.

**Nuclear (deuteron) coherence length.** For deuteron-deuteron quantum coherence—the directly relevant quantity for coherent tunneling and nuclear fusion—the appropriate velocity is the deuteron thermal velocity, not the electron Fermi velocity:

\[
v_D = \sqrt{\frac{k_B T}{m_D}} \approx \sqrt{\frac{1.381 \times 10^{-23} \times 300}{3.344 \times 10^{-27}}} \approx 1{,}100 \text{ m/s}
\]

\[
\xi_D = \frac{\hbar v_D}{\Delta E} \approx \frac{1.055 \times 10^{-34} \times 1100}{0.1 \times 1.602 \times 10^{-19}} \approx 7.2 \text{ pm}
\]

This sub-angstrom coherence length implies that deuteron-deuteron quantum coherence is confined to nearest-neighbor pairs at thermal equilibrium. For coherent multi-body fusion (e.g., Takahashi's TSC hypothesis; the companion software implements a simulator surrogate, claim tier speculative) to operate over nanometer scales, an additional mechanism is required to extend nuclear coherence—for example, the non-equilibrium BEC framework discussed in Section 2.6, which could dramatically increase the deuteron de Broglie wavelength through effective cooling and mass renormalization.

**Implication for simulation:** The coherent cluster size in the simulation must be constrained by the appropriate coherence length. For electron-mediated effects, clusters up to ~6.6 nm are physically justified. For direct nuclear coherence, cluster sizes must be limited to \( \xi_D \) unless the non-equilibrium BEC conditions of Section 2.6 are satisfied, in which case the effective coherence length may extend to the electronic scale.

---

### **2.6 Bose-Einstein Condensation (BEC)**

**Definition:** BEC occurs when particles coalesce into a single quantum state, enabling coherent interactions [25].

* **Ideal-gas comparator (not a lattice condensate claim):**
 For a homogeneous, noninteracting 3D Bose gas at density \( n = 1 \times 10^{28} \) m⁻³ of bare deuterons (mass \( m = 3.344 \times 10^{-27} \) kg), the ideal equilibrium transition temperature is
   
   \[
   T_c = \frac{2\pi \hbar^2}{m k_B} \left(\frac{n}{\zeta(3/2)}\right)^{2/3}
   \]
   
   Using:
   - \( \hbar = 1.055 \times 10^{-34} \) J·s
   - \( m = 3.344 \times 10^{-27} \) kg (deuteron mass)
   - \( k_B = 1.381 \times 10^{-23} \) J/K
   - \( \zeta(3/2) \approx 2.612 \)
   
   \[
   T_c = \frac{2\pi \times (1.055 \times 10^{-34})^2}{3.344 \times 10^{-27} \times 1.381 \times 10^{-23}} \times \left(\frac{10^{28}}{2.612}\right)^{2/3} \approx 3.70 \text{ K}
   \]

   A solid interstitial lattice is **not** an ideal gas. This \( T_c \) is an **ideal-gas arithmetic comparator** only—it does not establish a measured deuteron condensate, nor does it license nuclear rates from density and temperature alone.

**Critical Assessment and Non-Equilibrium Extension:**

The ideal-gas comparator \( T_c \approx 3.70 \) K is far below LENR operating conditions (300-800 K), making equilibrium condensation under this free-gas formula impossible. Speculative non-equilibrium driven-dissipative mechanisms are sometimes invoked to raise phase-space density; the following multipliers are **illustrative model assumptions**, not measured condensate evidence:

1. **Effective Mass Renormalization (Polaron Dressing):** Deuterons strongly coupled to the phonon cloud form polaronic quasiparticles with effective mass \( m^* < m_D \). For strong electron-phonon coupling in PdD systems, mass reduction factors of 3-5x are sometimes postulated, raising the ideal comparator to ~11–19 K. *(Model assumption: the 3-5x factor is an order-of-magnitude estimate, not a measured value; it is treated as an uncertain input for the Monte Carlo / sensitivity analysis of Section 5.1 and is not independently cited. Do not presume a light deuteron effective mass without measured dispersion.)*

2. **Driven Dissipative Cooling (Phonon Standing Wave Mechanism):** Coherent phonon standing waves—whether acoustically driven or arising from lattice resonances—create a spatially periodic potential for interstitial deuterons. Through anharmonic coupling, deuteron kinetic energy is preferentially channeled into high-frequency optical phonon modes that rapidly dissipate into the bulk lattice. This mechanism is analogous to resolved sideband cooling in optomechanics and Sisyphus cooling in atomic physics. Estimated effective temperature reduction: factor of 3-5x, giving \( T_{\text{eff}} \sim 60\text{-}100 \) K. *(A driven system's distribution need not admit a thermodynamic temperature.)*

3. **Local Density Enhancement at Standing Wave Nodes:** Phonon radiation pressure concentrates deuterons at nodes or antinodes of the standing wave pattern, locally increasing number density by factors of 5-10x. Since \( T_c \propto n^{2/3} \), this raises the ideal comparator by factors of 2.9-4.6x.

**Combined Quantitative Estimate (illustrative arithmetic only):**

\[
T_c^{\text{eff}} \approx 3.70 \text{ K} \times 5 \text{ (mass)} \times 4.6 \text{ (density)} \approx 85 \text{ K}
\]

\[
T_{\text{deuteron}}^{\text{eff}} \approx 300 \text{ K} / 5 \text{ (cooling)} \approx 60 \text{ K}
\]

Under these speculative multipliers, \( T_{\text{deuteron}}^{\text{eff}} < T_c^{\text{eff}} \) is arithmetically possible; that inequality alone is **not** evidence of a real deuteron condensate or of LENR.

**Open Constraints:** (a) Phonon-phonon thermalization in metals occurs on ~ps timescales; the cooling mechanism must cycle faster than thermalization re-equilibrates. (b) The direct criterion is phase-space density \( n \lambda_{\text{dB}}^3 \geq \zeta(3/2) \) rather than temperature comparison alone. (c) Whether any resulting state would be true BEC (spontaneous symmetry breaking) or a coherently driven state (analogous to a laser) affects predicted nuclear enhancement and must be distinguished experimentally—none of the above establishes such a state.

---

### **2.7 Oppenheimer-Phillips Process**

**Definition:** A mechanism where a deuteron interacts with a nucleus at low energies, resulting in neutron capture and proton emission [16].

\[
d + {}^{A}_{Z}\text{X} \longrightarrow {}^{A+1}_{Z}\text{Y} + p.
\]

1. **Mechanism**

   * Neutron from the deuteron is absorbed, forming \( {}^{A+1}_{Z}\text{Y} \).  
   * The proton is repelled by Coulomb forces and emitted.  
2. **Rate Calculation**

\[
R_{\text{rate}} = n_d\,n_X\,\langle\sigma_{\text{OP}} v_d\rangle,
\]

where \( \sigma_{\text{OP}} \) is the Oppenheimer-Phillips (deuteron-stripping) cross-section, \( n_d \) and \( n_X \) are deuteron and target densities, and \( \langle\sigma_{\text{OP}} v_d\rangle \) is the reactivity formed with the deuteron velocity distribution (`entrance_channel=deuteron_stripping`, `incident_species=d`; **not** a free-neutron flux). Output basis: rate density [\(\mathrm{m^{-3}s^{-1}}\)] unless a thin-target deuteron-flux form is explicitly declared (§5.1.1).

---

### **2.8 Quantum Tunneling Enhancements**

**Standard Tunneling Probability**

\[
P_{\text{tunnel}} = \exp\left(-\frac{2}{\hbar}\int_{a}^{b}\sqrt{2m\bigl(V(x)-E\bigr)}\,dx\right).
\]

**LENR Conditions**

* **Reduced Barrier Height:** Electric fields, Rydberg states, and Casimir effects lower \( V(x) \).  
* **Enhanced Particle Energy:** Localized heating and lattice phonon interactions can further increase effective particle energies.

**Overall Enhancement**  
 The reported \(10^{3}\)–\(10^{5}\) range is a **bounded phenomenological sensitivity band** implemented in the current LENR_SIM software as deliberate **scenario policy** (governance floor/cap), **not** a first-principles prediction of a coupled electron–lattice–nuclear Hamiltonian, **not** a measured confidence interval, and **not** a physics upper bound (Review 02 R2-08). Factorization into electron screening (\( f_{\text{screening}} \sim 10^{1-2} \)), interface electric fields (\( f_{\text{field}} \sim 10^{0.5-1} \)), lattice coherence (\( f_{\text{coherence}} \sim 10^{1-2} \)), and phonon coupling (\( f_{\text{phonon}} \sim 10^{0-0.5} \)) is a bookkeeping device. The unconstrained endpoint products of those component ranges are \(\sim 10^{2.5}\)–\(10^{5.5}\) (\(\approx 316\)–\(3.16\times 10^{5}\)), which is **not** identical to the adopted \(10^{3}\)–\(10^{5}\) band — the latter is a chosen scenario floor/cap, not a mathematical consequence of the factor ranges.[^comp-eq] Field, screening, lattice order, and phonon occupation may share underlying material-state latents; a silent four-factor product would double-count those causes. Companion software therefore builds a **rate-factor DAG** (controlled inputs → measured material state → model-specific interaction → named reaction kernel → shared observation operators) and composes with shared-latent grouped-max before the policy cap (`rate_factor_dag`; F12). Monte Carlo / Sobol runs explore the policy band and may report the fraction of draws below floor / above cap; cap-hit samples are scenario bookkeeping, not independent evidence of a real maximum.

[^comp-eq]: Software composition is **not** an unconstrained four-factor product. Claim-bearing totals use the rate-factor DAG (shared-latent max-within-group) then a \(10^{5}\) governance cap (`EQ-COMP-01`, `EQ-COMP-02`, `EQ-TUN-BAND-01`); the theory pipeline likewise uses grouped-max. Multiplying a pipeline total by the bubble-lattice peak (or the legacy geometric-mean path) is an illegal product (`EQ-COMP-03`). See `LENR_SIM_APP_v2/docs/v0.3.6-beta/THEORY_COMPOSITION_CONTRACT.md` and `backend/app/physics_engine/rate_factor_dag.py`.

#### **2.8.1 Phonon-Nuclear Coupling Strength**

A critical mechanism for LENR is the coupling between lattice phonons and nuclear degrees of freedom. This coupling enables energy transfer from the lattice to nuclear systems, potentially facilitating reactions that would otherwise be energetically forbidden.

**Coupling Constant Definition:**

An illustrative *lattice displacement coupling* (not a validated nuclear transition matrix element unless a nuclear operator and initial/final nuclear states are specified) can be written:

\[
g_{\text{ph-nuc}} = \underbrace{\frac{\partial V_{\text{eff}}}{\partial u}}_{\text{energy/length}} \cdot \underbrace{\sqrt{\frac{\hbar}{2M\omega_{\text{ph}}}}}_{u_{\mathrm{zpf}}\;[\text{length}]}
\]

Consequently \( g_{\text{ph-nuc}} \) has units of **energy**. Distinguish `angular_frequency_rad_s` (\( \omega \)) from `frequency_hz` (\( f=\omega/2\pi \)): phonon energy is \( \hbar\omega = h f \).

where:
- \( V_{\text{eff}} \) is an effective interatomic / lattice potential (not automatically the off-diagonal nuclear matrix element)
- \( u \) is the lattice displacement
- \( M \) is the nuclear mass
- \( \omega_{\text{ph}} \) is the characteristic phonon **angular** frequency [\(\mathrm{rad/s}\)]

**Calculation for Deuterons in Palladium:**

For deuterons in Pd lattice (stated inputs):
- \( M = 3.344 \times 10^{-27} \) kg (deuteron mass)
- \( \omega_{\text{ph}} \approx 10^{13} \) rad/s (`angular_frequency_rad_s`; optical phonon scale in Pd-D)
- \( \partial V / \partial u \approx 1 \)–\( 10 \) eV/Å (`potential_gradient_eV_per_A`; model assumption from lattice strain)

Zero-point amplitude and phonon energy at these inputs (MATH-R2-01):

\[
u_{\mathrm{zpf}} = \sqrt{\frac{\hbar}{2M\omega_{\text{ph}}}} \approx 0.397\,\text{Å}, \qquad
\hbar\omega_{\text{ph}} \approx 6.582\,\text{meV}.
\]

Illustrative coupling **energy** (`coupling_energy_eV`):

\[
g_{\text{ph-nuc}} \approx (1\text{–}10\,\text{eV/Å})\times u_{\mathrm{zpf}} \approx 0.397\text{–}3.97\,\text{eV}
\]

(not \( 0.1 \)–\( 1 \) eV/Å — that range quoted the wrong dimension for \( g \)). A separate accounting example that uses \( \hbar\omega\sim 50 \) meV implies a **different** frequency (\( N\sim 2\times 10^7 \) for a 1 MeV gap); at the stated \( \omega=10^{13}\,\mathrm{rad/s} \), \( N=\Delta E/\hbar\omega\approx 1.52\times 10^{8} \) for \( \Delta E=1 \) MeV. Quanta counts are energy identities only — not transition probabilities or proof of feasibility. Companion Hagelstein module accounting that uses \( h f \) (ordinary frequency) must not be silently mixed with \( \hbar f \).

**Energy Transfer Mechanism:**

A Golden Rule schematic (conditional / perturbative; requires a density of final states **per energy**, absorption/emission occupation factors, and specified nuclear states) is:

\[
\Gamma_{\text{transfer}} = \frac{2\pi}{\hbar} |g_{\text{ph-nuc}}|^2 \rho_E\, n_{\text{ph}}(\omega)
\]

If a density per angular frequency is supplied, transform \( \rho_E = \rho_\omega/\hbar \). A generic phonon DOS is not automatically a nuclear final-state DOS.

**Multi-Phonon Processes:**

For reactions requiring energy \( \Delta E \sim 1 \) MeV, coherent multi-phonon processes are sometimes sketched as:

\[
\left(\frac{g_{\text{ph-nuc}}}{\hbar \omega_{\text{ph}}}\right)^{N} \quad \text{where } N = \frac{\Delta E}{\hbar \omega_{\text{ph}}}
\]

This schematic multiphonon power law has **no established normalization** and is **not** a licensed probability formula across regimes (do not clip into \([0,1]\) and call it physical). A coupling/energy ratio greater than one would also violate a naive probability interpretation. Label it perturbative and conditional pending a licensed derivation.

For the separate \( 50\,\mathrm{meV} \) accounting example, \( N \sim 2 \times 10^7 \). At the stated \( \omega=10^{13}\,\mathrm{rad/s} \) (\( \hbar\omega\approx 6.582\,\mathrm{meV} \)), \( N\sim 1.52\times 10^{8} \). Either case highlights why independent multi-phonon bookkeeping fails without coherence (Section 2.5.1).

**Critical Assessment:** Independent coupling scales as \( (g_{\text{ph-nuc}}/\hbar\omega_{\text{ph}})^N \). For any coupling ratio less than unity and \( N\sim 10^{7} \)–\( 10^{8} \), the schematic factor is indistinguishable from zero (e.g., \( 0.99^{2 \times 10^7} \sim 10^{-87,000} \)). This effectively rules out the naive multi-phonon pathway for bridging the MeV energy gap.

However, several alternative mechanisms may circumvent this limitation:
1. **Stimulated phonon cascades:** Analogous to stimulated emission in lasers, where each phonon absorption event increases the probability of the next, creating a cooperative avalanche rather than independent events.
2. **Coherent energy transfer via off-shell intermediates:** Hagelstein's model proposes that energy transfer between lattice and nuclear degrees of freedom proceeds through virtual (off-shell) intermediate states, analogous to Raman scattering, where the full \( \Delta E \) need not be assembled simultaneously.
3. **Phonon-polariton condensation:** If the phonon system achieves a coherent state (analogous to a phonon laser or Bose-Einstein condensate of phonon-polaritons), the energy transfer becomes a collective quantum process with fundamentally different statistics than independent phonon coupling.

The resolution of the MeV energy gap through lattice-nuclear coupling remains the central open theoretical challenge in LENR. See Section 6.1 for further discussion.

**Implications:**

1. The coupling strength determines the rate of energy exchange between lattice and nuclear degrees of freedom
2. High phonon occupation numbers (achieved at elevated temperatures or through external driving) enhance energy transfer
3. Coherent phonon states can dramatically increase the effective coupling by enabling cooperative multi-phonon processes

---

## **3\. Computational Methods**

**Methods epistemic map (peer-review).** Four layers are kept distinct throughout this section and §5A: (i) **exploratory models** — labelled hypotheses (Hagelstein / TSC / Widom–Larsen / trapped-state / three-body) with stated would-close conditions; (ii) **conjectures / SPEC** — mechanism forms not yet licensed by governed data; (iii) **Lean theorems** — identities, non-closure, and BOUNDED / form- or class-DISPROVEN / proved-GAP results under *stated* caps or model classes (Lean 4 without mathlib; no `sorry`; two labelled bridge axioms); (iv) **DEF bookkeeping** — clamps, bands, detector-flag mirrors, expected-yield accounting that do not allocate MeV remainder, derive γ suppression, close a rate budget, supply the EC threshold, or account for integrated \(^4\mathrm{He}\). Simulation outputs remain claim-tiered sensitivity analyses, never empirical posteriors. Affirmative closure of any `EQ-OPEN-*` requires governed lab evidence.

> **Implementation note (public beta, v0.3.7-beta):** Locked live claim tiers —
> **Beta:** WKB/Gamow tunneling (`ENG-WKB-01`); **Approximate:** Rayleigh–Plesset /
> Keller–Miksis bubble dynamics with KM auto-select when peak Mach \(\ge 0.3\)
> (`ENG-RP-KM-01`). The live VPS runs the in-repo `physics_engine` pipeline via
> `/api/physics/*` and `/api/unified/*`. Outputs carry provenance
> (`physics_engine` vs schematic fallback). **Aspirational (NOT live):** COMSOL-class
> FEM, self-consistent Poisson–Schrödinger, and coupled continuum solvers
> (`ENG-ASPIRATIONAL-FEM-01`) are research methods only — never public-beta numerics.
> Lean `PoissonSchrodinger` / IR `EQ-PS-*` encode residual, domain, and non-deployment
> honesty only; they do **not** prove LENR or close any `EQ-OPEN-*`.

**Equation classes (manuscript wording).** Three classes are kept distinct in this section:

1. **Implemented equations** — expressions evaluated by the companion LENR_SIM software on the public beta, including the WKB/Gamow tunneling reference (`ENG-WKB-01`) and Rayleigh–Plesset / Keller–Miksis ordinary-differential solvers (`ENG-RP-KM-01`). A software evaluation is not a laboratory measurement and does not close any `EQ-OPEN-*`.
2. **Sensitivity scenarios** — named exploratory envelopes, including screening prescriptions, the tunneling-enhancement policy band \(10^{3}\)–\(10^{5}\), collapse uncertainty percentiles, and speculative trapped-state rates. Scenario outputs are not predicted yields.
3. **Planned continuum solvers** — self-consistent Poisson–Schrödinger coupling, COMSOL-class finite-element analysis, and coupled continuum solvers (`ENG-ASPIRATIONAL-FEM-01`). These remain research targets. They are not live public-beta numerics.

### **3.1 Poisson–Schrödinger Coupled Dynamics**

**Honesty label:** Continuum FEM / self-consistent Poisson–Schrödinger below is an
**aspirational modeling roadmap** (`ENG-ASPIRATIONAL-FEM-01`). It is **not** executed
on the public beta, **not** a COMSOL production path in this release, and **not** a
discharge of any `EQ-OPEN-*`. Formalization locks parent continuum DEF `EQ-PS-01`,
discrete residual algebra, permittivity domain, explicit tolerance axiom, and
non-deployment flags (`EQ-PS-POISSON-01`, `EQ-PS-SCHROD-01`, `EQ-PS-COUPLE-01`,
`EQ-PS-DOM-01`, `EQ-PS-TOL-01`, `EQ-PS-NONDEPLOY-01`).

1. **Poisson's Equation** (parent continuum DEF `EQ-PS-01`):
\[
\nabla^{2}\phi = -\frac{\rho}{\epsilon_0}
\quad\text{or more generally}\quad
\nabla\cdot\bigl(\varepsilon\nabla\phi\bigr)=-\rho,
\]
where \( \phi \) is the electric potential, \( \rho \) is the charge density, and
\(\varepsilon\) is a (possibly spatially varying) permittivity.
Domain: permittivity must be positive wherever the formula is claimed (`EQ-PS-DOM-01`).

2. **Schrödinger's Equation:**
\[
-\frac{\hbar^{2}}{2m}\nabla^{2}\psi + V(\mathbf{r})\psi = E\psi,
\]
which governs the quantum state \( \psi \) under potential \( V(\mathbf{r}) \).
Here \( E \) is the energy eigenvalue (`E_eigen`), not the electric field (`E_field`).

3. **Self-consistent coupling (roadmap):** iterate Poisson \(\to\) update
   \(V\leftarrow V_{\mathrm{ext}}-e\phi\) \(\to\) Schrödinger \(\to\) update \(\rho\) from
   \(|\psi|^{2}\) until residual \(r=\max(r_{\mathrm{P}},r_{\mathrm{S}})\) vanishes in the
   discrete bookkeeping sense (`EQ-PS-COUPLE-01`), or \(r\le\tau\) under an **explicit**
   tolerance axiom (`EQ-PS-TOL-01` — never silently promoted to exact \(r=0\)).
   Continuum existence / FEM convergence are **not** theorems of this pilot.

4. **Simulation Details (research targets, not VPS execution)**

   * **Software target:** COMSOL Multiphysics and custom Python scripts (NumPy, SciPy) for finite-element and finite-difference methods — aspirational.  
   * **Grid Size:** \( \sim 0.1\,\text{nm} \).  
   * **Time Steps:** \( \sim 1\,\text{fs} \) (time-dependent extensions).  
   * **Illustrative expectations:** Electric fields in interfacial regions can exceed \( 10^{8}\,\text{V/m} \); wavefunction solutions can show elevated electron density near protons. Any link to neutron-formation pathways remains claim-tiered and speculative — **not** nuclear-rate proof.

---

### **3.2 Bubble Collapse Dynamics**

**Honesty label:** Cavitation–collapse in this framework is **modelled enhancement / contested hydro**. Rayleigh–Plesset / Keller–Miksis trajectories, surface-proximity factors, and collapse UQ percentiles are companion-software sensitivity explorations under claim-tier governance. They are **not** laboratory proof of nuclear rates, **not** a discharge of any `EQ-OPEN-*`, and **not** a physical-necessity theorem. Lean `LenrFormal.CollapseBounds` encodes only clamp / bound / UQ / RP-domain / hard-core CR-cap bookkeeping (`EQ-BBL-LIM-01`, `EQ-BBL-BOUND-01`, `EQ-BBL-UQ-01`, `EQ-BBL-RP-DOM-01`, `EQ-BBL-CR-CAP-01`)—including the pointwise clamp \(\min(\mathrm{raw},\mathrm{bound})\)—not cavitation-dynamics theorems that prove LENR. `EQ-BBL-NR-01` proves `hydro_enhancement_does_not_entail_nuclear_rate`: a rate scenario containing a hydro/collapse enhancement or scenario prior is definitionally **not** a nuclear-rate proof. WH-ENP-01 / OpenObligations prove **non-closure** implications under stated deficits—not affirmative LENR (`docs/FORMALIZATION/FORMAL_PROOF_STATUS.md`).

**Context:** During electrolysis, microbubbles can form and then collapse, concentrating energy [26]. Pyyhtiä et al. (2026) (`pyyhtia2026`) provide OA experimental support that HER-driven nanobubble cavitation damages CR-39 and confounds SPAWAR-class pit=nuclear detector interpretations (pits without Pd and/or D₂O under suitable geometry; HIFU control; shallow polymer pits vs deep α tracks)—**not** LENR-rate proof; `EQ-OPEN-RAD-01` stays OPEN. Ledger IDs: `ENG-BUBBLE-FUSION-01`, `ENG-RP-KM-01` (claim tier **approximate**; do not treat collapse numerics as nuclear-rate proof). Collapse UQ in the companion engine (`collapse_uq.py`, Sobol) reports modelled percentiles; campaign grids that stress cavitation/collapse cells remain model output only (see §3.8).

1. **Modified Rayleigh–Plesset Equation** (incompressible / low-Mach baseline):
\[
R\,\ddot{R} + \frac{3}{2}\dot{R}^{2} = \frac{1}{\rho}\left(P_{\text{bubble}} - P_{\infty} - \frac{2\sigma_{\text{surf}}}{R} - \frac{4\mu\,\dot{R}}{R} + \frac{\epsilon_0 E^{2}}{2}\right),
\]
where \( R \) is bubble radius, \( \rho \) fluid density, \( \sigma_{\text{surf}} \) surface tension, \( \mu \) viscosity, and \( E \) external electric field.

    *Note:* The electric pressure term \( \epsilon_0 E^2 / 2 \approx 4.4 \times 10^4 \) Pa at \( E = 10^8 \) V/m is negligible compared to collapse pressures of ~GPa. This term primarily influences bubble initiation and early-stage dynamics rather than peak collapse conditions. Rayleigh–Plesset is **domain-limited** when peak Mach numbers are not \(\ll 1\).

    **Ideal Rayleigh collapse time** (empty cavity, incompressible liquid; Rayleigh 1917 comparator, not a nuclear-rate proof):
\[
t_R = 0.915\, R_0 \sqrt{\rho / \Delta P},
\]
where \( R_0 \) is the initial cavity radius, \( \rho \) is the liquid density, and \( \Delta P = P_{\infty} - P_{\text{cavity}} \) is the pressure difference that drives collapse: far-field liquid pressure minus cavity-interior pressure under the ideal Rayleigh assumptions. Companion Rayleigh–Plesset / Keller–Miksis trajectories remain the implemented bubble solvers; this ideal expression is a reference comparator only.

2. **Keller–Miksis compressibility correction (companion software, v0.3.7-beta):** When liquid compressibility / acoustic radiation matters, the Unified and Bubble Fusion paths may use `dynamics_mode=auto` and select Keller–Miksis when peak Mach \(\ge 0.3\). Explicit overrides (`legacy` / `rayleigh_plesset` / `keller_miksis`) remain available. Making KM the unconditional default, real-gas EOS, and FEM remain deferred (`DEFERRED_MULTIPHYSICS_FIDELITY.md`). LaTeX stub: `docs/v0.3.7-beta/latex/eng_rp_km_01.tex`. Review 03 matched-input RP vs KM comparison (#610) runs both solvers on identical inputs; pressure is reported as separate fields (static absolute, acoustic amplitude, internal gas, vapor) that are never summed, and phase stays `unknown` unless static pressure and temperature scope are declared (#608). **Open finding, not fixed:** the production minimum radius can miss a sharp collapse on a coarse output grid. ENG-RP-KM-01 stays **Approximate**.

3. **Provenance honesty:** UI and export envelopes must distinguish `provenance=physics_engine` ODE trajectories from schematic / local fallbacks. Schematic output must never be presented as validated engine numerics. Review 06/07 display honesty (#638–#647) keeps retained-grid endpoints and extrema, one shared stored-sample clock for scene / inspector / chart / export, frozen completed runs under a run ID, preview/fallback output labelled and kept out of scientific exports, and “simulated, not laboratory” badges. Companion-software output stays model output, never an observation, and never closes `EQ-OPEN-*`.

4. **Simulation Outcomes:**

   * **Temperature Peaks:** Localized temperatures can exceed 10⁵ K in extreme regimes. *Note:* Peak temperatures depend strongly on the collapse regime. Single-bubble sonoluminescence in water typically achieves ~10⁴ K, while the 10⁵ K figure applies to extreme multi-bubble collapse or laser-driven cavitation conditions. The relevant regime for LENR electrolysis systems should be specified when applying these estimates.  
   * **Pressure Increases:** Collapsing bubbles can produce pressures of multiple GPa. These collapse conditions may alter interfacial transport and material microstructure, but do not by themselves establish an appreciable nuclear reaction rate.

---

### **3.3 Heterogeneous Nucleation at Surfaces**

Bubble formation in LENR systems occurs predominantly at lattice surfaces (heterogeneous nucleation), where cavities, defects, and wettability reduce the energy barrier compared to homogeneous nucleation in the bulk.

1. **Contact angle factor:** For a surface with contact angle θ, the heterogeneous nucleation barrier is reduced by f(θ) = (2 + cos θ)(1 − cos θ)²/4. For θ = 90°, f = 0.5; for complete wetting θ → 0°, f → 0.
2. **Critical radius (Young–Laplace):** r* = 2γ/ΔP, where γ is liquid–vapor surface tension and ΔP is the pressure difference between vapor and liquid. At surfaces, geometry and contact angle modify the effective critical radius.
3. **Gibbs free energy barrier:** ΔG*_het = ΔG*_hom × f(θ), with ΔG*_hom = (16π γ³)/(3 ΔP²). Lower f(θ) at hydrophobic or cavity sites promotes nucleation.
4. **Waiting time and active site probability:** Nucleation rate depends on exp(−ΔG*/(kT)); statistical waiting times and site activation probabilities follow from classical nucleation theory and supersaturation.

---

### **3.4 Bubble–Surface Coupling**

The physical coupling between a cavitation bubble and the lattice surface determines equilibrium standoff, attachment/detachment, and asymmetric collapse.

1. **Equilibrium distance:** Balance of Casimir (vacuum energy), van der Waals, and thermal forces sets the equilibrium separation between bubble and surface; standoff ratio γ = h/R (gap/radius) affects collapse symmetry.
2. **Van der Waals (sphere–plate):** Derjaguin approximation gives the force between a bubble and a flat surface; Hamaker constants for water–metal systems determine attraction at nanoscale gaps.
3. **Detachment radius:** Fritz-style relations describe bubble departure size when buoyancy and dynamic forces overcome attachment (surface tension, contact line).
4. **Microjet formation:** Asymmetric collapse near a rigid boundary produces a high-speed jet toward the surface; jet velocity and impact pressure scale with standoff and drive localized energy deposition. Any link from microjets to nuclear rates remains **modelled enhancement / contested hydro**, not an empirical LENR claim.
5. **Surface proximity enhancement:** For γ < 2, collapse pressure and temperature are amplified relative to spherical collapse in the hydro models; integrated software may apply surface-proximity factors inside claim-tiered rate **scenarios**. Those factors do not close `EQ-OPEN-RATE-01` or raise empirical claim tiers.

---

### **3.5 Thermal and Diffusion Boundary Layers**

Thin layers adjacent to the lattice control where nucleation is favored and how heat and mass are transported.

1. **Thermal boundary layer:** Thickness δ_th from Nusselt-number correlations (e.g., Nu ∝ Re^a Pr^b); determines the superheat profile and the region where liquid is hot enough to nucleate bubbles.
2. **Diffusion boundary layer:** Thickness δ_D scales with Lewis number (Le = α/D); concentration gradients of dissolved gas (e.g., D₂) set supersaturation and nucleation driving force.
3. **Nucleation zone thickness:** The overlap of superheated/supersaturated regions defines where heterogeneous nucleation is most likely; material properties (Pd, Ni, D₂O) and flow conditions set typical scales (µm to tens of µm).
4. **Temperature and concentration profiles:** Erf-based or similar profiles describe T(y) and C(y) from surface to bulk; used in integrated surface-reaction and nucleation models.

---

### **3.6 Acoustic and Ultrasonic Forcing**

External or flow-driven acoustic fields alter bubble dynamics and nucleation in electrolytic and sonochemical LENR configurations.

1. **Minnaert frequency:** Natural bubble resonance f₀ ∝ (1/R)√(3κP/ρ); driving near f₀ amplifies radial oscillations and can promote rectified diffusion and collapse severity.
2. **Primary Bjerknes force:** Acoustic radiation force on a bubble in a pressure gradient drives it toward pressure antinodes (or nodes, depending on compressibility), concentrating bubbles in specific regions.
3. **Secondary Bjerknes force:** Bubble–bubble interaction force (e.g., attraction for similar phase); affects clustering and coalescence.
4. **Acoustic streaming:** Rayleigh-type streaming near boundaries creates steady circulation; velocity scales with (p_a²/(ρc²))(L/δ_v), influencing boundary layer and nucleation zone.
5. **Standing wave positions:** Node/antinode locations set where pressure and velocity amplitudes are maximal; used to place electrodes or nucleation sites.
6. **Acoustic nucleation enhancement:** Pressure oscillations lower the effective nucleation barrier (e.g., reduction of ΔG* in exp(−ΔG*/(kT))), increasing nucleation rate.
7. **Rectified diffusion:** Asymmetric gas flux over the oscillation cycle causes net gas uptake by bubbles, leading to growth and eventual collapse; important for sustained cavitation.

---

### **3.7 Non-Equilibrium Thermodynamics**

LENR systems operate far from thermodynamic equilibrium, requiring a proper treatment of energy flow, entropy production, and dissipative structures. This section provides the thermodynamic foundation for understanding energy transport in active LENR systems.

#### **3.7.1 Energy Continuity Equation**

The fundamental energy balance in a LENR system is governed by the continuity equation:

\[
\frac{\partial \rho_E}{\partial t} + \nabla \cdot \mathbf{J}_E = \sigma_{\text{source}}
\]

where:
- \( \rho_E \) is the local energy density [J/m³]
- \( \mathbf{J}_E \) is the energy current density [W/m²]
- \( \sigma_{\text{source}} \) is the volumetric source term from nuclear reactions [W/m³]

For LENR systems, the source term includes:

\[
\sigma_{\text{source}} = R_{\text{nuc}} \cdot Q_{\text{reaction}} - \sigma_{\text{rad}} - \sigma_{\text{chem}}
\]

where \( R_{\text{nuc}} \) is the nuclear reaction rate, \( Q_{\text{reaction}} \) is the energy per reaction, \( \sigma_{\text{rad}} \) accounts for radiative losses, and \( \sigma_{\text{chem}} \) represents chemical energy contributions.

#### **3.7.2 Entropy Production**

The local entropy production rate in LENR systems is:

\[
\dot{s} = \frac{1}{T}\left[\mathbf{J}_E \cdot \nabla\left(\frac{1}{T}\right) + \sum_i \mathbf{J}_i \cdot \nabla\left(\frac{\mu_i}{T}\right) + \sigma_{\text{source}}\left(1 - \frac{T_0}{T}\right)\right]
\]

where:
- \( T \) is the local temperature
- \( \mathbf{J}_i \) are species fluxes
- \( \mu_i \) are chemical potentials
- \( T_0 \) is a reference temperature

The second law requires \( \dot{s} \geq 0 \), constraining the allowed energy flow patterns.

#### **3.7.3 Heat Transport Equations**

For practical LENR systems, heat transport follows:

\[
\rho c_p \frac{\partial T}{\partial t} = \nabla \cdot (\kappa \nabla T) + \sigma_{\text{source}}
\]

where:
- \( \rho \) is the material density
- \( c_p \) is the specific heat capacity
- \( \kappa \) is the thermal conductivity

**Boundary Conditions for Calorimetry:**

At the electrode-electrolyte interface:
\[
-\kappa \left.\frac{\partial T}{\partial n}\right|_{\text{interface}} = h(T_{\text{surface}} - T_{\text{bulk}}) + \epsilon \sigma_{\text{SB}}(T_{\text{surface}}^4 - T_{\text{ambient}}^4)
\]

where \( h \) is the convective heat transfer coefficient, \( \epsilon \) is emissivity, and \( \sigma_{\text{SB}} \) is the Stefan-Boltzmann constant.

#### **3.7.4 Connection to Experimental Measurements**

The excess power measured in calorimetry experiments is:

\[
P_{\text{excess}} = \int_V \sigma_{\text{source}} \, dV = P_{\text{out}} - P_{\text{in}} - P_{\text{chem}}
\]

Time-resolved measurements can be analyzed using:

\[
P_{\text{excess}}(t) = m c_p \frac{dT}{dt} + UA(T - T_{\text{ambient}}) - P_{\text{electrical}}
\]

where \( UA \) is the overall heat transfer coefficient-area product.

**Implications:**

1. Non-equilibrium thermodynamics provides the framework for interpreting calorimetric data
2. Entropy production constraints help identify physically plausible energy flow patterns
3. Transient analysis can distinguish between nuclear and chemical heat sources based on temporal signatures

---

### **3.8 Companion-software simulation evidence (v0.3.7-beta)**

Pinned, version-controlled model runs—not laboratory experiments—anchor the quantitative claims in this revision. Authoritative evidence lives under `LENR_SIM_APP_v2/datasets/reviewer_packs/` and the paper multi-format pack provenance file (`PROVENANCE.md`).

1. **Reviewer packs:** `smoke/` (CI smoke) and `q_campaign_demo/` (larger campaign: 150 experiments / 132 theory runs in the recorded manifest). Schema `lenr-reviewer-pack-v1`. Disclaimer on every pack: model output only; additional runs do **not** raise empirical claim tiers or close `EQ-OPEN-*`.
2. **Cavitation / collapse campaign pack:** `LENR_SIM_APP_v2/datasets/reviewer_packs/cavitation_collapse_campaign/` (Phase A; on `dev` via #299). Model-only bubble-lattice host×loading×drive×dynamics_mode cells with collapse UQ; complements engine modules (`collapse_uq.py`, RP/KM paths). Contested Taleyarkhan sonofusion literature is an anchor, not laboratory proof. Pyyhtiä et al. 2026 (`pyyhtia2026`) sits alongside as an electrolytic CR-39 cavitation / detector-confounder peer—not a nuclear-rate proof.
3. **Detector / weak screen campaign pack:** `LENR_SIM_APP_v2/datasets/reviewer_packs/detector_weak_screen/` (WS7; on `dev` via #331). Model-only cells for detector/weak/screening inventory; dual `score`/`final_score` honesty preserved; does **not** close `EQ-OPEN-*` or set `lenr_proved`.
4. **Campaign + UQ / avenue ranking:** Rate and collapse UQ feed decision-support avenue ranking at `LENR_SIM_APP_v2/docs/v0.3.9-beta/AVENUE_RANKING.md` (Phase B; on `dev` via #301). Ranking prioritizes which lab avenues look informative next; it does **not** set `lenr_proved` or close OPEN ids. Companion Lean `Decision` / IR `EQ-UQ-BF-01` ExpHom identities are **algebraic honesty floors only**—not empirical Bayes factors or laboratory posteriors.
5. **Theory weight surfaces:** `LENR_SIM_APP_v2/docs/v0.3.9-beta/THEORY_WEIGHT_SURFACES.md` (WS7; on `dev` via #331) inventories `CLAIM_TIER_MULTIPLIER`, oracle priors, and avenue blends as **Approximate / Aspirational** governance weights—not measured lab posteriors.
6. **Campaign invariants:** `formalization/predictions/campaign_invariants.json` and pack-embedded invariants enforce `open_questions.lenr_proved = false`, the five OPEN IDs, two-body \(\log_{10}N_{\mathrm{events}}\approx-40\), and `contract_version = v0.3.7-beta-science-gate-1`.
7. **Export envelope:** `/api/unified/export` uses `lenr-run-export-v1` with claim-tier / provenance fields required by the data contract.
8. **Paper benchmarks:** `backend/tests/test_paper_benchmarks/` locks selected theory numeric/regime targets in CI.
9. **Lean clamp / non-closure / bounds (not closure):** `CollapseBounds` (`EQ-BBL-LIM/BOUND/UQ/RP-DOM/CR-CAP-01`, `EQ-BBL-NR-01` hydro≠nuclear), `MeVRemainderCaps` (`EQ-WH-MEV-CAP-01`; BOUNDED Q1), `RadiationBounds` (`EQ-WH-FC-02` class-DISPROVEN; `EQ-RAD-DET-01` DEF only), `RateBudget` (`EQ-RATE-2B-NC-01`, `EQ-RATE-CAP-NC-01/02`, `EQ-RATE-CAP-GAP-01`), `WeakInteraction` (`EQ-EC-*`, `EQ-OPEN-EC-BOUND-01`; ≠ EC closure), `OpenQuestionBounds` / `YieldAccounting` (`EQ-OPEN-YIELD-NC-01`; instantaneous ≠ integrated), `Overlap` (`EQ-OVERLAP-01/02`; ensemble ≠ rate), `PoissonSchrodinger` (`EQ-PS-01`/`EQ-PS-TOL-01`; aspirational FEM), and WH / OpenObligations non-closure theorems constrain bookkeeping; they do **not** discharge `EQ-OPEN-*`. Draft closure/falsification criteria (still OPEN) live at `LENR_SIM_APP_v2/docs/v0.3.9-beta/EQ_OPEN_CLOSURE_RUNWAY.md` (Phase F; on `dev` via #297).
10. **Neutron-detector honesty (RAD/RATE):** Companion `neutron_rate_bound` carries honesty class `detector_ul_not_proof`. Cd-ratio / moderator-null / soft-X∧¬hard-γ PREDs (PRED-08/09/10) and contested Parkhomov curated rows are falsifiers / literature anchors—they do **not** close `EQ-OPEN-RAD-01` or `EQ-OPEN-RATE-01`, and ν/anti-ν detector-gas SPEC rows do not discharge `EQ-OPEN-EC-01`.
11. **Non-claims:** Larger \(N\) in a campaign does not convert speculative mechanism labels into empirical validation. Maturity axes (`model_fidelity`, `empirical_support`, `claim_tier`) remain independent (`PHYSICS_MATURITY_LEDGER.md`).
12. **Santilli ICNF stub (`santilli_icnf`):** Companion software registers a phenomenological Intermediate Controlled Nuclear Fusion stub keyed to `[kadeisvili2013]` / related-only `[santilli2007]`. Claim tier remains **`speculative_exploratory`**. Lean `TheoryStubHonesty` / `EQ-THEORY-STUB-NC-01` bind stub presence ⇏ EQ-OPEN discharge. The bibliography keys do **not** raise empirical claim tiers or prove LENR.
13. **Review 03 companion-software honesty (already landed on tip-`dev`; no claim-tier raise).** One rate evaluator serves the point rate and its uncertainty, with model IDs (#617). Reaction identity is explicit (#613). Host-site, electron and interstitial densities are stored separately; for Pd the previous \(n_e/Z\) helper was about \(46\times\) too low (#614). The two-body reference uses a Maxwellian \(\langle\sigma v\rangle\) in log space; a single-energy \(kT\) proxy remains a named separate model (#618). Rate uncertainty reports valid/excluded counts and “unavailable” rather than a false zero interval (#619). The ULM mass threshold is \((m_n-m_p)/m_e=2.531\), not \(3.531\) (#615); `EQ-OPEN-EC-01` stays OPEN. Screening keeps the uncapped physical value, the chart ceiling and the scenario constraint separate; \(U_e/E\) is an expansion parameter, not an error bound (#616). The \(-40\) two-body comparator is labelled **Paper benchmark** and kept separate from an active expected-event count (#621). Takahashi TSC paper-reproduction tools stay `paper_model_estimate` / `not_a_measurement` and out of scoring (#624–#626). Holdout split currently reports `insufficient_holdout_data` (0 computable residuals) (#609). None of these items closes `EQ-OPEN-*` or sets `lenr_proved`.

### **3.9 Heating-mode taxonomy, liquid-phase Phase B helpers, and viz fidelity (software honesty)**

**Claim tier:** engineering / software-status documentation — **not** empirical LENR validation, **not** host-melt proof.

Companion LENR_SIM distinguishes three **engineering heat-input modes** that must not collapse into one generic “joule” knob:

1. **Electrolytic —** \(P_{\mathrm{joule}}\): \(I^{2}R\) along the electrode / electrolyte current path.  
2. **Gaseous —** \(P_{\mathrm{resistive}}\): separate ohmic heater / filament / hot-wire.  
3. **Laser —** \(P_{\mathrm{photonic}}\): absorbed laser power (absorptance \(\times\) incident power).

**Excess heat ≠ melt switch.** Pipeline / unified `excess_heat_watts` (and related modelled heat outputs) are **observables or model outputs**, not a free host-phase gate. Local solid→liquid response must couple mode-specific \(P_{\mathrm{in}}\) to temperature and enthalpy fraction \(f_L\) under cited \(T_m\) — never “turn melt on because excess heat is nonzero.”

**Host metallic melt / liquid-phase (Phase B ADR accepted; Pd + Ni TheoryModules registered).** Literature melting points Pd \(T_m = 1828\,\mathrm{K}\) and Ni \(T_m = 1728\,\mathrm{K}\) (RSC/CRC-class cites in the liquid-phase research packs) plus latent-heat / enthalpy liquid fraction \(f_L\) remain **speculative_exploratory**. The Phase B ADR (`ADR_LIQUID_PHASE_PD_NI`) locks two hard-split TheoryModules (`liquid_phase_pd` / `liquid_phase_ni`, never blended), three heating source terms, EM + thermionic with GAP refuse (no invent liquid \(W_f\) / H/D \(Z^*\)), and `MAX_ENHANCEMENT_FACTOR` caps. Live `MaterialProperties` schemas do **not** yet gate on \(T_m\); modules are materials helpers (0 W, no nuclear rate). Lean `LiquidPhaseHonesty` (`EQ-LIQUID-PHASE-PD-NC-01`, `EQ-LIQUID-PHASE-NI-NC-01`, `EQ-LIQUID-ZSTAR-NC-01`) binds helper presence ⇏ EQ-OPEN discharge and solid \(Z^*\) model assumptions ⇏ wattage. UI may show heating-mode **gap chips** until engine exports finite host-keyed channels. Never closes EQ-OPEN-* or flips `lenr_proved`.

**4D / spacetime viz fidelity.** The Unified Bubble Lattice Visualization is a **player of engine samples in time** (scrubbable dual clock; channel bindings with claim-tier / fidelity chips). Quantitative channels must carry provenance (`solver` / `interpolated` / `schematic`). VIZ-12…16 liquid overlays (host-keyed local \(f_L\) film, schematic catalyst points, distinct \(P_{\mathrm{joule}}\) / \(P_{\mathrm{resistive}}\) / \(P_{\mathrm{photonic}}\) markers, thermionic/EM flux arrows bound to `liquid_phase_pd` / `liquid_phase_ni` chips) ship as **schematic speculative overlays**—GAP refuse inventing \(f_L\) or power from \(T\) or excess heat; never blended Pd/Ni; never nuclear proof. Cosmetic MHD, illustrative solute clouds, and cavitation-damage glyphs likewise must not be read as nuclear proof. Bare HUD numbers without claim-tier chips are refused by product honesty rules. Review 07 freezes a completed run under a run ID so later control edits cannot relabel its CSV, saved result, or share payload; Illustration vs Inspect separates decorative 3-D scales from fixed-scale readouts on the shared physical clock. Preview and fallback frames stay labelled as previews. None of this display honesty is a laboratory measurement or an `EQ-OPEN-*` discharge.

**RH / theta-lift (aspirational only).** Number-theoretic / automorphic metaphors (Riemann Hypothesis / theta-lift language) are **out of product discovery scoring** for this train. If used in appendices or research notes, they remain aspirational mathematical formalism — never MoE / σ_Q sources, never EQ-OPEN discharge paths, never `lenr_proved` flips.

---

## **4\. Experimental Context and Reported Correlations**

### **4.1 Electrolytic Reactors**

1. **Setup:**

   * Palladium electrodes (\(>99.99\%\) purity).  
   * Heavy water (\(\text{D}_2\text{O}\)) electrolytes with lithium salts.  
   * Current densities between \(0.1\text{–}1\,\text{A/cm}^2\).  
2. **Measurements:**

   * **Calorimetry:** Input power (voltage \(\times\) current) vs. output power via isoperibolic or flow calorimeters.  
   * **Mass Spectrometry:** Detection of helium-4, tritium, or other isotopes in off-gas.  
   * **Neutron Counters:** Helium-3 or \(\text{BF}_3\) detectors above background sensitivity. Detector upper limits in the companion software are honesty-classed `detector_ul_not_proof`; Cd-ratio / moderator-null / soft-X∧¬hard-γ PREDs (PRED-08/09/10) are branching falsifiers, not closures of `EQ-OPEN-RAD-01` / `EQ-OPEN-RATE-01`.  
3. **Reported outcomes (disputed; claim-tier: empirical correlation):**

   * Excess heat relative to electrical input has been reported in some electrolytic campaigns (often cited near tens of percent); replication and calorimetry systematics remain contested.  
   * Helium-4 and tritium signals have been reported in a subset of studies; collection efficiency and blank controls vary.  
   * Low-level neutron signals are occasionally reported above background; they are not established as routine LENR signatures, and a Cd-wrapped count is **not** neutron proof.

---

### **4.2 Gaseous Reactors**

1. **Setup:**

   * Nickel powders with high surface area.  
   * Hydrogen gas at 1–10 atm.  
   * Operating temperatures of 300–800 K.  
2. **Measurements:**

   * **Calorimetry:** Monitoring of potential excess heat.  
   * **Spectroscopy:** Raman, infrared, or other techniques to detect Rydberg Matter or ultra-dense hydrogen states.  
   * **Elemental Analysis:** Post-run detection of transmutation products such as copper and zinc in nickel.  
3. **Reported outcomes (disputed; claim-tier: empirical correlation):**

   * **Anomalous Heat:** High-power excess claims (including kW-scale reports) exist in the literature but lack community consensus on calorimetry.  
   * **RM Detection:** Spectroscopic signatures have been interpreted as consistent with Rydberg Matter in some studies; alternative assignments exist.  
   * **Transmutations:** Post-run elemental shifts on nickel surfaces are reported in some campaigns; contamination and analytical artifacts must be excluded case-by-case.

---

## **5\. Results and Discussion**

### **5.1 Computational–Experimental Correlation**

* **Tunneling Enhancements:** Calculations show up to 10^3 to 10^5-fold increases in tunneling probability under combined RM, halo electron, and high-field environments.  
* **Neutron Formation:** Scenario neutron-rate bands in the companion software are claim-tiered sensitivity explorations under `detector_ul_not_proof` honesty; they may be *compared* to occasionally reported low-level neutron signals but do **not** validate those signals, close `EQ-OPEN-RAD-01` / `EQ-OPEN-RATE-01`, or establish routine LENR neutron production.

#### **5.1.1 Statistical Mechanics of Reaction Rates**

A rigorous treatment of LENR reaction rates requires proper statistical mechanics, accounting for thermal distributions, enhancement factors, and threshold conditions.

**Reaction Rate Formula:**

The nuclear reaction rate per unit volume for two reacting species is:

\[
R = \frac{n_1 n_2}{1+\delta_{12}} \langle \sigma v \rangle_{\text{thermal}} \times f_{\text{enhancement}} \times P_{\text{threshold}}
\]

where \( \delta_{12} = 1 \) for identical reacting species (e.g., D+D self-fusion, giving the
familiar \( \tfrac{1}{2}n^2 \) form used by `reaction_rate_engine.py::compute_two_body_rate`)
and \( \delta_{12} = 0 \) for distinct species. This is the *thermal self-fusion* rate and is
distinct from the Oppenheimer–Phillips **deuteron stripping** channel of §2.7. For a monoenergetic
flux convention under a uniform thin-target assumption the OP rate (s\(^{-1}\)) is
\( R_{\text{OP}} = \sigma_{\text{OP}}\Phi_d N_X \) with **deuteron** flux \( \Phi_d \)
(`entrance_channel=deuteron_stripping`, `incident_species=d`) — **not** free-neutron flux \( \Phi_n \).
A neutron-induced capture channel uses its own evaluated cross-section and source flux and must not
share an untyped \( \sigma_{\text{nuc}} \) or generic flux field with OP (Review 02 R2-02 / F14).
Rate **density** for a distribution of incident deuterons and targets remains
\( n_d n_X\langle\sigma_{\text{OP}} v_d\rangle \) in \(\mathrm{m^{-3}\,s^{-1}}\) (multiply by volume
**exactly once** when converting to a rate). The generic placeholder \( R_{\text{rate}} = n\sigma_{\text{nuc}}v \)
(§7) is a third regime; see the Glossary (§8) note on \( R \).

where:
- \( n_1, n_2 \) are the number densities of reacting species [m⁻³]
- \( \langle \sigma v \rangle_{\text{thermal}} \) is the thermally-averaged cross-section-velocity product [m³/s]
- \( f_{\text{enhancement}} \) is the cumulative enhancement factor from screening, coherence, etc.
- \( P_{\text{threshold}} \) is the probability of exceeding threshold conditions

**Thermal Averaging:**

The thermal average is computed over the Maxwell-Boltzmann distribution:

\[
\langle \sigma v \rangle = \sqrt{\frac{8}{\pi \mu (k_B T)^3}} \int_0^\infty \sigma(E) \, E \, e^{-E/k_B T} \, dE
\]

where \( \mu \) is the reduced mass and \( \sigma(E) \) is the energy-dependent cross-section. Companion software evaluates this Maxwellian average in log space for the two-body reference (`maxwellian_sigmav`); \(\sigma(kT)\bar v\) remains a named single-energy proxy and is not silently swapped for the Maxwellian rate (Review 03 P1-06). A finite log rate is not a detectable rate and does not close `EQ-OPEN-RATE-01`.

For tunneling-dominated reactions:

\[
\sigma(E) \propto \frac{S(E)}{E}\,\exp\left[-\sqrt{(E_G/E)}\right]
\]

where \( E_G = 2\mu c^2 (\pi \alpha Z_1 Z_2)^2 \) is the Gamow energy (in SI, \( E_G = 2\mu \left[\pi Z_1 Z_2 e^2/(4\pi\varepsilon_0 \hbar)\right]^2 \); for D+D, \( E_G \approx 986\ \text{keV} \)).

**Enhancement Factor Decomposition:**

A phenomenological bookkeeping product is sometimes written:

\[
f_{\text{enhancement}}^{\text{(naive)}} = f_{\text{screening}} \times f_{\text{field}} \times f_{\text{coherence}} \times f_{\text{phonon}}
\]

That naive product is **disclosure-only** when factors share material-state latents (R2-08 / F12). Claim-bearing composition follows the rate-factor DAG: max within a shared-cause group (electronic interface vs lattice collective), multiply across groups, then apply the scenario-policy cap \(10^{5}\) — without lifting small mechanism products to the sensitivity floor \(10^{3}\) (floor apply would invent enhancement). Each factor has associated uncertainties that propagate through the calculation.

**Error Propagation (covariance-aware):**

For strictly positive factors write \( z = (\ln n_1, \ln n_2, \ln K, \ln f, \ln P_{\text{threshold}}) \) with \( K=\langle\sigma v\rangle_{\text{thermal}} \). The first-order law is

\[
\mathrm{Var}(\ln R) \approx \mathbf{1}^{\mathsf{T}}\,\mathrm{Cov}(z)\,\mathbf{1}
\qquad\Rightarrow\qquad
\frac{\delta R}{R} \approx \sqrt{\mathrm{Var}(\ln R)}.
\]

When \( n_1=n_2=n \) share one density latent, the density coefficient is 2: a 10% common density uncertainty contributes **20%** first-order relative uncertainty, not the independent RSS \( \sqrt{2}\times 10\%\approx 14.14\% \). Distinct densities with correlation \( \rho \) include the cross term \( 2\rho\,s_1 s_2 \). The older independent formula

\[
\frac{\delta R}{R} = \sqrt{\left(\frac{\delta n_1}{n_1}\right)^2 + \left(\frac{\delta n_2}{n_2}\right)^2 + \left(\frac{\delta \langle \sigma v \rangle}{\langle \sigma v \rangle}\right)^2 + \left(\frac{\delta f}{f}\right)^2}
\]

is valid only for uncorrelated small errors with known, constant threshold probability. Log transformation is undefined for exact structural zeros — report those explicitly rather than inventing a finite \( \delta R/R \). Volume/exposure, model discrepancy and detector response must enter when reporting total counts or heat. Executable helpers: `uncertainty_likelihood` / `rate_uncertainty` (Review 02 R2-04 / F06). Review 03 P0-01 uses one evaluator for the point rate and its uncertainty; Review 03 P1-07 reports attempted / valid / excluded counts and returns “unavailable” instead of a false `[0, 0]` interval.

**Statistical Significance Criteria (exact sparse-count):**

The large-count score

\[
S_{\text{Gauss}} = \frac{n_{\text{observed}} - n_{\text{background}}}{\sqrt{n_{\text{background}}}}
\]

is an asymptotic approximation only. For sparse counts with **known** background, use the exact one-sided Poisson tail \( P(N\ge n_{\text{obs}}\mid\mathrm{Poisson}(b)) \) and (optionally) its Gaussian-equivalent \( \sigma \). Illustrative check (Review 02 MATH-R2-05): \( n=6 \), \( b=1 \) gives \( S_{\text{Gauss}}=5 \) but exact \( p\approx 5.94\times 10^{-4} \) (~3.24σ) — not a 5σ detection. For \( n=0 \), \( b=0 \), the one-sided 95% upper limit on expected signal is \( -\ln 0.05\approx 2.996 \) expected counts (not zero). One expected event yields \( P(N\ge 1)=1-e^{-1}\approx 0.632 \), not guaranteed detection. Structural zeros, censored (below-threshold) observations, measured zeros and not-measured states are distinct. A five-sigma threshold is neither universal nor proof of mechanism. For excess heat:

\[
S_{\text{heat}} = \frac{Q_{\text{excess}}}{\sigma_Q}
\]

where \( \sigma_Q \) includes both statistical and systematic uncertainties when both are known — never fabricate \( \sigma_Q \). Executable helpers: `poisson_sparse_count` (Review 02 F11).

**Monte Carlo Validation:**

Reaction rate predictions are validated using Monte Carlo sampling:
1. Sample input parameters from their uncertainty distributions
2. Propagate through the full calculation chain
3. Build probability distributions for output observables
4. Compare with experimental data using likelihood ratios

*Honesty on sample size (companion app, 2026-08-26):* default Sobol UQ remains
**512 samples, opt-in** (API cap 512). Campaign presets that a reviewer can
actually run are `literature_grid` (~16–32 designed cells), `all_claims`
(~6 unified + one run per registered theory), and optional `diverse` (~237).
That corpus is on the order of **hundreds of model-output rows**, not
\(10^4\)–\(10^6\). The larger Monte Carlo aspiration remains a sensitivity
method, not a completed campaign. See
`LENR_SIM_APP_v2/docs/v0.3.6-beta/RESEARCHER_REVIEW_PACK.md`. Extra runs do
not close §5A or prove LENR.

**Implications:**

1. Proper statistical treatment enables rigorous comparison between theory and experiment
2. Error propagation identifies which parameters dominate the uncertainty budget
3. Statistical significance criteria provide objective standards for experimental claims
4. Monte Carlo methods enable exploration of parameter space and identification of optimal conditions

### **5.2 Reported Nuclear-Product Correlations (contested)**

*Claim-tier note.* This subsection inventories **reported** isotopic / heat correlations from the contested LENR corpus. It does **not** validate nuclear product detection, close `EQ-OPEN-YIELD-01` / `EQ-OPEN-RAD-01`, or flip `lenr_proved`.

* **Isotopic Shifts:** Reports of helium-4, tritium, and heavier isotopes are sometimes *interpreted as* multi-step nuclear processes (e.g., Oppenheimer-Phillips); alternative chemical / contamination / detector-confounder explanations remain open, and Pyyhtiä 2026 (`pyyhtia2026`) strengthens the CR-39 cavitation confounder beside SPAWAR-class pit claims.  
* **Excess Heat Consistency:** Reported experimental outputs are consistent in magnitude with the hypothesized nuclear energy contributions once purely chemical avenues are discounted; this remains a disputed empirical correlation (claim tier: `empirical_lenr_correlation`), not an established result.

#### **5.2.1 Detailed Energy Accounting**

For D+D → ⁴He reactions, the total energy release must be properly accounted for:

\[
E_{\text{released}} = E_{\text{binding}}(^4\text{He}) - 2E_{\text{binding}}(D) = 23.8 \text{ MeV}
\]

This energy must be distributed among multiple channels:

1. **Lattice Phonons:** \( E_{\text{phonon}} = \sum_i \hbar \omega_i n_i \), where \( \omega_i \) are phonon frequencies and \( n_i \) are occupation numbers
2. **Electronic Excitations:** \( E_{\text{electronic}} = \sum_k E_k f_k \), where \( E_k \) are electronic energy levels and \( f_k \) are occupation probabilities
3. **Nuclear Recoil:** \( E_{\text{recoil}} = \frac{p^2}{2M} \), where \( p \) is the recoil momentum and \( M \) is the nuclear mass
4. **Radiation (if not suppressed):** \( E_\gamma = \hbar \omega_\gamma \), where \( \omega_\gamma \) is the photon frequency

Energy conservation requires:

\[
E_{\text{nuclear}} = E_{\text{phonon}} + E_{\text{electronic}} + E_{\text{recoil}} + E_\gamma
\]

For LENR, the suppression of high-energy gamma emission suggests:

\[
E_\gamma \ll E_{\text{nuclear}}
\]

implying that, *if* a lattice-phonon channel dominated, most energy would be channeled into lattice and electronic degrees of freedom. That **hypothesis** is offered as one claim-tiered scenario for reported excess heat without commensurate high-energy radiation; it does **not** establish that observed heat is nuclear, does **not** close `EQ-OPEN-RAD-01`, and is not a validated LENR signature.

#### **5.2.2 Energy-Product Yield Reconciliation**

A self-consistency check between excess heat and nuclear product yields is essential. For the *hypothesized heat–helium accounting channel* D+D → ⁴He + 23.8 MeV (not the dominant conventional free-space D+D branching; a direct two-to-one final state still requires a named energy/momentum sink before assigning heat fraction):

- Energy per reaction: \( Q = 23.8 \text{ MeV} = 3.81 \times 10^{-12} \text{ J} \)
- Reactions required for 1 W·hr: \( N = 3600 \text{ J} / 3.81 \times 10^{-12} \text{ J} = 9.4 \times 10^{14} \text{ reactions} \)
- Expected ⁴He yield: \( 9.4 \times 10^{14} \text{ atoms per W·hr} \)

**Comparison with experimental claims:**

Reported ⁴He yields in LENR experiments range from \( 10^{11} \)–\( 10^{13} \) atoms/W·hr (Miles 1993, McKubre 2006). This is a factor of 100–10,000 below the theoretical yield if all excess heat originated from D+D → ⁴He. Several explanations are possible:

1. **Detection efficiency:** ⁴He measurement via mass spectrometry has limited collection efficiency, particularly when helium diffuses into the lattice or escapes through the electrolyte.
2. **Multiple reaction channels:** Heat may also arise from channels with different products: D+D → T + p (Q = 4.03 MeV), D+D → ³He + n (Q = 3.27 MeV), or lattice-mediated transmutations that produce heat without helium.
3. **Incomplete energy release:** If some reaction energy goes into lattice defect creation or radiation that escapes calorimetric detection, the effective heat per ⁴He atom would be lower.

The Miles heat-helium correlation—\( (2.6 \pm 0.6) \times 10^{11} \) ⁴He atoms per second per watt of excess heat—is within a factor of ~2 of the 23.8 MeV/⁴He prediction (\( 2.63 \times 10^{11} \) atoms/s/W). If the underlying measurements are accepted, this correlation is *consistent with* a dominant D+D → ⁴He channel; it remains a contested empirical correlation (helium retention and measurement caveats apply) rather than a validated mechanism. The discrepancy in integrated yields (per W·hr) likely reflects time-varying reaction rates and measurement integration periods rather than a fundamental inconsistency.

**Tritium and neutron accounting:**

The 23.8 MeV heat–helium account above uses \( 2.63 \times 10^{11} \) events/s per watt. Branching ratios below are evaluated at a stated reference power of \( 1\,\mathrm{W} \), so the putative ⁴He rate in the denominator is \( 2.63 \times 10^{11}\,\mathrm{s}^{-1} \). On that same identity, PRED-04 is a \( 10^{-9} \) tritium branch, equal to \( 2.63 \times 10^{11} \times 10^{-9} = 263 \) atoms/s per watt (\( 263 \times 3600 = 9.47 \times 10^{5} \) atoms/hr), and PRED-03 is a \( 10^{-11} \) gamma branch, equal to \( 2.63 \times 10^{11} \times 10^{-11} = 2.63 \) γ/s per watt. Those derived rates are model arithmetic, not laboratory measurements, and they do not close `EQ-OPEN-RAD-01`.

- **Tritium:** Reported yields of \( 10^5 \)–\( 10^7 \) atoms/hr, *if taken at face value*, convert as \( 10^5/3600 \approx 27.8 \) atoms/s and \( 10^7/3600 \approx 2.78 \times 10^{3} \) atoms/s. At the \( 1\,\mathrm{W} \) reference,
\[
\frac{10^{5}/3600}{2.63 \times 10^{11}} \approx 1.06 \times 10^{-10},
\qquad
\frac{10^{7}/3600}{2.63 \times 10^{11}} \approx 1.06 \times 10^{-8}.
\]
The implied branch is therefore about \( 10^{-10} \)–\( 10^{-8} \) relative to a putative ⁴He channel. The reported range brackets the PRED-04 \( 10^{-9} \) rate of about \( 9.5 \times 10^{5} \) atoms/hr at \( 1\,\mathrm{W} \). That is a contested corpus pattern—not proof that D+D → T+p is suppressed by a lattice-phonon pathway.
- **Neutrons:** Reported neutron fluxes are typically \( < 10^3 \)/s. At the same \( 1\,\mathrm{W} \) reference,
\[
\frac{10^{3}}{2.63 \times 10^{11}} \approx 3.8 \times 10^{-9}.
\]
A \( 10^{-11} \) branch of this \( 1\,\mathrm{W} \) account is \( 2.63 \) events/s, which is the PRED-03 gamma-branch rate, not the conversion of a \( < 10^3 \)/s neutron flux. Companion-software detector upper limits and PRED-08/09/10 falsifiers are bookkeeping (`detector_ul_not_proof`); they do **not** define a LENR signature and do **not** close `EQ-OPEN-RAD-01` / `EQ-OPEN-RATE-01`. Radiation-suppression hypotheses remain OPEN (§5A.2 / §6.1).

### **5.3 Implications for LENR**

* **Unified Model:** By merging condensed matter, quantum mechanics, and nuclear physics, the framework offers a self-consistent candidate interpretation of multiple reported LENR observations; it does not by itself establish that those observations are nuclear in origin.  
* **Improved Reproducibility:** Standardized protocols with precisely characterized materials and well-monitored conditions are starting to yield more consistent data.

---

## **5A. Open Theoretical Challenges and Fundamental Questions**

Occurrence under Miles-class heat–helium correlations is empirically anchored in parts of the corpus; the open theoretical work is **how** MeV energy partitions (Q1), **how** prompt γ is suppressed (Q2), **when** the rate budget closes under a named mechanism path (Q3), **how** an electron-capture energy source might reach threshold (Q4), and **when** integrated heat–\(^4\mathrm{He}\) yield closes (Q5). **All five obligations remain OPEN.** Formal Lean postures (BOUNDED / form- or class-DISPROVEN / proved GAP) under stated assumptions narrow mechanism *forms*; they do **not** close any row and do **not** set `lenr_proved`. This section formulates each challenge with testable falsifiers and closure predicates. The companion app's **open-questions virtual lab** (`open_questions` on unified / bubble-lattice / theory-pipeline responses) encodes occurrence (`occurrence.anchored`), when (`when.threshold_crossed`, duty cycle, stimulation), and how (`how.mechanism_paths`, FGR parameters) under Oracle A (Lean identities and conditionals) plus Oracle B (mechanism-path odds). Oracle B Bayes-factor algebra (`EQ-UQ-BF-01` ExpHom cocycle in `LenrFormal.Decision`) is an **algebraic honesty floor** under stated inputs—not an empirical posterior—and theory-weight surfaces remain Approximate/Aspirational inventory (`THEORY_WEIGHT_SURFACES.md`). It never prints `LENR_PROVED`. See `docs/ARCHITECTURE/OPEN_QUESTIONS_VIRTUAL_LAB_2026-08-22.md`, `docs/ARCHITECTURE/MANY_BODY_FGR_MODEL.md`, and `docs/REVIEW_2026/OPEN_QUESTION_CORPUS_GAPS.md`.

**Working hypothesis WH-ENP-01** (claim tier `speculative_exploratory`; Lean `LenrFormal.WorkingHypothesis`). Electron–neutron–proton coupling in a deuteron cluster is treated as one object: a Hagelstein coherent virtual-phonon cascade on Takahashi TSC 4D geometry, with a derived harmonic \(\Gamma_{\mathrm{ph}}/\Gamma_{\gamma}\) bound and the same-cluster FGR versus \(R_{\mathrm{obs}}=P_{\mathrm{W}}/(QV)\). Independent multi-phonon \(g^N\) remains ruled out (`EQ-NAIVE-GN-01`). Bulk Heisenberg–Euler vacuum polarisation is a negative control (`EQ-QED-HE-NEG-01`: lab-field factor \(\equiv 1\)). Dicke \(N^2\) is **not** the engine rate law (`EQ-COLL-LIN-01`); the paper's \(\sim 6.6\,\mathrm{nm}\) domain is larger than the phonon cooperation radius \(\lambda/2\pi\), so \(N^2\) is not licensed (`EQ-WH-DICKE-01`). Two on-shell alphas remove a *primary* 24 MeV \(\gamma\) kinematically (`EQ-TSC-CH-01`) but do not close the MeV-gap (`EQ-TSC-STOP-01`, `EQ-WH-STOP-01`). Lean proves conservation and **non-closure** (`EQ-WH-PART-01`, `EQ-WH-BOUND-01`, `EQ-WH-NONCLOSE-01`). `EQ-OPEN-MEV-01`, `EQ-OPEN-RAD-01`, and `EQ-OPEN-RATE-01` stay OPEN.

**WH-ENP-01 v2 derived bounds** (same claim tier; Lean `LenrFormal.WorkingHypothesisBounds`; runtime blocks `q2.franck_condon`, `q1.coupling_scan`, `dicke.n_within_radius`, `q3.closure_demand`). Four quantitative bounds sharpen the remainder without discharging it. (i) A displaced-oscillator (Huang–Rhys, linear-coupling) Franck–Condon tail—a labelled model assumption—at phonon order \(N=Q/hf\approx 5.75\times10^{8}\) (\(f=10^{13}\,\mathrm{Hz}\), \(hf\approx 41.4\,\mathrm{meV}\)) gives \(\log_{10}P_N\le-7\times10^{5}\ll-11\) for every Huang–Rhys factor \(S\le10^{4}\); the smallest \(S\) that reaches the \(10^{-11}\) target is \(S_{\min}\approx0.9998\,N\), i.e. a lattice relaxation energy \(S_{\min}hf\approx23.79\,\mathrm{MeV}\approx Q\) (`EQ-WH-FC-01`). (ii) The deuteron count inside the phonon cooperation sphere is \(n_D V_{\mathrm{dicke}}\approx0.033<1\) (\(n_D=6.8\times10^{28}\,\mathrm{m^{-3}}\), \(v_s=3070\,\mathrm{m/s}\); model assumptions), so \(N_{\mathrm{coh}}^{\max}=0\) and Dicke \(N^{2}\) is not licensed for even one coherent pair (`EQ-WH-DICKE-N-01`). (iii) A conservation-constrained coupling scan with first-order fraction \(\min(1,n_{\mathrm{coh}}g^{2})\) (model assumption) leaves the cited row (\(g=10^{-4}\), \(n_{\mathrm{coh}}=0\)) at a remainder of \(23.8\,\mathrm{MeV}\); rows with \(n_{\mathrm{coh}}>0\) are unlicensed scenarios (`EQ-WH-PART-02`). (iv) For \(1\,\mathrm{W}\) in a nominal \(1\,\mathrm{cm^{3}}\), \(R_{\mathrm{obs}}\approx2.6\times10^{17}\,\mathrm{m^{-3}s^{-1}}\). After Review 03 P0-03 the engine site count is \(n_{\mathrm{sites}}=0.5\,n_{\mathrm{host}}\,\theta\approx3.06\times10^{28}\,\mathrm{m^{-3}}\) at Pd loading \(0.9\) (crystal host-site density; the pre-fix \(n_e/Z\) helper was about \(46\times\) too low). At the assumed 25 pm trap (simulator assumption **RR-006**, not Takahashi's TSC minimum of about 25 fm) the required product is \(P_{\mathrm{occ}}f_{\mathrm{nuc}}C_{\mathrm{lin}}/\tau\approx1.26\times10^{25}\,\mathrm{s^{-1}}\), which is **below** the engine cap product \(1\cdot1\cdot10^{6}/10^{-20}\,\mathrm{s}=10^{26}\,\mathrm{s^{-1}}\) (`EQ-WH-CAP-01`). The pre-fix demand \(\approx5.8\times10^{26}\,\mathrm{s^{-1}}\) was an artefact of the defective density. Caps no longer excluding the 25 pm ceiling is **not** Q3 closure: occupancy, nuclear fraction, lifetime, collective factor and the 25 pm separation remain unconstrained model assumptions. Lean composes the v2 bounds into \(\neg Q_1\wedge\neg Q_2\wedge\neg Q_3\) (`EQ-WH-NONCLOSE-02`; Q3 via the two-body \(\log_{10}N=-40\) non-closure); `lenr_proved` stays false.

### **5A.1 The MeV Energy Gap Problem (Q1)**

The central theoretical challenge in LENR: how does energy from meV-scale lattice phonons (\( \hbar\omega_{\text{ph}} \sim 50 \) meV) bridge to MeV-scale nuclear processes (\( \Delta E \sim 1\text{-}24 \) MeV)?

**Quantitative assessment of proposed pathways:**

1. **Direct multi-phonon coupling (ruled out):** As shown in Section 2.8.1, independent multi-phonon bookkeeping for \( N \sim 10^{7} \)–\( 10^{8} \) (depending on whether the \( 50\,\mathrm{meV} \) accounting example or the stated \( \omega=10^{13}\,\mathrm{rad/s} \) / \( \hbar\omega\approx 6.582\,\mathrm{meV} \) is used) is \( \sim 10^{-87,000} \) or smaller. This pathway is definitively excluded for independent coupling.

2. **Hagelstein coherent energy transfer:** Hagelstein and Chaudhary (2015) propose that lattice-nuclear energy exchange proceeds through virtual (off-shell) intermediate states, analogous to stimulated Raman scattering at nuclear energy scales. In this model, the full \( \Delta E \) need not be assembled simultaneously; instead, energy is transferred coherently through a chain of virtual phonon-nuclear transitions. The predicted coupling matrix element scales as \( |V_{\text{eff}}|^2 \propto n_{\text{ph}}^N / N! \) for stimulated processes, which is dramatically larger than the independent coupling estimate. *Status:* A complete QFT derivation remains outstanding, but the model is internally consistent and makes testable predictions about the relationship between excess heat and phonon spectrum.

3. **Superradiant phonon cascades:** By analogy with Dicke superradiance in quantum optics, if \( N_{\text{atoms}} \) deuterons couple coherently to a phonon field, the collective emission rate scales as \( N_{\text{atoms}}^2 \) rather than \( N_{\text{atoms}} \). For \( N \sim 10^4 \) atoms in a coherent domain (~6.6 nm), this gives an enhancement of \( \sim 10^8 \) over incoherent processes. *Status:* Theoretically promising but requires explicit calculation of the collective coupling strength for nuclear transitions.

4. **Non-equilibrium BEC pathway:** As proposed in Section 2.6, if the deuteron subsystem reaches effective BEC conditions through phonon standing wave cooling, the entire condensate acts as a single quantum entity. Nuclear transitions of the condensate involve collective wavefunction overlap, potentially circumventing the single-pair tunneling bottleneck entirely. *Status:* The quantitative estimate in Section 2.6 shows BEC is formally possible (\( T_{\text{eff}} < T_c^{\text{eff}} \)), but the nuclear transition rate of the condensate has not been calculated.

**Conclusion on Q1 (`EQ-OPEN-MEV-01` stays OPEN; Lean posture BOUNDED):** The MeV energy gap is not bridged. Under the engine's stated channel caps (phonon, γ, recoil), Lean `MeVRemainderCaps` / `EQ-WH-MEV-CAP-01` proves the remainder stays strictly positive (\(R_{\min}=23776\) keV at \(\mathrm{BR}_\gamma=0\); \(R_{\min}>0\) for any stated \(\mathrm{BR}_\gamma\le0.998\)); the only capped route to zero remainder requires \(\mathrm{BR}_\gamma\ge0.999\), which contradicts radiation suppression (`q1_closure_under_engine_caps_forces_gamma_route` + `gamma_route_closure_fails_q2`). Collapse/ENC hydro channels allocate 0 MeV remainder (`hydro_claims_keep_q1_open`). This is a **conditional bound**, not closure. WH-ENP-01 ranks Hagelstein+TSC above ruled-out \(g^N\) and above bulk Schwinger/HE, but the derived energy remainder remains \(23.8\,\mathrm{MeV}\) until a constrained phonon-nuclear matrix element is supplied (`EQ-WH-PART-01`). TSC two-alpha kinematics and an order-of-magnitude Pd CSDA range for \(23.8\,\mathrm{MeV}\) \(\alpha\) are bookkeeping, not closure. Dicke \(N^2\) is not licensed at the paper domain, and the counting bound is stricter: fewer than one deuteron (\(\approx0.033\), model-assumption density and sound speed) sits inside the \(\lambda/2\pi\approx49\,\mathrm{pm}\) cooperation sphere, so no coherent pair is licensed (`EQ-WH-DICKE-N-01`). The quantitative form of the gap for linear phonon coupling is the Franck–Condon requirement \(S_{\min}\approx N\approx5.75\times10^{8}\): the lattice relaxation energy would have to equal essentially the full \(Q\) (`EQ-WH-FC-01`, displaced-oscillator model assumption). The conservation-constrained coupling scan keeps the cited remainder at \(23.8\,\mathrm{MeV}\); only the unlicensed corner \(g=0.1,\ n_{\mathrm{coh}}=100\) would zero it (`EQ-WH-PART-02`). **Falsifier / closure:** a named phonon→nuclear (or ENC) mechanism with a constrained nuclear matrix element and occupation probability that drives \(E_{\text{open remainder}}\) to 0, **plus** experimental licensing. The critical next step remains an explicit, experimentally constrained coupling matrix element.

### **5A.2 Radiation Suppression Mechanism (Q2)**

If D+D → ⁴He releases 23.8 MeV, standard nuclear physics predicts a 23.8 MeV gamma ray. LENR experiments consistently show excess heat with minimal gamma radiation (upper bounds typically \( < 10^{-11} \) of what conventional D+D fusion would produce).

**Analysis of proposed suppression mechanisms:**

1. **Internal conversion to phonons:** The 23.8 MeV must fragment into \( \sim 5 \times 10^8 \) phonons (at 50 meV each). A single nuclear transition fragmenting into \( 10^8 \) final-state quanta faces an enormous phase-space suppression. However, if the nuclear transition occurs within a coherent lattice domain, the final state is a collective lattice excitation rather than individual phonons. The branching ratio depends critically on the density of states at the nuclear transition energy, which is dramatically enhanced in a crystalline environment due to Umklapp processes and defect-mediated momentum transfer.

2. **Lattice-assisted momentum conservation:** In free space, D+D → ⁴He + γ is the only two-body channel that conserves both energy and momentum. In a crystal, the lattice can absorb arbitrary momentum (in units of reciprocal lattice vectors), opening the D+D → ⁴He + phonons channel. The branching ratio scales with the squared matrix element for lattice coupling relative to radiative coupling: \( \Gamma_{\text{phonon}}/\Gamma_{\gamma} \propto (g_{\text{lattice}}/\alpha)^2 \times \rho_{\text{lattice}}(E) / \rho_{\gamma}(E) \), where \( \rho \) are the respective densities of final states.

3. **Quantitative constraint:** For the observed \( \Gamma_{\text{phonon}}/\Gamma_{\gamma} > 10^{11} \), the lattice coupling must be at least \( \sim 10^{5.5} \times \alpha \approx 10^{3.2} \) times the electromagnetic coupling, or the lattice density of states must exceed the photon density of states by a comparable factor, or some combination thereof. Whether these conditions are achievable in real PdD lattices remains an open calculation.

**Conclusion on Q2 (`EQ-OPEN-RAD-01` stays OPEN; Lean posture BOUNDED / class-DISPROVEN):** A harmonic first-principles bound gives \(\Gamma_{\mathrm{ph}}/\Gamma_{\gamma}=0\) because the Pd Debye cutoff (\(\sim 24\,\mathrm{meV}\)) lies far below \(23.8\,\mathrm{MeV}\) (`EQ-WH-BOUND-01`). Lean `RadiationBounds` / `EQ-WH-FC-02` further proves the single-mode displaced-oscillator Franck–Condon class misses the target: \(S^N/N! < 10^{-11}\) for **all** \(S\le10^{4}\), \(N\ge300048\) (alias `harmonic_dos_non_closure`); the lattice \(\Gamma_{\mathrm{ph}}/\Gamma_{\gamma}\ge10^{11}\) target is not reached by harmonic DOS or this FC class. This is a **model-class non-closure** result—not a proof that radiation suppression is impossible. Beyond those classes, anharmonic, Umklapp/defect, multi-mode, and Hagelstein lossy spin-boson mechanisms remain named open hypotheses. Detector upper limits (`EQ-RAD-DET-01` DEF mirrors) rule out only *assumed* branching scenarios; they do not supply a measured branching ratio (`detector_ul_not_proof`). Cd-ratio / moderator-null / soft-X∧¬hard-γ PREDs (PRED-08/09/10) are branching falsifiers—they do **not** close `EQ-OPEN-RAD-01`. **Falsifier / closure:** a licensed absorption model outside the bounded classes giving \(\Gamma_{\mathrm{ph}}/\Gamma_{\gamma}\ge10^{11}\), **or** measured \(\mathrm{BR}_{\gamma}\le\) UL with calibrated efficiency + coincidence provenance.

### **5A.3 Statistical Feasibility and Rate Closure (Q3)**

**Named `rate_mode` / energy definition (R2-06).** A free-scattering Gamow probability at a specified relative energy, a Maxwellian-averaged reactivity, and a confined-pair / trapped-state barrier integral are different mathematical objects. Companion software discriminates at least:
- `rate_mode=two_body` — free-scattering / thermal two-body reference (default established reference baseline);
- `rate_mode=trapped_state` — confined-pair barrier calculation with an explicit separation / energy definition;
- unlicensed / scenario modes — must not return an absolute physical rate as if validated.

The bookkeeping below uses a **named free-scattering thermal comparator** with stated inputs; it is **not** a universal thermal fusion rate, and it must not be silently swapped for a trapped-state separation comparator. A Maxwellian reactivity already averages over energies — multiplying by another independently selected threshold probability can double-count a restriction unless the threshold is a distinct conditional physical state.

Given the enhancement factors derived in Section 2.8 (\( f_{\text{total}} \sim 10^3\text{-}10^5 \)) applied to an illustrative bare D+D tunneling probability at thermal energies (\( P_{\text{bare}} \sim 10^{-85} \); model-assumption input, not a measured lattice rate):

\[
P_{\text{enhanced}} = P_{\text{bare}} \times f_{\text{total}} \sim 10^{-85} \times 10^5 = 10^{-80}
\]

For a system with \( 10^{23} \) atoms cycling at \( 10^{12} \) Hz for \( 10^5 \) s:

\[
N_{\text{events}} = 10^{23} \times 10^{12} \times 10^5 \times 10^{-80} = 10^{-40}
\]

This \( 10^{-40} \) result is **internally consistent arithmetic under the chosen inputs only** — not a universal physical reference. Under those assumptions it predicts zero observable events—many orders of magnitude below any detection threshold. Companion software labels this fixed comparator **Paper benchmark** and keeps it separate from an active expected-event count, which is reported only when volume, exposure and time basis are supplied (Review 03 L03).

**Resolution pathways:**

1. **Enhancement factors are vastly underestimated:** The screening enhancement alone, if calculated with measured anomalous screening energies (\( U_e \sim 300\text{-}800 \) eV per Raiola et al.; RR-007 material-dependent cited ranges), evaluated with the Assenbaum screened-cross-section form \( f = \exp(\pi \eta U_e / E) \) at thermal energies, is formally enormous. That expansion is only valid for \( U_e \ll E \). The algebraic domain check is \( U_e < E_{\mathrm{kin}} \) (`EQ-ASSEN-DOM-01`). Physical Assenbaum output is licensed only when \( E_{\mathrm{kin}} > 0 \) and \( U_e/E \le 0.1 \) (`EQ-ASSEN-ACC-01`; \(\varepsilon=0.1\) is a model assumption). Lean `accuracyLicensed` is \( 0 < E_{\mathrm{kin}} \land 10\,U_e \le E_{\mathrm{kin}} \), so `physicalOutputLicensed 0 0` is rejected. \(U_e/E\) is reported as the expansion parameter, not as an error bound. Outside that license the companion software may still emit a capped sensitivity factor, but `physical_enhancement` is null and the output is **not** a physical Assenbaum enhancement. Converting the screening potential to a tunneling enhancement through the proper Gamow integral may yield factors exceeding the adopted \( 10^3\text{-}10^5 \) band, which is why reported values are capped there. Do not conflate Assenbaum domain validity with the separate RR-007 adiabatic gas-target floor (\( U_e \sim 20\text{-}25 \) eV).

2. **Collective/coherent multi-body processes:** If LENR proceeds through coherent multi-body tunneling (Takahashi's TSC hypothesis; companion software implements a simulator surrogate, claim tier speculative) or condensate transitions (Section 2.6), the bare probability is not \( P_{\text{bare}} = e^{-2\pi\eta} \) for a single pair, but a collective probability with fundamentally different scaling. Trapped-state rates may be written \(R=Q_{\mathrm{tsc}}\cdot\eta\); there is **no default** \(Q_{\mathrm{tsc}}\) (`not_computable` until supplied). The author's \(\approx6\times10^{19}\) TSC s\(^{-1}\) mol\(^{-1}\) Ni figure is documentation only, not a default.

3. **Threshold behavior:** The system may exhibit sharp phase-transition-like behavior where below a critical condition the rate is essentially zero, but above it the rate jumps discontinuously. This is consistent with the observed poor reproducibility—most experiments are below threshold.

**Conclusion on Q3 (`EQ-OPEN-RATE-01` stays OPEN; Lean posture mixed):** Rate closure is the most stringent quantitative test of the framework. Under vacuum-like two-body bookkeeping the lattice rate budget does not close (`EQ-RATE-2B-NC-01`, \(\log_{10}N=-40\))—a **negative determination for that mechanism form**, not for LENR in general (UI may show `BUDGET_DOES_NOT_CLOSE` with `established_reference` tier; the obligation remains OPEN). Under stated engine caps, D–D trapped states at FCC tetrahedral spacing (or wider) and three-body capture outside the Widom–Larsen mass-renormalization domain also do not close (`EQ-RATE-CAP-NC-01` \(\log_{10}N\le-15\); `EQ-RATE-CAP-NC-02` \(\log_{10}N\le-266\); form-DISPROVEN under caps). For a 25 pm trapped state and for three-body capture at \(m^*/m_e=4\), engine defaults give **positive** budgets (\(\log_{10}N\approx+9.7\) and \(\approx+7.1\)), so caps cannot certify non-closure there (`EQ-RATE-CAP-GAP-01`—a **proved gap**, not closure); those positives rest entirely on unconstrained inputs (25 pm separation, \(f_{\mathrm{nuc}}=1\), assumed \(m^*/m_e=4\)). The 25 pm trap is simulator assumption **RR-006**, not Takahashi's TSC minimum (≈25 fm). Hydrodynamic collapse enhancement and scenario priors are formally excluded from counting as nuclear-rate proof (`EQ-BBL-NR-01`). WH-ENP-01 uses the same-cluster FGR versus \(R_{\mathrm{obs}}=P_{\mathrm{W}}/(QV)\) (`EQ-WH-FLOOR-01`); `when.threshold_crossed` is true only when \(R_{\mathrm{mode}}\ge R_{\mathrm{obs}}\) with \(V\), \(\tau\), \(P_{\mathrm{occ}}\), and \(f_{\mathrm{nuc}}\) labeled cited vs model assumption. After Review 03 P0-03 the engine site convention is \(n_{\mathrm{sites}}=0.5\,n_{\mathrm{host}}\,\theta\approx3.06\times10^{28}\,\mathrm{m^{-3}}\) at Pd loading \(0.9\) (fcc \(4/a^3=6.7953\times10^{28}\,\mathrm{m^{-3}}\)). For \(1\,\mathrm{W}\) in a nominal \(1\,\mathrm{cm^{3}}\), \(R_{\mathrm{obs}}\approx2.62\times10^{17}\,\mathrm{m^{-3}s^{-1}}\) and \(\Gamma_{\mathrm{tun}}(25\,\mathrm{pm})\approx6.8\times10^{-37}\), the required product is \(\approx1.26\times10^{25}\,\mathrm{s^{-1}}\), **below** the engine cap product \(10^{26}\,\mathrm{s^{-1}}\) (`EQ-WH-CAP-01`). At every cap the assumed 25 pm trap reaches \(R_{\max}\approx2.08\times10^{18}\,\mathrm{m^{-3}s^{-1}}\) (about \(7.9\times\) above \(R_{\mathrm{obs}}\) on that unconstrained ceiling) while FCC tetrahedral geometry (\(137.5\,\mathrm{pm}\), \(\Gamma_{\mathrm{tun}}\approx1.4\times10^{-85}\)) reaches \(\approx4.4\times10^{-31}\,\mathrm{m^{-3}s^{-1}}\) (about 48 decades short; does not cross \(R_{\mathrm{obs}}\)). The \((\theta,\tau,f_{\mathrm{nuc}})\) grid with \(C_{\mathrm{lin}}=1\) peaks at \(\log_{10}(R_{\mathrm{mode}}/R_{\mathrm{obs}})\approx-5.70\) and is a scenario table, not a posterior. The 25 pm ceiling crossing uses \(P_{\mathrm{occ}}=f_{\mathrm{nuc}}=1\), \(C_{\mathrm{lin}}=10^{6}\), \(\tau=10^{-20}\,\mathrm{s}\) and RR-006; it removes a false exclusion caused by the old density bug and is **not** evidence that `EQ-OPEN-RATE-01` closes. Rate-UQ / Oracle B ExpHom identities (`EQ-UQ-BF-01`) and the governance enhancement prior upper edge \(10^{5}\) remain algebraic honesty floors—not laboratory tunneling measurements or empirical Bayes factors. Overlap DEF (`EQ-OVERLAP-01/02`) records ensemble-count bookkeeping; ensemble product ≠ nuclear rate. **Until an experimentally constrained matrix element and state-occupation probability replace the assumed trapped separation, lifetime, and collective factor, multi-body (`trapped_state`) rate outputs are scenario explorations rather than predictions.** The software default remains the conservative **standard two-body reference baseline** (`two_body`): established free-particle formalism used as a reference, *not* a validated lattice-LENR mechanism. **Falsifier / closure:** a named rate mode giving \(\log_{10}N_{\mathrm{events}}\ge0\) with **lab-constrained** \(P_{\mathrm{occ}}\cdot f_{\mathrm{nuc}}\) (or measured trap separation / matrix element), then governed data + ledger/matrix PR + sign-off.

### **5A.4 Electron Capture Energy Source (Q4)**

The Widom-Larsen mechanism requires electrons with kinetic energy \( > 0.782 \) MeV for \( p + e^- \to n + \nu_e \). Double-layer fields provide \( \sim 0.1 \) eV—a factor of \( \sim 10^7 \) deficit.

**Analysis:**

1. **Widom-Larsen heavy electron mechanism:** Proposes that collective electromagnetic fluctuations at the metal-hydrogen interface renormalize the electron effective mass to \( m_e^* > 2.53 \, m_e \). This is a very large mass renormalization by condensed matter standards (typical electron effective masses in metals are \( 0.5\text{-}5 \, m_e \)). Whether coherent electromagnetic fields can achieve this remains debated. In particular, Tennfors (Eur. Phys. J. Plus 128, 15, 2013) estimated, from neutron-scattering data on protons in palladium, an electron mass enhancement of less than one percent—far below the threshold required—and Ciuchi et al. similarly questioned the predicted rates; Widom and Larsen rebut these by arguing the process is collective (many-body) rather than two-body. We therefore treat this mechanism as **speculative/contested** and do not rely on it for the paper's primary energy-balance argument.

2. **Alternative: D+D priming reactions:** The D+D → ³He + n channel (3.27 MeV, athermal neutron) could provide "seed" neutrons at low rates, which then catalyze Oppenheimer-Phillips transmutation chains on heavier lattice nuclei. This avoids the electron capture threshold entirely but requires explaining the initial D+D reaction.

3. **Coherent lattice excitation:** If a lattice phonon field achieves sufficient coherence (e.g., through the mechanisms in Section 2.6), the collective energy available at a single site could in principle exceed the single-phonon energy by a factor of \( \sqrt{N_{\text{coherent}}} \). For \( N \sim 10^8 \) coherent phonons, this gives \( \sqrt{10^8} \times 50 \) meV \( \approx 500 \) eV—still far below 0.782 MeV.

**Conclusion on Q4 (`EQ-OPEN-EC-01` stays OPEN; Lean posture BOUNDED / form-DISPROVEN):** No currently proposed mechanism provides a convincing quantitative pathway to produce electrons with \( E > 0.782 \) MeV in condensed matter systems. A ~0.1 eV double-layer source falls short of the 0.782 MeV threshold by \(\sim7.8\times10^{6}\) (`EQ-OPEN-EC-DEFICIT-01`); no condensed-matter path to the threshold is claimed. Under the stated per-atom condensed-matter budget (10–100 eV/atom, an assumed AX cap), Lean `EQ-OPEN-EC-BOUND-01` proves no source in that form closes the threshold; closure would require coherently concentrating at least 7,820 such budgets onto one capture (`sub_minimum_concentration_does_not_close`), which no mechanism in the framework establishes. This rules out the **per-atom form only**; `q4_not_refuted_outright` keeps the obligation itself open. The D+D priming pathway (option 2) avoids this problem entirely and is the most physically defensible route to neutron production. The Widom-Larsen mechanism, while elegant, requires independent experimental verification of the mass renormalization claim (UI “0.000 MeV remaining” under assumed \(m^*/m_e\) is scenario bookkeeping, not discharge). Lean `WeakInteraction` / IR `EQ-EC-*` document Fermi identities only. Contested Parkhomov / detector-gas SPEC curated rows never feed production rates and are not EC closure. **Falsifier / closure:** a licensed source outside the per-atom form delivering \(\ge0.782\,\mathrm{MeV}\) to one capture (or physical \(m^*/m_e\ge2.53\) within Tennfors domain if Widom–Larsen), then governed evidence + ledger/matrix PR + sign-off.

### **5A.5 Energy-Product Consistency (Q5)**

As detailed in Section 5.2.2, the Miles heat-helium correlation \( (2.6 \pm 0.6) \times 10^{11} \) ⁴He/s/W is within a factor of ~2 of the 23.8 MeV/⁴He prediction. Under claim tier `empirical_lenr_correlation`, that band is the **best-studied quantitative EMP correlation** motivating a D+D → ⁴He + lattice-heat *hypothesis*—not discharged proof of the channel, and not closure of `EQ-OPEN-YIELD-01` (Lean `EQ-OPEN-YIELD-BAND-01` DEF still OPEN).

**Conclusion on Q5 (`EQ-OPEN-YIELD-01` stays OPEN; Lean posture BOUNDED):** Instantaneous Miles heat–helium correlation (~2×) is distinct from integrated yield, which remains \(10^{2}\)–\(10^{4}\times\) low. Lean `EQ-OPEN-YIELD-NC-01` proves that membership in the instantaneous Miles band does **not** discharge the integrated-yield obligation (`instantaneous_miles_band_does_not_discharge_q5`, `miles_band_does_not_imply_q5_closed`); `YieldAccounting` (`EQ-YIELD-ACCT-01`) mirrors expected-yield duty-cycle bookkeeping with no observed-yield input. Integrated yields per W·hr are 100–10,000× lower than expected (Section 5.2.2), indicating either: (a) time-varying reaction rates with duty cycles, (b) incomplete helium collection, or (c) contributions from non-helium-producing channels. **Falsifier / closure:** time-resolved simultaneous heat + \(^4\mathrm{He}\) with calorimetry and He-assay efficiency/retention provenance yielding integrated \(\Delta N_{^4\mathrm{He}}=0\) shortfall (or equivalent licensed discharge); instantaneous band membership provably does not count.

### **5A.6 Laboratory Experiments path (Lab Ask / NEXT_LAB)**

**Claim tier:** experimental-path guidance / bookkeeping — **not** EQ-OPEN discharge and **not** `lenr_proved`.

The companion app now surfaces a first-class **Laboratory Experiments** hub (`/lab-experiments`) that gathers the previously fragmented Virtual Lab ↔ Analytics NEXT_LAB ↔ runway ↔ TESTABLE_PREDICTIONS path (HIP-03). Five concrete NEXT_LAB MoE asks remain status `blocked_awaiting_lab` with `closes_eq_open: false`:

1. Governed simultaneous heat+\(^4\mathrm{He}\) cite-gated MoE → YIELD / MEV  
2. Calorimetry resolution beyond the Kasagi 2/26 discovery inventory → YIELD  
3. Efficiency-corrected γ upper limit (coincidence) → RAD  
4. Measured occupation / rate caps → RATE / MEV  
5. Electron-capture threshold CM path (≥0.782 MeV) → EC  

Each ask carries measurable `lab_acceptance`, residual `still_does_not_discharge`, quantitative `corpus_gap_now`, and planned `daq_observables` (ARA sample-v1 is `planned_not_attested`; empty RATE/EC observables correctly **refuse fabrication**). Affirmative / Falsification / Does-not-count criteria stay documented on the EQ-OPEN closure runway; soft analytics clear ≠ discovery.

**Lab Ask met ≠ EQ-OPEN closed.** Lean `LabAskProxies` (`lab_ask_proxies_do_not_discharge_eq_open`, `all_lab_asks_met_with_dual_kasagi_do_not_discharge`) bind that even all five asks notionally met keep Q1–Q5 OPEN and `lenr_proved` false. Positive governed evidence underwrites **acceptance criteria** only; academic discharge still requires IR/Lean/ledger/governance series + human sign-off. Do **not** invent discovery-grade σ_Q beyond the exhausted Kasagi 2/26 inventory.

**AFFIRM Eligible = bookkeeping only (`EQ-OPEN-AFFIRM-01`).** Lean `OpenQuestionBounds` constructive / Decidable `Eligible` constructors record runway-accurate affirmative would-close-if predicates. Eligible payloads imply residual `still_missing`; Eligible does **not** close any `EQ-OPEN-*`; `affirmativeUnderwriteLenrProved` stays false. Companion UI chips that surface Eligible / AFFIRM status are honesty mirrors—not lab posteriors and not obligation discharge.

Draft criteria and instrument sketches: `docs/EQ_OPEN_CLOSURE_RUNWAY.md` (served as `/docs/eq-open-closure-runway`). Predictions table: `docs/TESTABLE_PREDICTIONS.md`. Live checklist UI: `/lab-experiments#next-lab`.

---

## **6\. Conclusion**

This work presents a unified theoretical and mathematical framework that addresses key LENR phenomena—anomalous heat production, isotopic shifts, minimal radiation, and neutron generation—through a synthesis of Rydberg Matter, halo electrons, double-layer QED effects, Casimir effect, and quantum tunneling. Lattice-bubble interaction physics (heterogeneous nucleation, bubble–surface coupling, boundary layers, acoustic forcing) extends modified bubble dynamics to surface-coupled cavitation. Computational models (Poisson–Schrödinger coupling, nucleation and surface-reaction integration) organize these mechanisms under claim tiers; reported excess-heat and transmutation correlations remain disputed and are not treated as validation of the framework.

**Future Directions**

1. **Refinement of Computational Models:** Incorporate many-body physics, non-linear effects, and real-time electron–phonon coupling under explicit claim tiers (modelled vs aspirational).  
2. **Independent Falsification Campaigns:** Execute the Laboratory Experiments / NEXT_LAB asks (§5A.6)—simultaneous heat–helium, calorimetry beyond Kasagi, efficiency-corrected γ UL, occupation/rate caps, EC threshold path—so OPEN obligations can be closed or rejected on evidence. Lab Ask met still ⇏ discharge. Energetic/practical freedom remains a permanent non-goal.  
3. **Host-phase materials research (Phase B ADR accepted; `liquid_phase_pd` / `liquid_phase_ni` registered):** Continue modelling local \(f_L\) under \(P_{\mathrm{joule}}\) / \(P_{\mathrm{resistive}}\) / \(P_{\mathrm{photonic}}\) with cited Pd/Ni \(T_m\), as separate host modules—never a blended melt theory, never invented liquid \(W_f\) / H/D \(Z^*\), never EQ-OPEN closure from melt modeling or VIZ overlays (§3.9; `ADR_LIQUID_PHASE_PD_NI`; Lean `LiquidPhaseHonesty`). Further melt morph / invented \(f_L\) stays parked.  
4. **Interdisciplinary Collaboration:** Encourage a synergy of nuclear engineers, condensed matter physicists, chemists, experimentalists, and computational scientists to resolve outstanding LENR challenges without overclaiming nuclear detection.

### **6.1 Mechanized consistency (Lean)**

A companion formalization pilot (`formalization/lean`, Lean 4 **without mathlib**; **no `sorry`**; exactly **two** explicitly labelled bridge axioms `RealShim.expZ_strict_mono` / `expZ_zero`; public theorems use `decide` / `omega` rather than `native_decide` (Review 03 L02 axiom manifest flags `Lean.ofReduceBool` separately); see `docs/FORMALIZATION/AXIOM_INVENTORY.md` — the Int `expZ` proxy is **not** a positive probability (`expZ_negative_argument_not_positive`), and Gamow `penetration` is an ordering proxy only, not a log-domain physical probability) mechanically checks **mathematical consistency** of the adopted classical core: Rydberg \(n=10\) identity, Casimir check-geometry band (\(\lvert F\rvert\approx 1.3\,\mathrm{mN}\)), Gamow penetration anti-monotonicity, Assenbaum domain predicate (\(U_e < E_{\mathrm{kin}}\)) and accuracy license (\(E_{\mathrm{kin}}>0\) and \(U_e/E\le 0.1\)), enhancement composition with cap \(10^{5}\) and the illegal two-engine product (`EQ-COMP-03`), the Miles \(Q\)-value conversion identity, phonon order \(N=Q/\hbar\omega\), two-body rate-budget does-not-close (`EQ-RATE-2B-NC-01`), scenario cap bounds / gaps (`EQ-RATE-CAP-NC-01/02`, `EQ-RATE-CAP-GAP-01`), MeV remainder caps (`EQ-WH-MEV-CAP-01`), FC/harmonic class radiation bounds (`EQ-WH-FC-02`), EC CM-budget family (`EQ-OPEN-EC-BOUND-01`), yield instantaneous≠integrated (`EQ-OPEN-YIELD-NC-01`), hydro≠nuclear-rate (`EQ-BBL-NR-01`), n-body / Overlap geometry vs trap identities (`EQ-OVERLAP-01/02`; ensemble ≠ rate), collapse **clamp / UQ / RP-domain / CR-cap** bookkeeping (`CollapseBounds` / `EQ-BBL-*`—not a cavitation-dynamics theorem), WeakInteraction Fermi \(G_F\)/σ/Boltzmann bounds (`EQ-EC-*`; ≠ `EQ-OPEN-EC-01` closure), Decision ExpHom / `EQ-UQ-BF-01` algebraic BF floors (not empirical Bayes), and aspirational Poisson–Schrödinger continuum DEF (`EQ-PS-01`/`EQ-PS-TOL-01`; never public-beta FEM). An equation intermediate representation (`formalization/ir/`) links paper statements, Python literals, Wolfram numeric checks, and Lean targets. Lean non-closure / bound language (WH-ENP-01, OpenObligations, OpenQuestionBounds / AFFIRM Eligible bookkeeping, `LabAskProxies`, `LiquidPhaseHonesty`, `TheoryStubHonesty`) remains the honesty floor: `lenr_proved` stays false and every `EQ-OPEN-*` stays OPEN until a later evidence-backed closure PR. Lab Ask / NEXT_LAB proxies met and AFFIRM Eligible payloads do **not** discharge obligations (§5A.6). Theorem names that mention “closure” prove non-closure or contrapositives under stated caps/classes; none discharges an obligation.

**Multi-format paper pack (companion software train 0.4.3-beta heading unchanged; paper pack path v0.3.7-beta).** Academic archival copies of this manuscript, the versioned Supplementary Methods and Verification companion, and the Lean section→theorem crosswalk ship as:

- Markdown / plain text / LaTeX / PDF: `LENR_SIM_APP_v2/docs/v0.3.7-beta/paper/` (rebuild via `build_pdf.sh`)
- Supplementary methods / verification chronology: `SUPPLEMENTARY_METHODS_AND_VERIFICATION.md` (same pack directory)
- Lean crosswalk module: `formalization/lean/LenrFormal/PaperCrosswalk.lean` (mirrored in the paper pack)
- Equation LaTeX stubs: `LENR_SIM_APP_v2/docs/v0.3.7-beta/latex/`
- NL↔MD↔JSON↔LaTeX↔Lean matrix: `LENR_SIM_APP_v2/docs/v0.3.7-beta/PROOF_MATRIX.md`

**Non-claims.** These theorems do **not** prove that LENR occurs, that contested calorimetry is experimentally true, or that the open challenges of §5A (MeV gap, radiation suppression, rate closure, electron-capture threshold, integrated yield) are solved. Speculative mechanisms remain claim-tiered. Status ledger: `docs/FORMALIZATION/FORMAL_PROOF_STATUS.md`.

**Would-close-if lemmas (still OPEN; AFFIRM Eligible = bookkeeping).** `LenrFormal.OpenQuestionBounds` records closure *predicates*, integer-scaled implications, and constructive `Eligible` / `EQ-OPEN-AFFIRM-01` bookkeeping only (Eligible ⇒ `still_missing`; Eligible ⇏ OPEN closed; `affirmativeUnderwriteLenrProved=false`): Q1 closes if the energy remainder is identically zero (Hagelstein/Dicke/BEC remain named hypotheses); Q2 would close if the lattice \(\Gamma_{\mathrm{ph}}/\Gamma_{\gamma}\) bookkeeping ratio meets \(10^{11}\); Q3 occupancy/collective factors are Nat inputs to the existing `RateBudget.would_close_if` product (two-body \(\log_{10}N=-40\) remains a non-closure theorem); Q4 proves a millielectronvolt **deficit** of \(\sim 10^{7}\) between a stated 0.1 eV double-layer and the 0.782 MeV capture threshold (`EQ-OPEN-EC-DEFICIT-01`) and a CM-budget form-DISPROVEN family (`EQ-OPEN-EC-BOUND-01`) without discharging `EQ-OPEN-EC-01`; Q5 distinguishes an instantaneous Miles EMP band vs integrated 100–\(10^{4}\) remainder (`EQ-OPEN-YIELD-BAND-01`) and proves instantaneous band membership does not discharge integrated yield (`EQ-OPEN-YIELD-NC-01`) without discharging parent obligation `EQ-OPEN-YIELD-01`. `LenrFormal.WorkingHypothesis` (WH-ENP-01) proves a coupled remainder vector and **non-closure** (`EQ-WH-NONCLOSE-01`) without flipping the OPEN table. `LenrFormal.WorkingHypothesisBounds` (WH-ENP-01 v2) adds integer-scaled bounds: the Poisson step ratio \(S/(N+1)<1\) for \(N\ge S\) with \(\log_{10}P_N\le-7\times10^{5}<-11\) on the \(S\le10^{4}\) grid (`EQ-WH-FC-01`; conservative cap on the `lgamma` value); the general partition \(E_{\mathrm{derived}}+(Q-E_{\mathrm{derived}})=Q\) with remainder \(=0\iff E_{\mathrm{derived}}=Q\) (`EQ-WH-PART-02`); \(\lfloor n_D V_{\mathrm{dicke}}\rfloor=0\), hence \(\neg(n\le0)\) for \(n\ge2\) (`EQ-WH-DICKE-N-01`); the capped product \(P_{\mathrm{occ}}f_{\mathrm{nuc}}C_{\mathrm{lin}}\le1\cdot1\cdot10^{6}\) so a demand above the cap is unmet (`EQ-WH-CAP-01`); and the conjunction \(\neg Q_1\wedge\neg Q_2\wedge\neg Q_3\) (`EQ-WH-NONCLOSE-02`). The Franck–Condon model is a labelled model assumption, not a nature theorem. There is no `theorem lenr_occurs`.

---

## **7\. Mathematical Approaches and Their Relevance to LENR**

While the preceding sections introduced key theoretical constructs, LENR also relies heavily on rigorous mathematical methods for both modeling and empirical validation. Below is a concise overview:

1. **Quantum Mechanics and Tunneling**
 * **Schrödinger Equation:**
 \[
 -\frac{\hbar^2}{2m}\nabla^2\psi + V(r)\psi = E\psi,
 \]
 central for calculating wavefunction overlaps, tunneling rates, and delocalized-interface-electron interactions. Numerical integration (finite difference, finite element) helps solve complex potential landscapes.

2. **Thermodynamics and Energy Conservation**
 * **Excess Heat Models:**
 \[
 Q_{\text{output}} = Q_{\text{input}} + Q_{\text{nuclear}}, \qquad Q_{\text{excess}} = Q_{\text{output}} - Q_{\text{input}},
 \]
 ensuring total energy balance in calorimetric setups.
 * **Partition Functions:**
 \[
 Z = \sum_i e^{-E_i/k_B T},
 \]
 used for analyzing statistical behavior of lattice atoms, phonons, and quasi-particles.

3. **Field Theory and Electrodynamics**
 * **Extended Maxwell's Equations:**
 \[
 \nabla\cdot\mathbf{E} = \frac{\rho}{\epsilon_0}, \qquad \nabla\times\mathbf{B} = \mu_0\mathbf{J} + \frac{1}{c^2}\frac{\partial\mathbf{E}}{\partial t},
 \]
 crucial for modeling plasma-like oscillations and double-layer fields in electrochemical or gaseous LENR environments.

4. **Nuclear Reaction Cross-Sections**
 * **Reaction Rate Expression:**
 \[
 R_{\text{target}} = n\,\sigma_{\text{nuc}}\,v, \qquad R_V = n_1 n_2\langle\sigma_{\text{nuc}} v\rangle
 \]
 with \( R_{\text{target}} \) a per-target rate (s\(^{-1}\)) and \( R_V \) the volumetric rate (m\(^{-3}\) s\(^{-1}\)). For identical deuterons use \( R_V=\tfrac12 n_D^2\langle\sigma v\rangle \). LENR enhancements arise from small effective barriers (via Casimir, high local fields, or RM).

5. **Lattice Dynamics**
 * **Harmonic Oscillators:**
 \[
 H = \sum_i\left(\frac{p_i^2}{2m} + \frac{1}{2}k x_i^2\right),
 \]
 used to approximate phonons interacting with embedded deuterons or protons.
 * **Cluster Fusion Models:** Tetrahedral Symmetric Condensate (TSC) → advanced group-theoretic tools describe multi-body fusion in metals (Takahashi's approach; companion software uses a simulator surrogate; claim tier speculative).

6. **Casimir and Vacuum Fluctuations**
 * **Casimir Force:**
 \[
 F_{\text{Casimir}} = -\frac{\pi^2 \hbar c}{240}\frac{A}{d^4},
 \]
 leading to an attractive potential that can enhance electron–nucleus proximity (correlation ≠ nuclear proof).

7. **Machine Learning and Statistical Analysis**

   * **Pattern Recognition:** Clustering and neural networks to identify parameter regimes that maximize excess heat or transmutation yields.  
   * **Monte Carlo Simulations:** Stochastic exploration of reaction pathways, guiding experimental setups.  
8. **Numerical Validation**

   * **Molecular Dynamics (MD):** Tracks atom-by-atom collisions, temperature spikes, and bubble collapse phenomena.  
   * **Finite Element Analysis (FEA):** Solves boundary value problems for electric fields, thermal gradients, and mechanical stress in reactor components.

Through this collection of mathematical and computational tools, researchers systematically link theoretical LENR constructs with real-world experimental observations, thereby advancing the rigor, reproducibility, and credibility of the field.

---

## **8\. Glossary of Key Mathematical Symbols**

Below is a reference list defining the primary symbols and terms used in this paper:

* \( \boldsymbol{\nabla^2} \): The Laplacian operator, \( \nabla^2 = \frac{\partial^2}{\partial x^2} + \frac{\partial^2}{\partial y^2} + \frac{\partial^2}{\partial z^2} \).
* \( \boldsymbol{\phi} \): Electric potential \([\text{V}]\).
* \( \boldsymbol{\rho} \): Charge density \([\text{C/m}^3]\).
* \( \boldsymbol{\epsilon_0} \): Vacuum permittivity, \( \approx 8.854 \times 10^{-12}\,\text{F/m} \).
* \( \boldsymbol{\psi} \): Wavefunction describing the quantum state of a particle.
* \( \boldsymbol{V(\mathbf{r})} \): Potential energy function \([\text{J}]\) or \([\text{eV}]\).
* \( \boldsymbol{E} \): (1) Energy eigenvalue in the Schrödinger equation; (2) Electric field strength \([\text{V/m}]\), depending on context.
* \( \boldsymbol{\hbar} \): Reduced Planck's constant, \( \hbar = h/2\pi \approx 1.054 \times 10^{-34}\,\text{J}\cdot\text{s} \).
* \( \boldsymbol{c} \): Speed of light in vacuum, \( c \approx 3 \times 10^8\,\text{m/s} \).
* \( \boldsymbol{m} \): Mass (electron, proton, or other particle), context-specific.
* \( \boldsymbol{k_B} \): Boltzmann's constant, \( k_B \approx 1.381 \times 10^{-23}\,\text{J/K} \).
* \( \boldsymbol{a_0} \): Bohr radius, \( a_0 \approx 0.0529\,\text{nm} \).
* \( \boldsymbol{n} \): (1) Principal quantum number; (2) Number density \([\text{m}^{-3}]\), depending on context.
* \( \boldsymbol{n_1, n_2} \): Number densities of two (possibly identical) reacting species \([\text{m}^{-3}]\); use \( \tfrac{1}{2}n^2 \) rather than \( n_1 n_2 \) when the species are identical (§5.1.1).
* \( \boldsymbol{N_X} \): Number of target nuclei (thin-target OP flux convention, §2.7 / §5.1.1) [dimensionless count]; density form uses \( n_X \) [\(\text{m}^{-3}\)].
* \( \boldsymbol{\Phi_d} \): Deuteron flux for the OP stripping entrance channel \([\text{m}^{-2}\text{s}^{-1}]\) (§2.7 / §5.1.1; `incident_species=d`).
* \( \boldsymbol{\Phi_n} \): Free-neutron flux for a **separately typed** neutron-induced channel \([\text{m}^{-2}\text{s}^{-1}]\) — not interchangeable with \( \Phi_d \) for OP.
* \( \boldsymbol{a} \): Characteristic distance scale (e.g., extended orbital radius).
* \( \boldsymbol{r_0} \): Nuclear core or reference radius.
* \( \boldsymbol{P_{\text{1s}}} \): Normalized hydrogenic 1s comparator overlap (§2.2); \( P_{\text{proxy}} \) is the cubic small-radius proxy (order-of-magnitude only).
* \( \boldsymbol{P_{\text{overlap}}} \): Generic overlap symbol — always name the comparator/proxy and contact-density source.
* \( \boldsymbol{p} \): Proton, or momentum operator (\( \hat{p} \)) depending on context.
* \( \boldsymbol{e^-} \): Electron.
* \( \boldsymbol{\nu_e} \): Electron neutrino.
* \( \boldsymbol{F_{\text{Casimir}}} \): Casimir force.
* \( \boldsymbol{A} \): Area (e.g., Casimir effect) \([\text{m}^2]\).
* \( \boldsymbol{d} \): Separation distance (e.g., Casimir or double-layer) \([\text{m}]\).
* \( \boldsymbol{T} \): Temperature \([\text{K}]\).
* \( \boldsymbol{T_c} \): Critical temperature for Bose–Einstein condensation.
* \( \boldsymbol{\zeta(3/2)} \): Riemann zeta function at \( 3/2 \), \( \zeta(3/2) \approx 2.612 \).
* \( \boldsymbol{\Delta V} \): Potential difference \([\text{V}]\).
* \( \boldsymbol{\mu} \): (1) Dynamic viscosity \([\text{Pa}\cdot\text{s}]\); (2) reduced mass \([\text{kg}]\), depending on context.
* \( \boldsymbol{\sigma} \): (1) Generic cross-section \([\text{m}^2]\); (2) surface tension \([\text{N/m}]\) in Rayleigh–Plesset. Context clarifies usage.
* \( \boldsymbol{\sigma_0} \): Base/reference cross-section \([\text{m}^2]\).
* \( \boldsymbol{\sigma_{\text{nuc}}} \): Nuclear (fusion) cross-section used in the generic rate expression \( R_{\text{rate}} = n\sigma_{\text{nuc}}v \) (§7) \([\text{m}^2]\).
* \( \boldsymbol{\sigma_{\text{OP}}} \): Oppenheimer–Phillips deuteron-stripping cross-section (§2.7) \([\text{m}^2]\); typed to `entrance_channel=deuteron_stripping`.
* \( \boldsymbol{\sigma_{\text{surf}}} \): Bubble surface tension in the Rayleigh–Plesset equation (§3.2) \([\text{N/m}]\).
* \( \boldsymbol{\langle\sigma v\rangle} \): Thermally-averaged cross-section–velocity product (§5.1.1) \([\text{m}^3/\text{s}]\).
* \( \boldsymbol{g_{\text{ph-nuc}}} \): Illustrative lattice-displacement coupling **energy** [\(\text{eV}\)] (§2.8.1); not eV/Å.
* \( \boldsymbol{\omega_{\text{ph}}} \): Phonon angular frequency [\(\text{rad/s}\)]; ordinary frequency \( f=\omega/2\pi \) [\(\text{Hz}\)].
* \( \boldsymbol{R} \): (1) Reaction rate **per unit volume**, \([\text{reactions}\cdot\text{m}^{-3}\text{s}^{-1}]\) — see §2.7/§5.1.1/§7 for three distinct regimes of this quantity (OP thin-target flux form is a rate in \(\text{s}^{-1}\)); (2) Bubble radius in the Rayleigh–Plesset equation \([\text{m}]\).
* **rate_mode**: Named software/paper comparator — `two_body` (free-scattering thermal reference), `trapped_state` (confined-pair), or unlicensed scenario (§5A.3).
* \( \boldsymbol{P_{\text{tunnel}}} \): Quantum tunneling (Gamow) probability, dimensionless.
* \( \boldsymbol{P_{\text{threshold}}} \): Probability of exceeding reaction threshold conditions, dimensionless (§5.1.1).
* \( \boldsymbol{f_{\text{enhancement}}} \): Cumulative tunneling-enhancement factor, dimensionless; naive four-factor product is disclosure-only when latents are shared — claim-bearing total uses the rate-factor DAG then scenario-policy cap (§2.8, §5.1.1; R2-08/F12).
* \( \boldsymbol{Q_{\text{nuclear}}, Q_{\text{input}}, Q_{\text{excess}}} \): Energy quantities in calorimetry \([\text{J}]\).
* \( \boldsymbol{\zeta} \): Generic variable for partition functions or the Riemann zeta function, as context requires.

**Formalization symbol map (IL-015).** In the Lean/IR ledger (`docs/FORMALIZATION/CLAIM_TAXONOMY.md`), overloaded symbols are disambiguated as `E_eigen` / `E_field` / `E_kin`, `n_prin` / `n_dens`, and `R_rate` / `R_bubble` / `R_overlap_count`.

---

## **References**

Citations below support the mathematical modeling in this paper. Preference is given to sources tied to **replicable experimental reports** (calorimetry, helium/isotope assays, screening measurements) and to **established mechanisms** used in the equations (tunneling, Casimir, Oppenheimer–Phillips, phonon–nuclear coupling). Speculative mechanisms remain claim-tiered in the body text even when cited.

### Methodological citation (outreach phrase lives outside this scientific manuscript)

**[vaswani2017]** Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., & Polosukhin, I. (2017). Attention Is All You Need. *Advances in Neural Information Processing Systems* 30.  
*Methodological metaphor only—not a LENR physics source.* The outreach phrase "Coupling is all you need" echoes this work's framing of coupled multi-agent representations. It is not a scientific subtitle of this manuscript.  
**Link:** [https://arxiv.org/abs/1706.03762](https://arxiv.org/abs/1706.03762) · [NeurIPS 2017](https://papers.nips.cc/paper_files/paper/2017/hash/3f5ee243547dee91fbd053c1c4a845aa-Abstract.html)

### Primary sources for mathematical modeling (replicable evidence & established mechanisms)

Drawn from the project's evidence-base bibliography (`Unified_LENR_Theory_D.Acs.docx.md`) and from DOI-backed screening / heat–helium constraints used by the companion simulation.

1. Fleischmann, M., & Pons, S. (1989). Electrochemically induced nuclear fusion of deuterium. *Journal of Electroanalytical Chemistry*, 261(2), 301–308.  
   **Link:** [https://doi.org/10.1016/0022-0728(89)80006-3](https://doi.org/10.1016/0022-0728(89)80006-3)

2. McKubre, M. C. H., et al. (1994). Excess power observations in electrochemical studies of the D/Pd system. *Journal of Electroanalytical Chemistry*, 368, 55–66.  
   **Link:** [https://doi.org/10.1016/0022-0728(94)87011-6](https://doi.org/10.1016/0022-0728(94)87011-6)

3. Storms, E. (2010). A critical analysis of the LENR phenomenon. *Naturwissenschaften*, 97(10), 861–881.  
   **Link:** [https://doi.org/10.1007/s00114-010-0711-x](https://doi.org/10.1007/s00114-010-0711-x)

4. Arata, Y., & Zhang, Y.-C. (2002). Observation of anomalous heat release and helium-4 production from highly deuterated palladium fine particles. *Proceedings of the Japan Academy, Series B*, 78(7), 57–61.  
   **Link:** [https://doi.org/10.2183/pjab.78.57](https://doi.org/10.2183/pjab.78.57)

5. Mizuno, T. (2007). Anomalous energy generation during treatment of nickel with hydrogen gas. *Journal of Nuclear Science and Technology*, 44(2), 331–338.  
   **Link:** [https://doi.org/10.1080/18811248.2007.9711293](https://doi.org/10.1080/18811248.2007.9711293)

6. Mizuno, T., & Rothwell, J. (2019). Increased excess heat from palladium deposited on nickel. *Journal of Condensed Matter Nuclear Science*, 29, 1–30.  
   **Link:** [http://www.iscmns.org/CMNS/JCMNS-Vol29.pdf](http://www.iscmns.org/CMNS/JCMNS-Vol29.pdf)

7. Miles, M. H., et al. (1993). Correlation of excess power and helium production. *Journal of Electroanalytical Chemistry*, 346, 99–117.  
   **Link:** [https://doi.org/10.1016/0022-0728(93)85700-H](https://doi.org/10.1016/0022-0728(93)85700-H)

8. Steinetz, B. M., et al. (2020). Novel nuclear reactions observed in bremsstrahlung-irradiated deuterated metals. *Physical Review C*, 101, 044610.  
   **Link:** [https://doi.org/10.1103/PhysRevC.101.044610](https://doi.org/10.1103/PhysRevC.101.044610)

9. Pines, V., et al. (2020). Nuclear fusion reactions in deuterated metals. *Physical Review C*, 101, 044609.  
   **Link:** [https://doi.org/10.1103/PhysRevC.101.044609](https://doi.org/10.1103/PhysRevC.101.044609)

10. Raiola, F., et al. (2002). Electron screening in d(d,p)t for deuterated metals. *European Physical Journal A*, 13, 377–382.  
    **Link:** [https://doi.org/10.1007/s10050-002-8766-5](https://doi.org/10.1007/s10050-002-8766-5)

11. Huke, A., et al. (2008). Enhancement of deuteron-fusion reactions in metals. *Physical Review C*, 78, 015803.  
    **Link:** [https://doi.org/10.1103/PhysRevC.78.015803](https://doi.org/10.1103/PhysRevC.78.015803)

12. Czerski, K., et al. (2023). Electron screening in palladium. *Physics Letters B*, 845, 137750.  
    **Link:** [https://doi.org/10.1016/j.physletb.2023.137750](https://doi.org/10.1016/j.physletb.2023.137750)

13. Fralick, G., Decher, R., & Rousar, D. (2003). Anomalous heat effects in metal hydrides. NASA/TM—2003-212795.  
    **Link:** [https://ntrs.nasa.gov/citations/20040152112](https://ntrs.nasa.gov/citations/20040152112)

14. Iwamura, Y., Itoh, T., & Takahashi, T. (2024). Anomalous heat generation in nano-composite hydrides. *Japanese Journal of Applied Physics*, 63(3), 037001.  
    **Link:** [https://doi.org/10.35848/1347-4065/ad2622](https://doi.org/10.35848/1347-4065/ad2622)

15. Bellucci, S., Cardone, F., & Pistella, F. (2023). Review of experiments reporting non-conventional phenomena in nuclear matter. *Symmetry*, 15(8), 1507.  
    **Link:** [https://doi.org/10.3390/sym15081507](https://doi.org/10.3390/sym15081507)

16. Oppenheimer, J. R., & Phillips, M. (1935). Note on the transmutation function for deuterons. *Physical Review*, 48(7), 500–502.  
    **Link:** [https://doi.org/10.1103/PhysRev.48.500](https://doi.org/10.1103/PhysRev.48.500)

17. Bordag, M., Mohideen, U., & Mostepanenko, V. M. (2001). New developments in the Casimir effect. *Physics Reports*, 353(1–3), 1–205.  
    **Link:** [https://doi.org/10.1016/S0370-1573(01)00015-1](https://doi.org/10.1016/S0370-1573(01)00015-1)

18. Hagelstein, P. L., & Chaudhary, I. U. (2015). Coherent energy exchange between lattice and nuclear degrees of freedom. *Journal of Condensed Matter Nuclear Science*, 15, 1–24.  
    **Link:** [http://www.iscmns.org/CMNS/JCMNS-Vol15.pdf](http://www.iscmns.org/CMNS/JCMNS-Vol15.pdf)

19. Takahashi, A. (2003). Mechanism of deuteron cluster fusion by EQPET model. *Proceedings of the 10th International Conference on Cold Fusion (ICCF-10)*, 809–818 (key `takahashi2004` retained). EQPET multi-body barrier model estimate, not a measurement.  
    **Link:** [https://doi.org/10.1142/9789812701510_0074](https://doi.org/10.1142/9789812701510_0074)

20. Takahashi, A. (2016). Fundamental of rate theory for CMNS. *Journal of Condensed Matter Nuclear Science*, 19, 298–315. (Basis for the software `trapped_state` rate mode.)

21. Holmlid, L. (2015). Rydberg Matter and its detection: A review of experimental techniques. *Journal of Physics: Conference Series*, 635, 012002.  
    **Link:** [https://doi.org/10.1088/1742-6596/635/1/012002](https://doi.org/10.1088/1742-6596/635/1/012002)

22. Widom, A., & Larsen, L. (2006). Ultra low-momentum neutron catalyzed nuclear reactions on metallic hydride surfaces. *The European Physical Journal C*, 46(1), 107–111.  
    **Link:** [https://doi.org/10.1140/epjc/s2006-02479-8](https://doi.org/10.1140/epjc/s2006-02479-8)

23. Preparata, G. (1995). *QED Coherence in Matter*. World Scientific.  
    **Link:** [https://www.worldscientific.com/worldscibooks/10.1142/2739](https://www.worldscientific.com/worldscibooks/10.1142/2739)

24. Schwinger, J. (1990). Cold fusion: A hypothesis. *Zeitschrift für Naturforschung A*, 45, 756–758.  
    **Link:** [https://www.lenr-canr.org/acrobat/SchwingerJcoldfusion.pdf](https://www.lenr-canr.org/acrobat/SchwingerJcoldfusion.pdf)

25. Kim, Y. E., & Zubarev, A. L. (2001). Theory of Bose–Einstein condensation mechanism for deuteron-induced nuclear reactions in micro/nano-scale metal grains and particles. *Physical Review A*, 64, 013603.  
    **Link:** [https://doi.org/10.1103/PhysRevA.64.013603](https://doi.org/10.1103/PhysRevA.64.013603)

26. Taleyarkhan, R. P., et al. (2002). Evidence for nuclear emissions during acoustic cavitation. *Science*, 295(5561), 1868–1873.  
    **Link:** [https://doi.org/10.1126/science.1067589](https://doi.org/10.1126/science.1067589)
    *Honesty:* Contested / disputed nuclear-emission claim; retained as acoustic-cavitation literature anchor only—not laboratory LENR proof. See also `pyyhtia2026` (electrolytic CR-39 cavitation confounder).

27. Menlove, H. O., et al. (1989). Neutron emission from titanium exposed to deuterium gas at high pressure. Los Alamos National Laboratory Report.  
    **Link:** [https://www.osti.gov/biblio/5039188](https://www.osti.gov/biblio/5039188)

28. Bockris, J. O'M., Lin, G. H., & Bush, B. F. (1991). Tritium and neutron generation in electrolysis of heavy water. *Proceedings of the Electrochemical Society* / LENR-CANR archive.  
    **Link:** [https://lenr-canr.org/acrobat/BockrisJdoestritiu.pdf](https://lenr-canr.org/acrobat/BockrisJdoestritiu.pdf)

29. Wolf, K. L., et al. (1990). Tritium production in deuterated palladium. Texas A&M / related reports.  
    **Link:** [https://link.springer.com/article/10.1007/BF02627575](https://link.springer.com/article/10.1007/BF02627575)

30. Celani, F., et al. (2014). Experimental results on sub-micro structured Pd wires and thin films. *Journal of Condensed Matter Nuclear Science*, 13, 56–68.  
    **Link:** [http://www.iscmns.org/CMNS/JCMNS-Vol13.pdf](http://www.iscmns.org/CMNS/JCMNS-Vol13.pdf)

31. Bakranov, N., Didenko, V., & Nagel, D. (2024). Nanomaterials engineering for enhanced LENR: A comprehensive review. *Frontiers in Materials*, 11, 1500487.  
    **Link:** [https://doi.org/10.3389/fmats.2024.1500487](https://doi.org/10.3389/fmats.2024.1500487)

32. Levi, G., et al. (2013). Indications of anomalous heat energy production in a reactor device containing hydrogen-loaded nickel powder. arXiv:1305.3913.  
    **Link:** [https://arxiv.org/abs/1305.3913](https://arxiv.org/abs/1305.3913)

33. Del Giudice, E., Doglia, S., Milani, M., & Vitiello, G. (1985). Electrodynamical coherence in biological systems. *Physical Review Letters*, 54(7), 622–625.  
    **Link:** [https://doi.org/10.1103/PhysRevLett.54.622](https://doi.org/10.1103/PhysRevLett.54.622)

34. Safajuei, F., Safajuei, S., & Hajimohammadi, M. (2023). Production of ultra-low momentum neutrons on metallic hydride surfaces by heavy electrons. *Iranian Journal of Science and Technology, Transactions A: Science*, 47, 995–1002.  
    **Link:** [https://doi.org/10.1007/s40995-023-01437-3](https://doi.org/10.1007/s40995-023-01437-3)

### Supplementary keys (software / UQ traceability)

These `AuthorYear` keys resolve claims in the companion app and `docs/REVIEW_2026/TRACEABILITY_MATRIX.md`:

- **[steinetz2020exp]** → entry 8 above  
- **[pines2020theory]** → entry 9 above  
- **[raiola2002]** → entry 10 above  
- **[huke2008]** Huke, A., Czerski, K., Heide, P. et al. (2008). Enhancement of deuteron-fusion reactions in metals and experimental implications. Phys. Rev. C 78, 015803. doi:10.1103/PhysRevC.78.015803. Inspected CANR overview reports a Li upper bound of 150 eV and no point Ue.  
- **[czerski2023]** → entry 12 above  
- **[miles1993]** → entry 7 above  
- **[takahashi2016]** → entry 20 above  
- **[takahashi2007bosonized]** Takahashi, A. (2007). Fusion rates of bosonized condensates. *Journal of Condensed Matter Nuclear Science*, 1, 106–128. doi:10.70923/001c.72106. (JCMNS volume 1 is 2007.)
- **[takahashi2008langevin]** Takahashi, A., & Yabuuchi, N. (2008). Study on 4D/TSC condensation motion by non-linear Langevin equation. *ACS Symposium Series 998* (Low-Energy Nuclear Reactions Sourcebook, vol. 1), ch. 4, 57–83. doi:10.1021/bk-2008-0998.ch004.
- **[takahashi2009langevin]** Takahashi, A. (2009). The basics of deuteron-cluster dynamics as shown by a Langevin equation. *ACS Symposium Series 1029* (Low-Energy Nuclear Reactions Sourcebook, vol. 2), ch. 11, 193–217. doi:10.1021/bk-2009-1029.ch011.
- **[takahashi2014]** Takahashi, A. (2014). Physics of cold fusion by TSC theory. *Journal of Condensed Matter Nuclear Science*, 13, 565–578. doi:10.70923/001c.72286.
- **[takahashirocha2014]** Takahashi, A., & Rocha, D. (2014). D(H)-cluster Langevin code and some calculated results. *Proceedings of JCF-14*, 113–140.
- **[takahashi2016jcf16]** Takahashi, A. (2016). Chaotic end-state oscillation of 4H/TSC and WS fusion. *Proceedings of JCF16* (Kyoto, 11–12 December 2015), 41–65.
- **[hagelstein2010]** Hagelstein, P. L. (2010). Lattice-induced nuclear excitation and energy release. *Naturwissenschaften*, 97, 345–352.
- **[hagelstein2012]** Hagelstein, P. L. (2012). Phonon-nuclear coupling. *Journal of Condensed Matter Nuclear Science*, 12, 18–40.
- **[hagelstein2015]** Hagelstein, P. L., & Chaudhary, I. U. (2015). Phonon-nuclear coupling for anomalies in condensed matter nuclear science. *Journal of Condensed Matter Nuclear Science*, 16, 46–63.
- **[hagelstein2025]** Hagelstein, P. L. (2025). Relativistic phonon–nuclear coupling / lossy spin-boson reviews (MeV-gap channel).  
- **[guffey2016]** Guffey et al. (2016). Dual-laser / phonon-stimulation heat non-replication. *Journal of Condensed Matter Nuclear Science*, 20. Contested critique; does **not** close EQ-OPEN-MEV-01.  

- **[screeningreview2024]** Electron screening in laboratory nuclear reactions. *Particles*, 7(3), 50. DOI: [10.3390/particles7030050](https://doi.org/10.3390/particles7030050)  
- **[storms2015]** Storms, E. (2015). Efficient production of energy from the LENR effect. *Current Science*, 108(4), 574–577.  
- **[tennfors2013]** Tennfors, E. (2013). On the assumptions for an effective electron mass. *European Physical Journal Plus*, 128, 15. DOI: [10.1140/epjp/i2013-13015-3](https://doi.org/10.1140/epjp/i2013-13015-3)  
- **[mulnix2026]** Mulnix, A. (2026). Structural theory of sonoluminescence via Klein–Gordon / Rayleigh–Plesset harmonic locking. Zenodo. DOI: [10.5281/zenodo.19079074](https://doi.org/10.5281/zenodo.19079074)  
- **[pyyhtia2026]** Pyyhtiä, K., et al. (2026). Investigation of CR-39 damaging mechanisms in electrochemical environments. *Journal of Electroanalytical Chemistry*, 1013, 120104. DOI: [10.1016/j.jelechem.2026.120104](https://doi.org/10.1016/j.jelechem.2026.120104). OA experimental support that HER nanobubble cavitation damages CR-39 and confounds pit=nuclear interpretations; does **not** prove LENR.  
- **[nguyen2026]** Nguyen, T., et al. (2026). Quantum shell structure of proton–neutron pairing. *Nature*. DOI: [10.1038/s41586-026-10616-2](https://doi.org/10.1038/s41586-026-10616-2)  
- **[floquetwkb2026]** Floquet–WKB analysis of lattice confinement fusion under a driven barrier (2026). DOI: [10.14293/PR2199.002776.v1](https://doi.org/10.14293/PR2199.002776.v1)  
- **[parkhomov2018]** Parkhomov, A. G. (2018). Nuclear reactions in LENR: review of experimental results (LENR Academy curated subset).
- **[kadeisvili2013]** Kadeisvili, J. V., Lynch, C., & Yang, Y. (2013). Confirmations of Santilli’s Intermediate Controlled Nuclear Fusion of Deuterium and Carbon Into Nitrogen Without Harmful Radiations. *Open Physical Chemistry Journal*, 5, 17–27. Primary source for the speculative `santilli_icnf` phenomenological stub; does **not** prove LENR.  
  **Link:** [https://www.santilli-foundation.org/docs/ICNF-Conf-2013.pdf](https://www.santilli-foundation.org/docs/ICNF-Conf-2013.pdf)
- **[santilli2007]** Santilli, R. M. (2007). The Novel Controlled Intermediate Nuclear Fusion and its Possible Industrial Realization…. *Journal of Applied Sciences*, 7, 1679–1698. Related-only precursor for `santilli_icnf` v1 — **not modeled**. DOI: [10.3923/jas.2007.1679.1698](https://doi.org/10.3923/jas.2007.1679.1698)
- **[michaelson1977]** Michaelson, H. B. (1977). The work function of the elements and its periodicity. *Journal of Applied Physics*, 48, 4729. Preferred polycrystal Pd/Ni \(W_f\) for liquid-phase thermionic helpers. DOI: [10.1063/1.323539](https://doi.org/10.1063/1.323539)
- **[dubridge1932]** DuBridge, L. A., & Roehr, W. W. (1932). Photoelectric and thermionic properties of palladium. *Physical Review*, 39, 99. Pd Richardson \(A\) anchor for `liquid_phase_pd`. DOI: [10.1103/PhysRev.39.99](https://doi.org/10.1103/PhysRev.39.99)
- **[cagran2006]** Cagran, C., & Pottlacher, G. (2006). Thermophysical Properties of Palladium. *Platinum Metals Review*, 50, 144–149. Pulse-heating melt / liquid Pd thermophysics. DOI: [10.1595/147106706X129079](https://doi.org/10.1595/147106706X129079)
- **[verbruggen1984]** Verbruggen, A. H., et al. (1984). Hall Voltage Induced by Hydrogen Diffusion in Palladium. *Physical Review Letters*, 52, 1625. Hall / direct-force contribution; total electromigration \(Z^*\) ≈1 used as a **model assumption** while \(f_L=0\) (not a total-\(Z^*\) measurement); liquid H/D \(Z^*\) remains GAP. DOI: [10.1103/PhysRevLett.52.1625](https://doi.org/10.1103/PhysRevLett.52.1625)
- **[fox1933]** Fox, G. W., & Bowie, R. M. (1933). A New Method for Determining the Thermionic Work Functions of Metals and Its Application to Nickel. *Physical Review*, 44, 345–348. Ni Richardson \(A \approx 1.38\times10^3\,\mathrm{A\,cm^{-2}\,K^{-2}}\) anchor for `liquid_phase_ni` (solid surface). DOI: [10.1103/PhysRev.44.345](https://doi.org/10.1103/PhysRev.44.345)
- **[ishikawa2004]** Ishikawa, T., Paradis, P.-F., & Saita, Y. (2004). Thermophysical Property Measurements of Molten Nickel Using an Electrostatic Levitation Furnace. *Journal of the Japan Institute of Metals*, 68, 781–786. ESL liquid-Ni density / thermophysics for `liquid_phase_ni` \(T_m\) planning. DOI: [10.2320/jinstmet.68.781](https://doi.org/10.2320/jinstmet.68.781)
- **[rsc_ni]** Royal Society of Chemistry. Periodic Table — Nickel. Elemental \(T_m = 1728\,\mathrm{K}\) anchor for `liquid_phase_ni`. [periodic-table.rsc.org/element/28/nickel](https://periodic-table.rsc.org/element/28/nickel)

### Citation registry (v0.4.4 provenance)

Keys used by equation IR, curated datasets, and theory-module references. A catalog-source-only or unresolved line is not a recovered bibliography. Listing a key does not raise claim_tier or close EQ-OPEN-*.

- **[Assenbaum1987]** Assenbaum, H. J., Langanke, K. and Rolfs, C. (1987). Z. Phys. A 327, 461. IR key spelling retained.
- **[CODATA_rydberg]** CODATA Rydberg-constant anchor used by EQ-RYD-01. Edition year was not recovered in this slice.
- **[Cambridge]** Davidson (2001) Intro. to MHD
- **[Hill]** Sutton & Sherman (1965) Engineering MHD, McGraw-Hill
- **[adr_liquid_phase_pd_ni]** Internal ADR_LIQUID_PHASE_PD_NI reference used by the liquid-phase Pd/Ni helpers. Not a publication.
- **[assenbaum1993]** IR key on EQ-PRED-02. No Assenbaum 1993 bibliography line was found in the paper, traceability matrix, or module references. Left unresolved.
- **[berlinguette2019]** Berlinguette, C. P. et al. (2019). Revisiting the cold case of cold fusion. Nature 570, 45-51. doi:10.1038/s41586-019-1256-6
- **[brenner_sbsl_rev_mod_phys_2002]** Brenner, Hilgenfeldt and Lohse, Rev. Mod. Phys. 74, 425 (2002). Citation string already used by collapse_calculated_bounds.
- **[brillouin2012]** Godes, R., George, R., Tanzella, F. and McKubre, M. (2014). Controlled Electron Capture and the Path toward Commercialization. JCMNS 13, 127-137. doi:10.70923/001c.72246. ICCF-17 2012. Percent excess, not catalog 8 W.
- **[bush1991]** Bush B.F. et al. (1991) J. Electroanal. Chem. 304, 271
- **[cagran2006]** Cagran, C. and Pottlacher, G. (2006). Thermophysical Properties of Palladium. Platinum Metals Rev. 50, 144-149. doi:10.1595/147106706X129079
- **[casimir1948]** Casimir, H. B. G. (1948). Proc. K. Ned. Akad. Wet. 51, 793.
- **[caughlan1988]** Caughlan & Fowler (1988) At. Data Nucl. Data Tables 40, 283
- **[celani2019]** Catalog source string: Celani et al., JCMNS 29 (2019) 52-74. A fuller bibliography was not recovered in this slice.
- **[chubb1990]** Chubb T.A. & Chubb S.R. (1990) Fusion Technology 17, 710
- **[chubb1994]** Chubb S.R. & Chubb T.A. (1994) Trans. Am. Nucl. Soc. 71, 302
- **[chubb2004]** Catalog source string: Chubb & Chubb, Fusion Technology. Inspected ICCF-11 paper: T.A. Chubb, I. Bloch Ions, Condensed Matter Nuclear Science, 665-677 (2006), https://www.lenr-canr.org/acrobat/ChubbTAiblochions.pdf. Proceedings DOI was not assigned to this catalog row.
- **[chubb2005]** Chubb S.R. (2005) Proc. ICCF-11, 646
- **[cleanplanet2018]** Catalog source string: Clean Planet Inc.. A fuller bibliography was not recovered in this slice.
- **[conservation]** Model conservation note on EQ-WH-PART-02. Not a publication.
- **[czerski2022]** Czerski et al., Phys. Rev. C 106, L011601 (2022)
- **[czerski2024a]** Czerski et al., Observation of Thermal Deuteron-Deuteron Fusion in Ion Tracks, arXiv:2409.02112
- **[czerski2026]** Thulichery et al., Zakopane 2026 / ICCF-27 thermal-spike talks
- **[davidson2001]** Davidson P.A. (2001) An Intro. to MHD, Cambridge Univ. Press
- **[degroot1962]** de Groot S.R. & Mazur P. (1962) Non-Equilibrium Thermodynamics
- **[delgiudice1998]** Del Giudice & Preparata (1998), J. Biol. Phys. 24, 121-137
- **[delgiudice2005]** Del Giudice E. et al. (2005), Electromagnetic Biology and Medicine
- **[deninno1995]** Catalog source string: De Ninno et al., ENEA. Inspected ICCF-5 Bertalot, De Ninno et al. paper is Pd electrolysis and has no DOI; it was not assigned as the catalog Ti-D heat row.
- **[driven_beam_mh_null]** LENR_SIM F08 honesty null. Synthetic catalog record, not a publication.
- **[dubridge1932]** DuBridge, L. A. and Roehr, W. W. (1932). Photoelectric and thermionic properties of palladium. Phys. Rev. 39, 99. doi:10.1103/PhysRev.39.99
- **[flannigan_suslick_nature_2005]** Flannigan and Suslick, Nature 2005, emission-band anchor named in collapse_calculated_bounds. Title and pages were not recovered in this slice.
- **[fleischmann1989]** Fleischmann, M. and Pons, S. (1989). Electrochemically induced nuclear fusion of deuterium. J. Electroanal. Chem. 261, 301-308. doi:10.1016/0022-0728(89)80006-3
- **[focardi1994]** Focardi S. et al. (1994) Proc. ICCF-4, EPRI TR-104188
- **[fomitchevzamilov2024]** Fomitchev-Zamilov, M. (2024). Observation of neutron emission during acoustic cavitation of deuterated titanium powder. Sci. Rep. 14, 11517. doi:10.1038/s41598-024-62055-6. Peak neutron rate in excess of 6500 CPM. Author: spallation not ruled out. Detector-only.
- **[fomitchevzamilov2024a]** Fomitchev-Zamilov, M. (2024-05-29). Critical Review of Bin-Juine Huang et al. Paper. Maximus Energy. Methodology critique of Huang 2024, not a measured heat value and not a veto.
- **[focardi1998]** Focardi S. & Piantelli F. (1998) Nuovo Cimento A 111, 1233
- **[fox1933]** Fox, G. W., & Bowie, R. M. (1933). A New Method for Determining the Thermionic Work Functions of Metals and Its Application to Nickel. *Physical Review*, 44, 345–348. Ni Richardson \(A \approx 1.38\times10^3\,\mathrm{A\,cm^{-2}\,K^{-2}}\) anchor for `liquid_phase_ni` (solid surface). DOI: [10.1103/PhysRev.44.345](https://doi.org/10.1103/PhysRev.44.345)
- **[gamow1928]** Gamow, G. (1928). Z. Phys. 51, 204.
- **[groot1962]** de Groot S.R. & Mazur P. (1962) Non-Equilibrium Thermodynamics
- **[guffey2016]** Guffey, M. J., Tang, Y. and King, P. J. (2016). Attempted Replication of Excess Heat in the Letts Dual-laser Experiment. JCMNS 20, 1-28. doi:10.70923/001c.72403. Average excess 6.1 +/- 21.6 mW. Does not close EQ-OPEN-MEV-01.
- **[hagelstein2010]** Hagelstein, P. L. (2010). Lattice-induced nuclear excitation and energy release. Naturwissenschaften 97, 345-352. Cited by hagelstein_phonon.
- **[hagelstein2010a]** Legacy module phonon_coupling_legacy cites Hagelstein P.L. (2010) J. Cond. Mat. Nucl. Phys. 3, 41. The inspected JCMNS 3 (2010) 41-49 article at that location is Hagelstein, Secondary Neutron Yield in the Presence of Energetic Alpha Particles in PdD, doi:10.70923/001c.72119. That article is not the Naturwissenschaften phonon paper cited as hagelstein2010. The legacy module text was not retargeted.
- **[hagelstein2012]** Hagelstein P.L. (2012) J. Condensed Matter Nucl. Sci. 12, 18
- **[hagelstein2015]** Hagelstein P.L. & Chaudhary I.U. (2015) JCMNS 16, 46
- **[hagelstein2025]** Hagelstein phonon-coupling / lossy spin-boson key used by IR and hagelstein_phonon. The catalog row hagelstein-phonon-2010 still carries this key; its catalog source is ICCF-15, and no single ICCF-15 replacement was selected.
- **[hartmann1937]** Hartmann J. (1937) Kgl. Danske Videnskab. Mat.-Fys. Medd. 15(6)
- **[heisenberg_euler_1936]** Heisenberg-Euler effective Lagrangian, named in bubble_lattice_interaction. The key year is 1936; a fuller bibliographic line was not recovered in this slice.
- **[higashizono2009]** Higashizono Y. et al. (2009) Proc. ICCF-15, 435
- **[holmlid2013]** Holmlid, L. (2013). Direct observation of particles >10 MeV/u from ultra-dense deuterium. arXiv:1302.2781.
- **[holmlid2015]** Holmlid, L. (2015). Neutral multi-MeV/u particles from laser-induced processes. Catalogued as arXiv:1508.01332 in holmlid_udh.
- **[huang2024]** Huang, B.-J. et al. (2024). Water can trigger nuclear reaction to produce energy and isotope gases. Sci. Rep. 14, 214. doi:10.1038/s41598-023-50824-8. Editor note 5 January 2024: conclusions under criticism. Contested EMP. Not Miles 4He.
- **[huba2003]** Huba J.D. (2003) Space Sci. Rev. 107, 175–190 — Hall MHD
- **[hylenr2026]** Catalog source string: ICCF-27 presentation; 22 Sep 2026 press. A fuller bibliography was not recovered in this slice.
- **[ichimaru1993]** Ichimaru S. (1993), Rev. Mod. Phys. 65, 255
- **[ishikawa2004]** Ishikawa, T., Paradis, P.-F. and Saita, Y. (2004). Thermophysical Property Measurements of Molten Nickel Using an Electrostatic Levitation Furnace. J. Jpn. Inst. Met. 68, 781-786. doi:10.2320/jinstmet.68.781
- **[iwamura2002]** Iwamura, Y. et al. (2002). Elemental analysis of Pd complexes: effects of D2 gas permeation. Jpn. J. Appl. Phys. 41, 4642. doi:10.1143/JJAP.41.4642. This key remains on iwamura-sr-mo-2006 because the ICCF-12 source named on that row was not uniquely identified.
- **[iwamura2004]** Iwamura Y. et al. (2004) Proc. ICCF-11, 339
- **[kadeisvili2013]** Kadeisvili, J. V., Lynch, C., & Yang, Y. (2013). Confirmations of Santilli’s Intermediate Controlled Nuclear Fusion of Deuterium and Carbon Into Nitrogen Without Harmful Radiations. *Open Physical Chemistry Journal*, 5, 17–27. Primary source for the speculative `santilli_icnf` phenomenological stub; does **not** prove LENR.
- **[kasagi2026]** Kasagi, J. et al. (2026). Radiation calorimetry of NiCu multilayer films. J. Condensed Matter Nucl. Sci. 41, 62-72. doi:10.70923/001c.163335
- **[kim2009]** Kim, Y. E. (2009). Theory of Bose-Einstein condensation mechanism for deuteron-induced nuclear reactions. Naturwissenschaften 96, 803-811.
- **[kim2012]** Kim Y.E. & Ward T.E. (2012) JCMNS 6, 101
- **[kim2013]** Kim Y.E. (2013) J. Condensed Matter Nucl. Sci. 13, 265
- **[klimchitskaya2009]** Klimchitskaya G.L. et al. (2009), Rev. Mod. Phys. 81, 1827
- **[larsenwidom2008]** Larsen L. & Widom A. (2008) arXiv:0709.3905
- **[letts2003]** Letts D. & Cravens D. (2003) Proc. ICCF-10, 159
- **[letts2006]** Letts D. (2006) Proc. ICCF-12, 159
- **[letts2009]** Letts D. & Hagelstein P.L. (2009) Proc. ICCF-14, 265
- **[lifshitz1956]** Lifshitz E.M. (1956), Sov. Phys. JETP 2, 73
- **[lindemuth1983]** Lindemuth & Kirkpatrick (1983) Nucl. Fusion 23, 263
- **[matsumoto1992]** Matsumoto T. (1992) Fusion Technology 22, 164
- **[matsumoto1995]** Matsumoto T. (1995) Fusion Technology 27, 235
- **[matsumoto1999]** Matsumoto T. collected Nattoh / ENR / ENC papers (1989–1999)
- **[matsumoto2000]** Matsumoto T. (2000) J. New Energy 5(1), 23
- **[mckubre1998]** McKubre, M. C. H. and Tanzella, F. L. (1998). Materials issues of loading deuterium into palladium and the association with excess heat production. Proc. ICCF-7, Vancouver, 230.
- **[mckubre2000]** IR key on EQ-PRED-02. No McKubre 2000 bibliography line was found in the paper, traceability matrix, or module references. Left unresolved.
- **[mckubre2008]** McKubre, M. C. H. (2008). The importance of replication. ICCF-14. This key does not name the P13/P14 1992 row; no replacement key was assigned.
- **[michaelson1977]** Michaelson, H. B. (1977). The work function of the elements and its periodicity. *Journal of Applied Physics*, 48, 4729. Preferred polycrystal Pd/Ni \(W_f\) for liquid-phase thermionic helpers. DOI: [10.1063/1.323539](https://doi.org/10.1063/1.323539)
- **[miles1993]** Miles M.H. et al. (1993) J. Electroanal. Chem. 346, 99
- **[miles2000]** Miles M.H. (2000) Proc. ICCF-8, 105
- **[miles_calorimetric_error_followon]** Miles metal-flask anomalous-effects follow-on, CANR MilesManomalouse.pdf, author-stated calorimetric error +/-0.020 W. Not the miles1993 peak-episode uncertainty.
- **[mit1989replication]** Albagli, D. et al. (1990). Measurement and analysis of neutron and gamma-ray emission rates, other fusion products, and power in electrochemical cells having Pd cathodes. J. Fusion Energy 9, 133-148. doi:10.1007/BF02627578. Abstract reports no excess power. Catalog 2.0 W was not recovered.
- **[mosierboss2009]** Mosier-Boss, P. A. et al. (2009). Triple tracks in CR-39 as the result of Pd-D co-deposition. Naturwissenschaften 96, 135-142. doi:10.1007/s00114-008-0449-x. This key does not identify the SPAWAR DPF 2009 technical report; no replacement key was assigned.
- **[moss_ion_ceiling_jasa_1996]** Moss et al., JASA 1996, peak ion temperature anchor named in collapse_calculated_bounds. Title and pages were not recovered in this slice.
- **[natcommun2026subkev]** Enhanced nuclear fusion in the sub-keV energy regime. Nature Communications (2026). doi:10.1038/s41467-026-74421-1
- **[nature2025loading]** Electrochemical loading enhances deuterium fusion rates in a metal target. Nature (2025). doi:10.1038/s41586-025-09042-7
- **[nuclear_mass_tables]** Nuclear mass-table anchor used by EQ-QDD-01. Specific compilation year was not recovered in this slice.
- **[paper_2_4]** This manuscript, section 2.4.
- **[paper_5A_1]** This manuscript, section 5A.1.
- **[paper_5A_2]** This manuscript, section 5A.2.
- **[paper_5A_3]** This manuscript, section 5A.3.
- **[paper_5A_4]** This manuscript, section 5A.4.
- **[paper_5A_5]** This manuscript, section 5A.5.
- **[parkhomov2018]** Parkhomov, A. G. (2018). Nuclear reactions in LENR: review of experimental results (LENR Academy curated subset).
- **[parkin2004]** Parkin & Pudritz (2004) astro-ph/0410075
- **[pdg_fermi_constant]** PDG Fermi-constant anchor used by EQ-EC-GF-01. Edition year was not recovered in this slice.
- **[piantelli2012]** Piantelli F. (2012) Patent WO2012147045A1
- **[plesset1949]** Plesset M.S. (1949) J. Appl. Mech. 16, 277–282
- **[pouquet1976]** Pouquet A. et al. (1976) J. Fluid Mech. 77, 321
- **[preparata1991]** Preparata G. (1991) QED Coherence in Matter, World Scientific
- **[preparata1995]** Preparata G. (1995) QED Coherence in Matter, World Scientific
- **[pyyhtia2026]** Pyyhtiä, K., et al. (2026). Investigation of CR-39 damaging mechanisms in electrochemical environments. *Journal of Electroanalytical Chemistry*, 1013, 120104. DOI: [10.1016/j.jelechem.2026.120104](https://doi.org/10.1016/j.jelechem.2026.120104). OA experimental support that HER nanobubble cavitation damages CR-39 and confounds pit=nuclear interpretations; does **not** prove LENR.
- **[raiola2002]** Raiola, F. et al. (2002). Electron screening in d(d,p)t for deuterated metals. Eur. Phys. J. A 13, 377-382. doi:10.1007/s10050-002-8766-5
- **[raiola2002b]** Raiola, F. et al. (2002). Electron screening in d(d,p)t for deuterated metals and the periodic table. Phys. Lett. B 547, 193-199. doi:10.1016/S0370-2693(02)02774-0. Table 1 metal Ue values. Distinct from raiola2002.
- **[rayleigh1917]** Rayleigh, Lord (1917) Philos. Mag. 34, 94–98
- **[rsc_ni]** Royal Society of Chemistry Periodic Table, Nickel. Elemental melting point 1728 K anchor named by liquid_phase_ni. https://periodic-table.rsc.org/element/28/nickel
- **[safire2020]** Catalog source string: SAFIRE Project. A fuller bibliography was not recovered in this slice.
- **[santilli2007]** Santilli, R. M. (2007). The Novel Controlled Intermediate Nuclear Fusion and its Possible Industrial Realization…. *Journal of Applied Sciences*, 7, 1679–1698. Related-only precursor for `santilli_icnf` v1 — **not modeled**. DOI: [10.3923/jas.2007.1679.1698](https://doi.org/10.3923/jas.2007.1679.1698)
- **[schwinger_cold_fusion]** Schwinger J. Cold Fusion: A Hypothesis. LENR-CANR acrobat/SchwingerJcoldfusion.pdf. Paper bibliography entry 24.
- **[schwinger_neal]** Schwinger J. Nuclear Energy in an Atomic Lattice. LENR-CANR acrobat/SchwingerJnuclearene.pdf.
- **[screening]** Ichimaru (1993) Rev. Mod. Phys. 65
- **[shercliff1953]** Shercliff J.A. (1953) Proc. Camb. Phil. Soc. 49, 136
- **[shoulders1991]** Shoulders K. (1991) EVOs / charge clusters (phenomenological reports). Phenomenological stub only.
- **[shoulders1996]** Shoulders K. & Shoulders S. (1996) observations of charge clusters
- **[steinetz2020exp]** Steinetz, B. M. et al. (2020). Novel nuclear reactions observed in bremsstrahlung-irradiated deuterated metals. Phys. Rev. C 101, 044610. doi:10.1103/PhysRevC.101.044610
- **[storms2007]** Storms E. (2007) The Science of Low Energy Nuclear Reaction, World Scientific
- **[storms2012]** Storms E. (2012) JCMNS 9 — An Explanation of LENR
- **[storms2013]** Storms E. (2013) JCMNS 11 — Role of Voids
- **[storms2014]** Storms E. (2014) The Explanation of LENR, Infinite Energy Press
- **[storms2026]** Storms E. (2026) JCMNS 41 — New and Improved Understanding
- **[swartz2006]** Swartz M. (2006) Proc. ICCF-11, 335
- **[swartz2015]** Swartz M. & Hagelstein P.L. (2015) JCMNS 15, 66
- **[swartz2021]** Swartz M. (2021) JCMNS 33, 1
- **[takahashi2011]** Takahashi A. (2011) JCMNS 4 — Progress in Condensed Cluster Fusion Theory
- **[takahashi2016]** Takahashi A. (2016) JCMNS 19, 298
- **[takahashi2026]** Takahashi A. (2026) 4HTSC WS Fusion Theory in brief view
- **[takahashi2026brief]** Takahashi A. (2026) 4HTSC WS Fusion Theory in brief view
- **[taleyarkhan2002]** Taleyarkhan, R. P. et al. (2002). Evidence for nuclear emissions during acoustic cavitation. Science 295, 1868-1873. doi:10.1126/science.1067589. Contested anchor, not proof.
- **[tennfors2013]** Tennfors, E. (2013). On the assumptions for an effective electron mass. Eur. Phys. J. Plus 128, 15. doi:10.1140/epjp/i2013-13015-3
- **[valat2026]** Catalog source string: ICCF-27 Session 5. A fuller bibliography was not recovered in this slice.
- **[verbruggen1984]** Verbruggen, A. H., et al. (1984). Hall Voltage Induced by Hydrogen Diffusion in Palladium. *Physical Review Letters*, 52, 1625. Hall / direct-force contribution; total electromigration \(Z^*\) ≈1 used as a **model assumption** while \(f_L=0\) (not a total-\(Z^*\) measurement); liquid H/D \(Z^*\) remains GAP. DOI: [10.1103/PhysRevLett.52.1625](https://doi.org/10.1103/PhysRevLett.52.1625)
- **[vysotskii2001]** Vysotskii V.I. et al. (2001) Ann. Fond. L. de Broglie 26, 475
- **[vysotskii2009]** Vysotskii V.I. & Kornilova A.A. (2009) Nuclear Fusion in Biological Systems
- **[vysotskii2013]** Vysotskii V.I. & Kornilova A.A. (2013) Eur. Phys. J. A 49, 99
- **[wentzel1926]** Wentzel G. (1926), Z. Phys. 38, 518 (WKB)
- **[widomlarsen2006]** Widom, A. and Larsen, L. (2006). Ultra low momentum neutron catalyzed nuclear reactions on metallic hydride surfaces. Eur. Phys. J. C 46, 107. doi:10.1140/epjc/s2006-02479-8. arXiv:nucl-th/0608059.
- **[widomlarsen2007]** Widom A. & Larsen L. (2007) arXiv:nucl-th/0608059v2
- **[xu2013]** NACRE II — Xu et al. (2013) Nucl. Phys. A 918, 61–169
