"""Canonical electrolyte resolution for unified and bubble-lattice requests.

Absent or empty top-level chemistry inherits the legacy lattice block.
Any populated top-level block owns the whole block. Conflicting supplied
values are reported. Internally inconsistent pairings stay off the
predictive path.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Mapping, Optional, Set

from fastapi import HTTPException

from app.physics_engine.scientific_guardrails import (
    check_species_family_consistency,
    normalize_electrolyte_species,
)

TOP_LEVEL_FIELDS = (
    "family",
    "species",
    "molarity_mol_l",
    "solvent_type",
    "ph_proxy",
    "ionic_strength_proxy",
)
LATTICE_FIELDS = (
    "electrolyte_family",
    "electrolyte_species",
    "electrolyte_molarity_mol_l",
    "solvent_type",
    "ph_proxy",
    "ionic_strength_proxy",
)
COMPARE_KEYS = (
    ("family", "electrolyte_family"),
    ("species", "electrolyte_species"),
    ("molarity_mol_l", "electrolyte_molarity_mol_l"),
    ("solvent_type", "solvent_type"),
    ("ph_proxy", "ph_proxy"),
    ("ionic_strength_proxy", "ionic_strength_proxy"),
)
MIGRATION_NOTICE = (
    "Chemistry was split across the top-level electrolyte block and the "
    "legacy lattice fields. Send one canonical block. The populated "
    "top-level electrolyte block owns the whole chemistry record."
)


@dataclass(frozen=True)
class ResolvedElectrolyte:
    family: str
    species: Optional[str]
    molarity_mol_l: float
    solvent_type: str
    ph_proxy: Optional[float]
    ionic_strength_proxy: Optional[float]
    source: str
    conflicts: List[Dict[str, Any]] = field(default_factory=list)
    migration_notice: Optional[str] = None
    species_family_consistent: bool = True

    def diagnostics_fields(self) -> Dict[str, Any]:
        return {
            "chemistry_source": self.source,
            "chemistry_conflicts": list(self.conflicts),
            "chemistry_migration_notice": self.migration_notice,
        }


def _as_mapping(block: Any) -> Mapping[str, Any]:
    if block is None:
        return {}
    if isinstance(block, Mapping):
        return block
    dump = getattr(block, "model_dump", None)
    if callable(dump):
        return dump()
    return {}


def _fields_set(block: Any, fallback_keys: Iterable[str]) -> Set[str]:
    if block is None:
        return set()
    recorded = getattr(block, "model_fields_set", None)
    if recorded is not None:
        return set(recorded)
    mapping = _as_mapping(block)
    return {key for key in fallback_keys if key in mapping}


def _populated(fields_set: Set[str], chemistry_keys: Iterable[str]) -> bool:
    return bool(fields_set.intersection(chemistry_keys))


def _norm_text(value: Any) -> Optional[str]:
    if value is None:
        return None
    text = str(value).strip().lower()
    return text or None


def _values_conflict(left: Any, right: Any) -> bool:
    if left is None and right is None:
        return False
    if isinstance(left, (int, float)) or isinstance(right, (int, float)):
        try:
            return float(left) != float(right)
        except (TypeError, ValueError):
            return left != right
    return _norm_text(left) != _norm_text(right)


def _conflicts(
    electrolyte: Mapping[str, Any],
    lattice: Mapping[str, Any],
    electrolyte_set: Set[str],
    lattice_set: Set[str],
) -> List[Dict[str, Any]]:
    found: List[Dict[str, Any]] = []
    for top_key, lattice_key in COMPARE_KEYS:
        if top_key not in electrolyte_set or lattice_key not in lattice_set:
            continue
        top_value = electrolyte.get(top_key)
        lattice_value = lattice.get(lattice_key)
        if _values_conflict(top_value, lattice_value):
            found.append({
                "field": top_key,
                "electrolyte": top_value,
                "lattice": lattice_value,
            })
    return found


def resolve_electrolyte_blocks(
    *,
    electrolyte: Any = None,
    lattice: Any = None,
) -> ResolvedElectrolyte:
    electrolyte_map = _as_mapping(electrolyte)
    lattice_map = _as_mapping(lattice)
    electrolyte_set = _fields_set(electrolyte, TOP_LEVEL_FIELDS)
    lattice_set = _fields_set(lattice, LATTICE_FIELDS)
    top_populated = _populated(electrolyte_set, TOP_LEVEL_FIELDS)
    lattice_populated = _populated(lattice_set, LATTICE_FIELDS)

    if top_populated:
        source = "electrolyte"
        family = str(electrolyte_map.get("family") or "li").lower()
        species_raw = electrolyte_map.get("species")
        molarity = float(
            electrolyte_map["molarity_mol_l"]
            if electrolyte_map.get("molarity_mol_l") is not None
            else 0.3
        )
        solvent = str(electrolyte_map.get("solvent_type") or "d2o").lower()
        ph_proxy = electrolyte_map.get("ph_proxy")
        ionic = electrolyte_map.get("ionic_strength_proxy")
    else:
        source = "lattice" if lattice_populated else "defaults"
        family = str(lattice_map.get("electrolyte_family") or "li").lower()
        species_raw = lattice_map.get("electrolyte_species")
        molarity = float(
            lattice_map["electrolyte_molarity_mol_l"]
            if lattice_map.get("electrolyte_molarity_mol_l") is not None
            else 0.3
        )
        solvent = str(lattice_map.get("solvent_type") or "d2o").lower()
        ph_proxy = lattice_map.get("ph_proxy")
        ionic = lattice_map.get("ionic_strength_proxy")

    species = normalize_electrolyte_species(family, species_raw)
    consistent = check_species_family_consistency(family, species)
    conflicts = (
        _conflicts(electrolyte_map, lattice_map, electrolyte_set, lattice_set)
        if top_populated and lattice_populated
        else []
    )
    notice = MIGRATION_NOTICE if conflicts else None
    return ResolvedElectrolyte(
        family=family,
        species=species,
        molarity_mol_l=molarity,
        solvent_type=solvent,
        ph_proxy=ph_proxy,
        ionic_strength_proxy=ionic,
        source=source,
        conflicts=conflicts,
        migration_notice=notice,
        species_family_consistent=consistent,
    )


def resolve_request_electrolyte(request: Any) -> ResolvedElectrolyte:
    return resolve_electrolyte_blocks(
        electrolyte=getattr(request, "electrolyte", None),
        lattice=getattr(request, "lattice", None),
    )


def require_predictive_electrolyte(resolved: ResolvedElectrolyte) -> ResolvedElectrolyte:
    if resolved.species_family_consistent:
        return resolved
    raise HTTPException(
        status_code=422,
        detail={
            "code": "inconsistent_electrolyte_pairing",
            "message": (
                "Internally inconsistent electrolyte chemistry is blocked "
                "from the predictive path."
            ),
            "electrolyte_family": resolved.family,
            "electrolyte_species": resolved.species,
            "chemistry_source": resolved.source,
        },
    )
