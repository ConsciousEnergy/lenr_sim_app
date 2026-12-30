# LENR Unified Framework — Testable Predictions and Measurement Requirements

**Purpose:** Explicit list of predictions from the unified LENR framework that can be experimentally verified or falsified. Each prediction includes the theoretical basis, expected value, measurement method, and falsification criterion.

Model arithmetic below uses \(2.63\times10^{11}\) events/s per watt for the 23.8 MeV account. These figures are not laboratory measurements. `lenr_proved` stays false. `EQ-OPEN-*` stay OPEN.

---

## Prediction 1: Heat-Helium Correlation Ratio

**Theoretical Basis:** If D+D → ⁴He + 23.8 MeV (channeled to lattice) is the dominant channel, then:

\[
\frac{\text{He-4 atoms/s}}{\text{Excess power (W)}} = \frac{1}{23.8 \times 10^6 \times 1.602 \times 10^{-19}} = 2.63 \times 10^{11} \text{ atoms/s/W}
\]

**Prediction:** He-4 production follows the adopted \(24\pm4\) MeV/He band, with a retention and collection-efficiency caveat. The 23.8 MeV point value is about \(2.63\times10^{11}\) atoms/s per watt.

**Measurement Requirements:**
- Closed-cell calorimetry with run-specific uncertainty
- Mass spectrometry with a stated helium detection limit
- Simultaneous, time-resolved heat and helium measurement
- Background helium control and a stated retention efficiency

**Falsification Criterion:** Simultaneous heat and He-4 give \(Q\) outside the \(24\pm4\) MeV band after retention and combined uncertainty, across independent runs. A factor-of-ten screen is not the adopted band. `EQ-YIELD-MILES-EMP-NC-01` keeps its own factor band.

**Current Status:** Miles (1993) reported a heat–helium correlation consistent with the 23.8 MeV account. `kasagi2026` is heat-only context: that publication reports no helium assay. Discovery eligibility is unchanged while D4 is pending.

**Virtual lab crosswalk:** `EQ-MILES-EMP-01` / `EQ-OPEN-YIELD-01` → `occurrence.anchored` / `oracle_emp.miles_band_gate` → falsifier: \(Q\) outside \(24\pm4\) MeV/He with simultaneous calorimetry + MS.

---

## Prediction 2: Neutron Energy Spectrum Shape

**Theoretical Basis:** If D+D → ³He + n occurs (even at suppressed rates), the neutron energy should be:
- 2.45 MeV for free D+D fusion (two-body kinematics)
- Broadened and downshifted if lattice momentum is involved

**Prediction:** Neutron energy peaked near 2.45 MeV but with FWHM > 100 keV. Total flux \(< 10^3\) n/s for typical excess heat of ~1 W.

**Measurement Requirements:**
- Neutron spectrometer with energy resolution < 50 keV in 1-5 MeV range
- Time-of-flight or liquid scintillator with pulse shape discrimination
- Active cosmic ray veto
- Run time > 72 hours for adequate statistics

**Falsification Criterion:** (a) Neutron spectrum sharply peaked at 2.45 MeV with no broadening. (b) No neutrons detected above background at > 5σ for > 100 hours.

**Open obligation:** `EQ-OPEN-RAD-01`. Cd-ratio, moderator-null, and soft-X ∧ ¬hard-γ checks (PRED-08/09/10) are detector-interpretation falsifiers, not closures.

---

## Prediction 3: Gamma Radiation Upper Bound

**Theoretical Basis:** A \(10^{-11}\) branch of the \(2.63\times10^{11}\) events/s per watt account is about \(2.63\) γ/s per watt at 23.8 MeV. The earlier document figure \(<10^{-8}\) γ/s/W did not match that arithmetic.

**Prediction:** Gamma flux at 23.8 MeV consistent with a strongly suppressed branch. The derived 1 W rate for a \(10^{-11}\) branch is \(2.63\) γ/s.

**Measurement Requirements:**
- High-purity germanium (HPGe) detector with stated efficiency at 20+ MeV
- Energy resolution < 10 keV FWHM
- Background measurement before and after the active run
- Shielding from environmental and cosmic backgrounds
- Stated efficiency, live time, and exposure

