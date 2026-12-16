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

from typing import TYPE_CHECKING

_2D = {"World": "_world2d", "Hit": "_world2d", "Body": "_body2d", "Joint": "_joints2d", "Hinge": "_joints2d",
       "Spring": "_joints2d", "Rod": "_joints2d", "Slider": "_joints2d", "Weld": "_joints2d", "WheelJoint": "_joints2d"}


def __getattr__(name):
    # The 2D names import Box2D, so they load when first asked for: `from funground_physics import three` then
    # needs neither Box2D nor its cffi, which a 3D-only browser page would otherwise download for nothing.
    if name in _2D:
        from importlib import import_module
        value = getattr(import_module(f".{_2D[name]}", __name__), name)
        globals()[name] = value
        return value
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__():
    return sorted([*globals(), *_2D])


if TYPE_CHECKING:
    from ._body2d import Body
    from ._joints2d import Hinge, Joint, Rod, Slider, Spring, Weld, WheelJoint
    from ._world2d import Hit, World

__all__ = ["World", "Body", "Hit", "Joint", "Hinge", "Spring", "Rod", "Slider", "Weld", "WheelJoint"]
__version__ = "0.1.0.dev0"
