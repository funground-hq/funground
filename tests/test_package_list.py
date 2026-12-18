"""Every package in the source tree is in the wheel's package list.

pyproject.toml lists the packages by hand ([tool.setuptools] packages). A package left out of that list still imports
from a checkout, so every test passes, but the built wheel ships without it: that is how `funground._simulation`
(now `funground.core_contracts`, ADR-P2) was missing until funground #40. This checks the list without building a wheel.
"""
from __future__ import annotations

import tomllib

from conftest import ROOT


def _listed() -> set[str]:
    with open(ROOT / "pyproject.toml", "rb") as f:
        return set(tomllib.load(f)["tool"]["setuptools"]["packages"])


def _in_source() -> set[str]:
    found = set()
    for init in (ROOT / "funground").rglob("__init__.py"):
        found.add(".".join(init.parent.relative_to(ROOT).parts))
    return found


def test_every_source_package_is_in_the_wheel_list():
    missing = sorted(_in_source() - _listed())
    assert not missing, f"add to [tool.setuptools] packages in pyproject.toml: {missing}"


def test_the_clock_package_is_listed():
    assert "funground.core_contracts" in _listed()


def test_the_core_contracts_modules_ship_in_the_listed_package():
    """The clock (ADR-013) and the honest model (ADR-014) are modules of funground.core_contracts, so the listed
    package carries them: nothing more to list, as long as no one moves them into a package of their own."""
    package = ROOT / "funground" / "core_contracts"
    assert "funground.core_contracts" in _listed()
    for module in ("clock.py", "honest.py"):
        assert (package / module).is_file(), module
