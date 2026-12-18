"""Into two free slicers (FS-S-018, card FAB-20): PrusaSlicer and Slic3r read funground's 3MF at true size, the
right way up, with each part apart.

Each slicer's command line is run on the saved file: ``--info`` for the size of each object, and a slice to G-code
whose layers say which way up the part arrived. Neither slicer is a dependency, so these are skipped where it is not
installed (``apt install prusa-slicer slic3r`` on Ubuntu 24.04: PrusaSlicer 2.7.2, Slic3r 1.3.0). They ran there
for this story; CI does not install them.
"""
from __future__ import annotations

import re
import shutil
import subprocess

import pytest

from funground import solid

SLICERS = {"PrusaSlicer": ["prusa-slicer", "--export-gcode"], "Slic3r": ["slic3r"]}


def _run(args, cwd):
    done = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=300)
    assert done.returncode == 0, done.stdout + done.stderr
    return done.stdout


def _sizes(info: str) -> list[tuple[float, float, float]]:
    """Each object's size, from a slicer's --info."""
    found = {k: [float(v) for v in re.findall(rf"^{k} = ([\d.]+)", info, re.M)] for k in ("size_x", "size_y", "size_z")}
    return list(zip(found["size_x"], found["size_y"], found["size_z"]))


def _layers(gcode: str) -> dict[float, tuple[float, float]]:
    """How wide and deep each layer's extruded lines reach, by height."""
    z, x, y, e, relative = 0.0, None, None, 0.0, False
    reach: dict[float, list[float]] = {}
    for raw in gcode.splitlines():
        line = raw.split(";")[0].strip()
        if line.startswith(("M83", "M82")):
            relative = line.startswith("M83")
        if line.startswith("G92"):
            reset = re.search(r"E(-?[\d.]+)", line)
            e = float(reset.group(1)) if reset else e
        if not line.startswith(("G1 ", "G0 ")):
            continue
        move = {k: float(v) for k, v in re.findall(r"([XYZE])(-?[\d.]+)", line)}
        z = round(move.get("Z", z), 3)
        nx, ny = move.get("X", x), move.get("Y", y)
        extrudes = "E" in move and (move["E"] > 0 if relative else move["E"] > e)
        if "E" in move and not relative:
            e = move["E"]
        if extrudes and x is not None and nx is not None:
            b = reach.setdefault(z, [1e9, 1e9, -1e9, -1e9])
            b[:] = [min(b[0], x, nx), min(b[1], y, ny), max(b[2], x, nx), max(b[3], y, ny)]
        x, y = nx, ny
    return {z: (b[2] - b[0], b[3] - b[1]) for z, b in reach.items()}


@pytest.fixture(params=sorted(SLICERS))
def slicer(request):
    command = SLICERS[request.param]
    if shutil.which(command[0]) is None:
        pytest.skip(f"{request.param} is not installed ({command[0]})")
    return command


def test_each_part_arrives_apart_at_true_size(slicer, tmp_path):
    box = solid.box(40, 40, 20) - solid.box(36, 36, 20).translate(2, 2, 2)
    lid = solid.box(40, 40, 3).translate(50, 0, 0)
    cone = solid.cylinder(30, 30, top_diameter=4).translate(120, 20, 0)
    solid.save([box, lid, cone], tmp_path / "set.3mf", color=["cornflowerblue", "gold", "tomato"],
               names=["box", "lid", "cone"])
    sizes = _sizes(_run([slicer[0], "--info", "set.3mf"], tmp_path))
    assert sizes == [pytest.approx(s, abs=1e-4) for s in [(40, 40, 20), (40, 40, 3), (30, 30, 30)]]


def test_a_cone_arrives_the_right_way_up(slicer, tmp_path):
    solid.cylinder(30, 30, top_diameter=4).save(tmp_path / "cone.3mf", color="tomato", name="cone")
    _run([*slicer, "-o", "cone.gcode", "cone.3mf"], tmp_path)
    layers = _layers((tmp_path / "cone.gcode").read_text())
    heights = sorted(layers)
    second, last = layers[heights[1]], layers[heights[-1]]      # the first layer also holds the skirt round it
    assert second == pytest.approx((29, 29), abs=0.6)            # the 30 mm base, less a line's width, at the bottom
    assert last == pytest.approx((3.6, 3.6), abs=0.6)            # the 4 mm tip on top
    assert heights[-1] == pytest.approx(30, abs=0.3)             # 30 mm tall, within a layer
