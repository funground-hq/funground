"""Saving a solid as .glb, binary glTF 2.0, to look at in a viewer (FS-S-004).

Checked once by hand with the Khronos glTF validator (npm gltf-validator 2.0.0-dev.3.10, 16 Dec 2026): a vase gave
0 errors, 0 warnings, 0 infos. These tests read the file back by the spec's own layout.
"""
from __future__ import annotations

import json
import math
import struct

import numpy as np
import pytest

from funground import solid


def _read(path):
    data = path.read_bytes()
    magic, version, total = struct.unpack_from("<4sII", data, 0)
    json_length, json_kind = struct.unpack_from("<I4s", data, 12)
    gltf = json.loads(data[20:20 + json_length])
    bin_at = 20 + json_length
    bin_length, bin_kind = struct.unpack_from("<I4s", data, bin_at)
    return (magic, version, total, len(data), json_kind, bin_kind), gltf, data[bin_at + 8:bin_at + 8 + bin_length]


def _cup():
    return solid.cylinder(40, 40) - solid.cylinder(40, 36).translate(0, 0, 2)


def test_the_file_has_the_glb_layout(tmp_path):
    _cup().save(tmp_path / "cup.glb")
    (magic, version, total, size, json_kind, bin_kind), gltf, _ = _read(tmp_path / "cup.glb")
    assert (magic, version, json_kind, bin_kind) == (b"glTF", 2, b"JSON", b"BIN\0")
    assert total == size and size % 4 == 0
    assert gltf["asset"]["version"] == "2.0"


def test_it_holds_the_mesh_resource_bytes_exactly(tmp_path):
    cup = _cup()
    cup.save(tmp_path / "cup.glb")
    _, gltf, binary = _read(tmp_path / "cup.glb")
    r = solid.mesh_resource(cup)
    pos, idx = gltf["accessors"]
    views = gltf["bufferViews"]
    v = np.frombuffer(binary, "<f4", pos["count"] * 3, views[0]["byteOffset"]).reshape(-1, 3)
    t = np.frombuffer(binary, "<u4", idx["count"], views[1]["byteOffset"]).reshape(-1, 3)
    assert np.array_equal(v, r.vertices) and np.array_equal(t, r.triangles)
    assert pos["min"] == pytest.approx(r.vertices.min(0).tolist()) and pos["max"] == pytest.approx(r.vertices.max(0).tolist())
    extras = gltf["meshes"][0]["extras"]["funground"]
    assert extras["key"] == r.key and extras["units"] == "m" and extras["approximations"] == [str(line) for line in r.approximations]


def test_the_node_turns_z_up_into_glTF_y_up(tmp_path):
    solid.box(10, 10, 10).save(tmp_path / "box.glb")
    _, gltf, _ = _read(tmp_path / "box.glb")
    x, y, z, w = gltf["nodes"][0]["rotation"]
    # rotate the z axis by the quaternion: it must land on +y
    up = (2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y))
    assert up == pytest.approx((0, 1, 0)) and math.isclose(x * x + y * y + z * z + w * w, 1)


def test_glb_is_offered_in_the_message_for_a_wrong_ending(tmp_path):
    with pytest.raises(ValueError, match=r"\.3mf or \.stl \(to print\) or \.glb \(to look at\)"):
        _cup().save(tmp_path / "cup.obj")
