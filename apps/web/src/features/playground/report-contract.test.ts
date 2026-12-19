import { describe, expect, it } from "vitest";
import reportSchema from "../../../../../contracts/json-schema/assessment-report-v1.schema.json";
import { assessBrowserInput, type PolicyRule } from "./engine";
import { createScenarioDocuments, type Scenario } from "./scenarios";

type Schema = Record<string, unknown>;

const SUPPORTED_KEYWORDS = new Set([
  "$schema",
  "$id",
  "$ref",
  "$defs",
  "title",
  "description",
  "type",
  "additionalProperties",
  "required",
  "properties",
  "items",
  "minItems",
  "minLength",
  "pattern",
  "enum",
  "const",
  "allOf",
  "if",
  "then",
]);

function resolve(schema: Schema): Schema {
  const reference = schema.$ref;
  if (typeof reference !== "string") return schema;
  const name = reference.replace(/^#\/\$defs\//, "");
  const definitions = (reportSchema as Schema).$defs as Record<string, Schema>;
  const target = definitions[name];
  if (!target) throw new Error(`Unresolvable schema reference ${reference}`);
  return target;
}

/**
 * Minimal JSON Schema 2020-12 validator for exactly the keywords used by the
 * committed report contract. It throws on any other keyword so a schema change
 * cannot silently make this contract test weaker.
 */
function validate(value: unknown, rawSchema: Schema, path = "$"): string[] {
  const schema = resolve(rawSchema);
  for (const keyword of Object.keys(schema)) {
    if (!SUPPORTED_KEYWORDS.has(keyword)) {
      throw new Error(`Unsupported schema keyword ${keyword} at ${path}`);
    }
  }
  const errors: string[] = [];
  if ("const" in schema && value !== schema.const) {
    errors.push(`${path}: expected ${JSON.stringify(schema.const)}`);
  }
  if (Array.isArray(schema.enum) && !schema.enum.includes(value)) {
    errors.push(`${path}: ${JSON.stringify(value)} is not in the enum`);
  }
  const isObject = typeof value === "object" && value !== null && !Array.isArray(value);
  if (schema.type === "object" && !isObject) {
    return [...errors, `${path}: expected an object`];
  }
  // As in JSON Schema, object keywords apply to objects even without "type"
  // (the browser-mode "if"/"then" branches rely on this).
  if (isObject) {
    const record = value as Record<string, unknown>;
    const properties = (schema.properties ?? {}) as Record<string, Schema>;
    for (const key of (schema.required ?? []) as string[]) {
      if (!(key in record)) errors.push(`${path}: missing required ${key}`);
    }
    for (const [key, child] of Object.entries(record)) {
      if (key in properties) {
        errors.push(...validate(child, properties[key], `${path}.${key}`));
      } else if (schema.additionalProperties === false) {
        errors.push(`${path}: unexpected property ${key}`);
      }
    }
  }
  if (schema.type === "array") {
    if (!Array.isArray(value)) return [...errors, `${path}: expected an array`];
    if (typeof schema.minItems === "number" && value.length < schema.minItems) {
      errors.push(`${path}: expected at least ${schema.minItems} items`);
    }
    if (schema.items) {
      value.forEach((item, index) => {
        errors.push(...validate(item, schema.items as Schema, `${path}[${index}]`));
      });
    }
  }
  if (schema.type === "string") {
    if (typeof value !== "string") return [...errors, `${path}: expected a string`];
    if (typeof schema.minLength === "number" && value.length < schema.minLength) {
      errors.push(`${path}: shorter than ${schema.minLength}`);
    }
    if (typeof schema.pattern === "string" && !new RegExp(schema.pattern).test(value)) {
      errors.push(`${path}: does not match ${schema.pattern}`);
    }
  }
  for (const branch of (schema.allOf ?? []) as Schema[]) {
    errors.push(...validate(value, branch, path));
  }
  if (schema.if && schema.then) {
    const matches = validate(value, schema.if as Schema, path).length === 0;
    if (matches) errors.push(...validate(value, schema.then as Schema, path));
  }
  return errors;
}

function validateReport(value: unknown): string[] {
  return validate(value, reportSchema as Schema);
}

const ARTIFACT =
  "SupplyLens demo release\npayment-service=payments-api\nversion=2.4.1\nbuild=release";

const policy: { id: string; version: string; rules: PolicyRule[] } = {
  id: "release-baseline",
  version: "1",
  rules: [
    {
      id: "sbom-required",
      requirement: "evidence.required",
      parameters: { kind: "sbom" },
    },
    { id: "subject-bound", requirement: "digest.match" },
    { id: "provenance-required", requirement: "provenance.present" },
    { id: "sbom-schema", requirement: "schema.valid", parameters: { kind: "sbom" } },
    {
      id: "issuer-configured",
      requirement: "issuer.identity",
      parameters: { issuer: "https://issuer.example" },
    },
  ],
};

async function reportFor(evidence: Array<{ id: string; json: string }>) {
  return assessBrowserInput({
    artifactName: "payments-api-2.4.1.bin",
    artifactBytes: new TextEncoder().encode(ARTIFACT),
    evidence,
    policy,
  });
}

async function scenarioReport(scenario: Scenario) {
  const documents = await createScenarioDocuments(scenario, ARTIFACT);
  return reportFor(
    [
      { id: "sbom-1", json: documents.sbom },
      { id: "provenance-1", json: documents.provenance },
    ].filter((item) => item.json.length > 0),
  );
}

describe("browser report conforms to the committed assessment-report-v1 schema", () => {
  it.each<Scenario>([
    "starter",
    "release-ready",
    "missing-provenance",
    "digest-mismatch",
  ])("the %s scenario report is schema-valid", async (scenario) => {
    const report = await scenarioReport(scenario);
    expect(validateReport(JSON.parse(JSON.stringify(report)))).toEqual([]);
  });

  it("reports for malformed and unsupported evidence stay schema-valid", async () => {
    const report = await reportFor([
      { id: "broken", json: "{ not json" },
      { id: "unsupported", json: JSON.stringify({ bomFormat: "Unknown" }) },
    ]);
    expect(report.assessment.evidence.map((item) => item.status)).not.toContain(
      "passed",
    );
    expect(validateReport(JSON.parse(JSON.stringify(report)))).toEqual([]);
  });

  it("the validator rejects contract violations a browser report must never contain", async () => {
    const report = JSON.parse(
      JSON.stringify(await scenarioReport("release-ready")),
    ) as Record<string, unknown> & { assessment: Record<string, unknown> };

    expect(
      validateReport({ ...report, cryptographic_verification: "performed" }),
    ).toEqual(['$.cryptographic_verification: expected "not_performed"']);
    expect(validateReport({ ...report, share_url: "https://example.invalid" })).toEqual(
      ["$: unexpected property share_url"],
    );
    expect(
      validateReport({
        ...report,
        assessment: { ...report.assessment, subject: { digests: [] } },
      }),
    ).toEqual(["$.assessment.subject.digests: expected at least 1 items"]);
  });
});
