"""Generate docs/reference/API.md (the index) and the pages of docs/reference/api from the docstrings and the data tables in funground (D-066, D-177).

Run:    .venv/Scripts/python tools/make_api_reference.py
Check:  .venv/Scripts/python tools/make_api_reference.py --check     (exit 1 if a page is out of date)

It also writes the pages for AI assistants (S-129, llmstxt.org): llms.txt (the rules in
docs/reference/llms_rules.md, then links) and llms-full.txt (the rules, then this whole reference as
plain Markdown), each at the repository root and inside the package.

The output is fully deterministic: fixed order, no dates.

Docstring format (parsed by parse_doc below; tests/test_api_docs.py holds the rules):
    Summary sentence.            blank line, prose
    Arguments:   x, y: text      (indented entries, continuation lines indented more)
    Attributes:  x: text         (a class's data, in the same form as Arguments: the parts of a Gradient, a Raga, a Body)
    Returns:     text
    Raises:      ValueError: text
    Example:     code
    Blocks:      plain: / also: / kinds:   (words for editors and blocks, read into completions.json only, never shown in
                 the reference or the llms files: a plain sentence, search words, and the kind of each parameter)
    See also: a, b
"""
from __future__ import annotations

import functools
import importlib
import ast
import inspect
import json
import re
import sys
import textwrap
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import since  # noqa: E402  (which release a name arrives in, S-229)
import funground as f  # noqa: E402
from funground import _colornames, api as _api, pages  # noqa: E402
from funground import analysis, marks, typography  # noqa: E402
from funground import camera as _camera, sangeet as _sangeet, sound as _sound  # noqa: E402  (the libraries, S-246, S-247)
from funground.sound import _synth as synth  # noqa: E402
# The models library (S-232, ADR-007, D-125) is a separate install, funground-ml, and the project .venv does not have it (and must
# not). So the repository's own ml/ folder goes first on the path: funground_ml is then found without an install. Importing it
# loads no numpy, Pillow or onnxruntime (they are lazy), so the generator needs none of them.
# The folder is taken off the path again at once, so a test that imports this tool does not make funground-ml look installed
# to the rest of its process.
_ML_FOLDER = str(ROOT / "ml")
sys.path.insert(0, _ML_FOLDER)
try:
    import funground_ml as _ml  # noqa: E402
finally:
    sys.path.remove(_ML_FOLDER)
from funground._namespaces import NAMESPACE_NAMES  # noqa: E402
_color = sys.modules["funground.color"]  # f.color (the function) hides the module as an attribute
from funground.export import FORMATS, TEXT_MODES  # noqa: E402
from funground.export.motion import MOTION_FORMATS  # noqa: E402
from funground.imaging import FILTER_KINDS  # noqa: E402
from funground.platform.base import CURSOR_KINDS, KEY_NAMES, MOUSE_BUTTONS  # noqa: E402
from funground.sketch import CALLBACK_NAMES, Sketch  # noqa: E402

OUT = ROOT / "docs" / "reference" / "API.md"
API_FOLDER = ROOT / "docs" / "reference" / "api"                # one page for each section and each class (D-177)
COMPLETIONS = ROOT / "funground" / "completions.json"
COLORS_CLASS = ROOT / "funground" / "_color_names_class.py"
CLASS_LIST = ROOT / "docs" / "reference" / "api_classes.txt"
RULES = ROOT / "docs" / "reference" / "llms_rules.md"
REPO_URL = "https://github.com/funground-hq/funground/blob/main/"
LLMS_SUMMARY = ("funground is a Python library for drawing, animation, typography, print and sound, made for "
                "learning. `import funground as f`.")
# llms.txt's links: (title, path in the repository, when to read it).
LLMS_LINKS = [
    ("API reference", "docs/reference/API.md", "every public name, with its arguments and an example"),
    ("Quick Reference", "docs/reference/Quick_Reference.md", "every function by topic, with pictures"),
    ("funground compared with p5 and DrawBot", "docs/reference/Compared_with_p5_and_DrawBot.md",
     "what each p5 or DrawBot name is called here"),
    ("User Guide", "docs/guide/README.md", "chapters from a first sketch to print, sound and projects"),
    ("When something goes wrong", "docs/guide/errors.md", "what each error message means"),
    ("Examples Gallery", "docs/gallery/README.md", "a small, tested sketch for every feature"),
]

SECTIONS = ("Arguments", "Attributes", "Returns", "Raises", "Example", "Blocks")

# Every name in funground._PUBLIC_NAMES must be in exactly one group (live values are documented in their own section).
GROUPS: dict[str, list[str]] = {
    "Sketch and loop": ["size", "resize_canvas", "full_screen", "run", "loop", "no_loop", "redraw", "is_looping",
                        "exit", "stop", "frame_rate", "show", "smooth", "no_smooth"],
    "Shapes": ["point", "line", "rect", "square", "ellipse", "circle", "triangle", "quad", "polygon", "arc",
               "rect_mode", "ellipse_mode"],
    "Curves and custom shapes": ["bezier", "bezier_point", "bezier_tangent", "curve", "curve_point", "curve_tangent",
                                 "curve_tightness", "begin_shape", "end_shape", "vertex", "bezier_vertex",
                                 "quadratic_vertex", "curve_vertex", "begin_contour", "end_contour"],
    "Colour": ["background", "clear", "color", "color_mode", "hsb", "hsl", "cmyk", "lerp_color", "linear_gradient",
               "radial_gradient"],
    "Fill and stroke": ["fill", "no_fill", "stroke", "no_stroke", "stroke_width", "stroke_cap", "stroke_join",
                        "miter_limit", "stroke_dash", "no_dash", "shadow", "no_shadow", "opacity", "blend_mode",
                        "erase", "no_erase", "tint", "no_tint"],
    "Text and fonts": ["text", "text_align", "text_ascent", "text_descent", "text_leading", "text_box", "text_path",
                       "text_to_points", "current_font", "text_size", "text_style", "text_tracking", "text_fallback",
                       "system_font", "text_features", "font_variations", "text_width", "fit_text_size", "text_on_path", "text_font",
                       "load_font"],
    "Transforms and the state stack": ["translate", "rotate", "scale", "shear_x", "shear_y", "apply_matrix",
                                       "reset_matrix", "push", "pop", "saved_state"],
    "Paths and clipping": ["path", "draw_path", "clip", "no_clip"],
    "Marks": ["mark"],
    "Play": ["variations", "keep"],
    "Pictures and layers": ["create_graphics", "layer", "hide_layer", "show_layer"],
    "Images and SVG": ["image", "image_mode", "load_image", "load_svg", "svg_paths"],
    "Pixels and filters": ["get", "set", "set_pixel", "load_pixels", "update_pixels", "filter", "apply_filter"],
    "Randomness and noise": ["random", "random_number", "random_choice", "random_gaussian", "random_seed", "noise", "noise_detail",
                             "noise_seed"],
    "Maths": ["constrain", "distance", "lerp", "map_range", "mag", "norm", "degrees", "radians"],
    "Time": ["year", "month", "day", "hour", "minute", "second", "millis"],
    "Interaction and controls": ["key_down", "cursor", "no_cursor", "create_button", "create_checkbox",
                                 "create_slider"],
    "Saving": ["save", "save_frames", "save_gif", "save_movie"],
    "Ground": ["area", "grid", "mm", "inch", "ground"],
    "Motion and pages": ["frame_duration", "new_page", "page_size", "page_count"],
    "Classes": ["Vector", "FormattedString"],
    "Names for colours and options": ["COLORS", "CONSTANTS"],
}

# The libraries a sketch imports (D-120, ADR-007, S-246, S-247): `from funground import sound`. Each has its own section of the
# reference, in this order, and no "Since" badge on a name (a library says its own history). `renamed` is None for a library that was never
# released on f (the camera). `names` is the
# order of the section and must be exactly the library's __all__ (check_groups). `renamed` lists the spellings that
# changed on the way (D-123): the name in 0.1 and the name in the library.
LIBRARIES: dict[str, dict] = {
    "sound": {
        "module": _sound,
        "title": "The sound library",
        "about": "Tones, notes, sound files, the microphone and drawings of sound.",
        "names": ["load", "create", "tone", "note", "pluck", "melody", "sequence", "mix", "drone",
                  "note_to_frequency", "frequency_to_note", "chord_notes", "microphone", "microphones",
                  "draw_wave", "draw_spectrum", "spectrogram", "draw_pitch_line"],
        "renamed": [("create_sound", "create"), ("load_sound", "load")],
        "history": "New in 0.2 as a library; in 0.1 these were on `f`.",
        "renamed_note": "Two names lost the word the library already says:",
    },
    "sangeet": {
        "module": _sangeet,
        "title": "The sangeet library",
        "about": "Ragas and talas of Hindustani music.",
        "names": ["ragas", "raga", "talas", "tala_info", "tala", "match_ragas"],
        "renamed": [],
        "history": "New in 0.2 as a library; in 0.1 these were on `f`.",
    },
    "camera": {
        "module": _camera,
        "title": "The camera library",
        "about": "The computer's camera, photos and short clips.",
        "names": ["open", "names", "load_clip"],
        "renamed": None,           # the camera was never released on f: nothing to say about old spellings
        "history": "New in 0.2.",
    },
    "ml": {
        "module": _ml,
        "title": "The models library",
        "about": "A body, a hand and the outline of a person in a camera or a picture, and the words and sounds in a microphone, the things you teach it from pictures, and 15 things in a drawing, found on your own computer (a separate install, funground-ml).",
        "names": ["pose", "hand", "person", "words", "sound", "teach", "guess", "doodle", "doodle_shape"],
        "renamed": None,           # new in 0.2
        "history": "New in 0.2.",
        "install": "The models library is a separate install: run `python -m pip install funground-ml`",
    },
}
# Which library each name belongs to, for the See also links.
LIBRARY_OF = {name: lib for lib, info in LIBRARIES.items() for name in info["names"]}

