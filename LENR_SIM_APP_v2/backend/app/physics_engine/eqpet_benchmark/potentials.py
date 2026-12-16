"""EQPET screened potentials from the uploaded NHFE listings and the 2008 galley appendix.

JCMNS 1 Eqs. 36–43 and the JCF14 document were unread. The uploaded sign note
is the DDL2 erratum on galley (A-4)/(A-9). 2009 Eqs. (36)–(37) are Langevin
and Vtsc, not those unread JCMNS equations.

``listing_faithful`` copies each program's printed conventions:
ddee uses y = R/a0 and eV/nm; GWF2, the cluster-potential program, and
HMEQPET use y = m·Z·R/a0.

``corrected`` uses y = m·Z·R/a0 for every caller.

Line 450 reads FDD(I) before line 460 sets it. BASIC arrays start at 0, so the
exchange term uses FDD = 0. That listing order is kept.
"""
from __future__ import annotations

import math
from typing import Dict, Tuple

from .constants import (
    CORRECTED,
    LISTING_A0_PM,
    LISTING_DDEE_A0_NM,
    LISTING_E2_EV_NM,
    LISTING_E2_KEV_PM,
    LISTING_EULER,
    LISTING_FAITHFUL,
    LISTING_VH_EV,
    LISTING_VH_KEV,
    MODES,
)


def _finite_positive(name: str, value: float) -> float:
    number = float(value)
    if not math.isfinite(number) or number <= 0.0:
        raise ValueError(f"{name} must be positive and finite")
    return number


def screening_y(radius: float, mass: float, charge: float, a0: float, mode: str, program: str) -> float:
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    if mode == CORRECTED or program != "ddee":
        return radius * charge * mass / a0
    return radius / a0


def _ei_listing(dx: float) -> float:
    """Printed 10-term Ei stand-in. Natural log, as BASIC LOG."""
    total = 0.0
    for k in range(1, 11):
        arg = k * dx
        if arg <= 0.0:
            raise ValueError("Ei stand-in argument must be positive")
        total += 1.0 / math.log(arg)
    return -dx * total


def _jk_delta(y: float, charge: float, a_scale: float, e2: float) -> Tuple[float, float, float]:
    coulomb = charge * (e2 / a_scale)
    fj = coulomb * (-1.0 / y + (1.0 + 1.0 / y) * math.exp(-2.0 * y))
    # NHFE listings print the minus on K. The uploaded DDL2 erratum says
    # galley (A-4) is missing that minus. JCMNS 1 was unread.
    fk = -coulomb * (1.0 + y) * math.exp(-y)
    delta = (1.0 + y + y * y / 3.0) * math.exp(-y)
    return fj, fk, delta


def vs1(
    radius: float,
    mass: float,
    charge: float,
    *,
    mode: str,
    program: str,
    units: str,
) -> Dict[str, float]:
    """Evaluate Vs1.

    ``units`` is ``ev_nm`` (ddee), ``kev_pm`` (GWF2 / cluster), or
    ``mev_fm`` (HMEQPET: AZERO = 52.9×10³ fm, VH in MeV, 1.44/R in MeV).
    """
    radius = _finite_positive("radius", radius)
    mass = _finite_positive("mass", mass)
    charge = _finite_positive("charge", charge)
    if units == "ev_nm":
        a0 = LISTING_DDEE_A0_NM if (mode == LISTING_FAITHFUL and program == "ddee") else LISTING_A0_PM * 1.0e-3
        e2 = LISTING_E2_EV_NM
        vh = -LISTING_VH_EV * mass * charge * charge
    elif units == "kev_pm":
        a0 = LISTING_A0_PM
        e2 = LISTING_E2_KEV_PM
        vh = -LISTING_VH_KEV * mass * charge * charge
    elif units == "mev_fm":
        # HMEQPET listing line 200: AZERO = 52.9*10^3; line 210: VH × 1.0E-3.
        # 1.44 keV·pm = 1.44 MeV·fm, so the printed 1.44/R stays 1.44 when R is fm.
        a0 = LISTING_A0_PM * 1.0e3
        e2 = LISTING_E2_KEV_PM
        vh = -LISTING_VH_KEV * 1.0e-3 * mass * charge * charge
    else:
        raise ValueError("units must be ev_nm, kev_pm, or mev_fm")
    y = screening_y(radius, mass, charge, a0, mode, program)
    a_scale = a0 / charge / mass
    fj, fk, delta = _jk_delta(y, charge, a_scale, e2)
    value = vh + e2 / radius + (fj + fk) / (1.0 + delta)
    return {
        "radius": radius,
        "y": y,
        "vh": vh,
        "fj": fj,
        "fk": fk,
        "delta": delta,
        "vs1": value,
        "a0": a0,
        "units": units,
    }


