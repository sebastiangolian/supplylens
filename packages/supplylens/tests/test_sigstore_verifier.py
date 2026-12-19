"""Offline, deterministic tests for the native Sigstore verifier.

Fixtures under ``fixtures/sigstore`` are a real Sigstore *staging* bundle and
its staging trusted root recorded by the sigstore-conformance suite (see the
fixture README). They are test-only trust material and never production trust.
Network access is blocked for every test in this module.
"""

import base64
import json
import socket
import sys
from importlib import metadata
from pathlib import Path

import pytest

from supplylens.adapters import (
    SigstoreCheck,
    SigstoreCheckResult,
    SigstoreTrustPolicy,
    SigstoreVerificationResult,
    SigstoreVerifierConfig,
    cryptographic_coverage,
    to_verification_checks,
    verify_sigstore_bundle,
)
from supplylens.application.reporting import (
    CryptographicVerification,
    ExecutionMode,
    build_assessment_report,
    serialize_assessment_report,
)
from supplylens.domain import (
    ArtifactSubject,
    Assessment,
    Digest,
    DomainError,
    EvidenceDocument,
    EvidenceKind,
    Status,
)

FIXTURES = Path(__file__).resolve().parents[3] / "fixtures" / "sigstore"
ARTIFACT = (FIXTURES / "artifact.txt").read_bytes()
BUNDLE = (FIXTURES / "message-signature.sigstore.json").read_bytes()
TRUSTED_ROOT = FIXTURES / "staging-trusted-root.json"
IDENTITY = (
    "https://github.com/sigstore-conformance/extremely-dangerous-public-oidc-beacon"
    "/.github/workflows/extremely-dangerous-oidc-beacon.yml@refs/heads/main"
)
ISSUER = "https://token.actions.githubusercontent.com"
POLICY = SigstoreTrustPolicy(identity=IDENTITY, issuer=ISSUER)
CONFIG = SigstoreVerifierConfig(TRUSTED_ROOT, POLICY)


@pytest.fixture(autouse=True)
def no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("The native verifier must not access the network.")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


def statuses(result: SigstoreVerificationResult) -> dict[SigstoreCheck, Status]:
    return {item.check: item.status for item in result.checks}


def bundle_document() -> dict[str, object]:
    document = json.loads(BUNDLE)
    assert isinstance(document, dict)
    return document


def mutated_root(tmp_path: Path, **changes: object) -> Path:
    document = json.loads(TRUSTED_ROOT.read_bytes())
    document.update(changes)
    path = tmp_path / "trusted-root.json"
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


def assert_not_verified(result: SigstoreVerificationResult) -> None:
    assert result.status is not Status.VERIFIED
    assert result.verified_identity is None
    assert result.verified_issuer is None
    assert all(item.status is not Status.VERIFIED for item in result.checks)
    assert cryptographic_coverage(result) is not CryptographicVerification.PERFORMED


def test_real_staging_bundle_verifies_against_exact_bytes_offline() -> None:
    result = verify_sigstore_bundle(ARTIFACT, BUNDLE, CONFIG)

    assert result.status is Status.VERIFIED
    assert result.reason_code == "SIGSTORE_VERIFIED"
    assert result.verifier == "sigstore-python"
    assert result.verifier_version == metadata.version("sigstore")
    assert result.bundle_media_type == "application/vnd.dev.sigstore.bundle.v0.3+json"
    assert result.verified_identity == IDENTITY
    assert result.verified_issuer == ISSUER
    assert statuses(result) == {
        SigstoreCheck.TRUST_CONFIGURATION: Status.PASSED,
        SigstoreCheck.BUNDLE_PROFILE: Status.PASSED,
        SigstoreCheck.CERTIFICATE_CHAIN: Status.VERIFIED,
        SigstoreCheck.SIGNER_IDENTITY: Status.VERIFIED,
        SigstoreCheck.TRANSPARENCY_LOG: Status.VERIFIED,
        SigstoreCheck.ARTIFACT_SIGNATURE: Status.VERIFIED,
    }
    assert cryptographic_coverage(result) is CryptographicVerification.PERFORMED


