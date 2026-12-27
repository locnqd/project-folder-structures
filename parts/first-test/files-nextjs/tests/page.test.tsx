import { renderToString } from "react-dom/server";
import { expect, test } from "vitest";
import Page from "../app/page";

// First test: the start page can be shown.
// Vitest cannot show an async page. If yours becomes one, test the functions and components that it uses.
test("the start page can be shown", () => {
  expect(renderToString(<Page />)).not.toBe("");
});
