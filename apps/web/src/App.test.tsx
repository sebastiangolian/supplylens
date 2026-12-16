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
    expect(markup).toContain("A clear boundary between the browser and the native core.");
    expect(markup).toContain("React + TypeScript");
    expect(markup).toContain("Python core");
    expect(markup).toContain("Versioned JSON contracts");
    expect(markup).toContain("What is in the artifact?");
    expect(markup).toContain("How was it produced?");
    expect(markup).toContain("REAL · IN THIS BROWSER");
    expect(markup).toContain("ILLUSTRATIVE · UI ONLY");
    expect(markup).toContain("NOT AVAILABLE IN THIS DEMO");
    expect(markup).toContain("No signature verification");
    expect(markup).toContain('href="#technology"');
  });
});
