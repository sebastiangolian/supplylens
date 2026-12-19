"""Native Sigstore bundle verification through the maintained sigstore library.

This adapter is the only SupplyLens component that may report cryptographic
authenticity. It is opt-in (``pip install "supplylens[sigstore]"``) and must be
configured explicitly: the caller supplies the trusted root file and the exact
signer identity and OIDC issuer to accept. Nothing is defaulted to the public
Sigstore instance and no network access is performed; the trusted root is read
from the configured local file only.

All cryptography (signature, certificate chain, signed certificate timestamps,
signed time, transparency-log inclusion proof and checkpoint) is delegated to
``sigstore`` (sigstore-python). SupplyLens adds explicit input bounds, a narrow
supported bundle profile and an outcome vocabulary in which missing,
unsupported, failed and errored verification can never be reported as verified.
"""

import base64
import binascii
import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from importlib import metadata
from pathlib import Path
from typing import TYPE_CHECKING

from supplylens.application.reporting import CryptographicVerification
from supplylens.domain.assessment import VerificationCheck
from supplylens.domain.errors import DomainError, ErrorCode
from supplylens.domain.status import Status

if TYPE_CHECKING:
    from sigstore.models import Bundle
    from sigstore.verify.policy import Identity

MAX_BUNDLE_BYTES = 1024 * 1024
MAX_TRUSTED_ROOT_BYTES = 1024 * 1024
VERIFIER_NAME = "sigstore-python"

SUPPORTED_BUNDLE_MEDIA_TYPES = frozenset(
    {
        "application/vnd.dev.sigstore.bundle+json;version=0.2",
        "application/vnd.dev.sigstore.bundle+json;version=0.3",
        "application/vnd.dev.sigstore.bundle.v0.3+json",
    }
)
SUPPORTED_PROFILE = (
    "Sigstore bundle v0.2/v0.3 with a message signature over the artifact bytes "
    "and a hashedrekord transparency-log entry with an inclusion proof"
)
_VERSION_PREFIX = "application/vnd.dev.sigstore.bundle"


class SigstoreCheck(StrEnum):
    """Stable identifiers of the individual properties the verifier establishes."""

    TRUST_CONFIGURATION = "sigstore.trust-configuration"
    BUNDLE_PROFILE = "sigstore.bundle-profile"
    CERTIFICATE_CHAIN = "sigstore.certificate-chain"
    SIGNER_IDENTITY = "sigstore.signer-identity"
    TRANSPARENCY_LOG = "sigstore.transparency-log"
    ARTIFACT_SIGNATURE = "sigstore.artifact-signature"


_CRYPTOGRAPHIC_CHECKS = (
    SigstoreCheck.CERTIFICATE_CHAIN,
    SigstoreCheck.SIGNER_IDENTITY,
    SigstoreCheck.TRANSPARENCY_LOG,
    SigstoreCheck.ARTIFACT_SIGNATURE,
)

_VERIFIED_MESSAGES = {
    SigstoreCheck.CERTIFICATE_CHAIN: (
        "The signing certificate chains to a certificate authority in the "
        "configured trusted root, was valid at the verified signing time and "
        "carries a valid signed certificate timestamp."
    ),
    SigstoreCheck.SIGNER_IDENTITY: (
        "The authenticated certificate identity and OIDC issuer exactly match "
        "the configured trust policy."
    ),
    SigstoreCheck.TRANSPARENCY_LOG: (
        "The transparency-log entry inclusion proof and signed checkpoint verify "
        "against a log key in the configured trusted root and match the bundle."
    ),
    SigstoreCheck.ARTIFACT_SIGNATURE: (
        "The bundle signature verifies over the exact supplied artifact bytes."
    ),
}


