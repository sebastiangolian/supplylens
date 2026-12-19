import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import App from "./App";

function expectMarkupToContain(markup: string, expected: string) {
  const containsExpectedText = markup.includes(expected);
  expect(
    containsExpectedText,
    [
      `Expected server-rendered App markup to contain: ${JSON.stringify(expected)}`,
      `Measured includes result: ${containsExpectedText}`,
      `Measured markup length: ${markup.length} characters`,
      `Measured markup: ${markup}`,
    ].join("\n"),
  ).toBe(true);
}

describe("App", () => {
  it("renders the product homepage and the interactive local assessment playground", () => {
    const markup = renderToStaticMarkup(<App />);

    for (const expected of [
      // Product homepage
      "Trust the evidence.",
      "Understand the gaps.",
      "One artifact. Connected evidence.",
      "Artifact identity",
      "Evidence relationships",
      "Explainable policy",
      "A clear boundary between the browser and the native core.",
      "React + TypeScript",
      "Python core",
      "Versioned JSON contracts",
      "What is in the artifact?",
      "How was it produced?",
      "REAL · IN THIS BROWSER",
      "SIMULATED · NOT VERIFIED",
      "NOT AVAILABLE IN THIS DEMO",
      "No signature verification",
      'href="#technology"',
      "Local by default. Explicit about the limits.",
      "Evidence is data, never code.",
      "10 MiB",
      "Your assessment stays in this browser session.",
      "No localStorage or IndexedDB persistence",
      "What exists today—and what does not.",
      "There is no assessment command.",
      "Not implemented",
      'href="#main-content">Skip to content',
      'aria-label="Main navigation"',
      'class="mobile-navigation"',
      'href="#security-privacy"',
      '<header class="site-header">',
      '<main id="main-content">',
      'href="#playground"',
      '<div id="playground">',
      // Interactive playground
      "Inspect an artifact. Follow its evidence.",
      "Artifact &amp; evidence",
      "Example scenario",
      "Artifact name",
      "Or UTF-8 artifact content",
      "SBOM document",
      "Provenance document",
      "Policy definition",
      "Load example",
      "Re-run assessment",
      "Export scenario JSON",
      "Import scenario JSON",
      "Signature demonstration parameters",
      "Simulated · not verified",
      "No network · No credentials · No uploads",
    ]) {
      expectMarkupToContain(markup, expected);
    }
  });
});
