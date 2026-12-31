"""Field-level provenance helpers for curated literature rows.

Every numeric field on a curated row is classified. Classification is not a
claim that the value was source-verified. Seed-scale and catalog placeholders
stay labelled. ``defect_density`` catalog fractions are unusable as m⁻³.
"""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from app.data.import_source import IMPORT_SOURCE_VALUES, parse_import_source

USABLE_FOR_VALUES = frozenset(
    {"scenario_input", "comparison_target", "discovery_eligible"}
)
UNCERTAINTY_STATUSES = frozenset(
    {"not_reported", "reported", "instrument_precision", "instrument_floor"}
)
PROVENANCE_FIELDS = (
    "import_source",
    "unit",
    "citation_key",
    "locator",
    "uncertainty",
    "uncertainty_status",
    "usable_for",
)

# Catalog seed fields that are not laboratory measurements.
_SEED_FIELDS = frozenset(
    {"enhancement_factor", "fusion_rate", "energy_output_kev", "created_at_offset_days"}
)
_UNITS = {
    "temperature_k": "K",
    "pressure_bar": "bar",
    "loading_ratio": "D/M or H/M",
    "defect_density": "1",
    "driving_frequency_khz": "kHz",
    "enhancement_factor": "1",
    "fusion_rate": "s^-1",
    "energy_output_kev": "keV",
    "excess_heat_watts": "W",
    "duration_seconds": "s",
    "sigma_Q_W": "W",
    "sigma_Q_statistical_W": "W",
    "sigma_Q_systematic_W": "W",
    "sigma_Q_instrument_floor_W": "W",
    "sigma_Q_relative_fraction": "1",
    "created_at_offset_days": "d",
}


def numeric_fields(value: Any, prefix: str = "") -> List[Tuple[str, float]]:
    """Return dotted numeric leaves. Booleans are not numeric fields."""
    found: List[Tuple[str, float]] = []
    if isinstance(value, Mapping):
        for key, item in value.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            found.extend(numeric_fields(item, path))
        return found
    if isinstance(value, list):
        for index, item in enumerate(value):
            found.extend(numeric_fields(item, f"{prefix}[{index}]"))
        return found
    if isinstance(value, bool) or value is None:
        return found
    if isinstance(value, (int, float)):
        found.append((prefix, float(value)))
    return found


def _leaf_name(path: str) -> str:
    return path.split(".")[-1].split("[")[0]


def classify_field(record: Mapping[str, Any], path: str, value: float) -> Dict[str, Any]:
    """Build one field_provenance entry from the current catalog row."""
    leaf = _leaf_name(path)
    citation_key = record.get("citation_key")
    unit = _UNITS.get(leaf, "1")
    import_source = "LiteratureSummary"
    locator = "catalog row; locator not recovered in this slice"
    usable_for: List[str] = ["scenario_input"]
    uncertainty_status = "not_reported"
    note = None

    if leaf in _SEED_FIELDS:
        import_source = "Synthetic"
        usable_for = []
        locator = "catalog seed; not a cited measurement"
    if leaf == "defect_density":
        import_source = "Unknown"
        usable_for = []
        unit = "1"
        locator = "catalog fraction; not a cited m^-3 or cm^-3 density"
        note = "unusable as unified defect_density (API unit is m^-3)"
    if path.startswith("results.") and leaf not in {"q_ex_w", "sigma_Q_W"}:
        import_source = "LiteratureSummary" if citation_key else "Unknown"
        usable_for = ["comparison_target"] if citation_key else []
    if leaf in {"q_ex_w", "excess_heat_watts", "sigma_Q_W"} and citation_key:
        import_source = "LiteratureSummary"
        usable_for = ["comparison_target"]
        locator = str(record.get("source") or locator)
    if record.get("literature_id") == "miles-1993" and leaf == "excess_heat_watts":
        import_source = "Synthetic"
        usable_for = []
        locator = "Miles module definition scale, not a single-run integral"
    if leaf.startswith("sigma_Q") and record.get("moe_provenance"):
        provenance = str(record.get("moe_provenance"))
        if provenance == "literature_reported":
            uncertainty_status = "reported"
        elif "instrument_precision" in provenance:
            uncertainty_status = "instrument_precision"
        elif "instrument_floor" in provenance:
            uncertainty_status = "instrument_floor"

    entry: Dict[str, Any] = {
        "import_source": import_source,
        "unit": unit,
        "citation_key": citation_key,
        "locator": locator,
        "uncertainty": None,
        "uncertainty_status": uncertainty_status,
        "usable_for": usable_for,
        "source_verified": False,
    }
    if note:
        entry["note"] = note
    return entry


