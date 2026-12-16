"""Printers and materials, chosen by name (FS-S-011, card FAB-19).

A short table, not a database: the printers a school, a library or a maker space is likely to have, and the
materials a learner is likely to load. Each number is labelled as the honest model asks (ADR-P3). A printer's
size and temperatures are its maker's published figures as remembered, not yet checked against the makers' pages,
so they are ``typical`` and every sentence quoting them says "check yours"; once checked they can become
``datasheet``. A material's temperatures and density are typical of a common spool, and a learner's own spool may
say otherwise on its label.

A printer that is not in the table is given by its numbers: ``solid.printer(bed=(220, 220, 250), nozzle=0.4)``.
Its temperatures are then not known, and the material check says so instead of guessing.
"""
from __future__ import annotations

import difflib
from dataclasses import dataclass

MAKER = "the maker's published figure, not yet checked (FS-S-011)"
SPOOL = "a common spool"
DEFAULT = "funground's default"


@dataclass(frozen=True)
class Printer:
    """A 3D printer: how big a part it can print, its nozzle, and how hot it gets.

    bed: (width, depth, height) in mm, the largest box a part can fill.
    nozzle: the nozzle's width in mm; a wall thinner than two nozzle widths prints weak or not at all.
    nozzle_max, bed_max: the hottest the nozzle and the bed can get, in °C (None when not known).
    enclosed: True when the printer has a closed case, which some materials need to keep warm.
    source: where the numbers come from.
    label: the honest-model label of the numbers: "typical" until checked against the maker's page.
    """
    name: str
    bed: tuple[float, float, float]
    nozzle: float = 0.4
    nozzle_max: float | None = None
    bed_max: float | None = None
    enclosed: bool | None = None
    source: str = MAKER
    label: str = "typical"

    @property
    def said(self) -> str:
        """Where the numbers come from, as a sentence says it."""
        return "typical for this printer, not yet checked: check yours" if self.source == MAKER else self.source

    def __str__(self) -> str:
        w, d, h = (f"{x:g}" for x in self.bed)
        return f"{self.name}: a {w} x {d} x {h} mm bed, a {self.nozzle:g} mm nozzle"


@dataclass(frozen=True)
class Material:
    """A printing material: the temperatures it prints at, whether it needs a closed printer, and its density."""
    name: str
    nozzle: tuple[float, float]         # °C, lowest and highest
    bed: tuple[float, float]            # °C
    needs_enclosure: bool
    density: float                      # g/cm³
    source: str = SPOOL


_PRINTERS = (
    Printer("Prusa MK4", (250, 210, 220), 0.4, 290, 120, False),
    Printer("Prusa MINI+", (180, 180, 180), 0.4, 280, 100, False),
    Printer("Bambu Lab A1 mini", (180, 180, 180), 0.4, 300, 80, False),
    Printer("Bambu Lab A1", (256, 256, 256), 0.4, 300, 100, False),
    Printer("Bambu Lab P1S", (256, 256, 256), 0.4, 300, 100, True),
    Printer("Creality Ender-3 V3 SE", (220, 220, 250), 0.4, 260, 100, False),
    Printer("a typical printer", (220, 220, 250), 0.4, 260, 100, False, DEFAULT),
)

_MATERIALS = (
    Material("PLA", (190, 220), (50, 60), False, 1.24),
    Material("PETG", (230, 250), (70, 85), False, 1.27),
    Material("ABS", (240, 260), (90, 110), True, 1.04),
    Material("ASA", (240, 260), (90, 110), True, 1.07),
    Material("TPU", (210, 230), (40, 60), False, 1.21),
)


def _key(name: str) -> str:
    return "".join(ch for ch in name.lower() if ch.isalnum())


def _find(name, table, what: str):
    if not isinstance(name, str):
        raise TypeError(f"a {what} is chosen by its name, as a string, not {type(name).__name__}")
    for item in table:
        if _key(item.name) == _key(name):
            return item
    names = [item.name for item in table]
    close = difflib.get_close_matches(name, names, n=1, cutoff=0.5)
    hint = f" Did you mean {close[0]!r}?" if close else ""
    raise ValueError(f"funground does not know the {what} {name!r}.{hint} It knows: {', '.join(names)}")


def printers() -> tuple[str, ...]:
    """The names of the printers funground knows, for solid.printer()."""
    return tuple(p.name for p in _PRINTERS)


def materials() -> tuple[str, ...]:
    """The names of the materials funground knows."""
    return tuple(m.name for m in _MATERIALS)


def material(name: str) -> Material:
    return _find(name, _MATERIALS, "material")


def printer(name: str | None = None, *, bed=None, nozzle: float = 0.4, nozzle_max: float | None = None,
            bed_max: float | None = None, enclosed: bool | None = None) -> Printer:
    """A printer by its name (solid.printers() lists them), or your own by its bed size and nozzle."""
    own = (bed, nozzle_max, bed_max, enclosed)
    if name is not None and any(x is not None for x in own):
        raise TypeError("give a printer's name, or your own printer's numbers, not both")
    if name is not None:
        return _find(name, _PRINTERS, "printer")
    if bed is None:
        if any(x is not None for x in own[1:]):
            raise TypeError("your own printer needs its bed size too: bed=(width, depth, height) in mm")
        return _PRINTERS[-1]
    try:
        w, d, h = (float(x) for x in bed)
    except (TypeError, ValueError):
        raise ValueError("bed is three numbers in mm: (width, depth, height)") from None
    if min(w, d, h) <= 0 or nozzle <= 0:
        raise ValueError("a printer's bed and nozzle must be bigger than 0 mm")
    return Printer("your printer", (w, d, h), float(nozzle), nozzle_max, bed_max, enclosed, "your own numbers")
