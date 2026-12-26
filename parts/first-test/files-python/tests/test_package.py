"""First test: the package can be imported under the name in pyproject.toml."""

import importlib
import tomllib
from pathlib import Path


def test_package_can_be_imported():
    root = Path(__file__).resolve().parents[1]
    project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    name = project["project"]["name"].lower().replace("-", "_").replace(".", "_")
    assert importlib.import_module(name)
