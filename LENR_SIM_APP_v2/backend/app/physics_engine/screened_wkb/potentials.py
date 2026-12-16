"""Screened two-body potentials for the M11 screened-WKB harness (MeV, fm).

Every potential is returned as a spec dict with a callable ``potential`` and
the Coulomb constant it uses, so the bare reference for an enhancement ratio
always uses the same constant as the screened potential.

Thomas–Fermi here is the linearized (static, long-wavelength) response of a
degenerate free-electron gas. Its radial form is Yukawa; only the screening
length differs, so the TF and Yukawa rows differ by their length source.
"""
from __future__ import annotations

import math
from typing import Callable, Dict, Optional

from scipy import constants as _sc
from scipy.special import lambertw

from app.physics_engine.eqpet_benchmark.constants import CORRECTED, LISTING_E2_KEV_PM, hbar_c_mev_fm
from app.physics_engine.eqpet_benchmark.potentials import vs1

Potential = Callable[[float], float]

EV_TO_MEV = 1.0e-6
M_TO_FM = 1.0e15

EVIDENCE_REFERENCE_LIMIT = "reference_limit"
EVIDENCE_TEXTBOOK_LINEAR_RESPONSE = "textbook_linear_response_model"
EVIDENCE_PARAMETRIC_CITED_UE = "parametric_form_matched_to_cited_ue"
EVIDENCE_FITTED_SHIFT = "fitted_constant_shift_form"
EVIDENCE_MODEL_ASSUMPTION = "model_assumption_unlicensed_below_lattice_scale"
EVIDENCE_AUTHOR_HYPOTHESIS = "author_hypothesis_unconfirmed"


def codata_coulomb_mev_fm() -> float:
    """e²/(4πε₀) = α·ħc in MeV·fm."""
    return float(_sc.alpha) * hbar_c_mev_fm()


def _positive(name: str, value: float) -> float:
    number = float(value)
    if not math.isfinite(number) or number <= 0.0:
        raise ValueError(f"{name} must be positive and finite")
    return number


def thomas_fermi_length_fm(mobile_electron_density_m3: float) -> Dict[str, float]:
    """λ_TF = 1/k_TF with k_TF² = 3 n e² / (2 ε₀ E_F), E_F = ħ²(3π²n)^(2/3) / (2 m_e)."""
    n_e = _positive("mobile_electron_density_m3", mobile_electron_density_m3)
    fermi_energy_j = (_sc.hbar ** 2) * (3.0 * math.pi ** 2 * n_e) ** (2.0 / 3.0) / (2.0 * _sc.m_e)
    k_tf_sq = 3.0 * n_e * _sc.e ** 2 / (2.0 * _sc.epsilon_0 * fermi_energy_j)
    return {
        "screening_length_fm": M_TO_FM / math.sqrt(k_tf_sq),
        "fermi_energy_ev": fermi_energy_j / _sc.e,
        "mobile_electron_density_m3": n_e,
    }


def yukawa_length_for_shift_fm(u_e_ev: float, coulomb_mev_fm: float, z1z2: float = 1.0) -> float:
    """λ with Z1Z2e²/λ = U_e: the small-R expansion of Yukawa is a constant shift U_e."""
    return coulomb_mev_fm * z1z2 / (_positive("u_e_ev", u_e_ev) * EV_TO_MEV)


def _spec(
    potential_id: str,
    family: str,
    potential: Potential,
    coulomb: float,
    evidence_status: str,
    evidence_note: str,
    *,
    turning_point: Optional[Callable[[float], float]] = None,
    u_e_equivalent_ev: Optional[float] = None,
    parameters: Optional[Dict[str, object]] = None,
    hypothesis_potential: bool = False,
) -> Dict[str, object]:
    return {
        "id": potential_id,
        "family": family,
        "potential": potential,
        "coulomb_mev_fm": coulomb,
        "analytic_turning_point": turning_point,
        "u_e_equivalent_ev": u_e_equivalent_ev,
        "parameters": dict(parameters or {}),
        "evidence_status": evidence_status,
        "evidence_note": evidence_note,
        "hypothesis_potential": hypothesis_potential,
        "paper_model_estimate": hypothesis_potential,
    }


def bare_coulomb_spec(coulomb: float, z1z2: float = 1.0) -> Dict[str, object]:
    k = coulomb * z1z2
    return _spec(
        "bare_coulomb",
        "bare",
        lambda radius: k / radius,
        coulomb,
        EVIDENCE_REFERENCE_LIMIT,
        "Unscreened point-charge Coulomb barrier; reference for every enhancement ratio.",
        turning_point=lambda energy: k / energy,
        u_e_equivalent_ev=0.0,
        parameters={"z1z2": z1z2},
    )


