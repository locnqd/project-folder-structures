import { renderToString } from 'react-dom/server'
import { expect, test } from 'vitest'
import App from './App'

// First test: the page can be shown.
test('the page can be shown', () => {
  expect(renderToString(<App />)).not.toBe('')
})
