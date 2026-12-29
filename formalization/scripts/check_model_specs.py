#!/usr/bin/env python3
"""Validate IR model specifications, dimensional rules, and declared gaps."""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Sequence

try:
    import yaml
except ImportError as exc:  # pragma: no cover - CLI reports this in main
    yaml = None
    _YAML_IMPORT_ERROR = exc
else:
    _YAML_IMPORT_ERROR = None

from si_units import UnitError, dimensions_agree, evaluate_expression, format_dim, parse_unit

ROOT = Path(__file__).resolve().parents[2]
IR_DIR = ROOT / "formalization" / "ir" / "equations"
GAP_DIR = ROOT / "formalization" / "ir" / "declared_gaps"
THEORY_DIR = (
    ROOT / "LENR_SIM_APP_v2" / "backend" / "app" / "physics_engine" / "theories"
)

FIDELITY = {"E1", "E2", "E3", "E4"}
PROVENANCE = {
    "Measured",
    "LiteratureSummary",
    "Synthetic",
    "Simulated",
    "Unknown",
}
SPEC_KEYS = (
    "equation",
    "symbols",
    "si_units",
    "valid_domain",
    "inputs",
    "outputs",
    "assumptions",
    "free_or_fitted_parameters",
    "lean_declaration",
    "python_code_symbols",
    "dimensional_rule",
)


def _load(path: Path) -> Any:
    if yaml is None:
        raise RuntimeError("PyYAML required (pip install pyyaml)") from _YAML_IMPORT_ERROR
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def _symbol_exists(path: Path, symbol: str) -> bool:
    text = path.read_text(encoding="utf-8")
    leaf = symbol.split(".")[-1]
    return (
        f"def {leaf}" in text
        or f"class {leaf}" in text
        or f"{leaf}:" in text
        or f"{leaf} =" in text
        or f"{leaf}=" in text
    )


def _input_units(spec: Mapping[str, Any], errors: List[str], display: str) -> Dict[str, str]:
    units: Dict[str, str] = {}
    for item in _as_list(spec.get("inputs")):
        if not isinstance(item, Mapping):
            errors.append(f"{display}: each input must be a mapping")
            continue
        name = item.get("name")
        unit = item.get("unit")
        provenance = item.get("provenance_class")
        if not isinstance(name, str) or not name:
            errors.append(f"{display}: input needs a name")
            continue
        if not isinstance(unit, str) or not unit:
            errors.append(f"{display}: input {name} needs a unit")
            continue
        if provenance not in PROVENANCE:
            errors.append(f"{display}: input {name} has invalid provenance_class {provenance!r}")
        try:
            parse_unit(unit)
        except UnitError as exc:
            errors.append(f"{display}: input {name}: {exc}")
        units[name] = unit
    return units


def check_dimensional_rule(
    spec: Mapping[str, Any],
    errors: List[str],
    display: str,
) -> None:
    rule = spec.get("dimensional_rule")
    if not isinstance(rule, Mapping):
        errors.append(f"{display}: dimensional_rule must be a mapping")
        return
    output_name = rule.get("output")
    expression = rule.get("expression")
    outputs = {
        item.get("name"): item
        for item in _as_list(spec.get("outputs"))
        if isinstance(item, Mapping)
    }
    if output_name not in outputs:
        errors.append(f"{display}: dimensional_rule output {output_name!r} is not declared")
        return
    output_unit = outputs[output_name].get("unit")
    if not isinstance(output_unit, str) or not output_unit:
        errors.append(f"{display}: output {output_name} needs a unit")
        return
    if not isinstance(expression, str) or not expression:
        errors.append(f"{display}: dimensional_rule needs an expression")
        return
    inputs = _input_units(spec, errors, display)
    try:
        derived = evaluate_expression(expression, inputs)
        declared = parse_unit(output_unit)
    except UnitError as exc:
        errors.append(f"{display}: {exc}")
        return
    if not dimensions_agree(derived, declared):
        errors.append(
            f"{display}: output {output_name} unit {output_unit!r} "
            f"({format_dim(declared)}) does not follow from {expression!r} "
            f"({format_dim(derived)})"
        )


