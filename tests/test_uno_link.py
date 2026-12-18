"""DEV-26: uno.py, the Python side of fg_link 2 (docs/developer/fg_link_protocol.md), never waits.

A fake board answers as fg_link.ino does (its lines copied from the firmware). Real hardware is the maintainer's
check at the bench, one change at a time.
"""
from __future__ import annotations

import importlib.util
import sys
import types

import pytest

from conftest import ROOT

FOLDER = ROOT / "examples" / "lessons" / "board"
FIRMWARE = (FOLDER / "fg_link" / "fg_link" / "fg_link.ino").read_text(encoding="utf-8")


def load_uno():
    spec = importlib.util.spec_from_file_location("uno_under_test", FOLDER / "uno.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


uno = load_uno()


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


class FakeUno:
    """An Uno running fg_link 2 (or line_link 1): it answers each line as the firmware does, after the start-up lines."""

    CAPS = "CAPS DOUT DIN AIN PWM TONE SERVO WATCH PULSE SHIFT STEP DHT I2C COUNT"

    def __init__(self, firmware="fg_link 2", silent=False):
        self.firmware = firmware
        self.silent = silent
        self.out = b"READY uno %s\r\nWIRE 0\r\n" % firmware.encode()
        self.got: list[str] = []
        self.unplugged = False

    @property
    def in_waiting(self):
        if self.unplugged:
            raise OSError("device reports readiness to read but returned no data")
        return len(self.out)

    def read(self, n):
        data, self.out = self.out[:n], self.out[n:]
        return data

    def write(self, data):
        if self.unplugged:
            raise OSError("write failed")
        line = data.decode().strip()
        self.got.append(line)
        if not self.silent:
            self.say(self.answer(line))

    def say(self, *lines):
        for line in lines:
            if line:
                self.out += line.encode() + b"\r\n"

    def answer(self, line):
        words = line.split()
        if self.firmware != "fg_link 2":
            return {"HELLO": "UNO line_link 1"}.get(words[0], words[0])
        command = words[0]
        if command == "HELLO":
            return "UNO fg_link 2"
        if command == "CAPS":
            return self.CAPS
        if command == "READ":
            return f"A0 {512}" if words[1] == "A0" else f"PIN {words[1]} 1"
        if command == "PWM" and words[1] not in ("3", "5", "6", "9", "10", "11"):
            return f"ERR {line} dims only on pins 3 5 6 9 10 11"
        if command == "PULSE":
            return f"CM {words[1]} 23"
        return "OK " + line


def started(fake=None, clock=None):
    clock = clock or Clock()
    fake = fake or FakeUno()
    board = uno.Uno(fake, now=clock)
    board.listen()          # READY arrives; HELLO and CAPS go
    board.listen()          # their answers arrive
    return board, fake, clock


def test_hello_and_caps_go_first_and_the_board_is_known():
    board, fake, _ = started()
    assert fake.got == ["HELLO", "CAPS"]
    assert board.ready and board.firmware == "fg_link 2" and "STEP" in board.caps
    assert board.problem is None


def test_send_only_queues_and_listen_sends_in_order_with_one_reply_each():
    board, fake, _ = started()
    board.send("led 1")
    board.send("PWM 9 128")
    assert fake.got == ["HELLO", "CAPS"]            # nothing goes until listen()
    board.listen()
    board.listen()
    assert fake.got[2:] == ["LED 1", "PWM 9 128"]
    assert board.reply("PWM") == "OK PWM 9 128" and board.last == "OK PWM 9 128"


def test_nothing_waits_when_nothing_has_arrived():
    class Mute(FakeUno):
        def read(self, n):
            raise AssertionError("read() with nothing waiting would block on some ports")
    board = uno.Uno(Mute(silent=True), now=Clock())
    board.link.out = b""
    board.listen()          # returns at once


def test_lines_split_across_frames_are_joined():
    board, fake, _ = started()
    fake.out = b"A0 5"
    board.listen()
    assert board.value("A0") is None
    fake.out = b"30\r\n"
    board.listen()
    assert board.value("A0") == 530


def test_a_watched_pin_reports_by_itself_and_a_read_takes_its_own_reply():
    board, fake, _ = started()
    board.watch("4")
    board.send("READ 4")
    board.listen()
    fake.out = b""                       # answers held back: an unasked PIN 4 line comes first
    fake.say("OK WATCH 4", "PIN 4 0", "PIN 4 1")
    board.listen()
    assert board.value(4) == 1 and board._unanswered == []


def test_a_refused_command_is_said_in_plain_words():
    board, _, _ = started()
    board.send("PWM 7 128")
    board.listen()
    board.listen()
    assert board.problem == "The board refused `PWM 7 128`: dims only on pins 3 5 6 9 10 11."


def test_a_command_with_no_answer_is_reported_once_after_a_second():
    clock = Clock()
    board, fake, _ = started(clock=clock)
    fake.silent = True
    board.send("SERVO 9 90")
    board.listen()
    clock.t += 0.9
    board.listen()
    assert board.problem is None
    clock.t += 0.2
    board.listen()
    assert board.problem == "The board did not answer `SERVO 9 90` within 1 s. Is it running fg_link?"
    board.problem = None
    clock.t += 5
    board.listen()
    assert board.problem is None


def test_a_board_that_never_says_ready_is_ready_after_three_seconds():
    clock = Clock()
    fake = FakeUno()
    fake.out = b""                      # no restart, no READY
    board = uno.Uno(fake, now=clock)
    board.listen()
    assert fake.got == []
    clock.t = 3.0
    board.listen()
    assert fake.got == ["HELLO", "CAPS"]


def test_line_link_is_named_and_its_missing_commands_refused():
    board, fake, _ = started(FakeUno("line_link 1"))
    assert board.firmware == "line_link 1"
    assert board.problem == "This board runs line_link 1. Load fg_link to use more than LED and READ."
    board.send("PWM 9 128")
    board.listen()
    assert "PWM 9 128" not in fake.got
    assert board.problem == "This board runs line_link 1. Load fg_link to use PWM."


def test_a_command_the_board_does_not_list_is_refused_before_it_goes():
    fake = FakeUno()
    fake.CAPS = "CAPS DOUT DIN AIN"
    board, _, _ = started(fake)
    board.send("STEP 8 9 10 11 512")
    board.listen()
    assert board.problem == "This board cannot STEP: its firmware does not list it."
    assert not any(line.startswith("STEP") for line in fake.got)


def test_a_lost_board_says_so_in_plays_words():
    board, fake, _ = started()
    fake.unplugged = True
    board.listen()
    assert board.problem == "The board was disconnected. Plug it in and press Connect." == uno.LOST
    assert board.link is None and not board.ready
    board.listen()                       # and later frames do nothing


def test_too_long_a_command_is_refused_here():
    board, fake, _ = started()
    board.send("I2C W 39 " + " ".join(["255"] * 20))
    assert "at most" in board.problem


def test_the_transcript_has_times_directions_and_text():
    clock = Clock()
    board, _, _ = started(clock=clock)
    assert board.transcript[:4] == [(0.0, "<", "READY uno fg_link 2"), (0.0, "<", "WIRE 0"),
                                    (0.0, ">", "HELLO"), (0.0, ">", "CAPS")]


def test_every_reply_word_in_the_note_is_one_the_firmware_prints():
    for word in ('"UNO fg_link 2"', '"CAPS DOUT DIN AIN PWM TONE SERVO WATCH PULSE SHIFT STEP DHT I2C COUNT"',
                 '"READY uno fg_link 2"', '"DONE STEP"', '"ERR "', '"OK"', '"CM "', '"DHT "', '"COUNT "'):
        assert word in FIRMWARE, word
    caps = FakeUno.CAPS.split()[1:]
    assert set(uno._NEEDS.values()) <= set(caps)


def test_without_pyserial_connect_says_how_to_get_it(monkeypatch):
    module = load_uno()
    monkeypatch.setattr(module, "serial", None)
    board = module.connect("COM4")
    assert board.problem == "pyserial is not installed: python -m pip install pyserial"
    module.listen()                      # nothing to do, nothing raised
    assert module.problem == board.problem


def test_a_port_that_does_not_open_names_the_usual_cause(monkeypatch):
    module = load_uno()
    stand_in = types.SimpleNamespace(Serial=lambda *a, **k: (_ for _ in ()).throw(OSError("could not open port COM9")))
    monkeypatch.setattr(module, "serial", stand_in)
    board = module.connect("COM9")
    assert board.problem.startswith("The board did not open (could not open port COM9).")
