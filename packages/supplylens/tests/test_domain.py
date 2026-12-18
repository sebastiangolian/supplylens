"""Unit tests for immutable SupplyLens domain primitives."""

from __future__ import annotations

import pytest

from supplylens.domain import (
    ArtifactSubject,
    Assessment,
    Digest,
    EvidenceDocument,
    EvidenceKind,
    Status,
    VerificationCheck,
)


def sample_subject() -> ArtifactSubject:
    return ArtifactSubject(
        artifact_id="artifact-1",
        name="demo.whl",
        digests=(Digest("SHA256", "A" * 64),),
    )


def test_digest_normalizes_algorithm_and_hex_value() -> None:
    digest = Digest(" SHA256 ", "A" * 64)
    assert digest.algorithm == "sha256"
    assert digest.value == "a" * 64


@pytest.mark.parametrize(
    ("algorithm", "value"),
    [
        ("", "abcd"),
        ("sha256", ""),
        ("sha256", "not-hex"),
        ("sha256", "a" * 63),
        ("SHA-256", "a" * 65),
    ],
)
def test_digest_rejects_invalid_values(algorithm: str, value: str) -> None:
    with pytest.raises(ValueError):
        Digest(algorithm, value)


def test_artifact_subject_requires_digest() -> None:
    with pytest.raises(ValueError, match="at least one digest"):
        ArtifactSubject(artifact_id="artifact-1", digests=())


def test_artifact_subject_rejects_duplicate_digest_algorithms() -> None:
    with pytest.raises(ValueError, match="cannot repeat"):
        ArtifactSubject(
            artifact_id="artifact-1",
            digests=(Digest("sha256", "a" * 64), Digest("SHA256", "b" * 64)),
        )


def test_assessment_rejects_duplicate_evidence_ids() -> None:
    evidence = EvidenceDocument(
        evidence_id="sbom-1",
        kind=EvidenceKind.SBOM,
        format="cyclonedx",
        source_label="sample.json",
    )
    with pytest.raises(ValueError, match="Evidence IDs must be unique"):
        Assessment("assessment-1", sample_subject(), evidence=(evidence, evidence))


def test_assessment_preserves_non_success_statuses() -> None:
    check = VerificationCheck(
        check_id="provenance-present",
        kind="evidence_presence",
        status=Status.MISSING,
        reason_code="PROVENANCE_MISSING",
        message="No provenance evidence was supplied.",
    )
    assessment = Assessment("assessment-1", sample_subject(), checks=(check,))
    assert assessment.checks[0].status is Status.MISSING
    assert Status.UNSUPPORTED.value == "unsupported"
    assert Status.NOT_APPLICABLE.value == "not_applicable"


def test_verification_check_requires_explanation() -> None:
    with pytest.raises(ValueError, match="message must not be empty"):
        VerificationCheck("check-1", "digest", Status.UNKNOWN, "DIGEST_UNKNOWN", " ")
