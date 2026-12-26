"""Runs every .py file directly in examples/, not in folders below it, so that none of them goes stale."""

import subprocess
import sys
from pathlib import Path

import pytest

EXAMPLES = sorted((Path(__file__).resolve().parents[1] / "examples").glob("*.py"))


@pytest.mark.parametrize("example", EXAMPLES, ids=lambda path: path.name)
def test_example_runs(example):
    subprocess.run([sys.executable, str(example)], check=True, timeout=60)
