"""
Comprehensive Tests for All 19 Theory Modules + Scoring/Validation

Tests cover:
- Module import and instantiation
- Protocol compliance (TheoryModule interface)
- Calculation under standard conditions
- Boundary conditions and edge cases
- Pipeline integration (all 19 theories)
- Scoring engine
- Validation framework
- Theory relationships graph
"""

import math
import pytest
from app.physics_engine.theory_protocol import TheoryContribution, TheoryMetadata


# =====================================================
# Standard test conditions
# =====================================================

STANDARD_CONDITIONS = {
    "temperature": 300.0,
    "loading_ratio": 0.9,
    "pressure": 101325.0,
    "electron_density": 6.8e28,
}

HIGH_LOADING_CONDITIONS = {
    "temperature": 350.0,
    "loading_ratio": 0.95,
    "pressure": 200000.0,
    "electron_density": 7.0e28,
}


# =====================================================
# Helper: verify TheoryModule protocol compliance
# =====================================================

def assert_theory_protocol(theory):
    """Verify a theory instance satisfies the TheoryModule protocol."""
    assert hasattr(theory, "theory_id")
    assert hasattr(theory, "theory_name")
    assert hasattr(theory, "description")
    assert hasattr(theory, "configurable_parameters")
    assert callable(getattr(theory, "is_applicable", None))
    assert callable(getattr(theory, "calculate", None))
    assert callable(getattr(theory, "get_metadata", None))

    assert isinstance(theory.theory_id, str) and len(theory.theory_id) > 0
    assert isinstance(theory.theory_name, str) and len(theory.theory_name) > 0
    assert isinstance(theory.description, str) and len(theory.description) > 0
    assert isinstance(theory.configurable_parameters, dict)


def assert_valid_contribution(contrib):
    """Verify a TheoryContribution has valid fields."""
    assert isinstance(contrib, TheoryContribution)
    assert isinstance(contrib.theory_id, str)
    assert isinstance(contrib.enhancement_factor, (int, float))
    assert contrib.enhancement_factor >= 0
    assert isinstance(contrib.confidence, (int, float))
    assert 0.0 <= contrib.confidence <= 1.0
    assert isinstance(contrib.observables, dict)
    # Check no NaN/Inf in numeric observables
    for k, v in contrib.observables.items():
        if isinstance(v, float):
            assert not math.isnan(v), f"NaN in observable {k}"
            assert not math.isinf(v), f"Inf in observable {k}"


# =====================================================
# Phase 1A: Core new theories
# =====================================================

class TestTakahashiTSC:
    def setup_method(self):
        from app.physics_engine.theories.takahashi_tsc import TakahashiTSCTheory
        self.theory = TakahashiTSCTheory()

    def test_protocol_compliance(self):
        assert_theory_protocol(self.theory)

    def test_theory_id(self):
        assert self.theory.theory_id == "takahashi_tsc"

    def test_standard_calculation(self):
        result = self.theory.calculate(STANDARD_CONDITIONS)
        assert_valid_contribution(result)
        assert result.is_applicable

    def test_low_loading_not_applicable(self):
        low = {**STANDARD_CONDITIONS, "loading_ratio": 0.5}
        result = self.theory.calculate(low)
        assert not result.is_applicable

    def test_enhancement_increases_with_loading(self):
        r1 = self.theory.calculate({**STANDARD_CONDITIONS, "loading_ratio": 0.85})
        r2 = self.theory.calculate({**STANDARD_CONDITIONS, "loading_ratio": 0.95})
        assert r2.enhancement_factor >= r1.enhancement_factor

    def test_predicts_he4(self):
        r = self.theory.calculate(STANDARD_CONDITIONS)
        assert r.observables.get("product_He4", 0) > 0
        assert r.observables.get("product_neutrons", 0) == 0

    def test_metadata(self):
        m = self.theory.get_metadata()
        assert isinstance(m, TheoryMetadata)
        assert m.category == "mechanism"
        refs = " ".join(m.references)
        assert "takahashi2026brief" in refs
        assert "4HTSC WS" in refs

    def test_2026_brief_view_is_cite_only(self):
        result = self.theory.calculate(STANDARD_CONDITIONS)
        refs = " ".join(result.references)
        assert "takahashi2026brief" in refs
        assert result.observables.get("Q_value_MeV") == 47.6
        assert result.observables.get("product_neutrons") == 0.0

    @pytest.mark.parametrize("temperature", [300.0, 380.0, 2056.0])
    def test_gamow_exponents_stay_unclamped(self, temperature):
        r = self.theory.calculate({**STANDARD_CONDITIONS, "temperature": temperature})
        obs = r.observables
        assert obs["gamow_exponent_tsc_clamped"] == 0.0
        assert obs["gamow_exponent_2body_clamped"] == 0.0
        assert 3000.0 < obs["gamow_exponent_tsc_unclamped"] < 16000.0
        assert obs["gamow_exponent_2body_unclamped"] == pytest.approx(
            2.0 * obs["gamow_exponent_tsc_unclamped"]
        )
        assert math.isfinite(obs["log10_P_tunnel_tsc"])
        assert obs["P_tunnel_tsc"] == 0.0
        assert obs["P_tunnel_tsc_status"] == "underflow"
        assert r.provenance["gamow_exponent_clamped"] is False

    def test_unclamped_probability_is_finite_when_exponent_is_small(self):
        r = self.theory.calculate({**STANDARD_CONDITIONS, "temperature": 1e9})
        assert r.observables["gamow_exponent_tsc_clamped"] == 0.0
        assert r.observables["gamow_exponent_tsc_unclamped"] < 200.0
        assert r.observables["P_tunnel_tsc"] > 0.0

    def test_honesty_labels_and_citations(self):
        r = self.theory.calculate(STANDARD_CONDITIONS)
        labels = r.author_equations_vs_simulator_approximations
        assert labels["barrier_rule_E_G_over_4_coherence"].startswith("simulator_surrogate")
        assert labels["products_He4_47_6_MeV_no_n_no_gamma"].startswith("author_hypothesis")
        assert r.provenance["sites_per_cell_assumed"] == 4
        assert r.provenance["reference_volume_m3"] == 1e-6
        assert r.provenance["model_maturity_weight"] == 0.85
        refs = " ".join(r.references)
        assert "10.1142/9789812701510_0074" in refs
        assert "10.70923/001c.72286" in refs
        assert "10.70923/001c.72106" in refs
        assert "bk-2008-0998.ch004" in refs
        assert "bk-2009-1029.ch011" in refs
        assert "takahashirocha2014" in refs
        assert "takahashi2016jcf16" in refs
        assert "Takahashi's key insight" not in " ".join(r.source_domain_limits)
        assert "hypothesis" in self.theory.description.lower()
        assert "272 keV" in " ".join(r.source_domain_limits)


