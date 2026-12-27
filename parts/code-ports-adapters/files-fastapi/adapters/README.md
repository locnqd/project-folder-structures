# Adapters

- **Here:** all code that knows one technology: the addresses of the API, the database, another service. `main.py` chooses which adapter the app uses.
- **Not here:** rules of your app. They go in `core/`.
- **Name:** the technology, such as `postgres_rates.py`.
- **Import:** `from adapters import postgres_rates`, without a dot before `adapters`.
