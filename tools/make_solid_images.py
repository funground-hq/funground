"""Make the pictures of docs/solid/ (S-455 spike): run with the funground venv's Python from the repository root.

    .venv/bin/python tools/make_solid_images.py

Every picture is made by code here or by an example in examples/make/solid/, so the pages can be rebuilt after any
change to the renderer. Nothing is drawn by hand.

Run twice on one machine, it makes the same bytes. On another machine a picture may differ by a pixel or two, by a
shade or so, because floating-point rounding is not the same everywhere; any bigger change is a change in what the
code draws, and is worth finding out.
"""
from __future__ import annotations

import os
import runpy
import shutil
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("FUNGROUND_HEADLESS", "1")

import funground as f                                   # noqa: E402
from funground import api, solid                        # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "solid" / "images"
EXAMPLES = ROOT / "examples" / "make" / "solid"


def fresh(width, height, colour="white"):
    api.use_sketch(None)
    f.size(width, height)
    f.background(colour)


def label(words, x, y, size=13):
    f.fill("dimgray")
    f.text_size(size)
    f.text_align("left", "top")
    f.text(words, x, y)


def save(name):
    f.save(str(OUT / name))
    print("made", name)


FRAMES = 2              # a sketch with a draw() loop (f.run()) stops after this many frames: it saves its files first


def _run_a_few_frames(*args, **kwargs):
    """Stands in for f.run(): the sketch's setup() and draw() run headless for FRAMES frames, then it returns.

    The learner ladder's sketches (cup_*.py) end with f.run(), which would otherwise draw until the window is closed,
    and there is no window here. tests/conftest.py's run_sketch does the same."""
    caller = sys._getframe(1)
    api.active_sketch().run_namespace(caller.f_globals, fps=1000, max_frames=FRAMES)


def run_examples():
    """Run each example in a scratch folder and keep its picture."""
    keep = {"twisted_vase.png", "parametric_box.png", "noise_coaster.png", "massing_study.png", "house_section.png",
            "pebble_stamp.png", "moon_lithophane.png", "cloud_tag.png", "leaf_set.png",
            "phone_stand.png", "fit_test.png", "board_tray.png"}
    with tempfile.TemporaryDirectory() as scratch:
        here = os.getcwd()
        os.chdir(scratch)
        show, run = f.show, f.run
        f.show = lambda *a, **k: None
        f.run = _run_a_few_frames
        try:
            for script in sorted(EXAMPLES.glob("*.py")):
                if script.name == "name_tag.py":
                    continue                            # a sketch with a window; its pictures are made below
                api.use_sketch(None)
                runpy.run_path(str(script), run_name="__main__")
            for name in keep:
                shutil.copy(Path(scratch) / name, OUT / name)
                print("made", name)
        finally:
            f.show, f.run = show, run
            os.chdir(here)


def name_tag():
    f.text_size(12)
    f.text_style("bold")
    f.text_align("center", "center")
    letters = solid.extrude(f.text_path("Asha", 0, 0), 2).translate(0, 0, 3)
    plate = (solid.box(50, 22, 3).translate(-25, -11, 0) + solid.cylinder(3, 22).translate(-25, 0, 0)
             + solid.cylinder(3, 22).translate(25, 0, 0))
    return plate - solid.cylinder(5, 6).translate(-28, 0, -1) + letters


def learner_steps():
    """Four steps of the learners' page, side by side: a plate, a hole, letters, the finished picture."""
    fresh(1000, 270)
    step1 = solid.box(50, 22, 3)
    step2 = step1 - solid.cylinder(5, 6).translate(5, 11, -1)
    f.text_size(12)
    f.text_style("bold")
    f.text_align("center", "center")
    step3 = step2 + solid.extrude(f.text_path("Asha", 0, 0), 2).translate(28, 11, 3)
    for i, (s, words) in enumerate(((step1, "1  a plate: solid.box"), (step2, "2  minus a hole: -"),
                                    (step3, "3  plus letters: +"))):
        f.image(solid.render(s, 250, 240, color="darkorange", tilt=40), i * 250, 20)
        label(words, i * 250 + 12, 6)
    fresh_tag = name_tag()
    f.image(solid.render(fresh_tag, 250, 240, color="darkorange", tilt=40, perspective=35), 750, 20)
    label("4  the tag, rendered", 762, 6)
    save("learn_steps.png")


