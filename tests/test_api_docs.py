"""The API reference and the docstrings behind it (D-066, S-125).

Docstring format (parsed by tools/make_api_reference.py):

    Summary sentence ending with a full stop.
    Prose.
    Arguments:   x, y: text
    Attributes:  x: text         (a class's data, in the same form as Arguments:)
    Returns:     text
    Raises:      ValueError: text
    Example:     code
    Blocks:      plain: / also: / kinds:   (words for editors and blocks; read into completions.json, never shown in the reference)
    See also: a, b
"""
import ast
import importlib.util
import inspect
import re
import subprocess
import sys
from pathlib import Path

import pytest

import funground as f
from funground import api

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "make_api_reference.py"

_spec = importlib.util.spec_from_file_location("make_api_reference", TOOL)
tool = importlib.util.module_from_spec(_spec)
sys.modules["make_api_reference"] = tool
_spec.loader.exec_module(tool)

API_FOLDER = ROOT / "docs" / "reference" / "api"       # one page for each section and each class (D-177)


def api_pages() -> dict[str, str]:
    """Every page of the reference: file name -> text."""
    return {p.name: p.read_text(encoding="utf-8") for p in sorted(API_FOLDER.glob("*.md"))}


def api_text() -> str:
    """The text of every page, one after the other."""
    return "\n".join(api_pages().values())


LIVE = set(api.LIVE_NAMES)
FUNCTIONS = [n for n in f._PUBLIC_NAMES if n not in LIVE and callable(getattr(f, n)) and not inspect.isclass(getattr(f, n))]
CLASS_ENTRIES = tool.class_names()


def _example_blocks(doc):
    body = tool.parse_doc(doc)["Example"]
    return body


@pytest.mark.parametrize("name", FUNCTIONS)
def test_summary_line_ends_with_a_full_stop(name):
    doc = getattr(f, name).__doc__
    assert doc, f"f.{name} has no docstring"
    first = inspect.cleandoc(doc).splitlines()[0]
    assert first.endswith("."), f"f.{name}: the first line must end with a full stop, not {first!r}"


@pytest.mark.parametrize("name", FUNCTIONS)
def test_every_parameter_is_under_arguments(name):
    obj = getattr(f, name)
    params = tool.parameters_needing_docs(inspect.signature(obj))     # not the *more after color (S-426)
    documented = tool.documented_params(obj.__doc__)
    missing = [p for p in params if p not in documented]
    assert not missing, f"f.{name}: parameters not under 'Arguments:': {missing}"


@pytest.mark.parametrize("name", FUNCTIONS)
def test_examples_parse(name):
    example = _example_blocks(getattr(f, name).__doc__)
    if example:
        ast.parse(example)


def test_live_docs_keys_equal_live_names():
    assert hasattr(api, "LIVE_DOCS"), "funground.api.LIVE_DOCS does not exist yet"
    assert set(api.LIVE_DOCS) == LIVE


@pytest.mark.parametrize("name", sorted(LIVE))
def test_live_docs_have_a_summary_and_parsing_examples(name):
    doc = getattr(api, "LIVE_DOCS", {}).get(name)
    assert doc, f"LIVE_DOCS has no entry for {name}"
    assert inspect.cleandoc(doc).splitlines()[0].endswith(".")
    example = _example_blocks(doc)
    if example:
        ast.parse(example)


def test_class_list_exists():
    assert tool.CLASS_LIST.exists(), "docs/reference/api_classes.txt does not exist yet"
    assert CLASS_ENTRIES


def _class_members():
    for entry in CLASS_ENTRIES:
        cls = tool.resolve_class(entry)
        for mname, member in tool.public_members(cls):
            yield pytest.param(cls, mname, member, id=f"{cls.__name__}.{mname}")


@pytest.mark.parametrize("entry", CLASS_ENTRIES)
def test_class_has_a_docstring_with_a_summary(entry):
    cls = tool.resolve_class(entry)
    assert cls.__doc__, f"{entry} has no docstring"
    assert inspect.cleandoc(cls.__doc__).splitlines()[0].endswith(".")


