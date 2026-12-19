"""Per-channel Q and product inventories for the Review 03 consistency calculator.

Q is a property of the named channel. The hypothetical D + D → ⁴He energy
account uses 23.85 MeV. That value is never attached to the neutron branch
D(d,n)³He (Q = 3.269 MeV). The 4D/TSC channel is 47.6 MeV per event (two
alphas), an author hypothesis.

These Q values are nuclear / scenario bookkeeping. They do not show that any
LENR mechanism operates; ``lenr_proved`` stays false.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Mapping, Tuple

from scipy import constants as const

from app.physics_engine.mhd.nuclear_force_coupling import get_sfactor_parameters
from app.physics_engine.theories.takahashi_tsc import Q_VALUE_4D_MEV

CHANNEL_DD_HE4_ACCOUNT = "dd_he4_23p85_mev_account"
CHANNEL_DD_N_HE3 = "dd_n_he3"
CHANNEL_DD_P_T = "dd_p_t"
CHANNEL_DD_GAMMA_HE4 = "dd_gamma_he4"
CHANNEL_TSC_4D = "tsc_4d_2he4_47p6_mev"

#: Review 03 §4 hypothetical heat account, not a measured branching ratio.
DD_HE4_ACCOUNT_Q_MEV = 23.85

SECONDS_PER_DAY = 86_400.0

_NEUTRON_U = const.physical_constants["neutron mass in u"][0]
_HELION_U = const.physical_constants["helion mass in u"][0]
_PROTON_U = const.physical_constants["proton mass in u"][0]
_TRITON_U = const.physical_constants["triton mass in u"][0]
_ALPHA_U = const.physical_constants["alpha particle mass in u"][0]


def _two_body_shares(q_mev: float, m_a: float, m_b: float) -> Tuple[float, float]:
    """Non-relativistic two-body CM kinetic energies that sum to Q."""
    total = m_a + m_b
    return q_mev * m_b / total, q_mev * m_a / total


@dataclass(frozen=True)
class ConsistencyChannel:
    channel_id: str
    label: str
    q_mev: float
    q_basis: str
    products: Mapping[str, float]
    he4_per_event: float
    neutron_branch: bool
    recommended_sink: str
    claim_tier: str
    product_kinetic_mev: Mapping[str, float]

    @property
    def q_joules(self) -> float:
        return self.q_mev * 1e6 * const.e


def _channel(
    channel_id: str,
    label: str,
    q_mev: float,
    *,
    q_basis: str,
    products: Mapping[str, float],
    he4_per_event: float,
    neutron_branch: bool,
    recommended_sink: str,
    claim_tier: str,
    product_kinetic_mev: Mapping[str, float],
) -> ConsistencyChannel:
    return ConsistencyChannel(
        channel_id=channel_id,
        label=label,
        q_mev=float(q_mev),
        q_basis=q_basis,
        products=dict(products),
        he4_per_event=float(he4_per_event),
        neutron_branch=neutron_branch,
        recommended_sink=recommended_sink,
        claim_tier=claim_tier,
        product_kinetic_mev=dict(product_kinetic_mev),
    )


def _tabulated_q(reaction_id: str) -> float:
    params = get_sfactor_parameters(reaction_id) or {}
    q_mev = params.get("Q_value_MeV")
    if q_mev is None:
        raise ValueError(f"no tabulated Q for {reaction_id}")
    return float(q_mev)


_DD_N_Q = _tabulated_q("D(d,n)He3")
_DD_P_Q = _tabulated_q("D(d,p)T")
_N_KE, _HE3_KE = _two_body_shares(_DD_N_Q, _NEUTRON_U, _HELION_U)
_P_KE, _T_KE = _two_body_shares(_DD_P_Q, _PROTON_U, _TRITON_U)
_GAMMA_Q = _tabulated_q("D(d,gamma)He4")
# Photon takes essentially all of Q; ⁴He recoil is Q² / (2 m_α c²).
_ALPHA_RECOIL_MEV = (_GAMMA_Q**2) / (2.0 * _ALPHA_U * const.physical_constants["atomic mass constant energy equivalent in MeV"][0])

CONSISTENCY_CHANNELS: Dict[str, ConsistencyChannel] = {
    CHANNEL_DD_HE4_ACCOUNT: _channel(
        CHANNEL_DD_HE4_ACCOUNT,
        "Hypothetical D + D → ⁴He energy account",
        DD_HE4_ACCOUNT_Q_MEV,
        q_basis="review03_s4_hypothetical_dd_to_he4_energy_account",
        products={"He4": 1.0},
        he4_per_event=1.0,
        neutron_branch=False,
        recommended_sink="lattice_or_third_body",
        claim_tier="established_reference",
        product_kinetic_mev={"He4": DD_HE4_ACCOUNT_Q_MEV},
    ),
    CHANNEL_DD_N_HE3: _channel(
        CHANNEL_DD_N_HE3,
        "D(d,n)³He neutron branch",
        _DD_N_Q,
        q_basis="tabulated_dd_n_he3_q_nacre_caughlan_fowler",
        products={"n": 1.0, "He3": 1.0},
        he4_per_event=0.0,
        neutron_branch=True,
        recommended_sink="neutron_escape",
        claim_tier="established_reference",
        product_kinetic_mev={"n": _N_KE, "He3": _HE3_KE},
    ),
    CHANNEL_DD_P_T: _channel(
        CHANNEL_DD_P_T,
        "D(d,p)T proton branch",
        _DD_P_Q,
        q_basis="tabulated_dd_p_t_q_nacre_caughlan_fowler",
        products={"p": 1.0, "T": 1.0},
        he4_per_event=0.0,
        neutron_branch=False,
        recommended_sink="charged_particle_stopping",
        claim_tier="established_reference",
        product_kinetic_mev={"p": _P_KE, "T": _T_KE},
    ),
    CHANNEL_DD_GAMMA_HE4: _channel(
        CHANNEL_DD_GAMMA_HE4,
        "D(d,γ)⁴He radiative branch",
        _GAMMA_Q,
        q_basis="tabulated_dd_gamma_he4_q_23p847_mev",
        products={"gamma": 1.0, "He4": 1.0},
        he4_per_event=1.0,
        neutron_branch=False,
        recommended_sink="gamma_escape",
        claim_tier="established_reference",
        product_kinetic_mev={"gamma": _GAMMA_Q - _ALPHA_RECOIL_MEV, "He4": _ALPHA_RECOIL_MEV},
    ),
    CHANNEL_TSC_4D: _channel(
        CHANNEL_TSC_4D,
        "4D/TSC → 2 ⁴He (author hypothesis)",
        float(Q_VALUE_4D_MEV),
        q_basis="author_hypothesis_takahashi_4d_to_2he4",
        products={"He4": 2.0},
        he4_per_event=2.0,
        neutron_branch=False,
        recommended_sink="lattice_or_third_body",
        claim_tier="speculative_exploratory",
        product_kinetic_mev={"He4": float(Q_VALUE_4D_MEV) / 2.0},
    ),
}


def resolve_consistency_channel(channel_id: str) -> ConsistencyChannel:
    channel = CONSISTENCY_CHANNELS.get(str(channel_id))
    if channel is None:
        raise ValueError(
            f"unknown channel_id {channel_id!r}; expected one of {sorted(CONSISTENCY_CHANNELS)}"
        )
    if channel.neutron_branch and abs(channel.q_mev - DD_HE4_ACCOUNT_Q_MEV) < 1e-9:
        raise ValueError("neutron branch must not use the 23.85 MeV ⁴He energy-account Q")
    return channel


def list_consistency_channels() -> Tuple[Dict[str, object], ...]:
    return tuple(
        {
            "channel_id": ch.channel_id,
            "label": ch.label,
            "q_MeV": ch.q_mev,
            "q_J": ch.q_joules,
            "q_basis": ch.q_basis,
            "products": dict(ch.products),
            "he4_per_event": ch.he4_per_event,
            "neutron_branch": ch.neutron_branch,
            "recommended_sink": ch.recommended_sink,
            "claim_tier": ch.claim_tier,
            "product_kinetic_MeV": dict(ch.product_kinetic_mev),
        }
        for ch in CONSISTENCY_CHANNELS.values()
    )


__all__ = [
    "CHANNEL_DD_GAMMA_HE4",
    "CHANNEL_DD_HE4_ACCOUNT",
    "CHANNEL_DD_N_HE3",
    "CHANNEL_DD_P_T",
    "CHANNEL_TSC_4D",
    "CONSISTENCY_CHANNELS",
    "DD_HE4_ACCOUNT_Q_MEV",
    "SECONDS_PER_DAY",
    "ConsistencyChannel",
    "list_consistency_channels",
    "resolve_consistency_channel",
]