# Which parameters take the words of each f.CONSTANTS group (D-103): (function or method, parameter). tests/test_constants.py
# checks each pair against the code that validates the words, in both directions, so this list cannot drift.
GROUP_PARAMS: dict[str, list[tuple[str, str]]] = {
    "MODE": [("rect_mode", "mode"), ("ellipse_mode", "mode"), ("image_mode", "mode")],
    "ARC": [("arc", "mode")],
    "COLOR_MODE": [("color_mode", "mode")],
    "ALIGN": [("text_align", "horizontal"), ("text_align", "vertical")],
    "STYLE": [("text_style", "style"), ("FormattedString.append", "style")],
    "CAP": [("stroke_cap", "cap"), ("PathBuilder.expand_stroke", "cap")],
    "JOIN": [("stroke_join", "join"), ("PathBuilder.expand_stroke", "join")],
    "CURSOR": [("cursor", "kind")],
    "BLEND": [("blend_mode", "mode")],
    "FILTER": [("filter", "kind"), ("apply_filter", "kind")],
    "WAVE": [("sound.tone", "wave"), ("sound.note", "wave"), ("sound.melody", "wave")],
    "TUNING": [("sound.melody", "tuning")],
    "ANCHOR": [("Mark.place", "anchor")],
    "MARK_STYLE": [("Mark.place", "style")],
    "SAVE_TEXT": [("save", "text"), ("Picture.save", "text")],
    "PROVIDERS": [("load_font", "provider")],
    "KEY": [("key_down", "key"), ("key", "value")],
    "MOUSE": [("mouse_button", "value")],
    "PAGE": [("size", "width"), ("new_page", "width"), ("page_size", "name")],
}
# The sentences that already explain the words of a group (the S-179 tables), for completions.json and the reference.
GROUP_MEANINGS: dict[str, list[dict[str, str]]] = {
    "ALIGN": [Sketch.TEXT_ALIGNS, Sketch.TEXT_VALIGNS], "STYLE": [typography.STYLE_MEANINGS],
    "CAP": [Sketch.STROKE_CAPS], "JOIN": [Sketch.STROKE_JOINS], "CURSOR": [CURSOR_KINDS],
    "BLEND": [Sketch.BLEND_MODES], "FILTER": [FILTER_KINDS], "WAVE": [synth.WAVES],
    "ANCHOR": [marks.ANCHOR_MEANINGS], "KEY": [KEY_NAMES],
}


def group_used_by(group: str) -> list[str]:
    """The functions that take a group's words (a live value such as f.key is written without a call)."""
    names: list[str] = []
    for function, parameter in GROUP_PARAMS[group]:
        label = function if parameter != "value" else f"f.{function}"
        if label not in names:
            names.append(label)
    return names


def word_meaning(group: str, word: str) -> str | None:
    """The sentence that explains *word* in *group*, or None. text_align's "center" has two (across, up and down)."""
    found = [table[word] for table in GROUP_MEANINGS.get(group, []) if word in table]
    if len(found) == 2:
        return f"Across: {found[0]} Up and down: {found[1]}"
    return found[0] if found else None


