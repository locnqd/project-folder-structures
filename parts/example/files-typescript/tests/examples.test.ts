/// <reference types="vite/client" />
import { expect, test } from "vitest";

// Runs every example, so that none of them goes stale.
const examples = import.meta.glob("../examples/*.ts");

test.each(Object.entries(examples))("%s runs", async (_name, run) => {
  await expect(run()).resolves.toBeDefined();
});
