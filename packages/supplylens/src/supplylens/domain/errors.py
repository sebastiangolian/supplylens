"""Stable, transport-independent domain errors."""

from enum import StrEnum


class ErrorCode(StrEnum):
    """Machine-stable error identifiers; messages are for people, not branching."""

    INVALID_VALUE = "DOMAIN_INVALID_VALUE"
    INVALID_DIGEST = "DOMAIN_INVALID_DIGEST"
    DUPLICATE_ID = "DOMAIN_DUPLICATE_ID"
    EMPTY_REQUIRED_VALUE = "DOMAIN_EMPTY_REQUIRED_VALUE"
    INVALID_POLICY = "DOMAIN_INVALID_POLICY"
    INVALID_RULE = "DOMAIN_INVALID_RULE"
    INVALID_VALIDATION_RESULT = "DOMAIN_INVALID_VALIDATION_RESULT"


class DomainError(ValueError):
    """A rejected domain value with a stable machine-readable code."""

    def __init__(self, code: ErrorCode, message: str) -> None:
        super().__init__(message)
        self.code = code
