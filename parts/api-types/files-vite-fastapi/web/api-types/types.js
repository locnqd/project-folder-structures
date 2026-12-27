// Writes api.d.ts: the types of the API. Never change that file by hand. With --check, it only compares.
// Use them like this, in a file in web/src/:
//   import type { components } from '../api-types/api'
//   const answer = await fetch('/api/health')
//   const health: components['schemas']['Health'] = await answer.json()
// The fields of an answer are known only if its path in the API names a type, as in api/routers/health.py.
import { execFileSync } from 'node:child_process'
import { existsSync, readFileSync, writeFileSync } from 'node:fs'
import openapi, { astToString } from 'openapi-typescript'

const file = new URL('api.d.ts', import.meta.url)
// Ask the code in api/ for its description (OpenAPI). The API does not have to run.
const ask = 'import json, main; print(json.dumps(main.app.openapi()))'
const printed = execFileSync('uv', ['run', 'python', '-c', ask], { cwd: new URL('../../api/', import.meta.url), encoding: 'utf-8' })
// The description is the last line. Your own code may print something before it.
const types = astToString(await openapi(JSON.parse(printed.trim().split('\n').at(-1))))

if (!process.argv.includes('--check')) {
  writeFileSync(file, types)
  console.log('Wrote web/api-types/api.d.ts')
} else if (existsSync(file) && readFileSync(file, 'utf-8').replaceAll('\r\n', '\n') === types) {
  console.log('web/api-types/api.d.ts fits the API')
} else {
  console.error('web/api-types/api.d.ts does not fit the API. In the top folder, run: npm --prefix web/api-types run write')
  process.exitCode = 1
}
