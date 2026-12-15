"""The 2D world a learner uses: funground's units in, Box2D underneath.

A learner thinks in funground's terms: pixels, degrees, y growing downwards, `draw()` once a frame. Box2D
thinks in metres, radians and y growing upwards, and wants a fixed time step. This module is the translation,
and it never imports box2d (that is `_box2d.py`).

  * Units. `scale` pixels make one metre (default 50). Box2D is tuned for objects from about 0.1 m to 10 m,
    so a 30-pixel ball is a 0.6 m ball, which behaves well. Gravity is in metres per second squared, like
    the real one: 9.8 is the Earth's.
  * Time. `update()` adds the frame's time to an accumulator and takes as many fixed steps of `step_size`
    (1/60 s) as fit; the rest waits for the next frame. So the simulation does not depend on the frame rate.
  * Drawing. `draw()` draws each body with ordinary funground calls, so it becomes funground's draw-op IR
    like any other drawing, and renders on a computer and in the browser alike. A body's `look`, if set,
    replaces its plain shape: the physics shape and what is drawn are independent.
"""
from __future__ import annotations

import math
from collections.abc import Callable

import funground as f

from . import _box2d as engine
from ._box2d import Material

MAX_STEPS_PER_UPDATE = 8           # after a long pause (a dragged window), catch up at most this much


class Body:
    """One thing in the world: a ball or a box. Positions are its centre, in pixels."""

    def __init__(self, world: "World", native, shape: str, size: tuple[float, ...], fixed: bool) -> None:
        self._world = world
        self.native = native               # the Box2D body: the escape hatch for anything not offered here
        self.shape = shape                 # "ball" or "box"
        self.size = size                   # (diameter,) or (width, height), in pixels
        self.fixed = fixed
        self.fill = "tomato" if not fixed else "dimgray"
        self.stroke = None
        self.look: Callable[["Body"], None] | None = None   # draws the body at (0, 0), already turned
        self.data = None                   # anything the learner wants to keep with the body
        self._start = (self._pose(), (0.0, 0.0, 0.0))

    # ---- where it is and how it moves, in funground's units
    def _pose(self) -> tuple[float, float, float]:
        return engine.get_pose(self.native)

    @property
    def x(self) -> float:
        return self._world._to_px(self._pose()[0])

    @property
    def y(self) -> float:
        return -self._world._to_px(self._pose()[1])

    @property
    def angle(self) -> float:
        """In degrees, clockwise on the screen, as f.rotate() takes it."""
        return -math.degrees(self._pose()[2])

    def move_to(self, x: float, y: float, angle: float | None = None) -> None:
        w = self._world
        a = self._pose()[2] if angle is None else -math.radians(angle)
        engine.set_pose(self.native, w._to_m(x), -w._to_m(y), a)
        engine.wake(self.native)

    @property
    def velocity(self) -> tuple[float, float]:
        vx, vy = engine.get_velocity(self.native)
        return self._world._to_px(vx), -self._world._to_px(vy)

    @velocity.setter
    def velocity(self, value: tuple[float, float]) -> None:
        w = self._world
        engine.set_velocity(self.native, w._to_m(value[0]), -w._to_m(value[1]), engine.get_spin(self.native))

    def push(self, x: float, y: float) -> None:
        """Give it a kick: a change of speed in pixels per second, scaled by nothing but its own mass."""
        w = self._world
        mass = engine.get_mass(self.native)
        engine.push(self.native, w._to_m(x) * mass, -w._to_m(y) * mass)

    def remove(self) -> None:
        self._world._remove(self)

    # ---- drawing
    def draw(self) -> None:
        f.push()
        f.translate(self.x, self.y)
        f.rotate(self.angle)
        if self.look is not None:
            self.look(self)
        else:
            f.fill(self.fill)
            if self.stroke is None:
                f.no_stroke()
            else:
                f.stroke(self.stroke)
            if self.shape == "ball":
                f.circle(0, 0, self.size[0])
                f.stroke(0, 0, 0, 60)          # a radius line, so turning shows
                f.line(0, 0, self.size[0] / 2, 0)
            else:
                f.rect(-self.size[0] / 2, -self.size[1] / 2, self.size[0], self.size[1])
        f.pop()

    def __repr__(self) -> str:
        return f"<Body {self.shape} at ({self.x:.0f}, {self.y:.0f})>"


