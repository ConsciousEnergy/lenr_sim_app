"""
Canonical electron-screening enhancement kernel.

Three incompatible screening models existed for the same physics:

============================  ==================================================
``bubble_lattice_interaction``  (legacy) ``exp(min(U_Debye / E_thermal, 9.2))``
``unified_lenr_model/screening``  (legacy) Gamow form capped at ``1e6``
``theories/electron_screening``   Thomas-Fermi with cited material ranges
============================  ==================================================

Both production callers above now route through this kernel.

The bubble-lattice form was the worst of the three: it derived its potential from
a Debye length rather than a measured screening potential, so
``LatticeParameters.screening_potential`` (800 eV for Pd, 300 eV for Li) was
stored and never read and every host screened identically. Its ``9.2`` exponent
cap was a magic number (``exp(9.2) ~ 1e4``) unrelated to the documented
``MAX_ENHANCEMENT_FACTOR`` governance ceiling of ``1e5``.

This module provides one kernel used by the bubble-lattice path, built on the
Assenbaum-Rolfs screened-cross-section form with the cited material potential
from :mod:`screening_data`:

.. math::

    f(E) = \\exp\\!\\left(\\frac{\\pi\\,\\eta\\,U_e}{E}\\right),
    \\qquad
    \\eta = Z_1 Z_2 \\alpha \\sqrt{\\frac{\\mu c^2}{2E}}

The exponent is capped at ``ln(ceiling)`` so the ceiling is the *only* limit and
it is the documented governance constant, not an unrelated magic number.
Saturation is reported rather than hidden. Downstream ``build_saturation_report``
receives the capped ``enhancement`` factor for display; the true uncapped magnitude
is ``log10_enhancement_raw`` and must be passed via ``mechanism_raw_log10`` overrides
so ``saturation.mechanisms.screening.log10_value_raw`` matches provenance.

References:
- Assenbaum, Langanke & Rolfs (1987) Z. Phys. A 327, 461 (screened cross-section).
- Raiola et al. (2002); Huke et al. (2008); Czerski et al. (2023) for the
  material-dependent potentials, collected in :mod:`screening_data`.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any, Dict, Optional

from scipy import constants as const

from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR
from app.physics_engine.unified_lenr_model.screening_data import (
    ADIABATIC_LIMIT_EV,
    get_screening_potential_range,
)

if TYPE_CHECKING:
    from app.physics_engine.unified_lenr_model.reaction_spec import ReactionSpec

#: Identifier recorded on responses so a client can tell which kernel produced a
#: value. Bump when the functional form changes.
SCREENING_MODEL_ID = "assenbaum_rolfs_gamow_cited_range_v1"

#: Legacy identifier, for provenance on any path still using the Debye form.
LEGACY_DEBYE_MODEL_ID = "debye_thermal_ratio_capped_9p2"

#: Legacy pair used only when a caller passes neither ``reaction`` nor explicit
#: charges/mass: D + D with one-reactant mass 2.014 u. Responses label it
#: ``reaction_source = "legacy_default_dd"``; production callers pass the run's
#: ``ReactionSpec`` so a protium-loaded host is never screened as D + D.
DEFAULT_Z1 = 1
DEFAULT_Z2 = 1
DEFAULT_MASS_AMU = 2.014
LEGACY_DEFAULT_REACTION_ID = "D(d,n)He3"

REACTION_SOURCE_SPEC = "reaction_spec"
REACTION_SOURCE_ARGUMENTS = "explicit_arguments"
REACTION_SOURCE_LEGACY_DEFAULT = "legacy_default_dd"

#: Floor on thermal energy (eV) so the exponent cannot divide by zero.
_MIN_THERMAL_ENERGY_EV = 1e-6

#: Lean ``Assenbaum.thermal_not_applicable`` anchors (meV → eV).
#: U_e = 300000 meV (300 eV), E_kin = 100 meV (0.1 eV).
LEAN_THERMAL_U_E_EV = 300.0
LEAN_THERMAL_E_KIN_EV = 0.1

#: Assenbaum–Rolfs small-perturbation accuracy license (Review 02 F07).
#: Model assumption for ``U_e/E ≪ 1``: first-order truncation relative error
#: is bounded by ``U_e/E`` itself when ``U_e/E ≤`` this ceiling. Outside the
#: ceiling the kernel returns ``approximation_not_licensed`` and emits **no**
#: physical Assenbaum enhancement (sensitivity bookkeeping only).
ALR_ACCURACY_MAX_UE_OVER_E = 0.1

APPROXIMATION_LICENSED = "licensed"
APPROXIMATION_NOT_LICENSED = "approximation_not_licensed"


def ue_over_e(u_e_ev: float, e_kin_ev: float) -> Optional[float]:
    """Ratio ``U_e / E_kin`` when energy is positive and finite; else ``None``."""
    energy = float(e_kin_ev)
    if not math.isfinite(energy) or energy <= 0.0:
        return None
    ratio = float(u_e_ev) / energy
    if not math.isfinite(ratio):
        return None
    return ratio


def assenbaum_applicable(u_e_ev: float, e_kin_ev: float) -> bool:
    """EQ-ASSEN-DOM-01 / Lean ``Assenbaum.applicable``: ``U_e < E_kin``.

    Strict ``<`` is a machine-checkable *algebraic* stand-in. It is **weaker**
    than the Assenbaum–Rolfs (ALR) small-perturbation accuracy domain
    ``U_e/E ≪ 1`` (independent review F07). Physical Assenbaum output requires
    :func:`assenbaum_accuracy_licensed`, not this algebraic predicate alone.
    """
    return float(u_e_ev) < float(e_kin_ev)


def assenbaum_formula_claimed(u_e_ev: float, e_kin_ev: float) -> bool:
    """Lean ``Assenbaum.formulaClaimed`` — identical to ``assenbaum_applicable``.

    Algebraic Lean parity only. Runtime physical claim uses
    :func:`assenbaum_accuracy_licensed` / ``approximation_license``.
    """
    return assenbaum_applicable(u_e_ev, e_kin_ev)


def assenbaum_accuracy_licensed(
    u_e_ev: float,
    e_kin_ev: float,
    *,
    max_ue_over_e: float = ALR_ACCURACY_MAX_UE_OVER_E,
) -> bool:
    """F07 accuracy criterion: ``U_e/E ≤ max_ue_over_e`` (and finite, ``E > 0``).

    Declared relative approximation-error bound when licensed is ``U_e/E``
    (first-order truncation scale). Outside the ceiling → not licensed.
    """
    ratio = ue_over_e(u_e_ev, e_kin_ev)
    if ratio is None:
        return False
    ceiling = float(max_ue_over_e)
    if not math.isfinite(ceiling) or ceiling < 0.0:
        return False
    return ratio <= ceiling


def declared_approximation_relative_error(
    u_e_ev: float,
    e_kin_ev: float,
    *,
    max_ue_over_e: float = ALR_ACCURACY_MAX_UE_OVER_E,
) -> Optional[float]:
    """Declared relative approx error ``U_e/E`` when accuracy-licensed; else None."""
    if not assenbaum_accuracy_licensed(
        u_e_ev, e_kin_ev, max_ue_over_e=max_ue_over_e
    ):
        return None
    return ue_over_e(u_e_ev, e_kin_ev)


def thermal_energy_ev(temperature_k: float) -> float:
    """Mean thermal energy ``1.5 kT`` in eV, floored for numerical safety."""
    value = 1.5 * const.k * max(float(temperature_k), 0.0) / const.e
    return max(value, _MIN_THERMAL_ENERGY_EV)


def sommerfeld_parameter(
    energy_ev: float,
    *,
    z1: int = DEFAULT_Z1,
    z2: int = DEFAULT_Z2,
    mass_amu: float = DEFAULT_MASS_AMU,
    reduced_mass_amu: Optional[float] = None,
) -> float:
    """Sommerfeld parameter ``eta = Z1 Z2 alpha sqrt(mu c^2 / 2E)``.

    Args:
        energy_ev: Centre-of-mass collision energy in eV.
        z1: Charge number of reactant 1.
        z2: Charge number of reactant 2.
        mass_amu: Mass of one reactant in amu; reduced mass is half of it for a
            symmetric pair. Ignored when ``reduced_mass_amu`` is given.
        reduced_mass_amu: Pair reduced mass ``m1 m2 / (m1 + m2)`` in amu, e.g.
            ``ReactionSpec.reduced_mass_amu``.

    Returns:
        Dimensionless Sommerfeld parameter.
    """
    energy = max(float(energy_ev), _MIN_THERMAL_ENERGY_EV)
    mu_amu = 0.5 * float(mass_amu) if reduced_mass_amu is None else float(reduced_mass_amu)
    reduced_mass_kg = mu_amu * const.u
    rest_energy_ev = reduced_mass_kg * const.c**2 / const.e
    return float(z1 * z2 * const.alpha * math.sqrt(rest_energy_ev / (2.0 * energy)))


def compute_screening_enhancement(
    *,
    temperature_k: float,
    material: str = "palladium",
    screening_potential_ev: Optional[float] = None,
    z1: Optional[int] = None,
    z2: Optional[int] = None,
    mass_amu: Optional[float] = None,
    ceiling: float = MAX_ENHANCEMENT_FACTOR,
    reaction: Optional["ReactionSpec"] = None,
) -> Dict[str, Any]:
    """Screening enhancement with cited, material-dependent potential (RORO).

    Args:
        temperature_k: Local temperature in K.
        material: Host material key, used to look up the cited potential range.
            It never selects the reacting pair.
        screening_potential_ev: Explicit potential override in eV. When ``None``
            the cited ``typical`` value for ``material`` is used.
        z1: Charge number of reactant 1 (ignored when ``reaction`` is given).
        z2: Charge number of reactant 2 (ignored when ``reaction`` is given).
        mass_amu: One-reactant mass in amu for a symmetric pair (ignored when
            ``reaction`` is given).
        ceiling: Reporting ceiling; the exponent is capped at ``ln(ceiling)``.
        reaction: The run's ``ReactionSpec``; supplies Z1, Z2 and μ. Without it
            and without explicit arguments the legacy D + D pair is used and
            labelled ``legacy_default_dd``.

    Returns:
        Dict with sensitivity bookkeeping enhancement plus diagnostics:
        ``screening_potential_ev``, ``thermal_energy_ev``,
        ``sommerfeld_parameter``, ``exponent_raw``, ``exponent_applied``,
        ``is_saturated``, ``assenbaum_applicable`` / ``formula_claimed``
        (EQ-ASSEN-DOM-01 algebraic), F07 accuracy fields
        (``ue_over_e``, ``accuracy_licensed``, ``approximation_license``,
        ``declared_approximation_relative_error``, ``physical_enhancement``),
        ``exceeds_adiabatic_limit`` (RR-007 anomalous metal vs gas-target
        adiabatic floor — distinct from Assenbaum domain), ``model`` and
        ``citations``.

        ``enhancement`` is capped sensitivity bookkeeping and must not be
        treated as a physical Assenbaum factor unless
        ``approximation_license == "licensed"``. Outside the accuracy regime
        ``physical_enhancement`` is ``None`` (approximation-not-licensed).
    """
    potential_range = get_screening_potential_range(material)
    u_screen_ev = (
        float(screening_potential_ev)
        if screening_potential_ev is not None
        else float(potential_range.typical)
    )
    u_screen_ev = max(u_screen_ev, 0.0)

    pair = _resolve_screening_pair(reaction=reaction, z1=z1, z2=z2, mass_amu=mass_amu)
    energy_ev = thermal_energy_ev(temperature_k)
    eta = sommerfeld_parameter(
        energy_ev,
        z1=pair["z1"],
        z2=pair["z2"],
        reduced_mass_amu=pair["reduced_mass_amu"],
    )

    exponent_raw = math.pi * eta * u_screen_ev / energy_ev
    # The ceiling is a claim-tier governance limit (MAX_ENHANCEMENT_FACTOR), so
    # cap the exponent at its logarithm instead of an unrelated magic number.
    exponent_cap = math.log(max(float(ceiling), 1.0 + 1e-12))
    exponent_applied = min(exponent_raw, exponent_cap)
    # exp(log(ceiling)) can round to just above the ceiling, so clamp explicitly:
    # the ceiling is a reporting contract and must be a hard bound.
    enhancement = min(math.exp(exponent_applied), float(ceiling))

    # exp(exponent_raw) overflows float64 well before the collapse peak (the
    # exponent reaches ~200 there), so the uncapped magnitude is reported in log
    # space. Without this the capped value is all a client sees and a saturated
    # screening term looks identical for every material.
    log10_enhancement_raw = exponent_raw / math.log(10.0)

    # Lean Assenbaum domain (EQ-ASSEN-DOM-01). Independent of the adiabatic
    # metal/gas floor (RR-007 / screening_data.ADIABATIC_LIMIT_EV).
    is_assenbaum_applicable = assenbaum_applicable(u_screen_ev, energy_ev)
    ratio = ue_over_e(u_screen_ev, energy_ev)
    is_accuracy_licensed = assenbaum_accuracy_licensed(u_screen_ev, energy_ev)
    approx_error = declared_approximation_relative_error(u_screen_ev, energy_ev)
    approximation_license = (
        APPROXIMATION_LICENSED
        if is_accuracy_licensed
        else APPROXIMATION_NOT_LICENSED
    )
    # No physical Assenbaum output outside the licensed accuracy regime (F07).
    physical_enhancement = float(enhancement) if is_accuracy_licensed else None

    return {
        "enhancement": float(enhancement),
        "physical_enhancement": physical_enhancement,
        "log10_enhancement_raw": float(log10_enhancement_raw),
        "screening_potential_ev": u_screen_ev,
        "screening_potential_range_ev": potential_range.as_uq_prior(),
        "thermal_energy_ev": float(energy_ev),
        "sommerfeld_parameter": float(eta),
        "exponent_raw": float(exponent_raw),
        "exponent_applied": float(exponent_applied),
        "exponent_cap": float(exponent_cap),
        "is_saturated": bool(exponent_raw > exponent_cap),
        "assenbaum_applicable": bool(is_assenbaum_applicable),
        "formula_claimed": bool(is_assenbaum_applicable),
        "domain_equation_id": "EQ-ASSEN-DOM-01",
        "ue_over_e": None if ratio is None else float(ratio),
        "accuracy_licensed": bool(is_accuracy_licensed),
        "accuracy_max_ue_over_e": float(ALR_ACCURACY_MAX_UE_OVER_E),
        "approximation_license": approximation_license,
        "declared_approximation_relative_error": (
            None if approx_error is None else float(approx_error)
        ),
        "accuracy_equation_id": "EQ-ASSEN-ACC-01",
        # Gas-target screening sits at the adiabatic limit; a metal-host value far
        # above it is the "anomalous screening" regime, which static Thomas-Fermi
        # theory does not explain. Flagged rather than silently assumed — and
        # must not be conflated with Assenbaum domain validity above.
        "exceeds_adiabatic_limit": bool(u_screen_ev > ADIABATIC_LIMIT_EV),
        "adiabatic_limit_ev": float(ADIABATIC_LIMIT_EV),
        "model": SCREENING_MODEL_ID,
        "citations": list(potential_range.citations),
        "reaction_id": pair["reaction_id"],
        "reaction_source": pair["reaction_source"],
        "reduced_mass_amu": float(pair["reduced_mass_amu"]),
    }


def _resolve_screening_pair(
    *,
    reaction: Optional["ReactionSpec"],
    z1: Optional[int],
    z2: Optional[int],
    mass_amu: Optional[float],
) -> Dict[str, Any]:
    """Charges, reduced mass and provenance label for the screened pair."""
    if reaction is not None:
        if reaction.reduced_mass_amu is None:
            raise ValueError(f"{reaction.reaction_id}: reaction has no kinematics")
        return {
            "z1": int(reaction.z1),
            "z2": int(reaction.z2),
            "reduced_mass_amu": float(reaction.reduced_mass_amu),
            "reaction_id": reaction.reaction_id,
            "reaction_source": REACTION_SOURCE_SPEC,
        }
    is_explicit = any(value is not None for value in (z1, z2, mass_amu))
    one_reactant_mass = DEFAULT_MASS_AMU if mass_amu is None else float(mass_amu)
    return {
        "z1": DEFAULT_Z1 if z1 is None else int(z1),
        "z2": DEFAULT_Z2 if z2 is None else int(z2),
        "reduced_mass_amu": 0.5 * one_reactant_mass,
        "reaction_id": None if is_explicit else LEGACY_DEFAULT_REACTION_ID,
        "reaction_source": (
            REACTION_SOURCE_ARGUMENTS if is_explicit else REACTION_SOURCE_LEGACY_DEFAULT
        ),
    }
