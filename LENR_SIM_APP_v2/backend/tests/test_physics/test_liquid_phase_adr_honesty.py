"""Phase B ADR honesty twin — liquid-phase Pd/Ni governance (no rate laws).

Locks decisions in ``docs/v0.4.1-beta/ADR_LIQUID_PHASE_PD_NI.md`` and
``app.physics_engine.liquid_phase_governance``.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR
from app.physics_engine import liquid_phase_governance as lpg
from app.physics_engine.theory_pipeline import get_default_pipeline


# tests/test_physics → parents[3] = LENR_SIM_APP_v2; parents[4] = repo root
REPO_ROOT = Path(__file__).resolve().parents[4]
ADR_PATH = (
    REPO_ROOT
    / "LENR_SIM_APP_v2"
    / "docs"
    / "v0.4.1-beta"
    / "ADR_LIQUID_PHASE_PD_NI.md"
)


def test_adr_document_exists_and_encodes_core_decisions():
    assert ADR_PATH.is_file(), f"missing ADR at {ADR_PATH}"
    text = ADR_PATH.read_text(encoding="utf-8")
    assert "liquid_phase_pd" in text
    assert "liquid_phase_ni" in text
    assert "never blended" in text.lower() or "never blended" in text
    assert "P_joule" in text and "P_resistive" in text and "P_photonic" in text
    assert "speculative_exploratory" in text
    assert "MAX_ENHANCEMENT_FACTOR" in text
    assert "lenr_proved" in text
    assert "EQ-OPEN" in text
    assert "GAP" in text
    assert "do not invent" in text.lower() or "Do not invent" in text or "do **not** invent" in text.lower()


def test_two_reserved_theory_ids_never_blended():
    assert lpg.LIQUID_PHASE_THEORY_IDS == ("liquid_phase_pd", "liquid_phase_ni")
    assert lpg.is_forbidden_theory_id("liquid_phase_pd_ni")
    assert lpg.is_forbidden_theory_id("liquid_phase")
    assert lpg.is_forbidden_theory_id("pd_ni_liquid")
    assert not lpg.is_forbidden_theory_id("liquid_phase_pd")
    assert not lpg.is_forbidden_theory_id("liquid_phase_ni")


def test_theory_pipeline_registers_pd_and_ni_never_blended():
    """Pd + Ni Prefer-merges register both hosts; blended ids stay out."""
    import app.physics_engine.theory_pipeline as tp

    tp._default_pipeline = None
    pipeline = get_default_pipeline()
    registered = set(pipeline.registered_ids)
    assert "liquid_phase_pd" in registered
    assert "liquid_phase_ni" in registered
    for bad_id in lpg.FORBIDDEN_BLENDED_THEORY_IDS:
        assert bad_id not in registered
    assert lpg.LIQUID_PHASE_REGISTERED_IDS == ("liquid_phase_pd", "liquid_phase_ni")


def test_three_heating_source_terms_locked():
    assert lpg.HEATING_SOURCE_TERMS == ("P_joule", "P_resistive", "P_photonic")
    by_class = {m["reactor_class"]: m["source_term"] for m in lpg.HEATING_MODES}
    assert by_class["electrolytic"] == "P_joule"
    assert by_class["gaseous"] == "P_resistive"
    assert by_class["laser"] == "P_photonic"


def test_host_anchors_are_exclusive_and_cite_backed():
    pd = lpg.HOST_ANCHORS["pd"]
    ni = lpg.HOST_ANCHORS["ni"]
    assert pd["theory_id"] == "liquid_phase_pd"
    assert ni["theory_id"] == "liquid_phase_ni"
    assert pd["melting_point_k"] == 1828.0
    assert ni["melting_point_k"] == 1728.0
    assert pd["work_function_eV"] == pytest.approx(5.12)
    assert ni["work_function_eV"] == pytest.approx(5.15)
    # Richardson A must stay host-keyed (Ni ≫ Pd); never share one A.
    assert pd["richardson_A_A_cm2_K2"] == pytest.approx(60.0)
    assert ni["richardson_A_A_cm2_K2"] == pytest.approx(1.38e3)
    assert pd["richardson_A_A_cm2_K2"] != ni["richardson_A_A_cm2_K2"]


def test_gap_refuse_liquid_wf_and_liquid_z_star():
    for key in (
        "liquid_surface_work_function_pd",
        "liquid_surface_work_function_ni",
        "z_star_h_liquid_pd",
        "z_star_d_liquid_ni",
        "literature_reported_sigma_q_from_melt_helpers",
    ):
        envelope = lpg.refuse_gap(key)
        assert envelope["status"] == "REFUSE"
        assert envelope["gap"] is True
        assert envelope["value"] is None
        assert envelope["lenr_proved"] is False
        assert envelope["claim_tier"] == "speculative_exploratory"


def test_max_enhancement_cap_and_claim_tier():
    assert MAX_ENHANCEMENT_FACTOR == 1e5
    assert lpg.cap_enhancement(1e12) == MAX_ENHANCEMENT_FACTOR
    assert lpg.cap_enhancement(0.5) == 1.0
    assert lpg.CLAIM_TIER == "speculative_exploratory"
    assert lpg.LENR_PROVED is False
    assert lpg.LIQUID_PHASE_STATUS == "PHASE_B_ADR"


def test_honesty_provenance_never_closes_eq_open():
    prov = lpg.honesty_provenance()
    assert prov["lenr_proved"] is False
    assert prov["eq_open_closed"] is False
    assert prov["theory_modules_registered"] == ["liquid_phase_pd", "liquid_phase_ni"]
    assert prov["theory_modules_pending"] == []
    assert prov["no_fabricated_sigma_q"] is True
    assert prov["claim_tier"] == "speculative_exploratory"
    assert prov["max_enhancement_factor"] == MAX_ENHANCEMENT_FACTOR
    assert prov["heating_source_terms"] == list(lpg.HEATING_SOURCE_TERMS)