**Falsification Criterion:** Detection of 23.8 MeV gammas above the corrected branch threshold after efficiency, background, and exposure are stated.

**Open obligation:** `EQ-OPEN-RAD-01`.

---

## Prediction 4: Tritium Production Rate and Branching Ratio

**Theoretical Basis:** A \(10^{-9}\) tritium branch of \(2.63\times10^{11}\) events/s per watt is about \(263\) atoms/s per watt. The earlier document figure \(<0.26\) atoms/s was low by \(10^3\).

**Prediction:** Tritium branching ratio \(< 10^{-9}\) relative to ⁴He production. For 1 W excess heat, about \(263\) tritium atoms/s.

**Detectability:** 1 Bq of tritium is about \(5.6\times10^{8}\) atoms. A 263 atoms/s source is an inventory measurement over a stated exposure, not a 1 Bq instantaneous count.

**Measurement Requirements:**
- Liquid scintillation counting with a stated tritium detection limit
- Closed-cell design with electrolyte sampling
- Control cells run in parallel
- Time-integrated measurement with stated collection efficiency

**Falsification Criterion:** Tritium branching ratio \(> 10^{-6}\), or a measured tritium rate inconsistent with the stated branch after collection efficiency.

**Open obligation:** `EQ-OPEN-RAD-01`. Tritium still has no citation key in the registry.

---

## Prediction 5: Threshold Sensitivity Parameters

**Theoretical Basis:** Sensitivity analysis names loading, defect density, surface, field, and temperature thresholds. API densities use m⁻³.

**Predictions:**
| Parameter | Threshold | Effect |
|-----------|-----------|--------|
| Loading ratio H/Pd | > 0.9 | Abrupt increase in overlap density |
| Defect density | > \(10^{16}\) m⁻³ (\(10^{10}\) cm⁻³) | Localized wells |
| Surface roughness | < 10 nm | Casimir confinement scale |
| Local electric field | > \(10^8\) V/m | Barrier flattening |
| Temperature (Pd-D) | 50-90°C | Loading vs thermal de-loading |
| Temperature (Ni-H) | > 700°C (973 K) | Ni-H thermal activation |

**Falsification Criterion:** Excess heat reproducibly at loading ratios < 0.85 and defect densities \(< 10^{14}\) m⁻³ (\(10^8\) cm⁻³).

**Open obligation:** `EQ-OPEN-RATE-01`.

---

## Prediction 6: Non-Equilibrium BEC Signatures

**Theoretical Basis:** If the non-equilibrium phonon-driven BEC mechanism is operative, deuteron dynamics should change.

**Predictions:**
- Deuteron momentum distribution narrows below thermal width at specific phonon drive frequencies
- Phase-space density \(n \times \lambda_{dB}^3 > \zeta(3/2) \approx 2.612\) in localized domains
- Enhanced coherent scattering at BEC onset conditions

**Falsification Criterion:** Deuteron momentum remains purely thermal under all drive conditions.

**Open obligation:** `EQ-OPEN-MEV-01`.

---

## Prediction 7: Activation Product Mass Spectrum

**Theoretical Basis:** If neutron-capture transmutation occurs on lattice nuclei:
- Pd isotope shifts
- Ni isotope shifts, possible Cu production

**Falsification Criterion:** No isotopic shifts beyond natural variation (2σ) after prolonged active runs.

**Open obligation:** `EQ-OPEN-EC-01`.

---

## Prediction 8: Cd-ratio thermal-neutron calibration

Bare/Cd-wrapped count-rate ratio consistent with thermal-neutron background suppression. Cd-wrap high counts are never neutron proof.

**Open obligation:** `EQ-OPEN-RAD-01`.

---

## Prediction 9: Moderator-null transfer function

\(R(\text{with moderator})/R(\text{bare}) \ge 1\) when a thermal-neutron reading requires moderation. Removing the moderator must not raise the counter rate.

**Open obligation:** `EQ-OPEN-RAD-01`.

---

## Prediction 10: Soft-X present with hard-γ absent under Cd-wrapped counters

Soft-X present ∧ hard-γ null ∧ Cd-wrapped counter high is a detector-interpretation diagnostic, never neutron proof and never `EQ-OPEN-EC-01` discharge.

