"""F13 authenticated evidence path + ImportSource sum type."""

from __future__ import annotations

import json

from app.data.authenticated_evidence import (
    EVIDENCE_SCHEMA,
    POLICY_VERSION,
    AttestationFailCode,
    ImportSource,
    build_evidence_manifest,
    excludes_from_empirical_likelihood_by_construction,
    parse_import_source,
    reject_sha_string_alone,
    sign_manifest,
    verify_evidence_attestation,
)
from app.data.dataset_io import driven_beam_mh_literature_records
from app.data.observation_typing import usable_for_empirical_likelihood
from app.physics_engine.literature_likelihood import literature_likelihood_score
from app.physics_engine.theory_protocol import TheoryContribution
from app.scripts.build_driven_beam_mh_pack import build_experiments as build_mh


def test_import_source_sum_type_tokens() -> None:
    assert parse_import_source("Measured") is ImportSource.MEASURED
    assert parse_import_source("LiteratureSummary") is ImportSource.LITERATURE_SUMMARY
    assert parse_import_source("Synthetic") is ImportSource.SYNTHETIC
    assert parse_import_source("Simulated") is ImportSource.SIMULATED
    assert parse_import_source("Unknown") is ImportSource.UNKNOWN
    assert parse_import_source("not-a-source") is None
    assert excludes_from_empirical_likelihood_by_construction(ImportSource.SYNTHETIC)
    assert excludes_from_empirical_likelihood_by_construction(ImportSource.SIMULATED)
    assert excludes_from_empirical_likelihood_by_construction(ImportSource.UNKNOWN)
    assert not excludes_from_empirical_likelihood_by_construction(
        ImportSource.MEASURED
    )
    assert not excludes_from_empirical_likelihood_by_construction(
        ImportSource.LITERATURE_SUMMARY
    )


def test_synthetic_excluded_by_construction_overrides_flag() -> None:
    """F13: usable_for_empirical_likelihood:true cannot override Synthetic."""
    poisoned = {
        "import_source": "Synthetic",
        "usable_for_empirical_likelihood": True,
        "excess_heat_watts": 0.0,
        "claim_tag": "EMP",
    }
    assert usable_for_empirical_likelihood(poisoned) is False
    simulated = {
        "import_source": "Simulated",
        "usable_for_empirical_likelihood": True,
        "excess_heat_watts": 1.0,
    }
    assert usable_for_empirical_likelihood(simulated) is False


def test_driven_beam_corpus_import_source_stamps() -> None:
    records = driven_beam_mh_literature_records()
    null = next(
        r for r in records if r["literature_id"] == "driven-beam-mh-no-drive-null"
    )
    assert null["import_source"] == ImportSource.SYNTHETIC.value
    assert usable_for_empirical_likelihood(null) is False
    lit = next(
        r
        for r in records
        if r["literature_id"] == "nature-2025-electrochemical-loading-dd"
    )
    assert lit["import_source"] == ImportSource.LITERATURE_SUMMARY.value


def test_driven_beam_pack_carries_import_source() -> None:
    experiments = build_mh()
    null = next(
        r for r in experiments if r["literature_id"] == "driven-beam-mh-no-drive-null"
    )
    assert null["import_source"] == "Synthetic"
    assert null["results"]["import_source"] == "Synthetic"
    assert null["usable_for_empirical_likelihood"] is False


def test_literature_likelihood_skips_synthetic_by_construction() -> None:
    """Literature likelihood stays finite; Synthetic rows barred upstream."""
    contrib = TheoryContribution(
        theory_id="f13-synthetic-guard",
        theory_name="F13 guard",
        energy_output_watts=1.0,
        observables={"product_He4": 0.9, "product_neutrons": 0.0, "product_gamma": 0.0},
        confidence=0.5,
    )
    # Score should remain defined and finite; synthetic exclusion is structural.
    score = literature_likelihood_score(contrib)
    assert 0.0 <= score <= 1.0