class TestHagelsteinPhonon:
    def setup_method(self):
        from app.physics_engine.theories.hagelstein_phonon import HagelsteinPhononTheory
        self.theory = HagelsteinPhononTheory()

    def test_protocol_compliance(self):
        assert_theory_protocol(self.theory)

    def test_standard_calculation(self):
        result = self.theory.calculate(STANDARD_CONDITIONS)
        assert_valid_contribution(result)
        assert result.is_applicable

    def test_phonon_fraction_positive(self):
        r = self.theory.calculate(STANDARD_CONDITIONS)
        assert r.observables.get("phonon_fraction", 0) > 0

    def test_no_gamma_dominant(self):
        r = self.theory.calculate(STANDARD_CONDITIONS)
        gamma = r.observables.get("product_gamma", 1.0)
        assert gamma < 1.0  # phonon pathway reduces gamma fraction


class TestVysotskiiCCS:
    def setup_method(self):
        from app.physics_engine.theories.vysotskii_ccs import VysotskiiCCSTheory
        self.theory = VysotskiiCCSTheory()

    def test_protocol_compliance(self):
        assert_theory_protocol(self.theory)

    def test_standard_calculation(self):
        result = self.theory.calculate(STANDARD_CONDITIONS)
        assert_valid_contribution(result)

    def test_high_correlation_enhances(self):
        r1 = self.theory.calculate(STANDARD_CONDITIONS, {"correlation_coefficient": 0.5})
        r2 = self.theory.calculate(STANDARD_CONDITIONS, {"correlation_coefficient": 0.999})
        assert r2.enhancement_factor >= r1.enhancement_factor

    def test_squeeze_factor(self):
        r = self.theory.calculate(STANDARD_CONDITIONS, {"correlation_coefficient": 0.99})
        assert r.observables.get("squeeze_factor", 1.0) < 1.0


class TestSwartzNanor:
    def setup_method(self):
        from app.physics_engine.theories.swartz_nanor import SwartzNanorTheory
        self.theory = SwartzNanorTheory()

    def test_protocol_compliance(self):
        assert_theory_protocol(self.theory)

    def test_at_oop(self):
        conds = {**STANDARD_CONDITIONS, "current_density_mA_cm2": 50.0}
        r = self.theory.calculate(conds)
        assert_valid_contribution(r)
        assert r.observables.get("oop_response", 0) > 0.5

    def test_away_from_oop(self):
        conds = {**STANDARD_CONDITIONS, "loading_ratio": 0.5, "current_density_mA_cm2": 200.0}
        r = self.theory.calculate(conds)
        assert r.observables.get("oop_response", 0) < 0.5

    def test_excess_power_at_oop(self):
        r = self.theory.calculate(STANDARD_CONDITIONS)
        assert r.energy_output_watts > 0


class TestMilesHeatHelium:
    def setup_method(self):
        from app.physics_engine.theories.miles_heat_helium import MilesHeatHeliumTheory
        self.theory = MilesHeatHeliumTheory()

    def test_protocol_compliance(self):
        assert_theory_protocol(self.theory)

    def test_standard_calculation(self):
        result = self.theory.calculate(STANDARD_CONDITIONS)
        assert_valid_contribution(result)

    def test_miles_rate(self):
        r = self.theory.calculate(STANDARD_CONDITIONS, {"excess_heat_W": 1.0})
        rate = r.observables.get("expected_he4_rate_per_s", 0)
        # 1W should give ~2.6e11 He-4/s
        assert 1e11 < rate < 1e12

    def test_q_value(self):
        r = self.theory.calculate(STANDARD_CONDITIONS)
        assert abs(r.observables.get("Q_value_MeV", 0) - 23.8) < 0.1


# =====================================================
# Phase 1B: Complementary theories
# =====================================================

class TestWidomLarsen:
    def setup_method(self):
        from app.physics_engine.theories.widom_larsen import WidomLarsenTheory
        self.theory = WidomLarsenTheory()

    def test_protocol_compliance(self):
        assert_theory_protocol(self.theory)

    def test_standard_calculation(self):
        result = self.theory.calculate(STANDARD_CONDITIONS)
        assert_valid_contribution(result)

    def test_mass_threshold(self):
        r = self.theory.calculate(STANDARD_CONDITIONS)
        assert r.observables.get("mass_threshold_ratio", 0) > 2.5

    def test_predicts_transmutation(self):
        r = self.theory.calculate(STANDARD_CONDITIONS)
        assert r.observables.get("product_transmutation", 0) > 0


class TestKimBEC:
    def setup_method(self):
        from app.physics_engine.theories.kim_bec import KimBECTheory
        self.theory = KimBECTheory()

    def test_protocol_compliance(self):
        assert_theory_protocol(self.theory)

    def test_standard_calculation(self):
        result = self.theory.calculate(STANDARD_CONDITIONS)
        assert_valid_contribution(result)

    def test_n_squared_in_observables(self):
        r = self.theory.calculate(STANDARD_CONDITIONS, {"deuteron_count": 50})
        assert r.observables.get("N_squared_enhancement", 0) == 2500

    def test_predicts_he4(self):
        r = self.theory.calculate(STANDARD_CONDITIONS)
        assert r.observables.get("product_He4", 0) > 0


class TestMatsumotoENC:
    def setup_method(self):
        from app.physics_engine.theories.matsumoto_enc import MatsumotoENCTheory
        self.theory = MatsumotoENCTheory()

    def test_protocol_compliance(self):
        assert_theory_protocol(self.theory)

    def test_standard_calculation(self):
        result = self.theory.calculate(STANDARD_CONDITIONS)
        assert_valid_contribution(result)

    def test_collapse_threshold(self):
        r = self.theory.calculate(STANDARD_CONDITIONS)
        assert "threshold_ratio" in r.observables


# =====================================================
# Phase 1C: Extended theories
# =====================================================

class TestChubbIonBand:
    def setup_method(self):
        from app.physics_engine.theories.chubb_ion_band import ChubbIonBandTheory
        self.theory = ChubbIonBandTheory()

    def test_protocol_compliance(self):
        assert_theory_protocol(self.theory)

    def test_standard_calculation(self):
        result = self.theory.calculate(STANDARD_CONDITIONS)
        assert_valid_contribution(result)

    def test_low_loading_not_applicable(self):
        low = {**STANDARD_CONDITIONS, "loading_ratio": 0.5}
        result = self.theory.calculate(low)
        assert not result.is_applicable

    def test_predicts_he4_no_neutrons(self):
        r = self.theory.calculate(STANDARD_CONDITIONS)
        assert r.observables.get("product_He4", 0) > 0
        assert r.observables.get("product_neutrons", 0) == 0


