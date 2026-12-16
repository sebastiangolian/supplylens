"""Deterministic, data-only policy evaluation over normalized evidence facts.

The evaluator accepts a closed set of requirement identifiers and scalar
parameters. It never imports, interprets, compiles or executes user code.
"""

from dataclasses import dataclass
from enum import StrEnum

from supplylens.domain.artifact import ArtifactSubject
from supplylens.domain.digest import Digest
from supplylens.domain.errors import DomainError, ErrorCode
from supplylens.domain.evidence import EvidenceKind
from supplylens.domain.policy import Policy, PolicyEvaluation, PolicyRule, RuleResult
from supplylens.domain.status import Status

POLICY_SCHEMA_VERSION = "1"


class Requirement(StrEnum):
    """Closed vocabulary of supported policy requirements."""

    EVIDENCE_REQUIRED = "evidence.required"
    DIGEST_MATCH = "digest.match"
    SCHEMA_VALID = "schema.valid"
    PROVENANCE_PRESENT = "provenance.present"
    ISSUER_IDENTITY = "issuer.identity"


@dataclass(frozen=True, slots=True)
class PolicyEvidence:
    """Normalized evidence facts and independently established outcomes."""

    evidence_id: str
    kind: EvidenceKind
    parse_status: Status
    validation_status: Status
    subject_binding_status: Status
    authenticity_status: Status = Status.UNKNOWN
    subject_digests: tuple[Digest, ...] = ()
    issuer_identity: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.evidence_id, str) or not self.evidence_id.strip():
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "Policy evidence ID must be a non-empty string.",
            )
        if not isinstance(self.kind, EvidenceKind):
            raise DomainError(
                ErrorCode.INVALID_VALUE,
                "Policy evidence kind must be supported.",
            )
        statuses = (
            self.parse_status,
            self.validation_status,
            self.subject_binding_status,
            self.authenticity_status,
        )
        if any(not isinstance(status, Status) for status in statuses):
            raise DomainError(
                ErrorCode.INVALID_VALUE,
                "Policy evidence outcomes must use Status values.",
            )
        if not isinstance(self.subject_digests, tuple) or any(
            not isinstance(item, Digest) for item in self.subject_digests
        ):
            raise DomainError(
                ErrorCode.INVALID_VALUE,
                "Policy evidence digests must be an immutable tuple of Digest values.",
            )
        algorithms = [item.algorithm for item in self.subject_digests]
        if len(algorithms) != len(set(algorithms)):
            raise DomainError(
                ErrorCode.DUPLICATE_ID,
                "Policy evidence cannot repeat subject digest algorithms.",
            )
        if self.issuer_identity is not None and (
            not isinstance(self.issuer_identity, str)
            or not self.issuer_identity.strip()
        ):
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "Issuer identity must be omitted rather than blank.",
            )


@dataclass(frozen=True, slots=True)
class PolicyContext:
    """All inputs that can affect evaluation, supplied as normalized facts."""

    artifact: ArtifactSubject
    evidence: tuple[PolicyEvidence, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.artifact, ArtifactSubject):
            raise DomainError(
                ErrorCode.INVALID_VALUE,
                "Policy context requires an ArtifactSubject.",
            )
        if not isinstance(self.evidence, tuple) or any(
            not isinstance(item, PolicyEvidence) for item in self.evidence
        ):
            raise DomainError(
                ErrorCode.INVALID_VALUE,
                "Policy evidence must be an immutable tuple of PolicyEvidence values.",
            )
        if len(self.evidence) > 1000:
            raise DomainError(
                ErrorCode.INVALID_VALUE,
                "Policy context cannot contain more than 1000 evidence items.",
            )
        ids = [item.evidence_id for item in self.evidence]
        if len(ids) != len(set(ids)):
            raise DomainError(
                ErrorCode.DUPLICATE_ID,
                "Policy evidence IDs must be unique.",
            )


def _parameters(rule: PolicyRule) -> dict[str, str]:
    return dict(rule.parameters)