def slug_of(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


# ---------------------------------------------------------------- docstring parsing
# Option words with their meanings, printed under the function that takes them (D-092). Each table lives in the
# code that checks the word, so a word cannot be accepted without being explained (tests/test_api_docs.py).
WORD_MEANINGS: dict[str, list[tuple[str, dict[str, str]]]] = {
    "f.blend_mode": [("mode", Sketch.BLEND_MODES)],
    "f.stroke_cap": [("cap", Sketch.STROKE_CAPS)],
    "f.stroke_join": [("join", Sketch.STROKE_JOINS)],
    "PathBuilder.expand_stroke": [("cap", Sketch.STROKE_CAPS), ("join", Sketch.STROKE_JOINS)],
    "f.text_align": [("horizontal", Sketch.TEXT_ALIGNS), ("vertical", Sketch.TEXT_VALIGNS)],
    "f.text_style": [("style", typography.STYLE_MEANINGS)],
    "FormattedString.append": [("style", typography.STYLE_MEANINGS)],
    "f.filter": [("kind", FILTER_KINDS)],
    "f.apply_filter": [("kind", FILTER_KINDS)],
    "f.cursor": [("kind", CURSOR_KINDS)],
    "f.key_down": [("key", KEY_NAMES)],
    "sound.tone": [("wave", synth.WAVES)],
    "sound.note": [("wave", synth.WAVES)],
    "sound.melody": [("wave", synth.WAVES)],
    "Mark.place": [("anchor", marks.ANCHOR_MEANINGS)],
}

HEADER = re.compile(r"^(Arguments|Attributes|Returns|Raises|Example|Blocks):\s*$")
SEE_ALSO = re.compile(r"^See also:\s*(.*)$")


def parse_doc(doc: str | None) -> dict:
    """Split a docstring into summary, prose, sections, see-also. Missing sections are empty."""
    result = {"summary": "", "prose": "", "Arguments": "", "Attributes": "", "Returns": "", "Raises": "", "Example": "", "Blocks": "",
              "see": []}
    if not doc:
        return result
    lines = inspect.cleandoc(doc).splitlines()
    current = "prose"
    buckets: dict[str, list[str]] = {"prose": []}
    for line in lines:
        m = HEADER.match(line)
        s = SEE_ALSO.match(line)
        if m:
            current = m.group(1)
            buckets[current] = []
        elif s:
            result["see"] = [n.strip().rstrip(".") for n in s.group(1).split(",") if n.strip()]
            current = "see"
        elif current != "see":
            buckets[current].append(line)
    prose = "\n".join(buckets["prose"]).strip("\n")
    first, _, rest = prose.partition("\n\n")
    result["summary"] = " ".join(first.split())
    result["prose"] = rest.strip()
    for name in SECTIONS:
        result[name] = textwrap.dedent("\n".join(buckets.get(name, []))).strip("\n")
    return result


def parse_arguments(body: str) -> list[tuple[list[str], str]]:
    """Entries 'x, y: text' at the section's left margin; deeper-indented lines continue the text."""
    entries: list[tuple[str, list[str]]] = []
    for line in body.splitlines():
        if not line.strip():
            continue
        if line[0] != " " and ":" in line:
            names, _, text = line.partition(":")
            entries.append((names, [text.strip()]))
        elif entries:
            entries[-1][1].append(line.strip())
    return [([n.strip().lstrip("*") for n in names.split(",") if n.strip()], " ".join(t for t in text if t))
            for names, text in entries]


def documented_params(doc: str | None) -> set[str]:
    out: set[str] = set()
    for names, _ in parse_arguments(parse_doc(doc)["Arguments"]):
        out.update(names)
    return out


def parameters_needing_docs(sig: inspect.Signature) -> list[str]:
    """The parameter names that must have an entry under Arguments:. One is exempt (S-426): the ``*more`` that follows a
    ``color`` parameter. It only lets fill(255, 99, 71) mean fill((255, 99, 71)), so the ``color:`` entry explains the
    forms of a colour, with examples, and ``more`` has no entry of its own."""
    names = list(sig.parameters.values())
    return [p.name for i, p in enumerate(names)
            if not (p.kind is p.VAR_POSITIONAL and p.name == "more" and i > 0 and names[i - 1].name == "color")]


# ---------------------------------------------------------------- the Blocks: section (S-300, BF-D-027)
BLOCKS_KEYS = ("plain", "also", "kinds")
_NUMBER = r"-?\d+(?:\.\d+)?"
_KIND = re.compile(rf"(\w+)\s*=\s*(angle|pixels|file|range\(\s*({_NUMBER})\s*,\s*({_NUMBER})\s*,\s*({_NUMBER})\s*\))")


def _number(text: str) -> int | float:
    value = float(text)
    return int(value) if value == int(value) else value


def parse_blocks(body: str, owner: str, parameters: list[str] | None = None) -> dict:
    """The ``Blocks:`` section of *owner*'s docstring as catalogue fields: ``plain`` (a sentence), ``also`` (a list of words)
    and ``kinds`` ({parameter: {"kind": ...}}). An unknown key, an unknown kind or a parameter the signature does not have raises
    ValueError naming it, so a typo cannot slip through. *parameters* is the signature's names (None: not checked)."""
    entries: dict[str, str] = {}
    key = ""
    for line in body.splitlines():
        if not line.strip():
            continue
        m = re.match(r"^(\w+):\s*(.*)$", line)
        if m and line[0] != " ":
            key = m.group(1)
            if key not in BLOCKS_KEYS:
                raise ValueError(f"{owner}: unknown key {key!r} in Blocks: (the keys are {', '.join(BLOCKS_KEYS)})")
            if key in entries:
                raise ValueError(f"{owner}: {key!r} is written twice in Blocks:")
            entries[key] = m.group(2).strip()
        elif key:
            entries[key] += " " + line.strip()
        else:
            raise ValueError(f"{owner}: Blocks: lines must be 'key: text', not {line.strip()!r}")
    out: dict = {}
    if entries.get("plain"):
        out["plain"] = entries["plain"]
    if entries.get("also"):
        words = [w.strip() for w in entries["also"].split(",") if w.strip()]
        if any(w != w.lower() for w in words):
            raise ValueError(f"{owner}: the 'also' words are lower case: {words}")
        out["also"] = words
    if entries.get("kinds"):
        text = entries["kinds"]
        found = list(_KIND.finditer(text))
        if re.sub(r"[\s,]", "", _KIND.sub("", text)):
            raise ValueError(f"{owner}: cannot read kinds: {text!r} (write name=angle, name=pixels, name=file or name=range(low, high, step))")
        kinds = {}
        for m in found:
            name, kind = m.group(1), m.group(2)
            if parameters is not None and name not in parameters:
                raise ValueError(f"{owner}: kinds names {name!r}, which is not a parameter")
            kinds[name] = ({"kind": "range", "low": _number(m.group(3)), "high": _number(m.group(4)), "step": _number(m.group(5))}
                           if kind.startswith("range") else {"kind": kind})
        out["kinds"] = kinds
    return out


def blocks_fields(doc: str | None, owner: str, parameters: list[str] | None = None, colour: list[str] = ()) -> dict:
    """The catalogue fields for one entry: what its ``Blocks:`` section says, and ``{"kind": "colour"}`` for each parameter
    that takes a colour. ``kinds`` follows the order of the signature."""
    out = parse_blocks(parse_doc(doc)["Blocks"], owner, parameters)
    kinds = {**out.get("kinds", {}), **{name: {"kind": "colour"} for name in colour}}
    if kinds:
        order = parameters if parameters is not None else list(kinds)
        out["kinds"] = {name: kinds[name] for name in order if name in kinds}
    return out


def parameter_names(obj, drop_first: bool = False) -> list[str]:
    try:
        names = list(inspect.signature(obj).parameters)
    except (TypeError, ValueError):
        return []
    return names[1:] if drop_first and names and names[0] in ("self", "cls") else names


# ---------------------------------------------------------------- class helpers
def class_names() -> list[str]:
    """The entries of api_classes.txt (module.ClassName per line)."""
    if not CLASS_LIST.exists():
        return []
    return [ln.strip() for ln in CLASS_LIST.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.strip().startswith("#")]


def resolve_class(entry: str):
    module, _, name = entry.rpartition(".")
    for candidate in (f"funground.{module}", module):
        try:
            return getattr(importlib.import_module(candidate), name)
        except (ImportError, AttributeError):
            continue
    raise SystemExit(f"api_classes.txt: cannot find {entry!r}")


def all_classes() -> list[tuple[str, type]]:
    """(name, class) for every class in api_classes.txt, then any public class not already there."""
    found: list[tuple[str, type]] = []
    seen: set[type] = set()
    for entry in class_names():
        cls = resolve_class(entry)
        if cls not in seen:
            seen.add(cls)
            found.append((cls.__name__, cls))
    for name in f._PUBLIC_NAMES:
        obj = getattr(f, name, None) if name not in _api.LIVE_NAMES else None
        if inspect.isclass(obj) and obj not in seen and name not in NAMESPACE_NAMES:
            seen.add(obj)
            found.append((obj.__name__, obj))
    found += [(cls.__name__, cls) for cls in ML_RESULTS]
    return found


# What the models library's functions give back. They are not exported (nobody builds one), so they are not in api_classes.txt;
# they are listed here so that an editor knows what `body = ml.pose(cam)` holds. A result is data, not methods: its points
# and scores are listed (from its Attributes: section and its _names), and its constructors are left out.
ML_RESULTS = [getattr(_ml, name) for name in ("Body", "Hand", "Words", "Guess", "Heard")]


def class_attributes(cls: type) -> list[tuple[str, str, str]]:
    """(name, type, text) for each entry of the class's ``Attributes:`` section, in the order written. The type is the
    class's annotation of the name ("" if it has none)."""
    annotations: dict[str, object] = {}
    for klass in reversed(cls.__mro__):
        annotations.update(vars(klass).get("__annotations__", {}))
    out = []
    for names, text in parse_arguments(parse_doc(cls.__doc__)["Attributes"]):
        for name in names:
            kept = annotations.get(name, "")
            out.append((name, kept.replace("'", "").replace('"', "") if isinstance(kept, str) else "", text))
    return out


def public_members(cls: type) -> list[tuple[str, object]]:
    """Public methods and properties, own and inherited (not from object), sorted by name. A models result has none."""
    out: dict[str, object] = {}
    if cls in ML_RESULTS:
        return []
    for klass in reversed(cls.__mro__):
        if klass is object:
            continue
        for name, value in vars(klass).items():
            if name.startswith("_"):
                continue
            if isinstance(value, (staticmethod, classmethod)):
                value = value.__func__
            if inspect.isfunction(value) or isinstance(value, property):
                out[name] = value
    return sorted(out.items())


# ---------------------------------------------------------------- rendering
def esc(text: str) -> str:
    return text.replace("|", "\\|")


# The Literal aliases of funground/_options.py are named for the code; a learner reads the group of f.CONSTANTS that
# holds the same words (tests/test_api_docs.py checks every alias has its group).
ALIAS_GROUP = {"RectMode": "MODE", "EllipseMode": "MODE", "ImageMode": "MODE", "ArcMode": "ARC", "ColorMode": "COLOR_MODE",
               "BlendMode": "BLEND", "TextAlignX": "ALIGN", "TextAlignY": "ALIGN", "TextStyle": "STYLE",
               "StrokeCap": "CAP", "StrokeJoin": "JOIN", "CursorKind": "CURSOR", "FilterKind": "FILTER", "Wave": "WAVE",
               "Tuning": "TUNING", "MarkAnchor": "ANCHOR", "MarkStyle": "MARK_STYLE", "SaveText": "SAVE_TEXT",
               "Provider": "PROVIDERS",
               "KeyName": "KEY", "PageName": "PAGE"}


def learner_types(text: str) -> str:
    """A signature with each option alias written as its group: ``mode: RectMode`` becomes ``mode: CONSTANTS.MODE``."""
    return re.sub(r"\b(" + "|".join(ALIAS_GROUP) + r")\b", lambda m: "CONSTANTS." + ALIAS_GROUP[m.group(1)], text)


class _TypeName(str):
    """A type written as text in a signature. Its repr is the text itself, so a signature shows ``color: Color``
    and not ``color: 'Color'`` (the library keeps its annotations as strings, so inspect would quote them).
    A string default such as ``'rgb'`` is not touched."""

    def __repr__(self) -> str:
        return str(self)


def _unquoted_types(sig: inspect.Signature) -> inspect.Signature:
    """The same signature with each annotation that is a string written without quotes (S-426)."""
    def plain(annotation):
        if not isinstance(annotation, str):
            return annotation
        if len(annotation) > 1 and annotation[0] == annotation[-1] and annotation[0] in "'\"":   # a forward reference: 'Grid'
            annotation = annotation[1:-1]
        return _TypeName(annotation)
    params = [p.replace(annotation=plain(p.annotation)) for p in sig.parameters.values()]
    return sig.replace(parameters=params, return_annotation=plain(sig.return_annotation))


def signature_text(prefix: str, name: str, obj, drop_first: bool = False) -> str:
    if not callable(obj):                                  # a value such as f.ground: its name alone
        return f"{prefix}{name}"
    try:
        sig = inspect.signature(obj)
    except (TypeError, ValueError):
        return f"{prefix}{name}(...)"
    params = list(sig.parameters.values())
    if drop_first and params and params[0].name in ("self", "cls"):
        params = params[1:]
    sig = _unquoted_types(sig.replace(parameters=params))
    text = re.sub(r"<object object at 0x[0-9A-Fa-f]+>", "<not given>", f"{prefix}{name}{sig}")   # a sentinel default
    return learner_types(re.sub(r" at 0x[0-9A-Fa-f]+", "", text))                               # keep it deterministic


class Page:
    """Lines of Markdown. A heading is added with heading(), which also remembers its anchor and its words,
    so the index of the reference can list every name (D-177)."""

    def __init__(self) -> None:
        self.out: list[str] = []
        self.anchors: dict[str, str] = {}              # anchor id -> the words of its heading, in order

    def add(self, *lines: str) -> None:
        self.out.extend(lines)

    def heading(self, anchor: str, level: str, words: str) -> None:
        self.anchors[anchor] = words
        self.add(f'<a id="{anchor}"></a>', f"{level} {words}", "")

    def text(self) -> str:
        return "\n".join(self.out).rstrip("\n") + "\n"


class Part:
    """One page of the reference: a section, or one class. *file* is None for a part that only exists in the whole
    text (the heading above the classes). *rise* is how many heading levels the page's text rises, so that its
    title is a single #."""

    def __init__(self, title: str, file: str | None, rise: int) -> None:
        self.title, self.file, self.rise = title, file, rise
        self.page = Page()


def raise_headings(text: str, levels: int) -> str:
    """The text with every heading *levels* nearer the top (## becomes #), leaving code examples alone."""
    out, in_code = [], False
    for line in text.split("\n"):
        if line.startswith("```"):
            in_code = not in_code
        elif not in_code and re.match(r"#{2,6} ", line):
            line = line[levels:]
        out.append(line)
    return "\n".join(out)


MARKDOWN_LINK = re.compile(r"\]\(([^)\s]+)\)")


class Reference:
    """The API reference as the generator builds it (D-177): the start of the page and its contents, then the
    parts in order. whole() is the one text it used to be, which llms-full.txt is made from; pages() are the files
    of docs/reference/api; index() is API.md, which lists them and every anchor of the old single page, so a link to
    API.md#fn-circle still lands one click from the entry."""

    def __init__(self) -> None:
        self.intro, self.contents, self.parts = Page(), Page(), []

    def start(self, title: str, file: str | None = None, rise: int = 1) -> Page:
        """Begin the next part; what is added to the returned page belongs to it."""
        self.parts.append(Part(title, file, rise))
        return self.parts[-1].page

    def start_section(self, title: str) -> Page:
        return self.start(title, slug_of(title).replace("-", "_") + ".md")

    def start_class(self, name: str) -> Page:
        return self.start(f"`{name}`", f"class_{name}.md", rise=2)

    def whole(self) -> str:
        everything = Page()
        for page in (self.intro, self.contents, *(part.page for part in self.parts)):
            everything.add(*page.out)
        return everything.text()

    def files(self) -> list[Part]:
        return [part for part in self.parts if part.file]

    def where(self) -> dict[str, str]:
        """The file that holds each anchor."""
        return {anchor: part.file for part in self.files() for anchor in part.page.anchors}

    def url_of(self, anchor: str) -> str:
        """The address of an anchor from the docs folder, such as reference/api/shapes.md#fn-circle."""
        return f"reference/api/{self.where()[anchor]}#{anchor}"

    def pages(self) -> dict[str, str]:
        """The text of each file: its headings raised, a link to an anchor made to point at the page that holds it,
        any other relative link made to work from the api folder."""
        where = self.where()

        def link(match: re.Match, own: str) -> str:
            target = match.group(1)
            if target.startswith("#"):
                if target[1:] not in where:
                    raise SystemExit(f"{own}: the link {target} has no anchor in any page")
                return f"]({'' if where[target[1:]] == own else where[target[1:]]}{target})"
            return match.group(0) if re.match(r"[a-z]+:", target) else f"](../{target})"

        pages = {}
        for part in self.files():
            text = MARKDOWN_LINK.sub(lambda m: link(m, part.file), raise_headings(part.page.text(), part.rise))
            anchor, title, rest = text.partition(f"\n# {part.title}\n")        # the anchor comes before the title
            pages[part.file] = f"{anchor}{title}\nPart of the [API reference](../API.md).\n{rest}"
        return pages

    def index(self) -> str:
        """API.md: the start of the page, the list of pages and then, for each anchor of the old page, a line that
        begins with it and links to the entry."""
        lines = [*self.intro.out, "## Sections", "", "The reference is in pages, one for each section.", ""]
        lines += [f"- [{part.title}](api/{part.file})" for part in self.files() if part.rise == 1]
        lines += ["", '<a id="classes-in-detail"></a>', "## Classes in detail", "", "One page for each class.", ""]
        lines += [f"- [{part.title}](api/{part.file})" for part in self.files() if part.rise == 2]
        lines += ["", "## Every name", "",
                  "A link to the old single page, such as `API.md#fn-circle`, lands on its line here.", ""]
        for part in self.files():
            lines += [f'- <a id="{anchor}"></a>[{words}](api/{part.file}#{anchor})'
                      for anchor, words in part.page.anchors.items()]
        return "\n".join(lines).rstrip("\n") + "\n"


def see_also(names: list[str], known: set[str], owner: tuple[str, set[str]] | None = None,
             library: str | None = None) -> str:
    """The See also line. In a class member's entry (*owner* is (class name, its member names)), a name is
    looked for in the class first, so Sound.play links to Sound.play and not to an f. function. A name of a library
    (S-246) links to that library's section; it is written with the library's name unless the entry is in that library
    (*library*), so a sound.note entry says `raga` is `sangeet.raga`."""
    parts = []
    for n in names:
        if owner is not None and n in owner[1]:
            parts.append(f"[`{n}`](#cls-{owner[0]}-{n})")
        elif n in LIBRARY_OF:
            lib = LIBRARY_OF[n]
            label = n if lib == library else f"{lib}.{n}"
            parts.append(f"[`{label}`](#fn-{lib}-{n})")
        elif n in known:
            kind = "const" if n in NAMESPACE_NAMES else "cls" if inspect.isclass(getattr(f, n, None)) else "fn"
            parts.append(f"[`{n}`](#{kind}-{n})")
        else:
            parts.append(f"`{n}`")
    return "See also: " + ", ".join(parts) + "."


def add_since(page: Page, version: str | None) -> None:
    """The badge "Since 0.2." right under the heading of a name that is not in the first release (S-229), where a
    reader looking for the name sees it first."""
    if version:
        page.add(since.api_badge(version), "")


def render_entry(page: Page, anchor: str, heading: str, sig: str, doc: str | None, known: set[str],
                 level: str = "###", owner: tuple[str, set[str]] | None = None, arrives: str | None = None,
                 library: str | None = None) -> None:
    d = parse_doc(doc)
    page.heading(anchor, level, heading)
    add_since(page, arrives)
    page.add("```py", sig, "```", "")
    page.add(d["summary"] or "*(no documentation yet)*", "")
    if d["prose"]:
        page.add(d["prose"], "")
    if d["Arguments"]:
        page.add("| Argument | Meaning |", "|---|---|")
        for names, text in parse_arguments(d["Arguments"]):
            page.add(f"| {', '.join('`' + n + '`' for n in names)} | {esc(text)} |")
        page.add("")
    for argument, meanings in WORD_MEANINGS.get(heading.strip("`"), []):
        page.add(f"**The words for `{argument}`.**", "", "| Word | What it does |", "|---|---|")
        for word, meaning in meanings.items():
            arrives_word = since.word_since(heading.strip("`").removeprefix("f."), argument, word)
            page.add(f'| `"{word}"` | {esc(meaning)}' + (f" ({since.api_line(arrives_word)})" if arrives_word else "") + " |")
        page.add("")
    if d["Returns"]:
        page.add("**Returns.** " + " ".join(d["Returns"].split()), "")
    if d["Raises"]:
        page.add("**Raises.**", "")
        for names, text in parse_arguments(d["Raises"]):
            page.add(f"- `{', '.join(names)}`: {text}")
        page.add("")
    if d["Example"]:
        page.add("```py", d["Example"], "```", "")
    if d["see"]:
        page.add(see_also(d["see"], known, owner, library), "")


def table(page: Page, headers: list[str], rows: list[list]) -> None:
    page.add("| " + " | ".join(headers) + " |", "|" + "---|" * len(headers))
    for row in rows:
        page.add("| " + " | ".join(esc(str(c)) for c in row) + " |")
    page.add("")


def code_list(items) -> str:
    return ", ".join(f"`{i}`" for i in items)


def hex_of(rgba: tuple[int, int, int, int]) -> str:
    r, g, b, a = rgba
    return f"#{r:02x}{g:02x}{b:02x}" + ("" if a == 255 else f"{a:02x}")


# The names of the environment variables are found in the source; these one-line meanings are written here.
ENV_NOTES = {
    "FUNGROUND_HEADLESS": "Set to 1, true or yes to run with no window (tests, servers, saving pictures).",
    "FUNGROUND_RENDERER": "Which drawing engine to use. Only `cairo` exists today, and it is the default.",
    "FUNGROUND_BACKING_SCALE": "Force the pixel-density scale of the window's backing store (a number).",
    "FUNGROUND_HIGHDPI": "Set to 1, true or yes to ask for a sharper window on a high-density screen.",
    "SDL_VIDEODRIVER": "Read from pygame's own setting. `dummy` means no real window.",
    "WAYLAND_DISPLAY": "Read to detect a Wayland desktop on Linux.",
}


def environment_variables() -> list[str]:
    found: set[str] = set()
    for path in sorted((ROOT / "funground").rglob("*.py")):
        found.update(re.findall(r"os\.environ\.get\(\s*[\"']([A-Z_0-9]+)[\"']", path.read_text(encoding="utf-8")))
    return sorted(found)


def reference_tables(page: Page) -> None:
    page.heading("constants-and-reference-tables", "##", "Constants and reference tables")
    page.add("Every table here is generated from the funground source, so it cannot drift from the code.", "")
    page.add("### Fixed words", "")
    rows = [
        ["`f.blend_mode(mode)`", code_list(Sketch.BLEND_MODES)],
        ["`f.stroke_cap(cap)`", code_list(Sketch.STROKE_CAPS)],
        ["`f.stroke_join(join)`", code_list(Sketch.STROKE_JOINS)],
        ["`f.text_align(horizontal, vertical)`, horizontal", code_list(Sketch.TEXT_ALIGNS)],
        ["`f.text_align(horizontal, vertical)`, vertical", code_list(Sketch.TEXT_VALIGNS)],
        ["`f.text_style(style)`", code_list(typography.TEXT_STYLES)],
        ["`f.color_mode(mode)`", code_list(_color.COLOR_MODES)],
        ["`f.cursor(kind)`", code_list(CURSOR_KINDS)],
        ["`f.filter(kind)`", code_list(FILTER_KINDS)],
        ["`f.save(path, text=...)`, text", code_list(TEXT_MODES)],
        ["Sound waves", code_list(synth.WAVES)],
    ]
    table(page, ["Where it is used", "Accepted words"], rows)

    page.add("### Colour modes and ranges", "",
             "The default range of each colour channel in each mode (first, second, third, alpha).", "")
    rows = [[f"`{m}`"] + [f"{v:g}" for v in rng] for m, rng in zip(_color.COLOR_MODES, _color.DEFAULT_COLOR_RANGES)]
    table(page, ["Mode", "First", "Second", "Third", "Alpha"], rows)

    page.add("### Keys and the mouse", "",
             "`f.key` is a single character such as `\"a\"`, or one of these names. "
             "`f.mouse_button` is one of the buttons below.", "")
    table(page, ["Kind", "Names"], [["Key names", code_list(KEY_NAMES)], ["Mouse buttons", code_list(MOUSE_BUTTONS)],
                                    ["Callbacks you can define", code_list(CALLBACK_NAMES)]])

    page.add("### Page sizes", "", "For `f.page_size(name)`, in points (1/72 inch). Any capitals are accepted.", "")
    table(page, ["Name", "Width", "Height"], [[f"`{n}`", w, h] for n, (w, h) in pages.PAGE_SIZES.items()])

    page.add("### Files", "")
    table(page, ["Function", "Formats"], [
        ["`f.save(path)`", code_list("." + x for x in FORMATS)],
        ["`f.save_gif`, `f.save_movie`", code_list("." + x for x in MOTION_FORMATS)],
    ])

    page.add("### Notes, sargam and chords", "")
    letters = "".join(synth._SEMITONES)
    page.add(f"- **Note names:** a letter from `{letters}`, an optional `#` or `b`, then an octave number, "
             f"such as `C4`, `F#3` or `Bb2`. The twelve names in an octave are {code_list(analysis.NOTE_NAMES)}.",
             "- **Sargam** (for `sa=`): a swara letter, then `'` for each octave up or `,` for each octave down. "
             "Lower-case letters are komal, and capital `M` is tivra Ma. The swaras, with their just-intonation "
             "ratio above Sa, are:", "")
    table(page, ["Swara", "Ratio from Sa"],
          [[f"`{s}`", str(Fraction(r).limit_denominator(100))] for s, r in zip(synth.SARGAM, synth.JUST_RATIOS)])
    page.add("- **Chord names** (for `f.chord_notes`): a note name then a suffix. Suffixes and their semitones:", "")
    table(page, ["Suffix", "Semitones above the root"],
          [[f"`{q or '(none)'}`", " ".join(map(str, st))] for q, st in analysis.CHORD_QUALITIES.items()])

    data = json.loads((ROOT / "funground" / "data" / "ragas.json").read_text(encoding="utf-8"))
    page.add("### Ragas", "", "From `sangeet.ragas()` and `sangeet.raga(name)`. See the "
             "[ragas and talas chapter](../guide/17_ragas_and_talas.md).", "")
    table(page, ["Name", "Thaat", "Time"], [[r["name"], r["thaat"], r["time"]] for r in data["ragas"]])
    page.add("### Talas", "", "From `sangeet.talas()` and `sangeet.tala_info(name)`.", "")
    table(page, ["Name", "Beats", "Vibhag (divisions)"],
          [[t["name"], t["beats"], "+".join(map(str, t["vibhag"]))] for t in data["talas"]])

    page.add("### Bundled fonts", "", "Files in `funground/fonts`, always available with no install.", "")
    fonts = sorted(p.name for p in (ROOT / "funground" / "fonts").glob("*.ttf"))
    styles = {v: k for k, v in typography.STYLE_FILES.items()}
    table(page, ["File", "Used for"],
          [[f"`{n}`", f"`f.text_style(\"{styles[n]}\")`" if n in styles else
            ("fallback for letters the font lacks" if n in typography.BUNDLED_FALLBACKS else "")] for n in fonts])

    page.add("### Environment variables", "")
    table(page, ["Variable", "Meaning"],
          [[f"`{v}`", ENV_NOTES.get(v, "(see the source)")] for v in environment_variables()])

    page.heading("named-colours", "###", "Named colours")
    page.add(f"All {len(_colornames.NAMED_COLORS)} names accepted wherever a colour is expected, such as "
             "`f.fill(\"tomato\")`, with their hex values.", "")
    items = sorted(_colornames.NAMED_COLORS.items())
    per = 4
    page.add("| " + " | ".join(["Name | Hex"] * per) + " |", "|" + "---|---|" * per)
    for i in range(0, len(items), per):
        cells: list[str] = []
        for n, rgba in items[i:i + per]:
            cells += [f"`{n}`", f"`{hex_of(rgba)}`"]
        cells += [""] * (2 * per - len(cells))
        page.add("| " + " | ".join(cells) + " |")
    page.add("")


def render_namespace(page: Page, name: str, known: set[str]) -> None:
    """The entry for f.COLORS or f.CONSTANTS: what it is, how to use it, and its members."""
    cls = getattr(f, name)
    d = parse_doc(cls.__doc__)
    example = 'f.COLORS.TOMATO  # "tomato"' if name == "COLORS" else 'f.CONSTANTS.ALIGN.CENTER  # "center"'
    page.heading(f"const-{name}", "###", f"`f.{name}`")
    add_since(page, since.name_since(name))
    page.add("```py", example, "```", "", d["summary"], "")
    if d["prose"]:
        page.add(d["prose"], "")
    if name == "COLORS":
        page.add(f"There is one name for each of the {len(cls)} named colours. The name is the colour in capitals and "
                 'its value is the colour name, so `f.COLORS.TOMATO == "tomato"`. The '
                 "[named colours table](#named-colours) lists every colour with its hex value; write its name in "
                 "capitals. Iterate it for all the names: `list(f.COLORS)`.", "")
    else:
        page.add(f"There are {len(cls)} groups. Each is named after what it chooses and holds the words that choice "
                 "accepts. Iterate a group for its words: `list(f.CONSTANTS.BLEND)`. Words can mean different things in "
                 "different groups: `LEFT` is a text alignment, a key and a mouse button.", "")
        for group, members in cls._members.items():
            summary = parse_doc(members.__doc__)["summary"]
            page.heading(f"const-{name}-{group}", "####", f"`f.CONSTANTS.{group}`")
            page.add(f"{summary} Used by: {code_list(group_used_by(group))}.", "")
            rows = [[f"`{n}`", f'`"{v}"`', word_meaning(group, v) or ""] for n, v in members._members.items()]
            table(page, ["Name", "Word", "What it does"], rows)
    if d["Example"]:
        page.add("```py", d["Example"], "```", "")
    if d["see"]:
        page.add(see_also(d["see"], known), "")


def check_groups() -> None:
    all_names = list(f._PUBLIC_NAMES)
    live = set(_api.LIVE_NAMES)
    grouped = [n for names in GROUPS.values() for n in names]
    errors = []
    dup = sorted({n for n in grouped if grouped.count(n) > 1})
    if dup:
        errors.append(f"in more than one group: {dup}")
    missing = sorted(set(all_names) - set(grouped) - live)
    if missing:
        errors.append(f"in funground._PUBLIC_NAMES but in no group (add them to GROUPS): {missing}")
    extra = sorted(set(grouped) - set(all_names))
    if extra:
        errors.append(f"in a group but not in funground._PUBLIC_NAMES: {extra}")
    for lib, info in LIBRARIES.items():                    # S-246: each library lists exactly its __all__, none of it on f
        module_names = list(info["module"].__all__)
        if sorted(info["names"]) != sorted(module_names) or len(set(info["names"])) != len(info["names"]):
            errors.append(f"the {lib} library's names in LIBRARIES differ from {lib}.__all__")
        on_f = sorted(set(info["names"]) & set(all_names))
        if on_f:
            errors.append(f"in the {lib} library and still in funground._PUBLIC_NAMES: {on_f}")
    if errors:
        raise SystemExit("make_api_reference: " + "; ".join(errors))


def library_section(page: Page, lib: str, info: dict, known: set[str]) -> None:
    """The section of one library (S-246): its import line and what it is, the spellings that changed, then its names.
    There is no "Since" badge on a name: everything in a library was on f in 0.1."""
    page.heading(slug_of(info["title"]), "##", info["title"])
    page.add("```py", f"from funground import {lib}", "```", "",
             info["history"], "")
    if info.get("install"):                                # a library that is not in the core (S-232)
        page.add(info["install"] + ".", "")
    if info["renamed"]:
        page.add(info["renamed_note"], "")
        for old, new in info["renamed"]:
            page.add(f"- `f.{old}` is now `{lib}.{new}`.")
        page.add("")
    elif info["renamed"] is not None:
        page.add("No name changed: `f.name` in 0.1 is `" + lib + ".name` now.", "")
    for name in info["names"]:
        obj = getattr(info["module"], name)
        render_entry(page, f"fn-{lib}-{name}", f"`{lib}.{name}`", signature_text(f"{lib}.", name, obj), obj.__doc__,
                     known, library=lib)


@functools.cache
def reference() -> Reference:
    """The whole reference, built once: the pages, the index and the addresses completions.json and llms.txt need."""
    return build()


def build() -> Reference:
    check_groups()
    live = set(_api.LIVE_NAMES)
    live_docs = getattr(_api, "LIVE_DOCS", {})
    known = {n for names in GROUPS.values() for n in names}
    classes = all_classes()
    class_set = {n for n, _ in classes}

    ref = Reference()
    p = ref.intro
    p.add("# funground API reference", "",
          "Every public name in funground, with its signature, arguments and an example. "
          "This page is generated from the docstrings in the code, so `help(f.name)` in Python shows the same text. "
          "Do not edit it by hand: change the docstring and run `python tools/make_api_reference.py`.", "",
          "Related pages: the [Quick Reference](Quick_Reference.md) (every function by topic, with pictures), "
          "the [guide](../guide/README.md) (learn step by step), "
          "[When something goes wrong](../guide/errors.md), the [glossary](../guide/glossary.md), "
          "[funground compared with p5 and DrawBot](Compared_with_p5_and_DrawBot.md) "
          "and the [documentation front door](../README.md).", "",
          "In the examples, `import funground as f` is understood. A library's examples also understand its own import "
          "line, such as `from funground import sound`.", "")
    p = ref.contents
    p.add("## Contents", "")
    for title, names in GROUPS.items():
        p.add(f"- [{title}](#{slug_of(title)}): "
              + ", ".join(f"[`{n}`](#{'const-' if n in NAMESPACE_NAMES else 'cls-' if n in class_set else 'fn-'}{n})"
                      for n in names))
    for lib, info in LIBRARIES.items():
        p.add(f"- [{info['title']}](#{slug_of(info['title'])}): "
              + ", ".join(f"[`{n}`](#fn-{lib}-{n})" for n in info["names"]))
    p.add("- [Live values](#live-values): " + ", ".join(f"[`{n}`](#live-{n})" for n in sorted(live)))
    p.add("- [Classes in detail](#classes-in-detail): " + ", ".join(f"[`{n}`](#cls-{n})" for n, _ in classes))
    p.add("- [Constants and reference tables](#constants-and-reference-tables)", "")

    for title, names in GROUPS.items():
        p = ref.start_section(title)
        p.heading(slug_of(title), "##", title)
        for name in names:
            obj = getattr(f, name)
            if name in NAMESPACE_NAMES:
                render_namespace(p, name, known)
                continue
            if inspect.isclass(obj):
                p.add(f"- `{name}`: see [the {name} class](#cls-{name}).", "")
                continue
            render_entry(p, f"fn-{name}", f"`f.{name}`", signature_text("f.", name, obj), obj.__doc__, known,
                         arrives=since.name_since(name))

    for lib, info in LIBRARIES.items():
        library_section(ref.start_section(info["title"]), lib, info, known)

    p = ref.start_section("Live values")
    p.heading("live-values", "##", "Live values")
    p.add("These look like variables. Read them as `f.width`, `f.mouse_x` and so on. "
          "They always hold the current value, and you cannot set them.", "")
    for name in sorted(live):
        d = parse_doc(live_docs.get(name))
        p.heading(f"live-{name}", "###", f"`f.{name}`")
        add_since(p, since.name_since(name))
        p.add(d["summary"] or "*(no documentation yet)*", "")
        if d["prose"]:
            p.add(d["prose"], "")
        if d["Returns"]:
            p.add("**Value.** " + " ".join(d["Returns"].split()), "")
        if d["Example"]:
            p.add("```py", d["Example"], "```", "")
        if d["see"]:
            p.add(see_also(d["see"], known), "")

    p = ref.start("Classes in detail")                       # the heading only: each class is a page of its own
    p.heading("classes-in-detail", "##", "Classes in detail")
    if not classes:
        p.add("*(The class list, docs/reference/api_classes.txt, is not written yet.)*", "")
    for name, cls in classes:
        try:
            sig = name if cls in ML_RESULTS else signature_text("", name, cls)   # a result is not built by hand
        except Exception:
            sig = f"{name}(...)"
        d = parse_doc(cls.__doc__)
        p = ref.start_class(name)
        p.heading(f"cls-{name}", "###", f"`{name}`")
        add_since(p, since.class_since(name))
        p.add("```py", sig, "```", "", d["summary"] or "*(no documentation yet)*", "")
        if d["prose"]:
            p.add(d["prose"], "")
        if d["Arguments"]:
            p.add("| Argument | Meaning |", "|---|---|")
            for names, text in parse_arguments(d["Arguments"]):
                p.add(f"| {', '.join('`' + n + '`' for n in names)} | {esc(text)} |")
            p.add("")
        if d["Attributes"]:
            p.add("| Attribute | Meaning |", "|---|---|")
            for names, text in parse_arguments(d["Attributes"]):
                p.add(f"| {', '.join('`' + n + '`' for n in names)} | {esc(text)} |")
            p.add("")
        if d["Example"]:
            p.add("```py", d["Example"], "```", "")
        members = public_members(cls)
        owner = (name, {mname for mname, _ in members})
        for mname, member in members:
            anchor = f"cls-{name}-{mname}"
            if isinstance(member, property):
                render_entry(p, anchor, f"`{name}.{mname}`", f"{name}.{mname}  # property", member.fget.__doc__,
                             known, level="####", owner=owner, arrives=since.member_since(name, mname))
            else:
                render_entry(p, anchor, f"`{name}.{mname}`", signature_text(f"{name}.", mname, member, True),
                             member.__doc__, known, level="####", owner=owner,
                             arrives=since.member_since(name, mname))

    reference_tables(ref.start_section("Constants and reference tables"))
    return ref


# ---- the pages for AI assistants (S-129)

ANCHOR_LINE = re.compile(r'^<a id="[^"]*"></a>\n', re.M)
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def absolute_links(text: str, folder: str) -> str:
    """Links that work outside the repository: an in-page anchor becomes plain text, a relative path an
    address on GitHub (folder is where the text lives, such as "docs/reference")."""
    def fix(match: re.Match) -> str:
        label, target = match.groups()
        if target.startswith("#"):
            return label
        if re.match(r"[a-z]+:", target):
            return match.group(0)
        path = Path(folder, target.split("#")[0]).as_posix()
        parts: list[str] = []
        for part in path.split("/"):
            if part == "..":
                parts.pop()
            elif part not in ("", "."):
                parts.append(part)
        return f"[{label}]({REPO_URL}{'/'.join(parts)})"
    return LINK.sub(fix, text)


def rules_text() -> str:
    """The hand-written rules, with their headings one level down, so they sit under the page's own."""
    rules = RULES.read_text(encoding="utf-8").replace("\r\n", "\n").strip()
    return re.sub(r"^## ", "### ", rules, flags=re.M)


def llms_index() -> str:
    lines = ["# funground", "", f"> {LLMS_SUMMARY}", "", rules_text(), "", "## Libraries", ""]
    for lib, info in LIBRARIES.items():
        lines += [f"### {info['title']}", "", f"`from funground import {lib}`. {info['about']} "
                  f"{info['history']}", "",
                  "Names: " + ", ".join(f"`{lib}.{n}`" for n in info["names"]) + ".", ""]
        if info["renamed"]:
            lines += ["Renamed: " + ", ".join(f"`f.{old}` is `{lib}.{new}`" for old, new in info["renamed"]) + ".", ""]
        lines += [f"[Reference]({REPO_URL}docs/reference/api/{reference().where()[slug_of(info['title'])]}#{slug_of(info['title'])})", ""]
    lines += ["## Docs", ""]
    lines += [f"- [{title}]({REPO_URL}{path}): {note}" for title, path, note in LLMS_LINKS]
    lines += ["", "## Optional", "",
              f"- [llms-full.txt]({REPO_URL}llms-full.txt): these rules and the whole API reference in one file", ""]
    return "\n".join(lines)


def llms_full(api: str) -> str:
    """The rules, then the whole reference text (the pages one after the other) without its title, its anchors and its relative links, every heading one level down."""
    body = api.split("\n", 1)[1]
    body = absolute_links(ANCHOR_LINE.sub("", body), "docs/reference")
    body = re.sub(r"^(#{2,5}) ", r"#\1 ", body, flags=re.M)
    return "\n".join(["# funground", "", f"> {LLMS_SUMMARY}", "", "## Rules for writing funground code", "",
                      rules_text(), "", "## The API reference", "", body.strip(), ""])


# ---- the list of names an editor suggests (S-195, D-102)

def first_sentence(summary: str) -> str:
    """The summary up to its first full stop that ends a sentence."""
    m = re.search(r"[.!?](?=\s|$)", summary)
    return summary[:m.end()] if m else summary


def declared_value_types() -> dict[str, str]:
    """The type of each live value, as declared under TYPE_CHECKING in funground/__init__.py."""
    tree = ast.parse((ROOT / "funground" / "__init__.py").read_text(encoding="utf-8"))
    types: dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, ast.If) and ast.unparse(node.test) == "TYPE_CHECKING":
            for item in node.body:
                if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                    types[item.target.id] = ast.unparse(item.annotation)
    return types


