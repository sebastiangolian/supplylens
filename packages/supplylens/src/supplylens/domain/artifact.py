"""Artifact identity domain entity."""

from dataclasses import dataclass

from supplylens.domain.digest import Digest
from supplylens.domain.errors import DomainError, ErrorCode


@dataclass(frozen=True, slots=True)
class ArtifactSubject:
    """The exact artifact that an assessment is about."""

    artifact_id: str
    digests: tuple[Digest, ...]
    name: str | None = None
    media_type: str | None = None

    def __post_init__(self) -> None:
        if not self.artifact_id.strip():
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "Artifact ID must not be empty.",
            )
        if not isinstance(self.digests, tuple) or not self.digests:
            raise DomainError(
                ErrorCode.INVALID_VALUE,
                "Artifact subject requires at least one digest in an immutable tuple.",
            )
        if any(not isinstance(item, Digest) for item in self.digests):
            raise DomainError(
                ErrorCode.INVALID_VALUE,
                "Artifact digests must be Digest values.",
            )
        algorithms = [item.algorithm for item in self.digests]
        if len(algorithms) != len(set(algorithms)):
            raise DomainError(
                ErrorCode.DUPLICATE_ID,
                "An artifact subject cannot repeat a digest algorithm.",
            )
        if self.name is not None and not self.name.strip():
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "Artifact name must be omitted rather than blank.",
            )
        if self.media_type is not None and not self.media_type.strip():
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "Media type must be omitted rather than blank.",
            )
