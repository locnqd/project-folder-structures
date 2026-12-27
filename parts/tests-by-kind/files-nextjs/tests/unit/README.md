# Unit tests

- **Here:** tests of one piece of code alone, without a network or a database. They are fast. Run only them with `npx vitest run tests/unit/`.
- **Not here:** tests of several pieces together. They go in `tests/integration/`.
- **Name:** the piece, such as `prices.test.tsx`.
- **If you have a folder `features/`:** a test of one feature lies in that feature, whatever it touches. `tests/` is for tests across features.