class TestPiantelliNiH:
    def setup_method(self):
        from app.physics_engine.theories.piantelli_ni_h import PiantelliNiHTheory
        self.theory = PiantelliNiHTheory()

    def test_protocol_compliance(self):
        assert_theory_protocol(self.theory)

    def test_below_threshold_low_power(self):
        cold = {**STANDARD_CONDITIONS, "temperature": 300.0}
        r = self.theory.calculate(cold)
        assert r.observables.get("threshold_factor", 0) < 0.5

    def test_above_threshold_active(self):
        hot = {**STANDARD_CONDITIONS, "temperature": 700.0}
        r = self.theory.calculate(hot)
        assert r.observables.get("threshold_factor", 0) > 0.5
        assert r.energy_output_watts > 0

    def test_excess_power_positive(self):
        hot = {**STANDARD_CONDITIONS, "temperature": 600.0}
        r = self.theory.calculate(hot)
        assert r.energy_output_watts >= 0


class TestIwamuraTransmutation:
    def setup_method(self):
        from app.physics_engine.theories.iwamura_transmutation import IwamuraTransmutationTheory
        self.theory = IwamuraTransmutationTheory()

    def test_protocol_compliance(self):
        assert_theory_protocol(self.theory)

    def test_standard_calculation(self):
        result = self.theory.calculate(STANDARD_CONDITIONS)
        assert_valid_contribution(result)

    def test_predicts_transmutation(self):
        r = self.theory.calculate(STANDARD_CONDITIONS)
        assert r.observables.get("product_transmutation", 0) > 0

    def test_cs_to_pr(self):
        r = self.theory.calculate(STANDARD_CONDITIONS, {"target_element_Z": 55})
        assert r.observables.get("delta_Z", 0) == 4


class TestLettsLaser:
    def setup_method(self):
        from app.physics_engine.theories.letts_laser import LettsLaserTheory
        self.theory = LettsLaserTheory()
        # ENG-HS-03: photonic arm required; defaults stay gated off.
        self.laser_conditions = {**STANDARD_CONDITIONS, "letts_laser": 1.0}

    def test_protocol_compliance(self):
        assert_theory_protocol(self.theory)

    def test_at_resonance(self):
        r = self.theory.calculate(self.laser_conditions, {"laser_wavelength_nm": 682.0})
        assert r.observables.get("spectral_response", 0) > 0.9

    def test_off_resonance(self):
        r = self.theory.calculate(self.laser_conditions, {"laser_wavelength_nm": 500.0})
        assert r.observables.get("spectral_response", 0) < 0.1

    def test_excess_heat(self):
        r = self.theory.calculate(self.laser_conditions)
        assert r.energy_output_watts > 0

    def test_gated_off_without_photonic_arm(self):
        r = self.theory.calculate(STANDARD_CONDITIONS)
        assert r.is_applicable is False
        assert r.energy_output_watts == 0.0


# =====================================================
# Pipeline integration: all 19 theories
# =====================================================

class TestPipelineAll19:
    def setup_method(self):
        from app.physics_engine.theory_pipeline import get_default_pipeline
        # Reset singleton so we get a fresh pipeline
        import app.physics_engine.theory_pipeline as tp
        tp._default_pipeline = None
        self.pipeline = get_default_pipeline()

    def test_19_theories_registered(self):
        assert len(self.pipeline.registered_ids) >= 19  # 19 original + 2 legacy wrappers

    def test_run_all(self):
        result = self.pipeline.run(STANDARD_CONDITIONS)
        assert len(result.contributions) > 0
        assert result.combined_enhancement >= 1.0

    def test_each_theory_runs(self):
        for tid in self.pipeline.registered_ids:
            r = self.pipeline.run_single(tid, STANDARD_CONDITIONS)
            assert isinstance(r, TheoryContribution), f"{tid} failed"


# =====================================================
# Scoring engine
# =====================================================

class TestScoringEngine:
    def test_scores_all_theories(self):
        from app.physics_engine.theory_scoring import compute_theory_scores
        scores = compute_theory_scores(STANDARD_CONDITIONS)
        assert len(scores) >= 19  # 19 original + 2 legacy wrappers

    def test_score_fields(self):
        from app.physics_engine.theory_scoring import compute_theory_scores
        scores = compute_theory_scores(STANDARD_CONDITIONS)
        for tid, s in scores.items():
            assert "final_score" in s
            assert "physical_consistency" in s
            assert "experimental_agreement" in s
            assert 0.0 <= s["final_score"] <= 1.0

    def test_skip_sensitivity_uses_neutral_subscore(self):
        from app.physics_engine.theory_scoring import compute_theory_scores
        scores = compute_theory_scores(
            STANDARD_CONDITIONS,
            enabled_theories=["electron_screening"],
            skip_sensitivity=True,
        )
        assert scores["electron_screening"]["parameter_sensitivity"] == 0.5
        assert "final_score" in scores["electron_screening"]

    def test_parameter_sweep(self):
        from app.physics_engine.theory_scoring import parameter_sweep
        results = parameter_sweep(
            STANDARD_CONDITIONS,
            "temperature",
            [200.0, 300.0, 500.0],
            enabled_theories=["electron_screening", "takahashi_tsc"],
        )
        assert "electron_screening" in results
        assert len(results["electron_screening"]) == 3


# =====================================================
# Validation framework
# =====================================================

class TestValidation:
    def test_validates_all_theories(self):
        from app.physics_engine.theory_validation import validate_all_theories
        reports = validate_all_theories(STANDARD_CONDITIONS)
        assert len(reports) >= 19  # 19 original + 2 legacy wrappers

    def test_report_fields(self):
        from app.physics_engine.theory_validation import validate_all_theories
        reports = validate_all_theories(STANDARD_CONDITIONS)
        for r in reports:
            assert hasattr(r, "theory_id")
            assert hasattr(r, "checks")
            assert len(r.checks) > 0
            assert 0.0 <= r.overall_pass_rate <= 1.0


# =====================================================
# Theory relationships graph
# =====================================================

class TestTheoryGraph:
    def test_19_nodes(self):
        from app.physics_engine.theory_relationships import TheoryGraph
        g = TheoryGraph()
        assert len(g.nodes) >= 19  # 19 original + 2 legacy wrappers
        ids = {n.theory_id for n in g.nodes}
        assert "stellar_scaling_mhd" in ids
        assert "takahashi_tsc" in ids

    def test_edges_exist(self):
        from app.physics_engine.theory_relationships import TheoryGraph
        g = TheoryGraph()
        assert len(g.edges) > 20

    def test_filter_by_category(self):
        from app.physics_engine.theory_relationships import TheoryGraph
        g = TheoryGraph()
        mechanisms = g.filter_by_category("mechanism")
        assert len(mechanisms) > 5

    def test_filter_by_property(self):
        from app.physics_engine.theory_relationships import TheoryGraph
        g = TheoryGraph()
        he4 = g.filter_by_property("he4_production")
        assert len(he4) >= 5

    def test_serialisation(self):
        from app.physics_engine.theory_relationships import TheoryGraph
        g = TheoryGraph()
        d = g.to_dict()
        assert "nodes" in d
        assert "edges" in d
        assert "properties_taxonomy" in d