@dataclass(frozen=True, slots=True)
class SigstoreTrustPolicy:
    """Exact signer identity (certificate SAN) and OIDC issuer to accept."""

    identity: str
    issuer: str

    def __post_init__(self) -> None:
        for field_name in ("identity", "issuer"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise DomainError(
                    ErrorCode.EMPTY_REQUIRED_VALUE,
                    f"Sigstore trust policy {field_name} must be a non-empty string.",
                )
            if value != value.strip() or len(value) > 1024:
                raise DomainError(
                    ErrorCode.INVALID_VALUE,
                    f"Sigstore trust policy {field_name} must be an exact, "
                    "untrimmed value of at most 1024 characters.",
                )


@dataclass(frozen=True, slots=True)
class SigstoreVerifierConfig:
    """Explicit trust configuration; nothing is inferred or defaulted to trust."""

    trusted_root_path: Path | None
    policy: SigstoreTrustPolicy | None

    def __post_init__(self) -> None:
        if self.trusted_root_path is not None and not isinstance(
            self.trusted_root_path, Path
        ):
            raise DomainError(
                ErrorCode.INVALID_VALUE,
                "Trusted root path must be a pathlib.Path or omitted.",
            )
        if self.policy is not None and not isinstance(self.policy, SigstoreTrustPolicy):
            raise DomainError(
                ErrorCode.INVALID_VALUE,
                "Trust policy must be a SigstoreTrustPolicy or omitted.",
            )


@dataclass(frozen=True, slots=True)
class SigstoreCheckResult:
    """Outcome of one verification property with a stable reason code."""

    check: SigstoreCheck
    status: Status
    reason_code: str
    message: str


@dataclass(frozen=True, slots=True)
class SigstoreVerificationResult:
    """Immutable native verification outcome for one bundle and artifact."""

    status: Status
    reason_code: str
    message: str
    verifier: str
    verifier_version: str | None
    profile: str
    bundle_media_type: str | None
    artifact_sha256: str
    checks: tuple[SigstoreCheckResult, ...]
    verified_identity: str | None = None
    verified_issuer: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.status, Status):
            raise DomainError(
                ErrorCode.INVALID_VALUE, "Verification status must be a Status."
            )
        ids = [item.check for item in self.checks]
        if len(ids) != len(set(ids)):
            raise DomainError(
                ErrorCode.DUPLICATE_ID, "Sigstore check identifiers must be unique."
            )
        all_verified = set(ids) == set(SigstoreCheck) and all(
            item.status in (Status.VERIFIED, Status.PASSED) for item in self.checks
        )
        if self.status is Status.VERIFIED and not all_verified:
            raise DomainError(
                ErrorCode.INVALID_VALUE,
                "A Sigstore result can be verified only when every check succeeded.",
            )
        if self.status is not Status.VERIFIED and (
            self.verified_identity is not None or self.verified_issuer is not None
        ):
            raise DomainError(
                ErrorCode.INVALID_VALUE,
                "Signer identity is exposed only for verified results.",
            )
        if self.status is Status.VERIFIED and (
            self.verified_identity is None or self.verified_issuer is None
        ):
            raise DomainError(
                ErrorCode.INVALID_VALUE,
                "A verified result must expose the verified identity and issuer.",
            )


def _verifier_version() -> str | None:
    try:
        return metadata.version("sigstore")
    except metadata.PackageNotFoundError:
        return None


def _check(
    check: SigstoreCheck, status: Status, reason_code: str, message: str
) -> SigstoreCheckResult:
    return SigstoreCheckResult(check, status, reason_code, message)


def _not_established(
    checks: tuple[SigstoreCheck, ...], reason_code: str
) -> list[SigstoreCheckResult]:
    return [
        _check(
            item,
            Status.UNKNOWN,
            reason_code,
            "Not established: this run did not prove or attribute this property.",
        )
        for item in checks
    ]


def _result(
    status: Status,
    reason_code: str,
    message: str,
    *,
    artifact_sha256: str,
    checks: list[SigstoreCheckResult],
    media_type: str | None = None,
    verifier_version: str | None = None,
    policy: SigstoreTrustPolicy | None = None,
) -> SigstoreVerificationResult:
    present = {item.check for item in checks}
    remaining = tuple(item for item in SigstoreCheck if item not in present)
    checks = checks + _not_established(remaining, "SIGSTORE_CHECK_NOT_ESTABLISHED")
    order = list(SigstoreCheck)
    ordered = tuple(sorted(checks, key=lambda item: order.index(item.check)))
    verified = status is Status.VERIFIED and policy is not None
    return SigstoreVerificationResult(
        status=status,
        reason_code=reason_code,
        message=message,
        verifier=VERIFIER_NAME,
        verifier_version=verifier_version,
        profile=SUPPORTED_PROFILE,
        bundle_media_type=media_type,
        artifact_sha256=artifact_sha256,
        checks=ordered,
        verified_identity=policy.identity if verified and policy else None,
        verified_issuer=policy.issuer if verified and policy else None,
    )


