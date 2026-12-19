"""Freeze seeded UQ outputs (all rate modes) pre-Review 03. Run from LENR_SIM_APP_v2/backend; prints JSON."""
import json
from app.physics_engine.unified_lenr_model.config import SimulationConfig
from app.physics_engine.unified_lenr_model.reaction_rate_uq import propagate_rate_uncertainty

out = {}
for temperature, loading in ((380, 0.9), (300, 0.8)):
    cfg = SimulationConfig(temperature=temperature, loading_ratio=loading)
    for mode in ("two_body", "three_body", "trapped_state"):
        for seed in (12345, 7):
            r = propagate_rate_uncertainty(cfg, mode=mode, n_samples=256, seed=seed, material_key="palladium")
            out[f"T{temperature}_L{loading}_{mode}_seed{seed}"] = r.as_dict()
print(json.dumps(out, indent=2, sort_keys=True, default=str))
