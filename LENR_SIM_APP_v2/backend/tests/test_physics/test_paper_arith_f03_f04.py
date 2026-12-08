"""
MATH-03 / MATH-04 — independent paper-arithmetic fixtures (F03 / F04).

These tests intentionally do **not** import application physics modules.
Gold values come from SciPy physical constants + the paper's stated inputs,
matching the independent scientific review (2026-12-08) §3.1–§3.2 / §3.4.

F03: ideal homogeneous 3D Bose-gas T_c at n=1e28 m^-3, bare deuteron mass
     → ≈ 3.70 K (not 7.9 K). Label: ideal-gas comparator only — not a
     condensate claim for lattice deuterons.
F04: ideal parallel-plate Casimir force at A=1 µm², d=1 nm stays ≈ 1.30e-3 N;
     inverse geometries for |F|=1e-7 N are A≈7.69e-17 m² / d≈10.68 nm
     (not 7.7e-16 m² / 3.16 nm).
"""

from __future__ import annotations

import math

import pytest
from scipy.constants import c, hbar, k, physical_constants

pytestmark = [pytest.mark.physics, pytest.mark.unit]

# Paper-stated illustrative inputs (review §3.1 / §3.2).
N_M3 = 1.0e28
ZETA_3_2 = 2.612
AREA_M2 = 1.0e-12  # 1 µm²
SEP_M = 1.0e-9  # 1 nm
TARGET_FORCE_N = 1.0e-7

# Independent SciPy reference (not project code).
DEUTERON_MASS_KG = physical_constants["deuteron mass"][0]

# Relative tolerance for illustrative arithmetic (review recommends ~0.1%).
REL_TOL = 1.0e-3


def independent_ideal_bec_tc_k(
    *,
    n_m3: float = N_M3,
    mass_kg: float = DEUTERON_MASS_KG,
    zeta_3_2: float = ZETA_3_2,
) -> float:
    """Ideal Bose-gas T_c = 2πℏ²/(m k_B) × (n/ζ(3/2))^(2/3)."""
    return (2.0 * math.pi * hbar * hbar / (mass_kg * k)) * (n_m3 / zeta_3_2) ** (2.0 / 3.0)


def independent_ideal_casimir_force_n(
    *,
    area_m2: float = AREA_M2,
    separation_m: float = SEP_M,
) -> float:
    """Ideal T=0 perfectly conducting parallel-plate force magnitude (|F|)."""
    return (math.pi**2 * hbar * c * area_m2) / (240.0 * separation_m**4)


class TestMath03IdealBecTc:
    """MATH-03: stated-input ideal BEC T_c ≈ 3.70 K."""

    def test_ideal_bec_tc_is_about_3_70_k_not_7_9(self) -> None:
        tc_k = independent_ideal_bec_tc_k()
        assert tc_k == pytest.approx(3.7044, rel=REL_TOL)
        # Guard against the superseded manuscript evaluation (~7.9 K).
        assert tc_k < 4.0
        assert abs(tc_k - 7.9) / 7.9 > 0.4

    def test_paper_rounded_constants_also_yield_about_3_70_k(self) -> None:
        # Same formula with the manuscript's rounded ℏ, m_d, k_B literals.
        hbar_paper = 1.055e-34
        mass_paper = 3.344e-27
        k_paper = 1.381e-23
        tc_paper = (
            2.0
            * math.pi
            * hbar_paper
            * hbar_paper
            / (mass_paper * k_paper)
            * (N_M3 / ZETA_3_2) ** (2.0 / 3.0)
        )
        assert tc_paper == pytest.approx(3.70, rel=5.0e-3)

    def test_illustrative_multipliers_give_about_85_k_not_182_k(self) -> None:
        # Paper's speculative ×5 (mass) ×4.6 (density) arithmetic only.
        tc_eff = independent_ideal_bec_tc_k() * 5.0 * 4.6
        assert tc_eff == pytest.approx(85.2, rel=5.0e-3)
        assert abs(tc_eff - 182.0) / 182.0 > 0.4


class TestMath04CasimirInverseGeometry:
    """MATH-04: primary force stays; inverse A/d for 1e-7 N corrected."""

    def test_primary_plate_force_magnitude(self) -> None:
        force_n = independent_ideal_casimir_force_n()
        assert force_n == pytest.approx(1.3001258e-3, rel=REL_TOL)

    def test_inverse_area_at_fixed_1_nm(self) -> None:
        force_n = independent_ideal_casimir_force_n()
        area_for_target = AREA_M2 * (TARGET_FORCE_N / force_n)
        assert area_for_target == pytest.approx(7.69156e-17, rel=REL_TOL)
        # Superseded manuscript alternative was ~7.7e-16 m² (~10× too large).
        assert abs(area_for_target - 7.7e-16) / 7.7e-16 > 0.5

    def test_inverse_separation_at_fixed_1_um2(self) -> None:
        force_n = independent_ideal_casimir_force_n()
        sep_for_target = SEP_M * (force_n / TARGET_FORCE_N) ** 0.25
        assert sep_for_target == pytest.approx(10.6782e-9, rel=REL_TOL)
        # Superseded manuscript alternative was ~3.16 nm.
        assert abs(sep_for_target - 3.16e-9) / 3.16e-9 > 0.5
