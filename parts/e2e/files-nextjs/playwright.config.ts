import { defineConfig } from "@playwright/test";

const url = "http://localhost:3000";

export default defineConfig({
  testDir: "e2e",
  testMatch: "*.e2e.ts", // not .test or .spec, so that Vitest leaves these files alone
  outputDir: "node_modules/.playwright", // a folder that Git ignores
  reporter: "list",
  use: { baseURL: url },
  // On your computer, an app that runs already is used as it is.
  webServer: { command: "npm run dev", url, reuseExistingServer: !process.env.CI },
});