def _validate_rule(rule: PolicyRule) -> Requirement:
    try:
        requirement = Requirement(rule.requirement)
    except ValueError as error:
        raise DomainError(
            ErrorCode.INVALID_RULE,
            f"Unsupported policy requirement: {rule.requirement}.",
        ) from error

    parameters = _parameters(rule)
    if any(not value.strip() for value in parameters.values()):
        raise DomainError(
            ErrorCode.INVALID_RULE,
            "Policy rule parameter values must not be blank.",
        )
    allowed = {
        Requirement.EVIDENCE_REQUIRED: {"kind"},
        Requirement.DIGEST_MATCH: set(),
        Requirement.SCHEMA_VALID: {"kind"},
        Requirement.PROVENANCE_PRESENT: set(),
        Requirement.ISSUER_IDENTITY: {"issuer"},
    }[requirement]
    if set(parameters) != allowed:
        raise DomainError(
            ErrorCode.INVALID_RULE,
            f"Requirement {requirement.value} requires parameters {sorted(allowed)}.",
        )
    if requirement in {
        Requirement.EVIDENCE_REQUIRED,
        Requirement.SCHEMA_VALID,
    }:
        try:
            EvidenceKind(parameters["kind"])
        except ValueError as error:
            raise DomainError(
                ErrorCode.INVALID_RULE,
                "Policy kind parameter must be a supported evidence kind.",
            ) from error
    if requirement is Requirement.ISSUER_IDENTITY and not parameters["issuer"].strip():
        raise DomainError(
            ErrorCode.INVALID_RULE,
            "Issuer identity requirement must be explicitly configured.",
        )
    return requirement


def _result(
    rule: PolicyRule,
    status: Status,
    reason: str,
    explanation: str,
    refs: tuple[str, ...] = (),
) -> RuleResult:
    return RuleResult(
        rule.rule_id,
        status,
        f"{reason}: {explanation}",
        tuple(sorted(set(refs))),
        reason,
    )


def _status_for_evidence(evidence: PolicyEvidence) -> Status:
    statuses = (evidence.parse_status, evidence.validation_status)
    for status in (
        Status.ERROR,
        Status.FAILED,
        Status.UNSUPPORTED,
        Status.MISSING,
        Status.UNKNOWN,
    ):
        if status in statuses:
            return status
    return Status.PASSED


def _evaluate_evidence_required(rule: PolicyRule, context: PolicyContext) -> RuleResult:
    kind = EvidenceKind(_parameters(rule)["kind"])
    matches = tuple(item for item in context.evidence if item.kind is kind)
    refs = tuple(item.evidence_id for item in matches)
    if not matches:
        return _result(
            rule,
            Status.MISSING,
            "EVIDENCE_REQUIRED_MISSING",
            f"Required {kind.value} evidence was not supplied.",
        )
    statuses = tuple(_status_for_evidence(item) for item in matches)
    if Status.PASSED in statuses:
        return _result(
            rule,
            Status.PASSED,
            "EVIDENCE_REQUIRED_SATISFIED",
            f"Required {kind.value} evidence is present and structurally valid.",
            refs,
        )
    for status in (
        Status.ERROR,
        Status.FAILED,
        Status.UNSUPPORTED,
        Status.MISSING,
        Status.UNKNOWN,
    ):
        if status in statuses:
            return _result(
                rule,
                status,
                f"EVIDENCE_{status.value.upper()}",
                f"No supplied {kind.value} document is currently usable.",
                refs,
            )
    return _result(
        rule,
        Status.MISSING,
        "EVIDENCE_REQUIRED_MISSING",
        f"Required {kind.value} evidence is not available.",
        refs,
    )


def _evaluate_schema_valid(rule: PolicyRule, context: PolicyContext) -> RuleResult:
    kind = EvidenceKind(_parameters(rule)["kind"])
    matches = tuple(item for item in context.evidence if item.kind is kind)
    refs = tuple(item.evidence_id for item in matches)
    if not matches:
        return _result(
            rule,
            Status.MISSING,
            "SCHEMA_EVIDENCE_MISSING",
            f"No {kind.value} document is available for schema validation.",
        )
    statuses = tuple(_status_for_evidence(item) for item in matches)
    for status in (
        Status.ERROR,
        Status.FAILED,
        Status.UNSUPPORTED,
        Status.MISSING,
        Status.UNKNOWN,
    ):
        if status in statuses:
            return _result(
                rule,
                status,
                f"SCHEMA_{status.value.upper()}",
                (
                    f"At least one {kind.value} document has no successful "
                    "schema validation."
                ),
                refs,
            )
    return _result(
        rule,
        Status.PASSED,
        "SCHEMA_VALID",
        f"All supplied {kind.value} documents passed supported schema validation.",
        refs,
    )


