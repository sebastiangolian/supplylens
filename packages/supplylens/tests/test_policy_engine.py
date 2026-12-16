"""Tests for the deterministic, data-only policy evaluator."""

import json
from pathlib import Path

import pytest

from supplylens.application.policy_engine import (
    POLICY_SCHEMA_VERSION,
    PolicyContext,
    PolicyEvidence,
    evaluate_policy,
)
from supplylens.domain import (
    ArtifactSubject,
    Digest,
    DomainError,
    ErrorCode,
    EvidenceKind,
    Policy,
    PolicyRule,
    Status,
)

ARTIFACT_DIGEST = "a" * 64
OTHER_DIGEST = "b" * 64


def artifact() -> ArtifactSubject:
    return ArtifactSubject("artifact-1", (Digest("sha256", ARTIFACT_DIGEST),))


def evidence(
    evidence_id: str = "sbom-1",
    *,
    kind: EvidenceKind = EvidenceKind.SBOM,
    parse: Status = Status.PASSED,
    validation: Status = Status.PASSED,
    binding: Status = Status.PASSED,
    authenticity: Status = Status.UNKNOWN,
    digest: str | None = ARTIFACT_DIGEST,
    issuer: str | None = None,
) -> PolicyEvidence:
    digests = (Digest("sha256", digest),) if digest is not None else ()
    return PolicyEvidence(
        evidence_id,
        kind,
        parse,
        validation,
        binding,
        authenticity,
        digests,
        issuer,
    )


def evaluate(
    rules: tuple[PolicyRule, ...],
    evidence_items: tuple[PolicyEvidence, ...] = (),
    *,
    version: str = POLICY_SCHEMA_VERSION,
):
    policy = Policy("release-baseline", version, rules)
    return evaluate_policy(policy, PolicyContext(artifact(), evidence_items))


def test_required_evidence_passes_only_for_present_valid_evidence() -> None:
    rule = PolicyRule(
        "sbom-required",
        "evidence.required",
        parameters=(("kind", "sbom"),),
    )
    result = evaluate((rule,), (evidence(),))
    assert result.status is Status.PASSED
    assert result.rules[0].status is Status.PASSED
    assert result.rules[0].reason_code == "EVIDENCE_REQUIRED_SATISFIED"
    assert result.rules[0].evidence_refs == ("sbom-1",)


def test_required_evidence_is_missing_when_absent() -> None:
    result = evaluate(
        (
            PolicyRule(
                "sbom-required",
                "evidence.required",
                parameters=(("kind", "sbom"),),
            ),
        )
    )
    assert result.status is Status.MISSING
    assert result.rules[0].explanation.startswith("EVIDENCE_REQUIRED_MISSING:")


def test_required_evidence_does_not_pass_for_unknown_validation() -> None:
    result = evaluate(
        (
            PolicyRule(
                "sbom-required",
                "evidence.required",
                parameters=(("kind", "sbom"),),
            ),
        ),
        (evidence(validation=Status.UNKNOWN),),
    )
    assert result.status is Status.UNKNOWN


def test_schema_validity_is_evaluated_independently() -> None:
    rule = PolicyRule(
        "sbom-schema",
        "schema.valid",
        parameters=(("kind", "sbom"),),
    )
    passed = evaluate((rule,), (evidence(),))
    failed = evaluate((rule,), (evidence(validation=Status.FAILED),))
    assert passed.rules[0].status is Status.PASSED
    assert failed.rules[0].status is Status.FAILED
    assert failed.rules[0].explanation.startswith("SCHEMA_FAILED:")


def test_digest_match_passes_when_subject_matches_artifact() -> None:
    result = evaluate(
        (PolicyRule("digest", "digest.match"),),
        (evidence(),),
    )
    assert result.status is Status.PASSED
    assert result.rules[0].explanation.startswith("DIGEST_MATCH:")


def test_digest_mismatch_fails_closed() -> None:
    result = evaluate(
        (PolicyRule("digest", "digest.match"),),
        (evidence(digest=OTHER_DIGEST),),
    )
    assert result.status is Status.FAILED
    assert result.rules[0].explanation.startswith("DIGEST_MISMATCH:")


def test_digest_without_comparable_algorithm_remains_unknown() -> None:
    item = PolicyEvidence(
        "sbom-1",
        EvidenceKind.SBOM,
        Status.PASSED,
        Status.PASSED,
        Status.PASSED,
        Status.UNKNOWN,
        (Digest("sha512", "c" * 128),),
    )
    result = evaluate(
        (PolicyRule("digest", "digest.match"),),
        (item,),
    )
    assert result.status is Status.UNKNOWN
    assert result.rules[0].reason_code == "DIGEST_NOT_COMPARABLE"


