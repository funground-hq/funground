"""The honest model's lines (core's ADR-P3 §2 and §3): the mesh's approximations and the print checks' sentences.

An ``Assumption`` is one line of how the mesh is not the asked-for shape: its sentence (``text``), the numbers in
that sentence (``values``, each as the text shows it, with its unit), its ``label`` and what it is ``about``.
``str(line)`` is the sentence, so anything that prints a line prints what it printed before.

These types stand in for core's module (ADR-P3 §5: one module that imports no engine), which does not exist yet.
They have the names and fields physics' stand-in has (``funground_physics/honest.py``), so a physics world keeps a
solid's values, label and ``about``, and when core's module arrives both libraries import it instead.
"""
from __future__ import annotations

from dataclasses import dataclass

LABELS = ("ideal", "simplified", "typical", "datasheet")
ABOUTS = ("model", "view", "collision", "print")
KINDS = ("result", "diagnostic", "engine failure", "unknown")


@dataclass(frozen=True)
class Value:
    """A number quoted in a line: its name, and its value and unit as the text shows them."""
    name: str
    value: float
    unit: str = ""
    source: str | None = None
    si: float | None = None         # the same number in SI units (metres), for tools


@dataclass(frozen=True)
class Assumption:
    """One line of what the mesh leaves out (ADR-P3 §3): its sentence, the sentence's numbers, label and subject."""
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
    """One sentence for a learner (ADR-P3 §2): a result, a diagnostic (a limit broken, with the limit's source), an
    engine failure, or an unknown (something not checked, said instead of left out)."""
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
