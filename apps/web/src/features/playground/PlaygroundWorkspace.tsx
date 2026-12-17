import { useState } from "react";
import {
  assessBrowserInput,
  MAX_ARTIFACT_BYTES,
  MAX_EVIDENCE_BYTES,
  MAX_EVIDENCE_DOCUMENTS,
  MAX_POLICY_BYTES,
  MAX_TOTAL_EVIDENCE_BYTES,
  type BrowserAssessment,
  type PolicyRule,
} from "./engine";

function assertTextSize(value: string, limit: number, errorCode: string): void {
  if (value.length > limit || new TextEncoder().encode(value).byteLength > limit) {
    throw new Error(errorCode);
  }
}

const DEFAULT_POLICY = JSON.stringify(
  {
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
      {
        id: "issuer-configured",
        requirement: "issuer.identity",
        parameters: { issuer: "https://issuer.example" },
      },
    ],
  },
  null,
  2,
);

export function PlaygroundWorkspace() {
  const [artifactName, setArtifactName] = useState("release-artifact.bin");
  const [artifactText, setArtifactText] = useState("SupplyLens local demo artifact");
  const [artifactFile, setArtifactFile] = useState<File | null>(null);
  const [evidenceText, setEvidenceText] = useState("");
  const [policyText, setPolicyText] = useState(DEFAULT_POLICY);
  const [report, setReport] = useState<BrowserAssessment | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function runAssessment() {
    setBusy(true);
    setError("");
    setReport(null);
    try {
      assertTextSize(policyText, MAX_POLICY_BYTES, "POLICY_SIZE_LIMIT_EXCEEDED");
      const policyValue: unknown = JSON.parse(policyText);
      if (
        typeof policyValue !== "object" ||
        policyValue === null ||
        !("id" in policyValue) ||
        !("version" in policyValue) ||
        !("rules" in policyValue) ||
        typeof policyValue.id !== "string" ||
        typeof policyValue.version !== "string" ||
        !Array.isArray(policyValue.rules)
      ) {
        throw new Error("POLICY_DOCUMENT_INVALID");
      }
      assertTextSize(
        evidenceText,
        MAX_TOTAL_EVIDENCE_BYTES,
        "EVIDENCE_TOTAL_SIZE_LIMIT_EXCEEDED",
      );
      const parsedEvidence: unknown = evidenceText.trim()
        ? JSON.parse(evidenceText)
        : [];
      const evidenceItems = Array.isArray(parsedEvidence)
        ? parsedEvidence
        : parsedEvidence === undefined || parsedEvidence === null
          ? []
          : [parsedEvidence];
      if (evidenceItems.length > MAX_EVIDENCE_DOCUMENTS) {
        throw new Error("EVIDENCE_COUNT_LIMIT_EXCEEDED");
      }
      const evidence = evidenceItems.map((item, index) => {
        if (typeof item !== "object" || item === null || Array.isArray(item)) {
          throw new Error("EVIDENCE_DOCUMENT_INVALID");
        }
        const json = JSON.stringify(item);
        assertTextSize(json, MAX_EVIDENCE_BYTES, "EVIDENCE_SIZE_LIMIT_EXCEEDED");
        return { id: `evidence-${index + 1}`, json };
      });
      let artifactBytes: ArrayBuffer | Uint8Array;
      if (artifactFile) {
        if (artifactFile.size > MAX_ARTIFACT_BYTES) {
          throw new Error("ARTIFACT_SIZE_LIMIT_EXCEEDED");
        }
        artifactBytes = await artifactFile.arrayBuffer();
      } else {
        assertTextSize(
          artifactText,
          MAX_ARTIFACT_BYTES,
          "ARTIFACT_SIZE_LIMIT_EXCEEDED",
        );
        artifactBytes = new TextEncoder().encode(artifactText);
      }
      const result = await assessBrowserInput({
        artifactName,
        artifactBytes,
        evidence,
        policy: {
          id: policyValue.id,
          version: policyValue.version,
          rules: policyValue.rules as PolicyRule[],
        },
      });
      setReport(result);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "ASSESSMENT_FAILED");
    } finally {
      setBusy(false);
    }
  }

  function downloadReport() {
    if (!report) return;
    const blob = new Blob([JSON.stringify(report, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "supplylens-assessment-report-v1.json";
    anchor.click();
    URL.revokeObjectURL(url);
  }

  return (
    <section className="playground" aria-labelledby="playground-title">
      <div>
        <p className="eyebrow">INTERACTIVE PLAYGROUND · LOCAL ONLY</p>
        <h2 id="playground-title">Explore evidence, not assumptions.</h2>
      </div>
      <p className="workspace-note">
        Enter an artifact, evidence JSON and a declarative policy. Analysis runs in this
        browser tab; nothing is uploaded. SHA-256 is real local computation. Signature
        and issuer authenticity are not verified in this demo.
      </p>
      <div className="playground-grid">
        <label className="playground-field">
          <span>Artifact name</span>
          <input
            value={artifactName}
            onChange={(event) => setArtifactName(event.target.value)}
            aria-label="Artifact name"
          />
        </label>
        <label className="playground-field">
          <span>Optional local artifact file (preferred for binary artifacts)</span>
          <input
            type="file"
            onChange={(event) => {
              const file = event.target.files?.[0] ?? null;
              setArtifactFile(file);
              if (file) setArtifactName(file.name);
            }}
            aria-label="Select local artifact file"
          />
        </label>
        <label className="playground-field">
          <span>Or artifact content (UTF-8 demo bytes)</span>
          <textarea
            value={artifactText}
            onChange={(event) => setArtifactText(event.target.value)}
            rows={4}
            aria-label="Artifact content"
          />
        </label>
        <label className="playground-field">
          <span>
            Evidence JSON (SPDX 2.3, CycloneDX 1.5/1.6, in-toto Statement v1 / SLSA v1)
          </span>
          <textarea
            value={evidenceText}
            onChange={(event) => setEvidenceText(event.target.value)}
            rows={10}
            spellCheck={false}
            aria-label="Evidence JSON"
            placeholder="Paste supported JSON object or array…"
          />
        </label>
        <label className="playground-field">
          <span>Policy JSON (version 1, data-only requirements)</span>
          <textarea
            value={policyText}
            onChange={(event) => setPolicyText(event.target.value)}
            rows={10}
            spellCheck={false}
            aria-label="Policy JSON"
          />
        </label>
      </div>
      <div className="playground-actions">
        <button type="button" onClick={() => void runAssessment()} disabled={busy}>
          {busy ? "Assessing locally…" : "Run local assessment"}
        </button>
        <span>No network · No credentials · No uploads</span>
      </div>
      {error && (
        <p className="playground-error" role="alert">
          {error}
        </p>
      )}
      {report && (
        <div className="playground-results" aria-live="polite">
          <div className="playground-result-heading">
            <div>
              <p className="eyebrow">ASSESSMENT RESULT</p>
              <h3>Policy outcome: {report.assessment.policy.status}</h3>
            </div>
            <button type="button" onClick={downloadReport}>
              Download JSON report
            </button>
          </div>
          <p>
            SHA-256: <code>{report.assessment.subject.digests[0].value}</code>
          </p>
          <p>
            Evidence: {report.assessment.evidence.length} · Checks:{" "}
            {report.assessment.checks.length} · Cryptographic verification: not
            performed
          </p>
          <ul>
            {report.assessment.policy.rules.map((rule) => (
              <li key={rule.id}>
                <strong>{rule.id}</strong> — {rule.status}: {rule.explanation}
              </li>
            ))}
          </ul>
          <details>
            <summary>View complete assessment-report-v1 JSON</summary>
            <pre>{JSON.stringify(report, null, 2)}</pre>
          </details>
        </div>
      )}
    </section>
  );
}
