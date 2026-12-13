"""Review 03 P0-03: host-site, electron and interstitial densities stay separate.

Reference numbers come from ``review03_reference_values`` (no ``app`` imports)
or are written out from the crystal formula here. ``lenr_proved`` stays false;
no claim tier or EQ-OPEN status is touched.
"""

from __future__ import annotations

import dataclasses
import math

import pytest
from scipy import constants as const

from app.physics_engine.unified_lenr_model.config import MaterialProperties, SimulationConfig
from app.physics_engine.unified_lenr_model.cross_sections import calculate_reaction_rate
from app.physics_engine.unified_lenr_model.host_densities import (
    SITE_DENSITY_CROSS_CHECK_REL_TOL,
    compute_host_densities,
)
from app.physics_engine.unified_lenr_model.reaction_identity import (
    reaction_identity_for_request,
    resolve_reaction_identity,
)
from app.physics_engine.unified_lenr_model.reaction_rate_engine import (
    compute_three_body_rate,
    compute_trapped_state_rate,
)
from tests.test_physics import review03_reference_values as ref

pytestmark = pytest.mark.physics

HOSTS = (
    "palladium", "nickel", "titanium", "lithium", "graphite",
    "silicon_carbide", "zirconium", "constantan",
)

#: Host formula units per conventional cell and cell geometry, written out
#: independently of ``CRYSTAL_STRUCTURES``.
EXPECTED_CELL = {
    "palladium": (4, "cubic"),
    "nickel": (4, "cubic"),
    "titanium": (2, "hexagonal"),
    "lithium": (2, "cubic"),
    "graphite": (4, "hexagonal"),
    "silicon_carbide": (4, "cubic"),
    "zirconium": (2, "hexagonal"),
    "constantan": (4, "cubic"),
}


def _expected_crystal_density(host: MaterialProperties, key: str) -> float:
    per_cell, cell = EXPECTED_CELL[key]
    a = host.lattice_constant
    volume = a**3 if cell == "cubic" else math.sqrt(3.0) / 2.0 * a**2 * host.lattice_constant_c
    return per_cell / volume


@pytest.mark.parametrize("key", HOSTS)
def test_site_density_follows_each_host_structure(key: str) -> None:
    host = MaterialProperties.from_name(key)
    assert host.host_site_density_m3 == pytest.approx(_expected_crystal_density(host, key), rel=1e-12)


@pytest.mark.parametrize("key", HOSTS)
def test_site_density_cross_checks_against_bulk_density(key: str) -> None:
    host = MaterialProperties.from_name(key)
    densities = compute_host_densities(host, loading_ratio=0.9)
    n_bulk = host.mass_density_kg_m3 * const.N_A / (host.atomic_mass * 1e-3)
    assert densities.bulk_site_density_m3 == pytest.approx(n_bulk)
    assert densities.site_density_cross_check == "consistent"
    assert abs(densities.host_site_density_m3 / n_bulk - 1.0) <= SITE_DENSITY_CROSS_CHECK_REL_TOL


def test_fcc_formula_is_not_applied_to_bcc_or_hcp_hosts() -> None:
    lithium = MaterialProperties.lithium()
    titanium = MaterialProperties.titanium()
    assert lithium.host_site_density_m3 == pytest.approx(2.0 / lithium.lattice_constant**3)
    assert lithium.host_site_density_m3 != pytest.approx(
        ref.fcc_site_density(lithium.lattice_constant), rel=0.1
    )
    assert titanium.host_site_density_m3 != pytest.approx(
        ref.fcc_site_density(titanium.lattice_constant), rel=0.1
    )


def test_pd_densities_are_separate_quantities() -> None:
    densities = SimulationConfig(loading_ratio=0.9).host_densities()
    n_host = ref.fcc_site_density(ref.PD_LATTICE_CONSTANT_M)
    assert densities.host_site_density_m3 == pytest.approx(n_host, rel=1e-12)
    assert densities.occupied_interstitial_density_m3 == pytest.approx(0.9 * n_host, rel=1e-12)
    assert densities.mobile_electron_density_m3 == ref.PD_ENGINE_ELECTRON_DENSITY_M3
    assert densities.total_electron_density_m3 == pytest.approx(
        ref.PD_ATOMIC_NUMBER * n_host + 0.9 * n_host, rel=1e-12
    )


def test_old_to_new_pd_density_ratio_matches_review03_gap() -> None:
    old = ref.PD_ENGINE_ELECTRON_DENSITY_M3 / ref.PD_ATOMIC_NUMBER
    new = SimulationConfig().host_material.host_site_density_m3
    assert new / old == pytest.approx(ref.PD_DENSITY_GAP["density"], rel=1e-2)
    assert (new / old) ** 2 == pytest.approx(ref.PD_DENSITY_GAP["n_squared"], rel=1e-3)


def _doubled_mobile_electrons(cfg: SimulationConfig) -> SimulationConfig:
    host = dataclasses.replace(cfg.host_material, electron_density=2.0 * cfg.host_material.electron_density)
    return dataclasses.replace(cfg, host_material=host)


