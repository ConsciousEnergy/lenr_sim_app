# UMLENR benchmark pack download (v0.4.1-beta+)

**Status:** Live on tip-`dev` SPA + API. Aligns with Context draft
`umlenr-export-standard-v1` (additive; does not break `lenr-run-export-v1`).
Campaign pack index also lists **high_prob_association_v1** and
**driven_beam_metal_hydride_v1** (F08) for open review.

## Hard locks

- `lenr_proved: false`
- All five `EQ-OPEN-*` stay **OPEN**
- Simulation model output ≠ laboratory proof
- Null / explicit `unavailable` stubs beat fabrication (Bao 2023, Kasagi 2002 raw)
- Never invent calorimetric σ_Q; driven-beam relative enhancements must not
  inflate `MAX_ENHANCEMENT_FACTOR` (1e5 thermal/governance ceiling)

## Surfaces

| Surface | Endpoint / UI | Schema |
|---------|---------------|--------|
| Atomic run export | `POST /api/unified/export` (Unified Theory **JSON** button) | `lenr-run-export-v1` |
| P1–P6 benchmark pack | `GET /api/benchmark-packs/umlenr-p1-p6-v1/download` | `umlenr-benchmark-pack-v1` |
| Campaign pack index | `GET /api/docs/campaign-packs` (+ `/docs/reviewer-packets` table) | `lenr-campaign-pack-index-v1` |
| Campaign reviewer packs | `GET /api/docs/campaign-packs/{pack_id}/download` | `lenr-reviewer-pack-v1` zip |
| Honesty gate | `ExportHonestyModal` before every pack/export download | UI only |
| Researcher how-to | `/docs/researcher-review-pack` | served markdown |

## Pack layout (`umlenr-benchmark-pack-v1`)

```
umlenr-p1-p6-v1/
  PACK.json
  PROVENANCE.json          # umlenr-benchmark-pack-provenance-v1
  README.md
  INVENTORY-P1-P6.md
  json/
    lenr-run-export-v1_default.json
    unavailable_*.json
  priority-slices/
    P1_…P6_*_descriptor.json
```

Atomic runs remain `lenr-run-export-v1`. The pack **wraps** inventory + stubs +
one export envelope; it does not replace `/export`.

## UX

1. Unified Theory → **JSON** opens honesty modal → `POST /api/unified/export`
   (server envelope with citations / seed / claim tiers).
2. Unified Theory → **P1–P6 benchmark pack** or Docs → reviewer-packets index →
   honesty modal → zip download.
3. Campaign pack rows expose **Zip** with the same honesty modal for **all**
   committed packs (smoke fixture, demo, ICCF, high-prob, F08 driven-beam MH, …).

## Open-review campaign packs (examples)

| `pack_id` | What reviewers get |
|-----------|--------------------|
| `high_prob_association_v1` | Kasagi cite-gated MoE, Miles/Celani exploratory MoE, McKubre floor, association_screen subset |
| `driven_beam_metal_hydride_v1` | Nature 2025 / Nat Commun July 2026 cite-gates + explicit no-drive null (F08) |
| `iccf27_hydration` | ICCF-27 model-output hydrate with Kasagi MoE overlay |
| `umlenr-p1-p6-v1` | Priority-slice benchmark zip (separate schema; not a campaign JSON pack) |

## Out of scope (v1)

- Proteus push webhooks
- LENR-ARA private DAQ (`lenr-ara-daq-sample-v1` stays unavailable stub)
- Fabricated Bao / Kasagi 2002 time series
- Fabricated driven-beam numeric yield tables when source license does not allow import
