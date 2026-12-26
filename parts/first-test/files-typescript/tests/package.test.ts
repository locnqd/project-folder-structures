import { expect, test } from "vitest";
import * as thisPackage from "../src/index";

// First test: the package can be imported and offers something.
test("the package can be imported", () => {
  expect(Object.keys(thisPackage)).not.toHaveLength(0);
});