def learner_signature(name: str, obj, drop_first: bool = False) -> tuple[str, str, list[str]]:
    """(what a learner reads, with types, the names of the parameters typed as a colour) for a function, a class or,
    with *drop_first*, a method (its ``self`` is left out)."""
    try:
        sig = inspect.signature(obj)
    except (TypeError, ValueError):
        return f"{name}(...)", "(...)", []
    params = list(sig.parameters.values())
    if drop_first and params and params[0].name in ("self", "cls"):
        sig = sig.replace(parameters=params[1:])
    if inspect.isclass(obj):                                # a class's signature has no return type
        sig = sig.replace(return_annotation=inspect.Signature.empty)
    plain, colour = [], []
    for p in sig.parameters.values():
        star = {p.VAR_POSITIONAL: "*", p.VAR_KEYWORD: "**"}.get(p.kind, "")
        default = "" if p.default is p.empty else "=" + re.sub(r"<object object at 0x[0-9A-Fa-f]+>", "<not given>", repr(p.default))
        plain.append(f"{star}{p.name}{default}")
        if isinstance(p.annotation, str) and re.search(r"\bColor\b", p.annotation):
            colour.append(p.name)
    detail = re.sub(r" at 0x[0-9A-Fa-f]+", "", re.sub(r"<object object at 0x[0-9A-Fa-f]+>", "<not given>", str(sig)))
    return f"{name}({', '.join(plain)})", learner_types(detail.replace("'", "").replace('"', "")), colour


