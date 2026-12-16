import { defineConfig, loadEnv } from "vite";

function normalizeBasePath(value: string | undefined): string {
  const base = (value || "/").trim();
  if (!base.startsWith("/") || base.startsWith("//")) {
    throw new Error("VITE_BASE_PATH must be an absolute path beginning with one slash.");
  }
  return base.endsWith("/") ? base : `${base}/`;
}

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "VITE_");
  return {
    base: normalizeBasePath(env.VITE_BASE_PATH),
    esbuild: { jsx: "automatic" },
  };
});
