import { describe, expect, it } from "vitest";
import { assessBrowserInput } from "./engine";
import { createScenarioDocuments, type Scenario } from "./scenarios";

const ARTIFACT =
  "SupplyLens demo release\npayment-service=payments-api\nversion=2.4.1\nbuild=release";

const policy = {
  id: "release-baseline",
  version: "1",
  rules: [
    {
      id: "sbom-required",
      requirement: "evidence.required" as const,
      parameters: { kind: "sbom" },
    },
    { id: "subject-bound", requirement: "digest.match" as const },
    { id: "provenance-required", requirement: "provenance.present" as const },
    {
      id: "issuer-configured",
      requirement: "issuer.identity" as const,
      parameters: { issuer: "https://issuer.example" },
    },
  ],
};

async function runScenario(scenario: Scenario) {
  const documents = await createScenarioDocuments(scenario, ARTIFACT);
  const evidence = [
    { id: "sbom-1", json: documents.sbom },
    { id: "provenance-1", json: documents.provenance },
  ].filter((item) => item.json.length > 0);
  return assessBrowserInput({
    artifactName: "payments-api-2.4.1.bin",
    artifactBytes: new TextEncoder().encode(ARTIFACT),
    evidence,
    policy,
  });
}

describe("deterministic release showcase scenarios", () => {
  it("binds the generated SBOM and provenance to the locally hashed artifact", async () => {
    const report = await runScenario("release-ready");

    expect(report.execution_mode).toBe("browser_demo");
    expect(report.cryptographic_verification).toBe("not_performed");
    expect(report.assessment.evidence).toHaveLength(2);
    expect(
      report.assessment.evidence.every(
        (item) => item.status === "passed" && item.subject_binding === "passed",
      ),
    ).toBe(true);
    expect(report.assessment.policy.rules).toEqual(
      expect.arrayContaining([
        expect.objectContaining({ id: "sbom-required", status: "passed" }),
        expect.objectContaining({ id: "subject-bound", status: "passed" }),
        expect.objectContaining({ id: "provenance-required", status: "passed" }),
        expect.objectContaining({ id: "issuer-configured", status: "unknown" }),
      ]),
    );
    expect(report.assessment.policy.status).toBe("unknown");
  });

  it("rejects evidence whose subject digest differs from the computed artifact digest", async () => {
    const report = await runScenario("digest-mismatch");

    expect(report.assessment.evidence).toHaveLength(2);
    expect(
      report.assessment.evidence.every((item) => item.subject_binding === "failed"),
    ).toBe(true);
    expect(
      report.assessment.policy.rules.find((rule) => rule.id === "subject-bound")
        ?.status,
    ).toBe("failed");
    expect(report.assessment.policy.status).toBe("failed");
  });

  it("keeps omitted provenance as missing rather than treating absence as success", async () => {
    const report = await runScenario("missing-provenance");

    expect(report.assessment.evidence).toHaveLength(1);
    expect(report.assessment.evidence[0].kind).toBe("sbom");
    expect(
      report.assessment.policy.rules.find(
        (rule) => rule.id === "provenance-required",
      )?.status,
    ).toBe("missing");
    expect(report.assessment.policy.status).toBe("missing");
  });

  it("produces identical evidence documents for identical scenario inputs", async () => {
    await expect(
      createScenarioDocuments("release-ready", ARTIFACT),
    ).resolves.toEqual(await createScenarioDocuments("release-ready", ARTIFACT));
  });
});