def _load_bounded(path: Path, limit: int) -> bytes | None:
    try:
        if not path.is_file() or path.stat().st_size > limit:
            return None
        data = path.read_bytes()
    except OSError:
        return None
    return data if len(data) <= limit else None


def _bundle_shape(
    bundle_json: bytes | str,
) -> tuple[Mapping[str, object] | None, str | None, SigstoreCheckResult | None]:
    """Bounded pre-parse that classifies the bundle profile before verification."""
    raw = bundle_json.encode("utf-8") if isinstance(bundle_json, str) else bundle_json
    if len(raw) > MAX_BUNDLE_BYTES:
        return (
            None,
            None,
            _check(
                SigstoreCheck.BUNDLE_PROFILE,
                Status.FAILED,
                "SIGSTORE_BUNDLE_SIZE_LIMIT_EXCEEDED",
                "The Sigstore bundle exceeds the 1 MiB input limit.",
            ),
        )
    try:
        document: object = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError):
        document = None
    if not isinstance(document, Mapping):
        return (
            None,
            None,
            _check(
                SigstoreCheck.BUNDLE_PROFILE,
                Status.FAILED,
                "SIGSTORE_BUNDLE_MALFORMED",
                "The Sigstore bundle is not a JSON object.",
            ),
        )
    media_type = document.get("mediaType")
    if not isinstance(media_type, str) or not media_type.strip():
        return (
            document,
            None,
            _check(
                SigstoreCheck.BUNDLE_PROFILE,
                Status.FAILED,
                "SIGSTORE_BUNDLE_MALFORMED",
                "The Sigstore bundle does not declare a mediaType.",
            ),
        )
    if media_type not in SUPPORTED_BUNDLE_MEDIA_TYPES:
        code = (
            "SIGSTORE_BUNDLE_VERSION_UNSUPPORTED"
            if media_type.startswith(_VERSION_PREFIX)
            else "SIGSTORE_BUNDLE_MEDIA_TYPE_UNSUPPORTED"
        )
        return (
            document,
            media_type,
            _check(
                SigstoreCheck.BUNDLE_PROFILE,
                Status.UNSUPPORTED,
                code,
                "Only Sigstore bundle v0.2 and v0.3 media types are supported.",
            ),
        )
    if "dsseEnvelope" in document:
        return (
            document,
            media_type,
            _check(
                SigstoreCheck.BUNDLE_PROFILE,
                Status.UNSUPPORTED,
                "SIGSTORE_BUNDLE_CONTENT_UNSUPPORTED",
                "DSSE attestation bundles are not supported; only message "
                "signatures over the artifact bytes are verified.",
            ),
        )
    if not isinstance(document.get("messageSignature"), Mapping):
        return (
            document,
            media_type,
            _check(
                SigstoreCheck.BUNDLE_PROFILE,
                Status.FAILED,
                "SIGSTORE_BUNDLE_MALFORMED",
                "The Sigstore bundle does not contain a message signature.",
            ),
        )
    return document, media_type, None


