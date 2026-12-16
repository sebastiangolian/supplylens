"""Pure deterministic input normalization and assessment pipeline."""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from enum import StrEnum

from supplylens.domain.artifact import ArtifactSubject
from supplylens.domain.digest import Digest
from supplylens.domain.errors import DomainError, ErrorCode
from supplylens.domain.evidence import EvidenceDocument, EvidenceKind, EvidenceSubject
from supplylens.domain.status import Status
from supplylens.domain.validation import ValidationIssue, ValidationResult


class ProcessingState(StrEnum):
    """Observable stages of a single in-memory processing run."""

    RECEIVED = "received"
    NORMALIZED = "normalized"
    STRUCTURALLY_VALIDATED = "structurally_validated"
    SEMANTICALLY_VALIDATED = "semantically_validated"
    CORRELATED = "correlated"
    AGGREGATED = "aggregated"
    REJECTED = "rejected"


_ALLOWED_TRANSITIONS: dict[ProcessingState, frozenset[ProcessingState]] = {
    ProcessingState.RECEIVED: frozenset({ProcessingState.NORMALIZED}),
    ProcessingState.NORMALIZED: frozenset({ProcessingState.STRUCTURALLY_VALIDATED}),
    ProcessingState.STRUCTURALLY_VALIDATED: frozenset(
        {ProcessingState.SEMANTICALLY_VALIDATED, ProcessingState.REJECTED}
    ),
    ProcessingState.SEMANTICALLY_VALIDATED: frozenset(
        {ProcessingState.CORRELATED, ProcessingState.REJECTED}
    ),
    ProcessingState.CORRELATED: frozenset({ProcessingState.AGGREGATED}),
    ProcessingState.AGGREGATED: frozenset(),
    ProcessingState.REJECTED: frozenset(),
}


def transition(
    current: ProcessingState, target: ProcessingState
) -> ProcessingState:
    """Apply one explicitly permitted state transition."""
    if target not in _ALLOWED_TRANSITIONS[current]:
        raise DomainError(
            ErrorCode.INVALID_VALUE,
            f"Invalid processing transition: {current.value} -> {target.value}.",
        )
    return target


@dataclass(frozen=True, slots=True)
class EvidenceCorrelation:
    """Subject-to-artifact digest correlation for one evidence document."""

    evidence_id: str
    status: Status
    matched_algorithms: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class ProcessingResult:
    """Deterministic output of the pure processing pipeline."""

    subject: ArtifactSubject | None
    evidence: tuple[EvidenceDocument, ...]
    structural_validation: ValidationResult
    semantic_validation: ValidationResult
    correlations: tuple[EvidenceCorrelation, ...]
    status: Status
    state: ProcessingState
    transitions: tuple[ProcessingState, ...]
    issues: tuple[ValidationIssue, ...]


def _mapping(value: object) -> Mapping[str, object] | None:
    if isinstance(value, Mapping) and all(isinstance(key, str) for key in value):
        return value
    return None


def _text(value: object) -> str | None:
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


def _optional_text(
    raw: Mapping[str, object],
    key: str,
    path: str,
    issues: list[ValidationIssue],
) -> str | None:
    value = raw.get(key)
    if value is None:
        return None
    if isinstance(value, str):
        return value.strip() or None
    issues.append(
        ValidationIssue(
            "INPUT_OPTIONAL_STRING_INVALID",
            f"{key} must be a string when provided.",
            path,
        )
    )
    return None


def _normalize_digest(
    value: object, path: str
) -> tuple[Digest | None, ValidationIssue | None]:
    raw = _mapping(value)
    if raw is None:
        return None, ValidationIssue(
            "INPUT_DIGEST_NOT_OBJECT", "Digest must be an object.", path
        )
    algorithm = _text(raw.get("algorithm"))
    digest_value = _text(raw.get("value"))
    if algorithm is None or digest_value is None:
        return None, ValidationIssue(
            "INPUT_DIGEST_FIELDS_REQUIRED",
            "Digest requires non-empty algorithm and value strings.",
            path,
        )
    try:
        return Digest(algorithm, digest_value), None
    except DomainError:
        return None, ValidationIssue(
            "INPUT_DIGEST_INVALID",
            "Digest algorithm or hexadecimal value is invalid.",
            path,
        )


