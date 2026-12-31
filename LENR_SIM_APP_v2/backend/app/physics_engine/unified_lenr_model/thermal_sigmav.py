"""Maxwellian ⟨σv⟩ for the two-body reference, carried in log space (Review 03 P1-06 / M04).

Thermal reactivity of a pair with reduced mass μ at temperature T:

    ⟨σv⟩ = sqrt(8/(πμ)) · (kT)^(-3/2) · ∫_0^∞ E σ(E) exp(−E/kT) dE
         = v̄ · ∫_0^∞ x e^(−x) σ(x·kT) dx,     v̄ = sqrt(8kT/(πμ)),  x = E/kT

For a constant σ0 the second line is σ0·v̄ exactly, because ∫ x e^(−x) dx = 1.

Non-resonant charged-particle cross section (Gamow form):

    σ(E) = S(E)/E · exp(−sqrt(E_G/E)),     E_G = 2μc²(παZ1Z2)²

so exp(−sqrt(E_G/E)) = exp(−2πη). S is tabulated in keV·b and converted with
1 keV·b = 1e3 · e · 1e-28 J·m². With the constant-shift screening prescription
the cross section is σ(E + U_e) while the flux factor keeps E.

The integral is a trapezoid sum in u = ln x, taken with log-sum-exp, so
ln⟨σv⟩ stays finite where ⟨σv⟩ underflows. For bare D + D at room temperature
the integrand peaks at the Gamow peak E0 = (sqrt(E_G)·kT/2)^(2/3) ≈ 200 kT, so
σ(kT)·v̄ (``cross_sections.two_body_rate_terms``) is a single-energy proxy, not
the thermal rate. Thermal two-body only: the localized R = n_sites·P_occ·Γ of
the trapped-state mode is a separate path and is not computed here.
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional, Tuple

import numpy as np
from scipy import constants as const
from scipy.special import logsumexp

from app.physics.weak_interaction import ULM_FACTOR_EXACT_ZERO, ULM_FACTOR_UNDERFLOW
from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR
from app.physics_engine.mhd.nuclear_force_coupling import get_sfactor_parameters

from .reaction_identity import ReactionIdentity
from .reaction_spec import (
    CHANNEL_LOADED_ISOTOPE_UNKNOWN,
    CHANNEL_POPULATION_UNKNOWN,
    CHANNEL_UNSUPPORTED,
    ReactionSpec,
)
from .tsc_formation_yield import RATE_NOT_COMPUTABLE

ENERGY_MAXWELLIAN = "maxwellian_sigmav"
ENERGY_SINGLE_KT_PROXY = "single_energy_kT_proxy"

#: 1 keV·b in J·m² (1 keV = 1e3·e J, 1 b = 1e-28 m²).
KEV_BARN_TO_J_M2 = 1e3 * const.e * 1e-28
_J_PER_KEV = 1e3 * const.e

VALUE_FINITE = "finite"
VALUE_UNDERFLOW = ULM_FACTOR_UNDERFLOW
VALUE_EXACT_ZERO = ULM_FACTOR_EXACT_ZERO
VALUE_INVALID = "invalid"
VALUE_UNSUPPORTED = "unsupported"
VALUE_MISSING = "missing"
VALUE_STATUSES = (
    VALUE_FINITE, VALUE_UNDERFLOW, VALUE_EXACT_ZERO, VALUE_INVALID, VALUE_UNSUPPORTED, VALUE_MISSING,
)
_VALUE_BY_RATE_STATUS = {
    CHANNEL_UNSUPPORTED: VALUE_UNSUPPORTED,
    CHANNEL_POPULATION_UNKNOWN: VALUE_MISSING,
    CHANNEL_LOADED_ISOTOPE_UNKNOWN: VALUE_MISSING,
    RATE_NOT_COMPUTABLE: VALUE_MISSING,
}

S_RANGE_WITHIN = "within_declared_range"
S_RANGE_BELOW = "below_declared_range"
S_RANGE_ABOVE = "above_declared_range"
S_RANGE_STRADDLES = "straddles_declared_range_edge"
S_RANGE_UNDECLARED = "range_undeclared"
S_FORM_CONSTANT = "constant_S0"
S_FORM_POLYNOMIAL = "polynomial_S0_S1_S2"

# Quadrature in u = ln x. The coarse grid locates the peak; the fine grid covers
# every node within e^-60 of it. The reported energy window is where the
# energy-space integrand E σ e^(−E/kT) is within e^-10 of its maximum.
_X_MIN = 1e-15
_X_MAX_FLOOR = 1e3
_N_COARSE = 4001
_N_FINE = 2001
_KEEP_NEPERS = 60.0
_WINDOW_NEPERS = 10.0
# Step-halving above this (natural log) is a failed refinement, not a rate.
_CONVERGENCE_NEPERS = 1e-4
FAULT_INVALID_INTEGRAND = "invalid_integrand"
FAULT_FAILED_CONVERGENCE = "failed_convergence"


def value_status_for_rate_status(rate_status: str) -> str:
    """Value status of a rate that was not computed (``unsupported`` / ``missing``)."""
    return _VALUE_BY_RATE_STATUS.get(rate_status, VALUE_MISSING)


@dataclass(frozen=True)
class LogMaxwellianIntegral:
    """ln ∫ x e^(−x) σ(x·kT) dx (σ in m²) and where its mass lies."""

    ln_value: float
    x_peak: Optional[float]
    x_window: Optional[Tuple[float, float]]
    ln_step_halving_delta: Optional[float]
    n_nodes: int
    at_grid_edge: bool
    fault: Optional[str] = None


def _ln_trapezoid(ln_f: np.ndarray, step: float) -> float:
    ln_w = np.zeros_like(ln_f)
    ln_w[0] = ln_w[-1] = math.log(0.5)
    return float(logsumexp(ln_f + ln_w) + math.log(step))


def _ln_integrand_u(u: np.ndarray, ln_sigma_of_x: Callable[[np.ndarray], np.ndarray]) -> np.ndarray:
    """ln of x² e^(−x) σ(x kT): the integrand in u = ln x (dx = x du)."""
    x = np.exp(u)
    return 2.0 * u - x + ln_sigma_of_x(x)


def log_maxwellian_integral(
    ln_sigma_of_x: Callable[[np.ndarray], np.ndarray], *, x_peak_hint: float = 1.0
) -> LogMaxwellianIntegral:
    """Trapezoid + log-sum-exp estimate of ln ∫_0^∞ x e^(−x) σ(x kT) dx.

    ``ln_sigma_of_x`` returns ln σ (m²) at dimensionless energies x = E/kT and
    may return −inf where σ = 0. ``ln_step_halving_delta`` compares the sum with
    every other node of the same grid.
    """
    u = np.linspace(math.log(_X_MIN), math.log(max(_X_MAX_FLOOR, 50.0 * x_peak_hint)), _N_COARSE)
    h = _ln_integrand_u(u, ln_sigma_of_x)
    if np.any(np.isnan(h)):
        return LogMaxwellianIntegral(
            math.nan, None, None, None, _N_COARSE, False, FAULT_INVALID_INTEGRAND
        )
    if not np.any(np.isfinite(h)):
        return LogMaxwellianIntegral(-math.inf, None, None, None, _N_COARSE, False)
    keep = np.flatnonzero(h >= np.max(h) - _KEEP_NEPERS)
    at_edge = bool(keep[0] == 0 or keep[-1] == len(u) - 1)
    lo, hi = max(int(keep[0]) - 1, 0), min(int(keep[-1]) + 1, len(u) - 1)
    u_fine = np.linspace(u[lo], u[hi], _N_FINE)
    h_fine = _ln_integrand_u(u_fine, ln_sigma_of_x)
    if np.any(np.isnan(h_fine)):
        return LogMaxwellianIntegral(
            math.nan, None, None, None, _N_FINE, at_edge, FAULT_INVALID_INTEGRAND
        )
    step = float(u_fine[1] - u_fine[0])
    ln_value = _ln_trapezoid(h_fine, step)
    ln_half = _ln_trapezoid(h_fine[::2], 2.0 * step)
    if not math.isfinite(ln_value) or not math.isfinite(ln_half):
        fault = FAULT_INVALID_INTEGRAND if math.isnan(ln_value) or math.isnan(ln_half) else None
        if fault:
            return LogMaxwellianIntegral(
                math.nan, None, None, None, _N_FINE, at_edge, fault
            )
        return LogMaxwellianIntegral(-math.inf, None, None, None, _N_FINE, at_edge)
    delta = abs(ln_value - ln_half)
    ln_energy_integrand = h_fine - u_fine
    peak = int(np.argmax(ln_energy_integrand))
    inside = np.flatnonzero(ln_energy_integrand >= ln_energy_integrand[peak] - _WINDOW_NEPERS)
    fault = FAULT_FAILED_CONVERGENCE if delta > _CONVERGENCE_NEPERS else None
    return LogMaxwellianIntegral(
        ln_value=ln_value,
        x_peak=float(math.exp(u_fine[peak])),
        x_window=(float(math.exp(u_fine[inside[0]])), float(math.exp(u_fine[inside[-1]]))),
        ln_step_halving_delta=delta,
        n_nodes=_N_FINE,
        at_grid_edge=at_edge,
        fault=fault,
    )


def gamow_energy_j(spec: ReactionSpec) -> float:
    """E_G = 2μc²(παZ1Z2)² in J."""
    return 2.0 * spec.reduced_mass_kg * const.c**2 * (math.pi * const.alpha * spec.z1 * spec.z2) ** 2


def gamow_peak_j(e_gamow_j: float, kt_j: float) -> float:
    """Bare Gamow peak E0 = (sqrt(E_G)·kT/2)^(2/3) in J."""
    return (math.sqrt(e_gamow_j) * kt_j / 2.0) ** (2.0 / 3.0)


def _s_factor_kev_b(params: Dict[str, float], energy_kev: Any) -> Any:
    return params["S_0"] + params.get("S_1", 0.0) * energy_kev + params.get("S_2", 0.0) * energy_kev**2


def _ln_sigma_gamow(params: Dict[str, float], e_gamow_j: float, kt_j: float, shift_j: float):
    def ln_sigma(x: np.ndarray) -> np.ndarray:
        e_eff = x * kt_j + shift_j
        s_kev_b = _s_factor_kev_b(params, e_eff / _J_PER_KEV)
        with np.errstate(divide="ignore", invalid="ignore"):
            out = np.log(s_kev_b * KEV_BARN_TO_J_M2) - np.log(e_eff) - np.sqrt(e_gamow_j / e_eff)
        finite = np.isfinite(s_kev_b) & np.isfinite(e_eff)
        positive = finite & (s_kev_b > 0.0) & (e_eff > 0.0)
        # NaN S(E) or energy is invalid; a finite non-positive S is a true zero.
        return np.where(positive, out, np.where(finite, -np.inf, np.nan))

    return ln_sigma


def _s_range_status(range_kev: Optional[Tuple[float, float]], lo_kev: float, hi_kev: float) -> str:
    if not range_kev:
        return S_RANGE_UNDECLARED
    low, high = range_kev
    if hi_kev < low:
        return S_RANGE_BELOW
    if lo_kev > high:
        return S_RANGE_ABOVE
    if lo_kev >= low and hi_kev <= high:
        return S_RANGE_WITHIN
    return S_RANGE_STRADDLES


@dataclass(frozen=True)
class ThermalSigmaV:
    """Maxwellian ⟨σv⟩ of one channel with its log value, status and S-factor flags."""

    status: str
    status_reason: str
    ln_sigmav_m3_s: Optional[float] = None
    mean_relative_speed_m_s: Optional[float] = None
    gamow_energy_kev: Optional[float] = None
    gamow_peak_kev: Optional[float] = None
    integrand_peak_kev: Optional[float] = None
    integrand_window_kev: Optional[Tuple[float, float]] = None
    ln_penetration_at_peak: Optional[float] = None
    ln_sigma_at_peak_m2: Optional[float] = None
    s_factor_at_peak_kev_b: Optional[float] = None
    s_factor_form: Optional[str] = None
    s_factor_energy_range_kev: Optional[Tuple[float, float]] = None
    s_factor_range_status: str = S_RANGE_UNDECLARED
    quadrature: Optional[Dict[str, Any]] = None

    @property
    def log10_sigmav_m3_s(self) -> Optional[float]:
        if self.ln_sigmav_m3_s is None or not math.isfinite(self.ln_sigmav_m3_s):
            return None
        return self.ln_sigmav_m3_s / math.log(10.0)

    @property
    def s_factor_extrapolated(self) -> Optional[bool]:
        if self.s_factor_range_status == S_RANGE_UNDECLARED:
            return None
        return self.s_factor_range_status != S_RANGE_WITHIN

    def as_provenance(self) -> Dict[str, Any]:
        ln10 = math.log(10.0)
        ln_sv = self.ln_sigmav_m3_s
        return {
            "sigmav_status": self.status,
            "sigmav_status_reason": self.status_reason,
            "sigmav_m3_s": float(math.exp(ln_sv)) if self.status == VALUE_FINITE else 0.0,
            "log10_sigmav_m3_s": self.log10_sigmav_m3_s,
            "mean_relative_speed_m_s": self.mean_relative_speed_m_s,
            "gamow_energy_keV": self.gamow_energy_kev,
            "gamow_peak_keV": self.gamow_peak_kev,
            "integrand_peak_keV": self.integrand_peak_kev,
            "integrand_window_keV": list(self.integrand_window_kev) if self.integrand_window_kev else None,
            "log10_penetration_at_peak": (
                None if self.ln_penetration_at_peak is None else self.ln_penetration_at_peak / ln10
            ),
            "log10_cross_section_at_peak_m2": (
                None if self.ln_sigma_at_peak_m2 is None else self.ln_sigma_at_peak_m2 / ln10
            ),
            "s_factor_at_peak_keV_b": self.s_factor_at_peak_kev_b,
            "s_factor_form": self.s_factor_form,
            "s_factor_energy_range_keV": (
                list(self.s_factor_energy_range_kev) if self.s_factor_energy_range_kev else None
            ),
            "s_factor_range_status": self.s_factor_range_status,
            "s_factor_extrapolated": self.s_factor_extrapolated,
            "kev_barn_to_j_m2": KEV_BARN_TO_J_M2,
            "quadrature": dict(self.quadrature) if self.quadrature else None,
        }


def maxwellian_sigmav(
    spec: ReactionSpec, temperature_k: float, *, screening_shift_ev: float = 0.0
) -> ThermalSigmaV:
    """Maxwellian ⟨σv⟩ (m³/s) of ``spec`` at ``temperature_k`` with σ(E + U_e), U_e = ``screening_shift_ev``."""
    if not spec.has_kinematics:
        return ThermalSigmaV(VALUE_MISSING, f"{spec.reaction_id}: no projectile/target kinematics")
    params = get_sfactor_parameters(spec.branch) if spec.branch else None
    if params is None:
        return ThermalSigmaV(VALUE_UNSUPPORTED, f"{spec.reaction_id}: no tabulated S-factor")
    temperature = float(temperature_k)
    shift_ev = float(screening_shift_ev)
    if not math.isfinite(temperature) or temperature <= 0.0:
        return ThermalSigmaV(VALUE_INVALID, f"temperature must be finite and > 0 K, got {temperature!r}")
    if not math.isfinite(shift_ev) or shift_ev < 0.0:
        return ThermalSigmaV(VALUE_INVALID, f"screening shift must be finite and >= 0 eV, got {shift_ev!r}")

    kt_j = const.k * temperature
    shift_j = shift_ev * const.e
    e_g = gamow_energy_j(spec)
    e0 = gamow_peak_j(e_g, kt_j)
    integral = log_maxwellian_integral(
        _ln_sigma_gamow(params, e_g, kt_j, shift_j), x_peak_hint=e0 / kt_j
    )
    is_constant = not params.get("S_1") and not params.get("S_2")
    common = {
        "gamow_energy_kev": e_g / _J_PER_KEV,
        "gamow_peak_kev": e0 / _J_PER_KEV,
        "s_factor_form": S_FORM_CONSTANT if is_constant else S_FORM_POLYNOMIAL,
        "s_factor_energy_range_kev": spec.s_factor_energy_range_kev,
    }
    if integral.fault:
        return ThermalSigmaV(VALUE_INVALID, integral.fault, **common)
    if not math.isfinite(integral.ln_value):
        return ThermalSigmaV(VALUE_EXACT_ZERO, "S(E) <= 0 over the integration range", **common)

    v_bar = math.sqrt(8.0 * kt_j / (math.pi * spec.reduced_mass_kg))
    ln_sigmav = math.log(v_bar) + integral.ln_value
    e_peak_eff = integral.x_peak * kt_j + shift_j
    window_lo, window_hi = (x * kt_j for x in integral.x_window)
    s_peak = float(_s_factor_kev_b(params, e_peak_eff / _J_PER_KEV))
    ln_penetration = -math.sqrt(e_g / e_peak_eff)
    sigmav = math.exp(ln_sigmav) if ln_sigmav > math.log(sys.float_info.min) else 0.0
    return ThermalSigmaV(
        status=VALUE_FINITE if sigmav >= sys.float_info.min else VALUE_UNDERFLOW,
        status_reason="Maxwellian average of the Gamow-form S-factor cross section",
        ln_sigmav_m3_s=ln_sigmav,
        mean_relative_speed_m_s=v_bar,
        integrand_peak_kev=integral.x_peak * kt_j / _J_PER_KEV,
        integrand_window_kev=(window_lo / _J_PER_KEV, window_hi / _J_PER_KEV),
        ln_penetration_at_peak=ln_penetration,
        ln_sigma_at_peak_m2=math.log(s_peak * KEV_BARN_TO_J_M2) - math.log(e_peak_eff) + ln_penetration,
        s_factor_at_peak_kev_b=s_peak,
        s_factor_range_status=_s_range_status(
            spec.s_factor_energy_range_kev,
            (window_lo + shift_j) / _J_PER_KEV,
            (window_hi + shift_j) / _J_PER_KEV,
        ),
        quadrature={
            "rule": "trapezoid_in_ln_x_logsumexp",
            "n_nodes": integral.n_nodes,
            "log10_step_halving_delta": integral.ln_step_halving_delta / math.log(10.0),
            "window_at_grid_edge": integral.at_grid_edge,
        },
        **common,
    )


@dataclass(frozen=True)
class ThermalRateTerms:
    """R = n1 n2/(1+δ12) · ⟨σv⟩ · f with its log10 and value status."""

    rate_per_m3_s: float
    log10_rate_per_m3_s: Optional[float]
    rate_value_status: str
    enhancement: float
    screening_shift_ev: float
    pair_density_m3: Optional[float]
    sigmav: ThermalSigmaV

    def as_provenance(self) -> Dict[str, Any]:
        return {
            "energy_distribution": ENERGY_MAXWELLIAN,
            "pair_density_m3": self.pair_density_m3,
            **self.sigmav.as_provenance(),
            "log10_rate_per_m3_s": self.log10_rate_per_m3_s,
            "rate_value_status": self.rate_value_status,
        }


def _terms(identity, f_enh, shift_ev, sigmav, status, log10_rate=None, rate=0.0) -> ThermalRateTerms:
    return ThermalRateTerms(rate, log10_rate, status, f_enh, shift_ev, identity.pair_density_m3, sigmav)


def thermal_rate_terms(
    identity: ReactionIdentity,
    temperature_k: float,
    *,
    enhancement: float,
    screening_shift_ev: float = 0.0,
) -> ThermalRateTerms:
    """Volumetric two-body rate with a Maxwellian ⟨σv⟩ and the multiplier f.

    ``enhancement`` is always a multiplier f ≥ 0 (capped at
    ``MAX_ENHANCEMENT_FACTOR``); a value below 1 suppresses the rate. It is
    never read as a probability.
    """
    f_raw = float(enhancement)
    shift_ev = float(screening_shift_ev)
    f_enh = min(f_raw, MAX_ENHANCEMENT_FACTOR) if math.isfinite(f_raw) else f_raw
    sigmav = maxwellian_sigmav(identity.spec, temperature_k, screening_shift_ev=shift_ev)
    if not identity.is_rate_computable:
        return _terms(identity, f_enh, shift_ev, sigmav, value_status_for_rate_status(identity.rate_status))
    if not math.isfinite(f_raw) or f_raw < 0.0:
        return _terms(identity, f_enh, shift_ev, sigmav, VALUE_INVALID)
    if sigmav.status not in (VALUE_FINITE, VALUE_UNDERFLOW):
        return _terms(identity, f_enh, shift_ev, sigmav, sigmav.status)
    pair_density = float(identity.pair_density_m3)
    if f_enh == 0.0 or pair_density == 0.0:
        return _terms(identity, f_enh, shift_ev, sigmav, VALUE_EXACT_ZERO)
    ln_rate = math.log(pair_density) + sigmav.ln_sigmav_m3_s + math.log(f_enh)
    rate = math.exp(ln_rate) if ln_rate > math.log(sys.float_info.min) else 0.0
    status = VALUE_FINITE if rate >= sys.float_info.min else VALUE_UNDERFLOW
    return _terms(identity, f_enh, shift_ev, sigmav, status, ln_rate / math.log(10.0), rate)


__all__ = [
    "ENERGY_MAXWELLIAN",
    "ENERGY_SINGLE_KT_PROXY",
    "KEV_BARN_TO_J_M2",
    "VALUE_STATUSES",
    "LogMaxwellianIntegral",
    "ThermalRateTerms",
    "ThermalSigmaV",
    "gamow_energy_j",
    "gamow_peak_j",
    "log_maxwellian_integral",
    "maxwellian_sigmav",
    "thermal_rate_terms",
    "value_status_for_rate_status",
]
