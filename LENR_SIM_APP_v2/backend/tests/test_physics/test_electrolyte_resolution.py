"""Chemistry encoding compatibility for unified and bubble-lattice requests."""
from __future__ import annotations

from app.api.routes.unified_simulation import (
    BubbleLatticeRequest,
    ElectrolyteConfig,
    LatticeConfig,
    SimulationRequest,
)
from app.physics_engine.electrolyte_resolution import (
    resolve_electrolyte_blocks,
    resolve_request_electrolyte,
)


def test_absent_top_level_inherits_legacy_lattice_koh() -> None:
    request = BubbleLatticeRequest(
        lattice=LatticeConfig(
            electrolyte_family="k",
            electrolyte_species="koh",
            electrolyte_molarity_mol_l=0.75,
            solvent_type="h2o",
        )
    )
    resolved = resolve_request_electrolyte(request)
    assert resolved.source == "lattice"
    assert resolved.family == "k"
    assert resolved.species == "koh"
    assert resolved.molarity_mol_l == 0.75
    assert resolved.solvent_type == "h2o"
    assert resolved.species_family_consistent is True
    assert resolved.conflicts == []


def test_empty_top_level_dict_inherits_lattice() -> None:
    resolved = resolve_electrolyte_blocks(
        electrolyte={},
        lattice={
            "electrolyte_family": "k",
            "electrolyte_species": "koh",
            "electrolyte_molarity_mol_l": 0.75,
            "solvent_type": "h2o",
        },
    )
    assert resolved.source == "lattice"
    assert resolved.family == "k"
    assert resolved.molarity_mol_l == 0.75


def test_populated_top_level_owns_whole_block() -> None:
    request = SimulationRequest(
        lattice=LatticeConfig(
            electrolyte_family="li",
            electrolyte_species="lioh",
            electrolyte_molarity_mol_l=0.3,
            solvent_type="d2o",
        ),
        electrolyte=ElectrolyteConfig(
            family="na",
            species="naoh",
            molarity_mol_l=0.25,
            solvent_type="h2o",
        ),
    )
    resolved = resolve_request_electrolyte(request)
    assert resolved.source == "electrolyte"
    assert resolved.family == "na"
    assert resolved.species == "naoh"
    assert resolved.molarity_mol_l == 0.25
    assert resolved.solvent_type == "h2o"
    assert resolved.conflicts
    assert resolved.migration_notice


def test_identical_copies_do_not_emit_migration_notice() -> None:
    chemistry = dict(
        electrolyte_family="k",
        electrolyte_species="koh",
        electrolyte_molarity_mol_l=0.75,
        solvent_type="h2o",
    )
    request = BubbleLatticeRequest(
        lattice=LatticeConfig(**chemistry),
        electrolyte=ElectrolyteConfig(
            family="k",
            species="koh",
            molarity_mol_l=0.75,
            solvent_type="h2o",
        ),
    )
    resolved = resolve_request_electrolyte(request)
    assert resolved.source == "electrolyte"
    assert resolved.conflicts == []
    assert resolved.migration_notice is None


def test_supplied_zero_molarity_stays_zero() -> None:
    request = BubbleLatticeRequest(
        electrolyte=ElectrolyteConfig(
            family="li",
            species="lioh",
            molarity_mol_l=0.0,
            solvent_type="d2o",
        )
    )
    resolved = resolve_request_electrolyte(request)
    assert resolved.molarity_mol_l == 0.0


def test_inconsistent_pairing_is_flagged() -> None:
    resolved = resolve_electrolyte_blocks(
        electrolyte={"family": "li", "species": "koh", "molarity_mol_l": 0.3},
        lattice={},
    )
    assert resolved.species_family_consistent is False