**Open obligation:** `EQ-OPEN-RAD-01`.

---

## Summary Table

| # | Prediction | Key Observable | Current Evidence | Priority |
|---|-----------|---------------|-----------------|----------|
| 1 | Heat-He correlation | \(24\pm4\) MeV/He with retention caveat | Miles (1993): heat–helium; Kasagi 2026 heat-only | HIGH |
| 2 | Neutron spectrum | Broadened 2.45 MeV peak | Limited data | MEDIUM |
| 3 | Gamma upper bound | ≈2.63 γ/s/W at a \(10^{-11}\) branch | Consistent with null detection | HIGH |
| 4 | Tritium branching | ≈263 atoms/s/W at a \(10^{-9}\) branch | Tritium citation still missing | MEDIUM |
| 5 | Threshold parameters | Loading > 0.9, defects > \(10^{16}\) m⁻³ | Partially confirmed | HIGH |
| 6 | BEC momentum narrowing | Sub-thermal deuteron distribution | No data yet | LOW |
| 7 | Isotopic shifts | Pd-105/107 enrichment, Cu appearance | Suggestive SIMS data | MEDIUM |
| 8 | Cd-ratio | Thermal-neutron calibration | Parkhomov curated rows | MEDIUM |
| 9 | Moderator-null | Transfer function | Parkhomov curated rows | MEDIUM |
| 10 | Soft-X ∧ ¬hard-γ | Detector interpretation | Parkhomov curated rows | MEDIUM |

## Virtual lab crosswalk (open_questions v2)

Rows now name the same quantities as the predictions.

| Prediction # | EQ / IR id | Virtual lab field / status | Falsifier |
|--------------|------------|------------------------|-----------|
| 1 | EQ-OPEN-YIELD-01 | `occurrence.anchored`, `oracle_emp.miles_band_gate` | Q outside 24±4 MeV/He with simultaneous heat + He |
| 2 | EQ-OPEN-RAD-01 | `q_radiation.detector_ul_log10` | Neutron spectrum / flux gates |
| 3 | EQ-OPEN-RAD-01 | `q_radiation.detector_ul_log10`, `BRANCHING_INCONSISTENT_WITH_UL` | γ UL violated under assumed branching |
| 4 | EQ-OPEN-RAD-01 | tritium inventory / branching | Tritium branch above the stated threshold |
| 5 | EQ-OPEN-RATE-01 | `when.threshold_crossed` | Heat at loading and defect density below the stated floors |
| 6 | EQ-OPEN-MEV-01 | `how.mechanism_paths` | Thermal deuteron momentum under all drives |
| 7 | EQ-OPEN-EC-01 | `q_electron_capture` | No isotopic shifts beyond natural variation |
| 8 | EQ-OPEN-RAD-01 | `q_radiation.cd_ratio` | Cd-ratio inconsistent with a thermal-neutron reading |
| 9 | EQ-OPEN-RAD-01 | `q_radiation.moderator_null_ratio` | Moderator-null |
| 10 | EQ-OPEN-RAD-01 | `BRANCHING_INCONSISTENT_WITH_NEUTRON_INTERPRETATION` | Soft-X ∧ ¬hard-γ ∧ Cd-wrapped high |

## Laboratory Experiments / NEXT_LAB path (HIP-03 / HIP-08 LAB-07)

First-class operator hub: **`/lab-experiments`** (coverage matrix, NEXT_LAB checklist, Affirmative / Falsification / Does-not-count, positive-results path). Thresholds on that page are **recommended, provisional**. Researchers confirm or adjust them before viewing outcomes. A met lab ask does not close an EQ-OPEN row.

Five NEXT_LAB asks remain `blocked_awaiting_lab` with `closes_eq_open: false`. Soft analytics clear ≠ discovery. Do not invent discovery-grade σ_Q beyond the exhausted Kasagi inventory. Kasagi pairing eligibility is unchanged while D4 is pending.

---

*Generated: 2026-02-15; densified 2026-11-21; Phase 5 arithmetic and crosswalk repair 2026-12-29*
*Source: Consolidated Mathematical Review Plan (76bcec90)*
