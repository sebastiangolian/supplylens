import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import App from "./App";

describe("App", () => {
  it("renders the product promise and the three analysis capabilities", () => {
    const markup = renderToStaticMarkup(<App />);

    expect(markup).toContain("Trust the evidence.");
    expect(markup).toContain("Understand the gaps.");
    expect(markup).toContain("Artifact identity");
    expect(markup).toContain("Evidence relationships");
    expect(markup).toContain("Explainable policy");
  });
});
