import { expect, test } from "@playwright/test";

test("the start page opens without an error", async ({ page }) => {
  const errors: Error[] = [];
  page.on("pageerror", (error) => errors.push(error));
  const answer = await page.goto("/");
  expect(answer?.status()).toBe(200);
  await expect(page.locator("body")).toHaveText(/\S/);
  expect(errors).toEqual([]);
});
