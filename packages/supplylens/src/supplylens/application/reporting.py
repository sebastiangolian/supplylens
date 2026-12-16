"""Versioned assessment report projection and canonical JSON encoding.

The report contract is deliberately a projection of domain facts: it contains no
timestamps, filesystem paths, artifact bytes, or implicit trust assertions.
"""

from collections.abc import Mapping
from enum import StrEnum
import json

from supplylens import __version__
from supplylens.domain.assessment import Assessment, VerificationCheck
from supplylens.domain.digest import Digest
from supplylens.domain.errors import DomainError, ErrorCode
from supplylens.domain.status import Status


REPORT_SCHEMA_VERSION = "1"
DIGEST_SCHEMA_VERSION = "1"


class ExecutionMode(StrEnum):
    """Execution profile declared in the public report contract."""

    NATIVE = "native"
    BROWSER_DEMO = "browser_demo"


class CryptographicVerification(StrEnum):
    """Honest summary of native cryptographic verification coverage."""

    PERFORMED = "performed"
    NOT_PERFORMED = "not_performed"
    PARTIAL = "partial"


def _status_for_evidence(parse: Status, validation: Status) -> Status:
    """Return a conservative aggregate without promoting indeterminate states."""
    for status in (
        Status.ERROR,
        Status.FAILED,
        Status.UNSUPPORTED,
        Status.MISSING,
        Status.UNKNOWN,
    ):
        if status in (parse, validation):
            return status
    if Status.NOT_APPLICABLE in (parse, validation):
        return Status.NOT_APPLICABLE
    if parse in (Status.PASSED, Status.VERIFIED) and validation in (
        Status.PASSED,
        Status.VERIFIED,
    ):
        return Status.PASSED
    return Status.UNKNOWN


def _check_record(check: VerificationCheck) -> dict[str, object]:
    return {
        "id": check.check_id,
        "kind": check.kind,
        "status": check.status.value,
        "reason_code": check.reason_code,
        "message": check.message,
    }


def _crypto_check(
    mode: ExecutionMode, verification: CryptographicVerification
) -> VerificationCheck | None:
    if verification is CryptographicVerification.PERFORMED:
        return None
    if mode is ExecutionMode.BROWSER_DEMO:
        message = (
            "Browser demo mode does not perform native signature, certificate, "
            "or transparency-log verification."
        )
    elif verification is CryptographicVerification.PARTIAL:
        message = (
            "Only a subset of cryptographic verification checks was performed; "
            "the remaining checks are not established."
        )
    else:
        message = "Native cryptographic verification was not performed."
    return VerificationCheck(
        check_id="cryptographic-verification",
        kind="cryptographic_verification",
        status=Status.NOT_APPLICABLE
        if verification is CryptographicVerification.NOT_PERFORMED
        else Status.UNKNOWN,
        reason_code=(
            "CRYPTOGRAPHIC_VERIFICATION_NOT_PERFORMED"
            if verification is CryptographicVerification.NOT_PERFORMED
            else "CRYPTOGRAPHIC_VERIFICATION_PARTIAL"
        ),
        message=message,
    )


