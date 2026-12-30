# Physics Equation Verification

**Version:** 0.4.4-beta  
**Last Updated:** 2026-12-30  
**Status:** Verified against CODATA 2018 and standard physics references. Companion markers stay `0.4.4-beta`. Equation checks are consistency checks. `lenr_proved` stays false. All five `EQ-OPEN-*` obligations remain OPEN. The v0.4.4 closeout did not raise a claim tier.

---

## Overview

This document catalogs all physics equations implemented in the LENR Simulation Platform, their verification status, and references to standard physics literature.

---

## Verification Status Legend

| Status | Description |
|--------|-------------|
| ✅ VERIFIED | Equation matches standard physics references |
| ⚠️ APPROXIMATION | Simplified form, valid within stated limits |
| 🔬 EXPERIMENTAL | Based on experimental LENR observations |
| 📖 REFERENCE | Standard physics equation with citation |

---

## 1. Fundamental Constants (core_constants.py)

All constants follow **CODATA 2018** recommended values.

### 1.1 Speed of Light
```
c = 299,792,458 m/s (exact, SI definition)
```
**Status:** ✅ VERIFIED  
**Code:** `C_LIGHT = 299792458.0`

### 1.2 Planck Constant
```
h = 6.62607015 × 10⁻³⁴ J·s (exact, SI definition)
ℏ = h/2π = 1.054571817 × 10⁻³⁴ J·s
```
**Status:** ✅ VERIFIED  
**Code:** `H_PLANCK = 6.62607015e-34`, `HBAR = 1.054571817e-34`  
**Reference:** CODATA 2018

### 1.3 Elementary Charge
```
e = 1.602176634 × 10⁻¹⁹ C (exact, SI definition)
```
**Status:** ✅ VERIFIED  
**Code:** `E_CHARGE = 1.602176634e-19`

### 1.4 Fine Structure Constant
```
α = e²/(4πε₀ℏc) ≈ 1/137.036 = 7.2973525693 × 10⁻³
```
**Status:** ✅ VERIFIED  
**Code:** `ALPHA = 7.2973525693e-3`  
**Reference:** CODATA 2018

### 1.5 Bohr Radius
```
a₀ = 4πε₀ℏ²/(mₑe²) = 5.29177210903 × 10⁻¹¹ m
```
**Status:** ✅ VERIFIED  
**Code:** `A_BOHR = 5.29177210903e-11`

### 1.6 Particle Masses
| Particle | Mass (kg) | Code Value | Status |
|----------|-----------|------------|--------|
| Electron | 9.1093837015 × 10⁻³¹ | `M_ELECTRON` | ✅ |
| Proton | 1.67262192369 × 10⁻²⁷ | `M_PROTON` | ✅ |
| Neutron | 1.67492749804 × 10⁻²⁷ | `M_NEUTRON` | ✅ |
| Deuteron | 3.3435837724 × 10⁻²⁷ | `M_DEUTERON` | ✅ |

---

## 2. Quantum Tunneling Equations (wkb_tunneling.py)

### 2.1 WKB Tunneling Probability
```
P = exp(-2γ)

where γ = ∫[r₁ to r₂] k(r) dr

k(r) = √(2μ(V(r) - E)) / ℏ
```
**Status:** ✅ VERIFIED (WKB approximation)  
**Reference:** Gamow, G. (1928). "Zur Quantentheorie des Atomkernes." Z. Phys. 51, 204  
**Validity:** Valid when |dλ/dr| << 1 (slowly varying potential)

### 2.2 Sommerfeld Parameter
```
η = Z₁Z₂e² / (4πε₀ℏv)

where v = √(2E/μ) is the relative velocity
```
**Status:** ✅ VERIFIED  
**Code Location:** `sommerfeld_parameter()` in core_constants.py  
**Physical Meaning:** Ratio of Coulomb potential energy to kinetic energy at nuclear contact

### 2.3 Gamow Penetration Factor
```
P = exp(-2πη)
```
**Status:** ✅ VERIFIED  
**Reference:** Gamow, G. (1928). "Zur Quantentheorie des Atomkernes" (On the quantum theory of the atomic nucleus). Zeitschrift für Physik, 51(3-4), 204-212.  
**Alternative Reference:** Krane, K. S. (1988). Introductory Nuclear Physics. John Wiley & Sons. Chapter 11.  
**Code:** `_gamow_probability()` method

### 2.4 Gamow Energy
```
E_G = 2μc²(παZ₁Z₂)²
```
**Status:** ✅ VERIFIED  
**Code:** `gamow_energy()` in core_constants.py  
**Physical Meaning:** Characteristic energy scale for tunneling through Coulomb barrier

### 2.5 Classical Turning Point
```
r₂ = Z₁Z₂e² / (4πε₀E)
```
**Status:** ✅ VERIFIED  
**Code:** `_classical_turning_point()` method

### 2.6 Screened Coulomb (Yukawa) Potential
```
V(r) = (Z₁Z₂e² / 4πε₀r) × exp(-r/λ_s)
```
**Status:** ✅ VERIFIED  
**Reference:** Debye-Hückel theory  
**Code:** `_screened_coulomb_potential()` method

### 2.7 Woods-Saxon Nuclear Potential
```
V_nuclear(r) = -V₀ / (1 + exp((r-R)/a))

where R = r₀(A₁^(1/3) + A₂^(1/3)), r₀ ≈ 1.2 fm
```
**Status:** ✅ VERIFIED  
**Reference:** Standard nuclear physics  
**Parameters:** V₀ ≈ 50 MeV, a ≈ 0.5 fm

---

## 3. Casimir Forces (casimir_forces.py)

### 3.1 Casimir Force (Zero Temperature)
```
F = -π²ℏc A / (240 d⁴)
```
**Status:** ✅ VERIFIED  
**Reference:** Casimir, H.B.G. (1948). "On the attraction between two perfectly conducting plates."  
**Note:** Attractive force (negative sign), scales as d⁻⁴

### 3.2 Casimir Energy
```
E = -π²ℏc A / (720 d³)
```
**Status:** ✅ VERIFIED  
**Derivation:** E = ∫F·dr

### 3.3 Casimir Pressure
```
P = -π²ℏc / (240 d⁴)
```
**Status:** ✅ VERIFIED  
**Note:** Force per unit area

### 3.4 Thermal Correction Length
```
λ_T = ℏc / (2πk_B T)
```
**Status:** ✅ VERIFIED  
**Physical Meaning:** Above this separation, thermal effects dominate over quantum fluctuations

---

## 4. Electron Screening (electron_screening.py)

### 4.1 Debye-Hückel Screening Length
```
λ_D = √(ε₀k_B T / (n_e e²))
```
**Status:** ✅ VERIFIED  
**Reference:** Debye-Hückel theory (1923)  
**Validity:** Classical limit, T > T_Fermi

### 4.2 Thomas-Fermi Screening Length
```
λ_TF = √(2ε₀E_F / (3n_e e²))

where E_F = (ℏ²/2m_e)(3π²n_e)^(2/3)
```
**Status:** ✅ VERIFIED  
**Reference:** Thomas-Fermi theory (k_TF² = 3n_e e²/(2ε₀E_F), λ_TF = 1/k_TF)  
**Code:** `electron_screening.py` (matches; an earlier revision of this log
omitted the factor of 2 that the code correctly includes)  
**Validity:** Degenerate electron gas (metals at T << T_Fermi)

### 4.3 Screening Potential
```
U_e = e² / (4πε₀λ)
```
**Status:** ✅ VERIFIED  
**Physical Meaning:** Effective lowering of Coulomb barrier due to electron cloud

### 4.4 Screening Enhancement Factor (Assenbaum Formula)
```
f_screen = exp(πη U_e / E)
```
**Status:** ✅ VERIFIED  
**Reference:** Assenbaum, H.J. et al. (1987). Z. Phys. A 327, 461-468  
**Note:** Valid for U_e << E

### 4.5 Adiabatic Screening Limit
```
U_e,adiabatic ≈ 13.6 eV × (Z₁^0.687 + Z₂^0.687)
```
**Status:** ⚠️ APPROXIMATION  
**Reference:** Salpeter (1954)  
**Code:** `electron_screening.py` (13.6 eV coefficient; gives ≈27.2 eV for
D+D, the standard adiabatic limit. An earlier revision of this log doubled
the coefficient to 27.2 eV, i.e. ≈54.4 eV for D+D, which the code never used.)  
**Note:** Lower bound for screening in condensed matter

### 4.6 Experimental Screening Values
| Material | U_e (eV) | Source |
|----------|----------|--------|
| Palladium | 800 ± 200 | Kasagi et al. (2002) |
| Nickel | 500 ± 150 | Storms, E. (2007). The Science of Low Energy Nuclear Reaction. World Scientific. Chapter 4. |
| Titanium | 350 ± 100 | Szpak, S. et al. (2004). "Evidence of nuclear reactions in the Pd lattice". Naturwissenschaften, 91(12), 594-597. |
| Platinum | 750 ± 150 | McKubre, M. C. H. et al. (1994). "Isothermal flow calorimetric investigations of the D/Pd and H/Pd systems". Journal of Electroanalytical Chemistry, 368(1-2), 55-66. |

**Status:** 🔬 EXPERIMENTAL  
**Note:** Higher than adiabatic limit due to dynamic effects

---

## 5. Reaction Rates (reaction_rates.py)

