import { useEffect } from "react";
import { getProductName } from "../app-config";
import { CapabilityCard } from "../components/CapabilityCard";
import { PlaygroundWorkspace } from "../features/playground/PlaygroundWorkspace";

const productName = getProductName(import.meta.env.VITE_APP_NAME);
const capabilities = [
  {
    number: "01",
    title: "Artifact identity",
    description:
      "Start with the exact bytes and a locally computed SHA-256 digest. Evidence is meaningful only when it refers to the artifact under review.",
  },
  {
    number: "02",
    title: "Evidence relationships",
    description:
      "Inspect supported SPDX and CycloneDX SBOMs alongside in-toto and SLSA provenance statements, then compare their subject digests.",
  },
  {
    number: "03",
    title: "Explainable policy",
    description:
      "Evaluate declarative requirements and see what passed, failed, is missing, unknown or unsupported—with reasons, not just a green tick.",
  },
];

export default function App() {
  useEffect(() => {
    document.title = `${productName} — Software Supply Chain Evidence Analyzer`;
  }, []);

  // prettier-ignore
  return (
    <div className="shell">
      <a className="skip-link" href="#main-content">Skip to content</a>
      <header className="site-header">
        <nav className="topbar" aria-label="Main navigation">
          <a className="wordmark" href="./" aria-label={`${productName} home`}>
            <span className="mark" aria-hidden="true">S</span>
            <span>{productName}</span>
          </a>
          <div className="topbar-links">
            <a href="#how-it-works">How it works</a>
            <a href="#capabilities">Capabilities</a>
            <a href="#technology">Technology</a>
            <a href="#security-privacy">Security &amp; privacy</a>
            <a className="nav-cta" href="#playground">Open playground <span aria-hidden="true">↗</span></a>
          </div>
          <details className="mobile-navigation">
            <summary aria-label="Open navigation menu">Menu</summary>
            <div className="mobile-navigation-panel">
              <a href="#how-it-works">How it works</a>
              <a href="#capabilities">Capabilities</a>
              <a href="#technology">Technology</a>
              <a href="#security-privacy">Security &amp; privacy</a>
              <a href="#playground">Open playground ↗</a>
            </div>
          </details>
        </nav>
      </header>
      <main id="main-content">

      <section className="hero" aria-labelledby="hero-title">
        <div className="hero-copy">
          <p className="eyebrow"><span className="eyebrow-line" /> SOFTWARE SUPPLY CHAIN · EVIDENCE ANALYSIS</p>
          <h1 id="hero-title">Know what your software evidence <span>actually proves.</span></h1>
          <p className="intro">
            Trust the evidence. Understand the gaps. SupplyLens connects SBOMs, build
            provenance and artifact identity in one explainable assessment—so teams
            can see what is supported, what is missing and where trust still needs to
            be established.
          </p>
          <div className="hero-actions">
            <a className="primary-link" href="#playground">Try the local playground <span aria-hidden="true">↗</span></a>
            <a className="secondary-link" href="#how-it-works">See how it works <span aria-hidden="true">↓</span></a>
          </div>
          <div className="hero-proof" aria-label="Product principles">
            <span><i aria-hidden="true">✓</i> Local-first</span>
            <span><i aria-hidden="true">✓</i> Explainable results</span>
            <span><i aria-hidden="true">✓</i> Open source</span>
          </div>
        </div>
        <aside className="hero-visual" aria-label="Illustration of connected software evidence">
          <div className="visual-topline"><span className="live-dot" /> EVIDENCE GRAPH <span className="visual-label">LOCAL ANALYSIS</span></div>
          <div className="artifact-node">
            <span className="node-icon" aria-hidden="true">◈</span>
            <div><strong>release-artifact.bin</strong><small>SHA-256 · artifact identity</small></div>
            <span className="node-state">SUBJECT</span>
          </div>
          <div className="graph-connector"><span /></div>
          <div className="evidence-nodes">
            <div className="evidence-node"><span className="evidence-icon sbom" aria-hidden="true">▤</span><div><strong>SBOM</strong><small>Components & metadata</small></div><span className="node-check">↔</span></div>
            <div className="evidence-node"><span className="evidence-icon provenance" aria-hidden="true">⌁</span><div><strong>Provenance</strong><small>Build statement</small></div><span className="node-check">↔</span></div>
            <div className="evidence-node"><span className="evidence-icon policy" aria-hidden="true">≋</span><div><strong>Policy</strong><small>Requirements & outcomes</small></div><span className="node-check">✓</span></div>
          </div>
          <div className="visual-foot"><span>Evidence is connected to one exact subject</span><span className="visual-foot-mark">SUPPLYLENS / 01</span></div>
        </aside>
      </section>

      <section className="problem-section" aria-labelledby="problem-title">
        <div className="problem-heading">
          <p className="eyebrow">THE PROBLEM</p>
          <h2 id="problem-title">Having evidence is not the same as having confidence.</h2>
        </div>
        <div className="problem-copy">
          <p>Modern builds produce a trail of artifacts: an SBOM describes components, provenance describes how something was built, and signatures can help establish who attested to it.</p>
          <p>But these documents are often reviewed in isolation. Do they describe the same artifact? Does the evidence satisfy the release policy? What is absent—and what has not actually been verified?</p>
          <p className="problem-emphasis">SupplyLens brings those questions into one transparent assessment.</p>
        </div>
      </section>

      <section className="capabilities" id="capabilities" aria-labelledby="capabilities-title">
        <div className="section-heading">
          <div><p className="eyebrow">WHAT SUPPLYLENS DOES</p><h2 id="capabilities-title">One artifact. Connected evidence. Clear decisions.</h2></div>
          <p>Move from disconnected documents to a traceable view of the evidence behind a release.</p>
        </div>
        <div className="cards">
          {capabilities.map((item) => <CapabilityCard key={item.number} {...item} />)}
        </div>
      </section>

      <section className="how-section" id="how-it-works" aria-labelledby="how-title">
        <div className="section-heading">
          <div><p className="eyebrow">A CLEARER WAY TO REVIEW</p><h2 id="how-title">From artifact to explainable outcome.</h2></div>
        </div>
        <div className="steps-grid">
          <article className="step-card"><span>01 / IDENTIFY</span><h3>Choose the artifact</h3><p>Use a local file or demo content. SupplyLens computes its SHA-256 digest in the browser.</p></article>
          <article className="step-card"><span>02 / CONNECT</span><h3>Provide the evidence</h3><p>Inspect supported SBOM and provenance JSON, and compare the subjects they claim to describe.</p></article>
          <article className="step-card"><span>03 / EVALUATE</span><h3>Read the policy result</h3><p>Run data-only policy checks, understand each outcome and export a structured JSON report.</p></article>
        </div>
      </section>

      <section className="technology-section" id="technology" aria-labelledby="technology-title">
        <div className="section-heading technology-heading">
          <div>
            <p className="eyebrow">UNDER THE HOOD</p>
            <h2 id="technology-title">A clear boundary between the browser and the native core.</h2>
          </div>
          <p>One product model, with execution modes that are deliberately not interchangeable.</p>
        </div>

        <div className="architecture-grid">
          <article className="architecture-card architecture-browser">
            <span className="architecture-kicker">01 / INTERACTIVE EXPERIENCE</span>
            <div className="architecture-brand"><span className="architecture-symbol">TS</span><div><h3>React + TypeScript</h3><p>Browser application · Vite</p></div></div>
            <p>Owns the interactive playground, local inputs, supported-subset parsing, digest binding, policy evaluation and browser-demo report.</p>
            <ul><li>Web Crypto computes SHA-256 from the selected bytes.</li><li>Evidence JSON is parsed and checked against supported subsets.</li><li>Results and JSON export stay in the browser session.</li></ul>
            <span className="architecture-tag">Runs in this demo</span>
          </article>
          <article className="architecture-card architecture-core">
            <span className="architecture-kicker">02 / DOMAIN & APPLICATION LAYER</span>
            <div className="architecture-brand"><span className="architecture-symbol python">Py</span><div><h3>Python core</h3><p>Domain · adapters · pipeline</p></div></div>
            <p>Provides the native domain and application foundation for normalized evidence, deterministic assessment, policy outcomes and reporting.</p>
            <ul><li>Standard adapters and domain objects.</li><li>Digest and evidence relationship modeling.</li><li>Deterministic policy evaluation and diagnostics.</li></ul>
            <span className="architecture-tag">Separate native implementation</span>
          </article>
          <article className="architecture-card architecture-contract">
            <span className="architecture-kicker">03 / SHARED LANGUAGE</span>
            <div className="architecture-brand"><span className="architecture-symbol json">{ }</span><div><h3>Versioned JSON contracts</h3><p>Evidence · policies · reports</p></div></div>
            <p>Explicit, versioned data shapes keep evidence, policy inputs and assessment results understandable across components.</p>
            <ul><li>Stable status vocabulary and diagnostics.</li><li>Machine-readable assessment reports.</li><li>Execution mode and limitations travel with results.</li></ul>
            <span className="architecture-tag">Interoperable data</span>
          </article>
        </div>

        <div className="analysis-flow" aria-labelledby="flow-title">
          <div className="flow-intro"><p className="eyebrow">THE ANALYSIS PIPELINE</p><h3 id="flow-title">Follow the evidence from bytes to decision.</h3><p>The browser demo performs these local steps; it does not call a hidden hosted verifier.</p></div>
          <ol className="flow-list">
            <li><span>01</span><div><strong>Identify the subject</strong><p>Read a selected local file or sample bytes and compute their SHA-256 digest.</p></div></li>
            <li><span>02</span><div><strong>Understand the evidence</strong><p>Parse supported JSON subsets: SBOMs describe components; provenance statements describe a claimed build and its subject.</p></div></li>
            <li><span>03</span><div><strong>Bind evidence to bytes</strong><p>Compare extracted SHA-256 subject digests with the digest computed from the artifact—not its filename.</p></div></li>
            <li><span>04</span><div><strong>Evaluate declared requirements</strong><p>Run a constrained, non-executable policy and preserve passed, failed, missing, unknown and unsupported outcomes.</p></div></li>
            <li><span>05</span><div><strong>Explain and export</strong><p>Show findings and rule explanations in a browser-demo JSON report with its execution limits.</p></div></li>
          </ol>
        </div>

        <div className="evidence-explainer">
          <article><span className="evidence-pill sbom-pill">SBOM</span><h3>What is in the artifact?</h3><p>A Software Bill of Materials describes software components and metadata. It helps answer what the artifact contains; its subject digest helps establish whether that inventory refers to the bytes being assessed.</p></article>
          <article><span className="evidence-pill provenance-pill">PROVENANCE</span><h3>How was it produced?</h3><p>Build provenance records claims about the build process, builder and materials. Its subject digest connects that statement to the artifact under review; a parsed claim is not, by itself, an authenticated identity.</p></article>
        </div>

        <div className="technology-rationale">
          <p className="eyebrow">WHY THIS STACK</p>
          <div><h3>Use the right tool at each boundary.</h3><p><strong>React and TypeScript</strong> make the browser workbench interactive and keep its supported input and output contracts explicit. <strong>Python</strong> provides a focused domain/application core for native workflows and adapter development. <strong>Versioned JSON</strong> makes evidence and outcomes inspectable, testable and portable without requiring a hosted service.</p></div>
        </div>

        <div className="verification-boundary" aria-labelledby="verification-title">
          <div className="verification-heading"><p className="eyebrow">CAPABILITY & TRUST BOUNDARY</p><h3 id="verification-title">Three different things. Never one misleading green tick.</h3></div>
          <div className="verification-grid">
            <article className="verification-item is-real"><span className="verification-state">REAL · IN THIS BROWSER</span><h4>Computed locally</h4><p>SHA-256 over selected bytes, supported JSON parsing and subset checks, digest comparison, deterministic policy evaluation and report generation.</p></article>
            <article className="verification-item is-demo"><span className="verification-state">SIMULATED · NOT VERIFIED</span><h4>Signature simulation</h4><p>The playground's signature demonstration controls change only a clearly labelled UI simulation; they are not evidence and never affect the policy result. The issuer.identity policy rule returns unknown because a text claim cannot be authenticated.</p></article>
            <article className="verification-item is-unavailable"><span className="verification-state">NOT AVAILABLE IN THIS DEMO</span><h4>Cryptographic verification</h4><p>No signature verification, certificate-chain or trust-root validation, Fulcio identity authentication, Rekor inclusion proof verification or native Sigstore verifier is performed here.</p></article>
          </div>
          <p className="verification-footnote">A valid JSON document is not proof of authenticity. A matching digest binds evidence to bytes; it does not prove who created the evidence or whether the software is safe.</p>
        </div>
      </section>

      <section className="trust-section" aria-labelledby="trust-title">
        <div className="trust-icon" aria-hidden="true">◎</div>
        <div><p className="eyebrow">BUILT FOR HONESTY</p><h2 id="trust-title">Clear about what is—and is not—verified.</h2><p>The browser playground performs real local hashing, supported evidence parsing, digest matching and policy evaluation. It does <strong>not</strong> verify signature cryptography, certificates, issuer authenticity or transparency-log inclusion. Those results are never presented as verified.</p></div>
        <a href="#playground">See the limits in action <span aria-hidden="true">↗</span></a>
      </section>

      <section className="security-privacy-section" id="security-privacy" aria-labelledby="security-privacy-title">
        <div className="section-heading">
          <div><p className="eyebrow">SECURITY, PRIVACY & IMPLEMENTATION STATUS</p><h2 id="security-privacy-title">Local by default. Explicit about the limits.</h2></div>
          <p>SupplyLens handles evidence as untrusted input and reports only the checks its current runtime actually performs.</p>
        </div>

        <div className="safety-grid">
          <article className="safety-card"><span className="safety-index">01 / INPUT SAFETY</span><h3>Evidence is data, never code.</h3><p>The browser parses JSON and evaluates a closed, declarative policy vocabulary. It does not execute artifacts, embedded scripts, policy expressions or build instructions. Unsupported formats and predicates stay unsupported; missing and unknown are not success.</p></article>
          <article className="safety-card"><span className="safety-index">02 / BOUNDED PROCESSING</span><h3>Limits are part of the contract.</h3><p>The current browser engine caps an artifact at 10 MiB, each evidence JSON document at 2 MiB, combined evidence at 10 MiB, the policy document at 1 MiB, evidence at 100 documents and policy rules at 100. Oversized input is rejected before it is parsed. Web Crypto must be available; if hashing fails, the assessment reports an error rather than inventing a digest.</p><p className="safety-note">These are implementation limits, not guarantees against every browser or parser resource-exhaustion risk.</p></article>
          <article className="safety-card"><span className="safety-index">03 / TRUST MODEL</span><h3>A match is not authenticity.</h3><p>Digest equality connects a supported evidence subject to the selected bytes. It does not authenticate the evidence producer, validate a signer, prove a build claim or establish that software is safe. Schema checks, binding, policy and cryptographic verification remain separate.</p></article>
        </div>

        <div className="privacy-panel">
          <div><p className="eyebrow">PRIVACY BY DEFAULT</p><h3>Your assessment stays in this browser session.</h3><p>The playground processes selected artifact bytes, evidence JSON and policy input in browser memory. It does not upload them to a SupplyLens backend, and the current app has no assessment-history persistence. No account, API key, analytics or telemetry is required for the local workflow.</p></div>
          <ul>
            <li>No artifact or evidence upload</li>
            <li>No localStorage or IndexedDB persistence</li>
            <li>No registry, trust-root or remote-evidence fetch</li>
            <li>JSON report and scenario files are downloaded only when you choose</li>
          </ul>
          <p className="privacy-caveat">Downloaded reports may contain artifact names, digests, package metadata and policy findings; exported scenario files also contain the artifact bytes, evidence and policy. Review and redact them before sharing; once downloaded, their storage and disclosure are under your control.</p>
        </div>

        <div className="implementation-status" aria-labelledby="implementation-status-title">
          <div className="status-heading"><p className="eyebrow">IMPLEMENTATION STATUS</p><h3 id="implementation-status-title">What exists today—and what does not.</h3></div>
          <div
            className="status-table-wrap"
            role="region"
            aria-label="Implementation status table; scroll horizontally to read all columns"
            tabIndex={0}
          >
            <table className="status-table">
              <thead><tr><th scope="col">Area</th><th scope="col">Current implementation</th><th scope="col">Status</th></tr></thead>
              <tbody>
                <tr><th scope="row">Browser playground</th><td>Local SHA-256, supported-subset parsing (SPDX 2.3, CycloneDX 1.5/1.6, in-toto Statement v1 / SLSA provenance v1), subject-digest matching, constrained policy evaluation, curated example scenarios, a step-by-step execution trace, versioned scenario JSON export/import and assessment JSON export.</td><td><span className="status-current">Implemented</span></td></tr>
                <tr><th scope="row">Python package</th><td>Immutable domain model, supported-subset evidence adapters, in-memory digest normalization/correlation, deterministic policy evaluation and versioned report serialization. It accepts digest values; it does not hash artifact files.</td><td><span className="status-current">Implemented core</span></td></tr>
                <tr><th scope="row">CLI</th><td>Only <code>--version</code> and <code>info</code> are available. There is no assessment command.</td><td><span className="status-limited">Limited</span></td></tr>
                <tr><th scope="row">Native trust verification</th><td>Python library only, via the opt-in <code>supplylens[sigstore]</code> extra: Sigstore bundle v0.2/v0.3 message signatures verified with sigstore-python against an explicitly configured trusted root, signer identity and OIDC issuer (certificate chain, Rekor inclusion proof, signature over the exact bytes). Not available in this browser playground and no CLI command.</td><td><span className="status-limited">Python opt-in</span></td></tr>
                <tr><th scope="row">Service integrations</th><td>No local HTTP API, hosted backend, database, registry integration or remote trust/evidence retrieval.</td><td><span className="status-unavailable">Not implemented</span></td></tr>
                <tr><th scope="row">Security scanning</th><td>No vulnerability database scanning, malware detection or universal software-safety verdict.</td><td><span className="status-unavailable">Out of scope</span></td></tr>
              </tbody>
            </table>
          </div>
          <p className="status-footnote">The playground submits one SBOM and one provenance JSON document per run. Its signature demonstration is a labelled simulation, not verification. The browser subset is deliberately narrower than full standards conformance.</p>
        </div>
      </section>

      <section className="playground-entry" aria-labelledby="playground-entry-title">
        <p className="eyebrow">READY TO EXPLORE?</p>
        <h2 id="playground-entry-title">Bring your evidence. Keep it local.</h2>
        <p>Try a sample or inspect your own artifact and JSON evidence. Analysis runs in this browser tab; nothing is uploaded.</p>
        <a className="primary-link" href="#playground">Launch the playground <span aria-hidden="true">↗</span></a>
      </section>

      <div id="playground"><PlaygroundWorkspace /></div>
      </main>
      <footer>
        <a className="footer-brand" href="./"><span className="mark" aria-hidden="true">S</span>{productName}</a>
        <span>Evidence, connected. Decisions, explained.</span>
        <a href="#hero-title">Back to top ↑</a>
      </footer>
    </div>
  );
}
