"""Immutable reaction identity for the two-body rate and screening paths.

Review 03 P0-02 (M01 / M02). One ``ReactionSpec`` names the projectile, target,
mass convention, charges, branch, S-factor source, Q and deposition model, and
is the single place μ, η and the pair density ``n1·n2 / (1 + δ12)`` are derived.

Rules enforced here:

- The loaded isotope (the reactant), never the host label, selects the channel.
  A Ni host loaded with D is D + D; a Pd host loaded with H is p + p.
- A channel without cross-section data is ``unsupported_channel``; a population
  that was never specified is ``population_unknown``. Neither is a computed
  zero, even where a legacy float field must still carry ``0.0``.

Kinematic bookkeeping only. It does not show that any LENR mechanism operates;
``lenr_proved`` stays false.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple

from scipy import constants as const

from app.physics_engine.mhd.nuclear_force_coupling import (
    AMU,
    M_DEUTERON,
    get_sfactor_parameters,
)

REACTION_SPEC_SCHEMA = "reaction-spec-v1"
PAIR_FACTOR_UNIT = "m^-6"
PAIR_FACTOR_FORMULA = "n1*n2/(1+delta12)"

#: Neutral-atom masses, matching the deuterium mass the S-factor path already
#: used. Bare-nucleus masses are lower by Z·m_e (2.7e-4 relative for D).
MASS_CONVENTION_NEUTRAL_ATOM = "neutral_atom_amu"

CHANNEL_SUPPORTED = "supported"
CHANNEL_UNSUPPORTED = "unsupported_channel"
CHANNEL_POPULATION_UNKNOWN = "population_unknown"
CHANNEL_LOADED_ISOTOPE_UNKNOWN = "loaded_isotope_unknown"

RATE_COMPUTED = "computed"


#: Heat path in ``model._calculate_excess_heat``: D + D → ⁴He with 23.8 MeV
#: deposited in the lattice. Scenario assumption; differs from the Q of the
#: D(d,n)³He branch whose S-factor sets σ(E).
DEPOSITION_DD_HE4_SCENARIO = "scenario_dd_to_he4_23p8_mev_lattice"
DEPOSITION_DD_HE4_Q_MEV = 23.8
DEPOSITION_NOT_APPLICABLE = "not_applicable_rate_not_computed"

#: Centre-of-mass window (keV) over which data constrain the D(d,n)3He S-factor
#: (Bosch & Hale 1992 fit range). Outside it S(E) is extrapolated.
DD_N_HE3_S_FACTOR_RANGE_KEV: Tuple[float, float] = (0.5, 4900.0)

#: AME2020 neutral-atom mass of ¹H in u (Wang et al. 2021, Chin. Phys. C 45,
#: 030003, doi:10.1088/1674-1137/abddaf).
H1_ATOMIC_MASS_AMU = 1.00782503223


@dataclass(frozen=True)
class Nuclide:
    symbol: str
    isotope: str
    z: int
    mass_amu: float

    def as_dict(self) -> Dict[str, Any]:
        return {
            "symbol": self.symbol,
            "isotope": self.isotope,
            "z": int(self.z),
            "mass_amu": float(self.mass_amu),
        }


PROTON = Nuclide(symbol="p", isotope="H-1", z=1, mass_amu=H1_ATOMIC_MASS_AMU)
DEUTERON = Nuclide(symbol="d", isotope="H-2", z=1, mass_amu=M_DEUTERON / AMU)

_LOADED_ISOTOPES: Dict[str, Nuclide] = {"D": DEUTERON, "H": PROTON}
_LOADED_ISOTOPE_ALIASES: Dict[str, str] = {
    "deuterium": "D",
    "deuteron": "D",
    "d": "D",
    "hydrogen": "H",
    "protium": "H",
    "proton": "H",
    "h": "H",
    "p": "H",
}


@dataclass(frozen=True)
class ReactionSpec:
    """One nuclear channel with its kinematics and data provenance."""

    reaction_id: str
    projectile: Optional[Nuclide]
    target: Optional[Nuclide]
    branch: Optional[str]
    status: str
    status_reason: str
    s_factor_source: Optional[str] = None
    s_factor_energy_range_kev: Optional[Tuple[float, float]] = None
    s_factor_energy_range_source: Optional[str] = None
    q_value_mev: Optional[float] = None
    deposition_model: str = DEPOSITION_NOT_APPLICABLE
    deposition_q_value_mev: Optional[float] = None
    mass_convention: str = MASS_CONVENTION_NEUTRAL_ATOM

    @property
    def has_kinematics(self) -> bool:
        return self.projectile is not None and self.target is not None

    @property
    def z1(self) -> Optional[int]:
        return self.projectile.z if self.projectile else None

    @property
    def z2(self) -> Optional[int]:
        return self.target.z if self.target else None

    @property
    def identical_particles(self) -> bool:
        return self.has_kinematics and self.projectile == self.target

    @property
    def kronecker_delta(self) -> int:
        return 1 if self.identical_particles else 0

    @property
    def reduced_mass_amu(self) -> Optional[float]:
        if not self.has_kinematics:
            return None
        m1, m2 = self.projectile.mass_amu, self.target.mass_amu
        return m1 * m2 / (m1 + m2)

    @property
    def reduced_mass_kg(self) -> Optional[float]:
        mu_amu = self.reduced_mass_amu
        return None if mu_amu is None else mu_amu * const.u

    def sommerfeld_parameter(self, energy_ev: float) -> float:
        """η = Z1 Z2 α √(μc² / 2E) at centre-of-mass energy ``energy_ev``."""
        energy = float(energy_ev)
        if not self.has_kinematics:
            raise ValueError(f"{self.reaction_id}: no projectile/target kinematics")
        if not math.isfinite(energy) or energy <= 0.0:
            raise ValueError("energy_ev must be finite and > 0")
        rest_energy_ev = self.reduced_mass_kg * const.c**2 / const.e
        return float(
            self.z1 * self.z2 * const.alpha * math.sqrt(rest_energy_ev / (2.0 * energy))
        )

    def pair_factor_m_minus_6(
        self, n1_m3: Optional[float], n2_m3: Optional[float]
    ) -> Optional[float]:
        """Pair factor ``n1 n2 / (1 + δ12)`` in m⁻⁶.

        Identical reactants use δ12 = 1, so the factor is n²/2. The value is
        the same number previously returned as ``pair_density_m3``. None when
        either population is unknown.
        """
        if n1_m3 is None or n2_m3 is None or not self.has_kinematics:
            return None
        return float(n1_m3) * float(n2_m3) / (1.0 + self.kronecker_delta)

    def pair_density_m3(
        self, n1_m3: Optional[float], n2_m3: Optional[float]
    ) -> Optional[float]:
        """Deprecated alias of :meth:`pair_factor_m_minus_6`.

        The historical name says m⁻³. The quantity is a pair factor in m⁻⁶.
        """
        return self.pair_factor_m_minus_6(n1_m3, n2_m3)

    def as_dict(self) -> Dict[str, Any]:
        energy_range = self.s_factor_energy_range_kev
        return {
            "reaction_id": self.reaction_id,
            "projectile": self.projectile.as_dict() if self.projectile else None,
            "target": self.target.as_dict() if self.target else None,
            "z1": self.z1,
            "z2": self.z2,
            "mass_convention": self.mass_convention,
            "reduced_mass_amu": self.reduced_mass_amu,
            "identical_particles": self.identical_particles,
            "kronecker_delta": self.kronecker_delta,
            "pair_factor_unit": PAIR_FACTOR_UNIT,
            "pair_factor_formula": PAIR_FACTOR_FORMULA,
            "branch": self.branch,
            "status": self.status,
            "status_reason": self.status_reason,
            "s_factor_source": self.s_factor_source,
            "s_factor_energy_range_kev": list(energy_range) if energy_range else None,
            "s_factor_energy_range_status": "declared" if energy_range else "undeclared",
            "s_factor_energy_range_source": self.s_factor_energy_range_source,
            "q_value_mev": self.q_value_mev,
            "deposition_model": self.deposition_model,
            "deposition_q_value_mev": self.deposition_q_value_mev,
        }


def _tabulated_spec(
    reaction_id: str,
    projectile: Nuclide,
    target: Nuclide,
    *,
    status: str,
    status_reason: str,
    deposition_model: str = DEPOSITION_NOT_APPLICABLE,
    deposition_q_value_mev: Optional[float] = None,
    s_factor_energy_range_kev: Optional[Tuple[float, float]] = None,
    s_factor_energy_range_source: Optional[str] = None,
) -> ReactionSpec:
    params = get_sfactor_parameters(reaction_id) or {}
    s0 = params.get("S_0")
    source = (
        f"nuclear_force_coupling table: constant S0 = {s0:g} keV·b "
        "(NACRE II / Caughlan & Fowler 1988 parametrisation)"
        if s0 is not None
        else None
    )
    return ReactionSpec(
        reaction_id=reaction_id,
        projectile=projectile,
        target=target,
        branch=reaction_id if params else None,
        status=status,
        status_reason=status_reason,
        s_factor_source=source,
        s_factor_energy_range_kev=s_factor_energy_range_kev,
        s_factor_energy_range_source=s_factor_energy_range_source,
        q_value_mev=params.get("Q_value_MeV"),
        deposition_model=deposition_model,
        deposition_q_value_mev=deposition_q_value_mev,
    )


DD_SPEC = _tabulated_spec(
    "D(d,n)He3",
    DEUTERON,
    DEUTERON,
    status=CHANNEL_SUPPORTED,
    status_reason=(
        "Two-body sigma(E) uses the D(d,n)3He S-factor; the other D+D branches "
        "are not evaluated on this path."
    ),
    deposition_model=DEPOSITION_DD_HE4_SCENARIO,
    deposition_q_value_mev=DEPOSITION_DD_HE4_Q_MEV,
    s_factor_energy_range_kev=DD_N_HE3_S_FACTOR_RANGE_KEV,
    s_factor_energy_range_source=(
        "Centre-of-mass window of the D(d,n)3He R-matrix S-factor fit, Bosch & Hale (1992), "
        "Nucl. Fusion 32, 611, doi:10.1088/0029-5515/32/4/I07. The constant S0 used here is a "
        "low-energy value, not the Bosch-Hale shape inside that window (model assumption). "
        "A Maxwellian integrand below 0.5 keV is an extrapolation of S(E)."
    ),
)

PP_SPEC = ReactionSpec(
    reaction_id="p(p,e+nu)d",
    projectile=PROTON,
    target=PROTON,
    branch=None,
    status=CHANNEL_UNSUPPORTED,
    status_reason=(
        "The weak p+p channel has no S-factor in the cross-section table; the "
        "rate is not computed (this is not a computed zero)."
    ),
)

PD_CAPTURE_UNKNOWN_DEUTERIUM = _tabulated_spec(
    "p(d,gamma)He3",
    PROTON,
    DEUTERON,
    status=CHANNEL_POPULATION_UNKNOWN,
    status_reason=(
        "Deuterium inventory of a protium-loaded host is not specified; "
        "unknown is not zero, so this channel is not evaluated."
    ),
)

PD_CAPTURE_UNKNOWN_PROTIUM = _tabulated_spec(
    "p(d,gamma)He3",
    PROTON,
    DEUTERON,
    status=CHANNEL_POPULATION_UNKNOWN,
    status_reason=(
        "Protium inventory of a deuterium-loaded host is not specified; "
        "unknown is not zero, so this channel is not evaluated."
    ),
)

UNRESOLVED_SPEC = ReactionSpec(
    reaction_id="unresolved",
    projectile=None,
    target=None,
    branch=None,
    status=CHANNEL_LOADED_ISOTOPE_UNKNOWN,
    status_reason=(
        "Reactant label does not name a supported loaded isotope; the host "
        "label is never used to choose a channel."
    ),
)

_PRIMARY_SPECS: Dict[str, ReactionSpec] = {"D": DD_SPEC, "H": PP_SPEC}
_SECONDARY_SPECS: Dict[str, Tuple[ReactionSpec, ...]] = {
    "D": (PD_CAPTURE_UNKNOWN_PROTIUM,),
    "H": (PD_CAPTURE_UNKNOWN_DEUTERIUM,),
}


def resolve_loaded_isotope(reactant_label: str) -> Optional[str]:
    """Map a reactant label to ``"D"`` or ``"H"``; None when unrecognised."""
    key = (reactant_label or "").strip().lower()
    return _LOADED_ISOTOPE_ALIASES.get(key)


def reaction_spec_for_reactant(reactant_label: str) -> ReactionSpec:
    """Primary two-body channel of the loaded isotope named by ``reactant_label``."""
    loaded = resolve_loaded_isotope(reactant_label)
    return _PRIMARY_SPECS.get(loaded, UNRESOLVED_SPEC) if loaded else UNRESOLVED_SPEC


def loaded_nuclide(loaded_isotope: Optional[str]) -> Optional[Nuclide]:
    return _LOADED_ISOTOPES.get(loaded_isotope) if loaded_isotope else None


def secondary_specs_for(loaded_isotope: Optional[str]) -> Tuple[ReactionSpec, ...]:
    """Channels that need a population the run does not specify."""
    return _SECONDARY_SPECS.get(loaded_isotope, ()) if loaded_isotope else ()


__all__ = [
    "CHANNEL_LOADED_ISOTOPE_UNKNOWN",
    "CHANNEL_POPULATION_UNKNOWN",
    "CHANNEL_SUPPORTED",
    "CHANNEL_UNSUPPORTED",
    "DD_N_HE3_S_FACTOR_RANGE_KEV",
    "DD_SPEC",
    "DEUTERON",
    "MASS_CONVENTION_NEUTRAL_ATOM",
    "PP_SPEC",
    "PROTON",
    "RATE_COMPUTED",
    "REACTION_SPEC_SCHEMA",
    "Nuclide",
    "ReactionSpec",
    "loaded_nuclide",
    "reaction_spec_for_reactant",
    "resolve_loaded_isotope",
    "secondary_specs_for",
]
