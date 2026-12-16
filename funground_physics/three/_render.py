"""Drawing a 3D Frame with funground's 2D drawing: the projection renderer.

Every triangle is turned by its instance's rotation, moved, seen from the camera, projected with perspective,
lit by one light (flat shading: the brighter the more a face turns to the light) and drawn as a filled polygon,
the farthest first (the painter's algorithm). Faces turned away are skipped. So a 3D scene becomes ordinary
draw ops, and renders wherever funground does: a window, a PNG, a PDF, the browser.

Good for a few thousand triangles; a GPU renderer is for more. Painter's sorting can misorder two large
triangles that cross; with the small, separate objects of a physics scene it rarely shows.
"""
from __future__ import annotations

import math

try:                                   # the 3D core works without FunGround; only drawing needs it (ADR-0024)
    import funground as f
except ImportError:
    f = None
import numpy as np

from ._scene import Camera, Frame, Instance, Light, Scene, Segment, Shadow

NEAR = 0.05


class View:
    """Where the camera is, worked out once per frame: the projection from world to screen."""

    def __init__(self, camera: Camera, width: float, height: float) -> None:
        eye = np.asarray(camera.eye, dtype=float)
        forward = np.asarray(camera.target, dtype=float) - eye
        forward /= np.linalg.norm(forward)
        right = np.cross(forward, np.asarray(camera.up, dtype=float))
        if np.linalg.norm(right) < 1e-9:                     # looking straight along "up"
            right = np.cross(forward, np.array([0.0, 1.0, 0.0]))
        right /= np.linalg.norm(right)
        up = np.cross(right, forward)
        self.eye = eye
        self.basis = np.stack([right, up, forward])           # world -> camera (x right, y up, z ahead)
        self.focal = (height / 2) / math.tan(math.radians(camera.fov) / 2)
        self.cx, self.cy = width / 2, height / 2

    def to_camera(self, points: np.ndarray) -> np.ndarray:
        return (points - self.eye) @ self.basis.T

    def to_screen(self, cam: np.ndarray) -> np.ndarray:
        z = np.maximum(cam[..., 2], NEAR)
        sx = self.cx + cam[..., 0] / z * self.focal
        sy = self.cy - cam[..., 1] / z * self.focal
        return np.stack([sx, sy], axis=-1)

    def project(self, point) -> tuple[float, float, float] | None:
        """A world point on the screen, with its depth; None if behind the camera."""
        cam = self.to_camera(np.asarray(point, dtype=float)[None, :])[0]
        if cam[2] <= NEAR:
            return None
        sx, sy = self.to_screen(cam)
        return float(sx), float(sy), float(cam[2])


def _shade(color, brightness: np.ndarray) -> np.ndarray:
    rgb = np.asarray(color[:3], dtype=float)
    return np.clip(brightness[:, None] * rgb[None, :], 0, 1)


def draw_frame(frame: Frame, scene: Scene, width: float | None = None, height: float | None = None,
               background=None) -> View:
    """Draw a Frame on the current funground canvas (or page). Returns the View, for picking and labels."""
    if f is None:
        raise ImportError("drawing with the projection renderer needs FunGround: pip install funground")
    width = f.width if width is None else width
    height = f.height if height is None else height
    cameras = frame.of(Camera)
    if not cameras:
        raise ValueError("a 3D frame needs a Camera")
    view = View(cameras[-1], width, height)
    lights = frame.of(Light)
    light = lights[-1] if lights else Light()
    to_light = -np.asarray(light.direction, dtype=float)
    to_light /= np.linalg.norm(to_light)

    if background is not None:
        f.background(background)

    polys = []          # (layer, depth, kind, payload): the floor (0), shadows (0.5), then everything else (1)
    for op in frame.ops:
        if isinstance(op, Instance):
            polys.extend((op.layer, d, k, p) for d, k, p in _instance_polys(op, scene, view, to_light, light.ambient))
        elif isinstance(op, Shadow):
            p = view.project(op.position)
            if p is not None:
                polys.append((0.5, p[2], "shadow", (op, view)))
        elif isinstance(op, Segment):
            a, b = view.project(op.start), view.project(op.end)
            if a is not None and b is not None:
                polys.append((1, (a[2] + b[2]) / 2 - 1e-3, "segment", (op, a, b)))

    polys.sort(key=lambda item: (item[0], -item[1]))
    f.push()
    for _layer, _depth, kind, payload in polys:
        if kind == "tri":
            points, rgb, alpha, outline = payload
            f.fill(int(rgb[0] * 255), int(rgb[1] * 255), int(rgb[2] * 255), int(alpha * 255))
            if outline:
                f.stroke(0, 0, 0, 60)
                f.stroke_width(1)
            else:
                f.stroke(int(rgb[0] * 255), int(rgb[1] * 255), int(rgb[2] * 255), int(alpha * 255))
                f.stroke_width(1)                                      # hides hairline seams between triangles
            f.polygon(points)
        elif kind == "shadow":
            op, v = payload
            _shadow(op, v)
        else:
            op, a, b = payload
            c = op.color
            f.stroke(int(c[0] * 255), int(c[1] * 255), int(c[2] * 255), int(c[3] * 255))
            f.stroke_width(op.width)
            f.line(a[0], a[1], b[0], b[1])
    f.pop()
    return view


def _instance_polys(op: Instance, scene: Scene, view: View, to_light: np.ndarray, ambient: float):
    mesh = scene.meshes[op.mesh]
    rot = np.asarray(op.rotation, dtype=float).reshape(3, 3)
    verts = (mesh.vertices * np.asarray(op.scale, dtype=float)) @ rot.T + np.asarray(op.position, dtype=float)
    tris = verts[mesh.triangles]                                    # m x 3 x 3, in the world
    normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    lengths = np.linalg.norm(normals, axis=1)
    keep = lengths > 1e-12
    normals[keep] /= lengths[keep][:, None]
    centres = tris.mean(axis=1)
    facing = np.einsum("ij,ij->i", normals, view.eye - centres) > 0
    cam = view.to_camera(tris.reshape(-1, 3)).reshape(-1, 3, 3)
    in_front = (cam[:, :, 2] > NEAR).all(axis=1)
    alpha = op.color[3]
    show = keep & in_front & (facing | (alpha < 1))
    if not show.any():
        return []
    cam = cam[show]
    screen = view.to_screen(cam)
    depth = cam[:, :, 2].mean(axis=1)
    lambert = np.clip(np.einsum("ij,j->i", normals[show], to_light), 0, 1)
    brightness = ambient + (1 - ambient) * lambert
    colors = _shade(op.color, brightness)
    out = []
    for k in range(len(screen)):
        pts = [(float(x), float(y)) for x, y in screen[k]]
        out.append((float(depth[k]), "tri", (pts, colors[k], alpha, op.outline)))
    return out


def _shadow(op: Shadow, view: View) -> None:
    centre = np.asarray(op.position, dtype=float)
    pts = []
    for k in range(16):
        a = 2 * math.pi * k / 16
        p = view.project(centre + op.radius * np.array([math.cos(a), math.sin(a), 0.0]))
        if p is None:
            return
        pts.append((p[0], p[1]))
    f.no_stroke()
    f.fill(0, 0, 0, int(op.darkness * 255))
    f.polygon(pts)
