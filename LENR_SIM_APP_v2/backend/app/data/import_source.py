"""F13 import provenance sum type — not an editable UI badge.

``Synthetic`` (and ``Simulated`` / ``Unknown``) are excluded from empirical
likelihood by construction. See ``authenticated_evidence`` for the signed
digest / calibration / unit attestation gate.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Mapping, Optional


class ImportSource(str, Enum):
    """Import provenance sum type (Review 02 §7.2)."""

    MEASURED = "Measured"
    LITERATURE_SUMMARY = "LiteratureSummary"
    SYNTHETIC = "Synthetic"
    SIMULATED = "Simulated"
    UNKNOWN = "Unknown"


EMPIRICAL_EXCLUDED_BY_CONSTRUCTION = frozenset(
    {
        ImportSource.SYNTHETIC,
        ImportSource.SIMULATED,
        ImportSource.UNKNOWN,
    }
)

IMPORT_SOURCE_VALUES = frozenset(member.value for member in ImportSource)

_ALIASES = {
    "measured": ImportSource.MEASURED,
    "literature_summary": ImportSource.LITERATURE_SUMMARY,
    "literaturesummary": ImportSource.LITERATURE_SUMMARY,
    "synthetic": ImportSource.SYNTHETIC,
    "simulated": ImportSource.SIMULATED,
    "unknown": ImportSource.UNKNOWN,
}


def parse_import_source(value: Any) -> Optional[ImportSource]:
    """Parse a sum-type token; return None when absent / blank / invalid."""
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        return ImportSource(text)
    except ValueError:
        return _ALIASES.get(text.lower().replace("-", "_").replace(" ", "_"))


def import_source_of(record: Mapping[str, Any]) -> Optional[ImportSource]:
    """Resolve ``import_source`` from top-level / results / parameters / observation."""
    for bag in (
        record,
        record.get("results") if isinstance(record.get("results"), Mapping) else {},
        record.get("results_json")
        if isinstance(record.get("results_json"), Mapping)
        else {},
        record.get("parameters")
        if isinstance(record.get("parameters"), Mapping)
        else {},
        record.get("parameters_json")
        if isinstance(record.get("parameters_json"), Mapping)
        else {},
        record.get("observation")
        if isinstance(record.get("observation"), Mapping)
        else {},
    ):
        if not isinstance(bag, Mapping):
            continue
        if "import_source" in bag:
            parsed = parse_import_source(bag.get("import_source"))
            if parsed is not None:
                return parsed
    return None


def excludes_from_empirical_likelihood_by_construction(
    source: Optional[ImportSource],
) -> bool:
    """True when the sum type alone bars empirical likelihood (Synthetic etc.)."""
    return source is not None and source in EMPIRICAL_EXCLUDED_BY_CONSTRUCTION
