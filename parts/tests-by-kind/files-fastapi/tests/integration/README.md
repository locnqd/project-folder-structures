# Integration tests

- **Here:** tests of several pieces together, or of your code with a database or another service.
- **Not here:** what a test of one piece alone can show. It goes in `tests/unit/`.
- **Name:** what works together, such as `test_checkout.py`. Give each test file its own name, also in another folder, such as `test_price.py` and `test_price_api.py`: pytest stops at two with the same name.
- **If you have a folder `features/`:** a test of one feature lies in that feature, whatever it touches. `tests/` is for tests across features.
