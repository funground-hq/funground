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

# FP-40: a dented solid. A square cup, split into boxes, catches a ball; the pieces and the result must match.
from funground_physics.three import Mesh
from funground_physics.three._pieces import _cache, box_pieces


def square_cup(a=0.25, b=0.2, h=0.4, f=0.05):
    sq = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    v = [(r * x, r * y, z) for r, z in ((a, 0), (a, h), (b, h), (b, f)) for x, y in sq]
    ob, ot, it, fl = ([4 * k + i for i in range(4)] for k in range(4))
    quads = [ob[::-1], fl] + [q for i in range(4) for j in [(i + 1) % 4]
                              for q in ([ob[i], ob[j], ot[j], ot[i]], [ot[i], ot[j], it[j], it[i]],
                                        [it[i], it[j], fl[j], fl[i]])]
    return Mesh(v, [t for p, q, r, s in quads for t in ((p, q, r), (p, r, s))])


_cache.clear()
started = time.perf_counter()
pieces = box_pieces(square_cup())
ms_to_split = (time.perf_counter() - started) * 1000
cup_world = three.World()
cup_world.ground()
cup_world.mesh((0, 0, 0), square_cup(), collide="pieces", fixed=True)
ball = cup_world.ball((0.01, 0, 0.8), 0.15)
for _ in range(120):
    cup_world.step()

# FP-61: bodies added and removed on the way (the incremental path, ADR-0026) must give the same world too.
churn = three.World()
churn.ground()
churn_bodies = [churn.ball((i * 0.3 - 1, 0, 1 + i * 0.2), 0.25) for i in range(8)]
for k in range(10):
    for _ in range(15):
        churn.step()
    churn_bodies.append(churn.box((0.1 * k - 0.5, 0.2, 2.5), (0.3, 0.2, 0.2), rotation=(7 * k, 0, 0)))
    churn_bodies.pop(0).remove()

print(json.dumps({"python": platform.python_version(), "platform": platform.machine() or platform.system(),
                  "state_hash": f"{state_hash:016x}", "ms_per_step": round(ms_per_step, 3),
                  "ms_per_frame_message": round(ms_per_frame_message, 3), "frame_bytes": frame_bytes,
                  "first_messages_bytes": len(json.dumps(first)), "steps": world.steps,
                  "cup_pieces": len(pieces), "cup_ms_to_split": round(ms_to_split, 2),
                  "cup_state_hash": f"{cup_world.state_hash():016x}", "cup_ball_in": ball.z < 0.4,
                  "churn_state_hash": f"{churn.state_hash():016x}", "churn_builds": churn._builds}))
