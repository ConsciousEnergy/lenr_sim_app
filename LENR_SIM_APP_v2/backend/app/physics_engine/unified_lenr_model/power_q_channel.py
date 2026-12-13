"""Named Q channel for the speculative-mode power-density falsifier (Review 03 P0-04).

``trapped_state`` and ``three_body`` convert a volumetric event rate into W/m³
only to test it against ``MAX_PHYSICAL_POWER_DENSITY_W_M3``. The energy per
event is a scenario choice, so it is named in every result instead of being a
hidden constant:

- ``dd_he4_23p8_mev_proxy`` (default, legacy numerics): D + D → ⁴He with
  23.8 MeV deposited, the same scenario value as the two-body heat path.
- ``tsc_4d_2he4_47p6_mev``: 4D → ⁸Be* → 2 ⁴He + 47.6 MeV as stated by the
  Takahashi TSC papers (author hypothesis, not a measured branch).

A factor-of-two choice of Q moves the falsifier by a factor of two; neither
channel is evidence that the event occurs. ``lenr_proved`` stays false.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from scipy import constants as const

from app.physics_engine.theories.takahashi_tsc import Q_VALUE_4D_MEV

from .reaction_spec import DEPOSITION_DD_HE4_Q_MEV

POWER_Q_DD_HE4_PROXY = "dd_he4_23p8_mev_proxy"
POWER_Q_TSC_4D = "tsc_4d_2he4_47p6_mev"
DEFAULT_POWER_Q_CHANNEL = POWER_Q_DD_HE4_PROXY


@dataclass(frozen=True)
class PowerQChannel:
    channel_id: str
    q_mev: float
    basis: str

    @property
    def q_joules(self) -> float:
        return self.q_mev * 1e6 * const.e


POWER_Q_CHANNELS: Dict[str, PowerQChannel] = {
    POWER_Q_DD_HE4_PROXY: PowerQChannel(
        channel_id=POWER_Q_DD_HE4_PROXY,
        q_mev=DEPOSITION_DD_HE4_Q_MEV,
        basis="scenario_proxy_dd_to_he4_lattice_deposition",
    ),
    POWER_Q_TSC_4D: PowerQChannel(
        channel_id=POWER_Q_TSC_4D,
        q_mev=Q_VALUE_4D_MEV,
        basis="author_hypothesis_takahashi_4d_to_2he4",
    ),
}


def resolve_power_q_channel(channel_id: str) -> PowerQChannel:
    channel = POWER_Q_CHANNELS.get(str(channel_id))
    if channel is None:
        raise ValueError(
            f"unknown power_q_channel {channel_id!r}; expected one of {sorted(POWER_Q_CHANNELS)}"
        )
    return channel


def power_falsifier_provenance(
    rate_per_m3_s: float, channel: PowerQChannel, ceiling_w_m3: float
) -> Dict[str, object]:
    """Power density for ``channel`` and the ``unphysical`` flag against ``ceiling_w_m3``."""
    power_density = float(rate_per_m3_s) * channel.q_joules
    return {
        "power_density_W_m3": power_density,
        "unphysical": 1.0 if power_density > ceiling_w_m3 else 0.0,
        "power_q_channel": channel.channel_id,
        "power_q_MeV": float(channel.q_mev),
        "power_q_basis": channel.basis,
    }


__all__ = [
    "DEFAULT_POWER_Q_CHANNEL",
    "POWER_Q_CHANNELS",
    "POWER_Q_DD_HE4_PROXY",
    "POWER_Q_TSC_4D",
    "PowerQChannel",
    "power_falsifier_provenance",
    "resolve_power_q_channel",
]