def _evaluate_digest_match(context: PolicyContext, rule: PolicyRule) -> RuleResult:
    matches = context.evidence
    refs = tuple(item.evidence_id for item in matches)
    if not matches:
        return _result(
            rule,
            Status.MISSING,
            "DIGEST_SUBJECT_MISSING",
            "No evidence subject digest is available for correlation.",
        )
    if any(not item.subject_digests for item in matches):
        return _result(
            rule,
            Status.MISSING,
            "DIGEST_SUBJECT_MISSING",
            "At least one supplied evidence document has no subject digest.",
            refs,
        )
    artifact_digests = {item.algorithm: item.value for item in context.artifact.digests}
    all_comparable = True
    for evidence in matches:
        evidence_digests = {
            item.algorithm: item.value for item in evidence.subject_digests
        }
        shared = set(artifact_digests) & set(evidence_digests)
        if not shared:
            all_comparable = False
            continue
        if any(
            artifact_digests[algorithm] != evidence_digests[algorithm]
            for algorithm in shared
        ):
            return _result(
                rule,
                Status.FAILED,
                "DIGEST_MISMATCH",
                "At least one evidence subject digest conflicts with the artifact.",
                refs,
            )
    binding_statuses = tuple(item.subject_binding_status for item in matches)
    for status in (
        Status.ERROR,
        Status.FAILED,
        Status.UNSUPPORTED,
        Status.MISSING,
        Status.UNKNOWN,
    ):
        if status in binding_statuses:
            return _result(
                rule,
                status,
                f"DIGEST_BINDING_{status.value.upper()}",
                "At least one evidence subject binding has not passed.",
                refs,
            )
    if not all_comparable:
        return _result(
            rule,
            Status.UNKNOWN,
            "DIGEST_NOT_COMPARABLE",
            "No shared digest algorithm is available for comparison.",
            refs,
        )
    return _result(
        rule,
        Status.PASSED,
        "DIGEST_MATCH",
        "All comparable evidence subject digests match the artifact.",
        refs,
    )


def _evaluate_provenance(rule: PolicyRule, context: PolicyContext) -> RuleResult:
    matches = tuple(
        item for item in context.evidence if item.kind is EvidenceKind.PROVENANCE
    )
    refs = tuple(item.evidence_id for item in matches)
    if not matches:
        return _result(
            rule,
            Status.MISSING,
            "PROVENANCE_MISSING",
            "No provenance evidence was supplied.",
        )
    statuses = tuple(_status_for_evidence(item) for item in matches)
    if Status.PASSED in statuses:
        return _result(
            rule,
            Status.PASSED,
            "PROVENANCE_PRESENT",
            "At least one provenance document passed supported structural validation.",
            refs,
        )
    for status in (
        Status.ERROR,
        Status.FAILED,
        Status.UNSUPPORTED,
        Status.MISSING,
        Status.UNKNOWN,
    ):
        if status in statuses:
            return _result(
                rule,
                status,
                f"PROVENANCE_{status.value.upper()}",
                "No supplied provenance document is currently usable.",
                refs,
            )
    return _result(
        rule,
        Status.MISSING,
        "PROVENANCE_MISSING",
        "No usable provenance evidence was supplied.",
        refs,
    )


