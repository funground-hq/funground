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


# ---- the steps Play shows beside the editor (S-402)
#
# Each "Change it" item carries a hidden comment, `<!-- step KIND key="value" ... -->`, that the website reads into Play's
# lesson panel. KIND is one of: change (the line with `anchor`, its `nth` match, no longer has `old`), edit (any change, then
# Run), error (the Run stops with `error`), look (nothing to check). The text of the step is the item itself.

STEP = re.compile(r"<!-- step (\w+)((?: \w+=(?:\"[^\"]*\"|'[^']*'))*) -->")
PAIR = re.compile(r"(\w+)=(?:\"([^\"]*)\"|'([^']*)')")
KINDS = {"change": {"anchor", "old", "praise"}, "edit": {"praise"}, "error": {"error", "praise"}, "look": set(), "run": set()}
OPTIONAL = {"nth"}
CODE_PAGES = sorted((LESSONS / "code").glob("[0-9][0-9]_*.md"))


def steps_of(page):
    text = page.read_text(encoding="utf-8")
    section = text.split("## Change it", 1)[1].split("\n## ", 1)[0]
    items = re.findall(r"^\d+\. ", section, re.M)
    found = [(kind, {k: a or b for k, a, b in PAIR.findall(pairs)}) for kind, pairs in STEP.findall(section)]
    return items, found


def sketch_of(page):
    """The lesson sketch its "Open it" line links, or None for Play's starter sketch."""
    match = re.search(r"\*\*Open it:\*\*.*?\]\(([^)]+\.py)\)", page.read_text(encoding="utf-8"))
    return (page.parent / match.group(1)).resolve() if match else None


def still_has(code, text):
    """As Play's guide checks it: the text as a whole, so 80 is not found in 800."""
    joins = lambda c: bool(re.match(r"[\w.]", c))
    at = code.find(text)
    while at != -1:
        before = code[at - 1] if at else ""
        after = code[at + len(text)] if at + len(text) < len(code) else ""
        if not (before and joins(before)) and not (after and joins(after)):
            return True
        at = code.find(text, at + 1)
    return False


@pytest.mark.parametrize("page", CODE_PAGES, ids=lambda p: p.stem)
def test_every_change_item_has_one_step(page):
    items, found = steps_of(page)
    assert len(found) == len(items), f"{len(items)} items, {len(found)} step comments"
    for kind, values in found:
        assert kind in KINDS, kind
        assert KINDS[kind] <= set(values) <= KINDS[kind] | OPTIONAL | {"praise"}, (kind, values)


@pytest.mark.parametrize("page", CODE_PAGES, ids=lambda p: p.stem)
def test_change_steps_point_at_a_line_of_the_sketch_that_has_the_old_text(page):
    sketch = sketch_of(page)
    if sketch is None:
        pytest.skip("Play's starter sketch lives in the website's repository")
    lines = [line.split("#", 1)[0] if not line.lstrip().startswith("#") else "" for line in
             sketch.read_text(encoding="utf-8").splitlines()]
    for kind, values in steps_of(page)[1]:
        if kind != "change":
            continue
        matches = [line for line in lines if values["anchor"] in line]
        nth = int(values.get("nth", 1))
        assert len(matches) >= nth, f"no line number {nth} with {values['anchor']!r} in {sketch.name}"
        assert still_has(matches[nth - 1], values["old"]), f"{values['old']!r} is not on {matches[nth - 1]!r}"


@pytest.mark.parametrize("page", CODE_PAGES, ids=lambda p: p.stem)
def test_a_run_it_section_has_one_run_step_before_change_it(page):
    # A lesson starts by running the sketch as it is (maintainer, 2 Dec 2026): "## Run it", with one hidden run step,
    # comes before "## Change it". Lessons written before that have no "Run it" section yet.
    text = page.read_text(encoding="utf-8")
    if "\n## Run it\n" not in text:
        pytest.skip("written before the Run it section")
    run_it = text.split("\n## Run it\n", 1)[1].split("\n## ", 1)[0]
    assert [kind for kind, _ in STEP.findall(run_it)] == ["run"]
    assert text.index("\n## Run it\n") < text.index("\n## Change it\n")

