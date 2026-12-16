"""The 3D IR as messages (ADR-0022, DD-002): what a renderer in another place (a browser page, a GPU window,
a file) needs to draw a world.

    {"v": 1, "type": "mesh",  "key": ..., "vertices": b64 float32 x 3, "triangles": b64 uint32 x 3}   once a key
    {"v": 1, "type": "frame", "n", "time", "camera": [10], "light": [4], "background": [4] | None,
     "meshes": [keys], "instances": b64 float32 x 23, "segments": b64 float32 x 11, "shadows": b64 float32 x 5}

Every message is a plain dict of strings, numbers and lists: json.dumps() it, or hand it to Pyodide's to_js().
Numbers are little-endian float32 (drawing needs no more); positions are metres, z up, as in the world.
"""
from __future__ import annotations

import base64

import numpy as np

from ._mesh import Mesh
from ._scene import Camera, Frame, Instance, Light, Scene, Segment, Shadow

VERSION = 1
INSTANCE_STRIDE = 23      # mesh index, position 3, rotation 9 (row-major), scale 3, colour 4, id, layer, outline
SEGMENT_STRIDE = 11       # start 3, end 3, colour 4, width
SHADOW_STRIDE = 5         # position 3, radius, darkness


def _pack(rows: list, stride: int) -> str:
    data = np.asarray(rows, dtype="<f4").reshape(-1, stride) if rows else np.zeros((0, stride), "<f4")
    return base64.b64encode(data.tobytes()).decode("ascii")


def _unpack(text: str, stride: int, dtype: str = "<f4") -> np.ndarray:
    return np.frombuffer(base64.b64decode(text), dtype=dtype).reshape(-1, stride)


def mesh_message(mesh: Mesh) -> dict:
    return {"v": VERSION, "type": "mesh", "key": mesh.key,
            "vertices": base64.b64encode(mesh.vertices.astype("<f4").tobytes()).decode("ascii"),
            "triangles": base64.b64encode(mesh.triangles.astype("<u4").tobytes()).decode("ascii")}


def to_wire(frame: Frame, scene: Scene, sent: set, *, n: int = 0, time: float = 0.0, background=None) -> list[dict]:
    """The messages for one frame: a mesh message for each mesh not yet in `sent` (which is updated), then the
    frame. Keep one `sent` set per receiver."""
    keys, rows, segments, shadows = [], [], [], []
    for inst in frame.of(Instance):
        keys.append(inst.mesh)
        rows.append([0.0, *inst.position, *inst.rotation, *inst.scale, *inst.color,
                     inst.id, inst.layer, 1.0 if inst.outline else 0.0])
    cameras, lights = frame.of(Camera), frame.of(Light)
    return _messages(scene, sent, keys, np.asarray(rows, dtype=float).reshape(-1, INSTANCE_STRIDE),
                     [[*s.start, *s.end, *s.color, s.width] for s in frame.of(Segment)],
                     np.asarray([[*s.position, s.radius, s.darkness] for s in frame.of(Shadow)],
                                dtype=float).reshape(-1, SHADOW_STRIDE),
                     cameras[-1] if cameras else Camera((6.0, -6.0, 4.0), (0.0, 0.0, 0.5)),
                     lights[-1] if lights else Light(), n, time, background)


def _messages(scene: Scene, sent: set, keys: list[str], rows: np.ndarray, segments: list, shadows: np.ndarray,
              camera: Camera, light: Light, n: int, time: float, background) -> list[dict]:
    """Both paths end here: `rows` are instance rows whose column 0 is ignored and set to the index of the row's
    mesh in the frame's own list of keys (in order of first use)."""
    messages = []
    used: list[str] = []
    index: dict[str, int] = {}
    column = np.empty(len(keys))
    for i, key in enumerate(keys):
        k = index.get(key)
        if k is None:
            k = index[key] = len(used)
            used.append(key)
            if key not in sent:
                messages.append(mesh_message(scene.meshes[key]))
                sent.add(key)
        column[i] = k
    rows = np.array(rows, dtype=float, copy=True)
    rows[:, 0] = column
    messages.append({
        "v": VERSION, "type": "frame", "n": int(n), "time": float(time),
        "camera": [*map(float, camera.eye), *map(float, camera.target), *map(float, camera.up), float(camera.fov)],
        "light": [*map(float, light.direction), float(light.ambient)],
        "background": None if background is None else [float(c) for c in background],
        "meshes": used,
        "instances": _encode(rows),
        "segments": _pack(segments, SEGMENT_STRIDE),
        "shadows": _encode(shadows),
    })
    return messages


def _encode(rows: np.ndarray) -> str:
    return base64.b64encode(np.ascontiguousarray(rows, dtype="<f4").tobytes()).decode("ascii")


def from_wire(messages: list[dict], meshes: dict[str, Mesh]) -> Frame | None:
    """Read messages back (for tests and debugging): fills `meshes`, and returns the last frame as a Frame."""
    frame = None
    for message in messages:
        if message.get("v", 0) > VERSION:
            raise ValueError(f"wire version {message['v']} is newer than this reader ({VERSION})")
        if message["type"] == "mesh":
            vertices = _unpack(message["vertices"], 3).astype(np.float64)
            triangles = _unpack(message["triangles"], 3, "<u4").astype(np.int64)
            mesh = Mesh(vertices, triangles)
            meshes[message["key"]] = mesh               # by the sender's key: float32 may change the content hash
        elif message["type"] == "frame":
            frame = Frame()
            c = [float(v) for v in message["camera"]]
            frame.add(Camera(tuple(c[0:3]), tuple(c[3:6]), tuple(c[6:9]), c[9]))
            lt = [float(v) for v in message["light"]]
            frame.add(Light(tuple(lt[0:3]), lt[3]))
            keys = message["meshes"]
            for row in _unpack(message["instances"], INSTANCE_STRIDE).astype(float):
                frame.add(Instance(keys[int(row[0])], tuple(row[1:4]), tuple(row[4:13]), tuple(row[13:16]),
                                   tuple(row[16:20]), int(row[20]), bool(row[22]), int(row[21])))
            for row in _unpack(message["segments"], SEGMENT_STRIDE).astype(float):
                frame.add(Segment(tuple(row[0:3]), tuple(row[3:6]), tuple(row[6:10]), float(row[10])))
            for row in _unpack(message["shadows"], SHADOW_STRIDE).astype(float):
                frame.add(Shadow(tuple(row[0:3]), float(row[3]), float(row[4])))
    return frame


class WireSender:
    """Keeps what one receiver already has (its meshes) and counts frames: sender.messages(world) each frame."""

    def __init__(self) -> None:
        self.sent: set[str] = set()
        self.n = 0

    def messages(self, world) -> list[dict]:
        """The same messages as to_wire(*world.frame(), ...), built from arrays: no object per instance (FP-63)."""
        keys, rows, shadows, segments = world._draw_arrays()
        background = None if world.background is None else _background(world.background)
        out = _messages(world._scene, self.sent, keys, rows,
                        [[*s.start, *s.end, *s.color, s.width] for s in segments], shadows,
                        world.view.camera(), world.light, self.n, world.time, background)
        self.n += 1
        return out


def _background(color) -> tuple:
    from ._world3d import rgba
    return rgba(color)
