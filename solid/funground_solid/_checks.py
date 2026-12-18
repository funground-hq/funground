"""Print checks: will this solid print on this printer, in this material? (FS-S-011, cards FAB-19 and FAB-5.)

``solid.check(s, printer, material)`` gives one sentence per check, each an ADR-P3 Explanation:

    result      the check ran and the part passed: "fits the bed: 60 x 24 x 6 mm on a 250 x 210 x 220 mm bed"
    diagnostic  the check ran and a limit was broken: the number, the limit, and where the limit comes from
    unknown     the check did not run, said instead of left out, so a pass is never claimed for it (SOL-13)

Every number in a sentence is in its ``values``, rounded as shown. ``save(path, printer=...)`` runs the same checks
and warns about each diagnostic before it writes the file; it still writes it, because the learner decides.
"""
from __future__ import annotations

import math

from . import _model as m
from . import _printers
from ._honest import Explanation, Value


def sig(x: float, figures: int = 3) -> str:
    """A number as a learner reads it: three significant figures, no trailing zeros, no exponent."""
    x = float(x)
    if x == 0 or not math.isfinite(x):
        return "0" if x == 0 else str(x)
    decimals = max(figures - 1 - math.floor(math.log10(abs(x))), 0)
    text = f"{round(x, decimals):.{decimals}f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def _mm(name: str, x: float, source: str | None = None) -> tuple[str, Value]:
    text = sig(x)
    return text, Value(name, float(text), "mm", source, si=float(text) / 1000)


def _box(name: str, size, source: str | None = None) -> tuple[str, list[Value]]:
    parts = [_mm(f"{name}.{axis}", x, source) for axis, x in zip(("width", "depth", "height"), size)]
    return " x ".join(text for text, _ in parts), [v for _, v in parts]


class PrintCheck:
    """What solid.check() found: one sentence per check. Print it to read them all.

    lines: every sentence, in order (ADR-P3 Explanations: kind, text, values).
    problems: the diagnostics, the limits the part breaks.
    unknowns: the checks that did not run.
    ok: True when no check found a problem. It does not mean the unknowns passed.
    """

    def __init__(self, printer, material, lines) -> None:
        self.printer = printer
        self.material = material
        self.lines = tuple(lines)

    @property
    def problems(self) -> tuple[Explanation, ...]:
        return tuple(line for line in self.lines if line.kind == "diagnostic")

    @property
    def unknowns(self) -> tuple[Explanation, ...]:
        return tuple(line for line in self.lines if line.kind == "unknown")

    @property
    def ok(self) -> bool:
        return not self.problems

    def __iter__(self):
        return iter(self.lines)

    def __str__(self) -> str:
        mark = {"result": "ok", "diagnostic": "PROBLEM", "unknown": "not checked", "engine failure": "FAILED"}
        head = f"on {self.printer.name}, in {self.material.name}:"
        return "\n".join([head] + [f"  {mark[line.kind]:<11} {line.text}" for line in self.lines])

    def __repr__(self) -> str:
        return (f"<PrintCheck {self.printer.name}, {self.material.name}: {len(self.problems)} problem(s), "
                f"{len(self.unknowns)} not checked>")


def _fits_the_bed(size, printer) -> Explanation:
    """The part's box against the bed's, as placed, then turned a quarter turn on the bed."""
    part_text, part = _box("part", size)
    bed_text, bed = _box("bed", printer.bed, printer.source)
    w, d, h = size
    bw, bd, bh = printer.bed
    if h > bh:
        h_text, h_value = _mm("part.height", h)
        bh_text, bh_value = _mm("bed.height", bh, printer.source)
        return Explanation("diagnostic", f"too tall for the printer: {h_text} mm tall, and {printer.name} prints "
                           f"up to {bh_text} mm ({printer.said}). Lay it on its side, or cut it in two",
                           [h_value, bh_value], subject="fits the bed")
    if w <= bw and d <= bd:
        return Explanation("result", f"fits the bed: {part_text} mm on a {bed_text} mm bed",
                           part + bed, subject="fits the bed")
    if d <= bw and w <= bd:
        return Explanation("result", f"fits the bed turned a quarter turn: {part_text} mm on a {bed_text} mm bed "
                           "(the slicer can turn it, or use .rotate(z=90))", part + bed + [Value("turn", 90, "°")],
                           subject="fits the bed")
    return Explanation("diagnostic", f"too big for the bed: {part_text} mm, and {printer.name}'s bed is {bed_text} mm "
                       f"({printer.said}). Make it smaller with .scale(), or print it in parts",
                       part + bed, subject="fits the bed")


