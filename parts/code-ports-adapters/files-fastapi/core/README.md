# Core

- **Here:** the rules of your app, such as how a price is calculated.
- **Not here:** code that knows FastAPI, a database or another service. It goes in `adapters/`, and nothing here imports from there.
- **Import:** `from core import prices`, without a dot before `core`.