def test_digest_rule_does_not_ignore_an_evidence_item_without_subject() -> None:
    result = evaluate(
        (PolicyRule("digest", "digest.match"),),
        (evidence(), evidence("sbom-2", digest=None)),
    )
    assert result.status is Status.MISSING
    assert result.rules[0].explanation.startswith("DIGEST_SUBJECT_MISSING:")


def test_provenance_presence_is_a_distinct_requirement() -> None:
    rule = PolicyRule("provenance", "provenance.present")
    absent = evaluate((rule,))
    present = evaluate(
        (rule,),
        (evidence("prov-1", kind=EvidenceKind.PROVENANCE),),
    )
    assert absent.status is Status.MISSING
    assert present.status is Status.PASSED


def test_issuer_identity_requires_verified_cryptographic_identity() -> None:
    rule = PolicyRule(
        "trusted-issuer",
        "issuer.identity",
        parameters=(("issuer", "https://issuer.example"),),
    )
    unverified = evaluate(
        (rule,),
        (
            evidence(
                "prov-1",
                kind=EvidenceKind.PROVENANCE,
                issuer="https://issuer.example",
            ),
        ),
    )
    verified = evaluate(
        (rule,),
        (
            evidence(
                "prov-1",
                kind=EvidenceKind.PROVENANCE,
                authenticity=Status.VERIFIED,
                issuer="https://issuer.example",
            ),
        ),
    )
    mismatch = evaluate(
        (rule,),
        (
            evidence(
                "prov-1",
                kind=EvidenceKind.PROVENANCE,
                authenticity=Status.VERIFIED,
                issuer="https://attacker.example",
            ),
        ),
    )
    assert unverified.status is Status.UNKNOWN
    assert verified.status is Status.PASSED
    assert mismatch.status is Status.FAILED


def test_issuer_requirement_cannot_be_configured_with_blank_identity() -> None:
    rule = PolicyRule(
        "trusted-issuer",
        "issuer.identity",
        parameters=(("issuer", " "),),
    )
    with pytest.raises(DomainError) as error:
        evaluate((rule,))
    assert error.value.code is ErrorCode.INVALID_RULE


def test_unknown_requirements_and_arbitrary_code_are_rejected() -> None:
    rule = PolicyRule("unsafe", "python.eval", parameters=(("code", "1+1"),))
    with pytest.raises(DomainError) as error:
        evaluate((rule,))
    assert error.value.code is ErrorCode.INVALID_RULE


def test_unknown_policy_schema_version_is_rejected() -> None:
    with pytest.raises(DomainError) as error:
        evaluate((PolicyRule("digest", "digest.match"),), version="2")
    assert error.value.code is ErrorCode.INVALID_POLICY


def test_rule_order_and_explanations_are_deterministic() -> None:
    rules = (
        PolicyRule("provenance", "provenance.present"),
        PolicyRule("sbom", "evidence.required", parameters=(("kind", "sbom"),)),
        PolicyRule("digest", "digest.match"),
    )
    facts = (
        evidence(),
        evidence("prov-1", kind=EvidenceKind.PROVENANCE),
    )
    first = evaluate(rules, facts)
    second = evaluate(rules, facts)
    assert first == second
    assert tuple(item.rule_id for item in first.rules) == (
        "provenance",
        "sbom",
        "digest",
    )


def test_optional_rules_are_explicitly_not_applicable() -> None:
    result = evaluate((PolicyRule("optional", "provenance.present", required=False),))
    assert result.status is Status.NOT_APPLICABLE
    assert result.rules[0].status is Status.NOT_APPLICABLE


def test_evidence_presence_passes_when_one_document_is_usable() -> None:
    result = evaluate(
        (
            PolicyRule(
                "sbom-required",
                "evidence.required",
                parameters=(("kind", "sbom"),),
            ),
        ),
        (
            evidence("sbom-good"),
            evidence("sbom-unsupported", validation=Status.UNSUPPORTED),
        ),
    )
    assert result.status is Status.PASSED
    assert result.rules[0].reason_code == "EVIDENCE_REQUIRED_SATISFIED"


