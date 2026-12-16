"""TSC trapped-state formation rate × per-cluster yield (Review 03 p1-tsc-formation-yield-split).

Takahashi R-4 (2014): macroscopic rate = cluster formation rate × microscopic
yield per TSC, and "No formulas of D(H)-cluster formation rate have been given
until now." This module makes that split explicit:

    R = Q_tsc · η

``Q_tsc`` is an unconstrained model assumption (m⁻³ s⁻¹). There is no default:
the ``q_tsc_times_eta`` formation model is ``not_computable`` until a value is
supplied. The legacy volumetric formula
``R = n_sites · P_occ · (Γ_tun · f_nuc / τ) · C_lin`` stays as a *named* legacy
mode and reports its implied ``Q_tsc = n_sites · P_occ / τ`` in provenance.

Author speculation ≈ 6×10¹⁹ TSC s⁻¹ mol⁻¹ Ni (2rev deck p.9) is documented
here only. It is never a default, never a silent preset, and never feeds
scoring, EQ-OPEN discharge, claim tiers or ``lenr_proved``.
"""
from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Tuple

RATE_NOT_COMPUTABLE = "not_computable"

FORMATION_LEGACY = "legacy_n_sites_p_occ_inv_tau"
FORMATION_Q_TSC_ETA = "q_tsc_times_eta"
FORMATION_MODELS = (FORMATION_LEGACY, FORMATION_Q_TSC_ETA)

YIELD_LEGACY_WKB = "legacy_wkb_rectangle"
YIELD_UNIT_PAPER = "unit_yield_paper_estimate"
YIELD_MODELS = (YIELD_LEGACY_WKB, YIELD_UNIT_PAPER)

# Pre-P0-03 default (Pd, x=0.9, P_occ=1, τ=1e-20 s) was ≈6.65e46 m⁻³ s⁻¹.
# After Review 03 P0-03 host-site densities the same defaults imply ≈3.06e48.
LEGACY_IMPLIED_Q_TSC_PRE_P0_03_M3_S = 6.65e46

#: Author speculation from the 2rev deck p.9 ("one TSC per particle per sec",
#: speculated from gas-loading with 2 nm Ni particles). Documentation only.
AUTHOR_SPECULATION_Q_TSC_PER_MOL_NI_S = 6e19
AUTHOR_SPECULATION_SCENARIO_ID = "takahashi_author_speculation_q_tsc_6e19_per_mol_ni_v1"
AUTHOR_SPECULATION_SOURCE = (
    "Takahashi 4H/TSC End State Effective Life Simulation 2rev deck p.9 "
    "(author speculation; not a measurement)"
)


def author_speculation_documentation() -> Dict[str, Any]:
    """Provenance block for the author's speculated formation rate (never a default)."""
    return {
        "scenario_id": AUTHOR_SPECULATION_SCENARIO_ID,
        "q_tsc_per_mol_Ni_s": AUTHOR_SPECULATION_Q_TSC_PER_MOL_NI_S,
        "units": "TSC_per_s_per_mol_Ni",
        "source": AUTHOR_SPECULATION_SOURCE,
        "label": "author_speculation",
        "is_default": False,
        "is_preset": False,
        "is_measurement": False,
        "feeds_scoring": False,
        "feeds_eq_open": False,
        "feeds_claim_tiers": False,
        "feeds_lenr_proved": False,
        "notes": (
            "Documented only. Using this figure as evidence for the same heat "
            "it was inferred from would be circular. Convert to volumetric "
            "Q_tsc only with an explicit moles and volume supplied by the caller."
        ),
    }


def normalize_formation_model(value: Optional[str]) -> str:
    key = str(value or FORMATION_LEGACY).strip().lower()
    if key not in FORMATION_MODELS:
        raise ValueError(
            f"unknown formation_model {value!r}; expected one of {FORMATION_MODELS}"
        )
    return key


def normalize_yield_model(value: Optional[str]) -> str:
    key = str(value or YIELD_LEGACY_WKB).strip().lower()
    if key not in YIELD_MODELS:
        raise ValueError(
            f"unknown yield_model {value!r}; expected one of {YIELD_MODELS}"
        )
    return key


