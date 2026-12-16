"""The 2D world a learner uses: funground's units in, Box2D underneath.

A learner thinks in funground's terms: pixels, degrees, y growing downwards, `draw()` once a frame. Box2D thinks
in metres, radians and y growing upwards, and wants a fixed time step. This module is the translation; it never
imports box2d (that is `_box2d.py`), so the engine underneath can change without the learner's code changing.

  * Units. `scale` pixels make one metre (default 50). Box2D is tuned for objects from about 0.1 m to 10 m, so
    a 30-pixel ball is a 0.6 m ball, which behaves well. Gravity is in metres per second squared, like the real
    one: 9.8 is the Earth's. Speeds are pixels per second, angles degrees (clockwise on screen, as f.rotate).
  * Time. `update()` adds the frame's time to an accumulator and takes as many fixed steps of `step_size` as fit;
    the rest waits for the next frame. So the simulation does not depend on the frame rate.
  * Drawing. `draw()` draws each body with ordinary funground calls, so it becomes funground's draw-op IR like any
    other drawing, and renders on a computer and in the browser alike.
"""
from __future__ import annotations

import math
from collections.abc import Callable, Iterable

from . import _box2d as engine
from ._exact import cos_sin_degrees
from ._body2d import Body
from ._box2d import ALL_LAYERS
from ._joints2d import Hinge, Joint, Rod, Slider, Spring, Weld, WheelJoint

MAX_STEPS_PER_UPDATE = 8           # after a long pause (a dragged window), catch up at most this much


class Hit:
    """Where a ray met a body: `body`, the point `x`, `y`, the surface's `normal` and `distance` along the ray."""

    __slots__ = ("body", "x", "y", "normal", "distance")

    def __init__(self, body: Body, x: float, y: float, normal: tuple[float, float], distance: float) -> None:
        self.body, self.x, self.y, self.normal, self.distance = body, x, y, normal, distance

    def __repr__(self) -> str:
        return f"<Hit {self.body!r} at ({self.x:.0f}, {self.y:.0f})>"


