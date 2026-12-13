# Baseline freeze 2026-12-12 (pre-Review 03)

Plan todo `p0-baseline-freeze`. Frozen on tip-dev `484936a4bc6a6fbdf40a840e38f871030c7403e9` (markers `0.4.3-beta`). No code or physics changed. `lenr_proved` stays false; all `EQ-OPEN-*` stay OPEN.

## Gate results (all green)

| Check | Result | Log |
|---|---|---|
| `check_ir.py` | PASS (117 IR equations) | `logs/check_ir.log` |
| `check_typed_proxies.py` | PASS | `logs/check_typed_proxies.log` |
| `diff_code_literals.py` | PASS | `logs/diff_code_literals.log` |
| `lake build` (Lean 4.14.0) | success, exit 0 | `logs/lake_build.log` |
| `pytest tests/test_physics` | 670 passed, 4 warnings (Review 03 saw 3) | `logs/pytest_test_physics.log` |
| Review 03 section 6 reproducer | every Review 03 value reproduced | `logs/review03_reproducer.log` |

Environment: Python 3.12 (backend venv: numpy 1.26.4, scipy 1.14.1; Review 03 used 2.3.5 / 1.17.0). Scripts run with system Python because the venv lacks PyYAML.

## Reproducer key values (old values for later diff notes)

- two-body diagnostic path: 0.0; shift 0.8 keV: 3.77707e17
- UQ (two_body, 256 draws, seed 12345): p05 1.1602e22, p50 3.0195e29, p95 1.2277e31
- fcc 4/a^3 = 6.7953e28 vs engine n_e/Z = 1.4783e27
- ULM `mass_threshold_ratio` 3.5310, `mass_sufficient` 0 at beta = 3
- screening x = 0.095: physical 100000 (capped), log10 raw 6.4776; x = 0.099: truncation error 0.40107

## Goldens (`goldens/`)

- `reviewer_packs/{q_campaign_demo,detector_weak_screen,cavitation_collapse_campaign,iccf27_hydration,high_prob_association_v1}` copied from `LENR_SIM_APP_v2/datasets/reviewer_packs/`
- `open_question_register.v1.json`
- `seeded_uq.json`: `propagate_rate_uncertainty` for two_body / three_body / trapped_state, seeds 12345 and 7, two (T, loading) cases; regenerate with `seeded_uq_snapshot.py` (verified byte-identical on re-run)

## Rules for later PRs

Every numeric change ships an old -> new diff note tagged with its Review 03 ID. Never update these goldens only to make tests pass. Regenerate scripts: `review03_reproducer.py`, `seeded_uq_snapshot.py` (run from `LENR_SIM_APP_v2/backend` with `PYTHONPATH=.`).
