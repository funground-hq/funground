"""One body in a 2D world, in funground's units. It never imports box2d: it calls `_box2d`."""
from __future__ import annotations

import math
from collections.abc import Callable, Iterable
from typing import TYPE_CHECKING

from . import _box2d as engine
from ._box2d import MAX_POLYGON_POINTS, Material

if TYPE_CHECKING:
    from ._world2d import World


class Body:
    """A thing in the world. Its position (x, y) is its origin, which for a ball or a box is its centre.

    Made by the world (world.ball, world.box, ...), never directly. It can be given more shapes with add_ball,
    add_box, add_polygon and add_capsule, which makes one rigid body of several parts.
    """

    def __init__(self, world: "World", native, kind: str, layer: str) -> None:
        self._world = world
        self.native = native               # the Box2D body: the escape hatch for anything not offered here
        self.kind = kind                   # "dynamic", "static" (fixed) or "kinematic" (scripted)
        self._layer = layer
        self.parts: list[tuple] = []       # what was added, in pixels around the origin, for drawing
        self.fill = "dimgray" if kind == "static" else "tomato"
        self.stroke = None
        self.stroke_width = 1.0
        self.look: Callable[["Body"], None] | None = None   # draws the body at (0, 0), already turned
        self.visible = True
        self.data = None                   # anything the learner wants to keep with the body
        self.name = ""
        self._start = engine.get_pose(native)
        self._accel = [0.0, 0.0]           # thrust() owed this update, in Box2D units
        self._angular = 0.0

    # ---- what kind of body
    @property
    def fixed(self) -> bool:
        return self.kind == "static"

    @property
    def scripted(self) -> bool:
        return self.kind == "kinematic"

    @property
    def world(self) -> "World":
        return self._world

    # ---- adding shapes (all in pixels, around the body's origin, before it turns)
    def _filter(self) -> tuple[int, int]:
        return self._world._filter_of(self._layer)

    def add_ball(self, x: float, y: float, diameter: float, *, density: float = 1.0, friction: float = 0.6,
                 bounce: float = 0.0, sensor: bool = False) -> "Body":
        if diameter <= 0:
            raise ValueError("a ball's diameter must be above 0")
        w = self._world
        self._world._engine.add_circle(self.native, w._to_m(diameter / 2), Material(density, friction, bounce),
                                       sensor, *self._filter(), centre=w._point_m(x, y))
        self.parts.append(("ball", x, y, diameter, sensor))
        return self

    def add_box(self, x: float, y: float, width: float, height: float, *, angle: float = 0.0,
                density: float = 1.0, friction: float = 0.6, bounce: float = 0.0, rounded: float = 0.0,
                sensor: bool = False) -> "Body":
        if width <= 0 or height <= 0:
            raise ValueError("a box's width and height must be above 0")
        if rounded < 0 or 2 * rounded >= min(width, height):
            raise ValueError("rounded must be from 0 to under half the box's smaller side")
        w = self._world
        # Box2D grows a rounded box by its radius, so the core box is smaller by the rounding on each side.
        self._world._engine.add_box(self.native, w._to_m(width - 2 * rounded), w._to_m(height - 2 * rounded),
                                    Material(density, friction, bounce), sensor, *self._filter(),
                                    centre=w._point_m(x, y), angle=-math.radians(angle), radius=w._to_m(rounded))
        self.parts.append(("box", x, y, width, height, angle, rounded, sensor))
        return self

    def add_polygon(self, points: Iterable[tuple[float, float]], *, density: float = 1.0, friction: float = 0.6,
                    bounce: float = 0.0, sensor: bool = False) -> "Body":
        pts = [(float(px), float(py)) for px, py in points]
        if not 3 <= len(pts) <= MAX_POLYGON_POINTS:
            raise ValueError(f"a polygon needs 3 to {MAX_POLYGON_POINTS} points; for more, join several "
                             "polygons in one body with add_polygon, or use world.ground for fixed outlines")
        if not _is_convex(pts):
            raise ValueError("a polygon's points must go round a convex shape (no dents); split a dented shape "
                             "into convex pieces with several add_polygon calls")
        w = self._world
        self._world._engine.add_polygon(self.native, [w._point_m(px, py) for px, py in pts],
                                        Material(density, friction, bounce), sensor, *self._filter())
        self.parts.append(("polygon", tuple(pts), sensor))
        return self

    def add_capsule(self, length: float, thickness: float, *, x: float = 0.0, y: float = 0.0, angle: float = 0.0,
                    density: float = 1.0, friction: float = 0.6, bounce: float = 0.0,
                    sensor: bool = False) -> "Body":
        if thickness <= 0 or length < thickness:
            raise ValueError("a capsule's thickness must be above 0, and its length at least its thickness")
        half = (length - thickness) / 2
        c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        p1, p2 = (x - half * c, y - half * s), (x + half * c, y + half * s)
        w = self._world
        self._world._engine.add_capsule(self.native, w._point_m(*p1), w._point_m(*p2), w._to_m(thickness / 2),
                                        Material(density, friction, bounce), sensor, *self._filter())
        self.parts.append(("capsule", p1, p2, thickness, sensor))
        return self

    def add_line(self, x1: float, y1: float, x2: float, y2: float, *, friction: float = 0.6,
                 bounce: float = 0.0) -> "Body":
        w = self._world
        self._world._engine.add_segment(self.native, w._point_m(x1, y1), w._point_m(x2, y2),
                                        Material(1.0, friction, bounce), *self._filter())
        self.parts.append(("line", (x1, y1), (x2, y2)))
        return self

    def add_ground(self, points: Iterable[tuple[float, float]], *, loop: bool = False, inside: bool = True,
                   flip: bool = False, friction: float = 0.6, bounce: float = 0.0) -> "Body":
        """Box2D's chains are one-sided, so the order of the points is chosen here: an open line is solid seen
        from above (flip=True: from below); a loop keeps bodies inside it (inside=False: outside it)."""
        pts = [(float(px), float(py)) for px, py in points]
        if len(pts) < (3 if loop else 2):
            raise ValueError("ground needs at least 2 points (3 for a loop)")
        if not loop and len(pts) == 2:            # Box2D's chains need 4 points: a straight piece is a line
            return self.add_line(*pts[0], *pts[1], friction=friction, bounce=bounce)
        w = self._world
        if not loop and len(pts) == 3:
            mid = ((pts[1][0] + pts[2][0]) / 2, (pts[1][1] + pts[2][1]) / 2)
            pts = [pts[0], pts[1], mid, pts[2]]
        native_pts = [w._point_m(px, py) for px, py in pts]
        if loop:
            area = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(native_pts, native_pts[1:] + native_pts[:1]))
            clockwise = area < 0                       # in Box2D's y-up frame
            if clockwise != inside:                    # clockwise keeps bodies in, anticlockwise keeps them out
                native_pts.reverse()
        else:
            right_to_left = native_pts[0][0] > native_pts[-1][0]
            if right_to_left == flip:                  # right to left is solid from above
                native_pts.reverse()
        self._world._engine.add_chain(self.native, native_pts, loop, Material(1.0, friction, bounce),
                                      *self._filter())
        self.parts.append(("ground", tuple(pts), loop))
        return self

    # ---- where it is and how it moves, in funground's units
    @property
    def x(self) -> float:
        return self._world._to_px(engine.get_pose(self.native)[0])

    @x.setter
    def x(self, value: float) -> None:
        self.move_to(value, self.y)

    @property
    def y(self) -> float:
        return -self._world._to_px(engine.get_pose(self.native)[1])

    @y.setter
    def y(self, value: float) -> None:
        self.move_to(self.x, value)

    @property
    def angle(self) -> float:
        """In degrees, clockwise on the screen, as f.rotate() takes it. Not wrapped: it can pass 360."""
        return -math.degrees(engine.get_pose(self.native)[2])

    @angle.setter
    def angle(self, value: float) -> None:
        self.move_to(self.x, self.y, value)

    def move_to(self, x: float, y: float, angle: float | None = None) -> None:
        """Jump to (x, y) (and to `angle` degrees, if given), keeping its speed."""
        w = self._world
        a = engine.get_pose(self.native)[2] if angle is None else -math.radians(angle)
        engine.set_pose(self.native, *w._point_m(x, y), a)
        w._previous.pop(self, None)          # a jump, not a motion: draw it at the new place at once

    @property
    def velocity(self) -> tuple[float, float]:
        """In pixels a second, (rightwards, downwards)."""
        vx, vy, _ = engine.get_velocity(self.native)
        return self._world._point_px(vx, vy)

    @velocity.setter
    def velocity(self, value: tuple[float, float]) -> None:
        _, _, spin = engine.get_velocity(self.native)
        engine.set_velocity(self.native, *self._world._point_m(value[0], value[1]), spin)

    @property
    def speed(self) -> float:
        return math.hypot(*self.velocity)

    @property
    def spin(self) -> float:
        """How fast it turns, in degrees a second, clockwise on screen."""
        return -math.degrees(engine.get_velocity(self.native)[2])

    @spin.setter
    def spin(self, value: float) -> None:
        vx, vy, _ = engine.get_velocity(self.native)
        engine.set_velocity(self.native, vx, vy, -math.radians(value))

    @property
    def mass(self) -> float:
        """In kilograms: its area in square metres times its density."""
        return engine.get_mass(self.native)

    def point(self, x: float, y: float) -> tuple[float, float]:
        """Where a point given around the body's origin (in pixels, before turning) is on the screen now."""
        w = self._world
        return w._point_px(*engine.world_point(self.native, *w._point_m(x, y)))

    def direction(self, angle: float = 0.0) -> tuple[float, float]:
        """A unit vector on the screen for `angle` degrees as the body sees it: direction() is its 'forward'."""
        w = self._world
        vx, vy = engine.world_vector(self.native, math.cos(math.radians(angle)), -math.sin(math.radians(angle)))
        return vx, -vy

    # ---- moving it
    def push(self, x: float, y: float) -> None:
        """Change its velocity at once by (x, y) pixels a second, whatever its mass: a kick, a jump."""
        w = self._world
        mass = engine.get_mass(self.native)
        ix, iy = w._point_m(x, y)
        engine.push(self.native, ix * mass, iy * mass)

    def thrust(self, x: float, y: float) -> None:
        """Accelerate it by (x, y) pixels a second squared during this frame's update: an engine, wind.

        Call it every frame it should act; it stops when you stop calling it. Mass does not matter.
        """
        ax, ay = self._world._point_m(x, y)
        self._accel[0] += ax
        self._accel[1] += ay

    def twist(self, acceleration: float) -> None:
        """Turn it faster by `acceleration` degrees a second squared, clockwise, during this frame's update."""
        self._angular += -math.radians(acceleration)

    def _apply_pending(self) -> None:
        if self.kind != "dynamic":
            return
        if self._accel[0] or self._accel[1]:
            mass = engine.get_mass(self.native)
            engine.apply_force(self.native, self._accel[0] * mass, self._accel[1] * mass)
        if self._angular:
            engine.apply_torque(self.native, self._angular * engine.get_inertia(self.native))

    def _clear_pending(self) -> None:
        if self._accel[0] or self._accel[1] or self._angular:
            if self.kind == "dynamic":
                engine.set_awake(self.native, True)   # held still by thrust it may sleep; when the thrust stops it must fall
        self._accel = [0.0, 0.0]
        self._angular = 0.0

    # ---- its material and behaviour
    def set_material(self, *, density: float | None = None, friction: float | None = None,
                     bounce: float | None = None) -> None:
        """Change every part's density, friction or bounce."""
        engine.set_material(self.native, density, friction, bounce)

    @property
    def gravity_scale(self) -> float:
        """1 falls as everything does, 0 floats, -1 falls upwards."""
        return engine.get_gravity_scale(self.native)

    @gravity_scale.setter
    def gravity_scale(self, value: float) -> None:
        engine.set_gravity_scale(self.native, value)

    @property
    def drag(self) -> float:
        """Air resistance: 0 for none (the start), about 1 for a feather."""
        return engine.get_damping(self.native)[0]

    @drag.setter
    def drag(self, value: float) -> None:
        engine.set_damping(self.native, value, engine.get_damping(self.native)[1])

    @property
    def spin_drag(self) -> float:
        return engine.get_damping(self.native)[1]

    @spin_drag.setter
    def spin_drag(self, value: float) -> None:
        engine.set_damping(self.native, engine.get_damping(self.native)[0], value)

    def keep_upright(self, upright: bool = True) -> None:
        """Stop it turning (a player in a platform game)."""
        engine.lock_rotation(self.native, upright)

    @property
    def awake(self) -> bool:
        """A body that has been still for a while sleeps and costs nothing; touching it wakes it."""
        return engine.is_awake(self.native)

    @awake.setter
    def awake(self, value: bool) -> None:
        engine.set_awake(self.native, value)

    @property
    def layer(self) -> str:
        return self._layer

    @layer.setter
    def layer(self, name: str) -> None:
        self._layer = name
        engine.set_filter(self.native, *self._filter())

    # ---- what it touches
    def touching(self) -> list["Body"]:
        """The bodies it is in contact with now."""
        found = [self._world._body_of(n) for n in engine.touching(self.native)]
        return [b for b in found if b is not None]

    def touches(self, other: "Body") -> bool:
        return other in self.touching()

    def contains(self, x: float, y: float) -> bool:
        """Whether the point (x, y) is inside the body."""
        return engine.contains(self.native, *self._world._point_m(x, y))

    def remove(self) -> None:
        self._world._remove(self)

    @property
    def removed(self) -> bool:
        return self not in self._world._bodies

    # ---- drawing
    def draw(self) -> None:
        from . import _draw2d
        _draw2d.draw_body(self)

    def __repr__(self) -> str:
        label = self.name or (self.parts[0][0] if self.parts else "body")
        return f"<Body {label} at ({self.x:.0f}, {self.y:.0f})>"


def _is_convex(points: list[tuple[float, float]]) -> bool:
    sign = 0
    n = len(points)
    for i in range(n):
        (x1, y1), (x2, y2), (x3, y3) = points[i], points[(i + 1) % n], points[(i + 2) % n]
        cross = (x2 - x1) * (y3 - y2) - (y2 - y1) * (x3 - x2)
        if abs(cross) < 1e-9:
            continue
        s = 1 if cross > 0 else -1
        if sign == 0:
            sign = s
        elif s != sign:
            return False
    return sign != 0