# =====================================================
# Product observables completeness (v0.3.2-beta)
# =====================================================

# Conditions that include gap_width_nm for Hydroton/NAE applicability
FULL_CONDITIONS = {
    **STANDARD_CONDITIONS,
    "gap_width_nm": 1.0,
    "crack_width_nm": 1.0,
    "current_density_mA_cm2": 50.0,
    "excess_heat_W": 1.0,
}


class TestProductObservables:
    """Verify all theories output product_He4/neutrons/gamma."""

    THEORIES_WITH_PRODUCTS = [
        "electron_screening", "coherent_qed", "hydroton", "nae_model",
        "bubble_mhd_confinement", "casimir_confinement", "quantum_tunneling",
        "vysotskii_ccs", "swartz_nanor",
        "takahashi_tsc", "hagelstein_phonon", "miles_heat_helium",
        "widom_larsen", "kim_bec", "matsumoto_enc", "chubb_ion_band",
        "piantelli_ni_h", "iwamura_transmutation", "letts_laser",
    ]

    def test_all_theories_have_product_keys(self):
        """Every applicable theory must output product_He4, product_neutrons,
        and product_gamma in its observables dict."""
        from app.physics_engine.theory_pipeline import get_default_pipeline
        pipeline = get_default_pipeline()
        result = pipeline.run(FULL_CONDITIONS)
        for contrib in result.contributions:
            if not contrib.is_applicable:
                continue
            obs = contrib.observables
            assert "product_He4" in obs, (
                f"{contrib.theory_id} missing product_He4"
            )
            assert "product_neutrons" in obs, (
                f"{contrib.theory_id} missing product_neutrons"
            )
            assert "product_gamma" in obs, (
                f"{contrib.theory_id} missing product_gamma"
            )

    def test_hydroton_applicable_with_gap(self):
        """Hydroton must be applicable when gap_width_nm is provided."""
        from app.physics_engine.theories.hydroton import HydrotonTheory
        h = HydrotonTheory()
        assert h.is_applicable(FULL_CONDITIONS)
        result = h.calculate(FULL_CONDITIONS)
        assert result.is_applicable
        assert result.observables["product_He4"] == 1.0
        assert result.observables["product_neutrons"] == 0.01
        assert result.observables["product_gamma"] == 0.0


class TestScoringFairness:
    """Verify the improved scoring engine does not catastrophically
    penalise theories with missing sub-scores."""

    def test_no_theory_below_10_percent(self):
        """Under standard conditions no applicable theory should score < 10%."""
        from app.physics_engine.theory_scoring import compute_theory_scores
        scores = compute_theory_scores(FULL_CONDITIONS)
        for tid, s in scores.items():
            if s.get("scoring_status") == "uncalibrated_not_scored":
                assert s["final_score"] == 0.0
                continue
            if s["is_applicable"]:
                assert s["final_score"] >= 0.10, (
                    f"{tid} scored {s['final_score']:.2%}, expected >= 10%"
                )

    def test_hydroton_scores_above_40_percent(self):
        """Hydroton is legacy-gated; only assert score when explicitly present."""
        from app.physics_engine.theory_scoring import compute_theory_scores
        scores = compute_theory_scores(FULL_CONDITIONS)
        if "hydroton" not in scores:
            pytest.skip("Hydroton is disabled by default in v0.3.6-beta")
        hydroton = scores["hydroton"]
        assert hydroton.get("final_score", 0) >= 0.40, (
            f"Hydroton scored {hydroton.get('final_score', 0):.2%}"
        )

    def test_inapplicable_theories_get_neutral_score(self):
        """Theories that are not applicable should get a neutral 0.5 score."""
        from app.physics_engine.theory_scoring import compute_theory_scores
        # Use conditions with no gap to make Hydroton inapplicable
        no_gap = {**STANDARD_CONDITIONS}
        scores = compute_theory_scores(no_gap)
        hydroton = scores.get("hydroton", {})
        if not hydroton.get("is_applicable", True):
            assert hydroton["final_score"] == 0.5

    def test_scoring_floor_prevents_near_zero(self):
        """Even with zero completeness the floor should prevent < 5%."""
        from app.physics_engine.theory_scoring import compute_theory_scores
        scores = compute_theory_scores(FULL_CONDITIONS)
        for tid, s in scores.items():
            if s.get("scoring_status") == "uncalibrated_not_scored":
                assert s["final_score"] == 0.0
                continue
            if s["is_applicable"]:
                assert s["final_score"] >= 0.05, (
                    f"{tid} scored below geometric mean floor"
                )


# =====================================================
# v0.3.3-beta: Coupled Pipeline and New Theories
# =====================================================

class TestTopologicalSort:
    """Test the topological sort added to TheoryGraph."""

    def test_returns_all_theories(self):
        from app.physics_engine.theory_relationships import TheoryGraph
        graph = TheoryGraph()
        order = graph.topological_sort()
        # Should contain all theory IDs (21 now with legacy wrappers)
        assert len(order) >= 19

    def test_respects_dependency_order(self):
        from app.physics_engine.theory_relationships import TheoryGraph
        graph = TheoryGraph()
        order = graph.topological_sort()
        # phonon_coupling_legacy "extends" hagelstein_phonon,
        # so phonon_coupling_legacy should come BEFORE hagelstein_phonon
        if "phonon_coupling_legacy" in order and "hagelstein_phonon" in order:
            assert order.index("phonon_coupling_legacy") < order.index("hagelstein_phonon")

    def test_subset_filter(self):
        from app.physics_engine.theory_relationships import TheoryGraph
        graph = TheoryGraph()
        order = graph.topological_sort(["electron_screening", "nae_model"])
        assert set(order) == {"electron_screening", "nae_model"}

    def test_coupling_map(self):
        from app.physics_engine.theory_relationships import TheoryGraph
        graph = TheoryGraph()
        cmap = graph.get_coupling_map()
        # hagelstein_phonon should have phonon_coupling_legacy as upstream
        assert "hagelstein_phonon" in cmap
        sources = [c["source_id"] for c in cmap["hagelstein_phonon"]]
        assert "phonon_coupling_legacy" in sources