def verify_sigstore_bundle(
    artifact: bytes,
    bundle_json: bytes | str | None,
    config: SigstoreVerifierConfig,
) -> SigstoreVerificationResult:
    """Verify one Sigstore bundle against the exact artifact bytes.

    The function never raises for untrusted input or library failures; every
    outcome is an explicit result. Only ``Status.VERIFIED`` means that the
    library established every property listed in ``SigstoreCheck``.
    """
    if not isinstance(artifact, bytes):
        raise DomainError(
            ErrorCode.INVALID_VALUE, "Artifact must be supplied as exact bytes."
        )
    if bundle_json is not None and not isinstance(bundle_json, (bytes, str)):
        raise DomainError(
            ErrorCode.INVALID_VALUE, "Bundle must be supplied as JSON bytes or text."
        )
    if not isinstance(config, SigstoreVerifierConfig):
        raise DomainError(
            ErrorCode.INVALID_VALUE, "Verifier requires a SigstoreVerifierConfig."
        )
    artifact_sha256 = hashlib.sha256(artifact).hexdigest()
    version = _verifier_version()

    def finish(
        status: Status,
        reason_code: str,
        message: str,
        checks: list[SigstoreCheckResult],
        media_type: str | None = None,
    ) -> SigstoreVerificationResult:
        return _result(
            status,
            reason_code,
            message,
            artifact_sha256=artifact_sha256,
            checks=checks,
            media_type=media_type,
            verifier_version=version,
            policy=config.policy,
        )

    # 1. Explicit trust configuration: no implicit trust roots or identities.
    if config.trusted_root_path is None or config.policy is None:
        absent = [
            name
            for name, value in (
                ("trusted root", config.trusted_root_path),
                ("signer identity and OIDC issuer policy", config.policy),
            )
            if value is None
        ]
        return finish(
            Status.MISSING,
            "SIGSTORE_TRUST_CONFIGURATION_MISSING",
            "Native verification requires an explicitly configured trusted root, "
            "signer identity and OIDC issuer.",
            [
                _check(
                    SigstoreCheck.TRUST_CONFIGURATION,
                    Status.MISSING,
                    "SIGSTORE_TRUSTED_ROOT_MISSING"
                    if config.trusted_root_path is None
                    else "SIGSTORE_TRUST_POLICY_MISSING",
                    f"Not configured: {' and '.join(absent)}; trust is never "
                    "defaulted.",
                )
            ],
        )

    # 2. Bundle presence and supported profile, classified before verification.
    if bundle_json is None:
        return finish(
            Status.MISSING,
            "SIGSTORE_BUNDLE_MISSING",
            "No Sigstore bundle was supplied for the artifact.",
            [
                _check(
                    SigstoreCheck.BUNDLE_PROFILE,
                    Status.MISSING,
                    "SIGSTORE_BUNDLE_MISSING",
                    "No Sigstore bundle was supplied.",
                )
            ],
        )
    document, media_type, profile_issue = _bundle_shape(bundle_json)
    if profile_issue is not None or document is None:
        issue = profile_issue or _check(
            SigstoreCheck.BUNDLE_PROFILE,
            Status.FAILED,
            "SIGSTORE_BUNDLE_MALFORMED",
            "The Sigstore bundle could not be classified.",
        )
        return finish(
            issue.status, issue.reason_code, issue.message, [issue], media_type
        )

    # 3. The library is an optional extra; its absence is never success.
    try:
        from sigstore.errors import Error as SigstoreError
        from sigstore.errors import MetadataError, VerificationError
        from sigstore.models import Bundle, TrustedRoot
        from sigstore.verify import Verifier
        from sigstore.verify.policy import Identity
    except ImportError:
        return finish(
            Status.UNSUPPORTED,
            "SIGSTORE_VERIFIER_UNAVAILABLE",
            'Install the optional "supplylens[sigstore]" extra to enable native '
            "Sigstore verification.",
            [],
            media_type,
        )

    # 4. Trusted root: explicit local file, bounded, parsed by the library.
    trusted_root_bytes = _load_bounded(config.trusted_root_path, MAX_TRUSTED_ROOT_BYTES)
    if trusted_root_bytes is None:
        return finish(
            Status.MISSING,
            "SIGSTORE_TRUSTED_ROOT_UNAVAILABLE",
            "The configured trusted root file is unavailable or exceeds 1 MiB.",
            [
                _check(
                    SigstoreCheck.TRUST_CONFIGURATION,
                    Status.MISSING,
                    "SIGSTORE_TRUSTED_ROOT_UNAVAILABLE",
                    "The configured trusted root could not be read.",
                )
            ],
            media_type,
        )
    try:
        trusted_root = TrustedRoot.from_file(str(config.trusted_root_path))
        verifier = Verifier(trusted_root=trusted_root)
    except (MetadataError, VerificationError):
        return finish(
            Status.MISSING,
            "SIGSTORE_TRUST_MATERIAL_INCOMPLETE",
            "The configured trusted root lacks required certificate authorities "
            "or transparency logs.",
            [
                _check(
                    SigstoreCheck.TRUST_CONFIGURATION,
                    Status.MISSING,
                    "SIGSTORE_TRUST_MATERIAL_INCOMPLETE",
                    "No Fulcio certificate authority or transparency log is present "
                    "in the trusted root.",
                )
            ],
            media_type,
        )
    except Exception:  # Any trusted-root parse failure is explicit.
        return finish(
            Status.ERROR,
            "SIGSTORE_TRUSTED_ROOT_INVALID",
            "The configured trusted root is malformed or of an unsupported format.",
            [
                _check(
                    SigstoreCheck.TRUST_CONFIGURATION,
                    Status.ERROR,
                    "SIGSTORE_TRUSTED_ROOT_INVALID",
                    "The configured trusted root could not be loaded.",
                )
            ],
            media_type,
        )
    trust_ok = _check(
        SigstoreCheck.TRUST_CONFIGURATION,
        Status.PASSED,
        "SIGSTORE_TRUST_CONFIGURATION_LOADED",
        "An explicit trusted root, signer identity and OIDC issuer are configured.",
    )

    # 5. Library-level bundle parsing (structure, certificate, log entry shape).
    try:
        bundle = Bundle.from_json(bundle_json)
    except Exception:  # Malformed untrusted input fails closed.
        return finish(
            Status.FAILED,
            "SIGSTORE_BUNDLE_MALFORMED",
            "The Sigstore bundle failed library parsing and invariant checks.",
            [
                trust_ok,
                _check(
                    SigstoreCheck.BUNDLE_PROFILE,
                    Status.FAILED,
                    "SIGSTORE_BUNDLE_MALFORMED",
                    "The bundle is malformed or misses required verification material.",
                ),
            ],
            media_type,
        )
    kind, kind_version = _log_entry_kind(document)
    if kind != "hashedrekord":
        return finish(
            Status.UNSUPPORTED,
            "SIGSTORE_LOG_ENTRY_KIND_UNSUPPORTED",
            "Only hashedrekord transparency-log entries are supported.",
            [
                trust_ok,
                _check(
                    SigstoreCheck.BUNDLE_PROFILE,
                    Status.UNSUPPORTED,
                    "SIGSTORE_LOG_ENTRY_KIND_UNSUPPORTED",
                    "The bundle log entry kind is outside the supported profile.",
                ),
            ],
            media_type,
        )
    profile_ok = _check(
        SigstoreCheck.BUNDLE_PROFILE,
        Status.PASSED,
        "SIGSTORE_BUNDLE_PROFILE_SUPPORTED",
        f"Bundle {media_type} with a hashedrekord {kind_version} entry is "
        "within the supported profile.",
    )

    # 6. Full cryptographic verification, performed entirely by the library.
    policy = Identity(identity=config.policy.identity, issuer=config.policy.issuer)
    try:
        verifier.verify_artifact(artifact, bundle, policy)
    except MetadataError:
        return finish(
            Status.MISSING,
            "SIGSTORE_TRUST_MATERIAL_INCOMPLETE",
            "The configured trusted root lacks transparency-log or CT log keys.",
            [
                _check(
                    SigstoreCheck.TRUST_CONFIGURATION,
                    Status.MISSING,
                    "SIGSTORE_TRUST_MATERIAL_INCOMPLETE",
                    "Required log keys are absent from the trusted root.",
                ),
                profile_ok,
            ],
            media_type,
        )
    except VerificationError as error:
        return finish(
            Status.FAILED,
            "SIGSTORE_VERIFICATION_FAILED",
            "Sigstore verification failed; the artifact is not authenticated.",
            [
                trust_ok,
                profile_ok,
                *_attribute_failure(error, artifact_sha256, document, bundle, policy),
            ],
            media_type,
        )
    except SigstoreError:
        return finish(
            Status.ERROR,
            "SIGSTORE_VERIFIER_ERROR",
            "The Sigstore library reported an error; verification failed closed.",
            [trust_ok, profile_ok],
            media_type,
        )
    except Exception:  # Unexpected library failures fail closed.
        return finish(
            Status.ERROR,
            "SIGSTORE_VERIFIER_ERROR",
            "Unexpected verifier failure; verification failed closed.",
            [trust_ok, profile_ok],
            media_type,
        )

    return finish(
        Status.VERIFIED,
        "SIGSTORE_VERIFIED",
        "The bundle was verified against the artifact bytes, configured trusted "
        "root and trust policy.",
        [
            trust_ok,
            profile_ok,
            *(
                _check(item, Status.VERIFIED, "SIGSTORE_CHECK_VERIFIED", message)
                for item, message in _VERIFIED_MESSAGES.items()
            ),
        ],
        media_type,
    )


