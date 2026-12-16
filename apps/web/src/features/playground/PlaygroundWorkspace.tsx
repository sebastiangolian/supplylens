import { useState } from "react";
import { assessBrowserInput, type BrowserAssessment, type PolicyRule } from "./engine";

const DEFAULT_POLICY = JSON.stringify(
  {
    id: "release-baseline",
    version: "1",
    rules: [
      { id: "sbom-required", requirement: "evidence.required", parameters: { kind: "sbom" } },
      { id: "subject-bound", requirement: "digest.match" },
      { id: "provenance-required", requirement: "provenance.present" },
      { id: "issuer-configured", requirement: "issuer.identity", parameters: { issuer: "https://issuer.example" } },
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
      const policyValue: unknown = JSON.parse(policyText);
      if (
        typeof policyValue !== "object" || policyValue === null ||
        !("id" in policyValue) || !("version" in policyValue) || !("rules" in policyValue) ||
        typeof policyValue.id !== "string" || typeof policyValue.version !== "string" ||
        !Array.isArray(policyValue.rules)
      ) throw new Error("POLICY_DOCUMENT_INVALID");

      const parsedEvidence: unknown = evidenceText.trim() ? JSON.parse(evidenceText) : [];
      const evidenceItems = Array.isArray(parsedEvidence) ? parsedEvidence : parsedEvidence === null ? [] : [parsedEvidence];
      const evidence = evidenceItems.map((item, index) => {
        if (typeof item !== "object" || item === null || Array.isArray(item)) throw new Error("EVIDENCE_DOCUMENT_INVALID");
        return { id: `evidence-${index + 1}`, json: JSON.stringify(item) };
      });
      const result = await assessBrowserInput({
        artifactName,
        artifactBytes: artifactFile ? await artifactFile.arrayBuffer() : new TextEncoder().encode(artifactText),
        evidence,
        policy: { id: policyValue.id, version: policyValue.version, rules: policyValue.rules as PolicyRule[] },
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
    const blob = new Blob([JSON.stringify(report, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "supplylens-assessment-report-v1.json";
    anchor.click();
    URL.revokeObjectURL(url);
  }

  const evidenceCount = report?.assessment.evidence.length ?? 0;
  const checkCount = report?.assessment.checks.length ?? 0;
  const outcome = report?.assessment.policy.status ?? "not run";

  return (
    <section className="playground" aria-labelledby="playground-title">
      <div className="playground-heading">
        <div>
          <p className="eyebrow">SUPPLY CHAIN WORKBENCH</p>
          <h2 id="playground-title">Inspect an artifact. Follow its evidence.</h2>
          <p className="workspace-note">A focused, local workspace for understanding what an artifact's evidence can—and cannot—establish.</p>
        </div>
        <span className="local-pill"><span aria-hidden="true" /> Runs in this browser</span>
      </div>

      <div className="workbench-grid">
        <section className="workbench-panel configuration-panel" aria-labelledby="configuration-title">
          <div className="panel-heading">
            <span className="panel-index">01</span>
            <div><p className="eyebrow">INPUT</p><h3 id="configuration-title">Artifact &amp; evidence</h3></div>
          </div>
          <p className="panel-description">Choose the artifact bytes and provide the evidence documents to examine.</p>
          <label className="playground-field">
            <span>Artifact name</span>
            <input value={artifactName} onChange={(event) => setArtifactName(event.target.value)} aria-label="Artifact name" />
          </label>
          <label className="playground-field">
            <span>Local artifact file <span className="field-hint">Optional · binary-safe</span></span>
            <input type="file" onChange={(event) => { const file = event.target.files?.[0] ?? null; setArtifactFile(file); if (file) setArtifactName(file.name); }} aria-label="Select local artifact file" />
          </label>
          <label className="playground-field">
            <span>Or UTF-8 artifact content</span>
            <textarea value={artifactText} onChange={(event) => { setArtifactText(event.target.value); setArtifactFile(null); }} rows={3} aria-label="Artifact content" />
          </label>
          <label className="playground-field">
            <span>Evidence documents <span className="field-hint">JSON · object or array</span></span>
            <textarea value={evidenceText} onChange={(event) => setEvidenceText(event.target.value)} rows={8} spellCheck={false} aria-label="Evidence JSON" placeholder="Paste SPDX, CycloneDX or in-toto JSON…" />
            <span className="field-hint">Supported subsets: SPDX 2.3, CycloneDX 1.5/1.6, in-toto Statement v1 / SLSA v1.</span>
          </label>
        </section>

        <section className="workbench-panel analysis-panel" aria-labelledby="analysis-title">
          <div className="panel-heading">
            <span className="panel-index">02</span>
            <div><p className="eyebrow">INSPECTION</p><h3 id="analysis-title">Evidence analysis</h3></div>
          </div>
          <p className="panel-description">See the artifact identity, parsed evidence and subject relationships produced by the browser engine.</p>
          <div className="analysis-summary">
            <div className="summary-item"><span>Artifact</span><strong>{artifactName || "Unnamed artifact"}</strong></div>
            <div className="summary-item"><span>Evidence records</span><strong>{report ? evidenceCount : "—"}</strong></div>
            <div className="summary-item"><span>Engine checks</span><strong>{report ? checkCount : "—"}</strong></div>
          </div>
          {report ? (
            <>
              <div className="digest-card">
                <span className="result-label">COMPUTED SHA-256</span>
                <code>{report.assessment.subject.digests[0]?.value ?? "Unavailable"}</code>
              </div>
              <div className="evidence-list">
                {report.assessment.evidence.length ? report.assessment.evidence.map((item) => (
                  <article className="evidence-row" key={item.id}>
                    <span className="evidence-symbol" aria-hidden="true">{item.kind === "provenance" ? "↗" : item.kind === "sbom" ? "▤" : "◇"}</span>
                    <div className="evidence-main"><strong>{item.format}{item.format_version ? ` · ${item.format_version}` : ""}</strong><span>{item.id} · subject binding: {item.subject_binding}</span></div>
                    <span className={`state-tag state-${item.status}`}>{item.status}</span>
                  </article>
                )) : <p className="empty-state">No evidence documents were supplied. Missing evidence is not treated as verified.</p>}
              </div>
              <p className="execution-note"><strong>Execution:</strong> SHA-256 and structural parsing run locally. Signatures, certificates and issuer authenticity are not verified.</p>
            </>
          ) : (
            <div className="empty-workspace"><span className="empty-icon" aria-hidden="true">⌁</span><strong>Analysis is ready when you are</strong><p>Run the assessment to see the artifact digest, evidence formats and subject bindings here.</p></div>
          )}
        </section>

        <section className="workbench-panel decision-panel" aria-labelledby="decision-title">
          <div className="panel-heading">
            <span className="panel-index">03</span>
            <div><p className="eyebrow">DECISION</p><h3 id="decision-title">Policy &amp; report</h3></div>
          </div>
          <p className="panel-description">Define the checks that matter and review each deterministic outcome with its explanation.</p>
          <label className="playground-field">
            <span>Policy definition <span className="field-hint">Version 1 · JSON</span></span>
            <textarea value={policyText} onChange={(event) => setPolicyText(event.target.value)} rows={12} spellCheck={false} aria-label="Policy JSON" />
          </label>
          <div className="decision-outcome">
            <span>Policy outcome</span>
            <strong className={report ? `state-${outcome}` : "state-idle"}>{outcome}</strong>
          </div>
          {report ? (
            <div className="rule-list">
              {report.assessment.policy.rules.map((rule) => (
                <article className="rule-row" key={rule.id}>
                  <div><strong>{rule.id}</strong><p>{rule.explanation}</p></div>
                  <span className={`state-tag state-${rule.status}`}>{rule.status}</span>
                </article>
              ))}
            </div>
          ) : <p className="empty-state compact-empty">Policy results will appear here after a local run.</p>}
          <div className="playground-actions">
            <button type="button" onClick={() => void runAssessment()} disabled={busy}>{busy ? "Assessing locally…" : "Run assessment"}</button>
            {report && <button className="secondary-button" type="button" onClick={downloadReport}>Download JSON report</button>}
          </div>
          <p className="privacy-note"><span aria-hidden="true">●</span> No network · No credentials · No uploads</p>
        </section>
      </div>
      {error && <p className="playground-error" role="alert">{error}</p>}
      {report && (
        <details className="raw-report">
          <summary>Inspect complete assessment-report-v1 JSON</summary>
          <pre>{JSON.stringify(report, null, 2)}</pre>
        </details>
      )}
    </section>
  );
}