def _material(printer, material) -> list[Explanation]:
    """Whether the printer gets hot enough for the material, and whether the material needs a closed case."""
    lines = []
    low, high = material.nozzle
    if printer.nozzle_max is None:
        lines.append(Explanation("unknown", f"not known whether {printer.name} reaches the {sig(low)} to {sig(high)} °C "
                                 f"{material.name} needs ({material.source}): give solid.printer() its nozzle_max",
                                 [Value("material.nozzle.low", low, "°C", material.source),
                                  Value("material.nozzle.high", high, "°C", material.source)], subject="material"))
    elif printer.nozzle_max < low:
        lines.append(Explanation("diagnostic", f"{material.name} prints at {sig(low)} to {sig(high)} °C "
                                 f"({material.source}), and {printer.name}'s nozzle reaches {sig(printer.nozzle_max)} °C "
                                 f"({printer.said})",
                                 [Value("material.nozzle.low", low, "°C", material.source),
                                  Value("material.nozzle.high", high, "°C", material.source),
                                  Value("printer.nozzle_max", printer.nozzle_max, "°C", printer.source)],
                                 subject="material"))
    else:
        lines.append(Explanation("result", f"{printer.name}'s nozzle reaches {sig(printer.nozzle_max)} °C ({printer.said}); "
                                 f"{material.name} prints at {sig(low)} to {sig(high)} °C ({material.source})",
                                 [Value("printer.nozzle_max", printer.nozzle_max, "°C", printer.source),
                                  Value("material.nozzle.low", low, "°C", material.source),
                                  Value("material.nozzle.high", high, "°C", material.source)], subject="material"))
    if material.needs_enclosure and printer.enclosed is False:
        lines.append(Explanation("diagnostic", f"{material.name} cools unevenly in open air and tends to warp or crack "
                                 f"({material.source}); {printer.name} has no closed case. PLA or PETG print well "
                                 "in the open", subject="material"))
    elif material.needs_enclosure and printer.enclosed is None:
        lines.append(Explanation("unknown", f"{material.name} needs a closed printer to keep warm ({material.source}); "
                                 f"not known whether {printer.name} has one", subject="material"))
    return lines


# Checks a later story makes real; until then each is said as not checked (SOL-13), never as passed.
OVERHANG = 45      # degrees past upright a face may lean before it needs support: the usual rule for FDM printers


def _overhangs(solid, size) -> Explanation:
    """Faces that lean out over nothing more than OVERHANG degrees past upright, and are not on the bed, measured
    by _orient.measure; and whether another side would need less support (FS-S-015)."""
    from . import _engine, _orient
    found = _orient.measure(*_engine.arrays(solid))
    limit_value = Value("overhang.max", OVERHANG, "°", "the usual rule for FDM printers")
    if not found["overhang"]:
        return Explanation("result", f"no face leans out more than {OVERHANG}° past upright, except on the bed: "
                           "it prints without supports", [limit_value], subject="overhangs")
    _, better, _ = _orient.best(solid)
    area_text = sig(found["overhang"])
    worst_text = sig(found["worst"], 2)
    low_text, low_value = _mm("height.low", found["low"])
    high_text, high_value = _mm("height.high", found["high"])
    flat = " (90° is a flat ceiling)" if float(worst_text) >= 89 else ""
    where = f"at {low_text} mm up" if low_text == high_text else f"between {low_text} and {high_text} mm up"
    values = [limit_value, Value("area", float(area_text), "mm²", si=float(area_text) / 1e6),
              Value("worst", float(worst_text), "°"), Value("flat", 90, "°"), low_value, high_value]
    advice = "unless the slicer can bridge them, or turn the part so they face up"
    if better["overhang"] < found["overhang"] - max(1.0, 0.01 * found["overhang"]):
        if better["overhang"]:
            better_text = sig(better["overhang"])
            values.append(Value("area.best_side", float(better_text), "mm²", si=float(better_text) / 1e6))
            advice = (f"unless the slicer can bridge them. On its best side it needs {better_text} mm² of supports "
                      "instead: .lay_flat() turns it")
        else:
            advice = "unless the slicer can bridge them. On another side it needs none: .lay_flat() turns it"
    else:
        advice = "unless the slicer can bridge them: no other side needs less, so supports needed"
    return Explanation("diagnostic", f"{area_text} mm² of faces lean out more than {OVERHANG}° past upright, up to "
                       f"{worst_text}°{flat}, {where}: they need supports, {advice}", values, subject="overhangs")


