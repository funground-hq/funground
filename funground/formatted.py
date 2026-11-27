"""FormattedString: mixed styles in one text (story S-091, contract T14; DrawBot's FormattedString).

A FormattedString is a list of runs. Each run is some text plus the settings that were given for it.
A setting that was left out stays unset, and follows the drawing state when the text is drawn.
This module holds the data and the line breaking. The Sketch does the measuring and drawing.
"""
from __future__ import annotations

import inspect
import os
import re
from dataclasses import dataclass
from numbers import Real

from .color import Color
from ._options import TextStyle
from .typography import soft_hyphen_cuts, text_size_value


@dataclass(frozen=True, slots=True)
class Run:
    """One piece of a FormattedString: some text and the settings that were given for it.

    You get the runs of a FormattedString from its runs property. A run is read-only. The fields are
    text, font (the name of the font, or None), size, style, color, tracking, features and variations. A
    field that is None was not given, so it follows the drawing state when the text is drawn.

    Example:
        import funground as f

        line = f.FormattedString().append("Hello ", size=40).append("world", style="bold")
        for run in line.runs:
            print(run.text, run.size)

    See also: FormattedString
    """

    text: str
    font: str | None = None            # the font registry key (T11)
    size: float | None = None
    style: str | None = None
    color: Color | None = None
    tracking: float | None = None
    features: tuple | None = None      # sorted (tag, bool) pairs
    variations: tuple | None = None    # sorted (tag, number) pairs

    def apply(self, state):
        """Work out the drawing state for this run.

        funground uses it when it draws formatted text. You do not need to call it.

        Arguments:
            state: a drawing state, the current settings for fill, text and so on.

        Returns:
            a drawing state: the one you gave, with this run's own settings put on top.

        See also: with_text
        """
        changes = {}
        if self.font is not None:
            changes["font"] = self.font
        if self.size is not None:
            changes["text_size"] = self.size
        if self.style is not None:
            changes["text_style"] = self.style
        if self.tracking is not None:
            changes["text_tracking"] = self.tracking
        if self.features is not None:
            changes["text_features"] = self.features
        if self.variations is not None:
            changes["font_variations"] = self.variations
        return state.with_(**changes) if changes else state

    def with_text(self, text: str) -> "Run":
        """Make a new run with the same settings and different text.

        funground uses it when it breaks text into lines. You do not need to call it.

        Arguments:
            text: the new text.

        Returns:
            a new Run.

        See also: apply
        """
        return Run(text, self.font, self.size, self.style, self.color, self.tracking,
                   self.features, self.variations)


