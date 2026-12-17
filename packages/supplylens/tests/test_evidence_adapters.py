"""Conformance and negative tests for supported evidence adapter subsets."""

from supplylens.adapters.evidence import (
    AuthenticityStatus,
    MAX_EVIDENCE_BYTES,
    EvidenceFormat,
    parse_cyclonedx,
    parse_evidence,
    parse_intoto_statement,
    parse_slsa_provenance,
    parse_spdx,
)
from supplylens.domain.status import Status


def spdx_document() -> dict[str, object]:
    return {
        "spdxVersion": "SPDX-2.3",
        "SPDXID": "SPDXRef-DOCUMENT",
        "name": "example",
        "documentDescribes": ["SPDXRef-Package"],
        "packages": [
            {
                "name": "example.whl",
                "SPDXID": "SPDXRef-Package",
                "versionInfo": "1.0.0",
                "checksums": [{"algorithm": "SHA256", "checksumValue": "a" * 64}],
            }
        ],
    }


def cyclonedx_document() -> dict[str, object]:
    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.6",
        "metadata": {
            "component": {
                "type": "application",
                "name": "example.whl",
                "hashes": [{"alg": "SHA-256", "content": "a" * 64}],
            }
        },
        "components": [
            {
                "type": "library",
                "name": "dependency",
                "version": "2.0.0",
                "purl": "pkg:pypi/dependency@2.0.0",
            }
        ],
    }


def intoto_document(
    *, predicate_type: str = "https://slsa.dev/provenance/v1"
) -> dict[str, object]:
    return {
        "_type": "https://in-toto.io/Statement/v1",
        "subject": [
            {
                "name": "example.whl",
                "digest": {"sha256": "a" * 64},
            }
        ],
        "predicateType": predicate_type,
        "predicate": {
            "buildDefinition": {"buildType": "https://example.test/build/v1"},
            "runDetails": {"builder": {"id": "https://builder.example.test"}},
        },
    }


def test_spdx_23_subset_normalizes_described_package_subject() -> None:
    result = parse_spdx(spdx_document())
    assert result.parse_status is Status.PASSED
    assert result.validation.status is Status.PASSED
    assert result.normalized is not None
    assert result.normalized.format is EvidenceFormat.SPDX
    assert result.normalized.subject is not None
    assert result.normalized.subject.digests[0].algorithm == "sha256"
    assert result.normalized.components[0].name == "example.whl"
    assert result.normalized.components[0].version == "1.0.0"
    assert result.authenticity is AuthenticityStatus.NOT_EVALUATED
    assert result.authenticity_status is Status.UNKNOWN


def test_spdx_unsupported_version_is_not_treated_as_valid() -> None:
    document = spdx_document()
    document["spdxVersion"] = "SPDX-3.0"
    result = parse_spdx(document)
    assert result.validation.status is Status.UNSUPPORTED
    assert result.normalized is None
    assert result.diagnostics[0].code == "SPDX_VERSION_UNSUPPORTED"


def test_spdx_malformed_package_entry_does_not_crash() -> None:
    document = spdx_document()
    document["packages"] = [None]
    result = parse_spdx(document)
    assert result.validation.status is Status.FAILED
    assert result.normalized is None


def test_cyclonedx_16_subset_normalizes_metadata_component() -> None:
    result = parse_cyclonedx(cyclonedx_document())
    assert result.validation.status is Status.PASSED
    assert result.normalized is not None
    assert result.normalized.subject is not None
    assert result.normalized.subject.digests[0].algorithm == "sha256"
    assert result.normalized.components[0].name == "dependency"
    assert result.normalized.components[0].purl == ("pkg:pypi/dependency@2.0.0")


def test_cyclonedx_unsupported_version_has_stable_diagnostic() -> None:
    document = cyclonedx_document()
    document["specVersion"] = "1.7"
    result = parse_cyclonedx(document)
    assert result.validation.status is Status.UNSUPPORTED
    assert result.diagnostics[0].code == "CYCLONEDX_VERSION_UNSUPPORTED"


def test_intoto_statement_preserves_unsupported_predicate_diagnostic() -> None:
    result = parse_intoto_statement(
        intoto_document(predicate_type="https://example.test/unknown/v1")
    )
    assert result.validation.status is Status.UNSUPPORTED
    assert result.normalized is None
    assert result.diagnostics[0].code == "INTOTO_PREDICATE_UNSUPPORTED"


def test_intoto_supported_statement_normalizes_slsa_v1_claims() -> None:
    result = parse_intoto_statement(intoto_document())
    assert result.validation.status is Status.PASSED
    assert result.normalized is not None
    assert result.normalized.kind.value == "provenance"
    assert dict(result.normalized.attributes)["builder_id"] == (
        "https://builder.example.test"
    )


def test_slsa_provenance_v1_adapter_is_independent_format_entrypoint() -> None:
    result = parse_slsa_provenance(intoto_document())
    assert result.format is EvidenceFormat.SLSA_PROVENANCE
    assert result.validation.status is Status.PASSED
    assert result.normalized is not None
    assert dict(result.normalized.attributes)["build_type"] == (
        "https://example.test/build/v1"
    )


def test_slsa_unsupported_predicate_is_reported_as_unsupported() -> None:
    result = parse_slsa_provenance(
        intoto_document(predicate_type="https://slsa.dev/provenance/v0.2")
    )
    assert result.format is EvidenceFormat.SLSA_PROVENANCE
    assert result.validation.status is Status.UNSUPPORTED
    assert result.diagnostics[0].code == "SLSA_PREDICATE_UNSUPPORTED"


def test_malformed_json_is_parse_failure_not_authenticity_failure() -> None:
    result = parse_spdx("{not-json")
    assert result.parse_status is Status.FAILED
    assert result.validation.status is Status.FAILED
    assert result.authenticity_status is Status.UNKNOWN
    assert result.diagnostics[0].code == "EVIDENCE_JSON_MALFORMED"


def test_dispatch_does_not_guess_unknown_formats() -> None:
    result = parse_evidence("custom-format", {})
    assert result.validation.status is Status.UNSUPPORTED
    assert result.diagnostics[0].code == "EVIDENCE_FORMAT_UNSUPPORTED"


def test_non_sha256_subject_algorithm_is_explicitly_unsupported() -> None:
    document = intoto_document()
    subject = document["subject"]
    assert isinstance(subject, list)
    subject_entry = subject[0]
    assert isinstance(subject_entry, dict)
    subject_entry["digest"] = {"sha512": "a" * 128}
    result = parse_intoto_statement(document)
    assert result.validation.status is Status.UNSUPPORTED
    assert result.normalized is None
    assert result.diagnostics[0].code == (
        "EVIDENCE_SUBJECT_DIGEST_ALGORITHM_UNSUPPORTED"
    )


def test_cyclonedx_malformed_hash_entry_is_not_ignored() -> None:
    document = cyclonedx_document()
    metadata = document["metadata"]
    assert isinstance(metadata, dict)
    component = metadata["component"]
    assert isinstance(component, dict)
    component["hashes"] = [None]
    result = parse_cyclonedx(document)
    assert result.validation.status is Status.FAILED
    assert result.diagnostics[0].code == "CYCLONEDX_HASH_INVALID"



def test_oversized_raw_evidence_is_rejected_before_json_deserialization() -> None:
    result = parse_spdx(" " * (MAX_EVIDENCE_BYTES + 1))

    assert result.parse_status is Status.FAILED
    assert result.validation.status is Status.FAILED
    assert result.normalized is None
    assert result.diagnostics[0].code == "EVIDENCE_SIZE_LIMIT_EXCEEDED"
