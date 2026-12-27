# Unit tests

- **Here:** tests of one piece of code alone, without a network or a database. They are fast. Run only them with `uv run pytest tests/unit`.
- **Not here:** tests of several pieces together. They go in `tests/integration/`. If you have a folder `features/`, a test of one feature goes there.
- **Name:** the piece, such as `test_prices.py`.
