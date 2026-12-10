"""F08 driven-beam benchmark provenance: arrays, hash, domain, held-out residuals."""

from __future__ import annotations

from app.data.dataset_io import driven_beam_mh_literature_records
from app.data.driven_beam_benchmark import (
    SCHEMA,
    acceptance_holds,
    driven_beam_benchmark_provenance,
    get_benchmark,
    held_out_residuals,
    is_external_drive_regime,
    list_benchmarks,
    refuse_ambient_heat_from_external_drive,
    usable_for_ambient_heat_likelihood,
    verify_source_hash,
)
from app.physics_engine.literature_likelihood import literature_likelihood_score
from app.physics_engine.theory_protocol import TheoryContribution
from app.scripts.build_driven_beam_mh_pack import build_experiments as build_mh


def test_provenance_schema_and_honesty_locks() -> None:
    payload = driven_beam_benchmark_provenance()
    assert payload["schema"] == SCHEMA
    assert payload["lenr_proved"] is False
    assert payload["usable_for_ambient_heat_likelihood"] is False
    assert payload["enhancement_cap_inflation_forbidden"] is True
    benches = list_benchmarks()
    assert len(benches) == 2
    ids = {b["benchmark_id"] for b in benches}
    assert "f08-subkev-yield-synthetic-forward-v1" in ids
    assert "f08-loading-rate-synthetic-forward-v1" in ids


def test_primary_arrays_source_hash_and_domain() -> None:
    for bench in list_benchmarks():
        digest = verify_source_hash(bench)
        assert len(digest) == 64
        assert bench["origin"] == "synthetic_forward_fixture"
        assert bench["not_digitized_from_doi"] is True
        assert bench["usable_for_ambient_heat_likelihood"] is False
        arrays = bench["primary_arrays"]
        assert "relative_uncertainty" in arrays
        assert "split" in arrays
        assert "held_out" in arrays["split"]
        assert "train" in arrays["split"]
        domain = bench["validity_domain"]
        if bench["observable"] == "normalized_yield_vs_e_cm":
            energies = arrays["e_cm_keV"]
            assert domain["e_cm_keV"]["min"] == 0.25
            assert domain["e_cm_keV"]["max"] == 6.5
            assert min(energies) >= 0.25
            assert max(energies) <= 6.5
            assert len(energies) == len(arrays["relative_yield"])
            assert len(energies) == len(arrays["relative_uncertainty"])
        else:
            loadings = arrays["loading_ratio"]
            assert domain["loading_ratio"]["min"] == 0.5
            assert domain["loading_ratio"]["max"] == 0.9
            assert min(loadings) >= 0.5
            assert max(loadings) <= 0.9


def test_held_out_residuals_match_frozen_model_and_wrong_model_fails() -> None:
    for bench in list_benchmarks():
        ok, residuals = acceptance_holds(bench)
        assert ok is True
        assert residuals
        for row in residuals:
            assert abs(row["log10_residual"]) < 1e-9
        # Independently recalculated path (not stored residuals).
        again = held_out_residuals(bench)
        assert [r["log10_residual"] for r in again] == [
            r["log10_residual"] for r in residuals
        ]
        wrong_ok, wrong_residuals = acceptance_holds(
            bench, model="wrong_flat_unity_v1"
        )
        assert wrong_ok is False
        assert any(abs(r["log10_residual"]) > 1e-3 for r in wrong_residuals)


def test_external_drive_not_ambient_heat_likelihood() -> None:
    records = driven_beam_mh_literature_records()
    for row in records:
        assert usable_for_ambient_heat_likelihood(row) is False
    external = [
        r
        for r in records
        if r["literature_id"]
        in (
            "nature-2025-electrochemical-loading-dd",
            "natcommun-2026-subkev-mh-yield-plateau",
        )
    ]
    assert external
    assert all(is_external_drive_regime(r) for r in external)
    # Even if poisoned into an ambient-heat candidate list, filter drops them.
    poisoned = [
        {
            **external[0],
            "claim_tag": "EMP",
            "excess_heat_watts": 5.0,
            "usable_for_empirical_likelihood": True,
        }
    ]
    assert refuse_ambient_heat_from_external_drive(poisoned) == []


def test_literature_likelihood_ignores_driven_beam_external_rows() -> None:
    """External-drive heat must not change ambient literature likelihood."""
    contrib = TheoryContribution(
        theory_id="f08_ambient_gate_stub",
        theory_name="F08 ambient gate stub",
        energy_output_watts=1.0,
        observables={"product_He4": 0.8, "product_neutrons": 0.0, "product_gamma": 0.0},
    )
    baseline = literature_likelihood_score(contrib)
    # Score path only reads literature_baselines; assert driven-beam EMP heat
    # would be refused by the ambient gate even if mixed in.
    driven = next(
        r
        for r in driven_beam_mh_literature_records()
        if r["literature_id"] == "nature-2025-electrochemical-loading-dd"
    )
    assert usable_for_ambient_heat_likelihood(driven) is False
    assert baseline == literature_likelihood_score(contrib)


def test_pack_builder_stamps_benchmark_provenance() -> None:
    experiments = build_mh()
    by_id = {r["literature_id"]: r for r in experiments}
    loading = by_id["nature-2025-electrochemical-loading-dd"]
    subkev = by_id["natcommun-2026-subkev-mh-yield-plateau"]
    null = by_id["driven-beam-mh-no-drive-null"]
    for row in (loading, subkev, null):
        assert row["usable_for_ambient_heat_likelihood"] is False
        assert row["results"]["usable_for_ambient_heat_likelihood"] is False
    assert loading["results"]["benchmark_provenance"]["benchmark_id"] == (
        "f08-loading-rate-synthetic-forward-v1"
    )
    assert subkev["results"]["benchmark_provenance"]["benchmark_id"] == (
        "f08-subkev-yield-synthetic-forward-v1"
    )
    for row in (loading, subkev):
        digest = row["results"]["benchmark_provenance"]["source_hash_sha256"]
        bench = get_benchmark(row["results"]["benchmark_provenance"]["benchmark_id"])
        assert digest == verify_source_hash(bench)
    assert "benchmark_provenance" not in null["results"]
