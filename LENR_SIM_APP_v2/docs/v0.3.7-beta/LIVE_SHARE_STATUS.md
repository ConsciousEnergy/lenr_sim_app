# Live share status

> **Current train (operator truth):** markers / tip-`main` / live Path B =
> **`0.4.3-beta`**. tip-`main` / live Path B = **`c8d018d`** (#582 promote of
> tip-`dev` through 0.4.3 marker bump). tip-`dev` Prefer-merges ahead (Review 02
> #587–#592) without claiming tip-`main` includes them; markers stay **0.4.3**
> (no 0.4.4 bump unless Diadon arms). Revert = Swarm **v0.3.9-beta**. Prefer root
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
| Live Path B | **`0.4.3-beta`** @ `c8d018d` (#582) | Current; see [`AGENTS.md`](../../../AGENTS.md) |
| `main` tip | **`0.4.3-beta`** @ `c8d018d` (#582) | Promote through 0.4.3 bump; **missing** tip-`dev` Review 02 #587–#592 |
| `dev` tip | **`0.4.3-beta`** Prefer-merge tip | Review 02 Prefer-merges #587–#592 ahead of tip-`main`; no 0.4.4 bump |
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