class World:
    """A 2D physics world drawn with funground.

    world = World(gravity=9.8, scale=50)
    world.walls(f.width, f.height)
    ball = world.ball(300, 50, 40, bounce=0.8)
    then, in draw(): world.update() and world.draw().
    """

    def __init__(self, gravity: float | tuple[float, float] = 9.8, scale: float = 50, step_size: float = 1 / 60,
                 substeps: int = engine.SUBSTEPS) -> None:
        if scale <= 0 or step_size <= 0:
            raise ValueError("scale and step_size must be above 0")
        if substeps < 1:
            raise ValueError("substeps must be 1 or more")
        self.scale = float(scale)
        self.step_size = float(step_size)
        self.speed = 1.0                    # 0.5 is slow motion, 2 is double speed
        self.running = True                 # False pauses update(); step() still works
        self.time = 0.0                     # simulated seconds since the start or the last reset
        self.steps = 0                      # fixed steps taken since the start or the last reset
        self.on_touch: Callable[[Body, Body], None] | None = None     # called as two bodies begin to touch
        self.on_sense: Callable[[Body, Body], None] | None = None     # called as a body enters a sensor
        self._engine = engine.Engine(self._gravity_vector(gravity), substeps)
        self._bodies: list[Body] = []
        self._joints: list[Joint] = []
        self._by_native: dict[int, Body] = {}
        self._waiting = 0.0
        self._touches: list[tuple[Body, Body]] = []
        self._sensed: list[tuple[Body, Body]] = []
        self._layers: dict[str, int] = {"default": 1}
        self._ignored: set[frozenset[str]] = set()
        self._drag = None                   # (mouse joint, body) while the mouse drags a body
        self.smooth = True                  # draw bodies between the last two steps (ADR-0021)
        self._previous: dict = {}           # body -> its Box2D pose before the last step, for smooth drawing
        self._alpha = 1.0                   # how far the clock is into the next step: 1 draws the newest state

    # ---- the world's own settings
    @property
    def native(self):
        """The Box2D world itself, for what this small API does not offer."""
        return self._engine.native

    @staticmethod
    def _gravity_vector(gravity: float | tuple[float, float]) -> tuple[float, float]:
        gx, gy = (0.0, float(gravity)) if isinstance(gravity, (int, float)) else (float(gravity[0]), float(gravity[1]))
        return gx, -gy                      # funground's y down becomes Box2D's y up

    @property
    def gravity(self) -> tuple[float, float]:
        """Gravity in metres per second squared, as (sideways, downwards). Set a number for straight down."""
        gx, gy = self._engine.get_gravity()
        return gx, -gy

    @gravity.setter
    def gravity(self, value: float | tuple[float, float]) -> None:
        self._engine.set_gravity(*self._gravity_vector(value))

    @property
    def bodies(self) -> list[Body]:
        return list(self._bodies)

    @property
    def joints(self) -> list[Joint]:
        return list(self._joints)

    # ---- units
    def _to_m(self, pixels: float) -> float:
        return pixels / self.scale

    def _to_px(self, metres: float) -> float:
        return metres * self.scale

    def _point_m(self, x: float, y: float) -> tuple[float, float]:
        return x / self.scale, -y / self.scale

    def _point_px(self, x: float, y: float) -> tuple[float, float]:
        return x * self.scale, -y * self.scale

    # ---- making bodies
    def _new(self, x: float, y: float, angle: float, fixed: bool, scripted: bool, bullet: bool,
             layer: str) -> Body:
        if fixed and scripted:
            raise ValueError("a body can be fixed or scripted, not both")
        kind = "static" if fixed else "kinematic" if scripted else "dynamic"
        native = self._engine.new_body(kind, *self._point_m(x, y), -math.radians(angle), bullet)
        body = Body(self, native, kind, layer)
        self._layer_bit(layer)
        self._bodies.append(body)
        self._by_native[id(native)] = body
        return body

    def ball(self, x: float, y: float, diameter: float, *, fixed: bool = False, scripted: bool = False,
             density: float = 1.0, friction: float = 0.6, bounce: float = 0.0, angle: float = 0.0,
             sensor: bool = False, bullet: bool = False, layer: str = "default") -> Body:
        """A ball, by its centre and diameter (as f.circle)."""
        body = self._new(x, y, angle, fixed, scripted, bullet, layer)
        body.add_ball(0, 0, diameter, density=density, friction=friction, bounce=bounce, sensor=sensor)
        return body

    def box(self, x: float, y: float, width: float, height: float, *, fixed: bool = False, scripted: bool = False,
            density: float = 1.0, friction: float = 0.6, bounce: float = 0.0, angle: float = 0.0,
            rounded: float = 0.0, sensor: bool = False, bullet: bool = False, layer: str = "default") -> Body:
        """A box by its centre (not its corner, as f.rect is): bodies turn about their centre."""
        body = self._new(x, y, angle, fixed, scripted, bullet, layer)
        body.add_box(0, 0, width, height, density=density, friction=friction, bounce=bounce, rounded=rounded,
                     sensor=sensor)
        return body

    def polygon(self, x: float, y: float, points: Iterable[tuple[float, float]], *, fixed: bool = False,
                scripted: bool = False, density: float = 1.0, friction: float = 0.6, bounce: float = 0.0,
                angle: float = 0.0, sensor: bool = False, bullet: bool = False, layer: str = "default") -> Body:
        """A convex polygon of up to 8 points, given around (0, 0) and placed with that point at (x, y)."""
        body = self._new(x, y, angle, fixed, scripted, bullet, layer)
        body.add_polygon(points, density=density, friction=friction, bounce=bounce, sensor=sensor)
        return body

    def capsule(self, x: float, y: float, length: float, thickness: float, *, fixed: bool = False,
                scripted: bool = False, density: float = 1.0, friction: float = 0.6, bounce: float = 0.0,
                angle: float = 0.0, sensor: bool = False, bullet: bool = False, layer: str = "default") -> Body:
        """A rod with round ends: `length` from end to end, lying along the x axis before `angle` turns it."""
        body = self._new(x, y, angle, fixed, scripted, bullet, layer)
        body.add_capsule(length, thickness, density=density, friction=friction, bounce=bounce, sensor=sensor)
        return body

    def line(self, x1: float, y1: float, x2: float, y2: float, *, friction: float = 0.6, bounce: float = 0.0,
             layer: str = "default") -> Body:
        """A fixed, thin line that things collide with: a floor, a ramp, a wall."""
        body = self._new(0, 0, 0, True, False, False, layer)
        body.add_line(x1, y1, x2, y2, friction=friction, bounce=bounce)
        return body

    def ground(self, points: Iterable[tuple[float, float]], *, loop: bool = False, inside: bool = True,
               flip: bool = False, friction: float = 0.6, bounce: float = 0.0, layer: str = "default") -> Body:
        """Fixed ground along a list of points: hills, a track. It is solid seen from above; flip=True makes it
        solid from below (a ceiling). With loop=True it closes, and keeps bodies inside (inside=False: outside)."""
        body = self._new(0, 0, 0, True, False, False, layer)
        body.add_ground(points, loop=loop, inside=inside, flip=flip, friction=friction, bounce=bounce)
        return body

    def walls(self, width: float, height: float, thickness: float = 20, *, top: bool = True,
              friction: float = 0.6, bounce: float = 0.0) -> list[Body]:
        """Fixed walls just inside a width x height canvas: floor, left, right and, unless top=False, a ceiling."""
        t = thickness
        made = [self.box(width / 2, height - t / 2, width, t, fixed=True, friction=friction, bounce=bounce),
                self.box(t / 2, height / 2, t, height, fixed=True, friction=friction, bounce=bounce),
                self.box(width - t / 2, height / 2, t, height, fixed=True, friction=friction, bounce=bounce)]
        if top:
            made.append(self.box(width / 2, t / 2, width, t, fixed=True, friction=friction, bounce=bounce))
        return made

    def _remove(self, body: Body) -> None:
        if body not in self._bodies:
            return
        for joint in [j for j in self._joints if body in (j.a, j.b)]:
            joint.remove()
        if self._drag is not None and self._drag[1] is body:
            self._drag = None
        self._bodies.remove(body)
        self._by_native.pop(id(body.native), None)
        self._engine.remove(body.native)

    def close(self) -> None:
        """Free the engine's world now. Box2D keeps at most 128 worlds alive at once; a program that makes many
        (a learner resetting thousands of episodes) should close each one it is done with."""
        self._drag = None
        self._engine.close()

    @property
    def closed(self) -> bool:
        return self._engine.closed

    def clear(self) -> None:
        """Remove every body and joint."""
        for body in list(self._bodies):
            self._remove(body)

    # ---- joints
    def _pair(self, a: Body, b: Body | None):
        if b is None:
            return a.native, self._engine.anchor()
        return a.native, b.native

    def _keep_joint(self, joint: Joint) -> Joint:
        self._joints.append(joint)
        return joint

    def hinge(self, a: Body, b: Body | None, x: float, y: float, *, motor_speed: float | None = None,
              strength: float = 50.0, limits: tuple[float, float] | None = None, spring: float = 0.0,
              damping: float = 0.0, target: float = 0.0, collide: bool = False) -> Hinge:
        """Pin two bodies together at (x, y), so they turn about that point. b=None pins a to the world.

        motor_speed: turn by itself at this many degrees a second, with at most `strength` newton-metres of
        turning force. limits: the smallest and largest angle, in degrees. spring: pull towards `target` degrees,
        this many swings a second (0 for none), with `damping` from 0 (swings on) to 1 (no overshoot).
        """
        na, nb = self._pair(a, b)
        options = {}
        if motor_speed is not None:
            options.update(enable_motor=True, target_motor_speed=-math.radians(motor_speed), max_motor_torque=strength)
        else:
            options.update(max_motor_torque=strength)
        if limits is not None:
            low, high = limits
            options.update(enable_limit=True, lower_limit=-math.radians(high), upper_limit=-math.radians(low))
        if spring > 0:
            options.update(enable_spring=True, spring_hertz=spring, spring_damping_ratio=damping,
                           target_angle=-math.radians(target))
        native = self._engine.hinge(nb, na, *self._point_m(x, y), collide, **options)
        return self._keep_joint(Hinge(self, native, a, b))

    def spring(self, a: Body, b: Body | None, ax: float, ay: float, bx: float, by: float, *, stiffness: float = 3.0,
               damping: float = 0.2, length: float | None = None, collide: bool = True) -> Spring:
        """A spring from (ax, ay) on a to (bx, by) on b (or on the world, if b is None).

        stiffness: how many times a second it would bounce. damping: 0 bounces for ever, 1 settles at once.
        length: its rest length in pixels; the default is the distance between the two points now.
        """
        na, nb = self._pair(a, b)
        rest = math.dist((ax, ay), (bx, by)) if length is None else length
        native = self._engine.distance(na, nb, *self._point_m(ax, ay), *self._point_m(bx, by), collide,
                                       rest_length=self._to_m(rest), enable_spring=True, spring_hertz=stiffness,
                                       spring_damping_ratio=damping)
        return self._keep_joint(Spring(self, native, a, b))

    def rod(self, a: Body, b: Body | None, ax: float, ay: float, bx: float, by: float, *,
            collide: bool = True) -> Rod:
        """A stiff, weightless rod that keeps (ax, ay) on a and (bx, by) on b at the same distance."""
        na, nb = self._pair(a, b)
        native = self._engine.distance(na, nb, *self._point_m(ax, ay), *self._point_m(bx, by), collide,
                                       rest_length=self._to_m(math.dist((ax, ay), (bx, by))))
        return self._keep_joint(Rod(self, native, a, b))

    def rope(self, a: Body, b: Body | None, ax: float, ay: float, bx: float, by: float, *,
             length: float | None = None, collide: bool = True) -> Rod:
        """A rope: the two points can come closer, but never further apart than `length` pixels."""
        na, nb = self._pair(a, b)
        most = math.dist((ax, ay), (bx, by)) if length is None else length
        native = self._engine.distance(na, nb, *self._point_m(ax, ay), *self._point_m(bx, by), collide,
                                       rest_length=self._to_m(most), enable_spring=True, spring_hertz=0.0,
                                       enable_limit=True, lower_limit=0.0, upper_limit=self._to_m(most))
        return self._keep_joint(Rod(self, native, a, b, rope=True))

    def slider(self, a: Body, b: Body | None, x: float, y: float, *, direction: float = 0.0,
               limits: tuple[float, float] | None = None, motor_speed: float | None = None,
               strength: float = 200.0, collide: bool = False) -> Slider:
        """Let a slide along a straight line through (x, y), at `direction` degrees, but not turn.

        limits: how far it may slide either way, in pixels. motor_speed: slide by itself, pixels a second, with
        at most `strength` newtons.
        """
        na, nb = self._pair(a, b)
        c, s = cos_sin_degrees(direction)               # the same bits everywhere (_exact)
        axis = (c, -s)
        options: dict = dict(max_motor_force=strength)
        if motor_speed is not None:
            options.update(enable_motor=True, target_motor_speed=self._to_m(motor_speed))
        if limits is not None:
            options.update(enable_limit=True, lower_limit=self._to_m(limits[0]), upper_limit=self._to_m(limits[1]))
        native = self._engine.slider(nb, na, *self._point_m(x, y), axis, collide, **options)
        return self._keep_joint(Slider(self, native, a, b))

    def weld(self, a: Body, b: Body | None, x: float, y: float, *, collide: bool = False) -> Weld:
        """Glue two bodies together at (x, y), so they move as one."""
        na, nb = self._pair(a, b)
        native = self._engine.weld(nb, na, *self._point_m(x, y), collide)
        return self._keep_joint(Weld(self, native, a, b))

    def wheel(self, body: Body, wheel: Body, *, motor_speed: float | None = None, strength: float = 20.0,
              suspension: float = 4.0, damping: float = 0.7, collide: bool = False) -> WheelJoint:
        """Fix a wheel to a body (a car's chassis) at the wheel's centre, on a springy upright suspension.

        motor_speed: degrees a second, clockwise drives a car to the right. suspension: bounces a second.
        """
        options: dict = dict(max_motor_torque=strength, enable_spring=suspension > 0, spring_hertz=suspension,
                             spring_damping_ratio=damping)
        if motor_speed is not None:
            options.update(enable_motor=True, target_motor_speed=-math.radians(motor_speed))
        native = self._engine.wheel(body.native, wheel.native, *self._point_m(wheel.x, wheel.y), (0.0, 1.0),
                                    collide, **options)
        return self._keep_joint(WheelJoint(self, native, wheel, body))

    def _remove_joint(self, joint: Joint) -> None:
        if joint in self._joints:
            self._joints.remove(joint)
        self._engine.remove(joint.native)

    # ---- collision layers
    def _layer_bit(self, name: str) -> int:
        if name not in self._layers:
            if len(self._layers) >= 64:
                raise ValueError("a world can have at most 64 layers")
            self._layers[name] = 1 << len(self._layers)
        return self._layers[name]

    def _mask(self, layer: str) -> int:
        mask = ALL_LAYERS
        for pair in self._ignored:
            if layer in pair:
                (other,) = pair - {layer} if len(pair) == 2 else pair
                mask &= ~self._layer_bit(other)
        return mask

    def _filter_of(self, layer: str) -> tuple[int, int]:
        return self._layer_bit(layer), self._mask(layer)

    def ignore(self, layer: str, other: str | None = None) -> None:
        """Bodies on `layer` pass through bodies on `other` (or through each other, if other is not given)."""
        self._ignored.add(frozenset((layer, other if other is not None else layer)))
        self._refilter()

    def collide(self, layer: str, other: str | None = None) -> None:
        """Undo ignore(): bodies on the two layers collide again."""
        self._ignored.discard(frozenset((layer, other if other is not None else layer)))
        self._refilter()

    def _refilter(self) -> None:
        for body in self._bodies:
            engine.set_filter(body.native, *self._filter_of(body.layer))

    # ---- time
    def step(self) -> None:
        """One fixed step of step_size seconds, paused or not: for stepping by hand.

        Thrust and twist given since the last step act during this one, then stop (in update() they act for
        every step of the frame instead).
        """
        self._step()
        self._alpha = 1.0
        for body in self._bodies:
            body._clear_pending()

    def _step(self, remember: bool = False) -> None:
        if remember and self.smooth:          # only before the frame's last step: that is all drawing needs
            self._previous = {body: engine.get_pose(body.native) for body in self._bodies if body.kind != "static"}
        for body in self._bodies:
            body._apply_pending()
        self._engine.step(self.step_size)
        self.time += self.step_size
        self.steps += 1
        begun = self._pairs(self._engine.touches_begun())
        sensed = self._pairs(self._engine.sensed_begun())
        self._touches.extend(begun)
        self._sensed.extend(sensed)
        if self.on_touch is not None:
            for a, b in begun:
                self.on_touch(a, b)
        if self.on_sense is not None:
            for sensor, visitor in sensed:
                self.on_sense(sensor, visitor)

    def update(self, seconds: float | None = None) -> int:
        """Move the world on by this frame's time (f.delta_time unless given), in fixed steps.

        Returns how many steps were taken. Does nothing while `running` is False.
        """
        self._touches = []
        self._sensed = []
        if not self.running:
            for body in self._bodies:
                body._clear_pending()
            return 0
        if seconds is None:
            import funground as f
            seconds = f.delta_time
        self._waiting = min(self._waiting + max(seconds, 0.0) * self.speed, MAX_STEPS_PER_UPDATE * self.step_size)
        steps = 0
        while self._waiting >= self.step_size - 1e-9:
            self._step(remember=self._waiting < 2 * self.step_size - 1e-9)
            self._waiting -= self.step_size
            steps += 1
        self._alpha = min(1.0, max(0.0, self._waiting / self.step_size))
        for body in self._bodies:
            body._clear_pending()
        return steps

    def snapshot(self) -> dict:
        """Where every body is and how it moves now: restore() puts it back."""
        return {"time": self.time, "steps": self.steps,
                "bodies": {id(b): (engine.get_pose(b.native), engine.get_velocity(b.native)) for b in self._bodies}}

    def restore(self, snapshot: dict) -> None:
        """Put back a snapshot(). Bodies made since are left alone; bodies removed since stay removed."""
        for body in self._bodies:
            saved = snapshot["bodies"].get(id(body))
            if saved is not None:
                engine.set_pose(body.native, *saved[0])
                engine.set_velocity(body.native, *saved[1])
        self.time, self.steps = snapshot["time"], snapshot["steps"]
        self._waiting = 0.0
        self._previous, self._alpha = {}, 1.0
        self._touches, self._sensed = [], []

    def reset(self) -> None:
        """Put every body back where it was made, still, and the clock to 0."""
        for body in self._bodies:
            engine.set_pose(body.native, *body._start)
            engine.set_velocity(body.native, 0.0, 0.0, 0.0)
        self.time, self.steps = 0.0, 0
        self._waiting = 0.0
        self._previous, self._alpha = {}, 1.0
        self._touches, self._sensed = [], []

    # ---- what happened
    def touches(self) -> list[tuple[Body, Body]]:
        """The pairs of bodies that began to touch during the last update()."""
        return list(self._touches)

    def sensed(self) -> list[tuple[Body, Body]]:
        """(sensor, body) pairs: a body that entered a sensor during the last update()."""
        return list(self._sensed)

    def _pairs(self, native_pairs) -> list[tuple[Body, Body]]:
        found = []
        for a, b in native_pairs:
            body_a, body_b = self._by_native.get(id(a)), self._by_native.get(id(b))
            if body_a is not None and body_b is not None:
                found.append((body_a, body_b))
        return found

    def _body_of(self, native) -> Body | None:
        return self._by_native.get(id(native))

    def body_at(self, x: float, y: float) -> Body | None:
        """The topmost body under a point (the mouse, say), or None."""
        mx, my = self._point_m(x, y)
        for body in reversed(self._bodies):
            if engine.contains(body.native, mx, my):
                return body
        return None

    def bodies_in(self, x: float, y: float, width: float, height: float) -> list[Body]:
        """The bodies that may overlap a rectangle (by its corner, as f.rect): a quick, generous test."""
        x1, y1 = self._point_m(x, y)
        x2, y2 = self._point_m(x + width, y + height)
        found = [self._body_of(n) for n in self._engine.bodies_in(x1, y1, x2, y2)]
        return [b for b in found if b is not None]

    def ray(self, x1: float, y1: float, x2: float, y2: float, *, all: bool = False) -> Hit | list[Hit] | None:
        """Look along a line from (x1, y1) to (x2, y2): the first body it meets, as a Hit, or None.

        With all=True, every body it meets, nearest first. Sensors are seen too.
        """
        length = math.dist((x1, y1), (x2, y2))
        hits = []
        for h in self._engine.ray(*self._point_m(x1, y1), *self._point_m(x2, y2), first_only=not all):
            body = self._body_of(h.body)
            if body is not None:
                hx, hy = self._point_px(h.x, h.y)
                hits.append(Hit(body, hx, hy, (h.normal_x, -h.normal_y), h.fraction * length))
        if all:
            return hits
        return hits[0] if hits else None

    def explode(self, x: float, y: float, radius: float, strength: float = 1.0) -> None:
        """Push every body near (x, y) away from it."""
        self._engine.explode(*self._point_m(x, y), self._to_m(radius), strength)

    def state_hash(self) -> int:
        """A number that changes with any change in the simulation: two runs that agree give the same one."""
        return self._engine.state_hash()

    # ---- the mouse
    def drag(self, x: float, y: float, pressed: bool, strength: float = 1000.0) -> Body | None:
        """Pick bodies up and throw them with the mouse: call it in draw() with f.mouse_x, f.mouse_y,
        f.is_mouse_pressed. Returns the body being dragged, or None."""
        if not pressed:
            if self._drag is not None:
                self._engine.remove(self._drag[0])
                self._drag = None
            return None
        mx, my = self._point_m(x, y)
        if self._drag is None:
            body = self.body_at(x, y)
            if body is None or body.kind != "dynamic":
                return None
            self._drag = (self._engine.mouse(body.native, mx, my, strength * engine.get_mass(body.native)), body)
        engine.mouse_target(self._drag[0], mx, my)
        return self._drag[1]

    # ---- drawing
    def drawn_position(self, body: Body) -> tuple[float, float, float]:
        """Where `body` is drawn this frame, as (x, y, angle): between its last two steps when `smooth` is on.

        body.x and body.y are the newest physics state, up to one step ahead of the drawing; use this to draw
        labels or effects that should stay on the body.
        """
        previous = self._previous.get(body) if self.smooth and self._alpha < 1.0 else None
        if previous is None:
            return body.x, body.y, body.angle
        x0, y0, a0 = previous
        x1, y1, a1 = engine.get_pose(body.native)
        t = self._alpha
        turn = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi          # the shorter way round
        x, y = self._point_px(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
        return x, y, -math.degrees(a0 + turn * t)

    def draw(self, *, joints: bool = True) -> None:
        """Draw every body (and, unless joints=False, every joint) with funground."""
        from . import _draw2d                # drawing needs FunGround; the physics does not (ADR-0024)
        _draw2d.draw_world(self, joints)
