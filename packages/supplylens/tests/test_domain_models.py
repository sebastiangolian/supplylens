"""Tests for the expanded immutable domain model."""

from dataclasses import FrozenInstanceError

import pytest

from supplylens.domain import (
    Assessment,
    Digest,
    DomainError,
    ErrorCode,
    EvidenceDocument,
    EvidenceKind,
    EvidenceSubject,
    Policy,
    PolicyEvaluation,
    PolicyRule,
    RuleResult,
    Status,
    ValidationIssue,
    ValidationResult,
    VerificationCheck,
)


def test_domain_errors_expose_stable_codes_and_remain_value_errors() -> None:
    with pytest.raises(DomainError) as error:
        Digest("sha256", "xyz")
    assert isinstance(error.value, ValueError)
    assert error.value.code is ErrorCode.INVALID_DIGEST
    assert error.value.code.value == "DOMAIN_INVALID_DIGEST"


def test_evidence_subject_requires_unique_digest_algorithms() -> None:
    with pytest.raises(DomainError) as error:
        EvidenceSubject(
            (Digest("sha256", "aa" * 32), Digest("SHA256", "bb" * 32))
        )
    assert error.value.code is ErrorCode.DUPLICATE_ID


def test_evidence_document_keeps_parse_validation_and_binding_separate() -> None:
    document = EvidenceDocument(
        "evidence-1",
        EvidenceKind.PROVENANCE,
        "in-toto",
        "statement.json",
        parse_status=Status.PASSED,
        subject=EvidenceSubject((Digest("sha256", "ab" * 32),)),
        validation_status=Status.UNKNOWN,
        subject_binding_status=Status.MISSING,
    )
    assert document.parse_status is Status.PASSED
    assert document.validation_status is Status.UNKNOWN
    assert document.subject_binding_status is Status.MISSING


def test_policy_is_data_only_and_rejects_duplicate_rules() -> None:
    rule = PolicyRule(
        "require-sbom",
        "evidence.kind_present",
        parameters=(("kind", "sbom"),),
    )
    with pytest.raises(DomainError) as error:
        Policy("baseline", "1", (rule, rule))
    assert error.value.code is ErrorCode.DUPLICATE_ID


def test_policy_evaluation_preserves_unknown_and_explanation() -> None:
    evaluation = PolicyEvaluation(
        "baseline",
        "1",
        Status.UNKNOWN,
        (RuleResult("issuer", Status.UNKNOWN, "Issuer identity was not checked."),),
    )
    assert evaluation.status is Status.UNKNOWN
    assert evaluation.rules[0].explanation == "Issuer identity was not checked."


def test_validation_cannot_report_success_with_issues() -> None:
    with pytest.raises(DomainError) as error:
        ValidationResult(
            Status.PASSED,
            (ValidationIssue("BAD_FIELD", "Invalid field."),),
        )
    assert error.value.code is ErrorCode.INVALID_VALIDATION_RESULT


def test_assessment_rejects_checks_referencing_unknown_evidence() -> None:
    from supplylens.domain import ArtifactSubject

    subject = ArtifactSubject("artifact-1", (Digest("sha256", "aa" * 32),))
    check = VerificationCheck(
        "check-1",
        "presence",
        Status.PASSED,
        "EVIDENCE_PRESENT",
        "Evidence found.",
        evidence_refs=("not-in-assessment",),
    )
    with pytest.raises(DomainError) as error:
        Assessment("assessment-1", subject, checks=(check,))
    assert error.value.code is ErrorCode.INVALID_VALUE


def test_domain_entities_are_immutable() -> None:
    digest = Digest("sha256", "aa" * 32)
    with pytest.raises(FrozenInstanceError):
        digest.value = "bb"  # type: ignore[misc]
