"""uno: talk to an Arduino Uno running fg_link 2, without ever waiting (DEV-26).

The conversation is fixed in docs/developer/fg_link_protocol.md. A sketch uses a few things:

    uno.connect("COM4")      in setup(): open the cable (in Play you choose the board yourself)
    uno.listen()             in draw(), every frame: take in what the board said, send what is waiting
    uno.send("PWM 9 128")    send the board one command; it goes when the board is ready
    uno.watch("A0")          the board reports A0 by itself whenever it moves
    uno.value("A0")          the newest number the board gave for a pin (None before the first)

and keeps uno.problem (the newest plain-words problem, or None), uno.last (the last line the board said) and
uno.transcript (every line, with its time and direction).

Nothing here waits for the board: send() only queues, listen() only takes what has already arrived. The same
text appears on a computer (pyserial: python -m pip install pyserial) and in Play, whose `serial` stand-in talks
through the browser's Web Serial (S-343). board.py, beside this file, stays as the four lessons use it.
"""
from __future__ import annotations

import time

try:
    import serial
except ImportError:            # pyserial is not installed: connect() says so
    serial = None

BAUD = 115200
READY_AFTER = 3.0              # seconds: a board that does not restart never says READY
NO_ANSWER_AFTER = 1.0          # seconds before a command with no reply is reported, once
LINE_MAX = 63                  # characters in one command

# Unasked lines (protocol § 2). PIN and A0..A5 lines can be either; see Uno._take.
_UNASKED = {"READY", "WIRE", "DONE"}
_PIN_WORDS = {"PIN", "A0", "A1", "A2", "A3", "A4", "A5"}

# The ability (a CAPS word) each command needs (protocol § 2 and the firmware's CAPS line).
_NEEDS = {"MODE": "DOUT", "WRITE": "DOUT", "READ": "DIN", "PWM": "PWM", "TONE": "TONE", "NOTONE": "TONE",
          "SERVO": "SERVO", "WATCH": "WATCH", "UNWATCH": "WATCH", "PULSE": "PULSE", "SHIFT": "SHIFT",
          "STEP": "STEP", "DHT": "DHT", "I2C": "I2C", "COUNT": "COUNT"}

LOST = "The board was disconnected. Plug it in and press Connect."


