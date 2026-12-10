"""Typed observation / origin helpers for honesty-safe numeric evidence.

R2-03: synthetic no-drive placeholders must not enter measured aggregates.
A numeric ``0.0`` is information; ``not_measured`` / typed null is different.

F13: ``ImportSource.Synthetic`` (and Simulated/Unknown) are excluded from
empirical likelihood by construction via ``authenticated_evidence``.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Mapping, Optional

from app.data.import_source import (
    ImportSource,
    excludes_from_empirical_likelihood_by_construction,
    import_source_of,
)

RECORD_KIND_SYNTHETIC_NULL = "synthetic_null_contract"
OBSERVATION_STATUS_NOT_MEASURED = "not_measured"
OBSERVABLE_EXCESS_HEAT = "excess_heat"


def _as_mapping(value: Any) -> Dict[str, Any]:
    return dict(value) if isinstance(value, Mapping) else {}


def observation_block(record: Mapping[str, Any]) -> Dict[str, Any]:
    """Return the typed observation envelope from a corpus / pack / ORM-like row."""
    top = _as_mapping(record.get("observation"))
    if top:
        return top
    results = _as_mapping(record.get("results") or record.get("results_json"))
    nested = _as_mapping(results.get("observation"))
    if nested:
        return nested
    params = _as_mapping(record.get("parameters") or record.get("parameters_json"))
    return _as_mapping(params.get("observation"))


def record_kind(record: Mapping[str, Any]) -> Optional[str]:
    top = record.get("record_kind")
    if top:
        return str(top)
    results = _as_mapping(record.get("results") or record.get("results_json"))
    nested = results.get("record_kind")
    if nested:
        return str(nested)
    params = _as_mapping(record.get("parameters") or record.get("parameters_json"))
    nested_params = params.get("record_kind")
    return str(nested_params) if nested_params else None


def _explicit_usable_flag(record: Mapping[str, Any]) -> Optional[bool]:
    """Return explicit usable flag when set; ignore missing / JSON-null."""
    if "usable_for_empirical_likelihood" in record:
        raw = record.get("usable_for_empirical_likelihood")
        if raw is not None:
            return bool(raw)
    results = _as_mapping(record.get("results") or record.get("results_json"))
    if "usable_for_empirical_likelihood" in results:
        raw = results.get("usable_for_empirical_likelihood")
        if raw is not None:
            return bool(raw)
    params = _as_mapping(record.get("parameters") or record.get("parameters_json"))
    if "usable_for_empirical_likelihood" in params:
        raw = params.get("usable_for_empirical_likelihood")
        if raw is not None:
            return bool(raw)
    return None


def usable_for_empirical_likelihood(record: Mapping[str, Any]) -> bool:
    """False when the row is explicitly barred from empirical likelihood / measured Q.

    F13: ``ImportSource.Synthetic`` / ``Simulated`` / ``Unknown`` are excluded
    **by construction** — an explicit ``usable_for_empirical_likelihood: true``
    cannot override the sum type.
    """
    source = import_source_of(record)
    if excludes_from_empirical_likelihood_by_construction(source):
        return False
    # Synthetic null contract without an import_source stamp still bars use.
    if record_kind(record) == RECORD_KIND_SYNTHETIC_NULL:
        return False
    if source is None and record_kind(record) is None:
        # Legacy rows: honour explicit flag, else default usable unless typed null.
        pass
    explicit = _explicit_usable_flag(record)
    if explicit is not None:
        return explicit
    obs = observation_block(record)
    if (
        obs.get("observable") == OBSERVABLE_EXCESS_HEAT
        and str(obs.get("status") or "") == OBSERVATION_STATUS_NOT_MEASURED
    ):
        return False
    return True


def is_not_measured_excess_heat(record: Mapping[str, Any]) -> bool:
    """True when excess heat is explicitly typed not_measured (or synthetic null)."""
    if not usable_for_empirical_likelihood(record):
        obs = observation_block(record)
        if not obs and record_kind(record) == RECORD_KIND_SYNTHETIC_NULL:
            return True
        if str(obs.get("status") or "") == OBSERVATION_STATUS_NOT_MEASURED:
            return True
        if record_kind(record) == RECORD_KIND_SYNTHETIC_NULL:
            return True
    obs = observation_block(record)
    return (
        obs.get("observable") == OBSERVABLE_EXCESS_HEAT
        and str(obs.get("status") or "") == OBSERVATION_STATUS_NOT_MEASURED
    )


def observation_value_w(record: Mapping[str, Any]) -> Optional[float]:
    """Typed observation value_W (None when not_measured / missing)."""
    obs = observation_block(record)
    if not obs:
        return None
    raw = obs.get("value_W")
    if raw is None:
        return None
    try:
        number = float(raw)
    except (TypeError, ValueError):
        return None
    if number != number:  # NaN
        return None
    return number


def model_expectation_value_w(record: Mapping[str, Any]) -> Optional[float]:
    """Model expectation value_W (may be 0.0) — never a measured null."""
    top = _as_mapping(record.get("model_expectation"))
    results = _as_mapping(record.get("results") or record.get("results_json"))
    nested = _as_mapping(results.get("model_expectation"))
    bag = top or nested
    raw = bag.get("value_W")
    if raw is None:
        return None
    try:
        return float(raw)
    except (TypeError, ValueError):
        return None


def excess_heat_for_persistence(record: Mapping[str, Any]) -> Optional[float]:
    """SQL / pack excess_heat_watts: None for not_measured; never invent 0.0."""
    if is_not_measured_excess_heat(record):
        return None
    if "excess_heat_watts" not in record and observation_block(record):
        return observation_value_w(record)
    raw = record.get("excess_heat_watts")
    if raw is None:
        return None
    try:
        return float(raw)
    except (TypeError, ValueError):
        return None


def measured_excess_heat_watts(record: Mapping[str, Any]) -> Optional[float]:
    """Measured calorimetric Q only — excludes not_measured / synthetic nulls."""
    if is_not_measured_excess_heat(record) or not usable_for_empirical_likelihood(
        record
    ):
        return None
    obs = observation_block(record)
    if obs and str(obs.get("status") or "") == OBSERVATION_STATUS_NOT_MEASURED:
        return None
    if obs and obs.get("observable") == OBSERVABLE_EXCESS_HEAT:
        return observation_value_w(record)
    raw = record.get("excess_heat_watts")
    if raw is None:
        return None
    try:
        return float(raw)
    except (TypeError, ValueError):
        return None


def measured_excess_heat_values(
    records: Iterable[Mapping[str, Any]],
) -> List[float]:
    """Collect measured excess-heat watts; exclude typed nulls / synthetic placeholders."""
    values: List[float] = []
    for row in records:
        measured = measured_excess_heat_watts(row)
        if measured is not None:
            values.append(measured)
    return values


def stamp_typed_null_fields(record: Mapping[str, Any]) -> Dict[str, Any]:
    """Copy typed-null honesty fields onto a pack / API row (additive)."""
    out: Dict[str, Any] = {}
    kind = record_kind(record)
    if kind:
        out["record_kind"] = kind
    source = import_source_of(record)
    if source is not None:
        out["import_source"] = source.value
    elif kind == RECORD_KIND_SYNTHETIC_NULL:
        out["import_source"] = ImportSource.SYNTHETIC.value
    if (
        "usable_for_empirical_likelihood" in record
        or kind == RECORD_KIND_SYNTHETIC_NULL
        or source is not None
    ):
        out["usable_for_empirical_likelihood"] = usable_for_empirical_likelihood(record)
    obs = observation_block(record)
    if obs:
        out["observation"] = dict(obs)
    expectation = _as_mapping(record.get("model_expectation"))
    if not expectation:
        results = _as_mapping(record.get("results") or record.get("results_json"))
        expectation = _as_mapping(results.get("model_expectation"))
    if expectation:
        out["model_expectation"] = dict(expectation)
    return out
