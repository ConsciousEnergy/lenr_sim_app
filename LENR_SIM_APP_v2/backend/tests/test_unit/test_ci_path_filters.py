"""CI path filters: agreement checks run when an affected path changes."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[4]
SCRIPT = REPO_ROOT / ".github" / "scripts" / "ci_path_filters.py"
WORKFLOW = REPO_ROOT / ".github" / "workflows" / "test.yml"


def _load_filters():
    spec = importlib.util.spec_from_file_location("ci_path_filters", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


FILTERS = _load_filters()


def _flags(*paths: str) -> dict[str, bool]:
    return FILTERS.classify(list(paths))


@pytest.mark.unit
@pytest.mark.parametrize(
    "path",
    [
        "LENR_SIM_APP_v2/datasets/literature_baselines.v1.json",
        "formalization/ir/equations/EQ-COMP-01.yaml",
        "LENR_SIM_APP_v2/backend/app/physics_engine/theory_pipeline.py",
        "LENR_SIM_APP_v2/backend/app/data/dataset_io.py",
        "LENR_SIM_APP_v2/backend/app/api/routes/unified_simulation.py",
        "LENR_SIM_APP_v2/backend/app/routers/physics_simulation_router.py",
        "LENR_SIM_APP_v2/backend/app/services/simulation_persistence.py",
        "LENR_SIM_APP_v2/backend/app/scripts/export_reviewer_pack.py",
        "LENR_SIM_APP_v2/backend/app/campaign/runner.py",
        "LENR_SIM_APP_v2/frontend/src/utils/unifiedExportPayload.js",
        "LENR_SIM_APP_v2/frontend/src/utils/runArtifact.js",
        "LENR_SIM_APP_v2/backend/tests/test_integration/test_quantity_results_contract.py",
        "LENR_SIM_APP_v2/backend/tests/test_physics/test_run_export.py",
        "LENR_SIM_APP_v2/backend/tests/test_v044_acceptance/test_rate_cases.py",
        ".github/workflows/test.yml",
        ".github/scripts/ci_path_filters.py",
    ],
)
def test_affected_path_runs_agreement(path: str) -> None:
    assert _flags(path)["agreement"] is True


@pytest.mark.unit
def test_dataset_only_change_skips_full_backend_and_formalization() -> None:
    flags = _flags("LENR_SIM_APP_v2/datasets/holdout_split.v1.json")
    assert flags["agreement"] is True
    assert flags["backend"] is False
    assert flags["formalization"] is False


@pytest.mark.unit
def test_formalization_only_change_still_runs_agreement() -> None:
    flags = _flags("formalization/lean/LenrFormal/Composition.lean")
    assert flags["formalization"] is True
    assert flags["backend"] is False
    assert flags["agreement"] is True


@pytest.mark.unit
def test_physics_engine_change_runs_agreement_without_forcing_lean_job() -> None:
    flags = _flags("LENR_SIM_APP_v2/backend/app/physics_engine/proton_phase_model.py")
    assert flags["backend"] is True
    assert flags["formalization"] is False
    assert flags["agreement"] is True


@pytest.mark.unit
def test_docs_only_change_does_not_claim_agreement_evidence() -> None:
    flags = _flags("LENR_SIM_APP_v2/docs/v0.3.7-beta/PHYSICS_MATURITY_LEDGER.md")
    assert flags["agreement"] is False
    assert flags["backend"] is False
    assert flags["formalization"] is False
    assert flags["frontend"] is False


@pytest.mark.unit
def test_unrelated_frontend_change_does_not_run_agreement() -> None:
    flags = _flags("LENR_SIM_APP_v2/frontend/src/pages/DashboardPage.jsx")
    assert flags["frontend"] is True
    assert flags["agreement"] is False


@pytest.mark.unit
def test_run_all_marks_agreement_executed() -> None:
    flags = FILTERS.classify([], run_all=True)
    assert flags["run_all"] is True
    assert flags["agreement"] is True
    assert flags["backend"] is True
    assert flags["formalization"] is True


@pytest.mark.unit
def test_workflow_runs_agreement_checks_and_keeps_disagreements_visible() -> None:
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "agreement:" in text
    assert "needs.detect-changes.outputs.agreement" in text
    assert "tests/test_formalization/" in text
    assert "tests/test_physics/test_application_datasets.py" in text
    assert "tests/test_v044_acceptance/" in text
    assert "formalization/scripts/check_ir.py" in text
    assert "not evidence" in text.lower()
    assert "-ra" in text
    assert "--runxfail" not in text
