"""Immutable declarative policy and evaluation domain objects."""

from dataclasses import dataclass

from supplylens.domain.errors import DomainError, ErrorCode
from supplylens.domain.status import Status


@dataclass(frozen=True, slots=True)
class PolicyRule:
    """A declarative requirement; expressions and executable code are forbidden."""

    rule_id: str
    requirement: str
    required: bool = True
    parameters: tuple[tuple[str, str], ...] = ()

    def __post_init__(self) -> None:
        if (
            not self.rule_id.strip()
            or not self.requirement.strip()
            or len(self.rule_id) > 128
            or len(self.requirement) > 64
            or len(self.parameters) > 8
        ):
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "Policy rule ID and requirement must not be empty.",
            )
        keys = [key for key, _ in self.parameters]
        if len(keys) != len(set(keys)):
            raise DomainError(
                ErrorCode.INVALID_RULE,
                "Rule parameter keys must be unique.",
            )
        if any(
            not key.strip()
            or len(key) > 64
            or not value.strip()
            or len(value) > 512
            for key, value in self.parameters
        ):
            raise DomainError(
                ErrorCode.INVALID_RULE,
                "Rule parameter keys must not be blank.",
            )


@dataclass(frozen=True, slots=True)
class Policy:
    """Versioned, data-only policy definition."""

    policy_id: str
    version: str
    rules: tuple[PolicyRule, ...]

    def __post_init__(self) -> None:
        if (
            not self.policy_id.strip()
            or not self.version.strip()
            or len(self.policy_id) > 128
            or len(self.version) > 32
        ):
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "Policy ID and version must not be empty.",
            )
        if not self.rules or len(self.rules) > 100:
            raise DomainError(
                ErrorCode.INVALID_POLICY,
                "A policy must contain between 1 and 100 rules.",
            )
        ids = [rule.rule_id for rule in self.rules]
        if len(ids) != len(set(ids)):
            raise DomainError(
                ErrorCode.DUPLICATE_ID,
                "Policy rule IDs must be unique.",
            )


@dataclass(frozen=True, slots=True)
class RuleResult:
    """Explainable outcome of evaluating one policy rule."""

    rule_id: str
    status: Status
    explanation: str
    evidence_refs: tuple[str, ...] = ()
    reason_code: str = "POLICY_RULE_RESULT"

    def __post_init__(self) -> None:
        if (
            not self.rule_id.strip()
            or not self.explanation.strip()
            or not self.reason_code.strip()
        ):
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "Rule result ID and explanation must not be empty.",
            )
        if len(self.evidence_refs) != len(set(self.evidence_refs)):
            raise DomainError(
                ErrorCode.DUPLICATE_ID,
                "Evidence references in a rule result must be unique.",
            )


@dataclass(frozen=True, slots=True)
class PolicyEvaluation:
    """A policy snapshot and its per-rule outcomes."""

    policy_id: str
    policy_version: str
    status: Status
    rules: tuple[RuleResult, ...]

    def __post_init__(self) -> None:
        if not self.policy_id.strip() or not self.policy_version.strip():
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "Policy evaluation identity must not be empty.",
            )
        ids = [result.rule_id for result in self.rules]
        if len(ids) != len(set(ids)):
            raise DomainError(
                ErrorCode.DUPLICATE_ID,
                "Rule result IDs must be unique.",
            )
