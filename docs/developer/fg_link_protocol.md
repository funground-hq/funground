# fg_link 2: the conversation between Python and the board

**Design note, 17 Dec 2026, sprint 38.** Backlog DEV-26 (Python side) and CIR-24 (simulated Uno); story numbers
are to be issued by the organisation session. It fixes the conversation **once**, so that the Python module
(funground, DEV-26) and the simulated Uno (funground-circuits, CIR-24) build to the same rules. Merge order:
DEV-26 first, then CIR-24. The firmware is `examples/lessons/board/fg_link/fg_link/fg_link.ino` (S-458); where
this note and the firmware disagree, the firmware is right and this note is corrected.

```
 Python (desktop, or Play's worker)                 the board (a real Uno, or the simulated one)
 ──────────────────────────────────                 ────────────────────────────────────────────
 send("LED 1")  ── queued, never waits ──►  "LED 1\n"  ──►  one command, one reply, in order
 listen()  every frame  ◄── "OK LED 1\n" ◄────────────────  replies
                        ◄── "PIN 4 0\n"  ◄────────────────  and unasked lines, whenever they happen
```

## 1. Lines

- Plain ASCII text at **115200 baud**, one line per message, ending in `\n`. A `\r` before it is ignored, and so are
  empty lines.
- A command is at most **63 characters**. The board upper-cases what it reads, so `led 1` works as well as `LED 1`.
- Words are separated by one or more spaces. Pins are `2`–`13` or `A0`–`A5`. Pins 0 and 1 carry the cable and are
  refused.

## 2. Every line the board sends is one of two kinds

| Kind | First word | Lines | When |
|---|---|---|---|
| **Reply**: exactly one for each command, in the order the commands were sent | `OK` | `OK <the command as understood>` | the command was done |
| | `ERR` | `ERR <the command> <why, in plain words>` | the command was refused; nothing changed |
| | `UNO` | `UNO fg_link 2` | `HELLO` |
| | `CAPS` | `CAPS DOUT DIN AIN PWM TONE SERVO WATCH PULSE SHIFT STEP DHT I2C COUNT` | `CAPS` |
| | `PIN`, `A0`–`A5` | `PIN 2 1`, `A0 512` | `READ` |
| | `CM` | `CM 7 23` (`-1`: no echo) | `PULSE` |
| | `DHT` | `DHT 5 24 61` (°C, % humidity) | `DHT` |
| | `I2C` | `I2C 104 1 2 3 4 5 6` | `I2C R` |
| | `COUNT` | `COUNT 2 117` | `COUNT 2 ?` |
| **Unasked**: the board speaks by itself | `READY` | `READY uno fg_link 2` | after a restart (opening the cable restarts an Uno) |
| | `WIRE` | `WIRE 1`, `WIRE 0` | pin 2 joined to GND or let go (line_link's report, until pin 2 is used or `STOP`) |
| | `PIN`, `A0`–`A5` | `PIN 4 0`, `A0 530` | a watched pin changed (`WATCH`) |
| | `DONE` | `DONE STEP` | a stepper finished (after its `OK STEP`) |

**The one overlap, and its rule.** `PIN` and `A0`–`A5` lines are both replies (to `READ`) and unasked (from
`WATCH`). A `PIN p` or `A<n>` line answers the **oldest unanswered `READ` of that pin**, if there is one;
otherwise it is unasked. Either way it is the pin's newest value.

**Matching replies.** Every other reply answers the oldest unanswered command. The board handles commands one at
a time and in order, so counting is enough; no ids are needed.

## 3. The Python side never waits (DEV-26: `examples/lessons/board/uno.py`)

- `send(line)` puts the line in a queue and returns at once. Lines go out in `listen()`, once the board is ready.
- `listen()` is called every frame. It reads what has arrived without blocking, splits it into whole lines, keeps
  the last part for the next frame, and handles each line by § 2. It returns at once if nothing has arrived.
- **Ready:** the board is ready after `READY`, or 3 s after the cable opened (a board that does not restart never
  says it). Then `HELLO` is sent first. If the reply is not `UNO fg_link 2` (for example `UNO line_link 1`,
  or an `ERR`), the module says so: *"This board runs line_link 1. Load fg_link to use PWM."*. It names the first
  thing the sketch asked for that the older firmware cannot do.
- **Abilities:** before sending a command whose ability is not in the board's `CAPS`, the module refuses it with
  the board's own words: *"This board cannot STEP: its firmware does not list it."*
- **No answer:** a command with no reply after **1 s** is reported once: *"The board did not answer `PWM 9 128`
  within 1 s. Is it running fg_link?"*. Later replies are still matched by § 2.
- **Lost board:** if a read or write fails, the link is closed, the queue is kept, and the module says: *"The board
  was disconnected. Plug it in and press Connect."* (the same words as Play's Connect bar, S-343).
- **Same text everywhere:** these messages are the same on the desktop (pyserial) and in Play (S-343's `serial`
  stand-in). Only how the cable is opened differs.
- **Numbers are the board's own:** 0–1023 for `A0`, 0–255 for `PWM`, centimetres for `CM`. Conversions to volts
  or degrees happen in Python, with an honest-model line (ADR-P3) saying which reference voltage was assumed.

## 4. The simulated Uno speaks the same lines (CIR-24)

- It sends **the same lines, character for character**, including `READY uno fg_link 2` and the first `WIRE` line
  at start, and the `ERR` reasons copied from the firmware. A test in funground-circuits feeds both the firmware's
  emulator harness (`fg_link/test/harness.c`) and the simulated Uno the same commands, and compares the replies.
- **Time:** the conversation runs on the core clock (ADR-P2). A line that arrives during step `[tₙ, tₙ₊₁]` is
  handled as an event at `tₙ₊₁` (§ 4.1), and its reply is published at the end of that step. So a reply comes one
  step (16.7 ms) after its command. The real board takes about 1 ms. The simulator says so in one `model` line:
  *"replies arrive at the next step, 16.7 ms later; a real Uno takes about 1 ms"*.
- **Watches** report at the step where the change happened, with the firmware's settle time and analogue step.
  Analogue watches are checked at most every 20 ms, as on the board.

## 5. The transcript (shared by DEV-27 and the simulator)

Both sides can keep a transcript, one line per message: the time in seconds since the cable opened, the
direction (`>` to the board, `<` from it), and the text.

```
0.000 < READY uno fg_link 2
0.001 < WIRE 0
0.016 > HELLO
0.017 < UNO fg_link 2
0.033 > LED 1
0.034 < OK LED 1
```

A transcript from the real board and one from the simulator, for the same sketch, differ only in their times.
That is the check DEV-22 builds on.

## 6. What changes need

| Change | Needs |
|---|---|
| A new command (`NEO`, `IR`, …, DEV-28) | its reply lines added to § 2, the firmware, the simulator and the shared test; `CAPS` gains its word |
| A new unasked line | a row in § 2 and the overlap rule checked again |
| A change to a reply's words | a new `fg_link` version number (`UNO fg_link 3`), since saved transcripts and the simulator compare text |
