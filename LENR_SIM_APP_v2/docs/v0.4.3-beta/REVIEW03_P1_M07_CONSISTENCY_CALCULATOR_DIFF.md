# Review 03 P1 M07: experimental consistency calculator, old → new diff note

Review ID: **Review 03 §4 / M07** (plan todo `p1-m07-consistency-calculator`). Base: `dev@39305b45` (#619 merged).
Markers stay `0.4.3-beta`. `lenr_proved` stays `false`. All five `EQ-OPEN-*` stay OPEN. No claim tier changes. No golden or fixture was edited.

`decide-uq-default-and-epsilon` is still open. The calculator requires an explicit deposited fraction ε and does **not** default ε to 1.0.

## What Review 03 asked

1. Forward model: channel rate → deposited energy, product inventory, detector response, residuals.
2. Inverse required rate `P / (ε Q)` with ε > 0 and a named momentum/energy sink.
3. Reproduce the §4 table (1 mW → 2.62×10⁸ s⁻¹ … 10 W → 2.62×10¹² s⁻¹, plus ⁴He/day) and partial-deposition cases.
4. Q is set per channel. Never 23.85 MeV on the neutron branch. 4D/TSC = 47.6 MeV per event (two alphas).
5. Keep produced, recovered and detected counts separate.
6. Label outputs as conditional requirements, not predicted yields.

## What this change does

New additive modules, not in the theory registry and not imported by scoring, `decision_oracle`, or EQ-OPEN helpers:

| Surface | Role |
|---|---|
| `backend/app/physics_engine/consistency_channels.py` | Per-channel Q, products, recommended sink, claim tier |
| `backend/app/physics_engine/consistency_calculator.py` | Inverse `P/(εQ)`, forward chain, §4 named full-deposition table |
| `GET/POST /api/physics/consistency-calculator` | Channels, §4 table, inverse/forward compute |
| `/consistency-calculator` | UI; ε field starts empty |

### Channels and Q

| Channel | Q | Products | Notes |
|---|---|---|---|
| `dd_he4_23p85_mev_account` | 23.85 MeV | ⁴He × 1 | Hypothetical energy account for §4; not a measured D+D branch |
| `dd_n_he3` | 3.269 MeV | n, ³He | Neutron branch; **never** 23.85 MeV |
| `dd_p_t` | 4.033 MeV | p, T | Tabulated D(d,p)T |
| `dd_gamma_he4` | 23.847 MeV | γ, ⁴He | Radiative capture; distinct from the 23.85 MeV account |
| `tsc_4d_2he4_47p6_mev` | 47.6 MeV / event | ⁴He × 2 | Claimed TSC products, not fact; exploratory tier |

Tabulated D+D Q values come from `get_sfactor_parameters`. The existing 23.8 MeV `power_q_channel` proxy is unchanged (different scenario).

### Inverse

`required_event_rate = P / (ε Q_J)` with `Q_J = Q_MeV × 10⁶ × e`.

- ε omitted, ≤ 0, > 1, or non-finite → error / HTTP 422.
- Empty or missing sink → error / HTTP 422.
- Partial deposition: required rate scales as `1/ε` (ε = 0.5 needs twice the ε = 1 rate).

The §4 table is a **named full-deposition case** (`ε = 1`, sink `lattice_or_third_body`) for reproducing Review 03 §4. That is not a calculator default.

Independent fixtures live in `review03_reference_values.py` (no calculator import). Tests compare the table to those fixtures.

### Forward

For event rate `R` and duration `Δt`:

- deposited power `R · ε · Q_J`
- deposited energy `R · ε · Q_J · Δt`
- produced counts `R · multiplicity · Δt`
- recovered = produced × recovery efficiency, or `null` / `not_supplied` if recovery is omitted
- detected = recovered × detection efficiency only when both recovery and detection are supplied; otherwise `null`

Heat residual and count residuals are reported only when observations are supplied. Produced, recovered and detected are never collapsed into one count.

### Honesty

Every payload carries `output_kind: conditional_requirement`, `predicted_yield: false`, `lenr_proved: false`, `closes_eq_open: false`, `rh_theta_scoring: false`.

This PR does not start Lean L03, TSC benchmarks, or later P2 items. Ledger / proof-matrix sync is a later todo.

## Gates

- Backend: `tests/test_physics/test_consistency_calculator.py`, `tests/test_integration/test_consistency_calculator_api.py`, plus `tests/test_physics`
- Frontend: lint, Jest, build; Playwright stub of the calculator page
- Four version markers remain `0.4.3-beta`