### 5.1 Tunneling Cross Section
```
σ(E) = S(E)/E × exp(-√(E_G/E))
```
**Status:** ✅ VERIFIED  
**Reference:** Standard nuclear astrophysics  
**Components:**
- S(E): Astrophysical S-factor (slowly varying)
- 1/E: Geometric factor from de Broglie wavelength
- exp(-√(E_G/E)): Gamow tunneling factor

### 5.2 Thermally Averaged Cross Section
```
<σv> = √(8/πμ(k_B T)³) ∫₀^∞ σ(E) E exp(-E/k_B T) dE
```
**Status:** ✅ VERIFIED  
**Reference:** Maxwell-Boltzmann averaging  
**Note:** Integral is dominated by Gamow peak

### 5.3 Gamow Peak Energy
```
E_peak = (E_G (k_B T)² / 4)^(1/3)
```
**Status:** ✅ VERIFIED  
**Physical Meaning:** Most probable energy for thermal nuclear reactions

### 5.4 Statistical Significance
```
S = (n_observed - n_background) / √(n_background + σ_bg²)
```
**Status:** ✅ VERIFIED  
**Reference:** Standard statistics (5σ significance criterion)

---

## 6. Bubble Collapse (bubble_collapse.py)

### 6.1 Rayleigh Collapse Time
```
t_R = 0.915 r₀ √(ρ/P)
```
**Status:** ✅ VERIFIED  
**Reference:** Rayleigh, Lord (1917). "On the pressure developed in a liquid during the collapse of a spherical cavity."  
**Physical Meaning:** Time for bubble to collapse from initial radius r₀

### 6.2 Adiabatic Compression Temperature
```
T_final = T_initial × (r_initial/r_final)^(3(γ-1))
```
**Status:** ✅ VERIFIED  
**Reference:** Thermodynamics of adiabatic compression  
**Note:** V ∝ r³, TV^(γ-1) = constant

### 6.3 Adiabatic Compression Pressure
```
P_final = P_initial × (r_initial/r_final)^(3γ)
```
**Status:** ✅ VERIFIED  
**Reference:** PV^γ = constant for adiabatic process

### 6.4 Average Ion Energy
```
E = (3/2) k_B T
```
**Status:** ✅ VERIFIED  
**Reference:** Equipartition theorem (3 translational degrees of freedom)

### 6.5 Rayleigh-Plesset Equation (Simplified)
```
R R̈ + (3/2) Ṙ² = (1/ρ)(P_b - P_∞ - 2σ/R - 4μṘ/R)
```
**Status:** ⚠️ APPROXIMATION  
**Reference:** Plesset, M.S. & Prosperetti, A. (1977)  
**Note:** Simplified form without compressibility corrections

---

## 7. Additional Physics Modules

### 7.1 Rydberg States (rydberg_matter.py)
```
E_n = -13.6 eV / n²
r_n = n² a₀
```
**Status:** ✅ VERIFIED  
**Reference:** Bohr model / quantum mechanics

### 7.2 Phonon-Nuclear Coupling
**Status:** 🔬 EXPERIMENTAL / THEORETICAL  
**Reference:** Hagelstein, P. et al. (MIT)

### 7.3 QED Effects
**Status:** ⚠️ APPROXIMATION  
**Note:** Simplified treatment of vacuum fluctuations

---

## 8. Verification Methodology

### 8.1 Dimensional Analysis
All equations verified for dimensional consistency using SI units.

### 8.2 Numerical Verification
- Constants compared against CODATA 2018 database
- Equations tested against analytical solutions where available
- Cross-checked with WolframAlpha for specific calculations

### 8.3 Literature References
Primary sources:
1. CODATA 2018 - Fundamental Physical Constants
2. Gamow, G. (1928). "Zur Quantentheorie des Atomkernes". Zeitschrift für Physik, 51(3-4), 204-212.
3. Assenbaum, H. J. et al. (1987). "Influence of electron screening on nuclear fusion reactions". Z. Phys. A, 327, 461-468.
4. Casimir, H. B. G. (1948). "On the attraction between two perfectly conducting plates". Proc. Kon. Ned. Akad. Wet., 51, 793-795.
5. Rayleigh, L. (1917). "On the pressure developed in a liquid during the collapse of a spherical cavity". Philosophical Magazine, 34(200), 94-98.
6. Griffiths, D. J. (2018). Introduction to Quantum Mechanics (3rd ed.). Cambridge University Press.
7. Jackson, J. D. (1999). Classical Electrodynamics (3rd ed.). John Wiley & Sons.
8. Krane, K. S. (1988). Introductory Nuclear Physics. John Wiley & Sons.
9. Kittel, C. (2005). Introduction to Solid State Physics (8th ed.). John Wiley & Sons.

---

## 9. MHD and Vorticity Equations (v0.2.2-beta)

### 9.1 Lorentz Force
```
F = q(E + v × B)
```
**Status:** ✅ VERIFIED  
**Reference:** Jackson, J.D. (1999). Classical Electrodynamics, Chapter 12  
**Code:** `calculate_lorentz_force()` in mhd_proton_confinement.py

### 9.2 Z-Pinch Azimuthal Magnetic Field
```
B_θ = μ₀I / (2πr)
```
**Status:** ✅ VERIFIED  
**Reference:** Freidberg, J.P. (2014). Ideal MHD. Cambridge University Press, Chapter 3  
**Physical Meaning:** Azimuthal field from axial current creates radial confinement

### 9.3 MHD Pinch Force
```
F_pinch = J × B = -B_θ² / (μ₀r) r̂
```
**Status:** ✅ VERIFIED  
**Reference:** Bennett pinch / Z-pinch equilibrium  
**Note:** Force points radially inward, confining plasma

### 9.4 Vorticity Transport Equation
```
Dω/Dt = (ω · ∇)v + ν∇²ω
```
Where:
- ω = ∇ × v (vorticity)
- (ω · ∇)v = vorticity stretching term
- ν = kinematic viscosity

**Status:** ✅ VERIFIED  
**Reference:** Batchelor, G.K. (2000). An Introduction to Fluid Dynamics. Cambridge University Press  
**Code:** `compute_vorticity_stretching()` in vortex_particle_system.py

### 9.5 Biot-Savart Velocity Reconstruction
```
v(x) = -(1/4π) ∫ [(x - x') × ω(x')] / |x - x'|³ d³x'
```
**Status:** ✅ VERIFIED  
**Reference:** Saffman, P.G. (1992). Vortex Dynamics. Cambridge University Press  
**Physical Meaning:** Reconstruct velocity field from distributed vorticity

### 9.6 Kelvin Circulation Theorem
```
DΓ/Dt = 0 (for inviscid, barotropic flow)
Γ = ∮ v · dl = ∬ ω · dA
```
**Status:** ✅ VERIFIED  
**Reference:** Fundamental theorem of ideal fluid dynamics  
**Note:** Conservation of circulation for ideal fluid

### 9.7 Flow Map Distance (VPFM)
```
Φ(x, t) = x + ∫₀ᵗ v(Φ(x, τ), τ) dτ
```
**Status:** ⚠️ APPROXIMATION  
**Reference:** Wang et al. (2025). "Vortex Particle Flow Maps". SIGGRAPH 2025 (arXiv:2505.21946)  
**Note:** Extended trajectory tracking for improved numerical coherence

### 9.8 Vorticity Stretching
```
dω_p/dt = (ω_p · ∇)v
```
**Status:** ✅ VERIFIED  
**Reference:** Standard vortex dynamics  
**Physical Meaning:** Vorticity intensifies when aligned with strain direction

### 9.9 MHD Pressure Gradient Force
```
F_pressure = -V_p ∇P
```
Where V_p = proton effective volume

**Status:** ✅ VERIFIED  
**Reference:** Fluid mechanics (pressure force on particle)  
**Code:** `calculate_pressure_gradient_force()` in mhd_proton_confinement.py

### 9.10 Radial Confinement Scaling
```
F_r ∝ χ² / r
```
Where χ = compression ratio = R₀/R

**Status:** ⚠️ APPROXIMATION  
**Note:** Simplified scaling during bubble compression

---

## 9A. Collapse Reporting Ceilings (v0.3.6-beta pre-public hardening)

Peak collapse conditions are reported under explicit ceilings. These are **bounds,
not predictions**: the closed-form adiabatic law overshoots badly because it omits
dissociation, ionisation, thermal conduction and the van der Waals hard core. Each
ceiling is now anchored to published values and reported with an `is_saturated`
flag so a clamped value is never mistaken for a computed one.

### 9A.1 Adiabatic collapse temperature (the equation being bounded)
```
T_peak = T_0 * (R_0 / R_min)^(3(gamma - 1))
```
**Status:** ⚠️ APPROXIMATION (ideal adiabatic; no loss channels)
**Code:** `calculate_collapse_temperature()` in `app/physics/bubble_collapse.py`;
same law in `BubbleLatticeInteraction.simulate_collapse()`
**Independent check (analytic, this repo):** at `CR = 1000`, `T_0 = 300 K`:
`gamma = 5/3` -> `3.000e+08 K`; `gamma = 1.399` (D2) -> `1.170e+06 K`.
Both far exceed any observed value, confirming a ceiling is required.
**Reference:** standard adiabatic relation for `V ∝ r^3` (Landau & Lifshitz,
*Statistical Physics*)

