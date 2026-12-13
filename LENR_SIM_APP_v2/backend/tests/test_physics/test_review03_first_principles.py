"""Review 03 P0 independent fixtures: the reference side checks itself.

Each test recomputes a Review 03 acceptance number from CODATA constants via
``review03_reference_values`` (no ``app`` imports) and checks it against the
value quoted in the report. Implementation comparisons live in
``test_review03_implementation_gates``.
"""

from __future__ import annotations

import ast
import math
from pathlib import Path

import pytest

from tests.test_physics import review03_reference_values as ref

pytestmark = pytest.mark.physics

_ETA_PAIRS = {
    "p+p": dict(z1=1, z2=1, m1_kg=ref.M_P, m2_kg=ref.M_P),
    "D+D": dict(z1=1, z2=1, m1_kg=ref.M_D, m2_kg=ref.M_D),
    "p+Ni58": dict(z1=1, z2=28, m1_kg=ref.M_P, m2_kg=ref.M_NI58),
}


def test_reference_module_imports_no_implementation() -> None:
    tree = ast.parse(Path(ref.__file__).read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        if isinstance(node, ast.ImportFrom):
            imported.add((node.module or "").split(".")[0])
    assert imported <= {"__future__", "math", "typing", "scipy"}, imported


@pytest.mark.parametrize("pair", sorted(_ETA_PAIRS))
def test_sommerfeld_eta_at_0266_ev(pair: str) -> None:
    eta = ref.sommerfeld_eta(0.266, **_ETA_PAIRS[pair])
    expected = ref.ETA_AT_0266_EV[pair]
    # Report quotes "about" 217 / 307 and 8,500 (two significant figures);
    # deuteron nuclear mass gives 306.4, the engine's 2.014 u gives 306.4 too.
    assert eta == pytest.approx(expected, rel=5e-3 if pair != "p+Ni58" else 1e-2)


def test_reduced_mass_and_eta_symmetric_under_species_exchange() -> None:
    assert ref.reduced_mass_kg(ref.M_P, ref.M_D) == ref.reduced_mass_kg(ref.M_D, ref.M_P)
    assert ref.reduced_mass_kg(ref.M_D, ref.M_D) == pytest.approx(ref.M_D / 2, rel=1e-15)
    forward = ref.sommerfeld_eta(1.0, z1=1, z2=28, m1_kg=ref.M_P, m2_kg=ref.M_NI58)
    reverse = ref.sommerfeld_eta(1.0, z1=28, z2=1, m1_kg=ref.M_NI58, m2_kg=ref.M_P)
    assert forward == pytest.approx(reverse, rel=1e-15)


def test_pair_density_kronecker_delta_and_zero_population() -> None:
    n = 6.0e28
    assert ref.pair_density(n, n, identical=True) == pytest.approx(0.5 * n**2)
    assert ref.pair_density(n, n, identical=False) == pytest.approx(n**2)
    assert ref.pair_density(n, 0.0, identical=False) == 0.0


def test_fcc_pd_site_density_cross_checked_against_bulk_density() -> None:
    n_fcc = ref.fcc_site_density(ref.PD_LATTICE_CONSTANT_M)
    n_bulk = ref.molar_number_density(ref.PD_DENSITY_KG_M3, ref.PD_MOLAR_MASS_KG_MOL)
    assert n_fcc == pytest.approx(ref.PD_FCC_SITE_DENSITY_M3, rel=1e-4)
    # Rounded a = 3.89 Å vs handbook ρ: agreement to ~0.2 %, far inside the 46× gap.
    assert n_fcc == pytest.approx(n_bulk, rel=5e-3)


def test_quoted_pd_density_gap_is_reproduced() -> None:
    n_fcc = ref.fcc_site_density(ref.PD_LATTICE_CONSTANT_M)
    n_engine = ref.PD_ENGINE_ELECTRON_DENSITY_M3 / ref.PD_ATOMIC_NUMBER
    assert n_engine == pytest.approx(1.4783e27, rel=1e-4)
    assert n_fcc / n_engine == pytest.approx(ref.PD_DENSITY_GAP["density"], rel=1e-2)
    assert (n_fcc / n_engine) ** 2 == pytest.approx(ref.PD_DENSITY_GAP["n_squared"], rel=1e-3)


def test_ulm_threshold_is_total_mass_ratio_not_added_mass() -> None:
    beta0 = ref.ulm_threshold_ratio()
    # abs 1e-6 spans CODATA 2018 and 2022 (scipy releases differ at 1e-7).
    assert beta0 == pytest.approx(ref.ULM_THRESHOLD_RATIO, abs=1e-6)
    assert beta0 + 1.0 == pytest.approx(ref.REJECTED_THRESHOLD_RATIO, abs=1e-6)
    deficit_mev = (ref.M_N - ref.M_P - ref.M_E) * ref.const.c**2 / ref.const.e / 1e6
    assert deficit_mev == pytest.approx(0.782, abs=1e-3)


@pytest.mark.parametrize(
    ("beta", "sufficient"),
    [
        (ref.ULM_THRESHOLD_RATIO - 1e-5, False),
        (ref.ulm_threshold_ratio(), True),
        (ref.ULM_THRESHOLD_RATIO + 1e-5, True),
        (3.0, True),
    ],
    ids=["below", "at", "above", "beta_3"],
)
def test_ulm_mass_sufficient_boundary(beta: float, sufficient: bool) -> None:
    assert ref.ulm_mass_sufficient(beta) is sufficient


@pytest.mark.parametrize(("u_e", "energy"), ref.UE_E_BOUNDARY_SET)
def test_ue_over_e_boundary_set(u_e: float, energy: float) -> None:
    x = u_e / energy
    expected = x <= ref.UE_OVER_E_CEILING
    assert ref.ue_over_e_licensed(u_e, energy) is expected


def test_ue_over_e_boundary_set_hits_each_named_point_at_three_eta() -> None:
    ratios = {round(u / e, 12) for u, e in ref.UE_E_BOUNDARY_SET}
    assert ratios == {0.0, 0.099, 0.1, 0.1000000001}
    assert sum(1 for u, e in ref.UE_E_BOUNDARY_SET if u / e == 0.1) == 3
    assert sum(1 for u, e in ref.UE_E_BOUNDARY_SET if u / e > 0.1) == 3
    etas = {
        round(ref.sommerfeld_eta(e, z1=1, z2=1, m1_kg=ref.M_D, m2_kg=ref.M_D), 6)
        for _, e in ref.UE_E_BOUNDARY_SET
    }
    assert len(etas) == 3


@pytest.mark.parametrize(
    ("u_e", "energy"),
    [(-1.0, 100.0), (1.0, 0.0), (1.0, -5.0), (math.nan, 100.0), (1.0, math.inf)],
)
def test_ue_over_e_rejects_negative_zero_and_nonfinite(u_e: float, energy: float) -> None:
    assert ref.ue_over_e_licensed(u_e, energy) is False


@pytest.mark.parametrize("mass_kg", [ref.M_D, 2.014 * ref.const.u], ids=["m_d", "2.014u"])
def test_truncation_probe_at_x_0099(mass_kg: float) -> None:
    probe = ref.TRUNCATION_PROBE
    eta = ref.sommerfeld_eta(probe["energy_ev"], z1=1, z2=1, m1_kg=mass_kg, m2_kg=mass_kg)
    x = probe["u_e_ev"] / probe["energy_ev"]
    value = ref.truncation_relative_difference(eta, x)
    assert value == pytest.approx(probe["value"], abs=2e-4)
    assert value > x  # U_e/E is an expansion parameter, not an error bound


@pytest.mark.parametrize(("eta", "expected"), sorted(ref.LOG10_PENETRATION.items()))
def test_log10_penetration_preserved_below_float_underflow(eta: float, expected: float) -> None:
    value = ref.log10_gamow_penetration(eta)
    assert value == pytest.approx(expected, abs=0.5)
    assert math.exp(-2.0 * math.pi * eta) == 0.0  # why the log must be carried


def test_dd_he4_q_in_joules() -> None:
    assert ref.q_joules(ref.DD_HE4_Q_MEV) == pytest.approx(ref.DD_HE4_Q_J, rel=1e-4)


@pytest.mark.parametrize(("power_w", "events_s", "he4_day"), ref.SECTION4_ROWS)
def test_section4_required_rate_rows(power_w: float, events_s: float, he4_day: float) -> None:
    rate = ref.required_event_rate(
        power_w, deposited_fraction=1.0, q_j=ref.q_joules(ref.DD_HE4_Q_MEV)
    )
    assert rate == pytest.approx(events_s, rel=5e-3)
    assert rate * ref.SECONDS_PER_DAY == pytest.approx(he4_day, rel=5e-3)


def test_partial_deposition_scales_inversely_and_requires_positive_fraction() -> None:
    q_j = ref.q_joules(ref.DD_HE4_Q_MEV)
    full = ref.required_event_rate(1.0, deposited_fraction=1.0, q_j=q_j)
    assert ref.required_event_rate(1.0, deposited_fraction=0.25, q_j=q_j) == pytest.approx(4 * full)
    for bad in (0.0, -0.1, 1.5):
        with pytest.raises(ValueError):
            ref.required_event_rate(1.0, deposited_fraction=bad, q_j=q_j)
