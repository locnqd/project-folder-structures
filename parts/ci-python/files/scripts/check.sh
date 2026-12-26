#!/bin/sh
# The same checks on your computer and on GitHub.
set -eu
uv sync --locked
uv run pytest
