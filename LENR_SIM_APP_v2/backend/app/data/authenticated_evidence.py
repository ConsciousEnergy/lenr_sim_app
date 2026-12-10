"""F13 authenticated evidence path — digest / calibration / unit attestation.

Review 02 §7.2: immutable evidence artifact with verified digest + trusted
signer, not editable badges. Signatures authenticate assertion and provenance,
**not** physical correctness. Synthetic import sources are excluded from
empirical likelihood by construction (see ``import_source``).

Honesty locks: ``lenr_proved`` stays false; this gate is independent of
simulation scoring and never discharges ``EQ-OPEN-*``.
"""

from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, Iterable, Mapping, Optional, Sequence, Tuple

from app.data.import_source import (
    IMPORT_SOURCE_VALUES,
    ImportSource,
    excludes_from_empirical_likelihood_by_construction,
    import_source_of,
    parse_import_source,
)

# Re-export sum-type helpers so callers can import from one F13 module.
__all__ = [
    "EVIDENCE_SCHEMA",
    "POLICY_VERSION",
    "IMPORT_SOURCE_VALUES",
    "ImportSource",
    "AttestationFailCode",
    "AttestationFailure",
    "AttestationVerdict",
    "build_evidence_manifest",
    "canonical_manifest_bytes",
    "digest_raw_bytes",
    "excludes_from_empirical_likelihood_by_construction",
    "import_source_of",
    "parse_import_source",
    "reject_sha_string_alone",
    "sign_manifest",
    "verify_evidence_attestation",
]

EVIDENCE_SCHEMA = "lenr-evidence-attest-v1"
POLICY_VERSION = "f13-attest-v1"

_REQUIRED_MANIFEST_KEYS = (
    "schema_version",
    "artifact_id",
    "raw_digest_sha256",
    "unit_id",
    "calibration_id",
    "instrument_id",
    "uncertainty_model",
    "processing_code_sha256",
    "source_license",
    "import_source",
    "acquisition_interval",
    "policy_version",
    "calibration_version",
)


class AttestationFailCode(str, Enum):
    MISSING_RAW = "missing_raw"
    DIGEST_MISMATCH = "digest_mismatch"
    MISSING_UNIT = "missing_unit"
    MISSING_CALIBRATION = "missing_calibration"
    MISSING_FIELD = "missing_field"
    INVALID_IMPORT_SOURCE = "invalid_import_source"
    INVALID_SIGNATURE = "invalid_signature"
    UNTRUSTED_SIGNER = "untrusted_signer"
    REVOKED_REVIEW = "revoked_review"
    LOOKS_LIKE_SHA_ONLY = "looks_like_sha_only"
    DUPLICATE_EVIDENCE_ID = "duplicate_evidence_id"
    SCHEMA_MISMATCH = "schema_mismatch"


@dataclass(frozen=True)
class AttestationFailure:
    code: AttestationFailCode
    detail: str


@dataclass(frozen=True)
class AttestationVerdict:
    """Verification result. Never implies physical correctness or EQ-OPEN close."""

    ok: bool
    failures: Tuple[AttestationFailure, ...]
    artifact_digest: Optional[str] = None
    policy_version: str = POLICY_VERSION
    calibration_version: Optional[str] = None
    authenticates_physical_correctness: bool = False
    authenticates_assertion_and_provenance: bool = False
    lenr_proved: bool = False

    @property
    def cache_key(self) -> Optional[Tuple[str, str, str]]:
        """Cache only against digest + policy + calibration versions."""
        if not self.ok or not self.artifact_digest or not self.calibration_version:
            return None
        return (self.artifact_digest, self.policy_version, self.calibration_version)


def digest_raw_bytes(raw: bytes) -> str:
    """SHA-256 hex digest of raw artifact bytes."""
    return hashlib.sha256(raw).hexdigest()


def canonical_manifest_bytes(manifest: Mapping[str, Any]) -> bytes:
    """Deterministic JSON bytes for signing (sorted keys, no signature field)."""
    payload = {
        key: manifest[key]
        for key in sorted(manifest.keys())
        if key not in {"reviewer_signature", "signature", "signature_hex"}
    }
    return json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("utf-8")


def sign_manifest(
    manifest: Mapping[str, Any],
    *,
    signer_id: str,
    secret: bytes,
) -> Dict[str, str]:
    """HMAC-SHA256 over canonical manifest bytes. Auth ≠ physical correctness."""
    digest = hmac.new(
        secret, canonical_manifest_bytes(manifest), hashlib.sha256
    ).hexdigest()
    return {
        "alg": "HMAC-SHA256",
        "signer_id": signer_id,
        "signature_hex": digest,
        "policy_version": str(manifest.get("policy_version") or POLICY_VERSION),
    }