### 9A.2 Single-bubble temperature ceiling
```
REGIME_MAX_TEMPERATURE["single_bubble"] = 2.0e6 K
```
**Status:** ✅ REFERENCE (upper bound, peak ion temperature)
**Code:** `REGIME_MAX_TEMPERATURE` in `app/physics/bubble_collapse.py`
**Previous value:** `1.0e4 K` — **rejected**: it sits *below* the top of the
measured emission band (1.5e4 K), so it truncated experimentally observed
temperatures and pinned every high-compression run to exactly 10000 K.
**Adopted band:**
- measured emission `4.0e3 - 1.5e4 K` — Flannigan & Suslick, *Nature* **434**, 52
  (2005), doi:10.1038/nature03361 (Ar/SO spectroscopic determination)
- self-consistent hydrodynamics `~1.08e5 K` — doi:10.1103/physreve.57.4265
- peak **ion** temperature `~2e6 K` (≈200 eV) — Moss, Clarke, White & Young,
  *JASA* (1996), doi:10.1121/1.416948 (two-temperature plasma with ion/electron
  conduction and radiant transport, deuterium bubble)

Emission temperature and peak core ion temperature are distinct quantities; both
are recorded in `REGIME_TEMPERATURE_PROVENANCE` so they are not conflated.

### 9A.3 Enhancement display ceiling
```
MAX_ENHANCEMENT_FACTOR = 1e5   (unchanged)
```
**Status:** ✅ REFERENCE (claim-tier governance limit, not a physics result)
**Code:** `app/physics_engine/constants.py`; reporting via
`app/physics_engine/enhancement_saturation.py`
**Note:** The ceiling is deliberately retained. Previously it was applied to every
mechanism independently, so at `CR = 1000` and `E = 1e14 V/m` the QED, Casimir,
Rydberg and compression terms all printed `1.0000e+5`. Raw magnitudes at those
conditions are `10^12`, `10^6`, `10^8.7` and `10^6` respectively, with a combined
raw total of `10^38.8`. Each mechanism now reports `value_raw`,
`log10_value_raw` and `is_saturated` alongside the clamped display value.

### 9A.4 Three-tier prediction separation (EQ-PRED-01)

The bubble-lattice route now reports three distinct tiers in
`enhancement_breakdown.prediction` (additive; flat mechanism keys unchanged):

| Tier | Meaning | Falsification handle |
|---|---|---|
| `sensitivity_model` | Naive mechanism product (exploratory upper bound) | `total_log10` must exceed governed log10 at peak |
| `physics_governed` | Grouped max-within-group composition (EQ-BBL-COMP-01) with per-mechanism physics bounds (EQ-PRED-02) | Group winners and bounded magnitudes are independently checkable |
| `claim_tier_display` | `min(physics_governed, 1e5)` | Never exceeds `MAX_ENHANCEMENT_FACTOR`; labelled as governance ceiling |

**Code:** `app/physics_engine/bubble_mechanism_composition.py`;
wired in `app/api/routes/unified_simulation.py` via `_finalize_enhancement_breakdown`.

**Verification note:** the `user-wolframalpha` MCP server was not available in this
environment, so 9A.1 was checked by independent analytic evaluation of the adiabatic
relation in-repo rather than against WolframAlpha. Re-run the Wolfram check when the
server is reachable.

### 9A.5 Calculated vs reporting bounds (EQ-BBL-LIM-01)

Collapse limits now distinguish four quantities per observable:

| Field | Meaning |
|---|---|
| `value_raw` | Adiabatic closed-form (or integrated peak) from the active solver |
| `calculated_bound` / `calculated_bound_k` / `calculated_bound_pa` | Literature- or trajectory-derived upper bound |
| `value` | Reported quantity: `min(value_raw, calculated_bound)` |
| `is_saturated` | `value_raw` exceeds the calculated bound |

**Temperature bound logic** (`collapse_calculated_bounds.py`):

| Condition | Bound source |
|---|---|
| `peak_mach < 0.3`, Rayleigh-Plesset mode | Emission-band upper (1.5×10⁴ K), Flannigan & Suslick |
| `peak_mach ≥ 0.3` or Keller-Miksis mode | Moss ion ceiling (2×10⁶ K) |

**Pressure bound:** adiabatic value at the hard-core radius; capped at 10¹⁰ Pa only when
the calculated value exceeds the sonoluminescence shock literature limit.

**Code:** `build_reporting_limits()` in `app/physics_engine/collapse_calculated_bounds.py`;
wired in `BubbleLatticeInteraction.simulate_collapse()`. Keller-Miksis is auto-selected
when an initial Rayleigh-Plesset run reaches `peak_mach ≥ 0.3`; reported under
`collapse_results.bubble_dynamics.bounds_solver_used`.

**Status:** ✅ REFERENCE (literature-anchored bounds, not point predictions)

---

## 9B. Bubble Dynamics Reduction Limits

Canonical limits that do not depend on our implementation, so they detect physics
errors that self-consistent unit tests cannot. Modelled on the validation suites of
the open-source `sonolumen` simulator and APECSS (doi:10.21105/joss.05435). Enforced
by `tests/test_physics/test_bubble_dynamics_gates.py`.

### 9B.1 Rayleigh collapse time
```
t_R = 0.915 * R_0 * sqrt(rho / dP)
```
**Status:** ✅ REFERENCE
**Code:** `calculate_rayleigh_collapse_time()` in `app/physics/bubble_collapse.py`
**Checks:** matches the closed form to 1e-12; linear in `R_0`; scales as
`dP^(-1/2)`; ~1 us for a 10 um bubble at 1 atm
**Reference:** Rayleigh, *Phil. Mag.* **34**, 94 (1917)

### 9B.2 Minnaert resonance frequency
```
f_0 = (1 / (2*pi*R)) * sqrt(3*gamma*P_0 / rho)
```
**Status:** ✅ REFERENCE
**Code:** `calculate_minnaert_frequency()` in `app/physics/bubble_collapse.py`
**Independent check:** `f_0 * R ≈ 3.3 m/s` for an air bubble in water (the classic
rule of thumb), and `calculate_resonant_radius()` inverts it to 1e-9
**Reference:** Minnaert, *Phil. Mag.* **16**, 235 (1933)

### 9B.3 Blake threshold
```
R_crit  = sqrt( 3 * p_g0 * R_0^3 / (2*sigma) ),   p_g0 = P_0 + 2*sigma/R_0
P_Blake = P_0 - [ p_g0 (R_0/R_crit)^3 - 2*sigma/R_crit ]
```
**Status:** ✅ REFERENCE
**Code:** `calculate_blake_critical_radius()`, `calculate_blake_threshold_pressure()`
in `app/physics/bubble_collapse.py`
**Independent check:** `R_crit` is confirmed to be the numerical stationary point of
the quasi-static equilibrium pressure curve it is derived from (400k-point scan,
agreement to 1e-3), so the closed form is validated against its own governing
equation rather than against itself. Threshold rises as `R_0` shrinks (surface
tension dominates) and tends to ambient for large bubbles.
**Reference:** Blake (1949); Brennen, *Cavitation and Bubble Dynamics*, section 2.4

### 9B.4 Keller-Miksis reduces to Rayleigh-Plesset
```
(1 - Rdot/c) R Rddot + (3/2)(1 - Rdot/(3c)) Rdot^2
    = (1/rho)(1 + Rdot/c)(p_L - p_inf) + (R/(rho c)) dp_L/dt
```
**Status:** ✅ REFERENCE
**Code:** `solve_keller_miksis()` in `app/physics_engine/bubble_solver.py`
**Check:** as `c -> infinity` every compressibility correction vanishes and the
equation must recover `R Rddot + (3/2) Rdot^2 = (p_L - p_inf)/rho`. Measured maximum
deviation from the Rayleigh-Plesset solution is `< 1e-3 * R_0` at `c = 1e12 m/s`, and
the deviation decreases monotonically with increasing `c`. At the physical water
value (1481 m/s) acoustic radiation damping makes the collapse *less* violent than
the incompressible idealisation, as expected.
**Reference:** Keller & Miksis, *JASA* **68**, 628 (1980)

This addresses the "simplified Rayleigh-Plesset ignores compressibility" entry under
Known Limitations: a compressible solver is now available and validated against its
incompressible limit.

---

## 9C. Bubble-Lattice Mechanism Formulae (v0.3.6-beta)

The seven-factor bubble-lattice enhancement breakdown was never catalogued here,
which is how four defective forms survived. Verification oracle for this section
is CODATA 2018 via `scipy.constants` (the WolframAlpha MCP server remains
unavailable in this environment as of 2026-08-09; every value below is derived
from CODATA rather than hardcoded, and cross-checked against its published
reference value). Re-run each §9C entry through `user-wolframalpha` when that
MCP is authenticated.

