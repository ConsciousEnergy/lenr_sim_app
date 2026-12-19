"""Assenbaum accuracy license (EQ-ASSEN-ACC-01 / Review 02 F07).

Hard invariants:
- Guard reports U_e/E as the expansion parameter when licensed (Review 03
  P0-05: an expansion parameter, not an error bound).
- Outside accuracy regime → approximation_not_licensed.
- No physical Assenbaum output (physical_enhancement is None) outside license.
- Algebraic EQ-ASSEN-DOM-01 (U_e < E) remains distinct and weaker.
- Do not close EQ-OPEN-* or set lenr_proved.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from app.physics_engine.screening_kernel import (
    ALR_ACCURACY_MAX_UE_OVER_E,
    APPROXIMATION_LICENSED,
    APPROXIMATION_NOT_LICENSED,
    assenbaum_accuracy_licensed,
    assenbaum_applicable,
    compute_screening_enhancement,
    expansion_parameter,
    ue_over_e,
)


def _repo_root() -> Path:
    start = Path(__file__).resolve()
    for candidate in (start, *start.parents):
        if (candidate / "formalization" / "lean" / "LenrFormal").is_dir():
            return candidate
    raise RuntimeError("repository root not found")


class TestAccuracyCriterion:
    def test_ceiling_is_declared_model_assumption(self) -> None:
        assert ALR_ACCURACY_MAX_UE_OVER_E == pytest.approx(0.1)

    def test_licensed_when_ue_over_e_at_or_below_ceiling(self) -> None:
        assert assenbaum_accuracy_licensed(5.0, 100.0) is True  # 0.05
        assert assenbaum_accuracy_licensed(10.0, 100.0) is True  # 0.10 boundary
        assert expansion_parameter(5.0, 100.0) == pytest.approx(0.05)
        assert expansion_parameter(10.0, 100.0) == pytest.approx(0.1)

    def test_not_licensed_when_ue_over_e_exceeds_ceiling(self) -> None:
        # Algebraic U_e < E can hold while accuracy fails (F07 residual).
        assert assenbaum_applicable(20.0, 100.0) is True
        assert ue_over_e(20.0, 100.0) == pytest.approx(0.2)
        assert assenbaum_accuracy_licensed(20.0, 100.0) is False
        assert expansion_parameter(20.0, 100.0) is None

    def test_not_licensed_when_algebraic_domain_fails(self) -> None:
        assert assenbaum_applicable(300.0, 0.1) is False
        assert assenbaum_accuracy_licensed(300.0, 0.1) is False


class TestNoPhysicalOutputOutsideLicense:
    def test_thermal_palladium_is_approximation_not_licensed(self) -> None:
        report = compute_screening_enhancement(temperature_k=300.0, material="palladium")
        assert report["accuracy_equation_id"] == "EQ-ASSEN-ACC-01"
        assert report["approximation_license"] == APPROXIMATION_NOT_LICENSED
        assert report["accuracy_licensed"] is False
        assert report["physical_enhancement"] is None
        assert report["physical_status"] == "omitted_not_licensed"
        assert report["expansion_parameter"] is None
        # Sensitivity bookkeeping may still be present and capped.
        assert report["enhancement"] >= 1.0
        assert report["ue_over_e"] > ALR_ACCURACY_MAX_UE_OVER_E

    def test_algebraic_ok_but_accuracy_fails_yields_no_physical(self) -> None:
        # U_e=20 eV, choose T so E_kin ≈ 100 eV → U_e/E = 0.2 > 0.1.
        # E = 1.5 kT/e ⇒ T = E * e / (1.5 k) ≈ 7.74e5 K for E=100 eV.
        report = compute_screening_enhancement(
            temperature_k=7.741e5,
            material="palladium",
            screening_potential_ev=20.0,
        )
        assert report["assenbaum_applicable"] is True
        assert report["formula_claimed"] is True  # Lean algebraic parity
        assert report["accuracy_licensed"] is False
        assert report["approximation_license"] == APPROXIMATION_NOT_LICENSED
        assert report["physical_enhancement"] is None

    def test_deep_validity_emits_physical_with_expansion_parameter(self) -> None:
        # Absolute-numeric-gate anchor: Ue/E = 5e-3 at high energy.
        report = compute_screening_enhancement(
            temperature_k=1.0e10,
            material="palladium",
            screening_potential_ev=300.0,
        )
        assert report["accuracy_licensed"] is True
        assert report["approximation_license"] == APPROXIMATION_LICENSED
        assert report["physical_enhancement"] is not None
        assert report["physical_enhancement"] == pytest.approx(report["enhancement"])
        assert report["expansion_parameter"] == pytest.approx(report["ue_over_e"])
        assert "declared_approximation_relative_error" not in report
        assert report["ue_over_e"] <= ALR_ACCURACY_MAX_UE_OVER_E

    def test_unified_wrapper_value_is_identity_when_unlicensed(self) -> None:
        from app.physics_engine.unified_lenr_model.config import SimulationConfig
        from app.physics_engine.unified_lenr_model.screening import (
            calculate_electron_screening,
        )

        result = calculate_electron_screening(SimulationConfig(temperature=300.0))
        assert result.value == pytest.approx(1.0)
        params = result.parameters
        assert params["approximation_license"] == APPROXIMATION_NOT_LICENSED
        assert params["physical_enhancement"] is None
        assert params["sensitivity_enhancement"] is not None
        assert params["sensitivity_enhancement"] > 1.0

    def test_bubble_lattice_uses_identity_screening_when_unlicensed(self) -> None:
        from app.physics_engine.bubble_lattice_interaction import (
            BubbleLatticeInteraction,
            LatticeParameters,
        )

        model = BubbleLatticeInteraction(
            lattice_params=LatticeParameters(
                host_material="palladium", screening_potential=800.0
            )
        )
        breakdown = model._calculate_enhancement_breakdown(
            temperature=300.0,
            pressure=1.0e5,
            electric_field=0.0,
            compression=1.0,
        )
        assert breakdown["screening"] == pytest.approx(1.0)


class TestHonestyLocksUntouched:
    def test_open_obligations_and_lenr_proved_untouched(self) -> None:
        root = _repo_root()
        open_lean = (root / "formalization/lean/LenrFormal/OpenObligations.lean").read_text(
            encoding="utf-8"
        )
        for eq_id in (
            "EQ-OPEN-MEV-01",
            "EQ-OPEN-RAD-01",
            "EQ-OPEN-RATE-01",
            "EQ-OPEN-EC-01",
            "EQ-OPEN-YIELD-01",
        ):
            assert eq_id in open_lean
        crosswalk = (root / "formalization/lean/LenrFormal/PaperCrosswalk.lean").read_text(
            encoding="utf-8"
        )
        assert "theorem lenr_proved_false : lenrProved = false" in crosswalk

    def test_accuracy_ir_yaml_exists(self) -> None:
        path = _repo_root() / "formalization/ir/equations/EQ-ASSEN-ACC-01.yaml"
        text = path.read_text(encoding="utf-8")
        assert "EQ-ASSEN-ACC-01" in text
        assert "approximation_not_licensed" in text
        assert "LenrFormal.Assenbaum.accuracyLicensed" in text

    def test_claim_taxonomy_lists_accuracy_id(self) -> None:
        tax = (
            _repo_root() / "docs/FORMALIZATION/CLAIM_TAXONOMY.md"
        ).read_text(encoding="utf-8")
        assert "EQ-ASSEN-ACC-01" in tax

    def test_lean_accuracy_defs_present(self) -> None:
        lean = (
            _repo_root() / "formalization/lean/LenrFormal/Assenbaum.lean"
        ).read_text(encoding="utf-8")
        assert (
            "def accuracyLicensed (U_e E_kin : Nat) : Prop := 0 < E_kin ∧ 10 * U_e ≤ E_kin"
            in lean
        )
        assert "theorem not_accuracy_implies_no_physical_output" in lean
        assert "theorem algebraic_ok_accuracy_fails_example" in lean
        assert "theorem accuracy_licensed_implies_applicable" in lean
        assert "theorem zero_zero_physical_output_rejected" in lean
        assert "¬ physicalOutputLicensed 0 0" in lean