@pytest.mark.parametrize("cls, mname, member", list(_class_members()))
def test_public_class_members_have_docstrings(cls, mname, member):
    func = member.fget if isinstance(member, property) else member
    doc = func.__doc__
    assert doc, f"{cls.__name__}.{mname} has no docstring"
    assert inspect.cleandoc(doc).splitlines()[0].endswith("."), f"{cls.__name__}.{mname}: summary needs a full stop"
    if not isinstance(member, property):
        params = [p for p in tool.parameters_needing_docs(inspect.signature(func)) if p not in ("self", "cls")]
        documented = tool.documented_params(doc)
        missing = [p for p in params if p not in documented]
        assert not missing, f"{cls.__name__}.{mname}: parameters not under 'Arguments:': {missing}"
    example = _example_blocks(doc)
    if example:
        ast.parse(example)


def test_every_public_name_is_in_a_group():
    tool.check_groups()           # raises SystemExit naming any name that is missing, duplicated or unknown


def test_the_generated_page_is_current():
    result = subprocess.run([sys.executable, str(TOOL), "--check"], capture_output=True, text=True,
                            cwd=ROOT, env={**__import__("os").environ, "FUNGROUND_HEADLESS": "1"})
    assert result.returncode == 0, result.stdout + result.stderr


def test_the_page_has_an_anchor_for_every_name():
    anchors = set(re.findall(r'<a id="([^"]+)"></a>', api_text()))
    for name in f._PUBLIC_NAMES:
        if name in LIVE:
            assert f"live-{name}" in anchors
        elif name in ("COLORS", "CONSTANTS"):
            assert f"const-{name}" in anchors
        elif inspect.isclass(getattr(f, name)):
            assert f"cls-{name}" in anchors
        else:
            assert f"fn-{name}" in anchors


def test_links_in_the_documentation_front_door_and_api_pages_resolve():
    for page in (ROOT / "docs" / "README.md", ROOT / "docs" / "reference" / "API.md", *sorted(API_FOLDER.glob("*.md"))):
        text = page.read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^)\s]+)\)", text):
            if target.startswith(("http:", "https:", "mailto:")):
                continue
            if target.startswith("#"):
                continue                      # in-page anchors: test_anchor_links_resolve_in_the_api_pages
            path = target.split("#")[0]
            assert (page.parent / path).exists(), f"{page.name}: broken link {target}"


def test_anchor_links_resolve_in_the_api_pages():
    """A link to an anchor goes to the page that holds it (shapes.md#fn-circle), or stays in the page (#fn-circle)."""
    pages = api_pages()
    ids = {name: set(re.findall(r'<a id="([^"]+)"></a>', text)) for name, text in pages.items()}
    for name, text in pages.items():
        for file, anchor in re.findall(r"\]\(([^)\s#]*)#([^)\s]+)\)", text):
            if file.startswith(("http:", "https:", "../")):
                continue
            assert anchor in ids[file or name], f"{name}: link to missing anchor {file}#{anchor}"


def test_the_index_lists_every_anchor_and_every_page():
    """API.md is the index: one line for each anchor, starting with the anchor, so an old link API.md#fn-circle lands."""
    index = (ROOT / "docs" / "reference" / "API.md").read_text(encoding="utf-8")
    pages = api_pages()
    for name, text in pages.items():
        assert f"(api/{name})" in index, name
        for anchor in re.findall(r'<a id="([^"]+)"></a>', text):
            assert f'- <a id="{anchor}"></a>[' in index and f"](api/{name}#{anchor})" in index, anchor
    assert "<script" not in index
    assert "- <a id=\"fn-circle\"></a>[`f.circle`](api/shapes.md#fn-circle)" in index


def test_the_pages_have_one_title_each_and_no_page_is_long():
    for name, text in api_pages().items():
        prose = re.sub(r"```.*?```", "", text, flags=re.S)                       # a comment in an example is no heading
        assert len(re.findall(r"^# ", prose, re.M)) == 1, name
        assert len(text.encode("utf-8")) < 40_000, f"{name} is long on a phone: split it"