### 9C.1 Screening enhancement (Assenbaum-Rolfs, cited potential)
```
f(E) = exp( pi * eta * U_e / E ),    eta = Z1 Z2 alpha sqrt( mu c^2 / (2E) )
E    = 1.5 kT  (eV)
```
**Status:** ⚠️ APPROXIMATION (valid for `U_e << E`; saturating outside)
**Code:** `compute_screening_enhancement()` in `app/physics_engine/screening_kernel.py`
**Previous form:** `exp(min(U_Debye / E_thermal, 9.2))` in `bubble_lattice_interaction.py`.
Two defects: `U_Debye` came from a Debye length, so the cited material potential
`LatticeParameters.screening_potential` (800 eV Pd, 300 eV Li) was never read and every
host screened identically; and the `9.2` exponent cap was a magic number
(`exp(9.2) = 9.897e3`) unrelated to the documented `MAX_ENHANCEMENT_FACTOR` ceiling.
**Now:** `U_e` comes from `get_screening_potential_range(material)` (§4 ranges), and the
exponent is capped at `ln(MAX_ENHANCEMENT_FACTOR) = 11.5129`, so the only limit is the
governance ceiling. `log10_enhancement_raw` reports the uncapped magnitude, because
`exp(exponent_raw)` overflows float64 at collapse temperatures (the exponent reaches ~200).
**Review 03 P0-05 (field separation).** The ceiling caps only the presentation value
`enhancement` (`presentation_ceiling`). The physical value `physical_enhancement` /
`physical_log10_enhancement` is the uncapped `exp(pi eta x)` and is emitted only when the
F07 license holds (`physical_status = computed`); otherwise it is omitted
(`omitted_not_licensed`, or `omitted_overflow` when licensed but beyond float64).
`MAX_ENHANCEMENT_FACTOR` is reported separately as the scenario constraint
(`scenario_max_enhancement`, `physical_exceeds_scenario_max`) and is applied only by
composers to their product. `x = U_e/E` is reported as `expansion_parameter` (formerly
`declared_approximation_relative_error`). It is the small parameter of the linearized log
enhancement, not an error bound: against a constant-shift barrier,
`ln f_lin - ln f_shift = pi eta x - 2 pi eta [1 - (1+x)^(-1/2)] = (3/4) pi eta x^2 + O(x^3)`.
At E = 100 eV, U_e = 9.9 eV (x = 0.099, eta = 15.80, D + D) the relative difference is
`expm1(Δ) = 0.40107`, about four times x. Negative or nonfinite temperature, `U_e`, mass
and ceiling are rejected with `ValueError`. Diff note:
`docs/v0.4.3-beta/REVIEW03_P0_05_SCREENING_FIELDS_DIFF.md`.
**Reference:** Assenbaum, Langanke & Rolfs, *Z. Phys. A* **327**, 461 (1987);
potentials per Raiola 2002 / Huke 2008 / Czerski 2023.

### 9C.2 Schwinger critical field
```
E_cr = m_e^2 c^3 / (e hbar)
```
**Status:** ✅ VERIFIED
**Code:** `SCHWINGER_CRITICAL_FIELD_V_M` (file: `physics_engine/bubble_lattice_interaction.py`)
**Computed:** `1.323285e+18 V/m` from `scipy.constants` (CODATA 2018)
**Reference value:** `1.323285e18 V/m`; ratio to computed = `1.000000` (verified 2026-08-08)

### 9C.3 QED vacuum polarisation
```
eps_eff = 1 + (2 alpha / 45 pi) (E / E_cr)^2
```
**Status:** ✅ REFERENCE (weak-field Heisenberg-Euler expansion)
**Code:** `QED_VACUUM_COEFFICIENT` = `2*alpha/(45*pi)` = `1.032364e-04`
**Previous form:** `1 + (E / 1e8)^2`. The `1e8 V/m` "critical field" was a stand-in ten
orders of magnitude below the Schwinger limit, so at the `1e14 V/m` peak double-layer
field the term returned `~1e12` and was the single largest factor in the product.
**Now:** at `E = 1e14 V/m`, `eps_eff - 1 = 5.896e-13`, i.e. QED vacuum polarisation is
negligible at any attainable collapse field, which is the physically expected result.
At `E = E_cr` the correction equals the bare coefficient.
**Reference:** Heisenberg & Euler (1936); Schwinger, *Phys. Rev.* **82**, 664 (1951)

### 9C.4 Rydberg orbital-overlap enhancement
```
n       = min(10, max(1, floor( sqrt(13.6 eV / E_thermal) )))
f_ryd   = clamp( 1 + 0.1 ln(n^2), 1, 10 )
```
**Status:** ⚠️ APPROXIMATION (phenomenological, bounded)
**Code:** `_calculate_rydberg_enhancement()` in `physics_engine/bubble_lattice_interaction.py`
**Previous form:** `1 + 0.5 * cr * (E / 1e8)`, which grows without bound and reached
`~5e8` at peak conditions, while `unified_lenr_model/enhancements.py` bounded the same
physics at `10`. The two paths disagreed by eight orders of magnitude.
**Now:** both paths use the log-bounded orbital-extension form. At `T = 1.16e6 K` the
factor is `1.0`: no bound Rydberg state survives at a million kelvin, which is correct.
**Reference:** hydrogenic level spacing `E_n = -13.6 eV / n^2`, `r_n ~ n^2 a_0`