def implied_legacy_q_tsc_m3_s(
    n_sites_m3: float, p_occ: float, cluster_lifetime_s: float
) -> float:
    """Implied formation-rate density hidden by the legacy formula: n_sites·P_occ/τ."""
    lifetime = max(float(cluster_lifetime_s), 1e-30)
    return float(n_sites_m3) * float(p_occ) / lifetime


def per_cluster_yield(
    yield_model: str,
    *,
    gamma_tun: float,
    f_nuc: float,
    c_lin: float = 1.0,
) -> Tuple[float, Dict[str, Any]]:
    """Dimensionless per-cluster yield η from a named model."""
    model = normalize_yield_model(yield_model)
    gamma = float(gamma_tun)
    f = max(0.0, min(float(f_nuc), 1.0))
    collective = float(c_lin)
    if model == YIELD_UNIT_PAPER:
        eta = 1.0
        basis = (
            "Paper model estimate: ACS 2008/2009 report ~100% 4D fusion yield "
            "per TSC during the ~2e-20 s final stage (η ≈ 1). Not a measurement."
        )
    else:
        # Legacy rectangle bookkeeping: η = Γ_tun · f_nuc · C_lin so that
        # R = (n_sites·P_occ/τ) · η recovers the legacy volumetric rate.
        eta = gamma * f * collective
        basis = (
            "Simulator legacy WKB-rectangle yield bookkeeping "
            "η = Γ_tun · f_nuc · C_lin (RR-006). Not Takahashi's EQPET η."
        )
    return float(eta), {
        "yield_model": model,
        "eta": float(eta),
        "eta_basis": basis,
        "gamma_tun": gamma,
        "f_nuc": f,
        "C_lin": collective,
        "paper_model_estimate": model == YIELD_UNIT_PAPER,
        "not_a_measurement": True,
    }


def require_per_cluster_yield(eta: Optional[float]) -> float:
    if eta is None:
        raise ValueError("per_cluster_yield (η) is required; there is no default")
    value = float(eta)
    if not (value > 0.0) or value != value:  # noqa: PLR0124 — NaN check
        raise ValueError("per_cluster_yield must be finite and > 0")
    return value


def rate_from_formation_yield(
    q_tsc_m3_s: float, eta: float
) -> float:
    """Volumetric rate density R = Q_tsc · η (m⁻³ s⁻¹)."""
    return float(q_tsc_m3_s) * float(eta)


def assemble_trapped_state_decomposition(
    *,
    formation_model: str,
    yield_model: str,
    n_sites_m3: float,
    p_occ: float,
    cluster_lifetime_s: float,
    gamma_tun: float,
    f_nuc: float,
    c_lin: float,
    q_tsc_m3_s: Optional[float] = None,
) -> Dict[str, Any]:
    """Return rate, status and provenance fields for the formation × yield split."""
    formation = normalize_formation_model(formation_model)
    eta, eta_meta = per_cluster_yield(
        yield_model, gamma_tun=gamma_tun, f_nuc=f_nuc, c_lin=c_lin
    )
    implied_q = implied_legacy_q_tsc_m3_s(n_sites_m3, p_occ, cluster_lifetime_s)
    speculation = author_speculation_documentation()
    common: Dict[str, Any] = {
        "formation_model": formation,
        "q_tsc_units": "m^-3 s^-1",
        "q_tsc_kind": "unconstrained_model_assumption",
        "q_tsc_formula_in_papers": False,
        "implied_legacy_q_tsc_m3_s": implied_q,
        "implied_legacy_q_tsc_pre_p0_03_m3_s": LEGACY_IMPLIED_Q_TSC_PRE_P0_03_M3_S,
        "legacy_decomposition": "R = (n_sites · P_occ / τ) · (Γ_tun · f_nuc · C_lin)",
        "paper_decomposition": "R = Q_tsc · η",
        "author_speculation_q_tsc": speculation,
        **eta_meta,
    }

    if formation == FORMATION_LEGACY:
        rate = rate_from_formation_yield(implied_q, eta)
        return {
            "rate_per_m3_s": rate,
            "rate_status": "computed",
            "q_tsc_m3_s": implied_q,
            "q_tsc_source": "implied_by_legacy_n_sites_p_occ_inv_tau",
            "q_tsc_supplied": False,
            **common,
        }

    if q_tsc_m3_s is None:
        return {
            "rate_per_m3_s": 0.0,
            "rate_status": RATE_NOT_COMPUTABLE,
            "q_tsc_m3_s": None,
            "q_tsc_source": "missing",
            "q_tsc_supplied": False,
            "not_computable_reason": (
                "Q_tsc is an unconstrained model assumption (Takahashi 2014: no "
                "formation-rate formula). Supply q_tsc_m3_s to compute R = Q_tsc · η."
            ),
            **common,
        }

    q_tsc = float(q_tsc_m3_s)
    if not (q_tsc >= 0.0) or q_tsc != q_tsc:  # noqa: PLR0124
        raise ValueError("q_tsc_m3_s must be finite and ≥ 0")
    rate = rate_from_formation_yield(q_tsc, eta)
    return {
        "rate_per_m3_s": rate,
        "rate_status": "computed",
        "q_tsc_m3_s": q_tsc,
        "q_tsc_source": "caller_supplied",
        "q_tsc_supplied": True,
        **common,
    }