class FormattedString:
    """Text made of runs, where each run can have its own font, size, style, colour and so on.

    Make an empty one with f.FormattedString(), then add runs with append(). Draw it with f.text() or
    f.text_box() in place of an ordinary string. f.text_box() gives back what did not fit as a
    FormattedString, and its runs keep their settings.

    A setting that you leave out for a run is not fixed. It follows the drawing state when the text is
    drawn, so a push() or a text_size() still reaches it.

    str(line) is the plain text, len(line) is the number of characters, and a + b joins two formatted
    strings (or a formatted string and an ordinary string) into a new one.

    Example:
        import funground as f

        f.size(400, 300)
        f.background("white")
        f.fill("black")
        line = f.FormattedString()
        line.append("big ", size=60, color="tomato")
        line.append("and small", size=20)
        f.text(line, 20, 100)

    See also: text, text_box, append
    """

    __slots__ = ("_runs",)

    def __init__(self) -> None:
        self._runs: tuple[Run, ...] = ()

    @classmethod
    def _of(cls, runs) -> "FormattedString":
        fs = cls()
        fs._runs = tuple(runs)
        return fs

    # ---- building
    def append(self, text: object, font=None, size: float | None = None, style: TextStyle | None = None,
               color=None, tracking: float | None = None, features: dict | None = None,
               variations: dict | None = None) -> "FormattedString":
        """Add a run of text to the end.

        Every setting you give belongs to this run. A setting you leave out follows the drawing state when
        the text is drawn. Numbers for the colour are read in the colour mode of the moment you call append().

        Arguments:
            text: what to add. It is turned into text with str(). Empty text adds no run.
            font: a font from f.load_font(), or the path of a font file.
            size: the text size in pixels, more than 0.
            style: "normal", "bold", "italic" or "bold_italic". It is for the built-in font only.
            color: the colour of this run. Any colour that f.fill() takes.
            tracking: the extra space after every letter, in pixels.
            features: a dictionary of OpenType features to turn on or off, like {"liga": False}.
            variations: a dictionary of axes of a variable font, like {"wght": 700}.

        Returns:
            this same FormattedString, so calls can chain.

        Raises:
            TypeError: if font, size, tracking, features or variations is of the wrong kind.
            ValueError: if size is 0 or less, or style is not one of the four.

        Example:
            import funground as f

            f.size(400, 300)
            f.background("white")
            f.fill("black")
            line = f.FormattedString()
            line.append("Hello ", size=40).append("world", style="bold", color="navy")
            f.text(line, 20, 100)

        See also: runs, text
        """
        from .api import active_sketch
        from .sketch import Sketch
        from .typography import TEXT_STYLES, Font, note_chosen

        sketch = active_sketch()
        key = None
        if font is not None:
            if isinstance(font, Font):
                key = font.name
            elif isinstance(font, str):
                base_dir = None
                caller = inspect.currentframe()
                if caller is not None and caller.f_back is not None:
                    sketch_file = caller.f_back.f_globals.get("__file__")
                    if sketch_file:
                        base_dir = os.path.dirname(os.path.abspath(sketch_file))
                key = sketch.load_font(font, base_dir=base_dir).name
            else:
                raise TypeError(
                    f"FormattedString.append() needs a font from f.load_font() or a path, not {type(font).__name__}")
            note_chosen(key)
        if size is not None:
            if isinstance(size, bool) or not isinstance(size, Real):
                raise TypeError(f"FormattedString.append() takes a number for size, not {type(size).__name__}")
            size = text_size_value(size, "FormattedString.append()")
        if style is not None and style not in TEXT_STYLES:
            raise ValueError(
                f"FormattedString.append() takes a style of {', '.join(map(repr, TEXT_STYLES))}, not {style!r}")
        paint = sketch._paint(color) if color is not None else None     # read in the colour mode of now
        if tracking is not None:
            if isinstance(tracking, bool) or not isinstance(tracking, Real):
                raise TypeError(
                    f"FormattedString.append() takes a number of pixels for tracking, not {type(tracking).__name__}")
            tracking = float(tracking)
        feature_pairs = None
        if features is not None:
            if not isinstance(features, dict):
                raise TypeError("FormattedString.append() takes features as a dict, like {'liga': False}")
            merged = {}
            for tag, value in features.items():
                if not isinstance(value, bool):
                    raise TypeError(
                        f"FormattedString.append() takes True or False for each feature, not {value!r} for {tag!r}")
                merged[Sketch._tag(tag, "FormattedString.append")] = value
            feature_pairs = tuple(sorted(merged.items()))
        variation_pairs = None
        if variations is not None:
            if not isinstance(variations, dict):
                raise TypeError("FormattedString.append() takes variations as a dict, like {'wght': 700}")
            merged = {}
            for tag, value in variations.items():
                if isinstance(value, bool) or not isinstance(value, Real):
                    raise TypeError(
                        f"FormattedString.append() takes a number for each axis, not {value!r} for {tag!r}")
                merged[Sketch._tag(tag, "FormattedString.append")] = float(value)
            variation_pairs = tuple(sorted(merged.items()))
        text = str(text)
        if text:
            self._runs += (Run(text, key, size, style, paint, tracking, feature_pairs, variation_pairs),)
        return self

    # ---- reading
    @property
    def runs(self) -> tuple[Run, ...]:
        """The runs, in order.

        Returns:
            a tuple of Run objects.

        Example:
            import funground as f

            line = f.FormattedString().append("a").append("b", size=30)
            print(len(line.runs))    # 2

        See also: append
        """
        return self._runs

    def __str__(self) -> str:
        return "".join(r.text for r in self._runs)

    def __len__(self) -> int:
        return sum(len(r.text) for r in self._runs)

    def __repr__(self) -> str:
        return f"FormattedString({len(self._runs)} runs, {str(self)!r})"

    def __add__(self, other):
        if isinstance(other, FormattedString):
            return FormattedString._of(self._runs + other._runs)
        if isinstance(other, str):
            return FormattedString._of(self._runs + ((Run(other),) if other else ()))
        return NotImplemented

    def __radd__(self, other):
        if isinstance(other, str):
            return FormattedString._of(((Run(other),) if other else ()) + self._runs)
        return NotImplemented

    # ---- layout helpers (used by the Sketch)
    def _flat(self) -> tuple[str, list[int]]:
        """The whole text, and for each character the index of the run it belongs to."""
        text = "".join(r.text for r in self._runs)
        owner = [i for i, r in enumerate(self._runs) for _ in r.text]
        return text, owner

    def _from(self, start: int) -> "FormattedString":
        """What is left from character *start* on, keeping every run's settings."""
        runs, at = [], 0
        for r in self._runs:
            end = at + len(r.text)
            if end > start:
                runs.append(r if start <= at else r.with_text(r.text[start - at:]))
            at = end
        return FormattedString._of(runs)

    def lines(self) -> list[list[tuple[str, int | None]]]:
        """Split the text at every new line.

        funground uses it when it draws text. You do not need to call it.

        Returns:
            a list of lines. Each line is a list of (text, run index) pieces.

        See also: wrap
        """
        return self.wrap(None)[0]

    def wrap(self, fits) -> tuple[list[list[tuple[str, int | None]]], list[int]]:
        """Break the text into lines that fit, at spaces.

        funground uses it when it draws text in a box. You do not need to call it. A word that does not fit
        in the rest of the line is broken at a soft hyphen (U+00AD), if it has one that lets the first part
        and a hyphen fit; the hyphen is in the look of the run that the soft hyphen is in. A word that is
        wider than the box is broken between letters. A blank line keeps one empty piece, so that it still
        has a height.

        Arguments:
            fits: a function that takes a candidate line, a list of (text, run index) pieces, and says whether it is narrow enough. None means no wrapping, only new lines.

        Returns:
            (lines, starts). lines is a list of lines, each a list of (text, run index) pieces. starts[i] is the character where line i begins.

        See also: lines
        """
        text, owner = self._flat()
        lines: list[list[tuple[str, int | None]]] = []
        starts: list[int] = []

        def pieces(idxs: list[int], hyphen: int | None = None) -> list[tuple[str, int | None]]:
            """The pieces of the characters *idxs*; with *hyphen*, a hyphen after them in the run of the
            soft hyphen at that index (T23)."""
            chars = [(text[i], owner[i]) for i in idxs]
            if hyphen is not None:
                chars.append(("-", owner[hyphen]))
            out: list[tuple[str, int | None]] = []
            for char, run in chars:
                if out and out[-1][1] == run:
                    out[-1] = (out[-1][0] + char, run)
                else:
                    out.append((char, run))
            return out

        def emit(idxs: list[int], start: int, blank_run: int | None = None, hyphen: int | None = None) -> None:
            lines.append(pieces(idxs, hyphen) if idxs else [("", blank_run)])
            starts.append(start)

        def blank_owner(offset: int, length: int) -> int | None:
            for i in (offset + length, offset - 1):     # the newline that ends it, else the one before it
                if 0 <= i < len(owner):
                    return owner[i]
            return None

        offset = 0
        for paragraph in text.split("\n"):
            if fits is None:
                idxs = list(range(offset, offset + len(paragraph)))
                emit(idxs, offset, blank_owner(offset, len(paragraph)))
                offset += len(paragraph) + 1
                continue
            words: list[tuple[list[int], int]] = []      # (letters, the first space before the word)
            start: int | None = None
            prev_end = 0

            def line_of(ws) -> list[int]:
                out: list[int] = []
                for n, (letters, gap) in enumerate(ws):
                    if n:
                        out.append(gap)
                    out.extend(letters)
                return out

            for m in re.finditer(r"[^ ]+", paragraph):
                at = offset + m.start()
                letters, gap = list(range(at, offset + m.end())), offset + prev_end
                prev_end = m.end()
                while not fits(pieces(line_of(words + [(letters, gap)]))):
                    first = start if words else letters[0]
                    cut = next((i for i in soft_hyphen_cuts("".join(text[j] for j in letters))
                                if fits(pieces(line_of(words + [(letters[:i], gap)]), letters[i]))), None)
                    if cut is not None:                            # a soft hyphen: break there (T23)
                        emit(line_of(words + [(letters[:cut], gap)]), first, hyphen=letters[cut])
                        letters = letters[cut + 1:]
                        words, start = [], None
                    elif words:                                    # the word goes to the next line
                        emit(line_of(words), first)
                        words, start = [], None
                    elif len(letters) > 1:                         # a word wider than the box
                        cut = len(letters) - 1
                        while cut > 1 and not fits(pieces(letters[:cut])):
                            cut -= 1
                        emit(letters[:cut], letters[0])
                        letters = letters[cut:]
                    else:
                        break
                words.append((letters, gap))
                start = letters[0] if start is None else start
            if words:
                emit(line_of(words), start)
            else:
                emit([], offset if start is None else start, blank_owner(offset, len(paragraph)))
            offset += len(paragraph) + 1
        return lines, starts
