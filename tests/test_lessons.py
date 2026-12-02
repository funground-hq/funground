"""The lessons (D-201): every lesson sketch runs, stays short, and every page's links resolve."""
from __future__ import annotations

import ast
import re

import pytest

from conftest import ROOT, run_sketch

LESSONS = ROOT / "docs" / "lessons"
PAGES = sorted(LESSONS.rglob("*.md"))
SKETCHES = sorted((ROOT / "examples" / "lessons").rglob("[0-9][0-9]_*.py"))
LEVEL_1_LINES = 15     # the house style's limit for a level-1 lesson sketch (Learner_Journey_Note § 7)


def code_lines(path):
    """Lines that hold code: not blank and not only a comment."""
    return [line for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")]


def test_there_are_lessons_to_test():
    assert PAGES and SKETCHES


@pytest.mark.parametrize("script", SKETCHES, ids=lambda p: f"{p.parent.name}/{p.stem}")
def test_lesson_sketch_runs(script, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (width, height), pixels = run_sketch(script, frames=3)
    assert len(pixels) == width * height * 3


@pytest.mark.parametrize("script", SKETCHES, ids=lambda p: f"{p.parent.name}/{p.stem}")
def test_lesson_sketch_is_short_and_has_no_docstring(script):
    # The lesson's page explains; the sketch carries a title comment at most (maintainer, 2 Dec 2026).
    assert ast.get_docstring(ast.parse(script.read_text(encoding="utf-8"))) is None
    assert len(code_lines(script)) <= LEVEL_1_LINES


@pytest.mark.parametrize("script", SKETCHES, ids=lambda p: f"{p.parent.name}/{p.stem}")
def test_every_lesson_sketch_has_a_page_that_opens_it(script):
    page = LESSONS / script.parent.name / script.with_suffix(".md").name
    assert page.exists(), f"no lesson page for {script.name}"
    assert script.name in page.read_text(encoding="utf-8")


def test_lesson_links_resolve():
    broken = []
    for page in PAGES:
        for target in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
            if "://" in target or target.startswith("#"):
                continue
            if not (page.parent / target.split("#", 1)[0]).resolve().exists():
                broken.append(f"{page.relative_to(ROOT)}: {target}")
    assert not broken, "\n".join(broken)


@pytest.mark.parametrize("page", sorted((LESSONS / "code").glob("[0-9][0-9]_*.md")), ids=lambda p: p.stem)
def test_lesson_says_what_it_is_about(page):
    # Each lesson names its strand, Play, Drawing or Python, and its minutes, under the title (maintainer, 2 Dec 2026).
    assert re.search(r"^\*(Play|Drawing|Python) · \d+ minutes\*$", page.read_text(encoding="utf-8"), re.M)