def formation_provenance_scalars(decomposition: Mapping[str, Any]) -> Dict[str, float]:
    """Flatten decomposition fields that must live in float-valued provenance maps."""
    out: Dict[str, float] = {
        "implied_legacy_q_tsc_m3_s": float(decomposition["implied_legacy_q_tsc_m3_s"]),
        "implied_legacy_q_tsc_pre_p0_03_m3_s": float(
            decomposition.get(
                "implied_legacy_q_tsc_pre_p0_03_m3_s",
                LEGACY_IMPLIED_Q_TSC_PRE_P0_03_M3_S,
            )
        ),
        "eta": float(decomposition["eta"]),
        "formation_is_legacy": 1.0 if decomposition["formation_model"] == FORMATION_LEGACY else 0.0,
        "formation_is_q_tsc_times_eta": (
            1.0 if decomposition["formation_model"] == FORMATION_Q_TSC_ETA else 0.0
        ),
        "q_tsc_supplied": 1.0 if decomposition.get("q_tsc_supplied") else 0.0,
        "yield_is_unit_paper_estimate": (
            1.0 if decomposition["yield_model"] == YIELD_UNIT_PAPER else 0.0
        ),
        "author_speculation_q_tsc_per_mol_Ni_s": float(
            AUTHOR_SPECULATION_Q_TSC_PER_MOL_NI_S
        ),
        "author_speculation_is_default": 0.0,
        "author_speculation_is_preset": 0.0,
    }
    q_tsc = decomposition.get("q_tsc_m3_s")
    if q_tsc is not None:
        out["q_tsc_m3_s"] = float(q_tsc)
    return out


__all__ = [
    "AUTHOR_SPECULATION_Q_TSC_PER_MOL_NI_S",
    "AUTHOR_SPECULATION_SCENARIO_ID",
    "AUTHOR_SPECULATION_SOURCE",
    "FORMATION_LEGACY",
    "FORMATION_MODELS",
    "FORMATION_Q_TSC_ETA",
    "LEGACY_IMPLIED_Q_TSC_PRE_P0_03_M3_S",
    "RATE_NOT_COMPUTABLE",
    "YIELD_LEGACY_WKB",
    "YIELD_MODELS",
    "YIELD_UNIT_PAPER",
    "assemble_trapped_state_decomposition",
    "author_speculation_documentation",
    "formation_provenance_scalars",
    "implied_legacy_q_tsc_m3_s",
    "normalize_formation_model",
    "normalize_yield_model",
    "per_cluster_yield",
    "rate_from_formation_yield",
    "require_per_cluster_yield",
]
