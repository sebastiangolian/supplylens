"""Assessment aggregate and discrete verification findings."""

from dataclasses import dataclass

from supplylens.domain.artifact import ArtifactSubject
from supplylens.domain.evidence import EvidenceDocument
from supplylens.domain.errors import DomainError, ErrorCode
from supplylens.domain.policy import PolicyEvaluation
from supplylens.domain.status import Status


@dataclass(frozen=True, slots=True)
class VerificationCheck:
    """One explicit finding; it does not imply an overall safety verdict."""

    check_id: str
    kind: str
    status: Status
    reason_code: str
    message: str
    evidence_refs: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        for field_name in ("check_id", "kind", "reason_code", "message"):
            if not getattr(self, field_name).strip():
                raise DomainError(
                    ErrorCode.EMPTY_REQUIRED_VALUE,
                    f"{field_name} must not be empty.",
                )
        if len(self.evidence_refs) != len(set(self.evidence_refs)):
            raise DomainError(
                ErrorCode.DUPLICATE_ID,
                "Evidence references in a check must be unique.",
            )
        if any(not ref.strip() for ref in self.evidence_refs):
            raise DomainError(ErrorCode.INVALID_VALUE, "Evidence references must not be blank.")


@dataclass(frozen=True, slots=True)
class Assessment:
    """Immutable snapshot of one artifact and supplied evidence/findings."""

    assessment_id: str
    subject: ArtifactSubject
    evidence: tuple[EvidenceDocument, ...] = ()
    checks: tuple[VerificationCheck, ...] = ()
    policy: PolicyEvaluation | None = None

    def __post_init__(self) -> None:
        if not self.assessment_id.strip():
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "Assessment ID must not be empty.",
            )
        evidence_ids = [item.evidence_id for item in self.evidence]
        if len(evidence_ids) != len(set(evidence_ids)):
            raise DomainError(
                ErrorCode.DUPLICATE_ID,
                "Evidence IDs must be unique within an assessment.",
            )
        check_ids = [item.check_id for item in self.checks]
        if len(check_ids) != len(set(check_ids)):
            raise DomainError(
                ErrorCode.DUPLICATE_ID,
                "Check IDs must be unique within an assessment.",
            )
        evidence_id_set = set(evidence_ids)
        for check in self.checks:
            unknown_refs = set(check.evidence_refs) - evidence_id_set
            if unknown_refs:
                raise DomainError(
                    ErrorCode.INVALID_VALUE,
                    "Verification check references evidence outside this assessment.",
                )
        if self.policy is not None:
            policy_rule_ids = {result.rule_id for result in self.policy.rules}
            if not policy_rule_ids:
                return
