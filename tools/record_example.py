"""Record an example sketch to a GIF without a window: python tools/record_example.py EXAMPLE OUT.gif [SECONDS].

For looking at a change, not for tests. It runs the example's own source, with the last `f.run()` replaced so the
sketch records itself for SECONDS and then stops.
"""
import os
import sys

os.environ.setdefault("FUNGROUND_HEADLESS", "1")
example, out = sys.argv[1], sys.argv[2]
seconds = float(sys.argv[3]) if len(sys.argv) > 3 else 5.0
# Without a window f.delta_time is the real time a frame took, far shorter than 1/60 s, so the recording would be
# in slow motion. Here every frame counts as 1/60 s, as it does on screen.
import funground_physics

_update = funground_physics.World.update
funground_physics.World.update = lambda self, seconds=None: _update(self, 1 / 60 if seconds is None else seconds)

source = open(example, encoding="utf-8").read()
head, _, tail = source.rpartition("f.run()")
source = head + (
    "_example_setup = setup\n"
    "def setup():\n"
    "    _example_setup()\n"
    f"    f.save_gif({out!r}, {seconds})\n"
    f"f.run(max_frames={int(seconds * 60) + 2})\n" + tail)
sys.path.insert(0, os.path.dirname(os.path.abspath(example)))
exec(compile(source, example, "exec"), {"__name__": "__main__"})
