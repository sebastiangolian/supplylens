import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  // Write screenshots and failure diagnostics to the repository-root test-results/
  // directory that the CI browser job uploads.
  outputDir: "../../test-results",
  fullyParallel: true,
  forbidOnly: Boolean(process.env.CI),
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? "github" : "list",
  use: {
    baseURL: "http://127.0.0.1:4173/supplylens-preview/",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    ...devices["Desktop Chrome"],
  },
  projects: [
    {
      name: "chromium",
      use: { ...devices["Desktop Chrome"] },
    },
  ],
  webServer: {
    cwd: "../..",
    command:
      "npm run build:web && npm run preview --workspace @supplylens/web -- --host 127.0.0.1 --port 4173 --strictPort",
    url: "http://127.0.0.1:4173/supplylens-preview/",
    reuseExistingServer: !process.env.CI,
    timeout: 120_000,
    env: {
      VITE_BASE_PATH: "/supplylens-preview/",
    },
  },
});