def test_verification_result_is_deterministic() -> None:
    first = verify_sigstore_bundle(ARTIFACT, BUNDLE, CONFIG)
    second = verify_sigstore_bundle(ARTIFACT, BUNDLE.decode("utf-8"), CONFIG)
    assert first == second


def test_tampered_artifact_bytes_fail() -> None:
    result = verify_sigstore_bundle(ARTIFACT + b"\n", BUNDLE, CONFIG)

    assert result.status is Status.FAILED
    assert result.reason_code == "SIGSTORE_VERIFICATION_FAILED"
    assert statuses(result)[SigstoreCheck.ARTIFACT_SIGNATURE] is Status.FAILED
    assert_not_verified(result)
    assert cryptographic_coverage(result) is CryptographicVerification.PARTIAL


def test_digest_match_alone_is_not_authenticity() -> None:
    document = bundle_document()
    signature = document["messageSignature"]
    assert isinstance(signature, dict)
    raw = bytearray(base64.b64decode(signature["signature"]))
    raw[-1] ^= 0x01
    signature["signature"] = base64.b64encode(bytes(raw)).decode()

    result = verify_sigstore_bundle(ARTIFACT, json.dumps(document), CONFIG)

    assert result.status is Status.FAILED
    assert_not_verified(result)


@pytest.mark.parametrize(
    ("identity", "issuer"),
    [
        (IDENTITY + "-other", ISSUER),
        (
            "https://github.com/example/other/.github/workflows/x.yml@refs/heads/main",
            ISSUER,
        ),
        (IDENTITY, "https://accounts.google.com"),
        (IDENTITY, "https://token.actions.githubusercontent.com/"),
    ],
)
def test_identity_or_issuer_mismatch_fails(identity: str, issuer: str) -> None:
    config = SigstoreVerifierConfig(TRUSTED_ROOT, SigstoreTrustPolicy(identity, issuer))

    result = verify_sigstore_bundle(ARTIFACT, BUNDLE, config)

    assert result.status is Status.FAILED
    assert statuses(result)[SigstoreCheck.SIGNER_IDENTITY] is Status.FAILED
    assert_not_verified(result)


def test_corrupted_inclusion_proof_fails() -> None:
    document = bundle_document()
    material = document["verificationMaterial"]
    assert isinstance(material, dict)
    proof = material["tlogEntries"][0]["inclusionProof"]
    proof["rootHash"] = base64.b64encode(b"\x00" * 32).decode()

    result = verify_sigstore_bundle(ARTIFACT, json.dumps(document), CONFIG)

    assert result.status is Status.FAILED
    assert_not_verified(result)


def test_signed_time_outside_trusted_authority_validity_fails(tmp_path: Path) -> None:
    document = json.loads(TRUSTED_ROOT.read_bytes())
    for authority in document["timestampAuthorities"]:
        authority["validFor"] = {
            "start": "2020-01-01T00:00:00Z",
            "end": "2020-01-02T00:00:00Z",
        }
    path = tmp_path / "trusted-root.json"
    path.write_text(json.dumps(document), encoding="utf-8")

    result = verify_sigstore_bundle(
        ARTIFACT, BUNDLE, SigstoreVerifierConfig(path, POLICY)
    )

    assert result.status is Status.FAILED
    assert_not_verified(result)


def test_unrelated_trusted_root_fails() -> None:
    config = SigstoreVerifierConfig(FIXTURES / "unrelated-trusted-root.json", POLICY)

    result = verify_sigstore_bundle(ARTIFACT, BUNDLE, config)

    assert result.status is Status.FAILED
    assert_not_verified(result)


