"""Load the equation-IR YAML subset without a third-party parser.

The backend Python 3.11 CI job does not install PyYAML. This loader covers
the IR documents checked by ``check_model_specs.py``.
"""
from __future__ import annotations

import re
from typing import Any, List, Optional, Tuple

_KEY = re.compile(r"^([^:#][^:]*?):(?:\s+(.*))?$")
_INT = re.compile(r"^[+-]?\d+$")
# PyYAML 1.1: decimals are floats; scientific form also needs a signed exponent.
_FLOAT = re.compile(r"^[+-]?(?:\d+\.\d*|\.\d+)(?:[eE][+-]\d+)?$")
_ESCAPES = {"n": "\n", "t": "\t", "r": "\r", '"': '"', "\\": "\\", "/": "/", " ": " "}


class IrYamlError(ValueError):
    """An IR YAML document uses a construct this loader does not accept."""


def load_ir_yaml(text: str) -> Any:
    lines = text.splitlines()
    if not lines:
        return None
    value, index = _parse_node(lines, 0, 0)
    index = _skip_blank(lines, index)
    if index != len(lines):
        raise IrYamlError(f"unexpected content at line {index + 1}")
    return value


def _skip_blank(lines: List[str], index: int) -> int:
    while index < len(lines) and not lines[index].strip():
        index += 1
    return index


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _is_item(stripped: str) -> bool:
    return stripped.startswith("- ") or stripped == "-"


def _parse_node(lines: List[str], index: int, min_indent: int) -> Tuple[Any, int]:
    index = _skip_blank(lines, index)
    if index >= len(lines) or _indent(lines[index]) < min_indent:
        return None, index
    indent = _indent(lines[index])
    if _is_item(lines[index].strip()):
        return _parse_list(lines, index, indent)
    return _parse_map(lines, index, indent)


def _parse_map(lines: List[str], index: int, indent: int) -> Tuple[dict, int]:
    mapping: dict = {}
    while True:
        index = _skip_blank(lines, index)
        if index >= len(lines) or _indent(lines[index]) < indent:
            break
        if _indent(lines[index]) > indent:
            raise IrYamlError(f"unexpected indent at line {index + 1}")
        stripped = lines[index].strip()
        if _is_item(stripped):
            break
        key, raw = _split_key(stripped, index)
        mapping[key], index = _parse_value(lines, index + 1, indent, raw)
    return mapping, index


def _parse_list(lines: List[str], index: int, indent: int) -> Tuple[list, int]:
    items: list = []
    while True:
        index = _skip_blank(lines, index)
        if index >= len(lines) or _indent(lines[index]) < indent:
            break
        if _indent(lines[index]) > indent:
            raise IrYamlError(f"unexpected indent at line {index + 1}")
        stripped = lines[index].strip()
        if not _is_item(stripped):
            break
        raw = "" if stripped == "-" else stripped[2:]
        index += 1
        if raw == "":
            value, index = _parse_node(lines, index, indent + 1)
        elif _looks_like_map_entry(raw):
            key, rest = _split_key(raw, index - 1)
            item = {}
            item[key], index = _parse_value(lines, index, indent + 2, rest)
            rest_map, index = _parse_map(lines, index, indent + 2)
            item.update(rest_map)
            value = item
        else:
            value, index = _parse_scalar_value(lines, index, indent, raw)
        items.append(value)
    return items, index


def _parse_value(lines: List[str], index: int, indent: int, raw: str) -> Tuple[Any, int]:
    if raw == "":
        return _parse_child(lines, index, indent)
    if raw in {">", ">-"}:
        return _parse_folded(lines, index, indent, raw)
    return _parse_scalar_value(lines, index, indent, raw)


def _parse_child(lines: List[str], index: int, indent: int) -> Tuple[Any, int]:
    index = _skip_blank(lines, index)
    if index >= len(lines):
        return None, index
    next_indent = _indent(lines[index])
    is_list = _is_item(lines[index].strip())
    if next_indent < indent or (next_indent == indent and not is_list):
        return None, index
    if next_indent == indent and is_list:
        return _parse_list(lines, index, indent)
    return _parse_node(lines, index, next_indent)


