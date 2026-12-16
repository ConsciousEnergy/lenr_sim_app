# Review 03 p1-tsc-eqpet-barrier-benchmark: old → new diff note

Review ID: **Review 03 p1-tsc-eqpet-barrier-benchmark** (Diadon TSC scope option B — this PR only; Langevin / Paper benchmark UI / DDL2 / screened-WKB comparison are separate).
Markers stay `0.4.3-beta`. `lenr_proved` stays `false`. All five `EQ-OPEN-*` stay undischarged. No claim tier raised. RH/theta never scored.

## What this change does

1. Adds `backend/app/physics_engine/eqpet_benchmark/`, a standalone paper-reproduction benchmark. It is **not** registered in the 30-theory pipeline.
2. Ports the NHFE 2026-11-30 listings: ddee, GWF2, cluster potential (expectation value only), and HMEQPET. The uploaded sign note is the DDL2 erratum on galley (A-4)/(A-9): (A-4) prints K without a minus; the NHFE listings keep the minus. JCMNS 1 Eqs. 36–43 and the JCF14 document were unread and were not reconstructed. 2009 Eqs. (36)–(37) are the Langevin equation and `Vtsc`, not those unread JCMNS equations.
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
| ddee (2,2) mesh, printed `R=3.38E-02` nm | not computed | Port Vs1 ≈ −258.77 eV. Printed token `VS1 = -2.59E+02`, `VS2 = -4.46E+02`. Plan token `−259.0` is not the printed token. |
| scaled dde*(2,2) Vs min (corrected y) | not computed | Port ≈ −180.39 eV at 19.10 pm. Galley Fig. 10 prints `Vs-min=-0.1804 keV` at `RVs-min=19.0 pm`. Plan `−180.3 eV` at `19.1 pm` is not a printed token. |
| GWF2 D₂ Rgs / Egs | not computed | Matches printed `76.69` and `-3.51406375627276E-2` after overflow asterisks. `HPM=(1.059E-4)/mu`. |
| GWF2 muonic dd | not computed | Port 0.80493 pm / −3.00466 keV vs galley Figs. 6–7 `0.805` / `-3.005`. Not an NHFE dump. Corrected `0.856` pm is a plan-review / port computation, not a source print. |
| GWF2 dde*(2,2) | not computed | Port Rgs 21.8175 pm, Egs −0.17203 keV. Fig. 10 prints `Rgs=21.8 pm`, `Egs=-0.1720 keV`. Table I prints `Egs -0.1702`. Recorded, not tuned. |
| HMEQPET listing at table radius 0.0206 pm | not computed | Listing has no numeric printout. Port BF4 is a computation. Table II prints `P4d 1.98E-3`. Plan `21 fm` and `BF4≈7.4e-2` are not printed tokens. |
| HMEQPET listing dde*(2,2), Rgs = 21.8 pm | not computed | Port BF2 is a computation. Table II prints `P2d 1.30E-46`. Plan `BF2≈4.2e-18` is not an NHFE print. |
| corrected HMEQPET TSC-min | not computed | Port barrier vanishes. That sentence is not in the PDFs. |
| corrected HMEQPET dde*(2,2), r0 → turning point | not computed | Port BF2 ≈ 1.10e-23. Plan 7.7e-23 is a plan-review reading, not a printed token. |
| bare D+D at 0.22 eV, log10 P | not computed | Port ≈ −915. Plan `(0,0) 1e-1685` was not found in the uploaded PDFs. |
| cluster Vexpect | not computed | Printed `RDD=1` `-4.47576559663592` and `RDD=2` `-2.31945974025212`. |

Reconciled against `/cursor/stores/bc-5b00a6aa-1b96-4ba5-8554-8c49079a113f/internal/science/eqpet-double-entry-transcription.md` and the uploaded PDFs. Unread and not reconstructed: JCF14 listing as a JCF14 document; JCMNS 1 Eqs. 36–43; R-5/R-6 PDFs (`33.8 pm` is not in these uploads); HMEQPET console BF/RAM table.

Recorded disagreements that were not silently retuned:
- Galley Fig. 5 prints muonic `Rgs=0.58 pm`; Figs. 6–7 print `0.805 pm`.
- Fig. 10 `Egs=-0.1720 keV` vs Table I `Egs -0.1702` for dde*(2,2).
- Transcription §3.3 quotes the `RDD=2` overflow and omits `RDD=1`; the NHFE page prints both.
- 2009 Table-2 image reads disagree on `P2d` at `0.0412` (`1.06E-2` vs `1.05E-2`).

## What this does **not** do

- No Langevin port.
- No Paper benchmark UI.
- No DDL2.
- No screened-WKB comparison against Thomas–Fermi, Yukawa, or dielectric potentials.
- No scoring, EQ-OPEN discharge, claim-tier raise, or `lenr_proved` flip.
- No marker bump, promote, Path B, or API contract change.