def check_equation_row(path: Path, errors: List[str]) -> None:
    display = str(path.relative_to(ROOT))
    data = _load(path)
    if not isinstance(data, Mapping):
        errors.append(f"{display}: IR entry must be a mapping")
        return
    if data.get("fidelity_class") not in FIDELITY:
        errors.append(f"{display}: fidelity_class must be one of {sorted(FIDELITY)}")
    if not isinstance(data.get("family"), str) or not data.get("family"):
        errors.append(f"{display}: family must be a nonempty string")
    spec = data.get("model_spec")
    if not isinstance(spec, Mapping):
        errors.append(f"{display}: model_spec must be a mapping")
        return
    missing = [key for key in SPEC_KEYS if key not in spec]
    if missing:
        errors.append(f"{display}: model_spec missing {missing}")
        return
    if data.get("lean_decls") and spec.get("lean_declaration") != data.get("lean_decls"):
        errors.append(f"{display}: model_spec.lean_declaration must match lean_decls")
    symbols = _as_list(spec.get("python_code_symbols"))
    python_refs = [
        ref
        for ref in (data.get("code_refs") or [])
        if isinstance(ref, str) and ref.endswith(".py")
    ]
    if not symbols and python_refs and not data.get("paper_only"):
        errors.append(f"{display}: python_code_symbols must be nonempty when Python code_refs exist")
    for item in symbols:
        if not isinstance(item, Mapping):
            errors.append(f"{display}: python_code_symbols entries must be mappings")
            continue
        rel = item.get("path")
        symbol = item.get("symbol")
        if not isinstance(rel, str) or not isinstance(symbol, str):
            errors.append(f"{display}: python_code_symbols need path and symbol")
            continue
        target = ROOT / rel
        if not target.is_file():
            errors.append(f"{display}: python_code_symbols path missing: {rel}")
            continue
        if symbol in {"logger", "logging"}:
            errors.append(f"{display}: python_code_symbols must name the implementing symbol, not {symbol}")
        elif not _symbol_exists(target, symbol):
            errors.append(f"{display}: symbol {symbol!r} not found in {rel}")
    check_dimensional_rule(spec, errors, display)


def theory_ids() -> Dict[str, Path]:
    found: Dict[str, Path] = {}
    for path in sorted(THEORY_DIR.glob("*.py")):
        if path.name == "__init__.py":
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if stripped.startswith("return \"") and stripped.endswith("\""):
                theory_id = stripped[len("return \"") : -1]
                if theory_id.replace("_", "").isalnum():
                    found[theory_id] = path
                    break
    return found


def ir_mapped_theory_files() -> set[str]:
    mapped: set[str] = set()
    for path in IR_DIR.glob("*.yaml"):
        data = _load(path)
        if not isinstance(data, Mapping):
            continue
        for ref in data.get("code_refs") or []:
            if isinstance(ref, str) and "/theories/" in ref:
                mapped.add(Path(ref).name)
    return mapped


def check_declared_gaps(errors: List[str]) -> None:
    catalog_path = GAP_DIR / "catalog.yaml"
    if not catalog_path.is_file():
        errors.append(f"missing declared-gap catalog: {catalog_path.relative_to(ROOT)}")
        return
    catalog = _load(catalog_path)
    if not isinstance(catalog, Mapping):
        errors.append("declared_gaps/catalog.yaml must be a mapping")
        return
    entries = catalog.get("entries")
    if not isinstance(entries, list) or not entries:
        errors.append("declared_gaps/catalog.yaml needs a nonempty entries list")
        return
    mapped_files = ir_mapped_theory_files()
    expected = {
        theory_id
        for theory_id, path in theory_ids().items()
        if path.name not in mapped_files
    }
    seen: set[str] = set()
    for entry in entries:
        if not isinstance(entry, Mapping):
            errors.append("declared gap entry must be a mapping")
            continue
        theory_id = entry.get("theory_id") or entry.get("id")
        fidelity = entry.get("fidelity_class")
        if fidelity not in FIDELITY:
            errors.append(f"declared gap {theory_id!r}: invalid fidelity_class")
        if entry.get("kind") == "theory_module":
            if not isinstance(theory_id, str):
                errors.append("theory_module gap needs theory_id")
                continue
            seen.add(theory_id)
            source = entry.get("python_path")
            if not isinstance(source, str) or not (ROOT / source).is_file():
                errors.append(f"declared gap {theory_id}: python_path missing")
    missing = sorted(expected - seen)
    extra = sorted(seen - expected)
    if missing:
        errors.append(f"declared gaps missing unmapped theory modules: {missing}")
    if extra:
        errors.append(f"declared gaps list modules that already have an IR row: {extra}")


def collect_errors() -> List[str]:
    errors: List[str] = []
    if not IR_DIR.is_dir():
        return [f"missing {IR_DIR}"]
    for path in sorted(IR_DIR.glob("*.yaml")):
        check_equation_row(path, errors)
    check_declared_gaps(errors)
    return errors


def main() -> int:
    if yaml is None:
        print("ERROR: PyYAML required (pip install pyyaml)", file=sys.stderr)
        return 2
    errors = collect_errors()
    print(f"IR model specs: {len(list(IR_DIR.glob('*.yaml')))}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print("check_model_specs: FAIL")
        return 1
    print("check_model_specs: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
