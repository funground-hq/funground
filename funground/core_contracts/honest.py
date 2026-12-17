"""The honest model (ADR-P3): what a build tells a learner, and how far to trust it.

> Everything a learner is told comes from a computed value or a stated model. When something is not known, it is
> said to be unknown.

::

    Value          a number quoted in a sentence, as the sentence shows it (``Value("radius", 20, "mm")``)
    Assumption     one line of what a model leaves out: about (model, view, collision, print), label, text, values
    Explanation    one sentence for a learner: a result, a diagnostic, an engine failure or an unknown
    worst(labels)  a composite takes its worst part's label
    traceable(x)   the numbers in x's text that no value accounts for (empty is good, § 4)

The one shared module of ADR-P3 § 5 (C1): internal, not on ``f``, and it imports nothing outside Python's standard
library. Circuits, physics and solids import it; each keeps its own wording helpers. Until now physics
(``funground_physics.honest``) and solids (``funground_solid._honest``) had stand-in copies with these names and
fields; this module is physics' copy without its physics-only helpers, so each swap is one import.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass

LABELS = ("ideal", "simplified", "typical", "datasheet")            # § 1: closed, per object
ABOUTS = ("model", "view", "collision", "print")                    # § 3: what a line is about
KINDS = ("result", "diagnostic", "engine failure", "unknown")       # § 2: four kinds of sentence
DEFAULT_SOURCE = "funground's default"                             # the source of a typical default (§ 6)

# A composite's label is its worst part's. `typical` and `datasheet` say where numbers come from; `simplified` says an
# effect is left out, which matters more to a learner, so it wins.
_WORST = {"ideal": 0, "datasheet": 1, "typical": 2, "simplified": 3}


@dataclass(frozen=True)
class Value:
    """A number quoted in a sentence: its name, the value and unit as the text shows them, where it came from."""
    name: str
    value: float
    unit: str = ""
    source: str | None = None       # "funground's default", "a common 1/4 W resistor", a datasheet...
    si: float | None = None         # the same number in SI, for tools; the traceability test never reads it (§ 6 P3)


@dataclass(frozen=True)
class Assumption:
    """One line of what a model leaves out (§ 3). ``subject`` names the object it is about ("world", a part)."""
    about: str
    label: str
    text: str
    values: tuple[Value, ...] = ()
    subject: str = ""

    def __post_init__(self) -> None:
        if self.about not in ABOUTS:
            raise ValueError(f"an assumption's about is one of {ABOUTS} (it is {self.about!r})")
        if self.label not in LABELS:
            raise ValueError(f"an assumption's label is one of {LABELS} (it is {self.label!r})")
        object.__setattr__(self, "values", tuple(self.values))

    def __str__(self) -> str:
        return f"{self.subject}: {self.text}" if self.subject else self.text


@dataclass(frozen=True)
class Explanation:
    """One sentence for a learner (§ 2): a result, a diagnostic, an engine failure or an unknown."""
    kind: str
    text: str
    values: tuple[Value, ...] = ()
    subject: str = ""
    step: int | None = None         # the step it was found at, for problems found while running
    status: str | None = None       # an engine failure's own status, such as "mjWARN_BADQACC" (§ 2)

    def __post_init__(self) -> None:
        if self.kind not in KINDS:
            raise ValueError(f"an explanation's kind is one of {KINDS} (it is {self.kind!r})")
        object.__setattr__(self, "values", tuple(self.values))

    def __str__(self) -> str:
        return f"{self.subject}: {self.text}" if self.subject else self.text


def worst(labels) -> str:
    """The worst of some labels ("ideal" for none)."""
    labels = list(labels)
    for label in labels:
        if label not in _WORST:
            raise ValueError(f"a label is one of {LABELS} (it is {label!r})")
    return max(labels, key=_WORST.__getitem__, default="ideal")


def sig(x: float, figures: int = 3) -> str:
    """A number as a learner reads it: three significant figures, no trailing zeros, no exponent."""
    x = float(x)
    if x == 0 or not math.isfinite(x):
        return "0" if x == 0 else str(x)
    decimals = max(figures - 1 - math.floor(math.log10(abs(x))), 0)
    text = f"{round(x, decimals):.{decimals}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text


_NUMBER = re.compile(r"(?<![\w.#])-?\d+(?:,\d{3})*(?:\.\d+)?")
_QUOTED = re.compile(r'"[^"]*"')


def traceable(item: Assumption | Explanation) -> list[str]:
    """The numbers in the text that no value accounts for, rounded as shown (§ 4). Empty is good.

    Numbers inside names ("mjWARN_BADQACC", "R1", "box #3") are not counted: only numbers standing alone. Nor are
    numbers inside double quotes: those are an engine's own words, quoted as it gave them."""
    missing = []
    for match in _NUMBER.finditer(_QUOTED.sub("", item.text)):
        shown = match.group().replace(",", "")
        decimals = len(shown.split(".")[1]) if "." in shown else 0
        number = float(shown)
        if not any(_shows(v.value, number, decimals) for v in item.values):
            missing.append(match.group())
    return missing


def assert_traceable(items) -> None:
    """ADR-P3 § 4's test, shared by every build: raise AssertionError naming each line with an untraced number."""
    problems = [f"{item!s} -> {missing}" for item in items if (missing := traceable(item))]
    if problems:
        raise AssertionError("numbers with no value behind them (ADR-P3 § 4):\n  " + "\n  ".join(problems))


def _shows(value: float, number: float, decimals: int) -> bool:
    if round(float(value), decimals) == number:
        return True
    return sig(value) == (f"{number:.{decimals}f}" if decimals else str(int(number)))
