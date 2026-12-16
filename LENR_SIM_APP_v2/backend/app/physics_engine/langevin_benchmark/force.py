"""Vs1 and the two force modes.

JCF14 lines 330-400 were read from the public PDF. The same force lines appear
in the uploaded DDL2 listing. Line 390 writes
``FDD = -(6.3E-3)*(y+y^3)*exp(-y)`` and line 400 adds ``(FJ+FK)*FDD``. That
term is not the quotient-rule derivative of the listed Delta.

``gradient_consistent`` differentiates the listed Vs1. The listing's FJD and
FKD use the rounded prefactor 5.14E-4; the analytic mode uses the chain rule
on the printed J and K.
"""
from __future__ import annotations

import math
from typing import Dict

from .constants import (
    GRADIENT_CONSISTENT,
    LISTING_A0_PM,
    LISTING_BA_RECOMMENDED,
    LISTING_DERIV_PREFACTOR,
    LISTING_E2_KEV_PM,
    LISTING_FAITHFUL,
    LISTING_FDD_PREFACTOR,
    LISTING_J_PREFACTOR,
    LISTING_VH_KEV,
    MODES,
)


def _finite_positive(name: str, value: float) -> float:
    number = float(value)
    if not math.isfinite(number) or number <= 0.0:
        raise ValueError(f"{name} must be positive and finite")
    return number


def vs1_parts(radius_pm: float, mass: float, charge: float, *, include_vh: bool) -> Dict[str, float]:
    radius = _finite_positive("radius_pm", radius_pm)
    mass = _finite_positive("mass", mass)
    charge = _finite_positive("charge", charge)
    y = mass * charge * radius / LISTING_A0_PM
    coeff = LISTING_J_PREFACTOR * charge * charge * mass
    fj = coeff * (-1.0 / y + (1.0 + 1.0 / y) * math.exp(-2.0 * y))
    fk = -coeff * (1.0 + y) * math.exp(-y)
    delta = (1.0 + y + y * y / 3.0) * math.exp(-y)
    vh = -LISTING_VH_KEV * charge * charge * mass if include_vh else 0.0
    vs = vh + LISTING_E2_KEV_PM / radius + (fj + fk) / (1.0 + delta)
    return {"y": y, "fj": fj, "fk": fk, "delta": delta, "vh": vh, "vs1": vs}


def listed_derivative(radius_pm: float, mass: float, charge: float) -> float:
    parts = vs1_parts(radius_pm, mass, charge, include_vh=True)
    y = parts["y"]
    fjd = LISTING_DERIV_PREFACTOR * charge**3 * mass**2 * (
        (1.0 - math.exp(-2.0 * y)) / y**2 - 2.0 * (1.0 + 1.0 / y) * math.exp(-2.0 * y)
    )
    fkd = LISTING_DERIV_PREFACTOR * charge**3 * mass**2 * y * math.exp(-y)
    fdd = -LISTING_FDD_PREFACTOR * (y + y**3) * math.exp(-y)
    delta = parts["delta"]
    return -LISTING_E2_KEV_PM / radius_pm**2 + (
        (fjd + fkd) * (1.0 + delta) + (parts["fj"] + parts["fk"]) * fdd
    ) / (1.0 + delta) ** 2


def analytic_derivative(radius_pm: float, mass: float, charge: float) -> float:
    parts = vs1_parts(radius_pm, mass, charge, include_vh=True)
    y = parts["y"]
    chain = mass * charge / LISTING_A0_PM
    coeff = LISTING_J_PREFACTOR * charge * charge * mass
    # dJ/dy and dK/dy of the printed J and K, then chain rule.
    dj_dy = coeff * (
        1.0 / y**2
        + (-1.0 / y**2) * math.exp(-2.0 * y)
        - 2.0 * (1.0 + 1.0 / y) * math.exp(-2.0 * y)
    )
    dk_dy = coeff * y * math.exp(-y)
    dd_dy = -((y + y * y) / 3.0) * math.exp(-y)
    dj = dj_dy * chain
    dk = dk_dy * chain
    dd = dd_dy * chain
    delta = parts["delta"]
    return -LISTING_E2_KEV_PM / radius_pm**2 + (
        (dj + dk) * (1.0 + delta) - (parts["fj"] + parts["fk"]) * dd
    ) / (1.0 + delta) ** 2


def derivative(radius_pm: float, mass: float, charge: float, mode: str) -> float:
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    if mode == LISTING_FAITHFUL:
        return listed_derivative(radius_pm, mass, charge)
    return analytic_derivative(radius_pm, mass, charge)


def acceleration(
    radius_pm: float,
    *,
    mass: float,
    charge: float,
    bias: float,
    ek_kev_pm: float,
    n_faces: float,
    n_edges: float,
    fmrev: float,
    mode: str,
) -> Dict[str, float]:
    """Inward acceleration of the listing coordinate R = R0 - Rdd.

    G = BA*FCOND + BALANCE, with FCOND = (EK*fmrev/FNe)/Rdd^2 and
    BALANCE = (FNf*fmrev/FNe)*DVS. BA is an input; the listing comment
    recommends 0.91 and is not a hidden default inside the force.
    """
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    radius = _finite_positive("radius_pm", radius_pm)
    edges = _finite_positive("n_edges", n_edges)
    faces = float(n_faces)
    if not math.isfinite(faces) or faces < 0.0:
        raise ValueError("n_faces must be finite and non-negative")
    dvs = derivative(radius, mass, charge, mode)
    fcond = (float(ek_kev_pm) * float(fmrev) / edges) / radius**2
    balance = (faces * float(fmrev) / edges) * dvs
    g = float(bias) * fcond + balance
    return {
        "dvs": dvs,
        "fcond": fcond,
        "balance": balance,
        "g": g,
        "bias_recommended_unused": LISTING_BA_RECOMMENDED,
    }