def namespace_members(name: str) -> list[dict]:
    """The members of f.COLORS (name, value, hex) or f.CONSTANTS (each group with its words)."""
    if name == "COLORS":
        return [{"name": n, "value": v, "hex": hex_of(_colornames.NAMED_COLORS[v])[:7]}
                for n, v in f.COLORS._members.items()]
    groups = []
    for group, members in f.CONSTANTS._members.items():
        words = []
        for n, v in members._members.items():
            word = {"name": n, "value": v}
            meaning = word_meaning(group, v)
            if meaning:
                word["meaning"] = meaning
            words.append(word)
        groups.append({"name": group, "used_by": group_used_by(group), "members": words})
    return groups


def returned_class(annotation, doc: str | None, class_set: set[str]) -> str | None:
    """The documented class a function or method gives back, or None. The return annotation says it
    (``-> "PathBuilder"``, ``-> Clip | None``); without one, the Returns text must begin "a new Picture"."""
    if isinstance(annotation, str):
        found = annotation.replace("'", "").replace('"', "").split("|")[0].strip()
    else:
        found = re.match(r"(?:an?|the)(?: new| same)? ([A-Z]\w*)", " ".join(parse_doc(doc)["Returns"].split()))
        found = found.group(1) if found else ""
    return found if found in class_set else None


