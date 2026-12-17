"""Standards adapters for the explicitly supported MVP evidence subsets.

These adapters parse and normalize untrusted JSON only. They do not establish
cryptographic authenticity; that responsibility belongs to a native verifier.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
import json

from supplylens.domain.digest import Digest
from supplylens.domain.errors import DomainError, ErrorCode
from supplylens.domain.evidence import EvidenceKind, EvidenceSubject
from supplylens.domain.status import Status
from supplylens.domain.validation import ValidationIssue, ValidationResult


MAX_EVIDENCE_BYTES = 10 * 1024 * 1024


class EvidenceFormat(StrEnum):
    """External document formats recognized by the adapter registry."""

    SPDX = "spdx"
    CYCLONEDX = "cyclonedx"
    IN_TOTO = "in-toto"
    SLSA_PROVENANCE = "slsa-provenance"


class AuthenticityStatus(StrEnum):
    """Cryptographic authenticity is a separate, explicitly represented result."""

    NOT_EVALUATED = "not_evaluated"


@dataclass(frozen=True, slots=True)
class AdapterDiagnostic:
    """Stable adapter diagnostic with a source-document location."""

    code: str
    message: str
    path: str | None = None


@dataclass(frozen=True, slots=True)
class ComponentDescriptor:
    """Minimal normalized SBOM component identity."""

    name: str
    version: str | None = None
    purl: str | None = None

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "SBOM component name must not be empty.",
            )
        if self.version is not None and not self.version.strip():
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "SBOM component version must be omitted when blank.",
            )
        if self.purl is not None and not self.purl.strip():
            raise DomainError(
                ErrorCode.EMPTY_REQUIRED_VALUE,
                "SBOM component purl must be omitted when blank.",
            )


@dataclass(frozen=True, slots=True)
class NormalizedEvidence:
    """Format-neutral evidence facts extracted from a supported document."""

    kind: EvidenceKind
    format: EvidenceFormat
    format_version: str
    subject: EvidenceSubject | None
    attributes: tuple[tuple[str, str], ...] = ()
    components: tuple[ComponentDescriptor, ...] = ()


@dataclass(frozen=True, slots=True)
class AdapterResult:
    """Independent parse, schema, normalization and authenticity outcomes."""

    format: EvidenceFormat | None
    format_version: str | None
    parse_status: Status
    validation: ValidationResult
    normalized: NormalizedEvidence | None
    authenticity: AuthenticityStatus
    authenticity_status: Status
    diagnostics: tuple[AdapterDiagnostic, ...]


def _diagnostic(code: str, message: str, path: str | None = None) -> AdapterDiagnostic:
    return AdapterDiagnostic(code, message, path)


def _mapping(value: object) -> Mapping[str, object] | None:
    if isinstance(value, Mapping) and all(isinstance(key, str) for key in value):
        return value
    return None


def _text(value: object) -> str | None:
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


def _parse_json(
    source: str | Mapping[str, object],
) -> tuple[Mapping[str, object] | None, tuple[AdapterDiagnostic, ...]]:
    if isinstance(source, str):
        if len(source) > MAX_EVIDENCE_BYTES:
            return None, (
                _diagnostic(
                    "EVIDENCE_SIZE_LIMIT_EXCEEDED",
                    "Evidence document exceeds the 10 MiB input limit.",
                ),
            )
        try:
            if len(source.encode("utf-8")) > MAX_EVIDENCE_BYTES:
                return None, (
                    _diagnostic(
                        "EVIDENCE_SIZE_LIMIT_EXCEEDED",
                        "Evidence document exceeds the 10 MiB input limit.",
                    ),
                )
            value: object = json.loads(source)
        except (json.JSONDecodeError, RecursionError, UnicodeEncodeError):
            return None, (
                _diagnostic(
                    "EVIDENCE_JSON_MALFORMED",
                    "Evidence is not a valid JSON document.",
                ),
            )
    else:
        value = source
    document = _mapping(value)
    if document is None:
        return None, (
            _diagnostic(
                "EVIDENCE_DOCUMENT_NOT_OBJECT",
                "Evidence document root must be a JSON object.",
            ),
        )
    return document, ()


_SUPPORTED_DIGEST_ALGORITHMS = frozenset({"sha256"})


def _digest_subject(
    name: object, raw_digests: object, path: str
) -> tuple[EvidenceSubject | None, tuple[AdapterDiagnostic, ...]]:
    diagnostics: list[AdapterDiagnostic] = []
    if not isinstance(raw_digests, Mapping) or not raw_digests:
        return None, (
            _diagnostic(
                "EVIDENCE_SUBJECT_DIGESTS_MISSING",
                "Supported evidence subject must contain at least one digest.",
                path,
            ),
        )
    digests: list[Digest] = []
    entries = sorted(
        raw_digests.items(),
        key=lambda item: str(item[0]),
    )
    for algorithm, raw_value in entries:
        if not isinstance(algorithm, str) or not isinstance(raw_value, str):
            diagnostics.append(
                _diagnostic(
                    "EVIDENCE_SUBJECT_DIGEST_INVALID",
                    "Digest algorithms and values must be strings.",
                    path,
                )
            )
            continue
        canonical_algorithm = algorithm.strip().lower().replace("-", "")
        if canonical_algorithm not in _SUPPORTED_DIGEST_ALGORITHMS:
            diagnostics.append(
                _diagnostic(
                    "EVIDENCE_SUBJECT_DIGEST_ALGORITHM_UNSUPPORTED",
                    (
                        "Only SHA-256 subject digests are supported by "
                        "this adapter subset."
                    ),
                    f"{path}.{algorithm}",
                )
            )
            continue
        if len(raw_value) != 64:
            diagnostics.append(
                _diagnostic(
                    "EVIDENCE_SUBJECT_DIGEST_INVALID",
                    (
                        "SHA-256 digest values must contain exactly 64 "
                        "hexadecimal characters."
                    ),
                    f"{path}.{algorithm}",
                )
            )
            continue
        try:
            digests.append(Digest(canonical_algorithm, raw_value))
        except DomainError:
            diagnostics.append(
                _diagnostic(
                    "EVIDENCE_SUBJECT_DIGEST_INVALID",
                    "Digest algorithm or value is not supported.",
                    f"{path}.{algorithm}",
                )
            )
    if diagnostics or not digests:
        return None, tuple(diagnostics)
    subject_name = _text(name)
    return EvidenceSubject(tuple(digests), subject_name), ()


def _finish(
    evidence_format: EvidenceFormat,
    version: str | None,
    kind: EvidenceKind,
    subject: EvidenceSubject | None,
    attributes: tuple[tuple[str, str], ...],
    diagnostics: tuple[AdapterDiagnostic, ...],
    *,
    unsupported: bool = False,
    components: tuple[ComponentDescriptor, ...] = (),
) -> AdapterResult:
    if unsupported:
        status = Status.UNSUPPORTED
    elif diagnostics:
        status = Status.FAILED
    else:
        status = Status.PASSED
    normalized = None
    if status is Status.PASSED and version is not None:
        normalized = NormalizedEvidence(
            kind, evidence_format, version, subject, attributes, components
        )
    return AdapterResult(
        evidence_format,
        version,
        Status.PASSED,
        ValidationResult(
            status,
            tuple(
                ValidationIssue(item.code, item.message, item.path)
                for item in diagnostics
            ),
        ),
        normalized,
        AuthenticityStatus.NOT_EVALUATED,
        Status.UNKNOWN,
        diagnostics,
    )


def _failure(
    evidence_format: EvidenceFormat | None,
    diagnostic: AdapterDiagnostic,
    *,
    parse_status: Status = Status.PASSED,
    version: str | None = None,
) -> AdapterResult:
    return AdapterResult(
        evidence_format,
        version,
        parse_status,
        ValidationResult(
            (
                Status.UNSUPPORTED
                if diagnostic.code.endswith("UNSUPPORTED")
                else Status.FAILED
            ),
            (ValidationIssue(diagnostic.code, diagnostic.message, diagnostic.path),),
        ),
        None,
        AuthenticityStatus.NOT_EVALUATED,
        Status.UNKNOWN,
        (diagnostic,),
    )


def _normalize_components(
    raw_components: object, path: str
) -> tuple[tuple[ComponentDescriptor, ...], tuple[AdapterDiagnostic, ...]]:
    if raw_components is None:
        return (), ()
    if not isinstance(raw_components, list):
        return (), (
            _diagnostic(
                "SBOM_COMPONENTS_INVALID",
                "SBOM components/packages must be an array.",
                path,
            ),
        )
    components: list[ComponentDescriptor] = []
    diagnostics: list[AdapterDiagnostic] = []
    for index, raw_component in enumerate(raw_components):
        component = _mapping(raw_component)
        component_path = f"{path}[{index}]"
        name = _text(component.get("name")) if component is not None else None
        if component is None or name is None:
            diagnostics.append(
                _diagnostic(
                    "SBOM_COMPONENT_INVALID",
                    "Every SBOM component must be an object with a name.",
                    component_path,
                )
            )
            continue
        version = _text(component.get("version") or component.get("versionInfo"))
        purl = _text(component.get("purl"))
        components.append(ComponentDescriptor(name, version, purl))
    return tuple(components), tuple(diagnostics)


def parse_spdx(source: str | Mapping[str, object]) -> AdapterResult:
    """Parse the SPDX 2.3 JSON subset: documentDescribes + package checksums."""
    document, parse_diagnostics = _parse_json(source)
    if document is None:
        return _failure(None, parse_diagnostics[0], parse_status=Status.FAILED)
    version = _text(document.get("spdxVersion"))
    if version != "SPDX-2.3":
        return _failure(
            EvidenceFormat.SPDX,
            _diagnostic(
                "SPDX_VERSION_UNSUPPORTED",
                "Only SPDX-2.3 JSON documents are supported.",
                "spdxVersion",
            ),
            version=version,
        )
    packages = document.get("packages")
    described = document.get("documentDescribes")
    if (
        not isinstance(packages, list)
        or not isinstance(described, list)
        or not described
    ):
        return _failure(
            EvidenceFormat.SPDX,
            _diagnostic(
                "SPDX_DOCUMENT_STRUCTURE_INVALID",
                "SPDX packages and non-empty documentDescribes are required.",
            ),
            version=version,
        )
    components, component_diagnostics = _normalize_components(packages, "packages")
    if component_diagnostics:
        return _failure(EvidenceFormat.SPDX, component_diagnostics[0], version=version)
    package_by_id: dict[str, Mapping[str, object]] = {}
    for raw_package in packages:
        package = _mapping(raw_package)
        package_id = _text(package.get("SPDXID")) if package is not None else None
        if package is not None and package_id is not None:
            package_by_id[package_id] = package
    subjects: list[EvidenceSubject] = []
    for index, package_id in enumerate(described):
        if not isinstance(package_id, str) or package_id not in package_by_id:
            return _failure(
                EvidenceFormat.SPDX,
                _diagnostic(
                    "SPDX_DESCRIBED_PACKAGE_MISSING",
                    "documentDescribes references an absent package.",
                    f"documentDescribes[{index}]",
                ),
                version=version,
            )
        package = package_by_id[package_id]
        checksums = package.get("checksums", [])
        digest_map: dict[str, str] = {}
        if isinstance(checksums, list):
            for checksum in checksums:
                checksum_map = _mapping(checksum)
                if checksum_map is None:
                    return _failure(
                        EvidenceFormat.SPDX,
                        _diagnostic(
                            "SPDX_CHECKSUM_INVALID",
                            "Every SPDX checksum entry must be an object.",
                            f"packages.{package_id}.checksums",
                        ),
                        version=version,
                    )
                algorithm = _text(checksum_map.get("algorithm"))
                value = _text(checksum_map.get("checksumValue"))
                if algorithm is not None and value is not None:
                    digest_map[algorithm] = value
        subject, diagnostics = _digest_subject(
            package.get("name"), digest_map, f"packages.{package_id}.checksums"
        )
        if diagnostics or subject is None:
            return _failure(EvidenceFormat.SPDX, diagnostics[0], version=version)
        subjects.append(subject)
    if len(subjects) > 1:
        return _failure(
            EvidenceFormat.SPDX,
            _diagnostic(
                "SPDX_MULTIPLE_DESCRIBED_SUBJECTS_UNSUPPORTED",
                "The MVP adapter supports exactly one described artifact package.",
                "documentDescribes",
            ),
            version=version,
        )
    return _finish(
        EvidenceFormat.SPDX,
        version,
        EvidenceKind.SBOM,
        subjects[0],
        (),
        (),
        components=components,
    )


def parse_cyclonedx(source: str | Mapping[str, object]) -> AdapterResult:
    """Parse the CycloneDX 1.5/1.6 JSON metadata.component subject subset."""
    document, parse_diagnostics = _parse_json(source)
    if document is None:
        return _failure(None, parse_diagnostics[0], parse_status=Status.FAILED)
    version = _text(document.get("specVersion"))
    if document.get("bomFormat") != "CycloneDX":
        return _failure(
            EvidenceFormat.CYCLONEDX,
            _diagnostic(
                "CYCLONEDX_FORMAT_INVALID",
                "bomFormat must be CycloneDX.",
                "bomFormat",
            ),
            version=version,
        )
    if version not in {"1.5", "1.6"}:
        return _failure(
            EvidenceFormat.CYCLONEDX,
            _diagnostic(
                "CYCLONEDX_VERSION_UNSUPPORTED",
                "Only CycloneDX JSON versions 1.5 and 1.6 are supported.",
                "specVersion",
            ),
            version=version,
        )
    metadata = _mapping(document.get("metadata"))
    component = _mapping(metadata.get("component")) if metadata else None
    if component is None:
        return _failure(
            EvidenceFormat.CYCLONEDX,
            _diagnostic(
                "CYCLONEDX_SUBJECT_MISSING",
                "metadata.component is required for artifact subject binding.",
                "metadata.component",
            ),
            version=version,
        )
    hashes = component.get("hashes")
    digest_map: dict[str, str] = {}
    if isinstance(hashes, list):
        for item in hashes:
            hash_map = _mapping(item)
            if hash_map is None:
                return _failure(
                    EvidenceFormat.CYCLONEDX,
                    _diagnostic(
                        "CYCLONEDX_HASH_INVALID",
                        "Every CycloneDX hash entry must be an object.",
                        "metadata.component.hashes",
                    ),
                    version=version,
                )
            algorithm = _text(hash_map.get("alg"))
            value = _text(hash_map.get("content"))
            if algorithm is not None and value is not None:
                digest_map[algorithm] = value
    subject, diagnostics = _digest_subject(
        component.get("name"), digest_map, "metadata.component.hashes"
    )
    if diagnostics or subject is None:
        return _failure(EvidenceFormat.CYCLONEDX, diagnostics[0], version=version)
    components, component_diagnostics = _normalize_components(
        document.get("components", []), "components"
    )
    if component_diagnostics:
        return _failure(
            EvidenceFormat.CYCLONEDX, component_diagnostics[0], version=version
        )
    return _finish(
        EvidenceFormat.CYCLONEDX,
        version,
        EvidenceKind.SBOM,
        subject,
        (),
        (),
        components=components,
    )


def parse_intoto_statement(source: str | Mapping[str, object]) -> AdapterResult:
    """Parse in-toto Statement v1 subject binding and retain predicate metadata."""
    document, parse_diagnostics = _parse_json(source)
    if document is None:
        return _failure(None, parse_diagnostics[0], parse_status=Status.FAILED)
    statement_type = _text(document.get("_type"))
    if statement_type != "https://in-toto.io/Statement/v1":
        return _failure(
            EvidenceFormat.IN_TOTO,
            _diagnostic(
                "INTOTO_STATEMENT_TYPE_UNSUPPORTED",
                "Only in-toto Statement v1 is supported.",
                "_type",
            ),
            version=statement_type,
        )
    subjects = document.get("subject")
    if not isinstance(subjects, list) or len(subjects) != 1:
        return _failure(
            EvidenceFormat.IN_TOTO,
            _diagnostic(
                "INTOTO_SUBJECT_CARDINALITY_UNSUPPORTED",
                "The MVP supports exactly one in-toto subject.",
                "subject",
            ),
            version="v1",
        )
    subject_map = _mapping(subjects[0])
    if subject_map is None:
        return _failure(
            EvidenceFormat.IN_TOTO,
            _diagnostic(
                "INTOTO_SUBJECT_INVALID",
                "in-toto subject must be an object.",
                "subject[0]",
            ),
            version="v1",
        )
    subject, diagnostics = _digest_subject(
        subject_map.get("name"), subject_map.get("digest"), "subject[0].digest"
    )
    if diagnostics or subject is None:
        return _failure(EvidenceFormat.IN_TOTO, diagnostics[0], version="v1")
    predicate_type = _text(document.get("predicateType"))
    if predicate_type is None:
        return _failure(
            EvidenceFormat.IN_TOTO,
            _diagnostic(
                "INTOTO_PREDICATE_TYPE_REQUIRED",
                "predicateType is required.",
                "predicateType",
            ),
            version="v1",
        )
    predicate = _mapping(document.get("predicate"))
    if predicate is None:
        return _failure(
            EvidenceFormat.IN_TOTO,
            _diagnostic(
                "INTOTO_PREDICATE_INVALID",
                "predicate must be an object.",
                "predicate",
            ),
            version="v1",
        )
    if predicate_type != "https://slsa.dev/provenance/v1":
        return _finish(
            EvidenceFormat.IN_TOTO,
            "v1",
            EvidenceKind.PROVENANCE,
            subject,
            (("predicate_type", predicate_type),),
            (
                _diagnostic(
                    "INTOTO_PREDICATE_UNSUPPORTED",
                    "Statement parsed, but this predicate type is not supported.",
                    "predicateType",
                ),
            ),
            unsupported=True,
        )
    return _normalize_slsa_predicate(predicate, subject, EvidenceFormat.IN_TOTO, "v1")


def _normalize_slsa_predicate(
    predicate: Mapping[str, object],
    subject: EvidenceSubject,
    evidence_format: EvidenceFormat,
    statement_version: str,
) -> AdapterResult:
    """Validate the bounded SLSA provenance v1 predicate subset."""
    builder = _mapping(predicate.get("runDetails"))
    builder = _mapping(builder.get("builder")) if builder else None
    builder_id = _text(builder.get("id")) if builder else None
    build_definition = _mapping(predicate.get("buildDefinition"))
    build_type = (
        _text(build_definition.get("buildType"))
        if build_definition is not None
        else None
    )
    if builder_id is None or build_type is None:
        return _failure(
            evidence_format,
            _diagnostic(
                "SLSA_PROVENANCE_REQUIRED_FIELDS_MISSING",
                "SLSA v1 requires runDetails.builder.id and buildDefinition.buildType.",
                "predicate",
            ),
            version=statement_version,
        )
    attributes = (
        ("predicate_type", "https://slsa.dev/provenance/v1"),
        ("builder_id", builder_id),
        ("build_type", build_type),
    )
    return _finish(
        evidence_format,
        statement_version,
        EvidenceKind.PROVENANCE,
        subject,
        attributes,
        (),
    )


def parse_slsa_provenance(source: str | Mapping[str, object]) -> AdapterResult:
    """Parse a SLSA provenance v1 predicate in an in-toto Statement v1."""
    document, parse_diagnostics = _parse_json(source)
    if document is None:
        return _failure(None, parse_diagnostics[0], parse_status=Status.FAILED)
    if _text(document.get("_type")) != "https://in-toto.io/Statement/v1":
        return _failure(
            EvidenceFormat.SLSA_PROVENANCE,
            _diagnostic(
                "INTOTO_STATEMENT_TYPE_UNSUPPORTED",
                "SLSA provenance must be carried by in-toto Statement v1.",
                "_type",
            ),
            version=_text(document.get("_type")),
        )
    if _text(document.get("predicateType")) != "https://slsa.dev/provenance/v1":
        return _failure(
            EvidenceFormat.SLSA_PROVENANCE,
            _diagnostic(
                "SLSA_PREDICATE_UNSUPPORTED",
                "Only the SLSA provenance v1 predicate is supported.",
                "predicateType",
            ),
            version="v1",
        )
    subjects = document.get("subject")
    if not isinstance(subjects, list) or len(subjects) != 1:
        return _failure(
            EvidenceFormat.SLSA_PROVENANCE,
            _diagnostic(
                "INTOTO_SUBJECT_CARDINALITY_UNSUPPORTED",
                "The MVP supports exactly one in-toto subject.",
                "subject",
            ),
            version="v1",
        )
    subject_map = _mapping(subjects[0])
    if subject_map is None:
        return _failure(
            EvidenceFormat.SLSA_PROVENANCE,
            _diagnostic(
                "INTOTO_SUBJECT_INVALID",
                "in-toto subject must be an object.",
                "subject[0]",
            ),
            version="v1",
        )
    subject, diagnostics = _digest_subject(
        subject_map.get("name"), subject_map.get("digest"), "subject[0].digest"
    )
    if diagnostics or subject is None:
        return _failure(EvidenceFormat.SLSA_PROVENANCE, diagnostics[0], version="v1")
    predicate = _mapping(document.get("predicate"))
    if predicate is None:
        return _failure(
            EvidenceFormat.SLSA_PROVENANCE,
            _diagnostic(
                "SLSA_PREDICATE_INVALID",
                "SLSA provenance predicate must be an object.",
                "predicate",
            ),
            version="v1",
        )
    return _normalize_slsa_predicate(
        predicate,
        subject,
        EvidenceFormat.SLSA_PROVENANCE,
        "v1",
    )


def parse_evidence(
    evidence_format: str, source: str | Mapping[str, object]
) -> AdapterResult:
    """Dispatch an input document without guessing unknown format names."""
    try:
        if not isinstance(evidence_format, str):
            raise ValueError
        selected = EvidenceFormat(evidence_format.strip().lower())
    except ValueError:
        return _failure(
            None,
            _diagnostic(
                "EVIDENCE_FORMAT_UNSUPPORTED",
                "Evidence format is not supported by the adapter registry.",
            ),
            parse_status=Status.UNKNOWN,
        )
    adapters = {
        EvidenceFormat.SPDX: parse_spdx,
        EvidenceFormat.CYCLONEDX: parse_cyclonedx,
        EvidenceFormat.IN_TOTO: parse_intoto_statement,
        EvidenceFormat.SLSA_PROVENANCE: parse_slsa_provenance,
    }
    return adapters[selected](source)
