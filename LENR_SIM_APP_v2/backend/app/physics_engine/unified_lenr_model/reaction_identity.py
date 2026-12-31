"""Per-run reaction identity: host, loaded isotope, channel and populations.

Review 03 P0-02. Host and loaded isotope are kept separate: the host entry
supplies the loaded-isotope density, and the reactant label alone selects the
``ReactionSpec`` (see ``reaction_spec``). A population that was never specified
is ``unknown`` and yields no pair density, rather than a zero.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Dict, Optional, Tuple

from .reaction_spec import (
    CHANNEL_POPULATION_UNKNOWN,
    CHANNEL_SUPPORTED,
    PAIR_FACTOR_FORMULA,
    PAIR_FACTOR_UNIT,
    RATE_COMPUTED,
    REACTION_SPEC_SCHEMA,
    ReactionSpec,
    loaded_nuclide,
    reaction_spec_for_reactant,
    resolve_loaded_isotope,
    secondary_specs_for,
)

from .host_densities import HostDensities, compute_host_densities

if TYPE_CHECKING:
    from .config import MaterialProperties, SimulationConfig

POPULATION_DERIVED = "derived_from_loading"
POPULATION_UNKNOWN = "unknown"
LOADED_DENSITY_SOURCE = (
    "occupied_interstitial_density_m3 = loading_ratio x active_fraction x host_site_density_m3"
)
PAIR_DENSITY_FORMULA = PAIR_FACTOR_FORMULA

@dataclass(frozen=True)
class Population:
    species: str
    number_density_m3: Optional[float]
    status: str
    source: str

    def as_dict(self) -> Dict[str, Any]:
        density = self.number_density_m3
        return {
            "species": self.species,
            "number_density_m3": None if density is None else float(density),
            "status": self.status,
            "source": self.source,
        }


@dataclass(frozen=True)
class ReactionIdentity:
    """Host, loaded isotope, channel and populations for one run."""

    host_material: str
    reactant_label: str
    loaded_isotope: Optional[str]
    spec: ReactionSpec
    projectile_population: Population
    target_population: Population
    secondary_channels: Tuple[ReactionSpec, ...] = ()
    densities: Optional[HostDensities] = None

    @property
    def pair_factor_m_minus_6(self) -> Optional[float]:
        return self.spec.pair_factor_m_minus_6(
            self.projectile_population.number_density_m3,
            self.target_population.number_density_m3,
        )

    @property
    def pair_density_m3(self) -> Optional[float]:
        """Deprecated alias of :attr:`pair_factor_m_minus_6` (unit m⁻⁶)."""
        return self.pair_factor_m_minus_6

    @property
    def rate_status(self) -> str:
        if self.spec.status != CHANNEL_SUPPORTED:
            return self.spec.status
        if self.pair_density_m3 is None:
            return CHANNEL_POPULATION_UNKNOWN
        return RATE_COMPUTED

    @property
    def is_rate_computable(self) -> bool:
        return self.rate_status == RATE_COMPUTED

    def as_dict(self) -> Dict[str, Any]:
        pair_factor = self.pair_factor_m_minus_6
        return {
            "schema": REACTION_SPEC_SCHEMA,
            "host_material": self.host_material,
            "reactant_label": self.reactant_label,
            "loaded_isotope": self.loaded_isotope,
            "channel_selected_by": "loaded_isotope",
            "reaction_id": self.spec.reaction_id,
            "rate_status": self.rate_status,
            "spec": self.spec.as_dict(),
            "populations": {
                "projectile": self.projectile_population.as_dict(),
                "target": self.target_population.as_dict(),
            },
            "pair_factor_m_minus_6": None if pair_factor is None else float(pair_factor),
            "pair_factor_unit": PAIR_FACTOR_UNIT,
            "pair_factor_formula": PAIR_FACTOR_FORMULA,
            "pair_density_m3": None if pair_factor is None else float(pair_factor),
            "pair_density_formula": PAIR_DENSITY_FORMULA,
            "pair_density_unit": PAIR_FACTOR_UNIT,
            "secondary_channels": [spec.as_dict() for spec in self.secondary_channels],
            "densities": None if self.densities is None else self.densities.as_dict(),
        }


def loaded_number_density_m3(host: "MaterialProperties", loading_ratio: float) -> Optional[float]:
    """Occupied-interstitial density (m⁻³) of the ideal host crystal at ``loading_ratio``.

    ``None`` when the host-site density is unknown (no structure, no mass density).
    """
    return compute_host_densities(host, loading_ratio=loading_ratio).occupied_interstitial_density_m3


def _population(species: Optional[str], density_m3: Optional[float]) -> Population:
    if species is None or density_m3 is None:
        return Population(
            species=species or "unresolved",
            number_density_m3=None,
            status=POPULATION_UNKNOWN,
            source="not specified",
        )
    return Population(
        species=species,
        number_density_m3=float(density_m3),
        status=POPULATION_DERIVED,
        source=LOADED_DENSITY_SOURCE,
    )


def build_reaction_identity(
    *,
    host_material: str,
    reactant: str,
    loaded_number_density_m3: Optional[float],
    densities: Optional[HostDensities] = None,
) -> ReactionIdentity:
    """Resolve the run's channel from the loaded isotope only (RORO)."""
    loaded = resolve_loaded_isotope(reactant)
    spec = reaction_spec_for_reactant(reactant)
    nuclide = loaded_nuclide(loaded)
    population = _population(
        nuclide.symbol if nuclide else None,
        loaded_number_density_m3 if nuclide else None,
    )
    return ReactionIdentity(
        host_material=str(host_material or ""),
        reactant_label=str(reactant or ""),
        loaded_isotope=loaded,
        spec=spec,
        projectile_population=population,
        target_population=population,
        secondary_channels=secondary_specs_for(loaded),
        densities=densities,
    )


def resolve_reaction_identity(config: "SimulationConfig") -> ReactionIdentity:
    densities = config.host_densities()
    return build_reaction_identity(
        host_material=config.host_material.name,
        reactant=config.reactant.name,
        loaded_number_density_m3=densities.occupied_interstitial_density_m3,
        densities=densities,
    )


def reaction_identity_for_request(
    *, host_material: str, reactant: str, loading_ratio: float
) -> ReactionIdentity:
    """Identity from API labels (host key, reactant label, loading ratio)."""
    from .config import MaterialProperties

    host = MaterialProperties.from_name(host_material)
    densities = compute_host_densities(host, loading_ratio=loading_ratio)
    return build_reaction_identity(
        host_material=host.name,
        reactant=reactant,
        loaded_number_density_m3=densities.occupied_interstitial_density_m3,
        densities=densities,
    )


__all__ = [
    "POPULATION_DERIVED",
    "POPULATION_UNKNOWN",
    "Population",
    "ReactionIdentity",
    "build_reaction_identity",
    "loaded_number_density_m3",
    "reaction_identity_for_request",
    "resolve_reaction_identity",
]
