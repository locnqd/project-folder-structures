"""First test: each package in src/ can be imported."""

import importlib
from pathlib import Path

import pytest

PACKAGES = sorted(path.parent.name for path in (Path(__file__).resolve().parents[1] / "src").glob("*/__init__.py"))


@pytest.mark.parametrize("name", PACKAGES)
def test_package_can_be_imported(name):
    assert importlib.import_module(name)


def test_there_is_a_package():
    assert PACKAGES, "found no src/PACKAGE_NAME/__init__.py"
