"""Evidence format adapters and normalized parser results."""

from supplylens.adapters.evidence import (
    AdapterDiagnostic,
    AdapterResult,
    AuthenticityStatus,
    ComponentDescriptor,
    EvidenceFormat,
    NormalizedEvidence,
    parse_cyclonedx,
    parse_evidence,
    parse_intoto_statement,
    parse_slsa_provenance,
    parse_spdx,
)

__all__ = [
    "AdapterDiagnostic",
    "AdapterResult",
    "AuthenticityStatus",
    "ComponentDescriptor",
    "EvidenceFormat",
    "NormalizedEvidence",
    "parse_cyclonedx",
    "parse_evidence",
    "parse_intoto_statement",
    "parse_slsa_provenance",
    "parse_spdx",
]