def build_assessment_report(
    assessment: Assessment,
    *,
    contract_version: str = REPORT_SCHEMA_VERSION,
    execution_mode: ExecutionMode = ExecutionMode.BROWSER_DEMO,
    cryptographic_verification: CryptographicVerification = (
        CryptographicVerification.NOT_PERFORMED
    ),
    tool_version: str = __version__,
    limitations: tuple[str, ...] = (),
    unperformed_checks: tuple[VerificationCheck, ...] = (),
) -> dict[str, object]:
    """Project an immutable assessment into the assessment-report-v1 contract."""
    if contract_version != REPORT_SCHEMA_VERSION:
        raise DomainError(
            ErrorCode.INVALID_VALUE,
            f"Unsupported assessment report contract version: {contract_version}.",
        )
    if not isinstance(assessment, Assessment):
        raise DomainError(
            ErrorCode.INVALID_VALUE, "Report requires an Assessment value."
        )
    if not isinstance(execution_mode, ExecutionMode):
        raise DomainError(
            ErrorCode.INVALID_VALUE, "Execution mode must be an ExecutionMode."
        )
    if not isinstance(cryptographic_verification, CryptographicVerification):
        raise DomainError(
            ErrorCode.INVALID_VALUE,
            "Cryptographic verification must use the declared report vocabulary.",
        )
    if (
        execution_mode is ExecutionMode.BROWSER_DEMO
        and cryptographic_verification is not CryptographicVerification.NOT_PERFORMED
    ):
        raise DomainError(
            ErrorCode.INVALID_VALUE,
            "Browser demo reports must declare cryptographic verification as not_performed.",
        )
    if not isinstance(tool_version, str) or not tool_version.strip():
        raise DomainError(
            ErrorCode.EMPTY_REQUIRED_VALUE, "Tool version must not be blank."
        )
    if not isinstance(limitations, tuple) or any(
        not isinstance(item, str) or not item.strip() for item in limitations
    ):
        raise DomainError(
            ErrorCode.INVALID_VALUE,
            "Limitations must be an immutable tuple of non-empty strings.",
        )
    if not isinstance(unperformed_checks, tuple) or any(
        not isinstance(item, VerificationCheck)
        or item.status
        not in {
            Status.NOT_APPLICABLE,
            Status.UNKNOWN,
            Status.MISSING,
            Status.UNSUPPORTED,
        }
        for item in unperformed_checks
    ):
        raise DomainError(
            ErrorCode.INVALID_VALUE,
            "Unperformed checks must be immutable and use a non-success status.",
        )

    digests = sorted(assessment.subject.digests, key=lambda item: item.algorithm)
    subject: dict[str, object] = {
        "digests": [
            digest_to_contract(item) for item in digests
        ]
    }
    if assessment.subject.name is not None:
        subject["name"] = assessment.subject.name
    if assessment.subject.media_type is not None:
        subject["media_type"] = assessment.subject.media_type

    evidence_records: list[dict[str, object]] = []
    for item in sorted(assessment.evidence, key=lambda value: value.evidence_id):
        record: dict[str, object] = {
            "id": item.evidence_id,
            "kind": item.kind.value,
            "format": item.format,
            "status": _status_for_evidence(
                item.parse_status, item.validation_status
            ).value,
        }
        if item.format_version is not None:
            record["format_version"] = item.format_version
        record["subject_binding"] = item.subject_binding_status.value
        evidence_records.append(record)

    checks = list(assessment.checks) + list(unperformed_checks)
    crypto_check = _crypto_check(execution_mode, cryptographic_verification)
    if crypto_check is not None:
        checks.append(crypto_check)
    check_records = [
        _check_record(item) for item in sorted(checks, key=lambda value: value.check_id)
    ]
    if len({item["id"] for item in check_records}) != len(check_records):
        raise DomainError(
            ErrorCode.DUPLICATE_ID,
            "Report check IDs must be unique, including generated limitation checks.",
        )

    report_assessment: dict[str, object] = {
        "id": assessment.assessment_id,
        "subject": subject,
        "evidence": evidence_records,
        "checks": check_records,
    }
    if assessment.policy is not None:
        report_assessment["policy"] = {
            "id": assessment.policy.policy_id,
            "version": assessment.policy.policy_version,
            "status": assessment.policy.status.value,
            "rules": [
                {
                    "id": item.rule_id,
                    "status": item.status.value,
                    "explanation": item.explanation,
                    "evidence_refs": list(item.evidence_refs),
                }
                for item in assessment.policy.rules
            ],
        }

    report_limitations = list(limitations)
    if execution_mode is ExecutionMode.BROWSER_DEMO:
        report_limitations.append(
            "Browser demo mode does not perform native Sigstore, certificate-chain, "
            "or transparency-log verification."
        )
    if cryptographic_verification is CryptographicVerification.PARTIAL:
        report_limitations.append(
            "Cryptographic verification was partial; unperformed checks remain unknown."
        )
    report_limitations = sorted(set(report_limitations))

    return {
        "schema_version": REPORT_SCHEMA_VERSION,
        "execution_mode": execution_mode.value,
        "cryptographic_verification": cryptographic_verification.value,
        "tool": {"name": "supplylens", "version": tool_version},
        "assessment": report_assessment,
        "limitations": report_limitations,
    }


def digest_to_contract(
    digest: Digest, *, contract_version: str = DIGEST_SCHEMA_VERSION
) -> dict[str, str]:
    """Project a digest into the stable digest-v1 contract."""
    if not isinstance(digest, Digest):
        raise DomainError(ErrorCode.INVALID_VALUE, "Expected a Digest value.")
    if contract_version != DIGEST_SCHEMA_VERSION:
        raise DomainError(
            ErrorCode.INVALID_VALUE,
            f"Unsupported digest contract version: {contract_version}.",
        )
    return {"algorithm": digest.algorithm, "value": digest.value}


def serialize_digest(
    digest: Digest, *, contract_version: str = DIGEST_SCHEMA_VERSION
) -> str:
    """Serialize a digest-v1 value using canonical JSON."""
    return canonical_json(
        digest_to_contract(digest, contract_version=contract_version)
    )


def canonical_json(report: Mapping[str, object]) -> str:
    """Encode a report as stable UTF-8-compatible JSON with sorted object keys."""
    if not isinstance(report, Mapping):
        raise DomainError(ErrorCode.INVALID_VALUE, "Report must be a mapping.")
    try:
        return json.dumps(
            report,
            ensure_ascii=False,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        )
    except (TypeError, ValueError) as error:
        raise DomainError(
            ErrorCode.INVALID_VALUE, "Report contains non-JSON-compatible values."
        ) from error


def serialize_assessment_report(
    assessment: Assessment,
    *,
    contract_version: str = REPORT_SCHEMA_VERSION,
    execution_mode: ExecutionMode = ExecutionMode.BROWSER_DEMO,
    cryptographic_verification: CryptographicVerification = (
        CryptographicVerification.NOT_PERFORMED
    ),
    tool_version: str = __version__,
    limitations: tuple[str, ...] = (),
    unperformed_checks: tuple[VerificationCheck, ...] = (),
) -> str:
    """Build and canonically serialize an assessment-report-v1 document."""
    return canonical_json(
        build_assessment_report(
            assessment,
            contract_version=contract_version,
            execution_mode=execution_mode,
            cryptographic_verification=cryptographic_verification,
            tool_version=tool_version,
            limitations=limitations,
            unperformed_checks=unperformed_checks,
        )
    )
