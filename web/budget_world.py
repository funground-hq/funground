"""A world for measuring (FP-41): `bodies` shapes (from the page's ?bodies=N) dropped in a heap, then left to
rest in a pile, which keeps every contact busy. No bodies are added or removed while it runs.
"""
import random

from funground_physics import three

options = {}            # set by the worker from the page's query string


def setup():
    rng = random.Random(3)
    n = int(options.get("bodies", 30))
    world = three.World()
    world.ground(size=10)
    world.view.look((0, -6, 4), (0, 0, 0.5))
    side = max(1, round(n ** (1 / 3) + 0.5))
    for i in range(n):
        x, y, z = (i % side - side / 2) * 0.45, (i // side % side - side / 2) * 0.45, 0.4 + (i // side ** 2) * 0.45
        kind = i % 3
        if kind == 0:
            world.ball((x, y, z), 0.35, color="tomato")
        elif kind == 1:
            world.box((x, y, z), (0.35, 0.3, 0.25), rotation=(rng.uniform(0, 30), 0, 0), color="steelblue")
        else:
            world.capsule((x - 0.12, y, z), (x + 0.12, y, z), 0.18, color="goldenrod")
    return world


def update(world, seconds):
    world.update(seconds)