def test_schema_validity_requires_every_supplied_document_to_pass() -> None:
    result = evaluate(
        (
            PolicyRule(
                "sbom-schema",
                "schema.valid",
                parameters=(("kind", "sbom"),),
            ),
        ),
        (
            evidence("sbom-good"),
            evidence("sbom-bad", validation=Status.FAILED),
        ),
    )
    assert result.status is Status.FAILED
    assert result.rules[0].reason_code == "SCHEMA_FAILED"


def test_digest_rule_respects_unknown_subject_binding_status() -> None:
    result = evaluate(
        (PolicyRule("digest", "digest.match"),),
        (evidence(binding=Status.UNKNOWN),),
    )
    assert result.status is Status.UNKNOWN
    assert result.rules[0].reason_code == "DIGEST_BINDING_UNKNOWN"


def test_issuer_identity_does_not_override_invalid_provenance() -> None:
    rule = PolicyRule(
        "trusted-issuer",
        "issuer.identity",
        parameters=(("issuer", "https://issuer.example"),),
    )
    result = evaluate(
        (rule,),
        (
            evidence(
                "prov-1",
                kind=EvidenceKind.PROVENANCE,
                parse=Status.FAILED,
                authenticity=Status.VERIFIED,
                issuer="https://issuer.example",
            ),
        ),
    )
    assert result.status is Status.FAILED
    assert result.rules[0].reason_code == "ISSUER_EVIDENCE_FAILED"


def test_issuer_identity_fails_on_explicit_authenticity_failure() -> None:
    rule = PolicyRule(
        "trusted-issuer",
        "issuer.identity",
        parameters=(("issuer", "https://issuer.example"),),
    )
    result = evaluate(
        (rule,),
        (
            evidence(
                "prov-1",
                kind=EvidenceKind.PROVENANCE,
                authenticity=Status.FAILED,
                issuer="https://issuer.example",
            ),
        ),
    )
    assert result.status is Status.FAILED
    assert result.rules[0].reason_code == "ISSUER_AUTHENTICITY_FAILED"


def test_digest_match_is_unknown_if_any_evidence_has_no_comparable_digest() -> None:
    incomparable = PolicyEvidence(
        "sbom-sha512",
        EvidenceKind.SBOM,
        Status.PASSED,
        Status.PASSED,
        Status.PASSED,
        Status.UNKNOWN,
        (Digest("sha512", "c" * 128),),
    )
    result = evaluate(
        (PolicyRule("digest", "digest.match"),),
        (evidence("sbom-sha256"), incomparable),
    )
    assert result.status is Status.UNKNOWN
    assert result.rules[0].reason_code == "DIGEST_NOT_COMPARABLE"


@pytest.mark.parametrize(
    ("evidence_id", "issuer"),
    [(None, None), ("prov-1", 42)],
)
def test_policy_evidence_rejects_invalid_identity_types(
    evidence_id: object, issuer: object
) -> None:
    with pytest.raises(DomainError) as error:
        PolicyEvidence(
            evidence_id,  # type: ignore[arg-type]
            EvidenceKind.PROVENANCE,
            Status.PASSED,
            Status.PASSED,
            Status.PASSED,
            Status.UNKNOWN,
            (),
            issuer,  # type: ignore[arg-type]
        )
    assert error.value.code is ErrorCode.EMPTY_REQUIRED_VALUE


def test_shared_python_typescript_policy_contract_vectors() -> None:
    root = Path(__file__).resolve().parents[3]
    vectors = json.loads(
        (root / "contracts/test-vectors/policy-parity-v1.json").read_text(
            encoding="utf-8"
        )
    )
    for case in vectors["cases"]:
        rule_data = case["rule"]
        rule = PolicyRule(
            rule_data["id"],
            rule_data["requirement"],
            parameters=tuple(sorted(rule_data.get("parameters", {}).items())),
        )
        items = []
        for item in case["evidence"]:
            digest_values = (
                (Digest("sha256", item["digest"]),)
                if item.get("digest") is not None
                else ()
            )
            items.append(
                PolicyEvidence(
                    item["id"],
                    EvidenceKind(item["kind"]),
                    Status.PASSED,
                    Status(item["status"]),
                    Status(item["subject_binding"]),
                    Status(item.get("authenticity", "unknown")),
                    digest_values,
                    item.get("issuer"),
                )
            )
        result = evaluate((rule,), tuple(items))
        assert result.status.value == case["expected"], case["id"]
        assert result.rules[0].status.value == case["expected"], case["id"]