def element_class(annotation, class_set: set[str]) -> str | None:
    """The documented class in a list or tuple a function gives back (``tuple[Guess, ...]``, ``list[Body] | None``), or None.
    An editor needs it for ``for guess in ...``: the loop's variable is one of these."""
    if not isinstance(annotation, str):
        return None
    m = re.search(r"\b(?:tuple|list|Sequence)\[\s*['\"]?([A-Z]\w*)", annotation)
    return m.group(1) if m and m.group(1) in class_set else None


def section_of(name: str) -> str:
    """The reference group a name of f is in (the GROUPS table); a live value is in "Live values"."""
    return next((group for group, names in GROUPS.items() if name in names), "Live values")


# The examples tell an editor which names are used most. A file counts once for a name, however often it uses it.
EXAMPLES = ROOT / "examples"


def example_uses() -> tuple[dict[str, int], dict[str, dict[str, int]], dict[str, int]]:
    """How many example programs (``examples/**/*.py``) use each name: ``(f, libraries, members)``. A name of f is used by
    ``f.name`` (every example says ``import funground as f``); a library's by ``sound.name`` and so on; a member of a class
    by an attribute of that name on anything that is neither f nor a library (``picker.value()``). The member count is an
    over-count for common names: ``save`` on a Picture counts every file that saves anything, and ``x`` counts every ``v.x``,
    because the examples do not say what an object is."""
    used_f: dict[str, int] = {}
    used_lib: dict[str, dict[str, int]] = {lib: {} for lib in LIBRARIES}
    used_member: dict[str, int] = {}
    for path in sorted(EXAMPLES.rglob("*.py")):
        f_names: set[str] = set()
        lib_names: set[tuple[str, str]] = set()
        members: set[str] = set()
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.Attribute):
                continue
            owner = node.value.id if isinstance(node.value, ast.Name) else None
            if owner == "f":
                f_names.add(node.attr)
            elif owner in LIBRARIES:
                lib_names.add((owner, node.attr))
            else:
                members.add(node.attr)
        for name in f_names:
            used_f[name] = used_f.get(name, 0) + 1
        for lib, name in lib_names:
            used_lib[lib][name] = used_lib[lib].get(name, 0) + 1
        for name in members:
            used_member[name] = used_member.get(name, 0) + 1
    return used_f, used_lib, used_member


