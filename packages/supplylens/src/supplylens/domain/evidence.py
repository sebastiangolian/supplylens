"""Normalized evidence descriptors; parsing belongs to future adapters."""

from dataclasses import dataclass
from enum import StrEnum

from supplylens.domain.digest import Digest
from supplylens.domain.errors import DomainError, ErrorCode
from supplylens.domain.status import Status


class EvidenceKind(StrEnum):
    """Evidence families recognized by the product model."""

    SBOM = "sbom"
    PROVENANCE = "provenance"
    SIGNATURE_BUNDLE = "signature_bundle"


@dataclass(frozen=True, slots=True)
class EvidenceSubject:
    """Artifact identity claimed by an evidence document."""

    digests: tuple[Digest, ...]
    name: str | None = None

    def __post_init__(self) -> None:
        if not self.digests:
            raise DomainError(ErrorCode.INVALID_VALUE, "Evidence subject requires at least one digest.")
        algorithms = [item.algorithm for item in self.digests]
        if len(algorithms) != len(set(algorithms)):
            raise DomainError(ErrorCode.DUPLICATE_ID, "Evidence subject cannot repeat digest algorithms.")
        if self.name is not None and not self.name.strip():
            raise DomainError(ErrorCode.EMPTY_REQUIRED_VALUE, "Evidence subject name must not be blank.")


@dataclass(frozen=True, slots=True)
class EvidenceDocument:
    """A supplied evidence document and its current processing state."""

    evidence_id: str
    kind: EvidenceKind
    format: str
    source_label: str
    parse_status: Status = Status.UNKNOWN
    format_version: str | None = None
    subject: EvidenceSubject | None = None
    validation_status: Status = Status.UNKNOWN
    subject_binding_status: Status = Status.UNKNOWN

    def __post_init__(self) -> None:
        for field_name in ("evidence_id", "format", "source_label"):
            if not getattr(self, field_name).strip():
                raise DomainError(
                    ErrorCode.EMPTY_REQUIRED_VALUE,
                    f"{field_name} must not be empty.",
                )
        if self.format_version is not None and not self.format_version.strip():
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "Format version must be omitted rather than blank.",
            )
