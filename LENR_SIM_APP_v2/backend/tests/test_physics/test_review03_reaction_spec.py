"""Review 03 P0-02: immutable ReactionSpec, host vs loaded isotope, typed statuses.

Kinematic references come from ``review03_reference_values`` (CODATA via scipy,
no ``app`` imports). No claim tier, EQ-OPEN status or ``lenr_proved`` changes.
"""

from __future__ import annotations

import dataclasses
import math

import pytest
from scipy import constants as const

from app.physics_engine.mhd.nuclear_force_coupling import compute_nuclear_cross_section
from app.physics_engine.screening_kernel import compute_screening_enhancement
from app.physics_engine.unified_lenr_model.config import (
    MaterialProperties,
    ReactantProperties,
    SimulationConfig,
)
from app.physics_engine.unified_lenr_model.cross_sections import calculate_reaction_rate, two_body_rate_terms
from app.physics_engine.unified_lenr_model.reaction_identity import (
    build_reaction_identity,
    resolve_reaction_identity,
)
from app.physics_engine.unified_lenr_model.reaction_rate_engine import compute_two_body_rate
from app.physics_engine.unified_lenr_model.reaction_spec import (
    CHANNEL_LOADED_ISOTOPE_UNKNOWN,
    CHANNEL_POPULATION_UNKNOWN,
    CHANNEL_UNSUPPORTED,
    DD_SPEC,
    PP_SPEC,
    RATE_COMPUTED,
    reaction_spec_for_reactant,
)
from app.physics_engine.unified_lenr_model.thermal_sigmav import maxwellian_sigmav
from tests.test_physics import review03_reference_values as ref

pytestmark = pytest.mark.physics

HOSTS = ["palladium", "nickel", "titanium", "lithium", "graphite", "constantan", "unobtainium"]


def _config(host: str, reactant: ReactantProperties, temperature: float = 1e7) -> SimulationConfig:
    return SimulationConfig(
        host_material=MaterialProperties.from_name(host),
        reactant=reactant,
        temperature=temperature,
        loading_ratio=0.9,
    )


# --- Immutability and derived kinematics -------------------------------------


def test_reaction_spec_and_identity_are_immutable() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        DD_SPEC.reaction_id = "p(d,gamma)He3"  # type: ignore[misc]
    identity = resolve_reaction_identity(SimulationConfig())
    with pytest.raises(dataclasses.FrozenInstanceError):
        identity.spec = PP_SPEC  # type: ignore[misc]


@pytest.mark.parametrize("spec", [DD_SPEC, PP_SPEC], ids=["D+D", "p+p"])
def test_reduced_mass_and_eta_match_independent_reference(spec) -> None:
    m1 = spec.projectile.mass_amu * const.u
    m2 = spec.target.mass_amu * const.u
    assert spec.reduced_mass_kg == pytest.approx(ref.reduced_mass_kg(m1, m2), rel=1e-12)
    expected = ref.sommerfeld_eta(0.266, z1=spec.z1, z2=spec.z2, m1_kg=m1, m2_kg=m2)
    assert spec.sommerfeld_parameter(0.266) == pytest.approx(expected, rel=1e-12)


@pytest.mark.parametrize(("spec", "pair"), [(DD_SPEC, "D+D"), (PP_SPEC, "p+p")])
def test_eta_matches_review03_acceptance_numbers(spec, pair: str) -> None:
    assert spec.sommerfeld_parameter(0.266) == pytest.approx(ref.ETA_AT_0266_EV[pair], rel=5e-3)


def test_mass_convention_is_explicit_neutral_atom() -> None:
    assert DD_SPEC.mass_convention == "neutral_atom_amu"
    nuclear_mu = ref.reduced_mass_kg(ref.M_D, ref.M_D)
    assert DD_SPEC.reduced_mass_kg / nuclear_mu - 1.0 == pytest.approx(
        const.m_e / ref.M_D, rel=5e-3
    )


@pytest.mark.parametrize("energy_ev", [0.0, -1.0, math.nan, math.inf])
def test_sommerfeld_rejects_nonpositive_or_nonfinite_energy(energy_ev: float) -> None:
    with pytest.raises(ValueError):
        DD_SPEC.sommerfeld_parameter(energy_ev)


