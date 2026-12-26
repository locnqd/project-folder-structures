import { defineConfig } from '@playwright/test'

const url = 'http://localhost:5173'
// On your computer, a program that runs already is used as it is.
const reuseExistingServer = !process.env.CI

export default defineConfig({
  testDir: 'e2e',
  testMatch: '*.e2e.ts', // not .test or .spec, so that Vitest leaves these files alone
  outputDir: 'node_modules/.playwright', // a folder that Git ignores
  reporter: 'list',
  use: { baseURL: url },
  webServer: [
    { command: 'uv run fastapi dev', cwd: '../api', url: 'http://127.0.0.1:8000/openapi.json', reuseExistingServer },
    { command: 'npm run dev', url, reuseExistingServer },
  ],
})
