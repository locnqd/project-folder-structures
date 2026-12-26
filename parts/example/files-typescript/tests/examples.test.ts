/// <reference types="vite/client" />
import { expect, test } from "vitest";

// Runs every .ts file directly in examples/, not in folders below it, so that none of them goes stale. They run inside this test: do not call process.exit in them.
const examples = import.meta.glob("../examples/*.ts");

test.each(Object.entries(examples))("%s runs", async (_name, run) => {
  await expect(run()).resolves.toBeDefined();
});
