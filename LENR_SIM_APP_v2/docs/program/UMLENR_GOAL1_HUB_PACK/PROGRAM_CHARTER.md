# Conscious Energy program charter (Goal 1)

## Purpose

UMLENR is the public **umbrella hub** for the Conscious Energy program. Child
products keep their own repos and release cadences; the hub owns shared
narrative, schemas, registries, and release manifests.

## In scope (Goal 1)

- Docs-first baseline under `docs/program/`
- Registry of child repositories and their trust roles
- Schema ownership rules (who publishes, who consumes)
- Example release manifest format
- GitHub Project tracking for Goal 1 → public beta readiness
- Clear pointers to LENR-Sim infrastructure as the reference stack

## Out of scope (Goal 1)

- Closing scientific `EQ-OPEN-*` items (remain OPEN in LENR-Sim ledgers)
- Re-arming public Swarm / Path B or Cloudflare apex cutover from the hub
- Merging private LENR-ARA DAQ into public UMLENR
- Rewriting LENR-Sim Swarm / share topology
- Purchasing VPS or applying Terraform from the hub repo

## Child surfaces

| Surface | Repo / home | Public? | Notes |
|---------|-------------|---------|-------|
| Program hub | `ConsciousEnergy/UMLENR` | Yes | Docs, schemas, registries |
| LENR-Sim app | `ConsciousEnergy/lenr_sim_app` | Yes | Public beta Compose → Swarm |
| LENR-ARA DAQ | Private early `LENR_ARA` (hub registry `lenr-ara`) | No | Separate host/secrets; DAQ trust plane |
| Project Proteus | TBD under org | Mixed | Refresh after hub baseline |
| Marketing site | WordPress.com → Astro/Pages | Yes | Apex phase-1 stays WP.com |

Sim pillar maturity (public hub chips): live Path B research preview on Swarm (Traefik SPA + API; Compose share retired) — **0.4.2-beta** live / tip heading toward **0.4.3-beta** (markers still **0.4.2-beta** until Diadon bump). See [`SCOPE_AND_MATURITY.md`](SCOPE_AND_MATURITY.md) and repo-root `AGENTS.md`.

## Decision rights

| Topic | Decides in |
|-------|------------|
| Program narrative / registries | UMLENR hub PRs |
| Swarm / Traefik / Terraform apply | `lenr_sim_app` ops + confirm strings |
| Scientific claim maturity | LENR-Sim ledger / proof matrix PRs |
| DAQ hardware & private data | LENR-ARA owners (never CI runners) |

## Status language (public hub)

- Hub / program: **In Development**
- LENR-Sim: public research preview (child product — not the whole program)
- LENR-ARA + DAQ: **Coming soon** (no private clone URLs on the public hub README)
- See [`SCOPE_AND_MATURITY.md`](SCOPE_AND_MATURITY.md)
