"""Deterministic processing pipeline tests."""

import pytest

from supplylens.application.pipeline import (
    ProcessingState,
    process_assessment,
    transition,
)
from supplylens.domain.errors import DomainError
from supplylens.domain.status import Status


def payload(
    *, artifact_value: str = "ab12", evidence_subject: object = None
) -> dict[str, object]:
    evidence: dict[str, object] = {
        "id": "prov-1",
        "kind": "provenance",
        "format": "in-toto",
        "source_label": "statement.json",
    }
    if evidence_subject is not None:
        evidence["subject"] = evidence_subject
    return {
        "artifact_id": "artifact-1",
        "artifact_digests": [
            {"algorithm": "SHA256", "value": artifact_value.upper()}
        ],
        "evidence": [evidence],
    }


def test_pipeline_normalizes_input_and_correlates_matching_digest() -> None:
    result = process_assessment(
        payload(
            evidence_subject={
                "digests": [{"algorithm": "sha256", "value": "AB12"}]
            }
        )
    )
    assert result.subject is not None
    assert result.subject.digests[0].value == "ab12"
    assert result.structural_validation.status is Status.PASSED
    assert result.semantic_validation.status is Status.PASSED
    assert result.correlations[0].status is Status.PASSED
    assert result.evidence[0].subject_binding_status is Status.PASSED
    # Digest correlation alone cannot establish parsing or semantic validity.
    assert result.evidence[0].parse_status is Status.UNKNOWN
    assert result.status is Status.UNKNOWN
    assert result.state is ProcessingState.AGGREGATED


def test_missing_subject_remains_missing_and_never_passes() -> None:
    result = process_assessment(payload())
    assert result.correlations[0].status is Status.MISSING
    assert result.status is Status.MISSING


def test_unknown_digest_algorithm_remains_unknown() -> None:
    result = process_assessment(
        payload(
            evidence_subject={
                "digests": [{"algorithm": "sha512", "value": "cd34"}]
            }
        )
    )
    assert result.correlations[0].status is Status.UNKNOWN
    assert result.status is Status.UNKNOWN


def test_mismatching_subject_digest_fails_correlation() -> None:
    result = process_assessment(
        payload(
            evidence_subject={
                "digests": [{"algorithm": "sha256", "value": "ffff"}]
            }
        )
    )
    assert result.correlations[0].status is Status.FAILED
    assert result.status is Status.FAILED


def test_structurally_invalid_input_is_rejected_with_stable_issue() -> None:
    result = process_assessment({"artifact_id": "a", "artifact_digests": []})
    assert result.state is ProcessingState.REJECTED
    assert result.status is Status.FAILED
    assert result.issues[0].code == "ARTIFACT_DIGESTS_REQUIRED"
    assert result.transitions[-1] is ProcessingState.REJECTED


def test_semantic_duplicate_evidence_ids_are_rejected() -> None:
    item = {
        "id": "same",
        "kind": "sbom",
        "format": "cyclonedx",
        "source_label": "sbom.json",
    }
    result = process_assessment(
        {
            "artifact_id": "a",
            "artifact_digests": [{"algorithm": "sha256", "value": "aa"}],
            "evidence": [item, item],
        }
    )
    assert result.structural_validation.status is Status.PASSED
    assert result.semantic_validation.status is Status.FAILED
    assert result.status is Status.FAILED
    assert result.state is ProcessingState.REJECTED


def test_pipeline_is_deterministic_for_identical_input() -> None:
    source = payload(
        evidence_subject={
            "digests": [{"algorithm": "sha256", "value": "ab12"}]
        }
    )
    assert process_assessment(source) == process_assessment(source)


def test_different_artifact_input_changes_result() -> None:
    source = payload(
        evidence_subject={
            "digests": [{"algorithm": "sha256", "value": "ab12"}]
        }
    )
    changed = payload(
        artifact_value="ff00",
        evidence_subject={
            "digests": [{"algorithm": "sha256", "value": "ab12"}]
        },
    )
    assert process_assessment(source).status is Status.UNKNOWN
    assert process_assessment(changed).status is Status.FAILED


def test_state_machine_rejects_skipped_stage() -> None:
    with pytest.raises(DomainError):
        transition(ProcessingState.RECEIVED, ProcessingState.CORRELATED)



def test_conflicting_comparable_digest_fails_correlation() -> None:
    result = process_assessment(
        {
            "artifact_id": "artifact-1",
            "artifact_digests": [
                {"algorithm": "sha256", "value": "aa"},
                {"algorithm": "sha512", "value": "bb"},
            ],
            "evidence": [
                {
                    "id": "prov-1",
                    "kind": "provenance",
                    "format": "in-toto",
                    "source_label": "statement.json",
                    "subject": {
                        "digests": [
                            {"algorithm": "sha256", "value": "aa"},
                            {"algorithm": "sha512", "value": "cc"},
                        ]
                    },
                }
            ],
        }
    )
    assert result.correlations[0].status is Status.FAILED
    assert result.status is Status.FAILED


def test_empty_evidence_subject_digest_list_is_structural_error() -> None:
    result = process_assessment(
        payload(evidence_subject={"digests": []})
    )
    assert result.structural_validation.status is Status.FAILED
    assert result.state is ProcessingState.REJECTED
    assert "EVIDENCE_SUBJECT_DIGESTS_EMPTY" in {
        issue.code for issue in result.issues
    }