@pytest.mark.parametrize(
    "bundle",
    [
        b"",
        b"not json",
        b"[]",
        b'{"verificationMaterial": {}}',
        b'{"mediaType": "application/vnd.dev.sigstore.bundle.v0.3+json"}',
    ],
)
def test_malformed_bundle_fails(bundle: bytes) -> None:
    result = verify_sigstore_bundle(ARTIFACT, bundle, CONFIG)

    assert result.status is Status.FAILED
    assert result.reason_code == "SIGSTORE_BUNDLE_MALFORMED"
    assert_not_verified(result)
    assert cryptographic_coverage(result) is CryptographicVerification.NOT_PERFORMED


def test_bundle_rejected_by_library_invariants_fails() -> None:
    document = bundle_document()
    material = document["verificationMaterial"]
    assert isinstance(material, dict)
    del material["certificate"]

    result = verify_sigstore_bundle(ARTIFACT, json.dumps(document), CONFIG)

    assert result.status is Status.FAILED
    assert result.reason_code == "SIGSTORE_BUNDLE_MALFORMED"
    assert statuses(result)[SigstoreCheck.TRUST_CONFIGURATION] is Status.PASSED
    assert_not_verified(result)


def test_oversized_bundle_fails_before_parsing() -> None:
    result = verify_sigstore_bundle(ARTIFACT, b" " * (1024 * 1024 + 1), CONFIG)
    assert result.reason_code == "SIGSTORE_BUNDLE_SIZE_LIMIT_EXCEEDED"
    assert_not_verified(result)


@pytest.mark.parametrize(
    ("media_type", "code"),
    [
        (
            "application/vnd.dev.sigstore.bundle+json;version=0.1",
            "SIGSTORE_BUNDLE_VERSION_UNSUPPORTED",
        ),
        (
            "application/vnd.dev.sigstore.bundle.v0.4+json",
            "SIGSTORE_BUNDLE_VERSION_UNSUPPORTED",
        ),
        ("application/json", "SIGSTORE_BUNDLE_MEDIA_TYPE_UNSUPPORTED"),
    ],
)
def test_unsupported_bundle_versions_are_explicit(media_type: str, code: str) -> None:
    document = bundle_document()
    document["mediaType"] = media_type

    result = verify_sigstore_bundle(ARTIFACT, json.dumps(document), CONFIG)

    assert result.status is Status.UNSUPPORTED
    assert result.reason_code == code
    assert result.bundle_media_type == media_type
    assert_not_verified(result)


def test_dsse_attestation_bundle_is_unsupported() -> None:
    bundle = (FIXTURES / "dsse.sigstore.json").read_bytes()

    result = verify_sigstore_bundle(ARTIFACT, bundle, CONFIG)

    assert result.status is Status.UNSUPPORTED
    assert result.reason_code == "SIGSTORE_BUNDLE_CONTENT_UNSUPPORTED"
    assert_not_verified(result)


def test_unsupported_log_entry_kind_is_explicit() -> None:
    document = bundle_document()
    material = document["verificationMaterial"]
    assert isinstance(material, dict)
    material["tlogEntries"][0]["kindVersion"]["kind"] = "dsse"

    result = verify_sigstore_bundle(ARTIFACT, json.dumps(document), CONFIG)

    assert result.status is Status.UNSUPPORTED
    assert result.reason_code == "SIGSTORE_LOG_ENTRY_KIND_UNSUPPORTED"
    assert_not_verified(result)


def test_missing_bundle_is_missing() -> None:
    result = verify_sigstore_bundle(ARTIFACT, None, CONFIG)
    assert result.status is Status.MISSING
    assert result.reason_code == "SIGSTORE_BUNDLE_MISSING"
    assert_not_verified(result)


