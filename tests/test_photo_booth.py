"""The photo booth example on a slow phone (S-480): take.wav holds the whole take, however few frames were drawn, and take.gif
lasts as long (D-231).

The example runs in a web Session with a pretend camera, microphone and clock. The clock is f.millis() and the clip's own, so a test draws as slowly as
it likes without waiting."""
import shutil
import wave
from array import array
from pathlib import Path

import pytest

from funground.camera import _device
from funground.sketch import Sketch
from funground.web import Session

RATE = 44100                                    # samples a second
IMAGES = Path(__file__).resolve().parent.parent / "examples" / "gallery" / "images"
SIZE = (400, 300)
RECORD, PAUSE = (51, 23), (143, 23)             # the middle of the two buttons


class Booth:
    """The example, with `drawn` frames a second and sound that arrives as time passes."""

    def __init__(self, monkeypatch, drawn):
        self.time, self.drawn = 0.0, drawn
        monkeypatch.setattr(Sketch, "millis", lambda sketch: int(self.time * 1000))
        monkeypatch.setattr(_device, "perf_counter", lambda: self.time)
        self.session = Session(*SIZE, on_camera=lambda command, fields: None, on_microphone=lambda command: None,
                               on_sound=lambda *arguments: None)
        self.session.start((IMAGES / "07_photo_booth.py").read_text(encoding="utf-8"), "booth.py")
        self.wait(1)

    def wait(self, seconds):
        for _ in range(round(seconds * self.drawn)):
            self.time += 1 / self.drawn
            self.session.push_camera(bytes([90, 120, 150, 255]) * (SIZE[0] * SIZE[1]), *SIZE)
            self.session.push_microphone(array("f", [0.25]) * (RATE // self.drawn))
            self.session.step(self.time)

    def press(self, button):
        self.session.push_event("mouse_pressed", *button, button="left")
        self.wait(1 / self.drawn)

    def sound(self):
        """take.wav's length in seconds, and how much of it is not silent."""
        with wave.open("take.wav") as file:
            values = array("h", file.readframes(file.getnframes()))[::file.getnchannels()]
            return len(values) / file.getframerate(), sum(1 for value in values if value) / file.getframerate()

    def film(self):
        """How long take.gif plays, in seconds."""
        Image = pytest.importorskip("PIL.Image")
        with Image.open("take.gif") as gif:
            total = 0
            for n in range(gif.n_frames):
                gif.seek(n)
                total += gif.info["duration"]
        return total / 1000


@pytest.fixture
def folder(tmp_path, monkeypatch):
    (tmp_path / "data").mkdir()
    shutil.copy(IMAGES / "data" / "photo.jpg", tmp_path / "data")
    monkeypatch.chdir(tmp_path)


@pytest.mark.parametrize("drawn", [15, 5])
def test_the_sound_is_as_long_as_the_take(folder, monkeypatch, drawn):
    booth = Booth(monkeypatch, drawn)
    booth.press(RECORD)
    booth.wait(4)
    booth.press(RECORD)
    booth.wait(1)
    booth.session.stop()
    length, heard = booth.sound()
    assert length == pytest.approx(4, abs=2 / drawn)
    assert heard == pytest.approx(length, abs=0.05)
    assert booth.film() == pytest.approx(length, abs=0.4)


def test_a_pause_is_left_out_of_the_sound(folder, monkeypatch):
    booth = Booth(monkeypatch, 5)
    booth.press(RECORD)
    booth.wait(2)
    booth.press(PAUSE)
    booth.wait(3)
    booth.press(PAUSE)
    booth.wait(2)
    booth.press(RECORD)
    booth.wait(1)
    booth.session.stop()
    assert booth.sound()[0] == pytest.approx(4, abs=0.8)
    assert booth.film() == pytest.approx(booth.sound()[0], abs=0.4)


def test_a_long_take_ends_by_itself_after_ten_seconds(folder, monkeypatch):
    booth = Booth(monkeypatch, 5)                # 15 seconds at 5 frames a second is only half of the clip's 150 frames
    booth.press(RECORD)
    booth.wait(15)
    booth.session.stop()
    assert booth.sound()[0] == pytest.approx(10, abs=0.01)
