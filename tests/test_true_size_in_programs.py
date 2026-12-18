"""Files open at true size in real programs: a slicer, a cutter's drawing program, a print shop's PDF tools (FS-S-020,
card FAB-3).

Each file is made as a learner would make it, opened by the program's own command line, and measured there:

- **Slicer** (funground-solid): a 3MF and an STL in PrusaSlicer and in Slic3r, by their ``--info``.
- **Cutter**: a DXF through Inkscape's own DXF importer (``dxf_input.py``, the code Inkscape runs when it opens a
  DXF), then measured by Inkscape. Opened straight from the command line, Inkscape waits for its import dialog, so
  the importer is run as Inkscape would run it.
- **Print shop**: a PDF with bleed and crop marks, by Poppler's ``pdfinfo`` (its page boxes) and Ghostscript (the
  drawing's bounding box, and a 600 dpi raster as a print shop's RIP makes one).

None of these programs is a dependency, so each test is skipped where its program is not installed. On Ubuntu 24.04:
``apt install prusa-slicer slic3r inkscape python3-cssselect python3-lxml python3-numpy xvfb ghostscript
poppler-utils``. CI does not install them. Results and versions: docs/qa/True_Size_In_Programs.md.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import funground as f
from funground import api

POINTS_PER_MM = 72 / 25.4
INKSCAPE_EXTENSIONS = Path("/usr/share/inkscape/extensions")
SYSTEM_PYTHON = "/usr/bin/python3"           # the Python Inkscape's extensions run on, with inkex's modules


def _needs(*programs):
    missing = [p for p in programs if shutil.which(p) is None]
    return pytest.mark.skipif(bool(missing), reason=f"not installed: {', '.join(missing)}")


def _run(args, cwd=None, timeout=300):
    done = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    assert done.returncode == 0, (done.stdout + done.stderr)[-2000:]
    return done.stdout


def _script():
    """A fresh headless canvas for each file."""
    os.environ["FUNGROUND_HEADLESS"] = "1"
    api.use_sketch(None)


# -- a slicer ----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("slicer", ["prusa-slicer", "slic3r"])
@pytest.mark.parametrize("ending", [".3mf", ".stl"])
def test_a_solid_opens_at_true_size_in_a_slicer(slicer, ending, tmp_path):
    if shutil.which(slicer) is None:
        pytest.skip(f"not installed: {slicer}")
    solid = pytest.importorskip("funground_solid")
    part = solid.box(40, 20, 10) + solid.cylinder(15, 10).translate(20, 10, 10)     # 40 x 20 x 25 mm
    part.save(tmp_path / f"part{ending}")
    info = _run([slicer, "--info", f"part{ending}"], cwd=tmp_path)
    size = tuple(float(re.search(rf"^{k} = ([\d.]+)", info, re.M).group(1)) for k in ("size_x", "size_y", "size_z"))
    assert size == pytest.approx((40, 20, 25), abs=1e-3)


# -- a cutter's drawing program ----------------------------------------------------------------------------------

def _cut_sheet(path):
    _script()
    f.size(f.mm(160), f.mm(100))
    f.no_fill()
    f.stroke("red")
    f.rect(f.mm(20), f.mm(20), f.mm(100), f.mm(50))         # cut: a 100 x 50 mm rectangle
    f.stroke("blue")
    f.circle(f.mm(140), f.mm(45), f.mm(20))                  # engrave: a circle 20 mm across
    f.save(str(path))


@_needs("inkscape", "xvfb-run")
@pytest.mark.parametrize("scale", ["file", "manual"])        # "Read from file", and the dialog's default, 1.0
def test_a_dxf_opens_at_true_size_in_inkscape(scale, tmp_path):
    if not (INKSCAPE_EXTENSIONS / "dxf_input.py").exists() or not Path(SYSTEM_PYTHON).exists():
        pytest.skip("Inkscape's DXF importer is not installed")
    _cut_sheet(tmp_path / "sheet.dxf")
    svg = _run([SYSTEM_PYTHON, "dxf_input.py", f"--scalemethod={scale}", str(tmp_path / "sheet.dxf")],
               cwd=INKSCAPE_EXTENSIONS)
    (tmp_path / "sheet.svg").write_text(svg, encoding="utf-8")
    query = _run(["xvfb-run", "-a", "inkscape", "--query-all", "sheet.svg"], cwd=tmp_path)
    sizes = {}
    for line in query.splitlines():
        parts = line.split(",")
        if len(parts) == 5 and parts[0].startswith("path"):
            sizes[parts[0]] = (float(parts[3]) * 25.4 / 96, float(parts[4]) * 25.4 / 96)
    line_width = 25.4 / 96                                    # Inkscape draws an imported line 1 px wide: its box is
    measured = sorted((round(w - line_width, 3), round(h - line_width, 3)) for w, h in sizes.values())  # that much bigger
    assert measured == [(20, 20), (100, 50)]


# -- a print shop's PDF tools ------------------------------------------------------------------------------------

def _poster(path, **save):
    _script()
    f.size("A4")
    f.background("white")
    f.no_stroke()
    f.fill("black")
    f.rect(f.mm(55), f.mm(98.5), f.mm(100), f.mm(100))       # a 100 mm square
    f.save(str(path), **save)


@_needs("pdfinfo")
def test_a_pdf_page_bleed_and_trim_measure_true_in_poppler(tmp_path):
    _poster(tmp_path / "poster.pdf", bleed=f.mm(3), marks=True)
    boxes = {name: [float(v) for v in values.split()]
             for name, values in re.findall(r"^(\w+Box):\s+(.*)$", _run(["pdfinfo", "-box", "poster.pdf"], tmp_path),
                                            re.M)}
    trim, bleed = boxes["TrimBox"], boxes["BleedBox"]
    width_mm, height_mm = (trim[2] - trim[0]) / POINTS_PER_MM, (trim[3] - trim[1]) / POINTS_PER_MM
    assert (width_mm, height_mm) == pytest.approx((210, 297), abs=0.15)    # A4 in whole points: 595 x 842
    assert (trim[0] - bleed[0]) / POINTS_PER_MM == pytest.approx(3, abs=0.01)
    assert (bleed[2] - trim[2]) / POINTS_PER_MM == pytest.approx(3, abs=0.01)


@_needs("gs")
def test_a_pdf_drawing_measures_true_in_ghostscript(tmp_path):
    _poster(tmp_path / "plain.pdf")
    found = subprocess.run(["gs", "-q", "-dNOPAUSE", "-dBATCH", "-sDEVICE=bbox", "plain.pdf"], cwd=tmp_path,
                           capture_output=True, text=True, timeout=120)
    x0, y0, x1, y1 = (float(v) for v in re.search(r"%%HiResBoundingBox: (\S+) (\S+) (\S+) (\S+)",
                                                  found.stdout + found.stderr).groups())
    assert ((x1 - x0) / POINTS_PER_MM, (y1 - y0) / POINTS_PER_MM) == pytest.approx((100, 100), abs=0.02)


@_needs("gs")
def test_a_pdf_rasterised_at_600_dpi_is_true_to_a_pixel(tmp_path):
    _poster(tmp_path / "poster.pdf", bleed=f.mm(3), marks=True)
    _run(["gs", "-q", "-dNOPAUSE", "-dBATCH", "-sDEVICE=pnggray", "-r600", "-dUseTrimBox",
          "-sOutputFile=page.png", "poster.pdf"], cwd=tmp_path)
    _script()
    page = api.load_image(str(tmp_path / "page.png"))
    assert (page.width * 25.4 / 600, page.height * 25.4 / 600) == pytest.approx((210, 297), abs=0.2)
    page.load_pixels()
    px, w = page.pixels, page.width
    row = page.height // 2                                    # across the middle of the square
    dark = [x for x in range(w) if px[4 * (row * w + x)] < 128]
    assert (dark[-1] - dark[0] + 1) * 25.4 / 600 == pytest.approx(100, abs=25.4 / 600 * 2)   # within two pixels
