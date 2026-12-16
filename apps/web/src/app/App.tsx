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
    document.title = productName;
  }, []);

  return (
    <main className="shell">
      <nav className="topbar" aria-label="Main navigation">
        <a className="wordmark" href="./" aria-label={`${productName} home`}>
          <span className="mark" aria-hidden="true">S</span>
          <span>{productName}</span>
        </a>
        <div className="topbar-links">
          <a href="#how-it-works">How it works</a>
          <a href="#capabilities">Capabilities</a>
          <a className="nav-cta" href="#playground">Open playground <span aria-hidden="true">↗</span></a>
        </div>
      </nav>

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

      <section className="trust-section" aria-labelledby="trust-title">
        <div className="trust-icon" aria-hidden="true">◎</div>
        <div><p className="eyebrow">BUILT FOR HONESTY</p><h2 id="trust-title">Clear about what is—and is not—verified.</h2><p>The browser playground performs real local hashing, supported evidence parsing, digest matching and policy evaluation. It does <strong>not</strong> verify signature cryptography, certificates, issuer authenticity or transparency-log inclusion. Those results are never presented as verified.</p></div>
        <a href="#playground">See the limits in action <span aria-hidden="true">↗</span></a>
      </section>

      <section className="playground-entry" aria-labelledby="playground-entry-title">
        <p className="eyebrow">READY TO EXPLORE?</p>
        <h2 id="playground-entry-title">Bring your evidence. Keep it local.</h2>
        <p>Try a sample or inspect your own artifact and JSON evidence. Analysis runs in this browser tab; nothing is uploaded.</p>
        <a className="primary-link" href="#playground">Launch the playground <span aria-hidden="true">↗</span></a>
      </section>

      <div id="playground"><PlaygroundWorkspace /></div>
      <footer>
        <a className="footer-brand" href="./"><span className="mark" aria-hidden="true">S</span>{productName}</a>
        <span>Evidence, connected. Decisions, explained.</span>
        <a href="#hero-title">Back to top ↑</a>
      </footer>
    </main>
  );
}
