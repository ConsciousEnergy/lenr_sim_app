# Live share status

> **Current train (operator truth):** tip-`dev` markers = **`0.4.4-beta`**
> after the armed Prefer-merge bump. tip-`main` / live Path B remain
> **`0.4.3-beta`**. Live Path B SHA verified as **`3349e9c`** (#599): public
> `/api/health` and `/api/version` report `0.4.3-beta` (`git_sha` is null);
> SPA assets `index-C8Sfb-kF.js` / `vendor-4KYnH7ae.js` Last-Modified
> **2026-12-11 10:19:42 GMT** match the #599 Path B ship record. This bump
> does **not** ship. Revert = Swarm **v0.3.9-beta**. Prefer root
> [`AGENTS.md`](../../../AGENTS.md) over the archive probe tables below — do not
> treat the 2026-11-02 **0.3.9-beta** rows as sole current live truth.

## Archive probe (v0.3.9-beta Swarm cutover era)

Probed **2026-11-02** (post-0.3.9 public Swarm cutover **2026-10-31**). The
share host (`1280333` / `185.211.4.66`) is the **Swarm manager** running Traefik
+ Postgres; KVM1 is the **worker** (`app=true`, `observability=true`). Compose
+ Caddy is **retired** on this host — keep Compose rollback tag/images ≥ one
release (see cutover step 8).

### What worked at that probe (historical)

| URL | DNS / edge | `/api/health` | App version reported |
|-----|------------|---------------|----------------------|
| `https://api.conscious.energy` | **A → `185.211.4.66`** (Traefik) | **200** healthy, DB connected | **`0.3.9-beta`** (archive probe) |
| `https://lenr-sim-beta.conscious.energy` | **A → `185.211.4.66`** (Traefik SPA + API) | **200** healthy, DB connected | **`0.3.9-beta`** (archive probe) |
| `https://app.conscious.energy` | Cloudflare Pages → API at `api.` | SPA origin (split CORS) | Pages build train |

**Shareable API / same-origin SPA:**  
https://lenr-sim-beta.conscious.energy  

**Split-origin Pages SPA:**  
https://app.conscious.energy  

Operator probe (use the **current** train from [`AGENTS.md`](../../../AGENTS.md);
do not invent probe numbers here):

```bash
EXPECT_VERSION=0.4.3-beta \
  ./LENR_SIM_APP_v2/infrastructure/vps/scripts/verify-beta-share.sh
# or:
curl -fsS https://api.conscious.energy/api/health | jq .
curl -fsS https://lenr-sim-beta.conscious.energy/api/health | jq .
```

### Release line vs tip (pointer)

| Surface | Ref | Notes |
|---------|-----|-------|
| Live Path B | **`0.4.3-beta`** @ `3349e9c` (#599) | Verified 2026-12-18 PT: health/version `0.4.3-beta`; SPA Last-Modified matches #599 ship. See [`AGENTS.md`](../../../AGENTS.md) |
| `main` tip | **`0.4.3-beta`** @ `3349e9c` (#599) | Footer-strip promote; **missing** later tip-`dev` Prefer-merges and 0.4.4 markers |
| `dev` tip | **`0.4.4-beta`** after this bump | Prefer-merge freeze through #649; not promoted; not Path B |
| Revert | Swarm **v0.3.9-beta** | Unchanged |
| Archive probe (2026-11-02) | `0.3.9-beta` tables above | Historical only |
| Compose rollback | `/opt/lenr-sim/.rollback-image-tag` → prior train | Images retained on share for ≥1 release |

## Intended public name — still blocked by DNS

| URL | DNS today | Result |
|-----|-----------|--------|
| `https://lenr-simp-app.conscious.energy` | **CNAME → `conscious.energy`** (WordPress) | Does **not** reach the VPS |

Prefer **`app.conscious.energy`** (Pages) or **`lenr-sim-beta`** (same-origin).
Apex/`www` stay WordPress. See
[`../v0.3.8-beta/DNS_AND_HOSTINGER_DECISIONS.md`](../v0.3.8-beta/DNS_AND_HOSTINGER_DECISIONS.md).

## CI placement (must stay true)

| Host | Role |
|------|------|
| Share `1280333` / `185.211.4.66` | Swarm manager / public Traefik — **no** `.runner` |
| KVM1 `2071323` / `31.220.55.113` | Swarm worker + observability |
| CI `2012566` / `45.93.100.251` | `lenr-ci-1` (`self-hosted,linux,x64,lenr-ci`) |

Never put `VPS_*` on `lenr-ci` PR jobs. Runbook:
[`SELF_HOSTED_RUNNER.md`](./SELF_HOSTED_RUNNER.md).

## Honesty (unchanged)

- `lenr_proved` remains **false**
- All `EQ-OPEN-*` stay **OPEN**
- Research-preview only — not a laboratory or energetic-freedom claim