class TestCoupledPipeline:
    """Test the coupled (sequential dependency) pipeline."""

    def setup_method(self):
        from app.physics_engine.theory_pipeline import get_default_pipeline
        import app.physics_engine.theory_pipeline as tp
        tp._default_pipeline = None
        self.pipeline = get_default_pipeline()

    def test_coupled_runs_all_theories(self):
        result = self.pipeline.run_coupled(FULL_CONDITIONS)
        assert len(result.contributions) >= 19
        assert result.combined_enhancement >= 1.0

    def test_coupled_enriches_conditions(self):
        result = self.pipeline.run_coupled(FULL_CONDITIONS)
        # At least some theories should have injected outputs
        enriched_keys = [k for k in result.conditions if "__" in k]
        assert len(enriched_keys) > 0

    def test_coupled_subset(self):
        result = self.pipeline.run_coupled(
            STANDARD_CONDITIONS,
            enabled_theories=["electron_screening", "coherent_qed"],
        )
        assert len(result.contributions) == 2
        ids = [c.theory_id for c in result.contributions]
        assert "electron_screening" in ids
        assert "coherent_qed" in ids


class TestPhononCouplingLegacy:
    """Test the phonon-nuclear coupling legacy wrapper."""

    def setup_method(self):
        from app.physics_engine.theories.phonon_coupling_legacy import PhononCouplingLegacyTheory
        self.theory = PhononCouplingLegacyTheory()

    def test_protocol_compliance(self):
        assert_theory_protocol(self.theory)

    def test_standard_calculation(self):
        result = self.theory.calculate(STANDARD_CONDITIONS)
        assert_valid_contribution(result)
        assert result.is_applicable

    def test_enhancement_positive(self):
        r = self.theory.calculate(STANDARD_CONDITIONS)
        assert r.enhancement_factor >= 1.0

    def test_product_observables(self):
        r = self.theory.calculate(FULL_CONDITIONS)
        assert "product_He4" in r.observables
        assert "product_neutrons" in r.observables
        assert "product_gamma" in r.observables

    def test_not_applicable_at_zero_kelvin(self):
        r = self.theory.calculate({"temperature": 0})
        assert not r.is_applicable


class TestNonEquilibriumThermo:
    """Test the non-equilibrium thermodynamics legacy wrapper."""

    def setup_method(self):
        from app.physics_engine.theories.non_equilibrium_thermo import NonEquilibriumThermoTheory
        self.theory = NonEquilibriumThermoTheory()

    def test_protocol_compliance(self):
        assert_theory_protocol(self.theory)

    def test_standard_calculation(self):
        result = self.theory.calculate(FULL_CONDITIONS)
        assert_valid_contribution(result)
        assert result.is_applicable

    def test_cop_observable(self):
        r = self.theory.calculate(FULL_CONDITIONS)
        assert "cop" in r.observables

    def test_entropy_observable(self):
        r = self.theory.calculate(FULL_CONDITIONS)
        assert "entropy_rate_W_K" in r.observables

    def test_product_observables(self):
        r = self.theory.calculate(FULL_CONDITIONS)
        assert "product_He4" in r.observables


class TestPipelineWith21Theories:
    """Test that the pipeline has legacy wrappers with Hydroton optional."""

    def setup_method(self):
        from app.physics_engine.theory_pipeline import get_default_pipeline
        import app.physics_engine.theory_pipeline as tp
        tp._default_pipeline = None
        self.pipeline = get_default_pipeline()

    def test_21_registered(self):
        assert len(self.pipeline.registered_ids) >= 20

    def test_new_theories_registered(self):
        ids = self.pipeline.registered_ids
        assert "phonon_coupling_legacy" in ids
        assert "non_equilibrium_thermo" in ids
        assert "hydroton" not in ids


# =====================================================
# v0.3.6-beta: Stellar-scaling context-line track
# =====================================================

class TestStellarScalingMHD:
    """Stellar-scaling context line guardrails (v0.3.6-beta)."""

    def setup_method(self):
        from app.physics_engine.theories.stellar_scaling_mhd import StellarScalingMHDTheory
        self.theory = StellarScalingMHDTheory()

    def test_protocol_compliance(self):
        assert_theory_protocol(self.theory)
        assert self.theory.theory_id == "stellar_scaling_mhd"

    def test_inapplicable_under_lenr_conditions(self):
        """LENR regime must gate the track off."""
        contrib = self.theory.calculate(STANDARD_CONDITIONS)
        assert contrib.is_applicable is False, "stellar track must not be applicable under LENR conditions"
        assert contrib.enhancement_factor >= 1.0
        assert contrib.confidence <= 0.2, "confidence must collapse outside stellar regime"
        assert contrib.claim_tier == "speculative_exploratory"
        assert contrib.evidence_class == "cross_regime_extrapolation"

    def test_applicable_under_stellar_regime(self):
        """Astrophysical regime must pass the gate."""
        stellar = {
            "temperature": 5.0e6,
            "mhd_field_strength_T": 1.0e5,
            "plasma_density_m3": 1.0e26,
            "characteristic_length_m": 1.0,
        }
        contrib = self.theory.calculate(stellar)
        assert contrib.is_applicable is True
        assert "alfven_speed_m_s" in contrib.observables

    def test_enhancement_bounded(self):
        """Extrapolation penalty must keep enhancement bounded."""
        from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR
        contrib = self.theory.calculate(STANDARD_CONDITIONS)
        assert contrib.enhancement_factor <= MAX_ENHANCEMENT_FACTOR

    def test_transparency_fields(self):
        contrib = self.theory.calculate(STANDARD_CONDITIONS)
        for key in (
            "extrapolation_penalty",
            "class_aware_weight",
            "stellar_contribution_log10",
            "regime_applicable",
        ):
            assert key in contrib.observables, f"missing transparency field: {key}"

    def test_claim_tier_down_weight_in_scoring(self):
        """Scoring must apply claim-tier multiplier to stellar track."""
        from app.physics_engine.theory_scoring import compute_theory_scores
        scores = compute_theory_scores(STANDARD_CONDITIONS)
        assert "stellar_scaling_mhd" in scores
        entry = scores["stellar_scaling_mhd"]
        assert entry["claim_tier"] == "speculative_exploratory"
        assert entry["claim_tier_multiplier"] <= 0.5
        assert entry["final_score"] <= entry["raw_score_pre_tier"] + 1e-6


