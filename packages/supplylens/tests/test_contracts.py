"""Smoke tests for the language-neutral JSON contract files."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def test_assessment_report_schema_and_example_are_parseable() -> None:
    schema = json.loads(
        (ROOT / "contracts/json-schema/assessment-report-v1.schema.json").read_text(
            encoding="utf-8"
        )
    )
    example = json.loads(
        (ROOT / "contracts/examples/assessment-report-empty-v1.json").read_text(
            encoding="utf-8"
        )
    )
    assert schema["$schema"].endswith("2020-12/schema")
    assert set(schema["required"]).issubset(example)
    assert example["schema_version"] == "1"
    assert example["execution_mode"] == "browser_demo"
    assert example["cryptographic_verification"] == "not_performed"


def test_browser_demo_contract_forbids_native_crypto_claims() -> None:
    schema = json.loads(
        (ROOT / "contracts/json-schema/assessment-report-v1.schema.json").read_text(
            encoding="utf-8"
        )
    )
    rule = schema["allOf"][0]
    assert rule["if"]["properties"]["execution_mode"]["const"] == "browser_demo"
    assert (
        rule["then"]["properties"]["cryptographic_verification"]["const"]
        == "not_performed"
    )
