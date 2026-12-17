import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import App from "./App";

describe("App", () => {
  it("renders the product promise and interactive local assessment playground", () => {
    const markup = renderToStaticMarkup(<App />);
    expect(markup).toContain("Trust the evidence.");
    expect(markup).toContain("Understand the gaps.");
    expect(markup).toContain("Artifact identity");
    expect(markup).toContain("Evidence relationships");
    expect(markup).toContain("Explainable policy");
    expect(markup).toContain(
      "Enter an artifact, evidence JSON and a declarative policy.",
    );
    expect(markup).toContain("Run local assessment");
    expect(markup).toContain(
      "Signature and issuer authenticity are not verified in this demo.",
    );
    expect(markup).toContain(
      "A clear boundary between the browser and the native core.",
    );
    expect(markup).toContain("React + TypeScript");
    expect(markup).toContain("Python core");
    expect(markup).toContain("Versioned JSON contracts");
    expect(markup).toContain("What is in the artifact?");
    expect(markup).toContain("How was it produced?");
    expect(markup).toContain("REAL · IN THIS BROWSER");
    expect(markup).toContain("NOT IN CURRENT PLAYGROUND");
    expect(markup).toContain("NOT AVAILABLE IN THIS DEMO");
    expect(markup).toContain("No signature verification");
    expect(markup).toContain('href="#technology"');
    expect(markup).toContain("Local by default. Explicit about the limits.");
    expect(markup).toContain("Evidence is data, never code.");
    expect(markup).toContain("25 MB");
    expect(markup).toContain("Your assessment stays in this browser session.");
    expect(markup).toContain("No localStorage or IndexedDB persistence");
    expect(markup).toContain("What exists today—and what does not.");
    expect(markup).toContain("There is no assessment command.");
    expect(markup).toContain("Not implemented");
    expect(markup).toContain('href="#main-content">Skip to content');
    expect(markup).toContain('aria-label="Main navigation"');
    expect(markup).toContain('class="mobile-navigation"');
    expect(markup).toContain('href="#security-privacy"');
    expect(markup).toContain('id="main-content"');
    expect(markup).toContain('<header class="site-header">');
    expect(markup).toContain('<main id="main-content">');
  });
});