@pytest.mark.parametrize(
    ("config", "code"),
    [
        (SigstoreVerifierConfig(None, POLICY), "SIGSTORE_TRUSTED_ROOT_MISSING"),
        (SigstoreVerifierConfig(TRUSTED_ROOT, None), "SIGSTORE_TRUST_POLICY_MISSING"),
        (SigstoreVerifierConfig(None, None), "SIGSTORE_TRUSTED_ROOT_MISSING"),
    ],
)
def test_trust_configuration_is_never_defaulted(
    config: SigstoreVerifierConfig, code: str
) -> None:
    result = verify_sigstore_bundle(ARTIFACT, BUNDLE, config)

    assert result.status is Status.MISSING
    assert result.reason_code == "SIGSTORE_TRUST_CONFIGURATION_MISSING"
    assert result.checks[0].check is SigstoreCheck.TRUST_CONFIGURATION
    assert result.checks[0].reason_code == code
    assert_not_verified(result)


def test_unavailable_trusted_root_file_is_missing(tmp_path: Path) -> None:
    config = SigstoreVerifierConfig(tmp_path / "absent.json", POLICY)

    result = verify_sigstore_bundle(ARTIFACT, BUNDLE, config)

    assert result.status is Status.MISSING
    assert result.reason_code == "SIGSTORE_TRUSTED_ROOT_UNAVAILABLE"
    assert_not_verified(result)


@pytest.mark.parametrize(
    "changes",
    [
        {"certificateAuthorities": []},
        {"tlogs": []},
        {"ctlogs": []},
    ],
)
def test_incomplete_trust_material_is_missing(
    tmp_path: Path, changes: dict[str, object]
) -> None:
    config = SigstoreVerifierConfig(mutated_root(tmp_path, **changes), POLICY)

    result = verify_sigstore_bundle(ARTIFACT, BUNDLE, config)

    assert result.status is Status.MISSING
    assert result.reason_code == "SIGSTORE_TRUST_MATERIAL_INCOMPLETE"
    assert_not_verified(result)


@pytest.mark.parametrize(
    "content",
    [
        "not json",
        json.dumps(
            {"mediaType": "application/vnd.dev.sigstore.trustedroot+json;version=9"}
        ),
    ],
)
def test_invalid_trusted_root_is_an_error(tmp_path: Path, content: str) -> None:
    path = tmp_path / "trusted-root.json"
    path.write_text(content, encoding="utf-8")

    result = verify_sigstore_bundle(
        ARTIFACT, BUNDLE, SigstoreVerifierConfig(path, POLICY)
    )

    assert result.status is Status.ERROR
    assert result.reason_code == "SIGSTORE_TRUSTED_ROOT_INVALID"
    assert_not_verified(result)


def test_missing_optional_extra_is_unsupported(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "sigstore.errors", None)

    result = verify_sigstore_bundle(ARTIFACT, BUNDLE, CONFIG)

    assert result.status is Status.UNSUPPORTED
    assert result.reason_code == "SIGSTORE_VERIFIER_UNAVAILABLE"
    assert_not_verified(result)


def test_unexpected_library_failure_fails_closed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A fake for the library boundary: unexpected runtime failures cannot be
    # produced from recorded fixtures, so the Verifier call is replaced.
    from sigstore.verify import Verifier

    def explode(*_args: object, **_kwargs: object) -> None:
        raise RuntimeError("unexpected")

    monkeypatch.setattr(Verifier, "verify_artifact", explode)

    result = verify_sigstore_bundle(ARTIFACT, BUNDLE, CONFIG)

    assert result.status is Status.ERROR
    assert result.reason_code == "SIGSTORE_VERIFIER_ERROR"
    assert_not_verified(result)


def test_artifact_must_be_exact_bytes() -> None:
    with pytest.raises(DomainError):
        verify_sigstore_bundle(ARTIFACT.decode(), BUNDLE, CONFIG)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("identity", "issuer"),
    [("", ISSUER), (IDENTITY, " "), (f" {IDENTITY}", ISSUER), ("x" * 1025, ISSUER)],
)
def test_trust_policy_requires_exact_values(identity: str, issuer: str) -> None:
    with pytest.raises(DomainError):
        SigstoreTrustPolicy(identity, issuer)


