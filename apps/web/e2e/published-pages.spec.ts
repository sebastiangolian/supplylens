import { createHash } from "node:crypto";
import { expect, test } from "@playwright/test";

const artifactContent = "SupplyLens published Pages smoke artifact v1";

test("published GitHub Pages serves the product and completes a user-input assessment", async ({
  page,
  request,
  baseURL,
}) => {
  expect(baseURL).toBe("https://sebastiangolian.github.io/test/");

  const response = await page.goto("./");
  expect(response, "homepage navigation should return a document response").not.toBeNull();
  expect(response!.status()).toBe(200);
  await expect(page).toHaveTitle(
    "SupplyLens — Software Supply Chain Evidence Analyzer",
  );

  await expect(page.getByRole("banner")).toBeVisible();
  await expect(
    page.getByRole("navigation", { name: "Main navigation" }),
  ).toBeVisible();
  await expect(page.getByRole("main")).toBeVisible();
  await expect(
    page.getByRole("heading", {
      level: 1,
      name: /Know what your software evidence actually proves/,
    }),
  ).toBeVisible();

  const localAssets = await page.locator('link[href], script[src], img[src]').evaluateAll(
    (elements) =>
      elements
        .map((element) =>
          element instanceof HTMLLinkElement
            ? element.href
            : element instanceof HTMLScriptElement || element instanceof HTMLImageElement
              ? element.src
              : "",
        )
        .filter((url) => url.startsWith(window.location.origin)),
  );
  expect(localAssets.length, "the page should reference local static assets").toBeGreaterThan(0);
  for (const assetUrl of [...new Set(localAssets)]) {
    const assetResponse = await request.get(assetUrl);
    expect(
      assetResponse.status(),
      `static asset should load: ${assetUrl}`,
    ).toBe(200);
  }

  const faviconHref = await page.locator('link[rel="icon"]').getAttribute("href");
  expect(faviconHref).toBeTruthy();
  const faviconResponse = await request.get(new URL(faviconHref!, page.url()).toString());
  expect(faviconResponse.status()).toBe(200);

  const navigation = page.getByRole("navigation", { name: "Main navigation" });
  const playgroundLink = navigation.getByRole("link", { name: /Open playground/ });
  await expect(playgroundLink).toHaveAttribute("href", "#playground");
  await playgroundLink.click();
  await expect(page).toHaveURL(/#playground$/);
  await expect(
    page.getByRole("heading", { name: /Explore evidence, not assumptions/ }),
  ).toBeVisible();

  const digest = createHash("sha256").update(artifactContent, "utf8").digest("hex");
  const evidence = {
    bomFormat: "CycloneDX",
    specVersion: "1.5",
    version: 1,
    metadata: {
      component: {
        name: "supplylens-smoke-artifact",
        hashes: [{ alg: "SHA-256", content: digest }],
      },
    },
  };
  const policy = {
    id: "published-pages-smoke",
    version: "1",
    rules: [{ id: "artifact-digest-matches-sbom", requirement: "digest.match" }],
  };

  await page.getByRole("textbox", { name: "Artifact name" }).fill("pages-smoke.bin");
  await page.getByRole("textbox", { name: "Artifact content" }).fill(artifactContent);
  await page.getByRole("textbox", { name: /Evidence JSON/ }).fill(JSON.stringify(evidence));
  await page.getByRole("textbox", { name: "Policy JSON" }).fill(JSON.stringify(policy));
  await page.getByRole("button", { name: "Run local assessment" }).click();

  const result = page.locator(".playground-results");
  await expect(result).toBeVisible();
  await expect(
    result.getByRole("heading", { name: "Policy outcome: passed" }),
  ).toBeVisible();
  await expect(result).toContainText(digest);
  await expect(result).toContainText("artifact-digest-matches-sbom");
  await expect(result).toContainText("Cryptographic verification: not performed");

  const report = result.locator("details");
  await report.locator("summary").click();
  await expect(report.locator("pre")).toContainText('"execution_mode": "browser_demo"');
  await expect(report.locator("pre")).toContainText('"status": "passed"');
});
