import { defineConfig, loadEnv } from "vite";
import { normalizeBasePath } from "./src/app-config";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "VITE_");

  return {
    base: normalizeBasePath(env.VITE_BASE_PATH),
    oxc: {
      jsx: {
        runtime: "automatic",
      },
    },
  };
});
