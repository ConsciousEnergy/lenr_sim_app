"""Review 02 joint observation MVP (F05 / F09 / F10 / F15 / R2-11).

Shared synthetic event ledger linking heat / He / radiation observations to
one latent event population. Instrument nulls are typed (missing ≠ 0). Exact
algebraic predicates stay separate from empirical equivalence. H0/H1/H2 is a
discrimination design, not a LENR posterior.

Honesty locks (binding):
- ``lenr_proved`` remains false
- all ``EQ-OPEN-*`` remain OPEN
- no RH / theta scoring
- synthetic ledger is not empirical evidence
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

SCHEMA_VERSION = "joint-observation-mvp-v1"
DATASET_RELATIVE = Path("datasets") / "joint_observation_mvp.v1.json"

# Instrument observation statuses (missing / not_measured ≠ measured zero).
STATUS_MEASURED = "measured"
STATUS_MEASURED_ZERO = "measured_zero"
STATUS_NOT_MEASURED = "not_measured"
STATUS_MISSING = "missing"
STATUS_CENSORED_BELOW_LOD = "censored_below_lod"
STATUS_STRUCTURAL_ZERO = "structural_zero"
STATUS_INVALID = "invalid"
STATUS_SIMULATION_ZERO = "simulation_zero"

NUMERIC_OBSERVATION_STATUSES = frozenset(
    {
        STATUS_MEASURED,
        STATUS_MEASURED_ZERO,
        STATUS_STRUCTURAL_ZERO,
        STATUS_SIMULATION_ZERO,
    }
)
NULL_OBSERVATION_STATUSES = frozenset(
    {
        STATUS_NOT_MEASURED,
        STATUS_MISSING,
        STATUS_CENSORED_BELOW_LOD,
        STATUS_INVALID,
    }
)

INSTRUMENT_HEAT = "calorimetry"
INSTRUMENT_HE = "he_assay"
INSTRUMENT_RADIATION = "radiation"

HYPOTHESIS_H0 = "H0_conventional"
HYPOTHESIS_H1 = "H1_named_candidate"
HYPOTHESIS_H2 = "H2_unexplained_discrepancy"

CHANNEL_HYPOTHESIZED_HEAT_HE = "hypothesized_heat_he_accounting_dd_he4"

HONESTY_LOCKS: Dict[str, Any] = {
    "lenr_proved": False,
    "eq_open_stay_open": True,
    "usable_for_empirical_likelihood_default": False,
    "rh_theta_scoring": False,
    "closes_eq_open": False,
    "notes": (
        "Synthetic joint ledger MVP — shared event population + typed instrument "
        "nulls + exact vs empirical predicates + H0/H1/H2 design. Does not close "
        "any EQ-OPEN-*, flip lenr_proved, or invent calibrated lab likelihoods."
    ),
}

def _as_mapping(value: Any) -> Dict[str, Any]:
    return dict(value) if isinstance(value, Mapping) else {}

def hypothesis_design() -> Dict[str, Any]:
    """H0/H1/H2 discrimination design (Review 02 §6.1). Not a LENR posterior."""
    return {
        "H0": {
            "id": HYPOTHESIS_H0,
            "label": "conventional thermal / chemical / instrument model",
            "role": "null / confounder baseline",
            "predicts_nuclear_channel": False,
        },
        "H1": {
            "id": HYPOTHESIS_H1,
            "label": "H0 plus a named constrained candidate with predicted observations",
            "role": "named hypothesis under shared event ledger",
            "predicts_nuclear_channel": True,
            "channel_wording": (
                "hypothesized heat–helium accounting channel — not the dominant "
                "conventional free-space D+D branching"
            ),
        },
        "H2": {
            "id": HYPOTHESIS_H2,
            "label": "unexplained discrepancy / model inadequacy",
            "role": "prevents forced attribution to H1 when residuals remain",
            "predicts_nuclear_channel": False,
        },
        "scoring_note": (
            "Scenario ranking ≠ posterior over mechanisms; Bayes factors need "
            "specified priors and competing models. No numerical P(LENR)."
        ),
        "lenr_proved": False,
        "closes_eq_open": False,
    }

def identity_consistent(*, residual: float, atol: float = 0.0) -> bool:
    """Exact algebraic residual predicate (F09 IdentityConsistent).

    Exact bookkeeping zero is **not** an empirical acceptance test.
    """
    return abs(float(residual)) <= float(atol)

def empirically_equivalent(
    *,
    interval_lo: float,
    interval_hi: float,
    delta: float,
) -> bool:
    """Empirical equivalence under a predeclared margin (Review 02 §5.3).

    ``Equivalent := -δ ≤ L ∧ U ≤ δ`` given a calibrated interval [L, U].
    Failure to reject zero is not equivalence. Wide intervals that merely
    contain zero do **not** pass.
    """
    if float(delta) <= 0.0:
        return False
    lo = float(interval_lo)
    hi = float(interval_hi)
    if lo > hi:
        return False
    return (-float(delta) <= lo) and (hi <= float(delta))

def equivalence_verdict(
    *,
    interval_lo: float,
    interval_hi: float,
    delta: float,
) -> str:
    """Four-way equivalence verdict beside the boolean helper (T08).

    Equivalent only when the whole interval lies inside ±δ. Outside when it
    lies wholly outside. Unresolved when it straddles an edge. Invalid for a
    reversed interval or a non-positive margin.
    """
    lo = float(interval_lo)
    hi = float(interval_hi)
    margin = float(delta)
    if margin <= 0.0 or lo > hi:
        return "invalid"
    if (-margin <= lo) and (hi <= margin):
        return "equivalent"
    if hi < -margin or lo > margin:
        return "outside_margin"
    return "unresolved"

def observation_numeric_value(observation: Mapping[str, Any]) -> Optional[float]:
    """Return a numeric instrument value only for measured-like statuses.

    Missing / not_measured / censored / invalid → ``None`` (never invent 0.0).
    """
    status = str(observation.get("status") or STATUS_MISSING)
    if status in NULL_OBSERVATION_STATUSES:
        return None
    if status not in NUMERIC_OBSERVATION_STATUSES:
        return None
    raw = observation.get("value")
    if raw is None:
        # measured_zero may omit value; treat as 0.0 only for that status.
        if status == STATUS_MEASURED_ZERO:
            return 0.0
        return None
    try:
        number = float(raw)
    except (TypeError, ValueError):
        return None
    if number != number:  # NaN
        return None
    return number

def missing_is_not_zero(observation: Mapping[str, Any]) -> bool:
    """True when a null-status observation is not coerced to numeric 0."""
    status = str(observation.get("status") or STATUS_MISSING)
    if status not in NULL_OBSERVATION_STATUSES:
        return True
    return observation_numeric_value(observation) is None

def observations_for_event(
    ledger: Mapping[str, Any],
    event_id: str,
) -> List[Dict[str, Any]]:
    """All instrument observations linked to one shared latent event."""
    out: List[Dict[str, Any]] = []
    for row in ledger.get("observations") or []:
        mapping = _as_mapping(row)
        if str(mapping.get("event_id") or "") == str(event_id):
            out.append(dict(mapping))
    return out

def events_by_id(ledger: Mapping[str, Any]) -> Dict[str, Dict[str, Any]]:
    return {
        str(row.get("event_id")): dict(row)
        for row in (ledger.get("events") or [])
        if row.get("event_id")
    }

def linked_instruments(observations: Sequence[Mapping[str, Any]]) -> List[str]:
    """Unique instrument kinds linked on a shared event (order-stable)."""
    seen: List[str] = []
    for row in observations:
        kind = str(row.get("instrument") or "")
        if kind and kind not in seen:
            seen.append(kind)
    return seen

def usable_for_empirical_likelihood(row: Mapping[str, Any]) -> bool:
    """Synthetic / not_measured rows are barred from empirical likelihood."""
    if "usable_for_empirical_likelihood" in row:
        raw = row.get("usable_for_empirical_likelihood")
        if raw is not None:
            return bool(raw)
    provenance = _as_mapping(row.get("provenance"))
    if "usable_for_empirical_likelihood" in provenance:
        raw = provenance.get("usable_for_empirical_likelihood")
        if raw is not None:
            return bool(raw)
    origin = str(provenance.get("origin") or row.get("origin") or "")
    if origin in {"synthetic", "simulated", "model_expectation"}:
        return False
    status = str(row.get("status") or "")
    if status in NULL_OBSERVATION_STATUSES:
        return False
    return True

def measured_observation_values(
    observations: Iterable[Mapping[str, Any]],
) -> List[float]:
    """Collect measured numeric values; exclude typed nulls / missing."""
    values: List[float] = []
    for row in observations:
        if not usable_for_empirical_likelihood(row):
            continue
        value = observation_numeric_value(row)
        if value is not None:
            values.append(value)
    return values

def energy_accounting_note(*, expected_count: float, q_mev: float = 23.8) -> Dict[str, Any]:
    """R2-11 bookkeeping: one expected event ≠ detectability / watt-scale heat."""
    q_j = float(q_mev) * 1.602176634e-13
    window_s = 1.0e5
    power_w = (float(expected_count) * q_j) / window_s
    p_any = 1.0 - pow(2.718281828459045, -float(expected_count))
    return {
        "channel": CHANNEL_HYPOTHESIZED_HEAT_HE,
        "channel_wording": (
            "hypothesized heat–helium accounting channel (not dominant "
            "conventional free-space D+D branching)"
        ),
        "expected_count": float(expected_count),
        "q_mev": float(q_mev),
        "window_s": window_s,
        "fully_deposited_power_w": power_w,
        "p_at_least_one_poisson": p_any,
        "detectability": False,
        "note": (
            "Accounting check only — expected count and deposited-power "
            "comparator are not experimental detectability or design targets."
        ),
        "lenr_proved": False,
        "closes_eq_open": False,
    }

def stamp_honesty(payload: Mapping[str, Any]) -> Dict[str, Any]:
    """Additive honesty stamps for API / export surfaces."""
    out = dict(payload)
    out.update(
        {
            "lenr_proved": False,
            "eq_open_stay_open": True,
            "closes_eq_open": False,
            "rh_theta_scoring": False,
            "joint_observation_mvp": True,
            "schema_version": SCHEMA_VERSION,
        }
    )
    return out

def validate_ledger(ledger: Mapping[str, Any]) -> Dict[str, Any]:
    """Structural checks for the synthetic joint ledger (no EQ-OPEN flips)."""
    errors: List[str] = []
    warnings: List[str] = []
    schema = str(ledger.get("schema_version") or "")
    if schema != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}, got {schema!r}")
    if ledger.get("lenr_proved") is not False:
        errors.append("lenr_proved must be false")
    if ledger.get("closes_eq_open") is not False and ledger.get("closes_eq_open") is not None:
        errors.append("closes_eq_open must be false when present")

    event_ids = set(events_by_id(ledger))
    if not event_ids:
        errors.append("ledger requires at least one event")

    instruments_seen: Dict[str, set] = {eid: set() for eid in event_ids}
    for row in ledger.get("observations") or []:
        obs = _as_mapping(row)
        eid = str(obs.get("event_id") or "")
        if eid not in event_ids:
            errors.append(f"observation {obs.get('observation_id')!r} has unknown event_id")
            continue
        status = str(obs.get("status") or "")
        if status not in NUMERIC_OBSERVATION_STATUSES | NULL_OBSERVATION_STATUSES:
            errors.append(f"unknown observation status {status!r}")
        if not missing_is_not_zero(obs):
            errors.append(
                f"null-status observation {obs.get('observation_id')!r} coerced to zero"
            )
        instruments_seen[eid].add(str(obs.get("instrument") or ""))

    for eid, kinds in instruments_seen.items():
        if not kinds:
            warnings.append(f"event {eid} has no linked observations")

    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "event_count": len(event_ids),
        "observation_count": len(list(ledger.get("observations") or [])),
        "lenr_proved": False,
        "closes_eq_open": False,
    }

def default_dataset_path() -> Path:
    """Repo-relative dataset path from backend package location."""
    here = Path(__file__).resolve()
    # .../LENR_SIM_APP_v2/backend/app/physics_engine/this.py → LENR_SIM_APP_v2/
    root = here.parents[3]
    return root / DATASET_RELATIVE

def load_joint_observation_mvp(
    path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Load the synthetic joint observation MVP ledger from disk."""
    target = path or default_dataset_path()
    with target.open(encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError("joint observation ledger must be a JSON object")
    return stamp_honesty(data)

def summarize_event(
    ledger: Mapping[str, Any],
    event_id: str,
) -> Dict[str, Any]:
    """Per-event summary: shared links, typed nulls, hypothesis class."""
    events = events_by_id(ledger)
    event = events.get(str(event_id))
    if event is None:
        return stamp_honesty({"ok": False, "error": "unknown_event_id", "event_id": event_id})
    obs = observations_for_event(ledger, str(event_id))
    null_rows = [
        row
        for row in obs
        if str(row.get("status") or "") in NULL_OBSERVATION_STATUSES
    ]
    measured = measured_observation_values(obs)
    return stamp_honesty(
        {
            "ok": True,
            "event": event,
            "instruments": linked_instruments(obs),
            "observation_count": len(obs),
            "null_observation_count": len(null_rows),
            "measured_values": measured,
            "missing_not_zero": all(missing_is_not_zero(row) for row in obs),
            "hypothesis_class": event.get("model_class") or event.get("hypothesis_class"),
            "channel": event.get("channel"),
            "usable_for_empirical_likelihood": any(
                usable_for_empirical_likelihood(row) for row in obs
            ),
        }
    )