def hydrate_record_provenance(record: Mapping[str, Any]) -> Dict[str, Any]:
    """Return a copy of ``record`` with study_id, import_source, and field_provenance."""
    out = dict(record)
    literature_id = str(out.get("literature_id") or "")
    out["study_id"] = study_id_for(out)
    out.setdefault("import_source", "LiteratureSummary")
    provenance = {}
    skip_roots = {"field_provenance"}
    for path, value in numeric_fields(
        {k: v for k, v in out.items() if k not in skip_roots}
    ):
        provenance[path] = classify_field(out, path, value)
    out["field_provenance"] = provenance
    if literature_id:
        out["engine_representability"] = engine_representability(out)
    return out


def study_id_for(record: Mapping[str, Any]) -> str:
    """One publication counts once. A mismatched citation key is not a study id."""
    doi = record.get("doi")
    if doi:
        return str(doi)
    literature_id = str(record.get("literature_id") or "")
    if literature_id.startswith("kasagi-"):
        return "10.70923/001c.163335"
    return literature_id


def engine_representability(record: Mapping[str, Any]) -> Dict[str, Any]:
    """State whether unified simulate can represent catalog loading and temperature."""
    loading = record.get("loading_ratio")
    temperature = record.get("temperature_k")
    notes: List[str] = []
    loading_ok = True
    temperature_ok = True
    if isinstance(loading, (int, float)) and not isinstance(loading, bool):
        if float(loading) > 2.0:
            loading_ok = False
            notes.append("unified loading_ratio max is 2.0")
        elif float(loading) > 1.0:
            notes.append(
                "unified loading_ratio allows up to 2.0; some legacy routes cap at 1.0"
            )
    if isinstance(temperature, (int, float)) and not isinstance(temperature, bool):
        if float(temperature) > 2000.0:
            temperature_ok = False
            notes.append("unified environmental temperature max is 2000 K")
    return {
        "loading_ratio_representable": loading_ok,
        "temperature_representable": temperature_ok,
        "notes": notes,
    }


def defect_density_for_persistence(record: Mapping[str, Any]) -> Optional[float]:
    """Do not seed a unitless catalog fraction into the m^-3 column."""
    provenance = record.get("field_provenance") or {}
    entry = provenance.get("defect_density") if isinstance(provenance, Mapping) else None
    if isinstance(entry, Mapping) and not (entry.get("usable_for") or []):
        return None
    raw = record.get("defect_density")
    if raw is None:
        return None
    try:
        return float(raw)
    except (TypeError, ValueError):
        return None


def validate_field_provenance(record: Mapping[str, Any]) -> None:
    provenance = record.get("field_provenance")
    if not isinstance(provenance, Mapping) or not provenance:
        raise ValueError(f"{record.get('literature_id')}: field_provenance missing")
    numeric_paths = {
        path
        for path, _value in numeric_fields(
            {k: v for k, v in record.items() if k != "field_provenance"}
        )
    }
    missing = sorted(numeric_paths - set(provenance))
    if missing:
        raise ValueError(f"{record.get('literature_id')}: unclassified fields {missing}")
    for path, entry in provenance.items():
        if not isinstance(entry, Mapping):
            raise ValueError(f"{path}: provenance entry must be an object")
        source = parse_import_source(entry.get("import_source"))
        if source is None or source.value not in IMPORT_SOURCE_VALUES:
            raise ValueError(f"{path}: invalid import_source")
        if not entry.get("unit"):
            raise ValueError(f"{path}: unit required")
        if entry.get("uncertainty_status") not in UNCERTAINTY_STATUSES:
            raise ValueError(f"{path}: uncertainty_status required")
        usable = entry.get("usable_for")
        if not isinstance(usable, list) or any(item not in USABLE_FOR_VALUES for item in usable):
            raise ValueError(f"{path}: usable_for invalid")


def classified_field_count(records: Sequence[Mapping[str, Any]]) -> int:
    return sum(len(row.get("field_provenance") or {}) for row in records)


__all__ = [
    "classified_field_count",
    "defect_density_for_persistence",
    "engine_representability",
    "hydrate_record_provenance",
    "numeric_fields",
    "study_id_for",
    "validate_field_provenance",
]