def build_evidence_manifest(
    *,
    artifact_id: str,
    raw_bytes: bytes,
    unit_id: str,
    calibration_id: str,
    instrument_id: str,
    uncertainty_model: str,
    processing_code_sha256: str,
    source_license: str,
    import_source: ImportSource,
    acquisition_interval: Mapping[str, Any],
    calibration_version: str,
    policy_version: str = POLICY_VERSION,
    extra: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    """Build a canonical evidence manifest (unsigned until ``sign_manifest``)."""
    manifest: Dict[str, Any] = {
        "schema_version": EVIDENCE_SCHEMA,
        "artifact_id": artifact_id,
        "raw_digest_sha256": digest_raw_bytes(raw_bytes),
        "unit_id": unit_id,
        "calibration_id": calibration_id,
        "instrument_id": instrument_id,
        "uncertainty_model": uncertainty_model,
        "processing_code_sha256": processing_code_sha256,
        "source_license": source_license,
        "import_source": import_source.value,
        "acquisition_interval": dict(acquisition_interval),
        "policy_version": policy_version,
        "calibration_version": calibration_version,
        "lenr_proved": False,
        "authenticates_physical_correctness": False,
    }
    if extra:
        for key, value in extra.items():
            if key in manifest:
                continue
            manifest[key] = value
    return manifest


def _fail(code: AttestationFailCode, detail: str) -> AttestationFailure:
    return AttestationFailure(code=code, detail=detail)


def verify_evidence_attestation(
    *,
    raw_bytes: Optional[bytes],
    manifest: Mapping[str, Any],
    trusted_signer_secrets: Mapping[str, bytes],
    revoked_signer_ids: Optional[Iterable[str]] = None,
    known_artifact_ids: Optional[Sequence[str]] = None,
) -> AttestationVerdict:
    """Verify digest + unit/calibration + trusted signature.

    Independent of simulation scoring. Never sets ``lenr_proved``.
    """
    failures: list[AttestationFailure] = []
    revoked = {str(item) for item in (revoked_signer_ids or ())}

    if raw_bytes is None:
        failures.append(
            _fail(AttestationFailCode.MISSING_RAW, "raw artifact bytes missing")
        )

    schema = str(manifest.get("schema_version") or "")
    if schema != EVIDENCE_SCHEMA:
        failures.append(
            _fail(
                AttestationFailCode.SCHEMA_MISMATCH,
                f"expected {EVIDENCE_SCHEMA}, got {schema!r}",
            )
        )

    for key in _REQUIRED_MANIFEST_KEYS:
        if key not in manifest or manifest.get(key) in (None, ""):
            code = AttestationFailCode.MISSING_FIELD
            if key == "unit_id":
                code = AttestationFailCode.MISSING_UNIT
            elif key == "calibration_id":
                code = AttestationFailCode.MISSING_CALIBRATION
            failures.append(_fail(code, f"manifest.{key} required"))

    source = parse_import_source(manifest.get("import_source"))
    if manifest.get("import_source") not in (None, "") and source is None:
        failures.append(
            _fail(
                AttestationFailCode.INVALID_IMPORT_SOURCE,
                f"import_source must be one of {sorted(IMPORT_SOURCE_VALUES)}",
            )
        )

    expected_digest = str(manifest.get("raw_digest_sha256") or "")
    if raw_bytes is not None:
        actual = digest_raw_bytes(raw_bytes)
        if not expected_digest or not hmac.compare_digest(actual, expected_digest):
            failures.append(
                _fail(
                    AttestationFailCode.DIGEST_MISMATCH,
                    "raw bytes digest does not match manifest.raw_digest_sha256",
                )
            )

    artifact_id = str(manifest.get("artifact_id") or "")
    if known_artifact_ids is not None and artifact_id:
        seen = {str(item) for item in known_artifact_ids}
        if artifact_id in seen:
            failures.append(
                _fail(
                    AttestationFailCode.DUPLICATE_EVIDENCE_ID,
                    f"artifact_id {artifact_id!r} already presented",
                )
            )

    signature = manifest.get("reviewer_signature") or manifest.get("signature")
    if not isinstance(signature, Mapping):
        failures.append(
            _fail(
                AttestationFailCode.INVALID_SIGNATURE,
                "reviewer_signature object required",
            )
        )
    else:
        signer_id = str(signature.get("signer_id") or "")
        signature_hex = str(signature.get("signature_hex") or "")
        if not signer_id or signer_id not in trusted_signer_secrets:
            failures.append(
                _fail(
                    AttestationFailCode.UNTRUSTED_SIGNER,
                    f"signer_id {signer_id!r} not in trusted registry",
                )
            )
        elif signer_id in revoked:
            failures.append(
                _fail(
                    AttestationFailCode.REVOKED_REVIEW,
                    f"signer_id {signer_id!r} revoked",
                )
            )
        else:
            expected_sig = sign_manifest(
                manifest,
                signer_id=signer_id,
                secret=trusted_signer_secrets[signer_id],
            )["signature_hex"]
            if not signature_hex or not hmac.compare_digest(signature_hex, expected_sig):
                failures.append(
                    _fail(
                        AttestationFailCode.INVALID_SIGNATURE,
                        "HMAC signature mismatch over canonical manifest",
                    )
                )

    ok = not failures
    calib_version = (
        str(manifest.get("calibration_version"))
        if manifest.get("calibration_version") not in (None, "")
        else None
    )
    return AttestationVerdict(
        ok=ok,
        failures=tuple(failures),
        artifact_digest=expected_digest or None,
        policy_version=str(manifest.get("policy_version") or POLICY_VERSION),
        calibration_version=calib_version,
        authenticates_physical_correctness=False,
        authenticates_assertion_and_provenance=ok,
        lenr_proved=False,
    )


def reject_sha_string_alone(digest_candidate: str) -> AttestationVerdict:
    """Never grant approval merely because a string looks like a SHA."""
    text = (digest_candidate or "").strip().lower()
    looks_hex = len(text) in {40, 64} and all(
        ch in "0123456789abcdef" for ch in text
    )
    detail = (
        "digest-looking string alone is not attestation; "
        "verify raw bytes + trusted signer"
        if looks_hex
        else "string alone is not attestation"
    )
    return AttestationVerdict(
        ok=False,
        failures=(_fail(AttestationFailCode.LOOKS_LIKE_SHA_ONLY, detail),),
        artifact_digest=text if looks_hex else None,
        authenticates_physical_correctness=False,
        authenticates_assertion_and_provenance=False,
        lenr_proved=False,
    )