def test_doubling_mobile_electrons_leaves_sites_and_rates_unchanged() -> None:
    base = SimulationConfig(temperature=380.0, loading_ratio=0.9)
    doubled = _doubled_mobile_electrons(base)
    b, d = base.host_densities(), doubled.host_densities()
    assert d.mobile_electron_density_m3 == 2.0 * b.mobile_electron_density_m3
    assert d.host_site_density_m3 == b.host_site_density_m3
    assert d.occupied_interstitial_density_m3 == b.occupied_interstitial_density_m3
    assert d.total_electron_density_m3 == b.total_electron_density_m3
    assert (
        compute_trapped_state_rate(doubled).provenance["n_sites_m3"]
        == compute_trapped_state_rate(base).provenance["n_sites_m3"]
    )
    three_base, three_doubled = compute_three_body_rate(base), compute_three_body_rate(doubled)
    assert three_doubled.provenance["n_d_m3"] == three_base.provenance["n_d_m3"]
    assert three_doubled.provenance["n_e_m3"] == 2.0 * three_base.provenance["n_e_m3"]


def test_trapped_state_sites_use_host_site_density() -> None:
    cfg = SimulationConfig(temperature=380.0, loading_ratio=0.9)
    n_d = ref.fcc_site_density(ref.PD_LATTICE_CONSTANT_M) * 0.9
    provenance = compute_trapped_state_rate(cfg).provenance
    assert provenance["n_sites_m3"] == pytest.approx(0.5 * n_d, rel=1e-12)
    assert provenance["occupied_interstitial_density_m3"] == pytest.approx(n_d, rel=1e-12)


def test_sample_corrections_scale_the_documented_quantities() -> None:
    ideal = SimulationConfig(loading_ratio=0.8).host_densities()
    expanded = SimulationConfig(loading_ratio=0.8, lattice_expansion_ratio=1.035).host_densities()
    porous = SimulationConfig(loading_ratio=0.8, porosity=0.2).host_densities()
    partial = SimulationConfig(loading_ratio=0.8, active_fraction=0.5).host_densities()
    assert expanded.host_site_density_m3 == pytest.approx(ideal.host_site_density_m3 / 1.035**3)
    assert porous.host_site_density_m3 == pytest.approx(0.8 * ideal.host_site_density_m3)
    assert partial.host_site_density_m3 == ideal.host_site_density_m3
    assert partial.occupied_interstitial_density_m3 == pytest.approx(
        0.5 * ideal.occupied_interstitial_density_m3
    )
    assert ideal.crystal_site_density_m3 == expanded.crystal_site_density_m3


@pytest.mark.parametrize(
    "kwargs",
    [
        {"lattice_expansion_ratio": 0.0},
        {"lattice_expansion_ratio": math.nan},
        {"porosity": 1.0},
        {"porosity": -0.1},
        {"active_fraction": 1.5},
        {"active_fraction": -0.1},
    ],
)
def test_invalid_sample_corrections_are_rejected(kwargs: dict) -> None:
    with pytest.raises(ValueError):
        SimulationConfig(**kwargs).host_densities()


def _host_without(**overrides) -> MaterialProperties:
    return dataclasses.replace(MaterialProperties.palladium(), **overrides)


def test_bulk_density_is_the_fallback_when_structure_is_unknown() -> None:
    host = _host_without(crystal_structure=None)
    densities = compute_host_densities(host, loading_ratio=0.9)
    assert densities.site_density_source == "bulk_density_rho_NA_over_M"
    assert densities.site_density_cross_check == "not_checkable"
    assert densities.host_site_density_m3 == pytest.approx(
        ref.molar_number_density(ref.PD_DENSITY_KG_M3, ref.PD_MOLAR_MASS_KG_MOL)
    )


def test_unknown_host_sites_mean_rates_are_not_computed() -> None:
    cfg = SimulationConfig(
        temperature=1e7, host_material=_host_without(crystal_structure=None, mass_density_kg_m3=None)
    )
    assert cfg.host_densities().host_site_density_m3 is None
    assert resolve_reaction_identity(cfg).rate_status == "population_unknown"
    assert calculate_reaction_rate(cfg, 1.0) == 0.0
    for result in (compute_trapped_state_rate(cfg), compute_three_body_rate(cfg)):
        assert result.rate_status == "population_unknown"
        assert result.rate_per_m3_s == 0.0


def test_reaction_identity_exports_density_block() -> None:
    block = reaction_identity_for_request(
        host_material="nickel", reactant="deuterium", loading_ratio=0.85
    ).as_dict()
    densities = block["densities"]
    assert densities["crystal_structure"] == "fcc"
    assert densities["site_density_source"] == "crystal_structure"
    assert block["populations"]["target"]["number_density_m3"] == pytest.approx(
        densities["occupied_interstitial_density_m3"]
    )
    assert densities["occupied_interstitial_density_m3"] == pytest.approx(
        0.85 * 4.0 / MaterialProperties.nickel().lattice_constant**3
    )