def test_a_page_that_is_no_longer_generated_is_found_and_only_md_files_of_the_folder():
    pages = {API_FOLDER / "shapes.md": "x"}
    left = tool.left_over(pages)
    assert API_FOLDER / "colour.md" in left and API_FOLDER / "shapes.md" not in left
    assert all(p.parent == API_FOLDER and p.suffix == ".md" for p in left)


def test_every_option_word_is_explained():
    """D-092: each table of option words gives every word a sentence, and the parallel tables name the same words
    as the code that checks them, so a word cannot be accepted without being explained in the reference."""
    from funground import marks, pathops, typography
    from funground.sketch import Sketch

    reference = tool
    for name, entries in reference.WORD_MEANINGS.items():
        for argument, meanings in entries:
            assert meanings, (name, argument)
            for word, meaning in meanings.items():
                assert meaning.strip().endswith("."), f"{name}({argument}={word!r}) needs a sentence"
    assert list(typography.STYLE_MEANINGS) == list(typography.STYLE_FILES)
    assert list(marks.ANCHOR_MEANINGS) == list(marks.ANCHORS)
    assert set(pathops._CAPS) == set(Sketch.STROKE_CAPS) and set(pathops._JOINS) == set(Sketch.STROKE_JOINS)


def test_every_option_alias_is_shown_as_its_constants_group():
    from typing import Literal

    from funground import _options

    aliases = {name for name, value in vars(_options).items() if getattr(value, "__origin__", None) is Literal}
    assert aliases == set(tool.ALIAS_GROUP)
    for alias, group in tool.ALIAS_GROUP.items():
        assert set(getattr(_options, alias).__args__) <= set(getattr(f.CONSTANTS, group)) | {"Square"}, alias


def _documented_things():
    """(label, docstring, parameters) for every function of f and of the libraries, every live value and every class member."""
    for name in f._PUBLIC_NAMES:
        obj = getattr(f, name)
        if name in LIVE:
            yield f"f.{name}", api.LIVE_DOCS[name], None
        elif callable(obj):
            yield f"f.{name}", obj.__doc__, tool.parameter_names(obj)
    for lib, info in tool.LIBRARIES.items():
        for name in info["names"]:
            obj = getattr(info["module"], name)
            yield f"{lib}.{name}", obj.__doc__, tool.parameter_names(obj)
    for _, cls in tool.all_classes():
        for name, member in tool.public_members(cls):
            function = member.fget if isinstance(member, property) else member
            yield f"{cls.__name__}.{name}", function.__doc__, tool.parameter_names(function, True)


def test_every_blocks_section_is_read_and_comes_before_see_also():
    """The Blocks: section is words for editors (S-300). A typo in a key, a kind or a parameter name raises; and the section
    sits before See also:, because the reader stops at that line."""
    found = 0
    for label, doc, parameters in _documented_things():
        tool.parse_blocks(tool.parse_doc(doc)["Blocks"], label, parameters)
        lines = [ln.strip() for ln in inspect.cleandoc(doc or "").splitlines()]
        if "Blocks:" in lines:
            found += 1
            see = next((i for i, ln in enumerate(lines) if ln.startswith("See also:")), len(lines))
            assert lines.index("Blocks:") < see, f"{label}: put Blocks: before See also:"
    assert found > 90


def test_the_blocks_section_is_not_in_the_reference_or_the_llms_files():
    for name, text in (*api_pages().items(), *((p.name, p.read_text(encoding="utf-8"))
                                               for p in (ROOT / "llms.txt", ROOT / "llms-full.txt"))):
        assert "Blocks:" not in text and "kinds: " not in text, name
        assert "transparent, see-through, fade" not in text, name


def test_a_blocks_section_with_a_typo_is_an_error():
    with pytest.raises(ValueError, match="x=colour"):
        tool.parse_blocks("also: a\nkinds: x=colour", "f.demo", ["x"])
    with pytest.raises(ValueError, match="'alos'"):
        tool.parse_blocks("alos: a", "f.demo")
    with pytest.raises(ValueError, match="'y'"):
        tool.parse_blocks("kinds: y=angle", "f.demo", ["x"])
    with pytest.raises(ValueError, match="lower case"):
        tool.parse_blocks("also: Turn", "f.demo")