def test_pair_density_uses_kronecker_delta() -> None:
    n = 1.3e27
    assert DD_SPEC.pair_density_m3(n, n) == pytest.approx(ref.pair_density(n, n, identical=True))
    pd_capture = resolve_reaction_identity(
        _config("palladium", ReactantProperties.hydrogen())
    ).secondary_channels[0]
    assert pd_capture.kronecker_delta == 0
    assert pd_capture.pair_density_m3(n, 2.0 * n) == pytest.approx(
        ref.pair_density(n, 2.0 * n, identical=False)
    )


# --- Host vs loaded isotope ---------------------------------------------------


@pytest.mark.parametrize("host", HOSTS)
@pytest.mark.parametrize(
    ("reactant", "reaction_id"),
    [
        (ReactantProperties.deuterium(), "D(d,n)He3"),
        (ReactantProperties.hydrogen(), "p(p,e+nu)d"),
        (ReactantProperties.proton(), "p(p,e+nu)d"),
    ],
)
def test_loaded_isotope_alone_selects_channel(host: str, reactant, reaction_id: str) -> None:
    if host == "unobtainium":
        with pytest.raises(ValueError):
            MaterialProperties.from_name(host)
        identity = build_reaction_identity(
            host_material=host,
            reactant=reactant.name,
            loaded_number_density_m3=1e27,
        )
        assert identity.spec.reaction_id == reaction_id
        assert identity.as_dict()["channel_selected_by"] == "loaded_isotope"
        assert identity.host_material == host
        return
    identity = resolve_reaction_identity(_config(host, reactant))
    assert identity.spec.reaction_id == reaction_id
    assert identity.as_dict()["channel_selected_by"] == "loaded_isotope"
    assert identity.host_material == MaterialProperties.from_name(host).name


@pytest.mark.parametrize("host", ["nickel", "palladium", "lithium"])
def test_host_label_without_loaded_isotope_selects_nothing(host: str) -> None:
    identity = build_reaction_identity(
        host_material=host, reactant="", loaded_number_density_m3=1e27
    )
    assert identity.spec.reaction_id == "unresolved"
    assert identity.rate_status == CHANNEL_LOADED_ISOTOPE_UNKNOWN
    assert identity.pair_density_m3 is None
    assert reaction_spec_for_reactant(host).status == CHANNEL_LOADED_ISOTOPE_UNKNOWN


# --- Typed statuses ------------------------------------------------------------


@pytest.mark.parametrize("host", ["nickel", "palladium"])
def test_protium_is_unsupported_not_p_d_capture(host: str) -> None:
    cfg = _config(host, ReactantProperties.hydrogen())
    identity = resolve_reaction_identity(cfg)
    assert identity.spec.reaction_id != "p(d,gamma)He3"
    assert identity.rate_status == CHANNEL_UNSUPPORTED
    result = compute_two_body_rate(cfg, 1e3)
    assert result.rate_status == CHANNEL_UNSUPPORTED
    assert result.as_dict()["reaction"]["reaction_id"] == "p(p,e+nu)d"
    assert "not computed" in result.notes
    assert calculate_reaction_rate(cfg, 1e3) == 0.0


def test_unknown_deuterium_inventory_is_not_known_zero() -> None:
    identity = resolve_reaction_identity(_config("nickel", ReactantProperties.hydrogen()))
    (capture,) = identity.secondary_channels
    assert capture.reaction_id == "p(d,gamma)He3"
    assert capture.status == CHANNEL_POPULATION_UNKNOWN
    assert identity.target_population.species == "p"

    unknown = build_reaction_identity(
        host_material="palladium", reactant="deuterium", loaded_number_density_m3=None
    )
    assert unknown.projectile_population.number_density_m3 is None
    assert unknown.projectile_population.status == "unknown"
    assert unknown.pair_density_m3 is None
    assert unknown.rate_status == CHANNEL_POPULATION_UNKNOWN
    assert unknown.as_dict()["pair_density_m3"] is None


def test_deuterium_loading_is_computed_in_any_host() -> None:
    for host in ("palladium", "nickel"):
        cfg = _config(host, ReactantProperties.deuterium())
        assert resolve_reaction_identity(cfg).rate_status == RATE_COMPUTED
        assert compute_two_body_rate(cfg, 1.0).rate_status == RATE_COMPUTED
        assert calculate_reaction_rate(cfg, 1.0) > 0.0


# --- Single derivation of mu, eta and pair density ------------------------------


