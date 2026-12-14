"""Every Example of the API reference runs (S-349, D-178).

The reference (docs/reference/API.md) shows an Example under each name. Each one is a whole sketch or script: it
imports what it uses, sets a size before it draws, makes up every name it uses, and either draws something or prints
a value. This test finds the examples the way the generator does (tools/make_api_reference.py reference_examples())
and runs each one headless, in a fresh sketch, in a folder that holds the few files the examples read.

An example that needs hardware or a download is not run. SKIPPED names it, with the reason. Keep that set small.

A sketch (one with draw()) runs 10 frames, whatever its f.run() asks for. A script runs once. The example passes when
it raises nothing and either printed something or left a canvas of more than one colour.
"""
from __future__ import annotations

import importlib.util
import shutil
import sys
import wave
from pathlib import Path

import pytest

import funground as f
from funground import api
from funground.sketch import Sketch

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "make_api_reference.py"
FRAMES = 10                      # frames of a sketch that runs

_spec = importlib.util.spec_from_file_location("make_api_reference", TOOL)
tool = importlib.util.module_from_spec(_spec)
sys.modules["make_api_reference"] = tool
_spec.loader.exec_module(tool)

EXAMPLES = tool.reference_examples()

# Examples that are not run, each with its reason. The core environment has no numpy, and funground-ml needs it even to
# find that a camera is not ready; the models environment (ml/, with numpy) runs them: FUNGROUND_ML_MODELS names the folder
# of models, as for the library's own tests.
_HAS_NUMPY = importlib.util.find_spec("numpy") is not None
SKIPPED: dict[str, str] = {} if _HAS_NUMPY else {
    owner: "funground-ml needs numpy, which this environment does not have"
    for owner, _section, _code in EXAMPLES if owner.startswith("ml.")}


def _has_arial() -> bool:
    from funground.typography import system_font
    try:
        system_font("Arial")
    except FileNotFoundError:
        return False
    return True


# Two examples ask for Arial, which Windows and macOS have and Linux often does not (CI's Linux runners do not).
if not _has_arial():
    SKIPPED.update(dict.fromkeys(("f.system_font", "f.text_fallback"), "needs the font Arial, which this computer does not have"))


def _write_files(folder: Path) -> None:
    """The files the examples read: photo.jpg, badge.svg, beep.wav, take.gif and DejaVuSans.ttf."""
    from PIL import Image, ImageOps

    photo = ImageOps.colorize(Image.radial_gradient("L").resize((200, 150)), "navy", "gold")
    photo.save(folder / "photo.jpg")
    clip = [ImageOps.colorize(Image.radial_gradient("L").resize((160, 120)).rotate(90 * n), "tomato", "white") for n in range(3)]
    clip[0].save(folder / "take.gif", save_all=True, append_images=clip[1:], duration=100, loop=0)
    (folder / "badge.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" viewBox="0 0 120 120">'
        '<circle cx="60" cy="60" r="50" fill="tomato"/><rect x="40" y="40" width="40" height="40" fill="gold"/></svg>',
        encoding="utf-8")
    with wave.open(str(folder / "beep.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(44100)
        w.writeframes(b"\x00\x10\xff\x0f" * 11025)
    shutil.copy(ROOT / "funground" / "fonts" / "DejaVuSans.ttf", folder / "DejaVuSans.ttf")


@pytest.fixture(scope="module")
def folder(tmp_path_factory):
    path = tmp_path_factory.mktemp("reference_examples")
    _write_files(path)
    return path


LAST_FRAME: list = []            # the last frame of the sketch that ran, taken before its window is closed


def _capped_run(*, fps=None, max_frames=None):
    """f.run() as the examples call it, but never for more than FRAMES frames. It keeps the last frame it drew."""
    caller = sys._getframe(1).f_globals
    sketch = api.canvas_sketch()
    sketch.start(caller, fps=fps, max_frames=min(max_frames or FRAMES, FRAMES))
    try:
        while sketch.step():
            pass
        LAST_FRAME[:] = [sketch._platform.capture()]       # also when stop() or exit() ended it early
    finally:
        sketch.finish()


def _canvas_has_more_than_one_colour() -> bool:
    from conftest import script_frame

    sketch = api.active_sketch()
    if LAST_FRAME:
        frame = LAST_FRAME[0]
    elif sketch._script:
        sketch._flush_pixel_patch()                        # f.set() waits until the canvas is read
        frame = script_frame(sketch)
    else:
        return False
    _size, data = frame
    return data != data[:3] * (len(data) // 3)


def _ids():
    return [pytest.param(owner, code, id=f"{n:03d}-{owner}") for n, (owner, _section, code) in enumerate(EXAMPLES)]


def test_the_examples_are_found():
    assert len(EXAMPLES) > 300
    assert all(code.strip() for _owner, _section, code in EXAMPLES)


def test_every_skipped_example_exists():
    owners = {owner for owner, _section, _code in EXAMPLES}
    assert set(SKIPPED) <= owners, sorted(set(SKIPPED) - owners)
    assert all(reason.strip() for reason in SKIPPED.values())


@pytest.mark.parametrize("owner, code", _ids())
def test_example_runs(owner, code, folder, monkeypatch, capsys):
    if owner in SKIPPED:
        pytest.skip(SKIPPED[owner])
    monkeypatch.setenv("FUNGROUND_HEADLESS", "1")
    monkeypatch.chdir(folder)
    monkeypatch.setattr(f, "run", _capped_run)
    LAST_FRAME.clear()
    sketch = api.use_sketch(Sketch())
    sketch.random_seed(0)
    namespace = {"__name__": "__main__"}
    exec(compile(code, f"<example {owner}>", "exec"), namespace)
    printed = capsys.readouterr().out.strip()
    assert printed or _canvas_has_more_than_one_colour(), f"{owner}: the example drew nothing and printed nothing"
