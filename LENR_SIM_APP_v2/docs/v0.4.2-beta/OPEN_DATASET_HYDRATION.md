# Open dataset hydration (0.4.3 Prefer-merge track on 0.4.2 markers)

Honesty-safe expansion of high-probability EMP regimes and F08 driven-beam
metal-hydride benchmarks for open review. Markers stay **0.4.2-beta**.

## Hard locks

- `lenr_proved: false`
- All five `EQ-OPEN-*` stay **OPEN**
- Never fabricate calorimetric σ_Q
- RH/theta never enter discovery scoring
- Driven-beam relative enhancements must **not** inflate `MAX_ENHANCEMENT_FACTOR` (1e5)

## Packs

| Path | Role |
|------|------|
| `datasets/reviewer_packs/high_prob_association_v1/` | Kasagi cite-gated MoE, Miles/Celani exploratory, McKubre floor, association_screen + ICCF Kasagi model-output subset |
| `datasets/reviewer_packs/driven_beam_metal_hydride_v1/` | Nature 2025 / Nat Commun July 2026 cite-gates + explicit no-drive null (F08) |
| `datasets/literature_driven_beam_mh.v1.json` | Corpus SOT for F08 rows; no-drive synthetic uses typed `not_measured` / `value_W: null` (R2-03) and `import_source=Synthetic` (F13 — excluded from empirical likelihood by construction) — not a measured `0.0`; external-drive ≠ ambient-heat |
| `datasets/driven_beam_mh_benchmark_provenance.v1.json` | F08 numerical provenance: synthetic primary arrays, source hashes, domain, uncertainties, held-out residuals (not digitized publisher tables) |

## Reviewer access (no SSH)

1. SPA `/docs/reviewer-packets` → campaign pack index + **Zip** (honesty modal)
2. `GET /api/docs/campaign-packs` → JSON index
3. `GET /api/docs/campaign-packs/{pack_id}/download` → zip
4. `GET /api/benchmark-packs/umlenr-p1-p6-v1/download` → UMLENR P1–P6 pack
5. `/docs/researcher-review-pack` → hydrate / EMP vs model_output honesty

## Local SQL hydrate (dev/staging)

```bash
cd LENR_SIM_APP_v2/backend
python -m app.scripts.seed_database --force --hydrate-high-prob
# optional large demo:
python -m app.scripts.seed_database --force --hydrate-demo
```

Rebuild packs after corpus edits:

```bash
python -m app.scripts.build_high_prob_association_pack
python -m app.scripts.build_driven_beam_benchmark_provenance
python -m app.scripts.build_driven_beam_mh_pack
```