def _parse_scalar_value(
    lines: List[str], index: int, indent: int, raw: str
) -> Tuple[Any, int]:
    if raw[:1] in {"'", '"'}:
        text, index = _consume_quoted(lines, index, indent, raw)
        return text, index
    parts = [raw]
    while True:
        nxt = _skip_blank(lines, index)
        if nxt >= len(lines) or _indent(lines[nxt]) <= indent:
            break
        stripped = lines[nxt].strip()
        if _is_item(stripped) or _looks_like_map_entry(stripped):
            break
        parts.append(stripped)
        index = nxt + 1
    return _typed_plain(" ".join(parts)), index


def _consume_quoted(
    lines: List[str], index: int, indent: int, raw: str
) -> Tuple[str, int]:
    quote = raw[0]
    parts = [raw]
    while not _quoted_closed(" ".join(parts), quote):
        nxt = _skip_blank(lines, index)
        if nxt >= len(lines) or _indent(lines[nxt]) <= indent:
            raise IrYamlError("unterminated quoted scalar")
        parts.append(lines[nxt].strip())
        index = nxt + 1
    return _unquote(" ".join(part.strip() for part in parts), quote), index


def _quoted_closed(text: str, quote: str) -> bool:
    if not text.startswith(quote):
        return False
    index = 1
    while index < len(text):
        char = text[index]
        if quote == "'" and char == "'":
            if index + 1 < len(text) and text[index + 1] == "'":
                index += 2
                continue
            return index == len(text) - 1
        if quote == '"' and char == "\\":
            index += 2
            continue
        if char == quote:
            return True
        index += 1
    return False


def _parse_folded(
    lines: List[str], index: int, indent: int, style: str
) -> Tuple[str, int]:
    collected: List[str] = []
    content_indent: Optional[int] = None
    while index < len(lines):
        line = lines[index]
        if not line.strip():
            collected.append("")
            index += 1
            continue
        current = _indent(line)
        if current <= indent:
            break
        if content_indent is None:
            content_indent = current
        collected.append(line[content_indent:])
        index += 1
    while collected and collected[-1] == "":
        collected.pop()
    text = " ".join(part for part in collected if part != "")
    if not style.endswith("-") and text:
        text += "\n"
    return text, index


def _looks_like_map_entry(stripped: str) -> bool:
    return stripped[:1] not in {"'", '"'} and _KEY.match(stripped) is not None


def _split_key(stripped: str, index: int) -> Tuple[str, str]:
    match = _KEY.match(stripped)
    if match is None or not match.group(1).strip():
        raise IrYamlError(f"expected key at line {index + 1}")
    raw = "" if match.group(2) is None else match.group(2).strip()
    return match.group(1).strip(), raw


def _typed_plain(raw: str) -> Any:
    if raw == "[]":
        return []
    if raw == "{}":
        return {}
    if raw in {"null", "Null", "NULL", "~"}:
        return None
    if raw in {"true", "True", "TRUE"}:
        return True
    if raw in {"false", "False", "FALSE"}:
        return False
    if _INT.match(raw):
        return int(raw)
    if _FLOAT.match(raw):
        return float(raw)
    return raw


def _unquote(raw: str, quote: str) -> str:
    if len(raw) < 2 or raw[0] != quote or raw[-1] != quote:
        raise IrYamlError(f"unterminated quoted scalar: {raw!r}")
    body = raw[1:-1]
    if quote == "'":
        return body.replace("''", "'")
    out: List[str] = []
    index = 0
    while index < len(body):
        if body[index] != "\\":
            out.append(body[index])
            index += 1
            continue
        index += 1
        if index >= len(body) or body[index] not in _ESCAPES:
            raise IrYamlError("unsupported escape in quoted scalar")
        out.append(_ESCAPES[body[index]])
        index += 1
    return "".join(out)