def test_result_cannot_claim_verified_with_incomplete_checks() -> None:
    verified = verify_sigstore_bundle(ARTIFACT, BUNDLE, CONFIG)
    downgraded = tuple(
        SigstoreCheckResult(item.check, Status.UNKNOWN, "X", "x")
        if item.check is SigstoreCheck.TRANSPARENCY_LOG
        else item
        for item in verified.checks
    )
    with pytest.raises(DomainError):
        SigstoreVerificationResult(
            status=Status.VERIFIED,
            reason_code="SIGSTORE_VERIFIED",
            message="claimed",
            verifier="sigstore-python",
            verifier_version="0",
            profile="p",
            bundle_media_type=None,
            artifact_sha256="0" * 64,
            checks=downgraded,
            verified_identity=IDENTITY,
            verified_issuer=ISSUER,
        )


def native_assessment(result: SigstoreVerificationResult) -> Assessment:
    return Assessment(
        "assessment-native",
        ArtifactSubject("artifact.txt", (Digest("sha256", result.artifact_sha256),)),
        evidence=(
            EvidenceDocument(
                "bundle-1",
                EvidenceKind.SIGNATURE_BUNDLE,
                "sigstore-bundle",
                "message-signature.sigstore.json",
                Status.PASSED,
                validation_status=Status.PASSED,
                subject_binding_status=Status.PASSED,
            ),
        ),
        checks=to_verification_checks(result, evidence_id="bundle-1"),
    )


def test_native_report_identifies_verifier_profile_and_checks() -> None:
    result = verify_sigstore_bundle(ARTIFACT, BUNDLE, CONFIG)

    report = build_assessment_report(
        native_assessment(result),
        execution_mode=ExecutionMode.NATIVE,
        cryptographic_verification=cryptographic_coverage(result),
    )

    assert report["execution_mode"] == "native"
    assert report["cryptographic_verification"] == "performed"
    assessment = report["assessment"]
    assert isinstance(assessment, dict)
    checks = {item["id"]: item for item in assessment["checks"]}
    summary = checks["sigstore.verification"]
    assert summary["status"] == "verified"
    assert f"sigstore-python {metadata.version('sigstore')}" in summary["message"]
    assert "Supported profile: Sigstore bundle v0.2/v0.3" in summary["message"]
    assert {check.value for check in SigstoreCheck} <= set(checks)
    assert serialize_assessment_report(
        native_assessment(result),
        execution_mode=ExecutionMode.NATIVE,
        cryptographic_verification=cryptographic_coverage(result),
    ) == serialize_assessment_report(
        native_assessment(verify_sigstore_bundle(ARTIFACT, BUNDLE, CONFIG)),
        execution_mode=ExecutionMode.NATIVE,
        cryptographic_verification=cryptographic_coverage(result),
    )


def test_native_report_for_failed_verification_is_partial_and_unverified() -> None:
    result = verify_sigstore_bundle(ARTIFACT + b"x", BUNDLE, CONFIG)

    report = build_assessment_report(
        native_assessment(result),
        execution_mode=ExecutionMode.NATIVE,
        cryptographic_verification=cryptographic_coverage(result),
    )

    assert report["cryptographic_verification"] == "partial"
    assessment = report["assessment"]
    assert isinstance(assessment, dict)
    assert all(item["status"] != "verified" for item in assessment["checks"])


def test_browser_demo_report_still_cannot_claim_native_verification() -> None:
    result = verify_sigstore_bundle(ARTIFACT, BUNDLE, CONFIG)
    with pytest.raises(DomainError):
        build_assessment_report(
            native_assessment(result),
            execution_mode=ExecutionMode.BROWSER_DEMO,
            cryptographic_verification=cryptographic_coverage(result),
        )
