// `npx orval` writes src/api.ts: a function and types for each path of the API. Never change that file by hand.
import { execFileSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'orval'

// Ask the code in ../api for its description (OpenAPI). The API does not have to run.
const printed = execFileSync(
  'uv',
  ['run', 'python', '-c', 'import json, main; print(json.dumps(main.app.openapi()))'],
  { cwd: fileURLToPath(new URL('../api', import.meta.url)), encoding: 'utf-8' },
)
// The description is the last line. Your own code may print something before it.
const description = JSON.parse(printed.trim().split('\n').at(-1) ?? '')

export default defineConfig({
  api: {
    input: { target: description },
    // The web page asks /api/health, and the API gets /health. While you develop, vite.config.ts does that.
    // Online, your host has to do the same: send all that begins with /api/ to the API, without the /api.
    output: { target: 'src/api.ts', client: 'fetch', baseUrl: '/api' },
  },
})
