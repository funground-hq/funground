"""FP-33: one 3D scene, run the same way natively and in Pyodide (by wasm/three_smoke.mjs); prints one JSON line.

    python wasm/three_scene.py         # native: the state_hash the browser must match

Twenty bodies fall on a floor and are stepped 300 times (5 s); then frames are turned into wire messages.
No FunGround and no Box2D are needed.
"""
import json
import platform
import time

from funground_physics import three

world = three.World()
world.ground()
for i in range(20):
    x, y = (i % 5) * 0.7 - 1.4, (i // 5) * 0.7 - 1.0
    if i % 3 == 0:
        world.ball((x, y, 1 + i * 0.15), 0.4, color="tomato", bounce=0.3)
    elif i % 3 == 1:
        world.box((x, y, 1 + i * 0.15), (0.4, 0.3, 0.25), rotation=(10 * i, 5 * i, 0), color="steelblue")
    else:
        world.capsule((x - 0.2, y, 1 + i * 0.15), (x + 0.2, y, 1 + i * 0.15), 0.2, color="goldenrod")

started = time.perf_counter()
for _ in range(300):
    world.step()
ms_per_step = (time.perf_counter() - started) * 1000 / 300
state_hash = world.state_hash()

sender = three.WireSender()
first = sender.messages(world)
started = time.perf_counter()
for _ in range(60):
    world.step()
    messages = sender.messages(world)
ms_per_frame_message = (time.perf_counter() - started) * 1000 / 60 - ms_per_step
frame_bytes = len(json.dumps(messages[-1]))

print(json.dumps({"python": platform.python_version(), "platform": platform.machine() or platform.system(),
                  "state_hash": f"{state_hash:016x}", "ms_per_step": round(ms_per_step, 3),
                  "ms_per_frame_message": round(ms_per_frame_message, 3), "frame_bytes": frame_bytes,
                  "first_messages_bytes": len(json.dumps(first)), "steps": world.steps}))
