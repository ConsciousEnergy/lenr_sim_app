"""Shared access to the frozen v0.4.4-beta acceptance cases and reference contract."""
from __future__ import annotations

import copy
import importlib
import json
from pathlib import Path
from typing import Any, Callable, Dict, Mapping

import pytest

REPO_ROOT = Path(__file__).resolve().parents[4]
BASELINE_DIR = REPO_ROOT / "LENR_SIM_APP_v2" / "docs" / "v0.4.4-beta" / "baseline-2026-12-28"


def load_baseline(name: str) -> Dict[str, Any]:
    return json.loads((BASELINE_DIR / name).read_text(encoding="utf-8"))


CONTRACT = load_baseline("reference_contract.json")
CASES = {case["id"]: case for case in load_baseline("acceptance_cases.json")["cases"]}
QUANTITY_KEY = CONTRACT["quantity_results"]["response_key"]


def given(case_id: str) -> Dict[str, Any]:
    return CASES[case_id]["given"]


def expect(case_id: str) -> Dict[str, Any]:
    return CASES[case_id]["expect"]


def known_gap(case_id: str, owner: str):
    """Strict xfail for a defect a later closeout PR fixes; that PR drops the marker."""
    return pytest.mark.xfail(
        strict=True, raises=AssertionError, reason=f"{case_id} awaits {owner}"
    )


def pending_decision(case_id: str, decision: str):
    return pytest.mark.skip(reason=f"{case_id} pending owner decision {decision}")


def planned(module: str, name: str) -> Callable[..., Any]:
    """Return an interface named in the reference contract, failing while it is absent."""
    try:
        target = importlib.import_module(module)
    except ModuleNotFoundError as exc:
        if exc.name != module:
            raise
        raise AssertionError(f"{module} is not implemented") from exc
    function = getattr(target, name, None)
    assert callable(function), f"{module}.{name} is not implemented"
    return function


def reference_request(case_name: str, **overrides: Any) -> Dict[str, Any]:
    payload = copy.deepcopy(CONTRACT["common_request"])
    payload.update(copy.deepcopy(CONTRACT["reference_cases"][case_name]))
    payload.pop("fault", None)
    payload.update(overrides)
    return payload


def simulate(payload: Mapping[str, Any]) -> Dict[str, Any]:
    from app.api.routes.unified_simulation import SimulationRequest, _compute_unified_simulation

    response, _model = _compute_unified_simulation(SimulationRequest(**payload))
    return response.model_dump(mode="json")


def quantity_block(body: Mapping[str, Any]) -> Dict[str, Any]:
    block = body.get(QUANTITY_KEY)
    assert isinstance(block, dict), f"response has no {QUANTITY_KEY} block"
    spec = CONTRACT["quantity_results"]
    assert block.get("schema") == spec["schema"]
    assert block.get("semantics_revision") == spec["semantics_revision"]
    assert block.get("execution_id")
    return block


def quantity(body: Mapping[str, Any], name: str) -> Dict[str, Any]:
    entry = (quantity_block(body).get("quantities") or {}).get(name)
    assert isinstance(entry, dict), f"{name} has no typed result"
    spec = CONTRACT["quantity_results"]
    missing = [field for field in spec["fields"] if field not in entry]
    assert not missing, f"{name} lacks {missing}"
    assert entry["status"] in spec["statuses"]
    assert entry["unit"] == spec["quantities"][name]["unit"]
    return entry


def assert_unavailable(entry: Mapping[str, Any]) -> None:
    assert entry["value"] is None
    assert entry["status"] not in CONTRACT["quantity_results"]["available_statuses"]
    assert entry["eligible_for_comparison"] is False
