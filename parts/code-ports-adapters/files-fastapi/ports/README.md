# Ports

- **Here:** what the core needs from outside, described only: a class of the kind `Protocol` that names functions, such as "find the rate for this amount".
- **Not here:** the code that does it. It goes in `adapters/`.
- **Name:** what is needed, not who does it: `rates.py`, not `postgres.py`.
- **Import:** `from ports import rates`, without a dot before `ports`.
