"""Assessment report contract, determinism and trust-boundary tests."""

import json
from pathlib import Path

import pytest

from supplylens.application.reporting import (
    CryptographicVerification,
    ExecutionMode,
    build_assessment_report,
    canonical_json,
    digest_to_contract,
    serialize_assessment_report,
    serialize_digest,
)
from supplylens.domain import (
    ArtifactSubject,
    Assessment,
    Digest,
    DomainError,
    EvidenceDocument,
    EvidenceKind,
    Status,
    VerificationCheck,
)


def assessment() -> Assessment:
    return Assessment(
        "assessment-1",
        ArtifactSubject(
            "artifact-1",
            (Digest("SHA256", "AB" * 32),),
            name="release.whl",
            media_type="application/zip",
        ),
        evidence=(
            EvidenceDocument(
                "sbom-1",
                EvidenceKind.SBOM,
                "cyclonedx",
                "sbom.json",
                Status.PASSED,
                "1.6",
                validation_status=Status.PASSED,
                subject_binding_status=Status.PASSED,
            ),
            EvidenceDocument(
                "prov-1",
                EvidenceKind.PROVENANCE,
                "in-toto",
                "statement.json",
                Status.PASSED,
                validation_status=Status.UNKNOWN,
                subject_binding_status=Status.MISSING,
            ),
        ),
        checks=(
            VerificationCheck(
                "sbom-schema",
                "schema_validation",
                Status.PASSED,
                "SCHEMA_VALID",
                "SBOM passed supported schema validation.",
                ("sbom-1",),
            ),
        ),
    )


def test_browser_demo_report_is_contract_v1_and_never_claims_crypto() -> None:
    report = build_assessment_report(assessment())
    assert report["schema_version"] == "1"
    assert report["execution_mode"] == "browser_demo"
    assert report["cryptographic_verification"] == "not_performed"
    assert (
        "Browser demo mode does not perform native Sigstore" in report["limitations"][0]
    )
    checks = report["assessment"]["checks"]
    crypto = next(
        item for item in checks if item["kind"] == "cryptographic_verification"
    )
    assert crypto["status"] == "not_applicable"
    assert crypto["reason_code"] == "CRYPTOGRAPHIC_VERIFICATION_NOT_PERFORMED"


def test_report_preserves_unknown_and_missing_evidence_outcomes() -> None:
    report = build_assessment_report(assessment())
    evidence = {item["id"]: item for item in report["assessment"]["evidence"]}
    assert evidence["sbom-1"]["status"] == "passed"
    assert evidence["prov-1"]["status"] == "unknown"
    assert evidence["prov-1"]["subject_binding"] == "missing"


def test_native_report_can_declare_performed_crypto_without_browser_claim() -> None:
    report = build_assessment_report(
        assessment(),
        execution_mode=ExecutionMode.NATIVE,
        cryptographic_verification=CryptographicVerification.PERFORMED,
    )
    assert report["execution_mode"] == "native"
    assert report["cryptographic_verification"] == "performed"
    assert not any(
        item["kind"] == "cryptographic_verification"
        for item in report["assessment"]["checks"]
    )


def test_partial_crypto_is_explicit_and_adds_limitation_check() -> None:
    report = build_assessment_report(
        assessment(),
        execution_mode=ExecutionMode.NATIVE,
        cryptographic_verification=CryptographicVerification.PARTIAL,
    )
    assert report["cryptographic_verification"] == "partial"
    assert any("partial" in item.lower() for item in report["limitations"])
    crypto = next(
        item
        for item in report["assessment"]["checks"]
        if item["kind"] == "cryptographic_verification"
    )
    assert crypto["status"] == "unknown"


def test_browser_demo_rejects_performed_or_partial_crypto() -> None:
    with pytest.raises(DomainError):
        build_assessment_report(
            assessment(),
            cryptographic_verification=CryptographicVerification.PERFORMED,
        )
    with pytest.raises(DomainError):
        build_assessment_report(
            assessment(),
            cryptographic_verification=CryptographicVerification.PARTIAL,
        )