class Uno:
    """One board on one cable. ``link`` is anything with ``in_waiting``, ``read(n)`` and ``write(bytes)``: pyserial's
    Serial, Play's stand-in, or a test's fake. ``now`` gives seconds; it is replaceable for tests."""

    def __init__(self, link=None, now=time.monotonic):
        self._now = now
        self.link = link
        self.problem = None if link is not None else "No board is connected."
        self.last = "nothing yet"
        self.firmware = None                    # "fg_link 2" once HELLO is answered
        self.caps: set[str] | None = None       # the abilities the board lists, once CAPS is answered
        self.transcript: list[tuple[float, str, str]] = []
        self._opened = now()
        self._ready = False
        self._heard = b""
        self._queue: list[str] = ["HELLO", "CAPS"]      # who are you, what can you do: always first
        self._unanswered: list[list] = []               # [command, time sent, reported?], oldest first
        self._values: dict[str, int] = {}
        self._replies: dict[str, str] = {}              # newest reply to each kind of command

    # --- what a sketch calls ----------------------------------------------------------------------------------
    def send(self, line: str) -> None:
        """Queue one command, such as "LED 1". It goes in listen(), once the board is ready. Never waits."""
        line = " ".join(str(line).split()).upper()
        if not line:
            return
        if len(line) > LINE_MAX:
            self.problem = f"`{line[:20]}…` is too long for the board: {LINE_MAX} characters at most."
            return
        self._queue.append(line)

    def watch(self, pin: str, setting: int | None = None) -> None:
        """Ask the board to report ``pin`` by itself whenever it changes (settle ms, or analogue step)."""
        self.send(f"WATCH {pin}" + ("" if setting is None else f" {setting}"))

    def value(self, pin: str):
        """The newest number the board gave for ``pin`` ("A0", 4 or "4"), or None before the first."""
        return self._values.get(_pin_key(pin))

    def reply(self, command: str):
        """The newest reply to a kind of command ("PULSE", "DHT", "COUNT", "I2C"), or None."""
        return self._replies.get(command.upper())

    @property
    def ready(self) -> bool:
        return self._ready

    def listen(self) -> None:
        """Call every frame: take in every whole line that has arrived, then send what is waiting."""
        if self.link is None:
            return
        try:
            data = self.link.read(self.link.in_waiting) if self.link.in_waiting else b""
        except Exception:                       # pyserial's SerialException, OSError, or Play's lost port
            self._lose()
            return
        self._heard += data
        *lines, self._heard = self._heard.split(b"\n")
        for raw in lines:
            text = raw.decode("ascii", errors="replace").strip()
            if text:
                self._log("<", text)
                self._take(text)
        now = self._now()
        if not self._ready and now - self._opened >= READY_AFTER:
            self._ready = True
        for item in self._unanswered:
            if not item[2] and now - item[1] >= NO_ANSWER_AFTER:
                item[2] = True
                self.problem = f"The board did not answer `{item[0]}` within {NO_ANSWER_AFTER:g} s. Is it running fg_link?"
        while self._ready and self._queue and self.link is not None:
            line = self._queue[0]
            refusal = self._refusal(line)
            if refusal:
                self._queue.pop(0)
                self.problem = refusal
                continue
            try:
                self.link.write((line + "\n").encode("ascii"))
            except Exception:
                self._lose()
                return
            self._queue.pop(0)
            self._unanswered.append([line, now, False])
            self._log(">", line)

    # --- the conversation (protocol § 2 and § 3) --------------------------------------------------------------
    def _take(self, text: str) -> None:
        words = text.split()
        first = words[0]
        self.last = text
        if first == "READY":
            self._ready = True
            return
        if first in _UNASKED:
            return                               # WIRE and DONE STEP: kept in the transcript and in last
        if first in _PIN_WORDS:
            key = words[0] if first != "PIN" else (words[1] if len(words) > 1 else "")
            number = words[-1]
            if number.lstrip("-").isdigit():
                self._values[key] = int(number)
            for i, (command, *_rest) in enumerate(self._unanswered):     # the oldest READ of this pin, if any
                cwords = command.split()
                if cwords[0] == "READ" and len(cwords) > 1 and _pin_key(cwords[1]) == key:
                    del self._unanswered[i]
                    break
            return
        command = self._unanswered.pop(0)[0] if self._unanswered else None        # every other line is a reply
        if command is not None:
            self._replies[command.split()[0]] = text
        if first == "ERR":
            self.problem = f"The board refused `{command or '?'}`: {_why(text, command)}."
        elif first == "UNO":
            self.firmware = " ".join(words[1:])
            if self.firmware != "fg_link 2":
                self.problem = f"This board runs {self.firmware}. Load fg_link to use more than LED and READ."
        elif first == "CAPS":
            self.caps = set(words[1:])

    def _refusal(self, line: str):
        """A plain reason not to send ``line`` to this board, or None."""
        command = line.split()[0]
        if self.firmware is not None and self.firmware != "fg_link 2":
            if command not in ("HELLO", "CAPS", "LED", "READ"):
                return f"This board runs {self.firmware}. Load fg_link to use {command}."
            return None
        need = _NEEDS.get(command)
        if self.caps is not None and need is not None and need not in self.caps:
            return f"This board cannot {command}: its firmware does not list it."
        return None

    def _lose(self) -> None:
        self.link = None
        self._ready = False
        self._unanswered.clear()
        self.problem = LOST

    def _log(self, direction: str, text: str) -> None:
        self.transcript.append((round(self._now() - self._opened, 3), direction, text))


def _pin_key(pin) -> str:
    """"A0" stays "A0"; 4, "4" and "PIN 4" become "4"."""
    text = str(pin).upper().replace("PIN", "").strip()
    return text


def _why(text: str, command: str | None) -> str:
    """The reason part of "ERR <the command> <why>"."""
    rest = text[4:]
    if command and rest.startswith(command):
        rest = rest[len(command):]
    return rest.strip()


# --- one board for a sketch, as the lessons use it -----------------------------------------------------------
_board = Uno()


def connect(port: str = "COM4") -> Uno:
    """Open the cable to the board. Opening it restarts an Uno, which takes about two seconds."""
    global _board
    if serial is None:
        _board = Uno()
        _board.problem = "pyserial is not installed: python -m pip install pyserial"
        return _board
    try:
        _board = Uno(serial.Serial(port, BAUD, timeout=0))
    except Exception as error:                  # SerialException: no such port, or another program has it
        _board = Uno()
        _board.problem = f"The board did not open ({error}). Close any other program using it, such as Thonny."
    return _board


def listen() -> None:
    _board.listen()


def send(line: str) -> None:
    _board.send(line)


def watch(pin: str, setting: int | None = None) -> None:
    _board.watch(pin, setting)


def value(pin: str):
    return _board.value(pin)


def __getattr__(name):                          # uno.problem, uno.last, uno.ready, uno.transcript, uno.caps
    if name in ("problem", "last", "ready", "transcript", "caps", "firmware"):
        return getattr(_board, name)
    raise AttributeError(name)
