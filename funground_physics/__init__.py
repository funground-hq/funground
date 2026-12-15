"""funground-physics: physics for funground sketches, games and learning experiments (a prototype).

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

`world.native` and `body.native` are the Box2D objects themselves, for anything this API leaves out.
3D is in `funground_physics.three` and learning environments in `funground_physics.learn`.
"""
from __future__ import annotations

from ._body2d import Body
from ._joints2d import Hinge, Joint, Rod, Slider, Spring, Weld, WheelJoint
from ._world2d import Hit, World

__all__ = ["World", "Body", "Hit", "Joint", "Hinge", "Spring", "Rod", "Slider", "Weld", "WheelJoint"]
__version__ = "0.1.0.dev0"
