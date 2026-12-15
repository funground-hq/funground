"""funground-physics: physics for funground sketches (a prototype, not yet a released package).

2D, with Box2D:

    import funground as f
    from funground_physics import World

    world = World()                       # gravity 9.8 downwards, 50 pixels to a metre

    def setup():
        f.size(600, 400)
        world.walls(f.width, f.height)
        world.ball(300, 80, 40, bounce=0.8)

    def draw():
        f.background("ivory")
        world.update()                    # fixed steps of 1/60 s, whatever the frame rate
        world.draw()                      # ordinary funground drawing

    f.run()

`world.native` and `body.native` are the Box2D objects themselves, for anything this small API leaves out.
"""
from __future__ import annotations

from ._world2d import Body, World

__all__ = ["World", "Body"]
__version__ = "0.0.1.dev0"
