"""Parse printed EQPET tokens and compare at printed precision.

The mismatch matcher used to require exact equality unless both sides were
floats. A printed NHFE token such as ``-2.59E+02`` is a string, so a computed
``-258.765`` eV was labelled a miss even though it agrees at printed precision
and inside the 2% band. Non-numeric strings stay exact-equality comparisons.
"""
from __future__ import annotations

import math
import re
from typing import Optional, Tuple

_PRINTED_NUMERIC_TOKEN = re.compile(
    r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$"
)
_SCI = re.compile(r"^([+-]?)(\d+)(?:\.(\d+))?[eE]([+-]?\d+)$")
_FIXED = re.compile(r"^([+-]?)(\d+)(?:\.(\d+))?$")
REL_TOL = 0.02


def parse_printed_numeric_token(value: object) -> Optional[float]:
    """Return the numeric value of a whole printed token, else ``None``."""
    if not isinstance(value, str):
        return None
    token = value.strip()
    if not token or _PRINTED_NUMERIC_TOKEN.fullmatch(token) is None:
        return None
    parsed = float(token)
    if not math.isfinite(parsed):
        return None
    return parsed


def _printed_format(token: str) -> Optional[Tuple[str, int]]:
    stripped = token.strip()
    sci = _SCI.fullmatch(stripped)
    if sci is not None:
        return ("sci", len(sci.group(3) or ""))
    fixed = _FIXED.fullmatch(stripped)
    if fixed is not None:
        return ("fixed", len(fixed.group(3) or ""))
    return None


def agrees_at_printed_precision(token: object, computed: object) -> bool:
    """True when ``computed`` rounds to the same printed token."""
    if not isinstance(token, str):
        return False
    if isinstance(computed, bool) or not isinstance(computed, (int, float)):
        return False
    parsed = parse_printed_numeric_token(token)
    spec = _printed_format(token)
    if parsed is None or spec is None:
        return False
    kind, decimals = spec
    computed_f = float(computed)
    if kind == "sci":
        return f"{computed_f:.{decimals}E}" == f"{parsed:.{decimals}E}"
    return f"{computed_f:.{decimals}f}" == f"{parsed:.{decimals}f}"


def _is_real_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def paper_computed_match(paper_value: object, computed: object) -> bool:
    """Match printed tokens at 2% or printed precision; keep true misses."""
    if isinstance(paper_value, float) and isinstance(computed, float):
        return math.isclose(paper_value, computed, rel_tol=REL_TOL, abs_tol=0.0)
    parsed = parse_printed_numeric_token(paper_value)
    if parsed is not None and _is_real_number(computed):
        computed_f = float(computed)
        if math.isclose(parsed, computed_f, rel_tol=REL_TOL, abs_tol=0.0):
            return True
        return agrees_at_printed_precision(paper_value, computed_f)
    return paper_value == computed
