# Features

- **Here:** one folder for each thing that the API does, such as `billing/`, with its addresses, other code and tests. `main.py` adds the addresses with `app.include_router`.
- **Not here:** code for several features. It moves to `shared/` once a second feature needs it.
- **Tests:** a test of one feature lies in that feature, whatever it touches. `tests/` is for tests across features. With pytest installed, `uv run python -m pytest` runs all of them.
- **Name:** the feature, in small letters. Put an empty `__init__.py` in its folder: without it, two tests with the same file name stop pytest.
- **Import:** `from features.billing import routes`, without a dot before `features`.