def test_report_and_digest_contract_versions_are_rejected_when_unknown() -> None:
    with pytest.raises(DomainError):
        build_assessment_report(assessment(), contract_version="2")
    with pytest.raises(DomainError):
        digest_to_contract(Digest("sha256", "ab" * 32), contract_version="2")


def test_digest_v1_projection_and_canonical_encoding() -> None:
    digest = Digest("SHA256", "AB" * 32)
    assert digest_to_contract(digest) == {
        "algorithm": "sha256",
        "value": "ab" * 32,
    }
    assert serialize_digest(digest) == '{"algorithm":"sha256","value":"abababababababababababababababababababababababababababababababab"}'


def test_report_serialization_is_stable_and_canonical() -> None:
    first = serialize_assessment_report(assessment())
    second = serialize_assessment_report(assessment())
    assert first == second
    assert first == canonical_json(json.loads(first))
    assert json.loads(first)["tool"] == {"name": "supplylens", "version": "0.1.0"}


def test_canonical_json_rejects_non_json_values_and_non_finite_numbers() -> None:
    with pytest.raises(DomainError):
        canonical_json({"value": object()})  # type: ignore[dict-item]
    with pytest.raises(DomainError):
        canonical_json({"value": float("nan")})


def test_generated_report_matches_existing_v1_schema_shape() -> None:
    root = Path(__file__).resolve().parents[3]
    schema = json.loads(
        (root / "contracts/json-schema/assessment-report-v1.schema.json").read_text(
            encoding="utf-8"
        )
    )
    report = build_assessment_report(assessment())
    assert set(report) == set(schema["required"])
    assert report["schema_version"] == schema["properties"]["schema_version"]["const"]
    assert report["execution_mode"] in schema["properties"]["execution_mode"]["enum"]
    assert (
        report["cryptographic_verification"]
        == schema["properties"]["cryptographic_verification"]["enum"][1]
    )
    report_assessment = report["assessment"]
    assert set(report_assessment).issubset(
        set(schema["properties"]["assessment"]["properties"])
    )
    for evidence in report_assessment["evidence"]:
        assert set(evidence).issubset(
            set(
                schema["properties"]["assessment"]["properties"]["evidence"]["items"][
                    "properties"
                ]
            )
        )
    for check in report_assessment["checks"]:
        assert set(check).issubset(
            set(
                schema["properties"]["assessment"]["properties"]["checks"]["items"][
                    "properties"
                ]
            )
        )


def test_unperformed_checks_cannot_be_reported_as_successful() -> None:
    passed = VerificationCheck(
        "signature",
        "signature_verification",
        Status.PASSED,
        "SIGNATURE_PASSED",
        "Signature passed.",
    )
    with pytest.raises(DomainError):
        build_assessment_report(assessment(), unperformed_checks=(passed,))


def test_not_applicable_evidence_dimensions_are_not_promoted_to_passed() -> None:
    item = EvidenceDocument(
        "signature-1",
        EvidenceKind.SIGNATURE_BUNDLE,
        "sigstore-bundle",
        "bundle.json",
        Status.PASSED,
        validation_status=Status.NOT_APPLICABLE,
        subject_binding_status=Status.UNKNOWN,
    )
    source = Assessment(
        "assessment-crypto",
        ArtifactSubject("artifact-crypto", (Digest("sha256", "aa" * 32),)),
        evidence=(item,),
    )
    report = build_assessment_report(source)
    assert report["assessment"]["evidence"][0]["status"] == "not_applicable"


def test_digest_projection_matches_digest_v1_schema() -> None:
    root = Path(__file__).resolve().parents[3]
    schema = json.loads(
        (root / "contracts/json-schema/digest-v1.schema.json").read_text(
            encoding="utf-8"
        )
    )
    digest = digest_to_contract(Digest("sha256", "ab" * 32))
    assert set(digest) == set(schema["required"])
    assert set(digest).issubset(set(schema["properties"]))