def _normalize_evidence(
    raw: Mapping[str, object], index: int
) -> tuple[EvidenceDocument | None, list[ValidationIssue]]:
    path = f"evidence[{index}]"
    issues: list[ValidationIssue] = []
    evidence_id = _text(raw.get("id"))
    kind_text = _text(raw.get("kind"))
    evidence_format = _text(raw.get("format"))
    source_label = _text(raw.get("source_label"))

    if evidence_id is None:
        issues.append(
            ValidationIssue(
                "EVIDENCE_ID_REQUIRED", "Evidence ID is required.", f"{path}.id"
            )
        )
    if kind_text is None:
        issues.append(
            ValidationIssue(
                "EVIDENCE_KIND_REQUIRED", "Evidence kind is required.", f"{path}.kind"
            )
        )
    if evidence_format is None:
        issues.append(
            ValidationIssue(
                "EVIDENCE_FORMAT_REQUIRED",
                "Evidence format is required.",
                f"{path}.format",
            )
        )
    if source_label is None:
        source_label = evidence_id or f"evidence-{index}"

    try:
        kind = EvidenceKind(kind_text) if kind_text is not None else None
    except ValueError:
        kind = None
        issues.append(
            ValidationIssue(
                "EVIDENCE_KIND_UNSUPPORTED",
                "Evidence kind is not supported.",
                f"{path}.kind",
            )
        )
    if evidence_id is None or kind is None or evidence_format is None:
        return None, issues

    format_version = _optional_text(
        raw, "format_version", f"{path}.format_version", issues
    )
    subject: EvidenceSubject | None = None
    raw_subject = raw.get("subject")
    if raw_subject is not None:
        subject_map = _mapping(raw_subject)
        if subject_map is None:
            issues.append(
                ValidationIssue(
                    "EVIDENCE_SUBJECT_NOT_OBJECT",
                    "Evidence subject must be an object.",
                    f"{path}.subject",
                )
            )
        else:
            raw_digests = subject_map.get("digests")
            if not isinstance(raw_digests, list):
                issues.append(
                    ValidationIssue(
                        "EVIDENCE_SUBJECT_DIGESTS_REQUIRED",
                        "Evidence subject digests must be an array.",
                        f"{path}.subject.digests",
                    )
                )
            elif not raw_digests:
                issues.append(
                    ValidationIssue(
                        "EVIDENCE_SUBJECT_DIGESTS_EMPTY",
                        "Evidence subject must contain at least one digest.",
                        f"{path}.subject.digests",
                    )
                )
            else:
                digests: list[Digest] = []
                for digest_index, raw_digest in enumerate(raw_digests):
                    digest, issue = _normalize_digest(
                        raw_digest, f"{path}.subject.digests[{digest_index}]"
                    )
                    if issue is not None:
                        issues.append(issue)
                    elif digest is not None:
                        digests.append(digest)
                if digests and len(digests) == len(raw_digests):
                    try:
                        subject = EvidenceSubject(
                            tuple(digests),
                            _optional_text(
                                subject_map, "name", f"{path}.subject.name", issues
                            ),
                        )
                    except DomainError:
                        issues.append(
                            ValidationIssue(
                                "EVIDENCE_SUBJECT_INVALID",
                                "Evidence subject violates domain invariants.",
                                f"{path}.subject",
                            )
                        )

    document = EvidenceDocument(
        evidence_id=evidence_id,
        kind=kind,
        format=evidence_format,
        source_label=source_label,
        format_version=format_version,
        subject=subject,
        parse_status=Status.UNKNOWN,
        validation_status=Status.UNKNOWN,
        subject_binding_status=Status.UNKNOWN,
    )
    return document, issues


def _aggregate(statuses: tuple[Status, ...]) -> Status:
    """Conservative aggregation: uncertainty can never become success."""
    for status in (
        Status.ERROR,
        Status.FAILED,
        Status.UNSUPPORTED,
        Status.MISSING,
        Status.UNKNOWN,
    ):
        if status in statuses:
            return status
    if statuses and all(status is Status.NOT_APPLICABLE for status in statuses):
        return Status.NOT_APPLICABLE
    return Status.PASSED if statuses else Status.MISSING


