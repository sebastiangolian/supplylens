"""Assessment aggregate and discrete verification findings."""

from dataclasses import dataclass

from supplylens.domain.artifact import ArtifactSubject
from supplylens.domain.evidence import EvidenceDocument
from supplylens.domain.status import Status


@dataclass(frozen=True, slots=True)
class VerificationCheck:
    """One explicit finding; it does not imply an overall safety verdict."""

    check_id: str
    kind: str
    status: Status
    reason_code: str
    message: str

    def __post_init__(self) -> None:
        for field_name in ("check_id", "kind", "reason_code", "message"):
            if not getattr(self, field_name).strip():
                raise ValueError(f"{field_name} must not be empty.")


@dataclass(frozen=True, slots=True)
class Assessment:
    """Immutable snapshot of one artifact and supplied evidence/findings."""

    assessment_id: str
    subject: ArtifactSubject
    evidence: tuple[EvidenceDocument, ...] = ()
    checks: tuple[VerificationCheck, ...] = ()

    def __post_init__(self) -> None:
        if not self.assessment_id.strip():
            raise ValueError("Assessment ID must not be empty.")
        evidence_ids = [item.evidence_id for item in self.evidence]
        if len(evidence_ids) != len(set(evidence_ids)):
            raise ValueError("Evidence IDs must be unique within an assessment.")
        check_ids = [item.check_id for item in self.checks]
        if len(check_ids) != len(set(check_ids)):
            raise ValueError("Check IDs must be unique within an assessment.")
