"""SI dimension algebra for IR model-spec unit checks.

Dimensions are 7-tuples of SI base exponents
``(m, kg, s, A, K, mol, cd)``. Energy units such as eV share the joule
dimension. A leading ``dimensionless`` token is treated as 1.
"""
from __future__ import annotations

import re
from typing import Dict, Iterable, Mapping, Tuple

Dim = Tuple[int, int, int, int, int, int, int]
DIMLESS: Dim = (0, 0, 0, 0, 0, 0, 0)

_BASE: Dict[str, Dim] = {
    "1": DIMLESS,
    "dimensionless": DIMLESS,
    "m": (1, 0, 0, 0, 0, 0, 0),
    "kg": (0, 1, 0, 0, 0, 0, 0),
    "s": (0, 0, 1, 0, 0, 0, 0),
    "A": (0, 0, 0, 1, 0, 0, 0),
    "K": (0, 0, 0, 0, 1, 0, 0),
    "mol": (0, 0, 0, 0, 0, 1, 0),
    "cd": (0, 0, 0, 0, 0, 0, 1),
    "fm": (1, 0, 0, 0, 0, 0, 0),
    "pm": (1, 0, 0, 0, 0, 0, 0),
    "nm": (1, 0, 0, 0, 0, 0, 0),
    "N": (1, 1, -2, 0, 0, 0, 0),
    "J": (2, 1, -2, 0, 0, 0, 0),
    "W": (2, 1, -3, 0, 0, 0, 0),
    "Pa": (-1, 1, -2, 0, 0, 0, 0),
    "Hz": (0, 0, -1, 0, 0, 0, 0),
    "V": (2, 1, -3, -1, 0, 0, 0),
    "C": (0, 0, 1, 1, 0, 0, 0),
    "F": (-2, -1, 4, 2, 0, 0, 0),
    "eV": (2, 1, -2, 0, 0, 0, 0),
    "keV": (2, 1, -2, 0, 0, 0, 0),
    "MeV": (2, 1, -2, 0, 0, 0, 0),
    "GeV": (2, 1, -2, 0, 0, 0, 0),
    "bar": (-1, 1, -2, 0, 0, 0, 0),
}

_TOKEN = re.compile(
    r"\s*("
    r"\*\*|[\*\^/()]|"
    r"[A-Za-z][A-Za-z0-9_]*|"
    r"-?\d+"
    r")"
)


class UnitError(ValueError):
    """A unit string or dimensional expression cannot be evaluated."""


def _add(left: Dim, right: Dim, sign: int = 1) -> Dim:
    return tuple(a + sign * b for a, b in zip(left, right))  # type: ignore[return-value]


def _scale(dim: Dim, power: int) -> Dim:
    return tuple(power * item for item in dim)  # type: ignore[return-value]


def parse_unit(text: str) -> Dim:
    """Parse a unit string such as ``m^2``, ``s^{-1}``, or ``V/m``."""
    raw = (text or "").strip()
    if not raw or raw.lower().startswith("dimensionless"):
        return DIMLESS
    cleaned = (
        raw.replace("^{-", "^-")
        .replace("}", "")
        .replace("{", "")
        .replace("−", "-")
    )
    tokens = _TOKEN.findall(cleaned)
    if not tokens:
        raise UnitError(f"empty unit expression: {text!r}")
    index = 0

    def peek() -> str | None:
        return tokens[index] if index < len(tokens) else None

    def take() -> str:
        nonlocal index
        if index >= len(tokens):
            raise UnitError(f"unexpected end of unit {text!r}")
        token = tokens[index]
        index += 1
        return token

    def parse_power() -> int:
        if peek() in {"^", "**"}:
            take()
            sign = 1
            if peek() == "-":
                take()
                sign = -1
            token = take()
            if not re.fullmatch(r"-?\d+", token):
                raise UnitError(f"unit power must be an integer in {text!r}")
            return sign * int(token)
        return 1

    def parse_atom() -> Dim:
        token = take()
        if token == "(":
            value = parse_expr()
            if take() != ")":
                raise UnitError(f"unbalanced parentheses in {text!r}")
            return _scale(value, parse_power())
        if token not in _BASE:
            raise UnitError(f"unknown unit {token!r} in {text!r}")
        return _scale(_BASE[token], parse_power())

    def parse_expr() -> Dim:
        value = parse_atom()
        while True:
            token = peek()
            if token in {"*", "/"}:
                op = take()
                rhs = parse_atom()
                value = _add(value, rhs, 1 if op == "*" else -1)
                continue
            if token is not None and token not in {")", "^", "**"}:
                rhs = parse_atom()
                value = _add(value, rhs, 1)
                continue
            break
        return value

    result = parse_expr()
    if index != len(tokens):
        raise UnitError(f"trailing tokens in unit {text!r}: {tokens[index:]}")
    return result


def evaluate_expression(expression: str, symbols: Mapping[str, str]) -> Dim:
    """Evaluate a dimensional expression whose names are input symbols."""
    raw = (expression or "").strip() or "1"
    tokens = _TOKEN.findall(raw.replace("**", "^"))
    if not tokens:
        raise UnitError(f"empty dimensional expression: {expression!r}")
    index = 0

    def peek() -> str | None:
        return tokens[index] if index < len(tokens) else None

    def take() -> str:
        nonlocal index
        token = tokens[index]
        index += 1
        return token

    def parse_power() -> int:
        if peek() in {"^", "**"}:
            take()
            token = take()
            if not re.fullmatch(r"-?\d+", token):
                raise UnitError(f"expression power must be an integer in {expression!r}")
            return int(token)
        return 1

    def parse_atom() -> Dim:
        token = take()
        if token == "(":
            value = parse_expr()
            if take() != ")":
                raise UnitError(f"unbalanced parentheses in {expression!r}")
            return _scale(value, parse_power())
        if re.fullmatch(r"-?\d+", token):
            return DIMLESS
        if token in symbols:
            return _scale(parse_unit(symbols[token]), parse_power())
        if token in _BASE:
            return _scale(_BASE[token], parse_power())
        raise UnitError(f"unknown symbol {token!r} in {expression!r}")

    def parse_expr() -> Dim:
        value = parse_atom()
        while peek() in {"*", "/"}:
            op = take()
            rhs = parse_atom()
            value = _add(value, rhs, 1 if op == "*" else -1)
        return value

    result = parse_expr()
    if index != len(tokens):
        raise UnitError(f"trailing tokens in {expression!r}: {tokens[index:]}")
    return result


def dimensions_agree(left: Dim, right: Dim) -> bool:
    return left == right


def format_dim(dim: Iterable[int]) -> str:
    names = ("m", "kg", "s", "A", "K", "mol", "cd")
    parts = [f"{name}^{power}" for name, power in zip(names, dim) if power]
    return "1" if not parts else " ".join(parts)
