"""board: the helper the board lessons use to talk to an Arduino Uno (docs/lessons/board).

The Uno runs line_link (the folder beside this file). A lesson sketch imports this file and uses four things:

    board.connect("COM4")     in setup(): open the cable to the board (in Play you choose the board yourself)
    board.listen()            in draw(), every frame: take in what the board has said, send what is waiting
    board.send("LED 1")       send the board one line of text
    board.read("A0")          the last number the board measured on a pin, 0 to 1023

and three values it keeps up to date: board.found (is there a board?), board.wire (is pin 2 joined to GND?) and
board.last (the last line the board said).

With no board, the mouse stands in: its button is the wire and its place from left to right is the measurement.
It needs pyserial on a computer (python -m pip install pyserial); Play has it already.
"""
import funground as f

try:
    import serial
except ImportError:            # pyserial is not installed: carry on with the mouse
    serial = None

found = False                  # True when a board is connected
wire = False                   # True while pin 2 is joined to GND
last = "nothing yet"           # the last line the board said

_link = None
_heard = b""                   # what has arrived that is not yet a whole line
_waiting = []                  # lines to send as soon as the board is ready
_opened = 0
_ready = False                 # the Uno says READY when it has started
_values = {}                   # the last number measured on each pin
_asked = None                  # the pin a READ is out for, and when it went
_asked_at = 0


def connect(port="COM4"):
    """Open the cable to the board. Opening it restarts an Uno, which takes about two seconds."""
    global found, wire, last, _link, _heard, _waiting, _opened, _ready, _values, _asked
    wire, last, _heard, _waiting, _ready, _values, _asked = False, "nothing yet", b"", [], False, {}, None
    try:
        _link = serial.Serial(port, 115200, timeout=0) if serial else None
    except serial.SerialException:
        _link = None
    found = _link is not None
    _opened = f.millis()


def send(line):
    """Send the board one line of text, such as "LED 1". It goes when the board is ready to listen."""
    _waiting.append(line)


def listen():
    """Call this in every frame. It takes in every whole line the board has sent and sends what is waiting."""
    global wire, last, _heard, _ready, _asked
    if _link is None:
        wire = f.is_mouse_pressed
        return
    _heard += _link.read(_link.in_waiting)
    *lines, _heard = _heard.split(b"\n")           # the last piece is not a whole line yet: keep it for next time
    for line in lines:
        text = line.decode(errors="replace").strip()
        words = text.split()
        if words[:1] == ["READY"]:
            _ready = True
        elif words:
            last = text
            if len(words) == 2 and words[0] == "WIRE":
                wire = words[1] == "1"
            elif len(words) == 2 and words[1].isdigit():
                _values[words[0]] = int(words[1])   # "A0 512"
                _asked = None
    if f.millis() - _opened > 3000:                # a board that does not restart never says READY: go ahead
        _ready = True
    while _ready and _waiting:
        _link.write((_waiting.pop(0) + "\n").encode())


def read(pin="A0"):
    """The last number the board measured on this pin, from 0 to 1023. It asks again as each answer comes."""
    global _asked, _asked_at
    if _link is None:
        return round(f.map_range(f.mouse_x, 0, f.width, 0, 1023, clamp=True))
    if _ready and (_asked is None or f.millis() - _asked_at > 500):      # one question at a time
        _link.write(("READ " + pin + "\n").encode())
        _asked, _asked_at = pin, f.millis()
    return _values.get(pin, 512)
