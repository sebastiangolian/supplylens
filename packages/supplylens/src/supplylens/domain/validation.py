"""Domain-level validation findings independent of parsers and UI."""

from dataclasses import dataclass

from supplylens.domain.errors import DomainError, ErrorCode
from supplylens.domain.status import Status


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    """One stable, attributable validation diagnostic."""

    code: str
    message: str
    path: str | None = None

    def __post_init__(self) -> None:
        if not self.code.strip() or not self.message.strip():
            raise DomainError(
                ErrorCode.INVALID_VALIDATION_RESULT,
                "Validation issue code and message must not be empty.",
            )
        if self.path is not None and not self.path.strip():
            raise DomainError(
                ErrorCode.INVALID_VALIDATION_RESULT,
                "Validation issue path must be omitted rather than blank.",
            )


@dataclass(frozen=True, slots=True)
class ValidationResult:
    """Validation status with immutable diagnostics."""

    status: Status
    issues: tuple[ValidationIssue, ...] = ()

    def __post_init__(self) -> None:
        if self.status in (Status.PASSED, Status.VERIFIED) and self.issues:
            raise DomainError(
                ErrorCode.INVALID_VALIDATION_RESULT,
                "Successful validation cannot contain error issues.",
            )
