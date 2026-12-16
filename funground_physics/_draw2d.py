"""Drawing a 2D world with funground: every body and joint becomes ordinary funground calls (and so draw-op IR).

Nothing here knows about Box2D: it reads each body's position, angle and the parts it was built from (kept in
pixels when they were added). A body's `look`, if set, replaces its plain shapes, so a learner can draw a
character, an image or anything else where the physics shape is.
"""
from __future__ import annotations

import math

import funground as f


def draw_world(world, joints: bool) -> None:
    for body in world._bodies:
        if body.visible:
            draw_body(body)
    if joints:
        for joint in world._joints:
            if joint.visible:
                draw_joint(joint)


def draw_body(body) -> None:
    x, y, angle = body._world.drawn_position(body)    # between the last two steps, when smooth (ADR-0021)
    f.push()
    f.translate(x, y)
    f.rotate(angle)
    if body.look is not None:
        body.look(body)
    else:
        _plain(body)
    f.pop()


def _style(body, sensor: bool) -> None:
    if sensor:
        f.no_fill()
        f.stroke(body.fill)
        f.stroke_width(1.5)
        f.stroke_dash([5, 4])
        return
    f.fill(body.fill)
    if body.stroke is None:
        f.no_stroke()
    else:
        f.stroke(body.stroke)
        f.stroke_width(body.stroke_width)


def _plain(body) -> None:
    for part in body.parts:
        kind = part[0]
        if kind == "ball":
            _, x, y, d, sensor = part
            f.push()
            _style(body, sensor)
            f.circle(x, y, d)
            if not sensor and body.kind != "static":      # a radius line, so turning shows
                f.stroke(0, 0, 0, 70)
                f.stroke_width(1.5)
                f.line(x, y, x + d / 2, y)
            f.pop()
        elif kind == "box":
            _, x, y, w, h, angle, rounded, sensor = part
            f.push()
            _style(body, sensor)
            f.translate(x, y)
            f.rotate(angle)
            f.rect(-w / 2, -h / 2, w, h, rounded) if rounded else f.rect(-w / 2, -h / 2, w, h)
            f.pop()
        elif kind == "polygon":
            _, points, sensor = part
            f.push()
            _style(body, sensor)
            f.polygon(list(points))
            f.pop()
        elif kind == "capsule":
            _, (x1, y1), (x2, y2), thickness, sensor = part
            f.push()
            if sensor:
                _style(body, True)
            else:
                f.stroke(body.fill)
            f.stroke_width(thickness)
            f.stroke_cap("round")
            f.line(x1, y1, x2, y2)
            f.pop()
        elif kind == "line":
            _, (x1, y1), (x2, y2) = part
            f.push()
            f.stroke(body.fill)
            f.stroke_width(3)
            f.stroke_cap("round")
            f.line(x1, y1, x2, y2)
            f.pop()
        elif kind == "ground":
            _, points, loop = part
            f.push()
            f.no_fill()
            f.stroke(body.fill)
            f.stroke_width(3)
            f.stroke_join("round")
            f.begin_shape()
            for px, py in points:
                f.vertex(px, py)
            f.end_shape(close=loop)
            f.pop()


def draw_joint(joint) -> None:
    (ax, ay), (bx, by) = joint.anchors
    f.push()
    f.stroke(joint.stroke)
    f.stroke_width(1.5)
    f.no_fill()
    if joint.kind == "spring":
        _zigzag(ax, ay, bx, by)
    elif joint.kind == "rope":
        f.stroke_dash([4, 3])
        f.line(ax, ay, bx, by)
    elif joint.kind == "rod":
        f.stroke_width(3)
        f.line(ax, ay, bx, by)
    if joint.kind in ("hinge", "wheel", "weld"):
        f.fill("white")
        f.circle(bx, by, 7)
        if joint.kind == "weld":
            f.line(bx - 3, by - 3, bx + 3, by + 3)
            f.line(bx - 3, by + 3, bx + 3, by - 3)
    else:
        f.fill(joint.stroke)
        f.no_stroke()
        f.circle(ax, ay, 4)
        f.circle(bx, by, 4)
    f.pop()


def _zigzag(x1: float, y1: float, x2: float, y2: float, turns: int = 8, width: float = 7.0) -> None:
    length = math.dist((x1, y1), (x2, y2))
    if length < 1:
        return
    ux, uy = (x2 - x1) / length, (y2 - y1) / length
    nx, ny = -uy, ux
    f.begin_shape()
    f.vertex(x1, y1)
    lead = min(8.0, length / 6)
    f.vertex(x1 + ux * lead, y1 + uy * lead)
    span = length - 2 * lead
    for i in range(turns * 2):
        t = lead + span * (i + 0.5) / (turns * 2)
        side = width if i % 2 == 0 else -width
        f.vertex(x1 + ux * t + nx * side, y1 + uy * t + ny * side)
    f.vertex(x2 - ux * lead, y2 - uy * lead)
    f.vertex(x2, y2)
    f.end_shape()