def yukawa_spec(
    screening_length_fm: float,
    coulomb: float,
    *,
    potential_id: str = "yukawa",
    family: str = "yukawa",
    evidence_status: str = EVIDENCE_PARAMETRIC_CITED_UE,
    evidence_note: str = "Yukawa form is an assumption; its length is an input.",
    z1z2: float = 1.0,
    parameters: Optional[Dict[str, object]] = None,
) -> Dict[str, object]:
    lam = _positive("screening_length_fm", screening_length_fm)
    k = coulomb * z1z2

    def turning(energy: float) -> float:
        return lam * float(lambertw(k / (lam * energy)).real)

    return _spec(
        potential_id,
        family,
        lambda radius: (k / radius) * math.exp(-radius / lam),
        coulomb,
        evidence_status,
        evidence_note,
        turning_point=turning,
        u_e_equivalent_ev=k / lam / EV_TO_MEV,
        parameters={"screening_length_fm": lam, "z1z2": z1z2, **(parameters or {})},
    )


def thomas_fermi_spec(mobile_electron_density_m3: float, coulomb: float, source: str) -> Dict[str, object]:
    tf = thomas_fermi_length_fm(mobile_electron_density_m3)
    return yukawa_spec(
        tf["screening_length_fm"],
        coulomb,
        potential_id="thomas_fermi_linearized",
        family="thomas_fermi",
        evidence_status=EVIDENCE_TEXTBOOK_LINEAR_RESPONSE,
        evidence_note=(
            "Static linearized Thomas–Fermi of a free-electron gas at the host mobile-electron "
            "density. Its equivalent U_e sits near the ~25 eV gas-target adiabatic limit and "
            "below the cited Pd–D range (250–18,000 eV); static TF does not explain that range."
        ),
        parameters={
            "fermi_energy_ev": tf["fermi_energy_ev"],
            "mobile_electron_density_m3": tf["mobile_electron_density_m3"],
            "density_source": source,
        },
    )


def constant_shift_spec(u_e_ev: float, coulomb: float, source: str, z1z2: float = 1.0) -> Dict[str, object]:
    if not math.isfinite(float(u_e_ev)) or float(u_e_ev) < 0.0:
        raise ValueError("u_e_ev must be finite and >= 0")
    u_mev = float(u_e_ev) * EV_TO_MEV
    k = coulomb * z1z2
    return _spec(
        "constant_shift",
        "constant_shift",
        lambda radius: k / radius - u_mev,
        coulomb,
        EVIDENCE_FITTED_SHIFT,
        (
            "V = Z1Z2e²/R − U_e, the form behind exp(πηU_e/E). Cited U_e values are fitted "
            "from measured enhancement, so this row restates a fit, not a mechanism."
        ),
        turning_point=lambda energy: k / (energy + u_mev),
        u_e_equivalent_ev=float(u_e_ev),
        parameters={"u_e_ev": float(u_e_ev), "u_e_source": source, "z1z2": z1z2},
    )


def dielectric_spec(epsilon_r: float, coulomb: float, z1z2: float = 1.0) -> Dict[str, object]:
    eps = _positive("epsilon_r", epsilon_r)
    if eps < 1.0:
        raise ValueError("static epsilon_r must be >= 1")
    k = coulomb * z1z2 / eps
    return _spec(
        "dielectric_static",
        "dielectric",
        lambda radius: k / radius,
        coulomb,
        EVIDENCE_MODEL_ASSUMPTION,
        (
            "Uniform static relative permittivity applied at every separation. A macroscopic "
            "ε_r has no licence below the lattice scale; sensitivity row only."
        ),
        turning_point=lambda energy: k / energy,
        u_e_equivalent_ev=None,
        parameters={"epsilon_r": eps, "z1z2": z1z2},
    )


def eqpet_hypothesis_spec(mass: float, charge: float) -> Dict[str, object]:
    """EQPET Vs1(m, Z) − VH from the EQPET port (HMEQPET units, corrected scaled y).

    Vs1 tends to VH + (1 − Z)e²/R at large R, so subtracting VH puts the
    asymptote at zero only for Z = 1.
    """
    probe = vs1(1.0, mass, charge, mode=CORRECTED, program="hmeqpet", units="mev_fm")
    vh = probe["vh"]

    def potential(radius: float) -> float:
        return vs1(radius, mass, charge, mode=CORRECTED, program="hmeqpet", units="mev_fm")["vs1"] - vh

    return _spec(
        f"eqpet_vs1_m{mass:g}_z{charge:g}",
        "eqpet_hypothesis",
        potential,
        LISTING_E2_KEV_PM,
        EVIDENCE_AUTHOR_HYPOTHESIS,
        (
            "Takahashi EQPET Vs1(m, Z) as ported in eqpet_benchmark (NHFE 2026-11-30 listings, "
            "2008 galley appendix). The dde*(m, Z) quasi-particle and the TSC state are the "
            "author's hypothesis. No independent measurement of Vs or of a screened d–d barrier "
            "exists. Paper model estimate; takahashi_tsc empirical_support stays speculative."
        ),
        parameters={"m": mass, "Z": charge, "vh_mev": vh, "asymptote": "VH + (1 - Z) e^2 / R"},
        hypothesis_potential=True,
    )