def by_rank(entries: list[dict]) -> list[dict]:
    """Most used first; names that are used equally often in the order of their names."""
    return sorted(entries, key=lambda e: (-e["rank"], e["name"]))


def class_members(cls: type, class_set: set[str], used_member: dict[str, int]) -> list[dict]:
    """The methods and properties of a class, as editors suggest them after ``object.`` (the order of the reference).
    The class's documented attributes come first, as properties; a models result then lists its named points."""
    members = []
    url = reference().url_of(f"cls-{cls.__name__}")
    for name, kept, text in class_attributes(cls):
        entry = {"name": name, "kind": "property", "signature": name, "detail": learner_types(kept),
                 "summary": first_sentence(" ".join(text.split())), "url": url, "section": cls.__name__,
                 "rank": used_member.get(name, 0)}
        returns = returned_class(kept, None, class_set)
        if returns:
            entry["returns"] = returns
        if element_class(kept, class_set):
            entry["element"] = element_class(kept, class_set)
        members.append(entry)
    if cls in ML_RESULTS:                                   # the points are attributes made from _names, each an f.Vector
        members += [{"name": name, "kind": "property", "signature": name, "detail": "Vector", "returns": "Vector",
                     "summary": f"A point of the {cls.__name__.lower()}: an f.Vector in the source's pixels.", "url": url,
                     "section": cls.__name__, "rank": used_member.get(name, 0)}
                    for name in getattr(cls, "_names", ())]
    for name, member in public_members(cls):
        is_property = isinstance(member, property)
        function = member.fget if is_property else member
        annotation = inspect.signature(function).return_annotation
        entry: dict = {"name": name, "kind": "property" if is_property else "method"}
        if is_property:
            kept = annotation if isinstance(annotation, str) else ""
            entry.update(signature=name, detail=learner_types(kept.replace("'", "").replace('"', "")))
        else:
            signature, detail, _ = learner_signature(name, function, True)
            entry.update(signature=signature, detail=detail)
        entry.update(summary=first_sentence(parse_doc(function.__doc__)["summary"]),
                     url=reference().url_of(f"cls-{cls.__name__}-{name}"), section=cls.__name__, rank=used_member.get(name, 0))
        returns = returned_class(annotation, function.__doc__, class_set)
        if returns:
            entry["returns"] = returns
        if element_class(annotation, class_set):
            entry["element"] = element_class(annotation, class_set)
        entry.update(blocks_fields(function.__doc__, f"{cls.__name__}.{name}", parameter_names(function, True),
                                   [] if is_property else learner_signature(name, function, True)[2]))
        if since.member_since(cls.__name__, name):
            entry["since"] = since.member_since(cls.__name__, name)
        members.append(entry)
    return members


