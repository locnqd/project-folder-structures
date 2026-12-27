# Ports

- **Here:** what the core needs from outside, such as "find the rate for this amount". A Python class of the type `typing.Protocol` lists these functions, without the code that does them.
- **Not here:** the code that does them. It goes in `adapters/`.
- **Name:** what is needed, not who does it: `rates.py`, not `postgres.py`.
- **Import:** `from ports import rates`, without a dot before `ports`.
