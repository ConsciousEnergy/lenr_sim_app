# Agent and contributor current truth (tip-main / tip-dev markers = v0.4.4-beta after this promote of tip-`dev` `759cc1b` / #651; live Path B still v0.4.3-beta @ `3349e9c` / #599 until separate Path B; revert = Swarm v0.3.9-beta)

Short map for humans and Cursor agents. Prefer this over stale trackers.

## Version trains

| Branch | Markers must be | Role |
|--------|-----------------|------|
| `main` | **`0.4.4-beta`** | Public Swarm release line (Traefik SPA + API); ship / hotfix; tip after this promote carries tip-`dev` **`759cc1b`** / #651 (markers **0.4.4-beta**); live Path B still **`0.4.3-beta`** (`3349e9c` / #599) until separate Path B; revert = Swarm v0.3.9-beta |
| `dev` | **`0.4.4-beta`** | Integration tip after Prefer-merge freeze through **#649** plus marker bump **#651**; **never** auto-deployed by `deploy.yml` |

Four markers (must match within a branch):

- `LENR_SIM_APP_v2/backend/app/core/config.py` → `APP_VERSION`
- `LENR_SIM_APP_v2/frontend/package.json` → `"version"`
- `LENR_SIM_APP_v2/frontend/src/config/version.js` → `APP_VERSION`
- `LENR_SIM_APP_v2/infrastructure/docker/Dockerfile.backend` → `BUILD_VERSION`

Do **not** bump `main` markers except via a controlled promote PR from `dev`.
Branching policy: [`.github/BRANCHING.md`](.github/BRANCHING.md).

## Live share vs tip