def _evaluate_issuer(rule: PolicyRule, context: PolicyContext) -> RuleResult:
    expected = _parameters(rule)["issuer"]
    provenance = tuple(
        item for item in context.evidence if item.kind is EvidenceKind.PROVENANCE
    )
    refs = tuple(item.evidence_id for item in provenance)
    if not provenance:
        return _result(
            rule,
            Status.MISSING,
            "ISSUER_PROVENANCE_MISSING",
            "Issuer identity cannot be checked without provenance evidence.",
        )
    verified = tuple(
        item for item in provenance if item.authenticity_status is Status.VERIFIED
    )
    unusable = tuple(
        _status_for_evidence(item)
        for item in provenance
        if _status_for_evidence(item) is not Status.PASSED
    )
    for status in (
        Status.ERROR,
        Status.FAILED,
        Status.UNSUPPORTED,
        Status.MISSING,
        Status.UNKNOWN,
    ):
        if status in unusable:
            return _result(
                rule,
                status,
                f"ISSUER_EVIDENCE_{status.value.upper()}",
                (
                    "Provenance must parse and pass supported validation "
                    "before issuer checks."
                ),
                refs,
            )
    for status in (Status.ERROR, Status.FAILED, Status.UNSUPPORTED, Status.MISSING):
        if any(item.authenticity_status is status for item in provenance):
            return _result(
                rule,
                status,
                f"ISSUER_AUTHENTICITY_{status.value.upper()}",
                "Native authenticity verification did not establish a trusted issuer.",
                refs,
            )
    if not verified:
        return _result(
            rule,
            Status.UNKNOWN,
            "ISSUER_IDENTITY_UNVERIFIED",
            "No provenance issuer identity has been cryptographically verified.",
            refs,
        )
    if any(item.issuer_identity is None for item in verified):
        return _result(
            rule,
            Status.UNKNOWN,
            "ISSUER_IDENTITY_UNAVAILABLE",
            "A verified provenance result does not expose a verified issuer identity.",
            tuple(item.evidence_id for item in verified),
        )
    if any(item.issuer_identity != expected for item in verified):
        return _result(
            rule,
            Status.FAILED,
            "ISSUER_IDENTITY_MISMATCH",
            "A cryptographically verified provenance issuer differs from policy.",
            tuple(item.evidence_id for item in verified),
        )
    return _result(
        rule,
        Status.PASSED,
        "ISSUER_IDENTITY_MATCH",
        "The cryptographically verified provenance issuer matches policy.",
        tuple(item.evidence_id for item in verified),
    )


def _aggregate(results: tuple[RuleResult, ...]) -> Status:
    required = tuple(
        result for result in results if result.status is not Status.NOT_APPLICABLE
    )
    if not required:
        return Status.NOT_APPLICABLE
    for status in (
        Status.ERROR,
        Status.FAILED,
        Status.UNSUPPORTED,
        Status.MISSING,
        Status.UNKNOWN,
    ):
        if any(result.status is status for result in required):
            return status
    return Status.PASSED


def evaluate_policy(policy: Policy, context: PolicyContext) -> PolicyEvaluation:
    """Evaluate a supported, versioned data-only policy deterministically."""
    if policy.version != POLICY_SCHEMA_VERSION:
        raise DomainError(
            ErrorCode.INVALID_POLICY,
            f"Unsupported policy schema version: {policy.version}.",
        )
    validated = tuple((rule, _validate_rule(rule)) for rule in policy.rules)
    results: list[RuleResult] = []
    for rule, requirement in validated:
        if not rule.required:
            results.append(
                _result(
                    rule,
                    Status.NOT_APPLICABLE,
                    "OPTIONAL_RULE_SKIPPED",
                    "Optional rule is not evaluated as a release requirement.",
                )
            )
            continue
        if requirement is Requirement.EVIDENCE_REQUIRED:
            result = _evaluate_evidence_required(rule, context)
        elif requirement is Requirement.SCHEMA_VALID:
            result = _evaluate_schema_valid(rule, context)
        elif requirement is Requirement.DIGEST_MATCH:
            result = _evaluate_digest_match(context, rule)
        elif requirement is Requirement.PROVENANCE_PRESENT:
            result = _evaluate_provenance(rule, context)
        else:
            result = _evaluate_issuer(rule, context)
        results.append(result)
    ordered_results = tuple(results)
    return PolicyEvaluation(
        policy.policy_id,
        policy.version,
        _aggregate(ordered_results),
        ordered_results,
    )
