"""Artifact digest value object."""

from dataclasses import dataclass
import re

from supplylens.domain.errors import DomainError, ErrorCode

_ALGORITHM = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
_HEX = re.compile(r"^[0-9a-fA-F]+$")


@dataclass(frozen=True, slots=True)
class Digest:
    """Normalized hexadecimal digest; no hashing or I/O occurs here."""

    algorithm: str
    value: str

    def __post_init__(self) -> None:
        algorithm = self.algorithm.strip().lower()
        value = self.value.strip().lower()
        if not _ALGORITHM.fullmatch(algorithm):
            raise DomainError(
                ErrorCode.INVALID_DIGEST,
                "Digest algorithm must be a non-empty identifier.",
            )
        if not _HEX.fullmatch(value):
            raise DomainError(
                ErrorCode.INVALID_DIGEST,
                "Digest value must contain hexadecimal characters.",
            )
        object.__setattr__(self, "algorithm", algorithm)
        object.__setattr__(self, "value", value)
