import { defineConfig } from "vitest/config";

export default defineConfig({
  // Understand imports that begin with @/, as tsconfig.json names them.
  resolve: { tsconfigPaths: true },
});