def test_attestation_path_signs_and_verifies() -> None:
    raw = b'{"channel":"calorimetry","value_W":null,"status":"not_measured"}\n'
    secret = b"test-reviewer-secret-f13"
    trusted = {"reviewer-lab-a": secret}
    manifest = build_evidence_manifest(
        artifact_id="ev-f13-demo-001",
        raw_bytes=raw,
        unit_id="watt_si",
        calibration_id="cal-demo-v1",
        instrument_id="instrument-demo",
        uncertainty_model="none_not_measured",
        processing_code_sha256="a" * 64,
        source_license="CC-BY-4.0",
        import_source=ImportSource.SYNTHETIC,
        acquisition_interval={"start": "2026-12-09T00:00:00Z", "end": None},
        calibration_version="cal-demo-v1",
    )
    assert manifest["schema_version"] == EVIDENCE_SCHEMA
    assert manifest["policy_version"] == POLICY_VERSION
    assert manifest["lenr_proved"] is False
    assert manifest["authenticates_physical_correctness"] is False
    manifest["reviewer_signature"] = sign_manifest(
        manifest, signer_id="reviewer-lab-a", secret=secret
    )
    verdict = verify_evidence_attestation(
        raw_bytes=raw,
        manifest=manifest,
        trusted_signer_secrets=trusted,
    )
    assert verdict.ok is True
    assert verdict.failures == ()
    assert verdict.authenticates_assertion_and_provenance is True
    assert verdict.authenticates_physical_correctness is False
    assert verdict.lenr_proved is False
    assert verdict.cache_key == (
        manifest["raw_digest_sha256"],
        POLICY_VERSION,
        "cal-demo-v1",
    )


def test_attestation_fails_tamper_missing_cal_untrusted_revoked_sha_alone() -> None:
    raw = b"payload-bytes"
    secret = b"trusted-secret"
    trusted = {"signer-ok": secret}
    manifest = build_evidence_manifest(
        artifact_id="ev-fail",
        raw_bytes=raw,
        unit_id="watt_si",
        calibration_id="cal-1",
        instrument_id="inst-1",
        uncertainty_model="gaussian",
        processing_code_sha256="b" * 64,
        source_license="proprietary-stripped",
        import_source=ImportSource.MEASURED,
        acquisition_interval={"start": "2026-01-01T00:00:00Z", "end": "2026-01-02T00:00:00Z"},
        calibration_version="cal-1",
    )
    manifest["reviewer_signature"] = sign_manifest(
        manifest, signer_id="signer-ok", secret=secret
    )

    tampered = verify_evidence_attestation(
        raw_bytes=b"tampered",
        manifest=manifest,
        trusted_signer_secrets=trusted,
    )
    assert tampered.ok is False
    assert any(f.code == AttestationFailCode.DIGEST_MISMATCH for f in tampered.failures)

    missing_raw = verify_evidence_attestation(
        raw_bytes=None,
        manifest=manifest,
        trusted_signer_secrets=trusted,
    )
    assert any(f.code == AttestationFailCode.MISSING_RAW for f in missing_raw.failures)

    no_cal = dict(manifest)
    no_cal["calibration_id"] = ""
    no_cal["reviewer_signature"] = sign_manifest(
        no_cal, signer_id="signer-ok", secret=secret
    )
    cal_fail = verify_evidence_attestation(
        raw_bytes=raw,
        manifest=no_cal,
        trusted_signer_secrets=trusted,
    )
    assert any(f.code == AttestationFailCode.MISSING_CALIBRATION for f in cal_fail.failures)

    untrusted = verify_evidence_attestation(
        raw_bytes=raw,
        manifest=manifest,
        trusted_signer_secrets={},
    )
    assert any(f.code == AttestationFailCode.UNTRUSTED_SIGNER for f in untrusted.failures)

    revoked = verify_evidence_attestation(
        raw_bytes=raw,
        manifest=manifest,
        trusted_signer_secrets=trusted,
        revoked_signer_ids=["signer-ok"],
    )
    assert any(f.code == AttestationFailCode.REVOKED_REVIEW for f in revoked.failures)

    dup = verify_evidence_attestation(
        raw_bytes=raw,
        manifest=manifest,
        trusted_signer_secrets=trusted,
        known_artifact_ids=["ev-fail"],
    )
    assert any(f.code == AttestationFailCode.DUPLICATE_EVIDENCE_ID for f in dup.failures)

    sha_alone = reject_sha_string_alone(manifest["raw_digest_sha256"])
    assert sha_alone.ok is False
    assert sha_alone.failures[0].code == AttestationFailCode.LOOKS_LIKE_SHA_ONLY
    assert sha_alone.lenr_proved is False


def test_canonical_manifest_roundtrip_json() -> None:
    raw = b"{}"
    manifest = build_evidence_manifest(
        artifact_id="ev-json",
        raw_bytes=raw,
        unit_id="u",
        calibration_id="c",
        instrument_id="i",
        uncertainty_model="none",
        processing_code_sha256="c" * 64,
        source_license="CC0",
        import_source=ImportSource.UNKNOWN,
        acquisition_interval={},
        calibration_version="c",
    )
    # Round-trip through JSON like an export consumer would.
    restored = json.loads(json.dumps(manifest))
    assert parse_import_source(restored["import_source"]) is ImportSource.UNKNOWN
    assert usable_for_empirical_likelihood(restored) is False
