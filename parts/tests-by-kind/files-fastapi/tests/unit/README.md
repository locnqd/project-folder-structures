# Unit tests

- **Here:** tests of one piece of code alone, without a network or a database. They are fast. Run only them with `uv run python -m pytest tests/unit/`.
- **Not here:** tests of several pieces together. They go in `tests/integration/`.
- **Name:** the piece, such as `test_price.py`. Give each test file its own name, also in another folder, such as `test_price.py` and `test_price_api.py`: pytest stops at two with the same name.
- **If you have a folder `features/`:** a test of one feature lies in that feature, whatever it touches. `tests/` is for tests across features.