def completions_text() -> str:
    """funground/completions.json: every public name with its signature, summary and link, the option words,
    the named colours, the parameters that take a colour and the members of every documented class."""
    check_groups()
    class_set = {n for n, _ in all_classes()}
    live_docs = getattr(_api, "LIVE_DOCS", {})
    value_types = declared_value_types()
    star_out = set(f.STAR_LEAVES_OUT)
    words: dict[str, dict] = {}
    for key, tables in WORD_MEANINGS.items():
        if key.startswith("f."):
            words[key[2:]] = {arg: [{"word": w, "meaning": m, **({"since": v} if (v := since.word_since(key[2:], arg, w)) else {})}
                                    for w, m in table.items()] for arg, table in tables}
    used_f, used_lib, used_member = example_uses()
    names, color_params = [], []
    for name in f._PUBLIC_NAMES:
        entry: dict = {"name": name}
        words_of, callable_obj, colour = None, None, []          # the docstring with the Blocks: section, and the function
        if name in NAMESPACE_NAMES:
            cls = getattr(f, name)
            detail = f"{len(cls)} colours" if name == "COLORS" else f"{len(cls)} groups of words"
            entry.update(kind="namespace", signature=name, detail=detail,
                         summary=first_sentence(parse_doc(cls.__doc__)["summary"]), url=reference().url_of(f"const-{name}"))
            entry["members"] = namespace_members(name)
        elif name in _api.LIVE_NAMES:
            entry.update(kind="value", signature=name, detail=value_types[name],
                         summary=first_sentence(parse_doc(live_docs.get(name))["summary"]), url=reference().url_of(f"live-{name}"))
            words_of = live_docs.get(name)
        else:
            obj = getattr(f, name)
            is_class = inspect.isclass(obj)
            signature, detail, colour = learner_signature(name, obj)
            entry.update(kind="class" if is_class else "function", signature=signature, detail=detail,
                         summary=first_sentence(parse_doc(obj.__doc__)["summary"]),
                         url=reference().url_of(f"{'cls' if is_class else 'fn'}-{name}"))
            color_params += [{"function": name, "parameter": p} for p in colour]
            returns = None if is_class else returned_class(inspect.signature(obj).return_annotation, obj.__doc__, class_set)
            if returns:
                entry["returns"] = returns
            if not is_class and element_class(inspect.signature(obj).return_annotation, class_set):
                entry["element"] = element_class(inspect.signature(obj).return_annotation, class_set)
            words_of, callable_obj = obj.__doc__, obj
        if since.name_since(name):
            entry["since"] = since.name_since(name)
        entry["star"] = name not in star_out
        if name in words:
            entry["options"] = words[name]
        entry.update(section=section_of(name), rank=used_f.get(name, 0))
        entry.update(blocks_fields(words_of, f"f.{name}", parameter_names(callable_obj) if callable_obj else None, colour))
        names.append(entry)
    colors = [{"name": n, "hex": hex_of(rgba)[:7]} for n, rgba in sorted(_colornames.NAMED_COLORS.items())]
    classes = {name: {"summary": first_sentence(parse_doc(cls.__doc__)["summary"]), "url": reference().url_of(f"cls-{name}"),
                      **({"since": since.class_since(name)} if since.class_since(name) else {}),
                      "members": class_members(cls, class_set, used_member)} for name, cls in all_classes()}
    data = {"version": f.__version__, "names": by_rank(names), "colors": colors, "color_params": color_params, "classes": classes,
            "libraries": library_completions(class_set, used_lib)}
    return json.dumps(data, indent=1, ensure_ascii=False) + "\n"


def library_completions(class_set: set[str], used_lib: dict[str, dict[str, int]]) -> dict[str, list[dict]]:
    """The names of each library for editors, under completions.json's "libraries" key (S-246): ``{"sound": [...],
    "sangeet": [...]}``. An entry has the same shape as one in "names" (name, kind, signature, detail, summary, url,
    and "returns" or "options" when there are any), except that it has no "since" and no "star". The list is in order of "rank". The editor suggests
    them after ``sound.`` once the sketch says ``from funground import sound``."""
    libraries: dict[str, list[dict]] = {}
    for lib, info in LIBRARIES.items():
        entries = []
        for name in info["names"]:
            obj = getattr(info["module"], name)
            signature, detail, colour = learner_signature(name, obj)
            entry: dict = {"name": name, "kind": "function", "signature": signature, "detail": detail,
                           "summary": first_sentence(parse_doc(obj.__doc__)["summary"]),
                           "url": reference().url_of(f"fn-{lib}-{name}"), "section": lib, "rank": used_lib[lib].get(name, 0)}
            returns = returned_class(inspect.signature(obj).return_annotation, obj.__doc__, class_set)
            if returns:
                entry["returns"] = returns
            if element_class(inspect.signature(obj).return_annotation, class_set):
                entry["element"] = element_class(inspect.signature(obj).return_annotation, class_set)
            entry.update(blocks_fields(obj.__doc__, f"{lib}.{name}", parameter_names(obj), colour))
            tables = WORD_MEANINGS.get(f"{lib}.{name}")
            if tables:
                entry["options"] = {arg: [{"word": w, "meaning": m} for w, m in table.items()] for arg, table in tables}
            entries.append(entry)
        libraries[lib] = by_rank(entries)
    return libraries


def colors_class_text() -> str:
    """funground/_color_names_class.py: the class f.COLORS, one ``NAME: Final = "name"`` line for each named colour."""
    lines = ['"""f.COLORS: a name for every named colour (D-103, S-174).', "",
             "Generated by tools/make_api_reference.py from funground/_colornames.py. Generated, do not edit.", '"""',
             "from __future__ import annotations", "", "from typing import Final", "",
             "from ._namespaces import _NamespaceMeta", "", "",
             "class COLORS(metaclass=_NamespaceMeta):",
             '    """Names for the named colours: ``f.COLORS.TOMATO`` is the word ``"tomato"``.',
             "",
             '    Write whichever you like: ``f.fill(f.COLORS.TOMATO)`` and ``f.fill("tomato")`` do the same. After',
             "    ``from funground import *`` write ``COLORS.TOMATO``. The list is fixed: you cannot add to it or change",
             "    it. Every name is written in capitals, so the colour ``antiquewhite1`` is ``ANTIQUEWHITE1``.",
             "", "    Example:", "        import funground as f", "", "        f.size(400, 300)",
             "        f.background(\"white\")", "        f.fill(f.COLORS.TOMATO)", "        f.circle(200, 150, 160)", "",
             "    See also: fill, background, stroke, CONSTANTS",
             '    """', ""]
    lines += [f'    {name.upper()}: Final = "{name}"' for name in sorted(_colornames.NAMED_COLORS)]
    return "\n".join(lines) + "\n"


def reference_examples() -> list[tuple[str, str, str]]:
    """Every Example of the reference, as (owner, section, code), in the order the page shows them (S-349).

    tests/test_reference_examples.py runs each one. The owner is the name a learner looks up: "f.circle", "sound.load",
    "Vector.add". A name without a docstring Example is left out."""
    out: list[tuple[str, str, str]] = []

    def add(owner: str, section: str, doc) -> None:
        code = parse_doc(doc)["Example"]
        if code:
            out.append((owner, section, code))

    for title, names in GROUPS.items():
        for name in names:
            obj = getattr(f, name)
            if name in NAMESPACE_NAMES or not inspect.isclass(obj):
                add(f"f.{name}", title, obj.__doc__)      # a class here is shown under "Classes in detail"
    for lib, info in LIBRARIES.items():
        for name in info["names"]:
            add(f"{lib}.{name}", f"library: {lib}", getattr(info["module"], name).__doc__)
    live_docs = getattr(_api, "LIVE_DOCS", {})
    for name in sorted(_api.LIVE_NAMES):
        add(f"f.{name}", "live values", live_docs.get(name))
    for name, cls in all_classes():
        add(name, "classes", cls.__doc__)
        for mname, member in public_members(cls):
            doc = member.fget.__doc__ if isinstance(member, property) else member.__doc__
            add(f"{name}.{mname}", "classes", doc)
    return out


def outputs() -> dict[Path, str]:
    """Every generated page and its text: API.md (the index), the pages of docs/reference/api and the two pages for
    assistants, which are written twice: at the root of the repository and inside the package (python -m pip install
    funground carries them). The list of suggestions for editors, funground/completions.json, is written with them."""
    ref = reference()
    pages = {OUT: ref.index()}
    pages.update({API_FOLDER / file: text for file, text in ref.pages().items()})
    for name, text in (("llms.txt", llms_index()), ("llms-full.txt", llms_full(ref.whole()))):
        pages[ROOT / name] = text
        pages[ROOT / "funground" / name] = text
    pages[COMPLETIONS] = completions_text()
    pages[COLORS_CLASS] = colors_class_text()
    return pages


def left_over(pages: dict[Path, str]) -> list[Path]:
    """The pages in docs/reference/api that the generator no longer writes (a section or class that is gone).
    Only .md files of that one folder: nothing else is ever removed."""
    return sorted(path for path in API_FOLDER.glob("*.md") if path not in pages) if API_FOLDER.exists() else []


def main(argv: list[str]) -> int:
    pages = outputs()
    old = left_over(pages)
    if "--check" in argv:
        stale = [path for path, text in pages.items()
                 if (path.read_text(encoding="utf-8").replace("\r\n", "\n") if path.exists() else "") != text]
        for path in stale:
            print(f"{path.relative_to(ROOT).as_posix()} is out of date. Run: .venv/Scripts/python tools/make_api_reference.py")
        for path in old:
            print(f"{path.relative_to(ROOT).as_posix()} is no longer generated. Run: .venv/Scripts/python tools/make_api_reference.py")
        if not (stale or old):
            print("docs/reference/API.md, docs/reference/api, llms.txt, llms-full.txt and completions.json are up to date.")
        return 1 if stale or old else 0
    API_FOLDER.mkdir(exist_ok=True)
    for path, text in pages.items():
        path.write_bytes(text.encode("utf-8"))
    print(f"wrote {len(pages)} files, {sum(path.parent == API_FOLDER for path in pages)} of them pages in docs/reference/api")
    for path in old:
        path.unlink()
        print(f"removed {path.relative_to(ROOT).as_posix()} (no longer generated)")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
