"""Shared result vocabulary for evidence and policy outcomes."""

from enum import StrEnum


class Status(StrEnum):
    """Explicit outcomes; absence or lack of support is never success."""

    VERIFIED = "verified"
    PASSED = "passed"
    FAILED = "failed"
    MISSING = "missing"
    UNKNOWN = "unknown"
    UNSUPPORTED = "unsupported"
    ERROR = "error"
    NOT_APPLICABLE = "not_applicable"
