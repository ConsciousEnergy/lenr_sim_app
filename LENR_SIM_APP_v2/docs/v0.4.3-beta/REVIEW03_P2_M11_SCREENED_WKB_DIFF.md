# Review 03 p2-m11-screened-wkb: old → new diff note

Review ID: **Review 03 M11 / P0-05 tail** (`p2-m11-screened-wkb`).
Markers stay `0.4.3-beta`. `lenr_proved` stays `false`. All five `EQ-OPEN-*` stay OPEN. No claim tier raised. RH/theta never scored.

## What this change does

1. Adds `backend/app/physics_engine/screened_wkb/`, a standalone comparison harness. It is **not** registered in the 30-theory pipeline, and nothing in `app/` imports it.
2. Reuses the EQPET benchmark integrator (`eqpet_benchmark.gamow.trapezoid_gamma`, `outer_turning_point_fm`, `mesh_convergence_gate`, `analytic_bare_coulomb_gamma`) and the EQPET `vs1` port. The integral runs on a geometric mesh \( R = r_0 (b/r_0)^s \), because at 300 K the outer turning point is about \( 5.6\times10^{7} \) fm while the integrand peaks near \( r_0 \). The mesh is applied by folding the Jacobian into the potential passed to `trapezoid_gamma`. The only edit to `eqpet_benchmark` is an optional `coulomb_mev_fm` keyword whose default (1.44) keeps every existing output unchanged.
3. Gates run first, in a fixed order, and comparisons are withheld (`blocked_by_gates`) unless all pass:
   - **Bare-Coulomb limit.** Geometric mesh vs closed form at every energy (≤ 1e-4). The family limits Yukawa λ → ∞, ε_r = 1 and U_e = 0 reduce to bare. The constant shift and dielectric families match their closed forms. The point-charge Γ equals \( \pi\eta \) to about 1e-12. The existing EQPET uniform-mesh gate passes in both modes.
   - **Turning points.** Log-scan plus bisection vs closed forms: \( Z_1Z_2e^2/E \), \( Z_1Z_2e^2/(E+U_e) \), \( Z_1Z_2e^2/(\varepsilon_r E) \), and Yukawa \( b = \lambda W_0(Z_1Z_2e^2/(\lambda E)) \) (≤ 1e-9). For EQPET rows, the independent uniform scan must agree.
   - **Mesh convergence.** Every row is refined at n, 2n, 4n with n = 1000. The deltas must shrink and the relative change at 4n must stay below 5e-4.
4. Rows compared (D+D, \( r_0 \) = 5 fm, the same inner cut-off assumption as the EQPET benchmark):
   - **Bare Coulomb** (reference).
   - **Thomas–Fermi.** Static linearized TF at the Pd mobile-electron density \( 6.8\times10^{28} \) m⁻³, giving λ_TF ≈ 57.4 pm and an equivalent U_e ≈ 25 eV.
   - **Yukawa.** λ matched to the cited Pd typical U_e = 800 eV through \( Z_1Z_2e^2/\lambda = U_e \).
   - **Constant shift** with U_e = 800 eV: the form behind \( \exp(\pi\eta U_e/E) \).
   - **Static dielectric.** No default ε_r, so the row is `not_computable` until a value is supplied.
   - **EQPET Vs1(1,1) and Vs1(2,2)**, each minus VH.
5. EQPET rows carry `hypothesis_potential = true`, `paper_model_estimate = true` and `evidence_status = author_hypothesis_unconfirmed`. Their evidence note says no independent measurement of Vs exists and that `takahashi_tsc` stays `speculative`. Their bare reference uses the listing's 1.44 MeV·fm, so the gap between that constant and CODATA does not show up as screening. The other rows use CODATA \( \alpha\hbar c \).
6. Each row reports the Assenbaum linear estimate only when `assenbaum_accuracy_licensed` (U_e/E ≤ 0.1). The report reproduces the documented P0-05 probe: an exponential relative error of 0.4011 at x = 0.099, E = 100 eV.

## Old → new values

The module is new. No scored rate, golden output, API route or contract field changes.

Default report with `dielectric_epsilon_r = 2.0`; \( \log_{10} \) enhancement vs bare at fixed centre-of-mass energy:

| Row | 0.0259 eV | 100 eV | 10 keV |
|---|---|---|---|
| bare \( \log_{10} P \) | −2681.0 | −42.10 | −3.295 |
| Thomas–Fermi (U_e ≈ 25 eV) | +2549.3 | +4.285 | +0.0054 (Assenbaum 0.0054) |
| Yukawa (U_e = 800 eV) | +2657.9 | +25.42 | +0.158 (Assenbaum 0.173) |
| constant shift (800 eV) | +2666.8 | +28.75 | +0.162 |
| dielectric ε_r = 2 (sensitivity) | +1340.7 | +21.26 | +1.854 |
| EQPET Vs1(1,1), hypothesis | +2588.3 | +4.842 | +0.0058 |
| EQPET Vs1(2,2), hypothesis | +2652.0 | +18.69 | +0.046 |

These are barrier factors, not rates. At every energy the constant shift bounds the matched Yukawa from above, since \( e^{-R/\lambda} \ge 1 - R/\lambda \). Static TF stays far below the cited Pd range, consistent with the known anomalous-screening gap.

## What this does **not** do

- No Maxwellian averaging (that stays in `thermal_sigmav`), and no dynamic, Lindhard or many-body screening.
- No reactions other than D+D.
- No API route or UI.
- No scoring, EQ-OPEN discharge, claim-tier raise or `lenr_proved` flip.
- No marker bump, promote, Path B or contract change.
