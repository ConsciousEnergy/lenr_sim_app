# Review 03 p1-tsc-eqpet-barrier-benchmark: old → new diff note

Review ID: **Review 03 p1-tsc-eqpet-barrier-benchmark** (Diadon TSC scope option B — this PR only; Langevin / Paper benchmark UI / DDL2 / screened-WKB comparison are separate).
Markers stay `0.4.3-beta`. `lenr_proved` stays `false`. All five `EQ-OPEN-*` stay undischarged. No claim tier raised. RH/theta never scored.

## What this change does

1. Adds `backend/app/physics_engine/eqpet_benchmark/`, a standalone paper-reproduction benchmark. It is **not** registered in the 30-theory pipeline.
2. Ports the NHFE 2026-11-30 listings: ddee, GWF2, cluster potential (expectation value only), and HMEQPET. JCMNS 1 Eq. 41 prints K without the listing minus; the listings and the author erratum keep the minus, and that listing sign is what the port uses.
3. Always reports two modes:
   - `listing_faithful`: printed conventions (ddee `y = R/a0`, GWF2 `HPM = 1.059e-4/μ`, HMEQPET `E = 0` and `R(I) = I·DR` from ≈0 to `b0 − r0`).
   - `corrected`: scaled `y = m·Z·R/a0`, kinetic `(ħc)²/(2μc²)`, HMEQPET integral from `r0 = 5 fm` to the classical turning point at the supplied energy. The HME mass rule `m = 43689/b0` is unchanged so the comparison is limits and energy, not a retuned mass.
4. HMEQPET listing units are `R` in fm, `AZERO = 52.9×10³`, energy in MeV. Using the GWF2 pm length scale on those femtometre radii is not the listing.
5. M11 gates only: bare-Coulomb limit, turning points, mesh convergence. Screened-WKB comparison against Thomas–Fermi, Yukawa, or dielectric potentials is out of scope.
6. Every output is tagged `paper_model_estimate` and `not_a_measurement`. Mismatches are `RECORD` rows with `tuned_to_paper = false`.

## Old → new values

This module is new. No existing scored rate, golden simulation output, or API contract changes.

| Quantity | Before | After (listing_faithful unless noted) |
|---|---|---|
| ddee (2,2) mesh min, I=15, R=33.75 pm | not computed | Vs1 ≈ −258.77 eV (printed −2.59E+02); Vs2 ≈ −445.60 eV with FDD read as 0 |
| scaled dde*(2,2) Vs min (corrected y) | not computed | ≈ −180.39 eV at 19.10 pm; RECORD vs R-6 −259 eV |
| GWF2 D₂ Rgs / Egs | not computed | 76.69 pm / −0.03514063756272787 keV |
| GWF2 muonic dd | not computed | 0.80493 pm / −3.00466 keV; corrected 0.85604 pm / −2.92240 keV |
| GWF2 dde*(2,2) | not computed | Rgs 21.8175 pm, Egs −0.17203 keV |
| HMEQPET listing at Rgs = 21 fm | not computed | Γ ≈ 0.6505, BF4 ≈ 0.07412; RECORD vs 2008 1.98e-3 |
| HMEQPET listing dde*(2,2), Rgs = 21.8 pm | not computed | BF2 ≈ 4.27e-18; RECORD vs 2008 1.30e-46 |
| corrected HMEQPET TSC-min at E = 0 | not computed | barrier vanishes (Vs crosses 0 near 4.36 fm, inside r0 = 5 fm); BF4 = 1 |
| corrected HMEQPET dde*(2,2), r0 → turning point | not computed | BF2 ≈ 1.10e-23 (turning ≈ 4529 fm). The plan's 7.7e-23 figure is the galley r0-to-Rgs reading, not this turning-point integral; recorded, not tuned |
| bare D+D at 0.22 eV, log10 P | not computed | ≈ −915; RECORD vs JCMNS −1685 |
| cluster 4D/TSC example Vexpect | not computed | −4.475765596635913 keV (printed −4.47576559663592) |

Independent double-entry transcription file was **not** present at implementation time. The port was taken from the NHFE PDF listings, the ACS 2008 galley, JCF14, and JCMNS 1. Unread listings were not invented.

## What this does **not** do

- No Langevin port.
- No Paper benchmark UI.
- No DDL2.
- No screened-WKB comparison against Thomas–Fermi, Yukawa, or dielectric potentials.
- No scoring, EQ-OPEN discharge, claim-tier raise, or `lenr_proved` flip.
- No marker bump, promote, Path B, or API contract change.
