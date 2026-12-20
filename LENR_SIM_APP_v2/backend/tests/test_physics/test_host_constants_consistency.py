"""Host-table consistency for Pd/Ni Fermi energy, Ni Debye, and loading labels.

Matching handbook constants is not a LENR claim. ``lenr_proved`` stays false.
"""

import pytest

from app.physics.core_constants import MATERIALS
from app.physics.phonon_nuclear_coupling import (
    calculate_for_material,
    calculate_phonon_nuclear_coupling,
)
from app.physics_engine.bubble_lattice_interaction import (
    BubbleLatticeInteraction,
    BubbleParameters,
    LatticeParameters,
)
from app.physics_engine.constants import (
    PD_D_LOADING_CORRELATION,
    PD_D_LOADING_CORRELATION_LABEL,
)
from app.physics_engine.host_conditions import (
    apply_host_electron_density,
    electron_density_for_host,
)
from app.physics_engine.proton_phase_model import PhaseThresholds


def test_pd_and_ni_fermi_energies_match_canonical_table() -> None:
    pd = LatticeParameters.for_material("palladium")
    ni = LatticeParameters.for_material("nickel")
    assert pd.fermi_energy == pytest.approx(MATERIALS["palladium"].fermi_energy)
    assert ni.fermi_energy == pytest.approx(MATERIALS["nickel"].fermi_energy)
    assert pd.fermi_energy == pytest.approx(6.1)
    assert ni.fermi_energy == pytest.approx(7.4)
    assert LatticeParameters().fermi_energy == pytest.approx(6.1)
    # Aluminium leftover must not remain on the live lattice object.
    assert pd.fermi_energy != pytest.approx(11.7)
    assert ni.fermi_energy != pytest.approx(11.7)


def test_nickel_phonon_nuclear_debye_matches_host_table() -> None:
    ni_material = calculate_for_material("nickel", temperature=300.0, loading_ratio=0.9)
    ni_450 = calculate_phonon_nuclear_coupling(
        temperature=300.0,
        phonon_frequency=6.0e12,
        coupling_strength=0.12,
        debye_temperature=450.0,
        lattice_constant=3.52e-10,
        loading_ratio=0.9,
    )
    ni_375 = calculate_phonon_nuclear_coupling(
        temperature=300.0,
        phonon_frequency=6.0e12,
        coupling_strength=0.12,
        debye_temperature=375.0,
        lattice_constant=3.52e-10,
        loading_ratio=0.9,
    )
    assert LatticeParameters.for_material("nickel").debye_temperature == pytest.approx(450.0)
    assert MATERIALS["nickel"].debye_temperature == pytest.approx(450.0)
    assert ni_material.coupling_factor == pytest.approx(ni_450.coupling_factor)
    assert ni_material.debye_waller_factor == pytest.approx(ni_450.debye_waller_factor)
    assert ni_material.coupling_factor != pytest.approx(ni_375.coupling_factor)


def test_loading_correlation_is_labelled_pd_d_and_not_host_specific() -> None:
    assert PD_D_LOADING_CORRELATION == pytest.approx(0.85)
    assert "Pd-D" in PD_D_LOADING_CORRELATION_LABEL
    assert "McKubre" in PD_D_LOADING_CORRELATION_LABEL
    assert PhaseThresholds().capture_loading_ratio == pytest.approx(0.85)

    pd = BubbleLatticeInteraction(
        BubbleParameters(ambient_temperature=300.0),
        LatticeParameters.for_material("palladium"),
    )
    ni = BubbleLatticeInteraction(
        BubbleParameters(ambient_temperature=500.0),
        LatticeParameters.for_material("nickel"),
    )
    pd.lattice.loading_ratio = 0.9
    ni.lattice.loading_ratio = 0.9
    pd_loading = pd._calculate_enhancement_breakdown(300.0, 1e8, 1e8, 10.0)["loading"]
    ni_loading = ni._calculate_enhancement_breakdown(500.0, 1e8, 1e8, 10.0)["loading"]
    # Same reused Pd-D sigmoid; host swap does not invent a nickel curve.
    assert pd_loading == pytest.approx(ni_loading)


def test_unified_phonon_factors_follow_host_debye_not_fermi() -> None:
    pd = BubbleLatticeInteraction(
        BubbleParameters(ambient_temperature=300.0),
        LatticeParameters.for_material("palladium"),
    )
    ni = BubbleLatticeInteraction(
        BubbleParameters(ambient_temperature=500.0),
        LatticeParameters.for_material("nickel"),
    )
    # Pre-change named-preset phonon factors. Fermi energy is stored on the
    # lattice object and is not an input to the Debye phonon factor.
    assert pd._calculate_debye_phonon_coupling(300.0) == pytest.approx(
        7.278212997566111
    )
    assert ni._calculate_debye_phonon_coupling(500.0) == pytest.approx(
        7.321619922931654
    )


def test_host_electron_density_follows_selected_host() -> None:
    assert electron_density_for_host("palladium") == pytest.approx(6.8e28)
    assert electron_density_for_host("nickel") == pytest.approx(9.1e28)
    filled = apply_host_electron_density(
        {"host_material": "nickel", "electron_density": 6.8e28}
    )
    assert filled["electron_density"] == pytest.approx(9.1e28)
    kept = apply_host_electron_density(
        {"host_material": "nickel", "electron_density": 7.0e28}
    )
    assert kept["electron_density"] == pytest.approx(7.0e28)