class TestCzerskiThermalSpike:
    def setup_method(self):
        from app.physics_engine.theories.czerski_thermal_spike import (
            CzerskiThermalSpikeTheory,
        )
        self.theory = CzerskiThermalSpikeTheory()

    def test_protocol_and_cap(self):
        assert_theory_protocol(self.theory)
        contrib = self.theory.calculate(
            {**STANDARD_CONDITIONS, "beam_energy_kev": 2.0, "host_material": "zirconium"}
        )
        assert_valid_contribution(contrib)
        assert contrib.enhancement_factor <= 1e5
        assert contrib.claim_tier == "speculative_exploratory"
        assert contrib.theory_id == "czerski_thermal_spike"
        assert contrib.is_applicable

    def test_inert_without_beam_on_electrolytic_pd(self):
        contrib = self.theory.calculate(STANDARD_CONDITIONS)
        assert contrib.is_applicable is False

    def test_beam_raises_track_temperature(self):
        analog = self.theory.calculate(
            {**STANDARD_CONDITIONS, "analog_cascade": True, "host_material": "zirconium"}
        )
        beamed = self.theory.calculate(
            {**STANDARD_CONDITIONS, "beam_energy_kev": 2.0, "host_material": "zirconium"},
        )
        assert beamed.observables["T_track_K"] > analog.observables["T_track_K"]
        assert beamed.confidence > analog.confidence
        assert beamed.enhancement_factor >= 1.0

    def test_pipeline_registers(self):
        from app.physics_engine.theory_pipeline import (
            THEORY_COMPOSITION_GROUPS,
            get_default_pipeline,
        )
        import app.physics_engine.theory_pipeline as tp
        tp._default_pipeline = None
        ids = get_default_pipeline().registered_ids
        assert "czerski_thermal_spike" in ids
        assert THEORY_COMPOSITION_GROUPS["czerski_thermal_spike"] == "ion_track"


class TestKasagiRadiant:
    """HIP-05 / ENG-HS-07 radiant BREMS pathway."""

    RADIANT = {
        **STANDARD_CONDITIONS,
        "temperature": 1100.0,
        "loading_ratio": 0.40,
        "host_material": "nickel",
        "radiant_calorimetry": 1.0,
        "h2_absorb_pressure_pa": 250.0,
        "multilayer_stack": "6x(Cu 3.8 nm / Ni 20 nm)",
        "heating_mode": "radiant",
    }

    def setup_method(self):
        from app.physics_engine.theories.kasagi_radiant import KasagiRadiantTheory
        self.theory = KasagiRadiantTheory()

    def test_protocol_and_radiant_path(self):
        assert_theory_protocol(self.theory)
        contrib = self.theory.calculate(self.RADIANT)
        assert_valid_contribution(contrib)
        assert contrib.is_applicable is True
        assert contrib.theory_id == "kasagi_radiant"
        assert contrib.energy_output_watts > 0.5
        assert contrib.claim_tier == "speculative_exploratory"
        assert contrib.observables.get("not_discovery_moe") is True
        assert contrib.provenance.get("honesty_class") == "model_output"
        assert contrib.provenance.get("lenr_proved") is False

    def test_inactive_on_electrolytic_default(self):
        contrib = self.theory.calculate(STANDARD_CONDITIONS)
        assert contrib.is_applicable is False
        assert contrib.energy_output_watts == 0.0


class TestSantilliICNF:
    """Santilli ICNF phenomenological stub — arc+D+C regime only."""

    ICNF_CONDITIONS = {
        **STANDARD_CONDITIONS,
        "arc_power_kw": 36.0,
        "deuterium_pressure_psi": 100.0,
        "host_material": "graphite",
        "reactant": "deuterium",
        "trigger_mode": "arc",
    }

    def setup_method(self):
        from app.physics_engine.theories.santilli_icnf import SantilliICNFTheory
        self.theory = SantilliICNFTheory()

    def test_protocol_and_calc(self):
        assert_theory_protocol(self.theory)
        contrib = self.theory.calculate(self.ICNF_CONDITIONS)
        assert_valid_contribution(contrib)
        assert contrib.enhancement_factor <= 1e5
        assert contrib.theory_id == "santilli_icnf"
        assert contrib.is_applicable is True
        assert contrib.claim_tier == "speculative_exploratory"
        assert contrib.evidence_class == "exploratory"
        assert contrib.provenance.get("validation_status") == "unvalidated"
        assert contrib.observables.get("product_N14", 0) > 0
        assert contrib.observables.get("product_He4", 1) == 0.0
        assert contrib.energy_output_watts == 0.0
        # EQ-THEORY-STUB-NC-01 Python twin: stub ⇏ discovery / proof / EQ-OPEN
        assert contrib.provenance.get("lenr_proved") is False
        assert contrib.provenance.get("eq_open_closed") is False
        assert contrib.provenance.get("discovery_moe") is False
        assert contrib.provenance.get("no_invented_rate_law") is True
        assert contrib.provenance.get("implementation_role") == "phenomenological_stub"
        approx = contrib.author_equations_vs_simulator_approximations or {}
        assert approx.get("nuclear_rate_law") == "not_implemented_no_invented_hadronic_rate"
        assert approx.get("energy_output_watts") == "stub_zero_until_cite_gated_calorimetry"
        assert approx.get("claimed_mass_defect_mev") == (
            "author_claim_label_only_model_assumption"
        )

    def test_inapplicable_under_standard_pd_d(self):
        """Default Pd/D electrolysis-only packs must stay inert."""
        contrib = self.theory.calculate(STANDARD_CONDITIONS)
        assert contrib.is_applicable is False
        assert self.theory.is_applicable(STANDARD_CONDITIONS) is False

    def test_inapplicable_without_carbon_electrode(self):
        conds = {
            **STANDARD_CONDITIONS,
            "arc_power_kw": 36.0,
            "reactant": "deuterium",
            "host_material": "palladium",
        }
        assert self.theory.is_applicable(conds) is False

    def test_claim_tier_locked_exploratory(self):
        meta = self.theory.get_metadata()
        assert meta.model_fidelity == "phenomenological"
        assert meta.empirical_support == "speculative"
        refs = " ".join(meta.references)
        assert "kadeisvili2013" in refs
        assert "santilli2007" in refs

    def test_pipeline_registers_hadronic_group(self):
        from app.physics_engine.theory_pipeline import (
            THEORY_COMPOSITION_GROUPS,
            get_default_pipeline,
        )
        import app.physics_engine.theory_pipeline as tp
        tp._default_pipeline = None
        ids = get_default_pipeline().registered_ids
        assert "santilli_icnf" in ids
        assert THEORY_COMPOSITION_GROUPS["santilli_icnf"] == "hadronic_synthesis"


