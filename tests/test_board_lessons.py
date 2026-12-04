"""The board lessons' helper (examples/lessons/board/board.py, S-404) against a pretend Uno.

pyserial is the learner's own install and is not in the test environment, so a stand-in `serial` module plays an Uno
running line_link. test_lessons.py already runs the four sketches with no board (the mouse stands in). Real hardware
is the maintainer's check.
"""
from __future__ import annotations

import importlib.util
import sys
import types

import pytest

from conftest import ROOT, run_sketch

FOLDER = ROOT / "examples" / "lessons" / "board"


class PretendUno:
    """What a sketch sees of an Uno running line_link: READY, the wire, then an answer to each line."""
    sent: list[bytes] = []

    def __init__(self, port, baud, timeout=None):
        assert baud == 115200 and timeout == 0
        self._waiting = b"READY uno line_link 1\r\nWIRE 1\r\n"

    @property
    def in_waiting(self):
        return len(self._waiting)

    def read(self, count):
        data, self._waiting = self._waiting[:count], self._waiting[count:]
        return data

    def write(self, line):
        PretendUno.sent.append(line)
        answers = {b"HELLO\n": b"UNO line_", b"LED 1\n": b"OK LED 1\r\n", b"READ A0\n": b"A0 700\r\n"}
        self._waiting += answers.get(line, b"")

    def rest(self):
        """The second half of a line that arrived in two pieces."""
        self._waiting += b"link 1\r\n"


@pytest.fixture
def board(monkeypatch):
    stand_in = types.ModuleType("serial")
    stand_in.Serial, stand_in.SerialException = PretendUno, OSError
    monkeypatch.setitem(sys.modules, "serial", stand_in)
    PretendUno.sent = []
    spec = importlib.util.spec_from_file_location("board", FOLDER / "board.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_a_line_waits_until_the_board_is_ready_and_its_answer_comes_back(board):
    board.connect("COM4")
    board.send("HELLO")
    assert board.found and PretendUno.sent == []
    board.listen()                              # READY and WIRE 1 arrive; HELLO goes
    assert PretendUno.sent == [b"HELLO\n"] and board.wire is True and board.last == "WIRE 1"
    board.listen()                              # half of the answer: not a whole line yet
    assert board.last == "WIRE 1"
    board._link.rest()
    board.listen()
    assert board.last == "UNO line_link 1"


def test_read_asks_one_question_at_a_time_and_gives_the_last_answer(board):
    board.connect("COM4")
    board.listen()
    assert board.read("A0") == 512              # nothing measured yet
    assert board.read("A0") == 512 and PretendUno.sent == [b"READ A0\n"]
    board.listen()
    assert board.read("A0") == 700 and len(PretendUno.sent) == 2


def test_with_no_board_the_mouse_stands_in(board, monkeypatch):
    def no_board(*args, **kwargs):
        raise OSError("no such port")
    monkeypatch.setattr(sys.modules["serial"], "Serial", no_board)
    board.connect("COM4")
    board.send("LED 1")
    board.listen()
    assert not board.found and board.wire is False and 0 <= board.read("A0") <= 1023


@pytest.mark.parametrize("name", ["01_hello.py", "02_light.py", "03_wire.py", "04_knob.py"])
def test_the_lesson_sketches_run_with_a_board(name, board):
    (w, h), data = run_sketch(FOLDER / name, frames=5)
    assert len(data) == w * h * 3
    assert PretendUno.sent == {"01_hello.py": [b"HELLO\n"], "04_knob.py": [b"READ A0\n"] * len(PretendUno.sent)}.get(name, [])


def test_the_board_program_knows_every_line_the_lessons_use():
    program = (FOLDER / "line_link" / "line_link.ino").read_text(encoding="utf-8")
    for word in ("HELLO", "LED 1", "READ A", "WIRE 1", "WIRE 0", "UNO line_link 1"):
        assert word in program, word
