"""Joints in funground's units: degrees clockwise, pixels, pixels a second. They call `_box2d`, never box2d."""
from __future__ import annotations

import math
from typing import TYPE_CHECKING

from . import _box2d as engine

if TYPE_CHECKING:
    from ._body2d import Body
    from ._world2d import World


class Joint:
    """What joins two bodies. `a` is the body that was joined; `b` is what it was joined to (None: the world)."""

    kind = "joint"

    def __init__(self, world: "World", native, a: "Body", b: "Body | None") -> None:
        self._world = world
        self.native = native               # the Box2D joint: the escape hatch
        self.a = a
        self.b = b
        self.stroke = "black"
        self.visible = True
        self.data = None

    @property
    def anchors(self) -> tuple[tuple[float, float], tuple[float, float]]:
        """Where the joint holds each body, on the screen now: (on b or the world, on a)."""
        (ax, ay), (bx, by) = engine.joint_anchors(self.native)
        w = self._world
        return w._point_px(ax, ay), w._point_px(bx, by)

    @property
    def force(self) -> float:
        """How hard the joint pulls, in newtons, in the last step: a bridge can break when it is too much."""
        fx, fy, _ = engine.joint_reaction(self.native)
        return math.hypot(fx, fy)

    def remove(self) -> None:
        self._world._remove_joint(self)

    @property
    def removed(self) -> bool:
        return self not in self._world._joints

    def _get(self, name: str):
        return engine.joint_get(self.native, name)

    def _set(self, name: str, value) -> None:
        engine.joint_set(self.native, name, value)

    def __repr__(self) -> str:
        return f"<{type(self).__name__} {self.a!r} to {self.b!r}>"


class Hinge(Joint):
    """A pin: `a` turns about a point on `b`. Angles in degrees, clockwise, relative to how it started."""

    kind = "hinge"

    @property
    def angle(self) -> float:
        return -math.degrees(self._get("current_angle"))

    @property
    def speed(self) -> float:
        """How fast it turns now, degrees a second."""
        return -math.degrees(self._get("current_speed"))

    @property
    def motor_speed(self) -> float | None:
        """The speed the motor turns it at, degrees a second, or None when the motor is off."""
        return -math.degrees(self._get("target_motor_speed")) if self._get("enable_motor") else None

    @motor_speed.setter
    def motor_speed(self, value: float | None) -> None:
        if value is None:
            self._set("enable_motor", False)
        else:
            self._set("target_motor_speed", -math.radians(value))
            self._set("enable_motor", True)

    @property
    def strength(self) -> float:
        """The most turning force the motor has, in newton-metres."""
        return self._get("max_motor_torque")

    @strength.setter
    def strength(self, value: float) -> None:
        self._set("max_motor_torque", max(0.0, value))

    @property
    def torque(self) -> float:
        """The turning force the motor used in the last step, newton-metres (clockwise positive)."""
        return -self._get("current_motor_torque")

    @property
    def limits(self) -> tuple[float, float] | None:
        if not self._get("enable_limit"):
            return None
        return -math.degrees(self._get("upper_limit")), -math.degrees(self._get("lower_limit"))

    @limits.setter
    def limits(self, value: tuple[float, float] | None) -> None:
        if value is None:
            self._set("enable_limit", False)
            return
        low, high = value
        engine.joint_set(self.native, "lower_limit", -math.radians(high))
        engine.joint_set(self.native, "upper_limit", -math.radians(low))
        self._set("enable_limit", True)

    @property
    def target(self) -> float:
        """The angle its spring pulls towards (when made with spring=...)."""
        return -math.degrees(self._get("target_angle"))

    @target.setter
    def target(self, value: float) -> None:
        self._set("target_angle", -math.radians(value))


class Spring(Joint):
    """A spring between two points."""

    kind = "spring"

    @property
    def length(self) -> float:
        """Its length now, pixels."""
        return self._world._to_px(self._get("current_length"))

    @property
    def rest_length(self) -> float:
        return self._world._to_px(self._get("rest_length"))

    @rest_length.setter
    def rest_length(self, value: float) -> None:
        self._set("rest_length", self._world._to_m(value))

    @property
    def stiffness(self) -> float:
        return self._get("spring_hertz")

    @stiffness.setter
    def stiffness(self, value: float) -> None:
        self._set("spring_hertz", value)

    @property
    def damping(self) -> float:
        return self._get("spring_damping_ratio")

    @damping.setter
    def damping(self, value: float) -> None:
        self._set("spring_damping_ratio", value)


class Rod(Joint):
    """A stiff rod, or (rope=True) a rope that only stops the ends moving apart."""

    kind = "rod"

    def __init__(self, world, native, a, b, rope: bool = False) -> None:
        super().__init__(world, native, a, b)
        self.rope = rope
        if rope:
            self.kind = "rope"

    @property
    def length(self) -> float:
        return self._world._to_px(self._get("current_length"))


class Slider(Joint):
    """A track: `a` slides along a line and does not turn."""

    kind = "slider"

    @property
    def position(self) -> float:
        """How far along the track it is from where it started, pixels."""
        return self._world._to_px(self._get("current_translation"))

    @property
    def speed(self) -> float:
        return self._world._to_px(self._get("current_speed"))

    @property
    def motor_speed(self) -> float | None:
        return self._world._to_px(self._get("target_motor_speed")) if self._get("enable_motor") else None

    @motor_speed.setter
    def motor_speed(self, value: float | None) -> None:
        if value is None:
            self._set("enable_motor", False)
        else:
            self._set("target_motor_speed", self._world._to_m(value))
            self._set("enable_motor", True)

    @property
    def strength(self) -> float:
        return self._get("max_motor_force")

    @strength.setter
    def strength(self, value: float) -> None:
        self._set("max_motor_force", max(0.0, value))


class Weld(Joint):
    """Glue: the two bodies move as one."""

    kind = "weld"


class WheelJoint(Joint):
    """A wheel (`a`) on a body (`b`), turning freely or driven, on a springy suspension."""

    kind = "wheel"

    @property
    def motor_speed(self) -> float | None:
        return -math.degrees(self._get("target_motor_speed")) if self._get("enable_motor") else None

    @motor_speed.setter
    def motor_speed(self, value: float | None) -> None:
        if value is None:
            self._set("enable_motor", False)
        else:
            self._set("target_motor_speed", -math.radians(value))
            self._set("enable_motor", True)

    @property
    def strength(self) -> float:
        return self._get("max_motor_torque")

    @strength.setter
    def strength(self, value: float) -> None:
        self._set("max_motor_torque", max(0.0, value))

    @property
    def speed(self) -> float:
        """How fast the wheel turns now, degrees a second, clockwise."""
        return self.a.spin - (self.b.spin if self.b is not None else 0.0)