def process_assessment(payload: Mapping[str, object]) -> ProcessingResult:
    """Normalize and assess untrusted mapping input without I/O or hidden defaults."""
    states = [ProcessingState.RECEIVED]
    state = transition(states[-1], ProcessingState.NORMALIZED)
    states.append(state)
    issues: list[ValidationIssue] = []

    artifact_id = _text(payload.get("artifact_id"))
    if artifact_id is None:
        issues.append(
            ValidationIssue(
                "ARTIFACT_ID_REQUIRED", "Artifact ID is required.", "artifact_id"
            )
        )

    raw_digests = payload.get("artifact_digests")
    artifact_digests: list[Digest] = []
    raw_digest_count = len(raw_digests) if isinstance(raw_digests, list) else 0
    if not isinstance(raw_digests, list) or not raw_digests:
        issues.append(
            ValidationIssue(
                "ARTIFACT_DIGESTS_REQUIRED",
                "At least one artifact digest is required.",
                "artifact_digests",
            )
        )
    else:
        for index, raw_digest in enumerate(raw_digests):
            digest, issue = _normalize_digest(
                raw_digest, f"artifact_digests[{index}]"
            )
            if issue is not None:
                issues.append(issue)
            elif digest is not None:
                artifact_digests.append(digest)

    subject: ArtifactSubject | None = None
    if (
        artifact_id is not None
        and artifact_digests
        and len(artifact_digests) == raw_digest_count
    ):
        try:
            subject = ArtifactSubject(
                artifact_id=artifact_id,
                digests=tuple(artifact_digests),
                name=_optional_text(payload, "name", "name", issues),
                media_type=_optional_text(
                    payload, "media_type", "media_type", issues
                ),
            )
        except DomainError:
            issues.append(
                ValidationIssue(
                    "ARTIFACT_SUBJECT_INVALID",
                    "Artifact subject violates domain invariants.",
                    "artifact_digests",
                )
            )

    raw_evidence = payload.get("evidence", [])
    normalized_evidence: list[EvidenceDocument] = []
    if not isinstance(raw_evidence, list):
        issues.append(
            ValidationIssue(
                "EVIDENCE_NOT_ARRAY", "Evidence must be an array.", "evidence"
            )
        )
    else:
        for index, raw_item in enumerate(raw_evidence):
            evidence_map = _mapping(raw_item)
            if evidence_map is None:
                issues.append(
                    ValidationIssue(
                        "EVIDENCE_NOT_OBJECT",
                        "Evidence entry must be an object.",
                        f"evidence[{index}]",
                    )
                )
                continue
            document, document_issues = _normalize_evidence(evidence_map, index)
            issues.extend(document_issues)
            if document is not None:
                normalized_evidence.append(document)

    state = transition(state, ProcessingState.STRUCTURALLY_VALIDATED)
    states.append(state)
    structural = ValidationResult(
        Status.FAILED if issues else Status.PASSED, tuple(issues)
    )
    if issues or subject is None:
        state = transition(state, ProcessingState.REJECTED)
        states.append(state)
        return ProcessingResult(
            subject,
            tuple(normalized_evidence),
            structural,
            ValidationResult(Status.NOT_APPLICABLE),
            (),
            Status.FAILED,
            state,
            tuple(states),
            tuple(issues),
        )

    semantic_issues: list[ValidationIssue] = []
    evidence_ids = [item.evidence_id for item in normalized_evidence]
    if len(evidence_ids) != len(set(evidence_ids)):
        semantic_issues.append(
            ValidationIssue(
                "EVIDENCE_ID_DUPLICATE",
                "Evidence IDs must be unique.",
                "evidence",
            )
        )
    for index, document in enumerate(normalized_evidence):
        if document.subject is not None:
            algorithms = [item.algorithm for item in document.subject.digests]
            if len(algorithms) != len(set(algorithms)):
                semantic_issues.append(
                    ValidationIssue(
                        "EVIDENCE_DIGEST_ALGORITHM_DUPLICATE",
                        "Evidence subject repeats a digest algorithm.",
                        f"evidence[{index}].subject.digests",
                    )
                )

    state = transition(state, ProcessingState.SEMANTICALLY_VALIDATED)
    states.append(state)
    semantic = ValidationResult(
        Status.FAILED if semantic_issues else Status.PASSED,
        tuple(semantic_issues),
    )
    issues.extend(semantic_issues)
    if semantic_issues:
        state = transition(state, ProcessingState.REJECTED)
        states.append(state)
        return ProcessingResult(
            subject,
            tuple(normalized_evidence),
            structural,
            semantic,
            (),
            Status.FAILED,
            state,
            tuple(states),
            tuple(issues),
        )

    correlations: list[EvidenceCorrelation] = []
    artifact_by_algorithm = {item.algorithm: item.value for item in subject.digests}
    for document in normalized_evidence:
        if document.subject is None:
            correlation_status = Status.MISSING
            matched: tuple[str, ...] = ()
        else:
            comparable = tuple(
                digest.algorithm
                for digest in document.subject.digests
                if digest.algorithm in artifact_by_algorithm
            )
            matched = tuple(
                algorithm
                for algorithm in comparable
                if any(
                    digest.algorithm == algorithm
                    and digest.value == artifact_by_algorithm[algorithm]
                    for digest in document.subject.digests
                )
            )
            if not comparable:
                correlation_status = Status.UNKNOWN
            elif len(matched) == len(comparable):
                correlation_status = Status.PASSED
            else:
                correlation_status = Status.FAILED
        correlations.append(
            EvidenceCorrelation(document.evidence_id, correlation_status, matched)
        )

    normalized_evidence = [
        replace(document, subject_binding_status=correlation.status)
        for document, correlation in zip(
            normalized_evidence, correlations, strict=True
        )
    ]
    state = transition(state, ProcessingState.CORRELATED)
    states.append(state)
    evidence_outcomes = tuple(
        status
        for document, correlation in zip(
            normalized_evidence, correlations, strict=True
        )
        for status in (
            document.parse_status,
            document.validation_status,
            correlation.status,
        )
    )
    overall = _aggregate(evidence_outcomes)
    state = transition(state, ProcessingState.AGGREGATED)
    states.append(state)
    return ProcessingResult(
        subject,
        tuple(normalized_evidence),
        structural,
        semantic,
        tuple(correlations),
        overall,
        state,
        tuple(states),
        tuple(issues),
    )
