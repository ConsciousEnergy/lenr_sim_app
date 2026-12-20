"""Solver-specific validity labels stay additive and do not retune hydro."""

import pytest

from app.physics_engine.bubble_lattice_interaction import BubbleParameters
from app.physics_engine.collapse_extrema_readout import validity_at_peak_mach
from app.physics_engine.solver_gas_labels import attach_solver_gas_labels

pytestmark = pytest.mark.physics


def test_default_bubble_fill_stays_deuterium() -> None:
    params = BubbleParameters()
    assert params.gas_type == "deuterium"
    assert params.polytropic_index == pytest.approx(1.399)
    assert params.driving_pressure == pytest.approx(1.5e5)


def test_km_band_differs_from_rp_style_compressibility_regime() -> None:
    rp = validity_at_peak_mach("rayleigh_plesset", 0.219)
    km = validity_at_peak_mach("keller_miksis", 0.332)
    assert rp["regime"] == "rp_outside_validity"
    assert km["regime"] == "km_marginal"
    assert km["within_validity"] is True


def test_attach_labels_does_not_switch_gas_type_or_regime_field() -> None:
    params = BubbleParameters()
    report = {
        "mode": "keller_miksis",
        "peak_mach": 0.332,
        "compressibility_regime": "compressibility_significant",
    }
    labelled = attach_solver_gas_labels(report, params, "keller_miksis")
    assert labelled["compressibility_regime"] == "compressibility_significant"
    assert labelled["gas_type"] == "deuterium"
    assert labelled["solver_that_ran"] == "keller_miksis"
    assert labelled["solver_validity"]["regime"] == "km_marginal"
    assert params.gas_type == "deuterium"