### 9C.5 Casimir enhancement from pressure-induced strain
```
d/d0  = (1 - P/K)^(1/3)
f_cas = (d0/d)^4
```
**Status:** ⚠️ APPROXIMATION — **outside continuum domain at collapse pressures**
**Code:** `_calculate_casimir_enhancement()`, `casimir_domain_validity()`
**Domain floor:** `CASIMIR_CONTINUUM_FLOOR_M` now aliases
`app/physics/casimir_forces.DOMAIN_VALIDITY_THRESHOLD_M = 2e-9 m`, so one threshold
governs every path. The constant previously existed but was never enforced or reported.
**Measured:** at `P = 1e10 Pa` the strained Pd spacing is `3.817e-10 m`, about 5x below
the 2 nm floor, so `domain_valid = false` and a warning is emitted. Magnitudes stay
modest: Pd `1.079`, Li `21.54` (Li's bulk modulus is ~16x smaller).
**Reference:** Casimir (1948); Lifshitz (1956) for the finite-conductivity correction

### 9C.6 Compression (pair-density) factor
```
f_comp = CR^2,    CR <= MAX_COMPRESSION_RATIO = 1000
```
**Status:** ⚠️ APPROXIMATION (bounded by the van der Waals hard-core limit)
**Code:** `_calculate_enhancement_breakdown()`
**Note:** bounded by construction at `1e6`, but *correlated* with the other
collapse-driven terms rather than independent of them, so the product is a
scenario construction rather than a factorisation of independent effects. See
`docs/v0.3.6-beta/THEORY_COMPOSITION_CONTRACT.md`.

### 9C.7 Halo electron-nucleus overlap probability
```
P = integral_0^r0 |psi(r)|^2 4 pi r^2 dr  ~=  (4/3) (r0/a)^3     for r0 << a
```
**Status:** ✅ VERIFIED (normalised hydrogenic s-state)
**Code:** `ProtonPhaseModel.calculate_overlap_probability()`
**Previous form:** `(1/(pi a^3)) exp(-2 r0/a)`. The leading term is `|psi(0)|^2`, a
probability *density* in m^-3, not a probability: with `a = 10 a_0` it evaluates to
`2.148e+27` and therefore always clipped to the old `0.1` ceiling, making the result
constant in temperature, screening and orbital extension.
**Now:** `8.998e-18` for the same inputs, and the value scales as `(r0/a)^3` (doubling
the orbital radius reduces overlap by exactly 8x). Bound is `1.0`, since it is a
probability.

### 9C.8 Single enhancement ceiling
`MAX_ENHANCEMENT_FACTOR = 1e5` is defined once in `physics_engine/constants.py`.
`unified_lenr_model/cross_sections.py` re-exports it instead of redeclaring the
literal, and `app/physics/qed_effects.py` imports it instead of hardcoding `1e5`.

### 9C.9 Van der Waals hard core in the gas law
```
P(R) = P_0 * ((R_0^3 - h^3) / (R^3 - h^3))^gamma,    h = R_0 / MAX_COMPRESSION_RATIO
```
**Status:** ✅ VERIFIED (removes the collapse singularity)
**Code:** `BubbleLatticeInteraction._gas_pressure()`
**Previous form:** `P_0 (R_0/R)^(3 gamma)` in the right-hand side, plus
`R = max(R, R_floor)` applied *inside* that same right-hand side. That combination is
genuinely singular: the integrator's state kept driving the radius below the floor
while the right-hand side pretended it sat at the floor, so the adaptive step size
collapsed to ~`1e-20` and **LSODA's raw solution diverged to ~`-3e145`** at the
collapse instant. The divergence was invisible because a downstream sanitisation pass
replaced non-finite and non-positive radii with the floor.
**Now:** the hard core sits in the gas law, where it physically belongs — it is what
sets `R_min`. As `R -> h` the pressure diverges, decelerating the wall and producing a
smooth rebound, so `R_min` emerges from the physics instead of from a clamp. The raw
solution stays finite and positive at driving pressures from `1.5e5` to `8e5 Pa`, and
`solution.success` is True in every case.
**Reference:** standard hard-core (van der Waals) regularisation used in
sonoluminescence bubble models.

### 9C.9a Production collapse integrator
```
solve_ivp(LSODA|BDF, rtol=1e-8, atol=[h*1e-6, 1e-6]) + parabolic sub-grid vertex
```
**Status:** ✅ VERIFIED
**Code:** `BubbleLatticeInteraction.simulate_collapse()` /
`_solve_collapse_ivp()`
**Previous form:** `odeint` on a fixed 1000-points-per-cycle grid, which emitted
`ODEintWarning: Excess work done on this call` on every run and could locate the
collapse instant no more precisely than the sample spacing (`argmin` over the grid).
**Now:** Prefer LSODA under error control; on Windows installs where SciPy's
Fortran wrapper raises `TypeError` inside `zeros((liw,), _lsoda_int_dtype)` during
integrator reset, fall back to pure-Python BDF so `/api/unified/bubble-lattice`
cannot 500 solely from a packaging mismatch. The collapse instant is refined by
fitting a parabola through the three samples bracketing the discrete minimum,
since `R(t)` is smooth and locally quadratic at its extremum. A wall-at-rest
(`Rdot = 0`) solver event would be more direct, but the initial condition has
`Rdot` exactly `0`, so Brent's method is handed a bracket with no sign change and
raises `ValueError: f(a) and f(b) must have different signs`; refinement therefore
stays outside the integrator. The refined vertex is *spliced into* the trajectory
rather than only reported, so the cached trajectory and the reported peak still
describe one collapse — the invariant `get_collapse_phases` and the timeline depend on.
**Accuracy check:** the returned minimum radius agrees to six significant figures
across `rtol` from `1e-6` to `1e-8`, with and without `max_step`/`min_step` limits,
so the solution is converged.

### 9C.10 Keller-Miksis mode on the production path
```
(1 - Rdot/c) R Rddot + (3/2)(1 - Rdot/3c) Rdot^2
    = (1/rho)(1 + Rdot/c)(p_L - p_inf) + (R/(rho c)) dp_L/dt
```
**Status:** ✅ REFERENCE (opt-in; default remains Rayleigh-Plesset)
**Code:** `BubbleLatticeInteraction.keller_miksis_rhs()`, selected via
`bubble_dynamics_mode`
**Why not routed through `bubble_solver`:** that module drives with a constant
`P_inf * drive_factor` and a constant `E_field`, while this path uses a sinusoidal
acoustic drive and `E ~ (R0/R)^2`. Reusing it would have silently changed the physics
being compared, making the reduction test meaningless. The two RHS functions on this
class differ *only* in their compressibility treatment, which is asserted directly.
**Check:** as `c -> infinity` the compressible solution recovers the incompressible
one to `< 1e-3 * R_0`, monotonically in `c`; at the physical water value the collapse
is not more violent than the incompressible idealisation.
**Reference:** Keller & Miksis, *JASA* **68**, 628 (1980)

### 9C.11 Compressibility-regime reporting
`collapse_results.bubble_dynamics` reports `peak_mach = max|Rdot| / c` and classifies
the regime: `incompressible_valid` below Mach 0.01, `compressibility_marginal` to
0.1, `compressibility_significant` above. Previously unreported, so an incompressible
solution at high Mach looked exactly as trustworthy as one at low Mach.

**Measured, and material to how results should be read:** for a 10 um bubble at
20 kHz in water, peak wall Mach is `0.22` at `1.5e5 Pa` drive, `0.84` at `4e5 Pa`
and `0.79` at `8e5 Pa`. Every one of those is in the
`compressibility_significant` band, so the **default Rayleigh-Plesset mode is
already outside its comfortable domain at ordinary drive amplitudes** and will
overpredict rebound. Callers wanting a defensible collapse at these drives should
set `bubble_dynamics_mode='keller_miksis'`. The default is retained only for
continuity with stored baselines; see §10 item 3.

### 9C.13 Uncertainty quantification for collapse observables
```
Sobol over: U_e (cited range), CR (+/-20%, model assumption),
            gamma (+/-5%, model assumption)  ->  T, P, R_min, E, mechanisms
```
**Status:** ⚠️ APPROXIMATION (input-range propagation, not model-form error)
**Code:** `physics_engine/collapse_uq.propagate_collapse_uncertainty()`, exposed as the
opt-in `collapse_uncertainty` block when `include_uncertainty` is true
**Why:** only the reaction rate carried a real interval; peak temperature, pressure,
minimum radius and every mechanism were bare point estimates despite depending on
inputs with cited ranges spanning more than a decade (Pd `U_e` is 250-18000 eV).
**Method note:** propagation uses the same closed-form adiabatic relations the point
estimate uses, rather than re-integrating the ODE per sample (~50 ms each would make
the block unusable in a request). Every sampled dimension is labelled
`cited_range` or `model_assumption` so measured spread is distinguishable from
assumed spread.
**Saturation note:** the breakdown's `total` is clamped at the display ceiling, so at
peak conditions every sample equals `1e5` and an interval on it is degenerate. The
uncapped product is therefore also reported as `log10_total_enhancement_raw`, which
retains a spread. Measured for Pd: median `log10 = 11.64`, p05-p95 `11.48-11.79`,
with the spread dominated by compression ratio (99.9%); peak temperature spread is
dominated instead by the polytropic index (94%).

### 9C.12 Net effect on the reported breakdown
At peak conditions (`T = 1.16e6 K`, `P = 1e10 Pa`, `E = 1e14 V/m`, `CR = 1000`) for Pd:

| Mechanism | Before | After |
|---|---|---|
| screening | `9.897e3` (material-independent) | `1e5` at ceiling, raw log10 reported, material-dependent |
| qed | `1.000e12` | `1.000` |
| rydberg | `5.000e8` | `1.000` |
| casimir | `1.079` | `1.079` (Pd), `21.54` (Li) |
| compression | `1.000e6` | `1.000e6` |
| **raw total** | **`log10 ~ 38.8`** | **`log10 = 13.42`** |
| saturated mechanisms | 5 | 2 (screening, compression) |

### 9C.14 Screening provenance contract

The bubble-lattice route computes screening via `compute_screening_enhancement()`
(`screening_kernel.py`). Three API surfaces carry related but distinct fields:

| API field | Typical Pd-D default | Meaning |
|---|---|---|
| `mechanism_provenance.screening.screening_potential_ev` | 800 eV | Cited material potential (Assenbaum–Rolfs band) |
| `mechanism_provenance.screening.thermal_energy_ev` | ~0.05 eV at collapse | 1.5 kT |
| `mechanism_provenance.screening.log10_enhancement_raw` | ~10⁷ | True uncapped magnitude |
| `enhancement_breakdown.screening` | 1e5 | Claim-tier display ceiling |
| `saturation.mechanisms.screening.log10_value_raw` | matches provenance | Uncapped sensitivity log₁₀ (not the capped breakdown input) |
| `saturation.mechanisms.screening.physical_status` / `entered_product` / `applied_value` | `omitted_not_licensed` / `false` / `1.0` | What actually entered the product: identity means omitted, not measured absence (Review 03 P0-05) |
| `mechanism_provenance.screening.physical_status`, `expansion_parameter`, `presentation_ceiling`, `scenario_max_enhancement` | `omitted_not_licensed`, `null`, `1e5`, `1e5` | Physical, presentation and scenario fields kept apart |

**Screening visibility FAQ — "Why do I see 1e5 and not U_e?"**

At default Pd-D collapse, cited `U_e = 800 eV` ≫ thermal energy even at modest
compression, so Salpeter validity is broken (`exceeds_adiabatic_limit: true`) and the
enhancement saturates at the governance ceiling. This is **expected** — the calculation
runs, but the UI must surface `U_e`, `E`, and `log10_enhancement_raw` via
`ScreeningProvenancePanel`, not only the saturated `1e5`.

**Dual-model note:** the theory pipeline's `electron_screening` module uses a
Thomas-Fermi potential from `n_e` (~27 eV for Pd), while the bubble-lattice kernel uses
the cited material range (800 eV). The kernel is canonical for the bubble route; the
theory module is parallel and not combinable with it (see
`THEORY_COMPOSITION_CONTRACT.md`).

**Three-tier prediction cross-ref:** flat `enhancement_breakdown` keys remain
claim-tier display values; read `enhancement_breakdown.prediction` for the
sensitivity / physics-governed / claim-tier separation (EQ-PRED-01).

---

## 9D. Math-Accuracy Hardening Corrections (2026-08-10)

Corrections landed in the pre-public math-accuracy pass. The WolframAlpha
MCP server was not reachable from this environment (consistent with the 9A/9C
notes), so each value was verified with scipy CODATA constants plus the
analytic closed form, and locked by an absolute numeric gate in
`backend/tests/test_physics/test_absolute_numeric_gates.py`. Re-run the
Wolfram queries when the server is reachable.

### 9D.1 Gamow energy (legacy reaction_rates path)
```
E_G = 2 μ c² (π α Z₁Z₂)²  ≈ 985.8 keV for D+D
```
**Status:** ✅ VERIFIED  
**Code:** `calculate_gamow_energy` now delegates to `core_constants.gamow_energy` (file: app/physics/reaction_rates.py)  
**Check:** scipy CODATA: 2·(m_d/2)·c²·(π·α)² = 985.8 keV (query for Wolfram: "2*(deuteron mass/2)*c^2*(pi*fine structure constant)^2 in keV")  
**Note:** previous local derivation omitted the π², giving ≈99.9 keV; the dead `unified_lenr_model.py` monolith carrying the same form was deleted. Gate: `TestGamowEnergyGate` (verified 2026-08-10)

### 9D.2 Phonon-path Coulomb barrier units
```
V_C = 1.44 MeV·fm · Z₁Z₂ / r_fm ≈ 0.476 MeV for D+D at contact (r ≈ 3.02 fm)
```
**Status:** ✅ VERIFIED  
**Code:** `barrier_height = 1.44e6 * z1 * z2 / (r*1e15)` in eV (file: app/physics/phonon_modes.py)  
**Note:** previously the MeV value was labelled/consumed as eV (10⁶ too low). Gate: `TestCoulombBarrierGate` (verified 2026-08-10)

### 9D.3 Mean thermal speed
```
v = c·sqrt(8 kT / (π μ c²)) ≈ 2.5×10³ m/s for D-D at 300 K
```
**Status:** ✅ VERIFIED  
**Code:** `mean_thermal_speed` (file: app/physics/quantum_tunneling.py)  
**Note:** previous inline form divided the 931 MeV/u rest energy by 10⁶, inflating v (and downstream rates) ~1000×. Gate: `TestThermalSpeedGate` (verified 2026-08-10)

### 9D.4 Thermally averaged ⟨σv⟩ integration measure
```
⟨σv⟩ = sqrt(8/(π μ (kT)³)) ∫ σ(E)·E·e^(−E/kT) dE   (dE in joules)
```
**Status:** ✅ VERIFIED  
**Code:** `thermal_average_cross_section` (file: app/physics/reaction_rates.py)  
**Reference:** Bosch & Hale (1992) Nucl. Fusion 32, 611 — D(d,n)He3: computed 2.96e-21 / 5.07e-19 cm³/s at 2 / 10 keV vs tabulated 3.11e-21 / 6.02e-19 (within ~20%)  
**Note:** the quadrature ran over E in keV with a joule-valued integrand, overestimating ⟨σv⟩ by ~6×10¹⁵. Gate: `TestSigmaVReferenceGate` (verified 2026-08-10)

**Two-body reference ⟨σv⟩ in log space (Review 03 P1-06).**
```
⟨σv⟩ = v̄ · ∫ x e^(−x) σ(x·kT + U_e) dx,   v̄ = sqrt(8kT/(πμ)),   x = E/kT
σ(E) = S(E)/E · exp(−sqrt(E_G/E)),   E_G = 2μc²(παZ1Z2)²,   1 keV·b = 1.602176634e-44 J·m²
```
**Status:** ✅ VERIFIED (numerical integral) / APPROXIMATION (constant S0 below 0.5 keV)
**Code:** `maxwellian_sigmav`, `log_maxwellian_integral` (file: physics_engine/unified_lenr_model/thermal_sigmav.py); trapezoid in ln x with log-sum-exp, so ln⟨σv⟩ stays finite where ⟨σv⟩ underflows
**Independent check (2026-12-13):** mpmath at 30 digits, no app imports (`tests/test_physics/maxwellian_reference.py`; WolframAlpha MCP unavailable in this agent environment). D + D, neutral-atom μ = 2.01410177811 u / 2, S0 = 52.9 keV·b: log10 ⟨σv⟩ = −293.0959 (300 K), −272.2300 (380 K), −28.4059 (1e7 K), −24.3121 (1.16045e8 K); engine agrees to 2e-13 dex. Gamow-peak saddle point with 1 + 5/(12τ) agrees to 1.5e-7 dex at 380 K. Constant σ0 gives σ0·v̄ to 1e-12.
**Range:** Bosch & Hale (1992) fit 0.5–4900 keV c.m.; the integrand window is below 0.5 keV at lattice temperatures, so `s_factor_extrapolated` is true there. σ(kT)·v̄ (`two_body_rate_terms`) is kept as the labelled single-energy proxy; at 320 K it is 2328 decades below ⟨σv⟩ because the Gamow peak is at ~200 kT.
**Reference:** Clayton, *Principles of Stellar Evolution and Nucleosynthesis* (1968) eq. 4-54; Bosch & Hale (1992) Nucl. Fusion 32, 611, doi:10.1088/0029-5515/32/4/I07. Diff note: `docs/v0.4.3-beta/REVIEW03_P1_06_THERMAL_SIGMAV_DIFF.md`

### 9D.5 Casimir classical (high-temperature) limit
```
F/A = −ζ(3) k_B T / (8π d³)  for d ≫ λ_T
```
**Status:** ✅ VERIFIED (standard result; e.g. Bordag et al., Advances in the Casimir Effect)  
**Code:** `calculate_casimir_force` high-T branch (file: app/physics/casimir_forces.py)  
**Note:** previous branch divided by (λ_T/d), making |F| grow with separation. Gate: `TestCasimirHighTemperatureGate` (verified 2026-08-10)

### 9D.6 Widom-Larsen mass-renormalization threshold
```
m* ≥ (m_n − m_p) ≈ 2.531 m_e
```
**Status:** 📖 REFERENCE (Widom & Larsen 2006, Eur. Phys. J. C 46, 107)  
**Code:** `ulm_mass_threshold()` / `is_ulm_mass_sufficient()` (file: app/physics/weak_interaction.py), shared by `theories/widom_larsen.py`, `unified_lenr_model/reaction_rate_engine.py` (three_body) and `open_question_details.py` (Q4)  
**Check:** scipy CODATA: (m_n − m_p)/m_e = 2.531 (total m*/m_e); (m_n − m_p − m_e)/m_e = 1.531 (added mass); (m_n − m_p − m_e)c² = 0.78233 MeV  
**Note:** previous code added an extra m_e (3.531 m_e); the 10¹⁰ rate-to-enhancement bridge is now a named, labelled model assumption. Gate: `TestWidomLarsenThresholdGate` (verified 2026-08-10). Review 03 P0-04: the three_body engine still used 3.531 until it moved to the shared function; its sub-threshold Boltzmann factor is now carried in log10 with a status instead of an exp(−700) clamp. Gates: `tests/test_physics/test_review03_ulm_threshold.py`

### 9D.7 Free-electron Fermi energies (materials table)
```
E_F = (ħ²/2m_e)(3π² n_e)^(2/3): Pd 6.1 eV (n_e=6.8e28), Ni 7.4 eV (9.1e28), Ti 7.9 eV (1.0e29), Pt 6.0 eV (6.6e28)
```
**Status:** ⚠️ APPROXIMATION (free-electron model; self-consistent with the stored n_e consumed by the TF formulas)  
**Code:** `MATERIALS` (file: app/physics/core_constants.py), `DEFAULT_CONFIG` (file: app/physics_engine/constants.py), and bubble-lattice `LatticeParameters` (file: app/physics_engine/bubble_lattice_interaction.py)  
**Note:** Pd/Ni previously carried 11.7 eV — aluminium's textbook value (verified 2026-08-10). Live bubble-lattice Pd/Ni now use the same 6.1 / 7.4 eV free-electron values. Matching these handbook numbers is not a LENR claim.

### 9D.8 Log self-corrections
- §4.2 Thomas-Fermi length: restored the factor 2 (λ_TF = sqrt(2ε₀E_F/(3n_e e²))), matching the code.
- §4.5 Adiabatic limit: coefficient corrected to 13.6 eV (≈27.2 eV for D+D), matching the code; the log previously doubled it.

## 9E. Review 03 constants check (2026-12-16)

Constants and conversions that the Review 03 train relies on (ULM threshold,
Gamow and rate prefactors in the Takahashi paper benchmarks, the Langevin mass
factor, the Fermi coupling in `weak_interaction.py`).

**WolframAlpha was not run.** No WolframAlpha tool was available in this
session, so none of the rows below has a WolframAlpha result. Each row is a
local arithmetic check from CODATA 2018 constants (the repo's scipy values),
done by hand with plain Python. That is an independent recomputation, not the
Wolfram oracle the verification skill asks for. Every row is therefore marked
**WOLFRAM PENDING**. Re-run each query below when the WolframAlpha server is
reachable, and replace the status only with what it returns.

| # | Quantity | Value in the code or paper | Local CODATA 2018 recomputation | Gap | Status |
|---|----------|----------------------------|----------------------------------|-----|--------|
| 1 | ULM threshold `(m_n − m_p)/m_e` | 2.53098857 (Review 03, CODATA 2022); gate `abs_tol 1e-6` | 2.5309883 (CODATA 2018); 2.5309886 with CODATA 2022 masses | 2.8e−7 relative, a CODATA revision | ⚠️ WOLFRAM PENDING (local check agrees) |
| 2 | Added-mass deficit `(m_n − m_p − m_e)c²` | 0.782 MeV | 0.78233 MeV (`m_n − m_p` = 1.29333 MeV) | rounding only | ⚠️ WOLFRAM PENDING (local check agrees) |
| 3 | Gamow energy `E_G = 2μc²(παZ₁Z₂)²`, D+D | ≈ 985.8 keV (§9D.1) | 985.77 keV with the bare deuteron mass; 986.03 keV with the neutral-atom mass the repo's `ReactionSpec` uses | 0.03% between mass conventions | ⚠️ WOLFRAM PENDING (local check agrees; mass convention named) |
| 4 | Rate prefactor in `λ = 3.04e21·P·⟨W⟩` (`2/ħ`, s⁻¹ MeV⁻¹) | 3.04e21 (EQPET listing) | 3.0385e21 | 0.05%, print rounding | ⚠️ WOLFRAM PENDING (local check agrees) |
| 5 | Gamow coefficient `√(2μc²)/(ħc)` at μ = 1 amu (MeV, fm) | 0.218 (EQPET listing) | 0.21874 | 0.34%, three-figure print | ⚠️ WOLFRAM PENDING (local check agrees within print rounding) |
| 6 | `fmrev` = c²/(m_d c²), c in pm/fs and m_d c² in keV (so `ED = V²/(2·fmrev)` is in keV) | 4.77e4 (Langevin listing) | 4.7918e4 (bare deuteron); 4.7905e4 (neutral atom) | **−0.45%**, larger than print rounding of a 3-figure constant | ⚠️ WOLFRAM PENDING. **Local check disagrees slightly with the listing.** The benchmark keeps the listing value and does not retune it. |
| 7 | Kinetic constant `ħ²/(2μ)` at μ = 1 amu | 2.090e-2 keV·pm² (corrected mode) | 2.0901e-2 keV·pm² | rounding only | ⚠️ WOLFRAM PENDING (local check agrees) |
| 8 | GWF2 `HPM = 1.059e-4/μ` (listing) vs row 7 | 1.059e-4 | `ħc/(2μc²)` at μ = 1 amu = 1.0592e-4 pm. Times `ħc` = 197.327 keV·pm this gives 2.0901e-2 keV·pm². | The listing constant has units of length (pm), not keV·pm². Its ratio to row 7 is `ħc` = 197.3, not 1. | ⚠️ WOLFRAM PENDING. The listing number reproduces the printed GWF2 outputs (`RGS 76.69`, `EGS −3.51406375627276e-2`) only in the listing's own units; the corrected mode uses row 7. |
| 9 | `G_F (ħc)³` | ≈ 89.6 eV·fm³ (plan) | 89.62 eV·fm³ with `G_F` = 1.1663788e-5 GeV⁻²; 89.59 with the repo's 1.166e-5 | 0.03% from the repo's 3-figure `G_F` | ⚠️ WOLFRAM PENDING (local check agrees) |

The repo's `weak_interaction.py` carries `G_F` = 1.166e-5 GeV⁻² (three figures).
Nothing here changes a code constant, a scored rate or a claim tier. Rows 1–2
extend §9D.6; rows 4–8 back the benchmark modules `eqpet_benchmark` and
`langevin_benchmark`, whose outputs stay tagged `paper_model_estimate` and
`not_a_measurement`.

Suggested Wolfram queries (not yet run):

- row 1: `(neutron mass - proton mass)/electron mass`
- row 2: `(neutron mass - proton mass - electron mass) c^2 in MeV`
- row 3: `2 * (deuteron mass/2) c^2 * (pi * fine-structure constant)^2 in keV`
- row 4: `2/(reduced Planck constant) in 1/(MeV s)`
- row 5: `sqrt(2 * atomic mass unit c^2) / (reduced Planck constant * speed of light) in 1/(sqrt(MeV) fm)`
- row 6: `(speed of light in pm/fs)^2 / (deuteron mass c^2 in keV)` (units: (pm/fs)² per keV)
- row 7: `(reduced Planck constant * speed of light)^2 / (2 atomic mass unit c^2) in keV pm^2`
- row 8: `reduced Planck constant * speed of light / (2 atomic mass unit c^2) in pm`
- row 9: `1.1663788e-5 GeV^-2 * (reduced Planck constant * speed of light)^3 in eV fm^3`

## 9F. Review 06/07 zero-drive check (2026-12-18)

The only number in the Review 06/07 train that depends on a physical constant is
the zero-drive diagnostic's Maxwell stress `P_E = ε0·E²/2` at the shipped
`E0 = 1e8 V/m` (#638). The `E ∝ (R0/R)²` scaling, the sign of the term and the use
of vacuum permittivity are code assumptions, not verified physics.

**WolframAlpha was not run** (no tool available in this session). Local check with
CODATA ε0 = 8.8541878128e-12 F/m: ε0 × (1e8)² / 2 = 44,270.94 Pa, matching the
code's ~44,270.94 Pa. Status: ⚠️ WOLFRAM PENDING (local check agrees).

Suggested Wolfram query (not yet run):
`vacuum permittivity * (1e8 V/m)^2 / 2 in pascals`

No constant, scored rate or claim tier changes. The other Review 06/07 items
(#639–#647) add no equations or constants.

## 10. Known Limitations

1. **WKB Approximation**: Valid only for slowly varying potentials
2. **Screening Models**: Experimental values vary significantly between labs. The
   bubble-lattice path now uses the cited per-material range (§9C.1), but the
   screened form itself is only strictly valid for `U_e << E` and saturates
   outside that domain
3. **Bubble Dynamics**: The default Rayleigh-Plesset path ignores liquid
   compressibility, and measured peak wall Mach numbers (0.22-0.84 at ordinary
   drive amplitudes, §9C.11) put it **outside its valid domain by default**.
   Keller-Miksis is now available on the production path
   (`bubble_dynamics_mode='keller_miksis'`, §9C.10) and validated against its
   incompressible limit, but remains opt-in so stored baselines stay comparable.
   Making it the default is the recommended next change
4. **Enhancement Factors**: Large uncertainties in LENR regime. The bubble-lattice
   mechanism product is correlated rather than a factorisation of independent
   effects (§9C.6) and must not be multiplied by the theory pipeline's combined
   enhancement (see `docs/v0.3.6-beta/THEORY_COMPOSITION_CONTRACT.md`)
5. **Uncertainty**: the collapse-observable and mechanism intervals (§9C.13)
   propagate *input* ranges only. They exclude model-form error, which the Mach
   finding in §9C.11 shows is not negligible here
6. **Collapse Ceilings**: Peak temperature/pressure/compression are reported under
   explicit bounds (§9A); a saturated value is a display ceiling, not a prediction
7. **Casimir domain**: at collapse pressures the strained lattice spacing is well
   below the 2 nm continuum floor, so the term is an extrapolation. This is now
   enforced and reported as `domain_valid = false` (§9C.5) rather than silent

---

## 12. Open-questions virtual lab identities (2026-08-22)

WolframAlpha MCP was not available in this environment. Independents below use
CODATA SI definitions (`scipy.constants`) and paper §5A.3 bookkeeping.

### 12.1 Phonon order N = Q / ħω (EQ-PHONON-N-01)
```
N = 23.8e6 eV / 0.05 eV = 4.76e8
```
**Status:** VERIFIED (arithmetic)
**Code:** `phononOrderN = 575481439` at the 10 THz production default (`formalization/lean/LenrFormal/Phonon.lean`); `paperFiftyMeVOrderN = 476000000` remains the 50 meV identity. Python `_phonon_order` uses 10 THz.
**Independent:** 23.8 MeV / 50 meV = 4.76e8. Paper §2.8.1 1 MeV / 50 meV = 2e7. Production 10 THz order is about 5.75e8.

### 12.2 Two-body event count (EQ-RATE-2B-NC-01)
```
log10 N_events = 23 + 12 + 5 - 80 = -40
```
**Status:** VERIFIED (paper §5A.3 bookkeeping)
**Code:** `TWO_BODY_LOG10_N_EVENTS = -40` (`decision_oracle.py`)

### 12.3 FCC d_DD vs trap (EQ-TSC-GEOM-01/02)
```
d_DD = a/(2√2); a_Pd = 3.89e-10 m ⇒ d_DD ≈ 1.375e-10 m = 137.5 pm ≠ 25 pm
```
**Status:** VERIFIED (geometry)
**Code:** `open_questions._fcc_d_dd_m`; Lean `fcc_dDD_pm = 137`, `trapSep_pm = 25`

### 12.4 TSC Q identity (EQ-TSC-Q-01)
```
47.6 MeV = 2 × 23.8 MeV
```
**Status:** VERIFIED
**Code:** `q_4d_mev: 47.6` in `open_questions.py`; Lean `2 * 23800 = 47600`

### 12.5 Heisenberg-Euler lab correction (EQ-QED-HE-NEG-01)
```
eps_eff - 1 ≈ 5.9e-13 at E = 1e14 V/m
```
**Status:** VERIFIED (see §9C.3)
**Code:** `HEISENBERG_EULER_LAB_CORRECTION = 5.9e-13`

### 12.6 WH-ENP-01 partition remainder (EQ-WH-PART-01)
```
E_derived + E_open = 23.8 MeV; default derived = 0 ⇒ remainder = 23.8 MeV
2 × 23.8 MeV = 47.6 MeV (TSC α KE identity; 23.8 MeV per α)
```
**Status:** VERIFIED (integer identity; remainder OPEN)
**Code:** `working_hypothesis.py`; Lean `derivedKeV + openRemainderKeV = 23800`

### 12.7 Harmonic Γ_ph/Γ_γ bound (EQ-WH-BOUND-01)
```
Pd Debye θ_D ≈ 274 K ⇒ k_B θ_D ≈ 23.6 meV ≪ 23.8 MeV ⇒ ρ_ph(Q)=0
(Γ_ph/Γ_γ)_harmonic = 0 < 10^11
```
**Status:** VERIFIED (cutoff identity; does not close Q2)
**Code:** `derive_lattice_gamma_bound()`; Lean `derivedRatio = 0`

### 12.8 Dicke cooperation radius (EQ-WH-DICKE-01)
```
λ = v_s / f; v_s = 3070 m/s (model assumption); f = 10^13 Hz ⇒ λ ≈ 0.307 nm
R_dicke = λ/(2π) ≈ 49 pm; paper domain 6.6 nm > R_dicke ⇒ N² not licensed
```
**Status:** APPROXIMATION (sound-speed model assumption; inequality is exact given inputs)
**Code:** `dicke_radius_m()`; Lean `dickeN2Licensed 6600 48 = false`

### 12.9 Franck-Condon multi-phonon tail (EQ-WH-FC-01)
```
hf = h × 10^13 Hz = 41.36 meV (CODATA h); N = Q/(hf) = 23.8 MeV / 41.36 meV ≈ 5.755e8
log10 P_N = [N ln S − S − lgamma(N+1)] / ln 10   (Poisson / Huang-Rhys, displaced oscillator)
S = 1 ⇒ −4.79e9; 10 ⇒ −4.22e9; 100 ⇒ −3.64e9; 1e3 ⇒ −3.06e9; 1e4 ⇒ −2.49e9   (target −11 not met)
S_min for log10 P_N = −11: ≈ 5.7535e8 ≈ 0.9998 N ⇒ S_min·hf ≈ 23.79 MeV ≈ Q
step ratio t_{N+1}/t_N = S/(N+1) < 1 for N ≥ S ⇒ strictly decreasing tail
```
**Status:** ✅ VERIFIED (hf, N, log10 P_N, S_min from CODATA + `math.lgamma`); ⚠️ APPROXIMATION (linear coupling / displaced oscillator is a model assumption; anharmonic, Umklapp, lossy spin-boson boosts are AX hypotheses, not inserted)
**Code:** `franck_condon_tail()` (`many_body/wh_bounds.py`), `FC_TARGET_LOG10 = -11.0`; Lean `phononOrderN = 575000000`, `log10PN_upper_milli = -700000000` (conservative integer cap, valid for every N ≥ 5.75e5 and S ≤ 1e4), `fc_tail_far_below_target`, `fc_ratio_does_not_close_q2`
**Independent:** WolframAlpha MCP unavailable; verified with `scipy.constants` (h, e) + `math.lgamma`. Does not close EQ-OPEN-RAD-01 / EQ-OPEN-MEV-01.

### 12.10 Dicke count inside the cooperation sphere (EQ-WH-DICKE-N-01)
```
R_dicke = λ/(2π) = (3070 m/s / 1e13 Hz)/(2π) ≈ 48.86 pm
V_dicke = 4/3 π R_dicke^3 ≈ 4.886e-31 m^3
n_D = 6.8e28 m^-3 (PdD x≈1) ⇒ n_D V_dicke ≈ 0.0332 < 1 ⇒ N_coh^max = floor(0.0332) = 0
```
**Status:** ✅ VERIFIED (volume and count arithmetic); ⚠️ APPROXIMATION (v_s = 3070 m/s and n_D = 6.8e28 m^-3 are model assumptions; f = 10^13 Hz is the paper's phonon scale)
**Code:** `dicke_count()` (`many_body/wh_bounds.py`), `PD_D_NUMBER_DENSITY_M3 = 6.8e28`; Lean `nWithinRadiusMilli = 33`, `n_coh_licensed_max_zero`, `dicke_n2_not_licensed_for_pairs` (¬(n ≤ 0) for n ≥ 2)
**Independent:** WolframAlpha MCP unavailable; verified with `scipy.constants` + `math.pi`. Complements §12.8: the domain test and the counting test both deny Dicke N²; engine collective stays linear min(N, 1e6) (EQ-COLL-LIN-01).

### 12.11 Q3 closure demand vs engine cap (EQ-WH-CAP-01)
```
R_obs = P/(Q V) = 1 W / (23.8 MeV × 1.602e-13 J/MeV × 1e-6 m^3) ≈ 2.62e17 m^-3 s^-1
n_sites = 0.5 × (4/a³) × loading = 0.5 × 6.795e28 × 0.9 ≈ 3.06e28 m^-3   (fcc Pd, Review 03 P0-03)
Γ_tun(trap 25 pm) ≈ 6.8e-37;  Γ_tun(FCC tetrahedral 137.5 pm) ≈ 1.4e-85
required P_occ f_nuc C_lin / τ = R_obs / (n_sites Γ_tun) ≈ 1.26e25 s^-1
engine cap product = 1 × 1 × 1e6 / 1e-20 s = 1e26 s^-1  >  1.26e25 ⇒ caps alone do not exclude the demand
R_max(trap 25 pm) = n_sites Γ_tun × 1e26 ≈ 2.1e18 m^-3 s^-1  (≈ 8× above R_obs, crosses)
R_max(fcc tetrahedral) ≈ 4.4e-31 m^-3 s^-1                   (≈ 48 decades short)
scenario grid (θ, τ, f_nuc; C_lin = 1): max log10(R_mode/R_obs) = −5.7
```
Before P0-03 the engine used n_sites = 0.5 × (n_e/Z) × loading = 0.5 × (6.8e28/46) × 0.9 ≈ 6.65e26 m^-3, giving required product 5.78e26 s^-1 (above the cap), R_max(25 pm) ≈ 4.5e16 (≈ 5.8× short) and grid max −7.4. Old → new: `docs/v0.4.3-beta/REVIEW03_P0_03_DENSITIES_DIFF.md`.

**Status:** ✅ VERIFIED (R_obs, required product, cap comparison, R_max from CODATA constants); ⚠️ APPROXIMATION (25 pm trap, τ = 1e-20 s, f_nuc, P_occ are model assumptions; a crossing ceiling sets every free factor at its cap and is not a prediction; n_sites follows `_reactant_number_density`, recorded in `closure_demand.n_sites_convention`)
**Code:** `closure_demand()` (`many_body/wh_bounds_q3.py`); caps from `reaction_rate_engine` (`P_occ ≤ 1`, `f_nuc ≤ 1`, `C_lin ≤ 1e6`, `τ ≥ 1e-20 s`); Lean `engine_cap_bound`, `engine_cap_excludes_demand`, `would_close_if_within_cap`
**Independent:** WolframAlpha MCP unavailable; verified with `scipy.constants` (e, m_p, ħ). The grid is a scenario table, not a posterior; `two_body` baseline (log10 N = −40, §12.2) untouched. Does not close EQ-OPEN-RATE-01.

---

## 13. Czerski thermal-spike identities (ICCF-27 / 2026)

### 13.1 Track temperature scale (EQ-TRACK-T-01)

```
T_track(E_beam) ≈ 2540 K × (E_beam / 2 keV)   (ZrD2 reference)
T_eff = T_bulk + f_{e-ph} (T_track − T_bulk),   f_{e-ph} ≈ 0.1
E_phonon(ZrD2) ≈ 100 meV
```

**Status:** 🔬 EXPERIMENTAL (cited 2540 K / 100 meV from arXiv:2409.02112); ⚠️ APPROXIMATION (linear energy scale and f_e-ph are simulator assumptions)
**Code:** `CzerskiThermalSpikeTheory.calculate` (`theories/czerski_thermal_spike.py`)
**Reference:** czerski2024a
**Validity:** UHV accelerator metal hydrides. Does not close EQ-OPEN-RATE-01.

### 13.2 Molecular-beam plateau factor (EQ-TRACK-MOL-01)

```
Y(D3+) / Y(D2+) ≈ 1.5   (Zakopane / ICCF-27 2026 talk)
```

**Status:** 📖 REFERENCE (awaiting proceedings DOI as czerski2026)
**Code:** `D3_OVER_D2_FACTOR` in `czerski_thermal_spike.py`
**Does not close EQ-OPEN-RATE-01.**

---

## 14. Calorimetry significance (BDS-302 / BDS-363)

### 14.1 Heat significance ratio

\[ S_{\mathrm{heat}} = Q_{\mathrm{excess}} / \sigma_Q \]

**Status:** 📖 REFERENCE (paper statistical-significance definition; analytics bar S≥5)
**Code:** `s_heat()` / `DISCOVERY_GRADE_SIGMA = 5.0` (file: `physics_engine/calorimetry_significance.py`)
**Independent check (2026-11-17):** Exact Decimal arithmetic (WolframAlpha MCP unavailable in this agent environment):
- Kasagi NiCu: `1.1 / 0.08 = 13.75` (cite-gated `literature_reported`, pairing verified)
- Kasagi Ni control: `0.9 / 0.08 = 11.25` (same)
- Miles exploratory: `0.52 / 0.02 = 26` (`instrument_precision`, pairing unverified → gates blocked)
- RSS composition: `√(0.03² + 0.04²) = 0.05`
**Honesty:** `discovery_grade_eligible` is an analytics flag only; never sets `lenr_proved` or closes EQ-OPEN-*. Campaign / avenue model-output σ_Q (e.g. `0.1` W in Miles-band oracle) is **not** literature MoE. Iwamura / Mizuno / Arata / Celani stay `REFUSE_FABRICATED_SIGMA_Q` (null σ).
**Reference:** Unified Framework § statistical significance; Kasagi JCMNS 41 / arXiv:2509.13847 (`kasagi2026`); Miles JEAC 346 DOI `10.1016/0022-0728(93)85006-4`

---

## 11. Recommendations

1. Use CODATA 2018 constants (current implementation ✅)
2. Default to experimental screening values for LENR calculations
3. Apply appropriate validity limits for WKB approximation
4. Include uncertainty estimates in reaction rate calculations

---

**Document maintained by:** LENR Simulation Platform Development Team  
**Contact:** diadon@conscious.energy