def _log_entry_kind(document: Mapping[str, object]) -> tuple[str | None, str | None]:
    material = document.get("verificationMaterial")
    entries = material.get("tlogEntries") if isinstance(material, Mapping) else None
    entry = entries[0] if isinstance(entries, list) and len(entries) == 1 else None
    kind_version = entry.get("kindVersion") if isinstance(entry, Mapping) else None
    if not isinstance(kind_version, Mapping):
        return None, None
    kind = kind_version.get("kind")
    version = kind_version.get("version")
    return (
        kind if isinstance(kind, str) else None,
        version if isinstance(version, str) else None,
    )


def _documented_digest(document: Mapping[str, object]) -> str | None:
    signature = document.get("messageSignature")
    digest = signature.get("messageDigest") if isinstance(signature, Mapping) else None
    if not isinstance(digest, Mapping) or digest.get("algorithm") != "SHA2_256":
        return None
    value = digest.get("digest")
    if not isinstance(value, str):
        return None
    try:
        return base64.b64decode(value, validate=True).hex()
    except (binascii.Error, ValueError):
        return None


def _attribute_failure(
    error: Exception,
    artifact_sha256: str,
    document: Mapping[str, object],
    bundle: "Bundle",
    policy: "Identity",
) -> list[SigstoreCheckResult]:
    """Attribute a library failure to a property only when it is unambiguous.

    Properties that cannot be attributed remain ``unknown``; a failure never
    turns any other property into a success.
    """
    from sigstore.errors import CertValidationError, VerificationError

    results: list[SigstoreCheckResult] = []
    if isinstance(error, CertValidationError):
        results.append(
            _check(
                SigstoreCheck.CERTIFICATE_CHAIN,
                Status.FAILED,
                "SIGSTORE_CERTIFICATE_CHAIN_INVALID",
                "The signing certificate does not chain to the configured trusted "
                "root at the verified signing time.",
            )
        )
    # The identity comparison is a policy decision on the certificate claims;
    # a mismatch rejects the bundle even though the claims are unauthenticated.
    try:
        policy.verify(bundle.signing_certificate)
    except VerificationError:
        results.append(
            _check(
                SigstoreCheck.SIGNER_IDENTITY,
                Status.FAILED,
                "SIGSTORE_IDENTITY_POLICY_MISMATCH",
                "The certificate identity or OIDC issuer does not match the "
                "configured trust policy.",
            )
        )
    documented = _documented_digest(document)
    if documented is not None and documented != artifact_sha256:
        results.append(
            _check(
                SigstoreCheck.ARTIFACT_SIGNATURE,
                Status.FAILED,
                "SIGSTORE_ARTIFACT_DIGEST_MISMATCH",
                "The bundle signs different bytes than the supplied artifact.",
            )
        )
    return results


