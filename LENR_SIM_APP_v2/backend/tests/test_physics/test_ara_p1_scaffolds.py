"""ARA P1 rebuild scaffolds — provenance markers (Widom + Hagelstein fidelity_partial)."""

from __future__ import annotations

from app.physics_engine.theories.hagelstein_phonon import HagelsteinPhononTheory
from app.physics_engine.theories.matsumoto_enc import MatsumotoENCTheory
from app.physics_engine.theories.nae_model import NAEModelTheory
from app.physics_engine.theories.shoulders_evo import ShouldersEVOTheory
from app.physics_engine.theories.takahashi_tsc import TakahashiTSCTheory
from app.physics_engine.theories.widom_larsen import WidomLarsenTheory

_STANDARD = {
    "temperature": 300.0,
    "loading_ratio": 0.9,
    "pressure": 1e5,
    "electron_density": 1e28,
}


def _assert_p1_started(theory_id: str, provenance: dict) -> None:
    assert provenance.get("p1_rebuild_status") == "started_scaffold", theory_id
    targets = provenance.get("p1_rebuild_targets")
    assert isinstance(targets, list) and targets, theory_id


def test_widom_p1_fidelity_partial_marker() -> None:
    """Widom advanced beyond scaffold: entrance fidelity + free-param isolation."""
    result = WidomLarsenTheory().calculate(_STANDARD, {})
    provenance = result.provenance or {}
    assert provenance.get("p1_rebuild_status") == "fidelity_partial"
    assert result.theory_model_version == "widom_larsen_p1_v1"
    done = provenance.get("p1_rebuild_targets_done") or []
    assert "beta_0_threshold_constant" in done
    assert "free_param_isolation_rate_to_enhancement" in done
    remaining = provenance.get("p1_rebuild_targets_remaining") or []
    assert "full_standard_model_rate_rebuild_from_widomlarsen2007" in remaining


def test_hagelstein_p1_fidelity_partial_marker() -> None:
    """Hagelstein advanced beyond scaffold: energy accounting + free-param isolation."""
    result = HagelsteinPhononTheory().calculate(_STANDARD, {})
    provenance = result.provenance or {}
    assert result.is_applicable
    assert provenance.get("p1_rebuild_status") == "fidelity_partial"
    assert result.theory_model_version == "hagelstein_phonon_p1_v1"
    done = provenance.get("p1_rebuild_targets_done") or []
    assert "q_value_energy_accounting" in done
    assert "free_param_isolation_coupling_and_branching_bridge" in done
    remaining = provenance.get("p1_rebuild_targets_remaining") or []
    assert "cited_relativistic_matrix_element_from_hagelstein2025" in remaining
    assert "full_excitation_transfer_expansion" in remaining


def test_storms_nae_p1_scaffold_marker() -> None:
    result = NAEModelTheory().calculate(_STANDARD, {})
    assert result.is_applicable
    _assert_p1_started("nae_model", result.provenance or {})


def test_takahashi_p1_scaffold_marker() -> None:
    result = TakahashiTSCTheory().calculate(_STANDARD, {})
    assert result.is_applicable
    _assert_p1_started("takahashi_tsc", result.provenance or {})


def test_shoulders_p1_scaffold_marker() -> None:
    result = ShouldersEVOTheory().calculate(_STANDARD, {})
    assert result.is_applicable
    _assert_p1_started("shoulders_evo", result.provenance or {})


def test_matsumoto_p1_scaffold_marker() -> None:
    result = MatsumotoENCTheory().calculate(_STANDARD, {})
    assert result.is_applicable
    _assert_p1_started("matsumoto_enc", result.provenance or {})