class World:
    """A 2D physics world drawn with funground.

    world = World(gravity=9.8, scale=50)
    floor = world.box(300, 390, 600, 20, fixed=True)
    ball = world.ball(300, 50, 40, bounce=0.8)
    then, in draw(): world.update() and world.draw().
    """

    def __init__(self, gravity: float | tuple[float, float] = 9.8, scale: float = 50, step_size: float = 1 / 60) -> None:
        if scale <= 0 or step_size <= 0:
            raise ValueError("scale and step_size must be above 0")
        gx, gy = (0.0, gravity) if isinstance(gravity, (int, float)) else gravity
        self.scale = float(scale)
        self.step_size = float(step_size)
        self.speed = 1.0                    # 0.5 is slow motion, 2 is double speed
        self.running = True                 # False pauses update(); step() still works
        self.time = 0.0                     # simulated seconds since the start or the last reset
        self._gravity = (gx, -gy)           # funground's y down becomes Box2D's y up
        self._engine = engine.Engine(self._gravity)
        self._bodies: list[Body] = []
        self._by_native: dict[int, Body] = {}
        self._waiting = 0.0
        self._touches: list[tuple[Body, Body]] = []

    @property
    def native(self):
        """The Box2D world itself, for what this small API does not offer."""
        return self._engine.native

    @property
    def bodies(self) -> list[Body]:
        return list(self._bodies)

    # ---- units
    def _to_m(self, pixels: float) -> float:
        return pixels / self.scale

    def _to_px(self, metres: float) -> float:
        return metres * self.scale

    # ---- making bodies
    def ball(self, x: float, y: float, diameter: float, *, fixed: bool = False, density: float = 1.0,
             friction: float = 0.6, bounce: float = 0.0, angle: float = 0.0) -> Body:
        if diameter <= 0:
            raise ValueError("a ball's diameter must be above 0")
        native = self._engine.add_circle(self._kind(fixed), self._to_m(x), -self._to_m(y), -math.radians(angle),
                                         self._to_m(diameter / 2), Material(density, friction, bounce))
        return self._keep(Body(self, native, "ball", (diameter,), fixed))

    def box(self, x: float, y: float, width: float, height: float, *, fixed: bool = False, density: float = 1.0,
            friction: float = 0.6, bounce: float = 0.0, angle: float = 0.0) -> Body:
        """A box by its centre (not its corner, as f.rect is): bodies turn about their centre."""
        if width <= 0 or height <= 0:
            raise ValueError("a box's width and height must be above 0")
        native = self._engine.add_box(self._kind(fixed), self._to_m(x), -self._to_m(y), -math.radians(angle),
                                      self._to_m(width), self._to_m(height), Material(density, friction, bounce))
        return self._keep(Body(self, native, "box", (width, height), fixed))

    def walls(self, width: float, height: float, thickness: float = 20) -> list[Body]:
        """Four fixed walls just inside a width x height canvas."""
        t = thickness
        return [self.box(width / 2, height - t / 2, width, t, fixed=True),
                self.box(width / 2, t / 2, width, t, fixed=True),
                self.box(t / 2, height / 2, t, height, fixed=True),
                self.box(width - t / 2, height / 2, t, height, fixed=True)]

    @staticmethod
    def _kind(fixed: bool) -> str:
        return "static" if fixed else "dynamic"

    def _keep(self, body: Body) -> Body:
        self._bodies.append(body)
        self._by_native[id(body.native)] = body
        return body

    def _remove(self, body: Body) -> None:
        self._bodies.remove(body)
        self._by_native.pop(id(body.native), None)
        self._engine.remove(body.native)

    # ---- time
    def step(self) -> None:
        """One fixed step of step_size seconds, paused or not: for stepping frame by frame."""
        self._engine.step(self.step_size)
        self.time += self.step_size
        self._touches.extend(self._pairs())

    def update(self, seconds: float | None = None) -> int:
        """Move the world on by this frame's time (f.delta_time unless given), in fixed steps.

        Returns how many steps were taken. Does nothing while `running` is False.
        """
        self._touches = []
        if not self.running:
            return 0
        elapsed = f.delta_time if seconds is None else seconds
        self._waiting = min(self._waiting + max(elapsed, 0.0) * self.speed, MAX_STEPS_PER_UPDATE * self.step_size)
        steps = 0
        while self._waiting >= self.step_size - 1e-9:
            self.step()
            self._waiting -= self.step_size
            steps += 1
        return steps

    def reset(self) -> None:
        """Put every body back where it was made, still, and the clock to 0."""
        for body in self._bodies:
            (x, y, a), _ = body._start
            engine.set_pose(body.native, x, y, a)
            engine.set_velocity(body.native, 0.0, 0.0, 0.0)
            engine.wake(body.native)
        self.time = 0.0
        self._waiting = 0.0
        self._touches = []

    # ---- what happened
    def touches(self) -> list[tuple[Body, Body]]:
        """The pairs of bodies that began to touch during the last update()."""
        return list(self._touches)

    def _pairs(self) -> list[tuple[Body, Body]]:
        found = []
        for a, b in self._engine.touches_begun():
            body_a, body_b = self._by_native.get(id(a)), self._by_native.get(id(b))
            if body_a is not None and body_b is not None:
                found.append((body_a, body_b))
        return found

    def body_at(self, x: float, y: float) -> Body | None:
        """The topmost body under a point (the mouse, say), or None."""
        point = (self._to_m(x), -self._to_m(y))
        for body in reversed(self._bodies):
            if engine.contains(body.native, point):
                return body
        return None

    def state_hash(self) -> int:
        """A number that changes with any change in the simulation: two runs that agree give the same one."""
        return self._engine.state_hash()

    # ---- drawing
    def draw(self) -> None:
        for body in self._bodies:
            body.draw()