def draw_and_render():
    """The quick preview beside the finished picture, of the same object."""
    tag = name_tag()
    fresh(800, 330)
    f.fill("darkorange")
    solid.draw(tag, 200, 175, 340, turn=-20, tilt=35)
    f.image(solid.render(tag, 400, 310, turn=-20, tilt=35, color="darkorange"), 400, 20)
    label("solid.draw(): quick, follows the mouse", 12, 8)
    label("solid.render(): a finished picture", 412, 8)
    save("draw_and_render.png")


def turn_and_tilt():
    """What turn and tilt do: six views of one object."""
    shape = (solid.box(40, 24, 16) + solid.box(16, 24, 30).translate(24, 0, 0)
             - solid.cylinder(40, 10).rotate(90, 0, 0).translate(10, 30, 8))
    views = [(-30, 30, "turn=-30, tilt=30 (the usual)"), (30, 30, "turn=30"), (-30, 70, "tilt=70"),
             (0, 90, "turn=0, tilt=90: a plan"), (0, 0, "turn=0, tilt=0: from the front"),
             (90, 0, "turn=90, tilt=0: from the side")]
    fresh(960, 560)
    for i, (turn, tilt, words) in enumerate(views):
        x, y = (i % 3) * 320, (i // 3) * 280
        f.image(solid.render(shape, 320, 260, turn=turn, tilt=tilt, color="slateblue"), x, y + 20)
        label(words, x + 12, y + 6)
    save("turn_and_tilt.png")


def styles():
    """One object in the three styles."""
    ring = solid.cylinder(8, 40) - solid.cylinder(10, 26).translate(0, 0, -1)
    knot = ring + ring.rotate(90, 0, 0).translate(16, 0, 10) + ring.translate(32, 0, 0)
    fresh(960, 300)
    for i, (style, words) in enumerate((("shaded", 'style="shaded" (the usual)'), ("clay", 'style="clay"'),
                                        ("lines", 'style="lines"'))):
        f.image(solid.render(knot, 320, 270, style=style, color="tomato"), i * 320, 25)
        label(words, i * 320 + 12, 8)
    save("styles.png")


def lighting():
    """The sun, the shadow and the camera's perspective."""
    arch = (solid.box(60, 16, 40) - solid.cylinder(20, 28, sides=96).rotate(90, 0, 0).translate(30, 18, 0)
            - solid.box(28, 20, 1).translate(16, -2, -0.5))
    fresh(960, 300)
    cases = [(dict(), "the usual sun: over your left shoulder"), (dict(sun=(250, 18)), "sun=(250, 18): low, from the west"),
             (dict(perspective=50, turn=-20, tilt=15), "perspective=50: a wide lens")]
    for i, (kw, words) in enumerate(cases):
        f.image(solid.render(arch, 320, 270, color="sandybrown", **kw), i * 320, 25)
        label(words, i * 320 + 12, 8)
    save("lighting.png")


def revolve_profile():
    """A profile on the left, and the solid it spins into on the right."""
    profile = [(0, 0), (22, 0), (26, 6), (18, 30), (12, 48), (16, 60), (14, 60), (10, 48), (16, 30), (23, 6), (0, 3)]
    cup = solid.revolve(profile, sides=128)
    fresh(700, 360)
    f.stroke("lightgray")
    f.line(60, 330, 60, 30)                              # the axis
    f.no_stroke()
    f.fill("seagreen")
    f.polygon([(60 + x * 4.5, 320 - y * 4.5) for x, y in profile])
    label("the profile: x from the axis, y up", 12, 8)
    f.image(solid.render(cup, 380, 330, tilt=40, color="seagreen"), 310, 25)
    label("solid.revolve(profile)", 330, 8)
    save("revolve.png")


def preview_vs_render():
    """The two ways of seeing a solid, side by side (for developers)."""
    ring = solid.cylinder(4, 40) - solid.cylinder(6, 28).translate(0, 0, -1)
    links = ring + ring.rotate(90, 0, 0).translate(17, 0, 2)
    fresh(800, 330)
    f.fill("tomato")
    solid.draw(links, 200, 175, 330, turn=-25, tilt=30)
    f.image(solid.render(links, 400, 310, turn=-25, tilt=30, color="tomato"), 400, 20)
    label("draw(): fast, flat faces, no shadow", 12, 8)
    label("render(): smooth, shiny, with its shadow", 412, 8)
    save("preview_vs_render.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for job in (learner_steps, draw_and_render, turn_and_tilt, styles, lighting, revolve_profile, preview_vs_render):
        job()
    run_examples()


if __name__ == "__main__":
    sys.exit(main())
