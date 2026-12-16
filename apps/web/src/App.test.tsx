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
  });
});