class TestLiquidPhasePd:
    """Pd liquid-phase materials helper — three heating modes + GAP refuse."""

    PD_JOULE = {
        **STANDARD_CONDITIONS,
        "host_material": "palladium",
        "heating_mode": "joule",
        "current_A": 0.5,
        "voltage_V": 5.0,
    }

    def setup_method(self):
        from app.physics_engine.theories.liquid_phase_pd import LiquidPhasePdTheory
        self.theory = LiquidPhasePdTheory()

    def test_protocol_and_calc(self):
        assert_theory_protocol(self.theory)
        contrib = self.theory.calculate(self.PD_JOULE)
        assert_valid_contribution(contrib)
        assert contrib.theory_id == "liquid_phase_pd"
        assert contrib.is_applicable is True
        assert contrib.claim_tier == "speculative_exploratory"
        assert contrib.enhancement_factor <= 1e5
        assert contrib.energy_output_watts == 0.0
        assert contrib.observables.get("product_He4") == 0.0
        assert contrib.provenance.get("lenr_proved") is False
        assert contrib.provenance.get("eq_open_closed") is False
        assert contrib.provenance.get("discovery_moe") is False
        assert contrib.provenance.get("no_invented_rate_law") is True
        assert contrib.parameters_used.get("source_term") == "P_joule"
        assert contrib.observables.get("P_joule", 0) > 0.0
        assert contrib.observables.get("P_resistive") == 0.0
        assert contrib.observables.get("P_photonic") == 0.0

    def test_rejects_ni_host(self):
        contrib = self.theory.calculate({**STANDARD_CONDITIONS, "host_material": "nickel"})
        assert contrib.is_applicable is False

    def test_rejects_blended_host(self):
        contrib = self.theory.calculate(
            {**STANDARD_CONDITIONS, "host_material": "pd_ni_alloy"}
        )
        assert contrib.is_applicable is False

    def test_photonic_letts_mw_not_melt(self):
        contrib = self.theory.calculate(
            {
                **STANDARD_CONDITIONS,
                "host_material": "palladium",
                "heating_mode": "photonic",
                "laser_power_mW": 30.0,
            }
        )
        assert contrib.is_applicable is True
        assert contrib.observables.get("phase_fraction_liquid") == 0.0
        assert contrib.provenance.get("letts_melt_refuse", {}).get("status") == "REFUSE"

    def test_liquid_zstar_gap_when_f_l_positive(self):
        contrib = self.theory.calculate(
            {
                **STANDARD_CONDITIONS,
                "host_material": "palladium",
                "phase_fraction_liquid": 0.4,
                "e_field_V_m": 1e4,
            }
        )
        assert contrib.observables.get("phase_fraction_liquid") == 0.4
        em = contrib.provenance.get("em_status") or {}
        assert em.get("status") == "REFUSE"
        assert em.get("gap") is True
        wf = contrib.provenance.get("liquid_wf_gap") or {}
        assert wf.get("status") == "REFUSE"

    def test_solid_zstar_labelled_model_assumption(self):
        """Verbruggen cite alone must not present total Z* as measured."""
        contrib = self.theory.calculate(
            {
                **STANDARD_CONDITIONS,
                "host_material": "palladium",
                "phase_fraction_liquid": 0.0,
                "e_field_V_m": 1e4,
            }
        )
        em = contrib.provenance.get("em_status") or {}
        assert em.get("status") == "SOLID_OK"
        assert em.get("gap") is False
        assert em.get("z_star") == 1.0
        assert em.get("cite") == "verbruggen1984"
        assert em.get("label") == "model assumption"
        note = em.get("note") or ""
        assert "model_assumption" in note
        assert "not_total_zstar_measurement" in note

    def test_resistive_mode_source_term(self):
        contrib = self.theory.calculate(
            {
                **STANDARD_CONDITIONS,
                "host_material": "pd",
                "heating_mode": "resistive",
                "heater_current_A": 2.0,
                "heater_resistance_ohm": 10.0,
            }
        )
        assert contrib.parameters_used.get("source_term") == "P_resistive"
        assert contrib.observables.get("P_resistive") == 40.0
        assert contrib.observables.get("P_joule") == 0.0

    def test_config_lowercase_power_aliases_keep_watts(self):
        contrib = self.theory.calculate(
            {**STANDARD_CONDITIONS, "host_material": "palladium"},
            config={"p_resistive": 40.0},
        )
        assert contrib.parameters_used.get("heating_mode") == "resistive"
        assert contrib.observables.get("P_resistive") == 40.0

    def test_pipeline_registers_liquid_phase_in_screening_group(self):
        from app.physics_engine.theory_pipeline import (
            THEORY_COMPOSITION_GROUPS,
            get_default_pipeline,
        )
        import app.physics_engine.theory_pipeline as tp
        tp._default_pipeline = None
        ids = get_default_pipeline().registered_ids
        assert "liquid_phase_pd" in ids
        assert "liquid_phase_ni" in ids
        # Share screening so exploratory melt factors do not multiply with
        # electron_screening / quantum_tunneling; Pd≠Ni still exclusive via max.
        assert THEORY_COMPOSITION_GROUPS["liquid_phase_pd"] == "screening"
        assert THEORY_COMPOSITION_GROUPS["liquid_phase_ni"] == "screening"
        assert THEORY_COMPOSITION_GROUPS["electron_screening"] == "screening"


