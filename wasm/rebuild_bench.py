"""FP-61: what adding a body costs, natively and in Pyodide (by wasm/run_py.mjs). Prints one JSON line.

A world of N bodies resting in a heap; then one ball is added, as a sketch would. Measured: the whole rebuild
(Python builds an MjSpec, MuJoCo compiles it, the state is copied over), and its parts; and MuJoCo's own
incremental route, MjSpec.recompile, which keeps the spec and copies the state itself.
"""
import json
import time

import mujoco

from funground_physics import three
from funground_physics.three import _mujoco as engine


def heap(n):
    world = three.World()
    world.ground()
    for i in range(n):
        x, y, z = (i % 4 - 1.5) * 0.45, (i // 4 % 4 - 1.5) * 0.45, 0.4 + (i // 16) * 0.45
        [world.ball, lambda p, d, **k: world.box(p, (d, d * 0.8, d * 0.6), **k)][i % 2]((x, y, z), 0.35)
    for _ in range(30):
        world.step()
    return world


def ms(f, repeat=5):
    best = float("inf")
    for _ in range(repeat):
        t = time.perf_counter()
        f()
        best = min(best, (time.perf_counter() - t) * 1000)
    return round(best, 2)


out = {}
for n in (10, 40, 80):
    world = heap(n)

    def add_one():
        world.ball((0, 0, 3), 0.3)
        world._ensure()
    whole = ms(add_one)
    b = world._built
    compile_only = ms(lambda: b.spec.compile())
    build_only = ms(lambda: engine.build(world, world.substeps))      # Python spec + compile + forward

    spec = b.spec
    model, data = b.model, b.data
    counter = [0]

    def recompile_one():
        counter[0] += 1
        body = spec.worldbody.add_body(name=f"extra{counter[0]}", pos=[0, 0, 3])
        body.add_freejoint()
        body.add_geom(type=mujoco.mjtGeom.mjGEOM_SPHERE, size=[0.15, 0, 0])
        nonlocal_model = spec.recompile(model, data)
        return nonlocal_model
    recompile = ms(lambda: recompile_one())
    out[n] = {"rebuild_ms": whole, "build_ms": build_only, "compile_ms": compile_only,
              "python_ms": round(build_only - compile_only, 2), "recompile_ms": recompile}
print(json.dumps(out))
