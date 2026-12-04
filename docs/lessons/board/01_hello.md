# Board lesson 1: Meet the board

*Board · 30 minutes, with an adult the first time*

**You will** get to know an Arduino Uno, put a program on it, and see it answer your sketch.

**Open it:** [the sketch, `01_hello.py`](../../../examples/lessons/board/01_hello.py)

## What is a board?

A **board** is a very small computer. It has no screen and no keyboard. What it has is **pins**: metal holes you can
push wires into. Through its pins it can switch a light on, feel a wire being touched, or measure how hard something
is pressed. A sketch on your computer can do none of that by itself. Together they can.

![An Arduino Uno seen from above, with its USB socket, L light, pin 2, 5V, GND and A0 named](images/uno.png)

Hold your board the same way round as the picture, with the silver USB socket on the left. Find each of these:

- **The USB socket.** The cable from your computer goes in here. It carries power to the board, and it carries the
  messages between the board and your sketch.
- **The L light.** A tiny light with the letter L beside it. It belongs to the board. You will switch it in lesson 2.
- **The numbered pins, 0 to 13**, along the top edge. Each can be on or off, like a switch. You will use **pin 2**.
- **The power pins**, along the bottom edge. **5V** is where electricity comes out, a little like the + end of a
  battery. **GND**, short for ground, is where it goes back in, like the − end.
- **The measuring pins, A0 to A5.** Each can measure how much electricity reaches it, as a number from 0 to 1023.
- **The chip.** The long black part. It runs the board's program.

**Is it safe?** Yes. The board runs on 5 volts from the USB cable, about the same as three AA batteries. You can
touch any part of it. Stand it on a piece of card, not on metal, so nothing underneath can join two pins by accident.

## What you need

- An Arduino Uno and its USB cable. Some cables only charge a phone and carry no messages. If nothing works, try
  another cable.
- A computer with Chrome or Edge. A phone cannot talk to a board.

## How a sketch and a board talk

![A computer running a sketch and a board, joined by a cable. The sketch sends the line LED 1 to the board. The board sends the line WIRE 1 to the sketch.](images/sketch_and_board.png)

They send each other short **lines of text** along the USB cable, like notes passed in class. The sketch writes
`LED 1` and the board switches its light on. The board writes `WIRE 1` and the sketch knows a wire was touched.

A board only understands the notes its own program knows. So first the board needs a program.

## Put the program on the board

The board's program is called **line_link**. You put it on the board once. The board remembers it, even with the
cable pulled out, and it serves all four lessons. Do this part with an adult.

1. Install the free **Arduino IDE** on the computer. It is the program that puts programs on boards.
2. Get [`line_link.ino`](../../../examples/lessons/board/line_link/line_link.ino) and open it in the Arduino IDE.
3. Plug the board in. A small green light on the board comes on: it has power.
4. In the Arduino IDE, choose the board **Arduino Uno** and its **port**. The port is the name the computer gives
   the cable, such as COM4.
5. Press **Upload**, the button with an arrow. Two small lights on the board flicker while the program goes across.
   When they stop, the board is ready.

## Run it

1. Open the sketch in Play, on the computer.
2. Press **Run**. Then press **Connect** and choose your board from the list.
3. Wait two seconds. The board restarts each time a sketch connects to it.

You should see: **The board says: UNO line_link 1**. Your sketch said `HELLO`, and the board answered with its name.
You have just had a conversation with a board.

On your own computer, without Play: install the serial library once with `python -m pip install pyserial`, keep
`board.py` beside the sketch, and change `"COM4"` to your board's port.

## How it works

- `import board` brings in a helper, `board.py`, that knows how to pass notes to the board.
- `board.connect("COM4")` opens the cable. It runs once, in `setup()`.
- `board.send("HELLO")` writes the note `HELLO`.
- `board.listen()` runs in every frame. It reads any notes the board has sent back.
- `board.last` is the last note the board sent. The sketch draws it on the canvas.

## When nothing happens

- **It still says "nothing yet".** Wait two seconds. Then check that you pressed Connect and chose the board.
- **The board is not in the list.** Try another USB cable, and another USB socket on the computer.
- **"The port is busy."** Only one program can talk to the board at a time. Close the Arduino IDE's Serial Monitor.
- **It says something strange.** The board has a different program on it. Upload `line_link` again.

## Your turn

Change `"HELLO"` to `"LED 1"` and run the sketch. What does the board say? Look at the L light.

## Next

**[Board lesson 2: Click to switch on the board's light →](02_light.md)**