| Surface | Meaning |
|---------|---------|
| `https://api.conscious.energy` | Public Swarm API (Traefik on share manager `1280333` / `185.211.4.66`). Live **`0.4.3-beta`** (Path B tip-`main` @ **`3349e9c`** / #599) until separate Path B of this 0.4.4 promote; revert = **0.3.9-beta**. |
| `https://lenr-sim-beta.conscious.energy` | Same-origin Traefik SPA + API on the Swarm share host (Compose stack retired; keep Compose rollback tag/images ≥1 release). See [`LIVE_SHARE_STATUS.md`](LENR_SIM_APP_v2/docs/v0.3.7-beta/LIVE_SHARE_STATUS.md). |
| `https://app.conscious.energy` | Cloudflare Pages SPA → API at `api.conscious.energy` (split-origin; apex/`www` stay WordPress). |
| `main` | Tip markers **0.4.4-beta** after this promote of tip-`dev` `759cc1b` / #651; ship via Ansible / SSH — **not** auto from bare push. Live Path B stays **`3349e9c`** / **0.4.3-beta** until separate Path B. |
| `dev` | Integration tip (`0.4.4-beta` markers); Prefer-merge freeze through **#649** plus **#651**; **never** auto-deployed by `deploy.yml`. Live share remains **0.4.3-beta** until Path B. |

Self-hosted CI **online:** dedicated Hostinger KVM2 `2012566` / `45.93.100.251`
(runner `lenr-ci-1`, labels `self-hosted,linux,x64,lenr-ci`). Share must keep
**no** `.runner`. `lenr-ci-smoke` **fails** on share unless repo var
`LENR_CI_ALLOW_SHARE=1`. Keep `deploy.yml` off `lenr-ci`. Never expose `VPS_*`
to PR jobs. Runbook:
[`LENR_SIM_APP_v2/docs/v0.3.7-beta/SELF_HOSTED_RUNNER.md`](LENR_SIM_APP_v2/docs/v0.3.7-beta/SELF_HOSTED_RUNNER.md).
Proof: `LENR_SIM_APP_v2/infrastructure/scripts/prove-dedicated-lenr-ci.sh`
(exit 0 only when dedicated exists, share clean, beta healthy, smoke on dedicated).
Dual KVM2 topology + operator lab — see
[`docs/v0.3.8-beta/FULL_STACK_BUILD_UNLOCK.md`](LENR_SIM_APP_v2/docs/v0.3.8-beta/FULL_STACK_BUILD_UNLOCK.md),
[`TWO_KVM2_SWARM_TOPOLOGY.md`](LENR_SIM_APP_v2/docs/v0.3.8-beta/TWO_KVM2_SWARM_TOPOLOGY.md),
[`SWARM_OPERATOR_LAB.md`](LENR_SIM_APP_v2/docs/v0.3.8-beta/SWARM_OPERATOR_LAB.md),
[`D4S_DFORCE_OPERATOR.md`](LENR_SIM_APP_v2/docs/v0.3.8-beta/D4S_DFORCE_OPERATOR.md)
(optional D-Force/`d4s` Swarm TUI), and
[`DUAL_KVM2_SWARM_READINESS.md`](LENR_SIM_APP_v2/docs/v0.3.8-beta/DUAL_KVM2_SWARM_READINESS.md).
UMLENR Goal 1 pack (portable hub PR — program hub, not a renamed sim README):
[`docs/program/UMLENR_GOAL1_HUB_PACK/`](LENR_SIM_APP_v2/docs/program/UMLENR_GOAL1_HUB_PACK/README.md).
Scope matrix / later goals (Purple, ARA↔Sim, DAQ):
[`SCOPE_AND_MATURITY.md`](LENR_SIM_APP_v2/docs/program/UMLENR_GOAL1_HUB_PACK/SCOPE_AND_MATURITY.md),
[`LATER_GOALS.md`](LENR_SIM_APP_v2/docs/program/UMLENR_GOAL1_HUB_PACK/LATER_GOALS.md).
Purple is **not** a cutover gate (D-Force remains near-term optional TUI).
Docs map: [`docs/v0.3.8-beta/README.md`](LENR_SIM_APP_v2/docs/v0.3.8-beta/README.md).

Workflows default to `["self-hosted","linux","x64","lenr-ci"]` when
`LENR_CI_RUNS_ON` is unset. Set the variable to `["ubuntu-latest"]` only to force hosted.

## Cutover map (historical → live)

| Stage | When | Confirm env | Doc |
|-------|------|-------------|-----|
| Compose share (retired) | was v0.3.8-beta public on `main` | `VPS_*` / SSH ship — Compose stack down; rollback tag retained | [`docs/v0.3.7-beta/LIVE_SHARE_STATUS.md`](LENR_SIM_APP_v2/docs/v0.3.7-beta/LIVE_SHARE_STATUS.md) |
| Staging Swarm (retired) | prep / dry-run on KVM1 | `CONFIRM_SWARM_0_3_8=I_STAGING_0_3_8` | [`docs/v0.3.8-beta/STAGING_SWARM_DRY_RUN.md`](LENR_SIM_APP_v2/docs/v0.3.8-beta/STAGING_SWARM_DRY_RUN.md) — KVM1 now prod worker+obs |
| **Public Swarm (live)** | **v0.3.9-beta** cutover **2026-10-31**; train now **0.4.3-beta** via Path B (`3349e9c` / #599) | was `CONFIRM_SWARM_0_3_9=I_CUTOVER_0_3_9` (unset post-window) | [`docs/v0.3.9-beta/SWARM_PUBLIC_CUTOVER.md`](LENR_SIM_APP_v2/docs/v0.3.9-beta/SWARM_PUBLIC_CUTOVER.md) — Traefik SPA on `lenr-sim-beta` + API on `api.`; Pages `app.` optional/active |

Topology diagrams (hardware ↔ Swarm, legends, storage) — diagram SOT:
[`docs/v0.3.8-beta/THREE_NODE_SWARM_TOPOLOGY.md`](LENR_SIM_APP_v2/docs/v0.3.8-beta/THREE_NODE_SWARM_TOPOLOGY.md).
Node labels: `app=true` / `observability=true` via
[`join-workers.yml`](LENR_SIM_APP_v2/infrastructure/ansible/playbooks/join-workers.yml).

Do **not** re-arm public Swarm apply without a new announced window + confirm.
Do **not** close any `EQ-OPEN-*`.

## Dense PRs

Short-lived branches → squash to **`dev`** (default) or `main` (0.4.4 hotfix after this promote; live share remains 0.4.3 until Path B).
Prefer **one topic per PR**.

- **CI / ops / onboarding** PRs: workflows, runner runbook, cutover docs — this track.
- **Academic review** PRs: ledger, proof matrix, CMNS/Theory Paper honesty, Lean — **separate** branches; do not rewrite claim text from CI/infra PRs.

See [`.github/BRANCHING.md`](.github/BRANCHING.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Science / academic review (parallel; source of truth)

Point here; do not duplicate claim rows in ops PRs:

- [`PHYSICS_MATURITY_LEDGER.md`](LENR_SIM_APP_v2/docs/v0.3.7-beta/PHYSICS_MATURITY_LEDGER.md)
- [`PROOF_MATRIX.md`](LENR_SIM_APP_v2/docs/v0.3.7-beta/PROOF_MATRIX.md)
- [`GOALS.md`](LENR_SIM_APP_v2/docs/v0.3.7-beta/GOALS.md) — `EQ-OPEN-*` stay OPEN

## Local gates (minimum before PR)

- Backend slice: `cd LENR_SIM_APP_v2/backend && python -m pytest …` for touched tests
- Frontend: `npm ci && npm run lint && npm test && npm run build` when UI changes
- Version consistency: all four markers identical **on the PR’s base train**
- Release skill: [`.cursor/skills/release-quality-gate/SKILL.md`](.cursor/skills/release-quality-gate/SKILL.md)

Docs/academic-only PRs intentionally skip frontend-e2e / full Python matrix once path filters land in `test.yml`.
