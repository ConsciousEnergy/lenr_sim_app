"""Printed-token parse and printed-precision comparison for EQPET rows."""
from __future__ import annotations

import pytest

from app.physics_engine.eqpet_benchmark.printed_compare import (
    agrees_at_printed_precision,
    paper_computed_match,
    parse_printed_numeric_token,
)

pytestmark = pytest.mark.physics


def test_parse_printed_nhfe_scientific_token() -> None:
    assert parse_printed_numeric_token("-2.59E+02") == pytest.approx(-259.0)
    assert parse_printed_numeric_token("3.38E-02") == pytest.approx(0.0338)
    assert parse_printed_numeric_token("HPM=(1.059E-4)/mu") is None
    assert parse_printed_numeric_token("") is None
    assert parse_printed_numeric_token(None) is None


def test_printed_precision_accepts_unrounded_listing_evaluation() -> None:
    assert agrees_at_printed_precision("-2.59E+02", -258.7653688416714) is True
    assert agrees_at_printed_precision("-2.59E+02", -250.0) is False
    assert paper_computed_match("-2.59E+02", -258.7653688416714) is True
    assert paper_computed_match("-2.59E+02", -200.0) is False


def test_float_band_and_non_numeric_strings_keep_true_misses() -> None:
    assert paper_computed_match(-180.4, -180.38900523215284) is True
    assert paper_computed_match(0.0001059, 0.020900796428032175) is False
    assert paper_computed_match("HPM=(1.059E-4)/mu", 0.0209) is False
    assert paper_computed_match("-2.59E+02", "-2.59E+02") is True