def to_verification_checks(
    result: SigstoreVerificationResult, *, evidence_id: str | None = None
) -> tuple[VerificationCheck, ...]:
    """Project a result into report checks naming the verifier and profile."""
    if not isinstance(result, SigstoreVerificationResult):
        raise DomainError(
            ErrorCode.INVALID_VALUE, "Expected a SigstoreVerificationResult."
        )
    refs = (evidence_id,) if evidence_id is not None else ()
    version = result.verifier_version or "not installed"
    summary = VerificationCheck(
        check_id="sigstore.verification",
        kind="native_sigstore_verification",
        status=result.status,
        reason_code=result.reason_code,
        message=(
            f"{result.message} Verifier: {result.verifier} {version}. "
            f"Supported profile: {result.profile}."
        ),
        evidence_refs=refs,
    )
    return (summary,) + tuple(
        VerificationCheck(
            check_id=item.check.value,
            kind="native_sigstore_check",
            status=item.status,
            reason_code=item.reason_code,
            message=item.message,
            evidence_refs=refs,
        )
        for item in result.checks
    )


def cryptographic_coverage(
    result: SigstoreVerificationResult,
) -> CryptographicVerification:
    """Return the report coverage value: performed, partial or not_performed.

    ``performed`` means every cryptographic property has a determinate outcome
    (verified or failed); ``partial`` means some remain unknown after a
    failure; ``not_performed`` means verification never reached the library.
    """
    statuses = [
        item.status for item in result.checks if item.check in _CRYPTOGRAPHIC_CHECKS
    ]
    determinate = [s for s in statuses if s in (Status.VERIFIED, Status.FAILED)]
    if len(determinate) == len(_CRYPTOGRAPHIC_CHECKS):
        return CryptographicVerification.PERFORMED
    if determinate or result.reason_code == "SIGSTORE_VERIFICATION_FAILED":
        return CryptographicVerification.PARTIAL
    return CryptographicVerification.NOT_PERFORMED
