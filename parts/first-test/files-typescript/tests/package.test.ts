import { expect, test } from "vitest";
import * as thisPackage from "../src/index";

// First test: the package can be imported.
test("the package can be imported", () => {
  expect(thisPackage).toBeDefined();
});
