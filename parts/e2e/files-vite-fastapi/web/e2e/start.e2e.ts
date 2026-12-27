import { expect, test } from '@playwright/test'

test('the web page opens without an error', async ({ page }) => {
  const errors: Error[] = []
  page.on('pageerror', (error) => errors.push(error))
  const answer = await page.goto('/')
  expect(answer?.status()).toBe(200)
  await expect(page.locator('body')).toHaveText(/\S/)
  expect(errors).toEqual([])
})

test('the API answers', async ({ request }) => {
  const answer = await request.get('http://127.0.0.1:8000/openapi.json')
  expect(answer.ok()).toBe(true)
})
