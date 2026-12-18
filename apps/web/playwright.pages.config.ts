import { defineConfig, devices } from "@playwright/test";

const baseURL = process.env.PAGES_BASE_URL;
if (!baseURL) {
  throw new Error("PAGES_BASE_URL must point to the published GitHub Pages site.");
}

const publishedUrl = new URL(baseURL);
if (publishedUrl.protocol !== "https:" || publishedUrl.hostname !== "sebastiangolian.github.io") {
  throw new Error("PAGES_BASE_URL must use the official HTTPS GitHub Pages origin.");
}

export default defineConfig({
  testDir: "./e2e",
  testMatch: "published-pages.spec.ts",
  fullyParallel: false,
  forbidOnly: true,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? "github" : "list",
  timeout: 60_000,
  expect: { timeout: 10_000 },
  use: {
    baseURL,
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    ...devices["Desktop Chrome"],
  },
  projects: [
    {
      name: "published-chromium",
      use: { ...devices["Desktop Chrome"] },
    },
    {
      name: "published-mobile",
      use: { ...devices["Pixel 7"] },
    },
  ],
});
