import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import App from "./App";

describe("App", () => {
  it(
    "renders the product promise, architecture areas and honest bootstrap state",
    () => {
      const markup = renderToStaticMarkup(<App />);
      expect(markup).toContain("Trust the evidence.");
      expect(markup).toContain("Understand the gaps.");
      expect(markup).toContain("Artifact identity");
      expect(markup).toContain("Evidence relationships");
      expect(markup).toContain("Explainable policy");
      expect(markup).toContain(
        "The assessment engine is not enabled in this bootstrap.",
      );
      expect(markup).toContain(
        "The browser playground will use the shared report contract",
      );
    },
  );
});