def _thin_walls(solid, printer, size) -> Explanation:
    """Walls thinner than two nozzle widths, found by slicing the solid three ways (_engine.thin_spots)."""
    from . import _engine
    limit = 2 * printer.nozzle
    wall_text, wall = _mm("wall.min", limit, f"two widths of {printer.name}'s nozzle")
    nozzle_text, nozzle = _mm("nozzle", printer.nozzle, printer.source)
    spots, step = _engine.thin_spots(solid, limit)  # 150 slices each way, at least 0.2 mm apart
    step_text, step_value = _mm("step", step)
    if not spots:
        return Explanation("result", f"no wall thinner than {wall_text} mm (two widths of a {nozzle_text} mm "
                           f"nozzle), slicing it up, across and along, at most {step_text} mm apart",
                           [wall, nozzle, step_value], subject="thin walls")
    picks = spots[:: max(1, len(spots) // 12)][:12]  # a spread of the slices, to keep the measuring quick
    thinnest = min(_engine.narrowest(solid, axis, h, limit) for _, axis, h in picks)
    low = min(box[4] for box, _, _ in spots)
    high = max(box[5] for box, _, _ in spots)
    bottom = _engine.bounds(solid)[2]
    thin_text = sig(thinnest, 2)
    low_text, low_value = _mm("height.low", max(low - bottom, 0))
    high_text, high_value = _mm("height.high", min(high - bottom, size[2]))
    return Explanation("diagnostic", f"walls thinner than {wall_text} mm (two widths of a {nozzle_text} mm nozzle): "
                       f"the thinnest is about {thin_text} mm, between {low_text} and {high_text} mm up. Thicken "
                       "them, or they print weak or not at all",
                       [wall, nozzle, Value("thinnest", float(thin_text), "mm", si=float(thin_text) / 1000),
                        low_value, high_value], subject="thin walls")


ALWAYS_UNKNOWN = ("how the slicer fills it, bridges, and whether the first layer sticks: the slicer's preview "
                  "shows these")


def not_checked_without_printer() -> list[Explanation]:
    """What save() says when no printer was given: the checks that need one did not run (SOL-13)."""
    return [Explanation("unknown", "whether it fits the bed, whether its walls are thick enough for the nozzle, and "
                        "whether it overhangs: give save() a printer=, or call solid.check() first",
                        subject="the print checks"),
            Explanation("unknown", ALWAYS_UNKNOWN, subject="the slicer")]


def check(solid: m.Solid, printer=None, material: str = "PLA") -> PrintCheck:
    """Each print check's sentence for *solid* on *printer* in *material*."""
    from . import _engine
    if not isinstance(solid, m.Solid):
        raise TypeError(f"check() needs a solid, not {type(solid).__name__}")
    p = printer if isinstance(printer, _printers.Printer) else _printers.printer(printer)
    mat = material if isinstance(material, _printers.Material) else _printers.material(material)
    if not _engine.is_printable(solid):
        raise ValueError("this solid is empty, so there is nothing to print. "
                         "Check that a cut (-) did not remove everything")
    x0, y0, z0, x1, y1, z1 = _engine.bounds(solid)
    size = (x1 - x0, y1 - y0, z1 - z0)
    lines = [_fits_the_bed(size, p), _thin_walls(solid, p, size), _overhangs(solid, size)]
    lines += _material(p, mat)
    lines.append(Explanation("unknown", ALWAYS_UNKNOWN, subject="the slicer"))
    return PrintCheck(p, mat, lines)