class TestLiquidPhaseNi:
    """Ni liquid-phase materials helper — three heating modes + GAP refuse."""

    NI_RESISTIVE = {
        **STANDARD_CONDITIONS,
        "host_material": "nickel",
        "heating_mode": "resistive",
        "heater_current_A": 2.0,
        "heater_resistance_ohm": 10.0,
    }

    def setup_method(self):
        from app.physics_engine.theories.liquid_phase_ni import LiquidPhaseNiTheory
        self.theory = LiquidPhaseNiTheory()

    def test_protocol_and_calc(self):
        assert_theory_protocol(self.theory)
        contrib = self.theory.calculate(self.NI_RESISTIVE)
        assert_valid_contribution(contrib)
        assert contrib.theory_id == "liquid_phase_ni"
        assert contrib.is_applicable is True
        assert contrib.claim_tier == "speculative_exploratory"
        assert contrib.enhancement_factor <= 1e5
        assert contrib.energy_output_watts == 0.0
        assert contrib.observables.get("product_He4") == 0.0
        assert contrib.provenance.get("lenr_proved") is False
        assert contrib.provenance.get("eq_open_closed") is False
        assert contrib.provenance.get("discovery_moe") is False
        assert contrib.provenance.get("no_invented_rate_law") is True
        assert contrib.parameters_used.get("source_term") == "P_resistive"
        assert contrib.observables.get("P_resistive") == 40.0
        assert contrib.observables.get("P_joule") == 0.0
        assert contrib.observables.get("P_photonic") == 0.0
        assert contrib.observables.get("melting_point_k") == 1728.0
        assert contrib.observables.get("work_function_eV") == pytest.approx(5.15)
        assert contrib.observables.get("richardson_A_A_cm2_K2") == pytest.approx(1.38e3)

    def test_rejects_pd_host(self):
        contrib = self.theory.calculate(
            {**STANDARD_CONDITIONS, "host_material": "palladium"}
        )
        assert contrib.is_applicable is False

    def test_rejects_constantan_and_blended(self):
        for host in ("constantan", "cu_ni", "pd_ni_alloy", "ni_pd"):
            contrib = self.theory.calculate(
                {**STANDARD_CONDITIONS, "host_material": host}
            )
            assert contrib.is_applicable is False, host

    def test_rejects_plated_nickel_hosts(self):
        for host in ("nickel_plated", "ni_plated", "ni-plated", "plated_nickel"):
            contrib = self.theory.calculate(
                {**STANDARD_CONDITIONS, "host_material": host}
            )
            assert contrib.is_applicable is False, host

    def test_solid_zstar_labelled_model_assumption(self):
        """Lodder-class placeholder must not present total Z* as measured."""
        contrib = self.theory.calculate(
            {
                **STANDARD_CONDITIONS,
                "host_material": "nickel",
                "heating_mode": "resistive",
                "heater_current_A": 1.0,
                "heater_resistance_ohm": 1.0,
                "phase_fraction_liquid": 0.0,
                "e_field_V_m": 1e4,
            }
        )
        em = contrib.provenance.get("em_status") or {}
        assert em.get("status") == "SOLID_OK"
        assert em.get("gap") is False
        assert em.get("z_star") == 1.0
        assert em.get("cite") == "lodder_class_order_of_magnitude"
        assert em.get("label") == "model assumption"
        note = em.get("note") or ""
        assert "model_assumption" in note
        assert "not_total_zstar_measurement" in note

    def test_resistive_no_selection_fallback_uses_heater_i2r(self):
        contrib = self.theory.calculate(
            {
                **STANDARD_CONDITIONS,
                "host_material": "nickel",
                "heater_current_A": 2.0,
                "heater_resistance_ohm": 10.0,
            }
        )
        assert contrib.is_applicable is True
        assert contrib.parameters_used.get("heating_mode") == "resistive"
        assert contrib.parameters_used.get("source_term") == "P_resistive"
        assert contrib.observables.get("P_resistive") == 40.0
        assert contrib.observables.get("P_joule") == 0.0

    def test_electrode_iv_keeps_joule_despite_resistive_fallback(self):
        """current_A + voltage_V is electrolytic joule — not heater no-selection."""
        contrib = self.theory.calculate(
            {
                **STANDARD_CONDITIONS,
                "host_material": "ni",
                "current_A": 0.5,
                "voltage_V": 5.0,
            }
        )
        assert contrib.is_applicable is True
        assert contrib.parameters_used.get("heating_mode") == "joule"
        assert contrib.parameters_used.get("source_term") == "P_joule"
        # I×(V−V_th) with default V_th=1.54 → 0.5×3.46 = 1.73 W
        assert contrib.observables.get("P_joule") == pytest.approx(1.73)
        assert contrib.observables.get("P_in") == pytest.approx(1.73)
        assert contrib.observables.get("P_resistive") == 0.0

    def test_config_only_resistive_arm_reaches_mode_resolver(self):
        """theory_configs.liquid_phase_ni.P_resistive must not fall through to joule."""
        contrib = self.theory.calculate(
            {**STANDARD_CONDITIONS, "host_material": "nickel"},
            config={"P_resistive": 40.0},
        )
        assert contrib.parameters_used.get("heating_mode") == "resistive"
        assert contrib.parameters_used.get("source_term") == "P_resistive"
        assert contrib.observables.get("P_resistive") == 40.0
        assert contrib.observables.get("P_joule") == 0.0

    def test_config_only_photonic_arm_reaches_mode_resolver(self):
        contrib = self.theory.calculate(
            {**STANDARD_CONDITIONS, "host_material": "nickel"},
            config={"P_photonic": 0.02},
        )
        assert contrib.parameters_used.get("heating_mode") == "photonic"
        assert contrib.parameters_used.get("source_term") == "P_photonic"
        assert contrib.observables.get("P_photonic") == pytest.approx(0.02)

    def test_config_lowercase_power_aliases_keep_watts(self):
        resistive = self.theory.calculate(
            {**STANDARD_CONDITIONS, "host_material": "nickel"},
            config={"p_resistive": 40.0},
        )
        assert resistive.parameters_used.get("heating_mode") == "resistive"
        assert resistive.observables.get("P_resistive") == 40.0
        photonic = self.theory.calculate(
            {**STANDARD_CONDITIONS, "host_material": "nickel"},
            config={"p_photonic": 0.02},
        )
        assert photonic.parameters_used.get("heating_mode") == "photonic"
        assert photonic.observables.get("P_photonic") == pytest.approx(0.02)

    def test_mixed_case_alias_precedence_matches_mode(self):
        """conditions p_photonic=0 must not zero out config P_photonic watts."""
        contrib = self.theory.calculate(
            {
                **STANDARD_CONDITIONS,
                "host_material": "nickel",
                "p_photonic": 0.0,
            },
            config={"P_photonic": 0.02},
        )
        assert contrib.parameters_used.get("heating_mode") == "photonic"
        assert contrib.observables.get("P_photonic") == pytest.approx(0.02)

    def test_photonic_mw_not_melt(self):
        contrib = self.theory.calculate(
            {
                **STANDARD_CONDITIONS,
                "host_material": "nickel",
                "heating_mode": "photonic",
                "laser_power_mW": 30.0,
            }
        )
        assert contrib.is_applicable is True
        assert contrib.observables.get("phase_fraction_liquid") == 0.0
        assert contrib.provenance.get("photonic_melt_refuse", {}).get("status") == "REFUSE"

    def test_liquid_zstar_gap_when_f_l_positive(self):
        contrib = self.theory.calculate(
            {
                **STANDARD_CONDITIONS,
                "host_material": "nickel",
                "phase_fraction_liquid": 0.4,
                "e_field_V_m": 1e4,
            }
        )
        assert contrib.observables.get("phase_fraction_liquid") == 0.4
        em = contrib.provenance.get("em_status") or {}
        assert em.get("status") == "REFUSE"
        assert em.get("gap") is True
        wf = contrib.provenance.get("liquid_wf_gap") or {}
        assert wf.get("status") == "REFUSE"

    def test_joule_mode_source_term(self):
        contrib = self.theory.calculate(
            {
                **STANDARD_CONDITIONS,
                "host_material": "ni",
                "heating_mode": "joule",
                "current_A": 0.5,
                "voltage_V": 5.0,
            }
        )
        assert contrib.parameters_used.get("source_term") == "P_joule"
        assert contrib.observables.get("P_joule", 0) > 0.0
        assert contrib.observables.get("P_resistive") == 0.0
