"""Normalized evidence descriptors; parsing belongs to future adapters."""

from dataclasses import dataclass
from enum import StrEnum

from supplylens.domain.digest import Digest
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


@dataclass(frozen=True, slots=True)
class EvidenceDocument:
    """A supplied evidence document and its current processing state."""

    evidence_id: str
    kind: EvidenceKind
    format: str
    source_label: str
    parse_status: Status = Status.UNKNOWN
    format_version: str | None = None

    def __post_init__(self) -> None:
        for field_name in ("evidence_id", "format", "source_label"):
            if not getattr(self, field_name).strip():
                raise ValueError(f"{field_name} must not be empty.")
