# Runtime manifest (Review 02 R2-12)

Public, read-only build identity for tip-`dev` Prefer-merge trains. Live Path B is already **`0.4.3-beta`** @ **`c8d018d`** — this package does **not** bump markers or authorize Path B.

## Endpoint

- `GET /api/version` (also `GET /version`)
- Schema: `lenr-runtime-manifest-v1`
- Fields: `app_version`, `git_sha`, `contract_version`, `engine_schema`, `run_export_schema`, `equation_ir_hash`, `paper_hash`, `dataset_manifest_hash`, `frontend_artifact_id`, `build_timestamp`
- Honesty: `lenr_proved: false`, `eq_open_status: all_five_OPEN`, `path_b_authorized: false`, `secrets_exposed: false`

Never put passwords, tokens, private keys, or internal hostnames in this payload.

## Frontend coherence

The SPA (`VersionCoherenceNotice`) shows its own `APP_VERSION` / `FRONTEND_BUILD_ID` beside the backend values from `/api/version`. The coherent **Runtime** caption lives in the shared site footer (`layout/Footer.jsx`); a mixed pair still renders a **visible warning** near the top of main content — never a silent fallback. Connectivity failures remain under `BetaNotice`.

## Lock file + env

Committed lock: `backend/app/data/runtime_manifest_lock.json` (hashes for Docker images that omit `formalization/` / paper markdown).

Prefer live tree hashes when present. Env overrides:

- `LENR_GIT_SHA` / `GITHUB_SHA`
- `LENR_EQUATION_IR_HASH`
- `LENR_PAPER_HASH`
- `LENR_DATASET_MANIFEST_HASH`
- `LENR_FRONTEND_ARTIFACT_ID` / `VITE_BUILD_ID`
- `LENR_BUILD_TIMESTAMP`

## Export / browser replay

UMLENR benchmark pack `PROVENANCE.json` embeds `runtime_manifest`. The default `lenr-run-export-v1` envelope carries the same hashes under `provenance`. Release gate: retrieve one pack, compare version/schema/hashes to `/api/version` with exact identity tolerance for those tokens.

## README sync

Root `README.md` badges and cite strings must track the four `APP_VERSION` markers (currently **0.4.3-beta**). Do not treat README prose as a Path B authorization.
