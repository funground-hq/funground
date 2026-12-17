"""fg_link 2 (S-458), the one firmware for the Uno, beside line_link: the board lessons must run on either.

The firmware's own checks run on an emulated chip (examples/lessons/board/fg_link/build.sh, simavr; not in CI: it
needs avr-gcc). These check, from the source, the promise that matters to the lessons: fg_link keeps every line
line_link speaks, and the lessons' helper (board.py) takes fg_link's start-up line as ready. Real hardware is the
maintainer's check at the bench.
"""
from __future__ import annotations

import importlib.util
import sys
import types

import pytest

from conftest import ROOT

FOLDER = ROOT / "examples" / "lessons" / "board"
FG_LINK = (FOLDER / "fg_link" / "fg_link" / "fg_link.ino").read_text(encoding="utf-8")
LINE_LINK = (FOLDER / "line_link" / "line_link.ino").read_text(encoding="utf-8")


def test_both_programs_talk_at_the_same_speed_and_watch_the_same_wire_pin():
    for program in (FG_LINK, LINE_LINK):
        assert "const long BAUD = 115200;" in program and "const int WIRE_PIN = 2;" in program


def test_fg_link_keeps_every_command_and_report_of_line_link():
    for word in ('"HELLO"', '"LED"', '"READ"', "WIRE 1", "WIRE 0", "toupper(c)"):
        assert word in FG_LINK, word
    assert '"READY uno fg_link 2"' in FG_LINK and '"UNO fg_link 2"' in FG_LINK


class FgLinkUno:
    """An Uno that has just started fg_link: its start-up lines, then the answer to HELLO."""
    sent: list[bytes] = []

    def __init__(self, port, baud, timeout=None):
        assert baud == 115200
        self._waiting = b"READY uno fg_link 2\r\nWIRE 0\r\n"

    @property
    def in_waiting(self):
        return len(self._waiting)

    def read(self, count):
        data, self._waiting = self._waiting[:count], self._waiting[count:]
        return data

    def write(self, line):
        FgLinkUno.sent.append(line)
        self._waiting += {b"HELLO\n": b"UNO fg_link 2\r\n"}.get(line, b"")


@pytest.fixture
def board(monkeypatch):
    stand_in = types.ModuleType("serial")
    stand_in.Serial, stand_in.SerialException = FgLinkUno, OSError
    monkeypatch.setitem(sys.modules, "serial", stand_in)
    FgLinkUno.sent = []
    spec = importlib.util.spec_from_file_location("board", FOLDER / "board.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_lessons_helper_takes_fg_link_as_ready(board):
    board.connect("COM4")
    board.send("HELLO")
    board.listen()                              # READY uno fg_link 2 and WIRE 0 arrive; HELLO goes
    assert FgLinkUno.sent == [b"HELLO\n"] and board.wire is False
    board.listen()
    assert board.last == "UNO fg_link 2"
