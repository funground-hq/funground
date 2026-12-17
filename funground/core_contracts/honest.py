"""The honest model (ADR-014, called ADR-P3 in the drafts; PLT-9): what every build tells a learner, and how.

    Everything a learner is told comes from a computed value or a stated model. When something is not known, it is
    said to be unknown.

::

    Assumption(about="model", label="simplified",                      a line: how the model is not the real thing
               text="a round side of radius 20 mm is 64 flat faces: at most 0.0241 mm inside the circle",
               values=[Value("radius", 20, "mm"), Value("sides", 64), Value("gap", 0.0241, "mm")])

    Explanation(kind="diagnostic",                                      a sentence: a result, a limit broken, an
                text="R1 turns 4.6 W into heat, more than its 0.25 W rating.", engine's failure, or an unknown
                values=[Value("R1.watts", 4.6, "W"),
                        Value("R1.rating.max_power", 0.25, "W", source="a common 1/4 W resistor")])

    untraced(line) == []                                                every number in the text is in its values

Three closed lists (ADR-014 §§ 1-3): four ``LABELS`` (how true a model is), four ``KINDS`` of sentence, four
``ABOUTS`` (what a line is about). Each build imports this module; none adds a word to a list.

The fields are the union of the two builds' stand-ins, solids' ``funground_solid/_honest.py`` and physics'
``funground_physics/honest.py`` (physics' is the larger: ``subject``, and an ``Explanation``'s ``step`` and
``status``), with the same names, order and defaults, so either build can import this module in place of its own.

Internal (C1): not on ``f``; pure Python; imports no engine.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

LABELS = ("ideal", "simplified", "typical", "datasheet")             # § 1: how true a model is, per object
ABOUTS = ("model", "view", "collision", "print")                     # § 3: what an assumption line is about
KINDS = ("result", "diagnostic", "engine failure", "unknown")        # § 2: the four kinds of sentence


@dataclass(frozen=True)
class Value:
    """A number quoted in a sentence: its name, and its value and unit **as the text shows them** (mm, cm, km/h, °).

    ``source`` says where a limit or a model number comes from (a datasheet, "funground's default"). ``si`` is the
    same number in SI units, for tools and clock links; the traceability test never reads it (ADR-014 § 6, P3)."""
    name: str
    value: float
    unit: str = ""
    source: str | None = None
    si: float | None = None


@dataclass(frozen=True)
class Assumption:
    """One line of what a model leaves out (§ 3): ``about`` what (``ABOUTS``), the model's ``label`` (``LABELS``),
    the sentence, the numbers in it, and the ``subject`` it is about (a part, a body, a solid). A ``view`` line never
    changes a label: the label is the model's."""
    about: str
    label: str
    text: str
    values: tuple[Value, ...] = ()
    subject: str = ""

    def __post_init__(self) -> None:
        if self.about not in ABOUTS:
            raise ValueError(f"about is one of {ABOUTS}")
        if self.label not in LABELS:
            raise ValueError(f"label is one of {LABELS}")
        object.__setattr__(self, "values", tuple(self.values))

    def __str__(self) -> str:
        return f"{self.subject}: {self.text}" if self.subject else self.text


@dataclass(frozen=True)
class Explanation:
    """One sentence for a learner (§ 2): a ``result`` (a solved value), a ``diagnostic`` (a limit broken, with the
    limit's source), an ``engine failure`` (what the engine could not do, with its own ``status``; never a guessed
    cause) or an ``unknown`` (something nobody gave or checks, and what would make it known). ``step`` is the step it
    happened at, for a build that steps in time."""
    kind: str
    text: str
    values: tuple[Value, ...] = ()
    subject: str = ""
    step: int | None = None
    status: str | None = None

    def __post_init__(self) -> None:
        if self.kind not in KINDS:
            raise ValueError(f"kind is one of {KINDS}")
        object.__setattr__(self, "values", tuple(self.values))

    def __str__(self) -> str:
        return f"{self.subject}: {self.text}" if self.subject else self.text


# --- the test every capability runs (§ 4) ---------------------------------------------------------------------------

# A number in running text: not glued to a letter or digit before it (so R1, A0, D13, PLA's "3D" are names, not
# numbers), with an optional sign, thousands commas and decimals.
_NUMBER = re.compile(r"(?<![\w.#])[-−]?\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\w])|(?<![\w.#])[-−]?\d+(?:\.\d+)?(?![\w])")
_QUOTED = re.compile(r'"[^"]*"|“[^”]*”')                # an engine's own words, quoted (ADR-014 § 2)


def numbers_in(text: str) -> list[str]:
    """The numbers in ``text`` as written: ``"4.6"``, ``"1,000"``, ``"-3"``. A number glued to a letter (R1, 3D) or
    after ``#`` (box #47) is a name, and a fraction such as 1/4 is two numbers."""
    return [m.group(0).replace("−", "-") for m in _NUMBER.finditer(text)]


def _shown(value: float, token: str) -> bool:
    """Whether ``value``, rounded as ``token`` shows it (as many decimals), is ``token``."""
    plain = token.replace(",", "")
    decimals = len(plain.split(".")[1]) if "." in plain else 0
    try:
        return round(float(value), decimals) == float(plain)
    except (TypeError, ValueError):
        return False


def untraced(line) -> list[str]:
    """The numbers in ``line``'s text that none of its ``values`` shows (ADR-014 § 4): ``[]`` is honest.

    Duck-typed: ``line`` is anything with ``text`` and ``values`` (an ``Assumption``, an ``Explanation``, or a build's
    own stand-in). A value traces a number when, rounded to the decimals the text shows, it is that number. Numbers in
    the ``subject`` and in a value's ``source`` are names and citations, not claims, so they need no value. Neither
    do numbers inside double quotes: those are an engine's own words, quoted as it gave them (an engine failure,
    ADR-014 § 2), such as "at least 4 vertices required ... id 0"."""
    values = list(getattr(line, "values", ()) or ())
    quoted = " ".join([getattr(line, "subject", "") or ""] + [v.source for v in values if getattr(v, "source", None)])
    cited = set(numbers_in(quoted))
    return [token for token in numbers_in(_QUOTED.sub(" ", line.text))
            if token not in cited and not any(_shown(v.value, token) for v in values)]
