"""Quick Reference v0.6 (story S-030): the document is produced by the code it documents.

Acceptance line of the story: every name in ``funground._PUBLIC_NAMES`` appears in the
reference with a runnable example. The runnable examples are the sketches in
examples/reference/, embedded verbatim in the markdown; the pictures are made
from them by tools/make_reference_images.py.
"""
from __future__ import annotations

import ast
import importlib.util
import inspect
import re
import struct
from pathlib import Path

import pytest

import funground

from conftest import ROOT

REFERENCE = ROOT / "docs" / "reference" / "Quick_Reference.md"
IMAGES = ROOT / "docs" / "reference" / "images"
SKETCHES = sorted((ROOT / "examples" / "reference").glob("*.py"))
TOOL = ROOT / "tools" / "make_reference_images.py"


def _tool():
    spec = importlib.util.spec_from_file_location("make_reference_images", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _png_size(data: bytes) -> tuple[int, int]:
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    return struct.unpack(">II", data[16:24])


@pytest.fixture(scope="module")
def reference_text() -> str:
    return REFERENCE.read_text(encoding="utf-8")


def test_reference_sketches_are_present():
    assert len(SKETCHES) >= 11


def test_every_public_name_is_documented(reference_text):
    missing = [name for name in funground._PUBLIC_NAMES if f"f.{name}" not in reference_text]
    assert not missing, f"names in funground._PUBLIC_NAMES absent from the Quick Reference: {missing}"
    # The reference must state the version it documents (follows S-070 / releases).
    assert funground.__version__ in reference_text and "f.__version__" in reference_text


def test_every_version_string_is_the_current_one(reference_text):
    """A release changes the version in one place; a version written elsewhere goes stale (S-352: rc1 shipped a
    sentence saying ``"0.1.0"``). Only the history table at the end may name older versions."""
    current = reference_text.split("## What changed since", 1)[0]
    versions = set(re.findall(r"\b\d+\.\d+\.\d+(?:(?:a|b|rc)\d+|\.dev\d+)?\b", current))
    assert versions == {funground.__version__}, f"stale versions in the Quick Reference: {versions - {funground.__version__}}"


def _row_calls(reference_text):
    """Every ``f.name(...)`` call in the code cells of the reference's table rows, as (line, call)."""
    for number, line in enumerate(reference_text.splitlines(), 1):
        if not line.startswith("| `"):
            continue
        for code in re.findall(r"`([^`]+)`", line):
            try:
                tree = ast.parse(code)
            except SyntaxError:
                continue  # prose in back-quotes, or a fragment such as `f.size(...,`
            for node in ast.walk(tree):
                if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                        and isinstance(node.func.value, ast.Name) and node.func.value.id == "f"):
                    yield number, node


def test_every_call_in_a_row_matches_its_function(reference_text):
    """The Quick Reference is written by hand (spike 32 Q4), so its rows can drift from the API: a name renamed or
    removed, a keyword that no longer exists, too many arguments (S-352)."""
    problems, checked = [], 0
    for number, call in _row_calls(reference_text):
        name = call.func.attr
        target = getattr(funground, name, None)
        if target is None:
            problems.append(f"line {number}: f.{name} does not exist")
            continue
        try:
            signature = inspect.signature(target)
        except (TypeError, ValueError):
            continue
        keywords = {k.arg: None for k in call.keywords if k.arg is not None}
        try:
            signature.bind_partial(*[None] * len(call.args), **keywords)
        except TypeError as error:
            problems.append(f"line {number}: f.{name}(...): {error}")
        checked += 1
    assert checked > 200, f"only {checked} calls checked: has the table format changed?"
    assert not problems, "\n".join(problems)


@pytest.mark.parametrize("sketch", SKETCHES, ids=lambda s: s.name)
def test_every_reference_sketch_is_embedded_verbatim(sketch: Path, reference_text):
    source = sketch.read_text(encoding="utf-8").strip()
    assert source in reference_text, f"{sketch.name} is not embedded verbatim in the reference"
    assert f"images/{sketch.stem}.png" in reference_text


def test_every_referenced_image_exists(reference_text):
    refs = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", reference_text)
    assert refs, "the reference has no pictures"
    for ref in refs:
        path = REFERENCE.parent / ref
        assert path.exists(), f"missing image {ref}"
        assert _png_size(path.read_bytes()) == (640, 400), ref


@pytest.mark.parametrize("sketch", SKETCHES, ids=lambda s: s.name)
def test_reference_sketch_renders_headless_through_the_tool(sketch: Path, tmp_path: Path):
    out = _tool().render(sketch, tmp_path / f"{sketch.stem}.png", frames=3)
    assert _png_size(out.read_bytes()) == (640, 400)
