"""examples/make/board/ (guide project 12, S-404): the three sketches run against a pretend board.

pyserial is the learner's own install and is not in the test environment, so a stand-in `serial` module plays an Uno
running line_link: it answers LED and READ lines and reports the wire once. Real hardware is the maintainer's check.
"""
from __future__ import annotations

import sys
import types

import pytest

from conftest import ROOT, run_sketch

FOLDER = ROOT / "examples" / "make" / "board"


class PretendUno:
    """What a sketch sees of an Uno running line_link."""
    sent: list[bytes] = []

    def __init__(self, port, baud, timeout=None):
        assert baud == 115200 and timeout == 0
        self._waiting = b"READY uno line_link 1\r\nWIRE 1\r\nA0 "      # the last line is not whole yet

    @property
    def in_waiting(self):
        return len(self._waiting)

    def read(self, count):
        data, self._waiting = self._waiting[:count], self._waiting[count:]
        return data

    def write(self, line):
        PretendUno.sent.append(line)
        if line == b"READ A0\n":
            self._waiting += b"700\r\nA0 "


@pytest.fixture
def pretend_serial(monkeypatch):
    module = types.ModuleType("serial")
    module.Serial, module.SerialException = PretendUno, OSError
    monkeypatch.setitem(sys.modules, "serial", module)
    PretendUno.sent = []
    return module


@pytest.mark.parametrize("name", ["light.py", "wire.py", "knob.py"])
def test_sketch_runs_with_a_board(name, pretend_serial):
    (w, h), data = run_sketch(FOLDER / name, frames=5)
    assert len(data) == w * h * 3
    if name == "knob.py":
        assert PretendUno.sent and set(PretendUno.sent) == {b"READ A0\n"}


@pytest.mark.parametrize("name", ["light.py", "wire.py", "knob.py"])
def test_sketch_runs_with_no_board(name, pretend_serial, monkeypatch):
    def no_board(*args, **kwargs):
        raise OSError("no such port")
    monkeypatch.setattr(pretend_serial, "Serial", no_board)
    (w, h), data = run_sketch(FOLDER / name, frames=3)
    assert len(data) == w * h * 3


def test_the_board_program_answers_what_the_guide_says():
    program = (FOLDER / "line_link" / "line_link.ino").read_text(encoding="utf-8")
    guide = (ROOT / "docs" / "guide" / "projects" / "12_talk_to_a_board.md").read_text(encoding="utf-8")
    for word in ("HELLO", "LED 1", "READ A", "WIRE 1", "WIRE 0", "UNO line_link 1"):
        assert word in program and word.split()[0] in guide, word
