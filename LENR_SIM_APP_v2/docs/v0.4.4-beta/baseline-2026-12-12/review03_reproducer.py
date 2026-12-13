"""Review 03 section 6 reproducer, frozen verbatim (print-only). Run from LENR_SIM_APP_v2/backend."""
from math import expm1, pi, sqrt
from scipy import constants as k
from app.physics_engine.screening_kernel import compute_screening_enhancement
from app.physics_engine.unified_lenr_model.config import SimulationConfig
from app.physics_engine.unified_lenr_model import cross_sections as xs
from app.physics_engine.unified_lenr_model.reaction_rate_engine import compute_three_body_rate
from app.physics_engine.unified_lenr_model.reaction_rate_uq import propagate_rate_uncertainty

cfg = SimulationConfig(temperature=380, loading_ratio=0.9)
p = xs.calculate_tunneling_probability(cfg, 40.3)
print("diagnostic path", xs.calculate_reaction_rate(cfg, p))
for shift in (0.0, 0.8):
    print(shift, xs.calculate_reaction_rate(cfg, 40.3, screening_energy_keV=shift))
uq = propagate_rate_uncertainty(cfg, mode="two_body", n_samples=256,
                                seed=12345, material_key="palladium")
print(uq.as_dict()["credible_interval"])
host = cfg.host_material
print("fcc and engine densities", 4/host.lattice_constant**3,
      host.electron_density/host.atomic_number)
print(compute_three_body_rate(cfg, mass_renormalization=3).provenance)
for energy, u in [(10, 0.95), (100, 9.9)]:
    r = compute_screening_enhancement(temperature_k=energy*k.e/(1.5*k.k),
                                      screening_potential_ev=u)
    x, eta = r["ue_over_e"], r["sommerfeld_parameter"]
    shifted = 2*pi*eta*(1-1/sqrt(1+x))
    print(x, r["physical_enhancement"], r["log10_enhancement_raw"],
          expm1(r["exponent_raw"]-shifted))