def vs2_listing(
    radius: float,
    mass: float,
    charge: float,
    *,
    mode: str,
    program: str,
    units: str,
) -> Dict[str, float]:
    """Vs2 with the printed FDD-before-set order (FDD read as 0)."""
    base = vs1(radius, mass, charge, mode=mode, program=program, units=units)
    y = base["y"]
    a0 = base["a0"]
    if units == "ev_nm":
        e2 = LISTING_E2_EV_NM
    elif units in ("kev_pm", "mev_fm"):
        e2 = LISTING_E2_KEV_PM
    else:
        raise ValueError("units must be ev_nm, kev_pm, or mev_fm")
    a_scale = a0 / charge / mass
    fjd = (e2 * charge * charge / a_scale) * (
        1.0 / y - math.exp(-2.0 * y) * (1.0 / y + 11.0 / 8.0 + 3.0 * y / 4.0 + y * y / 6.0)
    )
    fdd_read = 0.0
    xm2 = math.exp(2.0 * y)
    fei2 = _ei_listing(0.1 * xm2)
    # ddee listing sets xm4 = exp(4y); GWF2/cluster/HMEQPET set dxm4 = 0.1*xm2*xm2.
    if program == "ddee" and mode == LISTING_FAITHFUL:
        fei4 = _ei_listing(0.1 * math.exp(4.0 * y))
    else:
        fei4 = _ei_listing(0.1 * xm2 * xm2)
    fd = base["delta"]
    fkd = (e2 * charge * charge / 5.0 / a_scale) * (
        -(math.exp(-2.0 * y)) * (-25.0 / 8.0 + 23.0 * y / 4.0 + 3.0 * y * y + y ** 3 / 3.0)
        + (y / 6.0)
        * (fd * fd * (LISTING_EULER + math.log(y)) + fdd_read * fdd_read * fei4 - 2.0 * fd * fdd_read * fei2)
    )
    fdd_set = math.exp(-y) * (1.0 - y + y ** 3 / 3.0)
    vh = base["vh"]
    fj = base["fj"]
    fk = base["fk"]
    vs2 = 2.0 * vh + e2 / radius + (2.0 * fj + fjd + 2.0 * fd * fk + fkd) / (1.0 + fd * fd)
    return {
        **base,
        "fjd": fjd,
        "fkd": fkd,
        "fdd_read_before_set": fdd_read,
        "fdd_after_set": fdd_set,
        "vs2": vs2,
    }


def jcmns_k_without_listing_minus(radius_pm: float, mass: float, charge: float) -> float:
    """Galley (A-4) as printed: K without a minus.

    The plan attributed the same formula to unread JCMNS 1 Eq. 41. That page
    was not in the uploads and was not reconstructed.
    """
    y = radius_pm * charge * mass / LISTING_A0_PM
    a_scale = LISTING_A0_PM / charge / mass
    return charge * (LISTING_E2_KEV_PM / a_scale) * (1.0 + y) * math.exp(-y)
