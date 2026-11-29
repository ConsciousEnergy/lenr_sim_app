# ADR: Liquid-phase Pd / Ni TheoryModules (Phase B)

**Status:** Accepted (Phase B design unhold)  
**Date:** 2026-11-29  
**Train:** tip-`dev` markers **0.4.1-beta** (no marker bump)  
**Supersedes:** HIP-08 / paper §3.9 liquid-phase **ON HOLD** gate for *starting*
physics Prefer-merges. Viz scaffold (#514 / VIZ-07/12) remains schematic until
host TheoryModules export finite channels.  
**Research packs (Phase A):** store `docs/science/liquid-phase-{pd,ni,shared}/`

## Context

Phase A research locked host thermophysics, work functions, electromigration
anchors, and three reactor-class heating modes for **palladium** and **nickel**
separately. VIZ-07 heating-mode gap glyphs and VIZ-12 local-film scaffold already
refuse invented `phase_fraction_liquid` / melt-from-ambient-T. No
`liquid_phase_pd` / `liquid_phase_ni` TheoryModules are registered yet.

Diadon product arm: land this ADR Prefer-merge on tip-`dev`, then follow-up
physics Prefer-merges (Pd track, Ni track). Do **not** blend hosts. Do **not**
Path B / promote `main` from this ADR alone.

## Decision

### 1. Two TheoryModules — never blended

| `theory_id` | Host | Notes |
|-------------|------|-------|
| `liquid_phase_pd` | Palladium only | Own \(T_m\), \(W_f\), Richardson \(A\), EM params |
| `liquid_phase_ni` | Nickel only | Own \(T_m\), \(W_f\), Richardson \(A\), EM params |

Forbidden module ids / compositions:

- `liquid_phase_pd_ni`, `liquid_phase`, or any single contribution that mixes
  Pd and Ni coefficients
- Porting Pd \(Z^*\) / \(A\) onto Ni (or reverse) without host-keyed tables

Shared helpers (enthalpy \(f_L\), joule / resistive / photonic power templates,
Richardson–Dushman, electromigration drift) may live in a shared library, but
**host coefficients are injected per module**.

### 2. Three heating source terms (reactor-class locked)

| Reactor class | Mode name | Source term id | Meaning |
|---------------|-----------|----------------|---------|
| Electrolytic | Joule | `P_joule` | \(I^2 R_{\mathrm{path}}\) / \(I(V-V_{\mathrm{th}})\) along electrode + electrolyte path |
| Gaseous | Resistive | `P_resistive` | Separate heater / filament \(I_h^2 R_h(T)\) — not electrolyte current |
| Laser | Photonic | `P_photonic` | Absorbed laser \(\eta(\lambda,T)\,P_{\mathrm{laser}}\) → film / melt only when cite-gated |

Composition rule: EM drift and thermionic emission couple to resulting \(T\) /
`phase_fraction_liquid` **per host**, but the energy source term remains three
distinct knobs. Collapsing to one `heat_power` knob is a falsifier.

### 3. Electromigration + thermionic (cite-gated; GAP refuse)

- **Thermionic:** Richardson–Dushman \(J = A T^2 \exp(-W_f / k_B T)\) with
  **per-host** solid polycrystal anchors (Pd \(W_f \approx 5.12\,\mathrm{eV}\),
  \(A \approx 60\,\mathrm{A\,cm^{-2}\,K^{-2}}\); Ni \(W_f \approx 5.15\,\mathrm{eV}\),
  Wahlin \(A \approx 1.38\times10^3\,\mathrm{A\,cm^{-2}\,K^{-2}}\)).
- **Electromigration:** solid H/D-in-host \(Z^*\) only while
  `phase_fraction_liquid = 0`. Liquid-metal impurity cites are solute-specific
  and host-keyed.
- **GAP refuse (do not invent):**
  - liquid-surface work function for Pd or Ni
  - \(Z^*\) for H/D in **liquid** Pd or **liquid** Ni
  - melt-corrected \(W_f\) without a primary cite
  - fabricated `literature_reported` \(\sigma_Q\) from melt / EM / thermionic helpers

Helpers must return explicit GAP / refuse metadata rather than silent defaults.

### 4. Materials caps and phase fraction

| Host | \(T_m\) | Notes |
|------|---------|-------|
| Pd | **1828 K** | RSC/CRC-class; liquid \(\rho\), \(\Delta H_f\) from Cagran & Pottlacher pulse cites |
| Ni | **1728 K** | RSC; liquid density ESL (Ishikawa et al.) — do not copy Pd \(\Delta H_f\) |

- Default **local** `phase_fraction_liquid` unless cite-gated pyrometry /
  metallography supports bulk melt.
- Laser melt only when fluence / power cites support melt (Letts-class mW is
  **not** Pd melt validation).

### 5. Enhancement governance + claim tier

- Any exploratory multiplier from EM / thermionic / melt fraction is capped by
  repo `MAX_ENHANCEMENT_FACTOR` (\(10^5\); `physics_engine/constants.py`).
- Module `claim_tier` = **`speculative_exploratory`** until cite-gated lab MoE.
- Never raise empirical / validated tiers from these helpers alone.

### 6. Honesty locks (binding)

- `lenr_proved` remains **false**
- All `EQ-OPEN-*` remain **OPEN**
- No fabricated \(\sigma_Q\) / discovery MoE invention
- Kasagi pairing optics stay **A keep** (unchanged by this ADR)
- Markers stay **0.4.1-beta** on this Prefer-merge
- Path B / `CONFIRM_SWARM_*` / promote→`main` **not** armed from this ADR

### 7. Sequencing after this ADR

1. **This Prefer-merge:** ADR + governance constants + honesty tests (no full
   physics rate laws).
2. Prefer-merge **`liquid_phase_pd`** TheoryModule (3 modes + EM/thermionic +
   pipeline wiring) — follow-up slice.
3. Prefer-merge **`liquid_phase_ni`** TheoryModule — follow-up slice (parallel OK).
4. Viz morph / ENG-HS-10 / VIZ-12…16 densification only after engine exports
   finite host-keyed channels (existing #514 scaffold stays gap-honest).

## Consequences

- Science evidence `liquid_phase_status` moves **ON_HOLD → PHASE_B_ADR**
  (ADR accepted; TheoryModules still unregistered).
- Frontend `THEORY_VISUALIZATION_MAP` must **not** invent `liquid_phase_pd` /
  `liquid_phase_ni` theory ids until physics Prefer-merges land.
- Spacetime / viz channels `host.phase_fraction_liquid`, `heat.P_joule`,
  `heat.P_resistive`, `heat.P_photonic` stay **null / gap** until modules export
  values.
- Reviewers can cite this ADR as the design SOT for subsequent physics PRs.

## Governance code

Canonical machine-readable locks:

- `LENR_SIM_APP_v2/backend/app/physics_engine/liquid_phase_governance.py`
- Tests: `LENR_SIM_APP_v2/backend/tests/test_physics/test_liquid_phase_adr_honesty.py`
