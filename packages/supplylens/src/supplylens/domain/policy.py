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
            not isinstance(self.rule_id, str)
            or not self.rule_id.strip()
            or not isinstance(self.requirement, str)
            or not self.requirement.strip()
            or not isinstance(self.required, bool)
        ):
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "Policy rule ID, requirement and required flag are invalid.",
            )
        if not isinstance(self.parameters, tuple) or any(
            not isinstance(item, tuple)
            or len(item) != 2
            or not isinstance(item[0], str)
            or not isinstance(item[1], str)
            for item in self.parameters
        ):
            raise DomainError(
                ErrorCode.INVALID_RULE,
                "Rule parameters must be an immutable tuple of string pairs.",
            )
        if (
            len(self.rule_id) > 128
            or len(self.requirement) > 64
            or len(self.parameters) > 8
        ):
            raise DomainError(
                ErrorCode.INVALID_RULE,
                "Policy rule exceeds supported size limits.",
            )
        keys = [key for key, _ in self.parameters]
        if len(keys) != len(set(keys)):
            raise DomainError(
                ErrorCode.INVALID_RULE,
                "Rule parameter keys must be unique.",
            )
        if any(not key.strip() or len(key) > 64 for key, _ in self.parameters):
            raise DomainError(
                ErrorCode.INVALID_RULE,
                "Rule parameter keys must not be blank or exceed 64 characters.",
            )
        if any(len(value) > 512 for _, value in self.parameters):
            raise DomainError(
                ErrorCode.INVALID_RULE,
                "Rule parameter values must not exceed 512 characters.",
            )


@dataclass(frozen=True, slots=True)
class Policy:
    """Versioned, data-only policy definition."""

    policy_id: str
    version: str
    rules: tuple[PolicyRule, ...]

    def __post_init__(self) -> None:
        if (
            not isinstance(self.policy_id, str)
            or not self.policy_id.strip()
            or not isinstance(self.version, str)
            or not self.version.strip()
        ):
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "Policy ID and version must not be empty.",
            )
        if not isinstance(self.rules, tuple) or any(
            not isinstance(rule, PolicyRule) for rule in self.rules
        ):
            raise DomainError(
                ErrorCode.INVALID_POLICY,
                "Policy rules must be an immutable tuple of PolicyRule values.",
            )
        if not self.rules or len(self.rules) > 100:
            raise DomainError(
                ErrorCode.INVALID_POLICY,
                "A policy must contain between 1 and 100 rules.",
            )
        if len(self.policy_id) > 128 or len(self.version) > 32:
            raise DomainError(
                ErrorCode.INVALID_POLICY,
                "Policy identity exceeds supported size limits.",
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
            not isinstance(self.rule_id, str)
            or not self.rule_id.strip()
            or not isinstance(self.explanation, str)
            or not self.explanation.strip()
            or not isinstance(self.reason_code, str)
            or not self.reason_code.strip()
            or not isinstance(self.status, Status)
        ):
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "Rule result ID and explanation must not be empty.",
            )
        if not isinstance(self.evidence_refs, tuple) or any(
            not isinstance(ref, str) or not ref.strip() for ref in self.evidence_refs
        ):
            raise DomainError(
                ErrorCode.INVALID_VALUE,
                "Evidence references must be an immutable tuple of non-empty strings.",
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
        if (
            not isinstance(self.policy_id, str)
            or not self.policy_id.strip()
            or not isinstance(self.policy_version, str)
            or not self.policy_version.strip()
            or not isinstance(self.status, Status)
        ):
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "Policy evaluation identity must not be empty.",
            )
        if not isinstance(self.rules, tuple) or any(
            not isinstance(result, RuleResult) for result in self.rules
        ):
            raise DomainError(
                ErrorCode.INVALID_POLICY,
                "Policy results must be an immutable tuple of RuleResult values.",
            )
        ids = [result.rule_id for result in self.rules]
        if len(ids) != len(set(ids)):
            raise DomainError(
                ErrorCode.DUPLICATE_ID,
                "Rule result IDs must be unique.",
            )