def test_cross_section_uses_spec_kinematics_unchanged_for_dd() -> None:
    default = compute_nuclear_cross_section(E_keV=5.0, reaction="D(d,n)He3")
    from_spec = compute_nuclear_cross_section(
        E_keV=5.0,
        reaction=DD_SPEC.branch,
        z1=DD_SPEC.z1,
        z2=DD_SPEC.z2,
        mu_amu=DD_SPEC.reduced_mass_amu,
    )
    assert from_spec.cross_section_m2 == default.cross_section_m2


def test_pd_d_rate_is_pair_density_sigma_v_and_diff_note_ratio() -> None:
    cfg = _config("palladium", ReactantProperties.deuterium())
    identity = resolve_reaction_identity(cfg)
    thermal = maxwellian_sigmav(DD_SPEC, cfg.temperature)
    expected = identity.pair_density_m3 * math.exp(thermal.ln_sigmav_m3_s)
    assert calculate_reaction_rate(cfg, 1.0) == pytest.approx(expected, rel=1e-12)
    # P1-06: the Maxwellian ⟨σv⟩ replaced σ(kT)·v̄; the proxy keeps the P0-02 kinematics.
    e_kev = const.k * cfg.temperature / (1e3 * const.e)
    sigma = compute_nuclear_cross_section(E_keV=e_kev, reaction="D(d,n)He3").cross_section_m2
    v_bar = math.sqrt(8.0 * const.k * cfg.temperature / (math.pi * DD_SPEC.reduced_mass_kg))
    assert thermal.mean_relative_speed_m_s == pytest.approx(v_bar, rel=1e-12)
    proxy = two_body_rate_terms(identity, cfg.temperature, enhancement=1.0).rate_per_m3_s
    assert proxy == pytest.approx(identity.pair_density_m3 * sigma * v_bar, rel=1e-12)
    # P0-02 diff note: v̄ now uses the AME deuterium mass already used by σ(E)
    # instead of the 2.014 u table value, a factor sqrt(2.014 / m_D) ≈ 1 − 2.53e-5.
    legacy_v_bar = math.sqrt(8.0 * const.k * cfg.temperature / (math.pi * 1.007 * const.u))
    assert proxy / (proxy * legacy_v_bar / v_bar) == pytest.approx(
        math.sqrt(2.014 / DD_SPEC.projectile.mass_amu), rel=1e-12
    )


# --- Screening kernel ------------------------------------------------------------


@pytest.mark.parametrize("spec", [DD_SPEC, PP_SPEC], ids=["D+D", "p+p"])
def test_screening_uses_reaction_spec_kinematics(spec) -> None:
    report = compute_screening_enhancement(
        temperature_k=1e6, material="nickel", screening_potential_ev=50.0, reaction=spec
    )
    assert report["reaction_id"] == spec.reaction_id
    assert report["reaction_source"] == "reaction_spec"
    assert report["reduced_mass_amu"] == pytest.approx(spec.reduced_mass_amu)
    eta = spec.sommerfeld_parameter(report["thermal_energy_ev"])
    assert report["sommerfeld_parameter"] == pytest.approx(eta, rel=1e-12)
    assert report["exponent_raw"] == pytest.approx(
        math.pi * eta * 50.0 / report["thermal_energy_ev"], rel=1e-12
    )


def test_protium_screening_differs_from_legacy_dd_default() -> None:
    kwargs = {"temperature_k": 1e6, "material": "nickel", "screening_potential_ev": 50.0}
    legacy = compute_screening_enhancement(**kwargs)
    protium = compute_screening_enhancement(**kwargs, reaction=PP_SPEC)
    assert legacy["reaction_source"] == "legacy_default_dd"
    assert legacy["reaction_id"] == "D(d,n)He3"
    assert protium["sommerfeld_parameter"] < legacy["sommerfeld_parameter"]
    assert protium["sommerfeld_parameter"] / legacy["sommerfeld_parameter"] == pytest.approx(
        math.sqrt(PP_SPEC.reduced_mass_amu / 1.007), rel=1e-12
    )


def test_screening_explicit_arguments_are_labelled() -> None:
    report = compute_screening_enhancement(temperature_k=1e6, z1=1, z2=1, mass_amu=1.008)
    assert report["reaction_source"] == "explicit_arguments"
    assert report["reaction_id"] is None


def test_legacy_screening_path_follows_config_reactant() -> None:
    from app.physics_engine.unified_lenr_model.screening import calculate_electron_screening

    cfg = _config("nickel", ReactantProperties.hydrogen(), temperature=500.0)
    params = calculate_electron_screening(cfg).parameters
    assert params["reaction_id"] == "p(p,e+nu)d"
    assert params["reaction_source"] == "reaction_spec"
