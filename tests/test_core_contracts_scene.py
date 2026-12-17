"""ADR-012 (scene model v2) in core: nodes with one parent, ids from the scene, removal that cascades (PLT-7, stories 1 to 3:
meshes held once by key, released when no node names them; owners' moves, glow, labels and a frame of what changed).

The design note is docs/developer/scene_v2_design.md. Later stories add meshes by key, owners' transforms and the
frame, and the two encodings.
"""
from __future__ import annotations

import math
import random

import pytest

from funground.core_contracts import scene as scene_module
from funground.core_contracts.scene import IDENTITY, OWNERS, ROOT, Scene, compose, mesh_key


def turn_z(degrees, x=0.0, y=0.0, z=0.0):
    """A pose at (x, y, z), turned about z (up) by ``degrees``."""
    half = math.radians(degrees) / 2
    return (x, y, z, 0.0, 0.0, math.sin(half), math.cos(half))


def close(a, b, tol=1e-12):
    return all(abs(p - q) <= tol for p, q in zip(a, b)) and len(a) == len(b)


def test_ids_come_from_the_scene_start_at_one_and_are_never_reused():
    scene = Scene()
    first, second = scene.new_id(), scene.new_id()
    assert (first, second) == (1, 2) and ROOT == 0
    scene.add(first, ROOT, "group", "physics")
    scene.remove(first)
    with pytest.raises(ValueError, match="already used"):
        scene.add(first, ROOT, "group", "physics")
    assert scene.new_id() == 3


def test_an_id_must_be_handed_out_before_it_is_used_and_only_once():
    scene = Scene()
    with pytest.raises(ValueError, match="not handed out"):
        scene.add(7, ROOT, "mesh", "solids")
    id = scene.new_id()
    scene.add(id, ROOT, "mesh", "solids")
    with pytest.raises(ValueError, match="already used"):
        scene.add(id, ROOT, "mesh", "solids")


def test_the_parent_must_already_be_in_the_scene():
    scene = Scene()
    child = scene.new_id()
    with pytest.raises(ValueError, match="add the parent first"):
        scene.add(child, 99, "mesh", "circuits")
    assert child not in scene
    parent = scene.new_id()
    scene.add(parent, ROOT, "group", "circuits")
    scene.add(child, parent, "mesh", "circuits")
    assert scene.node(child).parent == parent and scene.node(parent).children == [child]


def test_kinds_owners_and_fields_are_closed_lists():
    scene = Scene()
    assert OWNERS == ("physics", "circuits", "solids", "sketch")
    with pytest.raises(ValueError, match="kind is one of"):
        scene.add(scene.new_id(), ROOT, "sprite", "solids")
    with pytest.raises(ValueError, match="owner is one of"):
        scene.add(scene.new_id(), ROOT, "mesh", "audio")
    with pytest.raises(ValueError, match="unknown: size"):
        scene.add(scene.new_id(), ROOT, "mesh", "solids", size=3)
    id = scene.new_id()
    scene.add(id, ROOT, "mesh", "solids", name="cup", color="#c84", visible=True)
    scene.set(id, visible=False)
    assert scene.node(id).fields == {"name": "cup", "color": "#c84", "visible": False}
    with pytest.raises(ValueError, match="parent is fixed"):
        scene.set(id, parent=ROOT)


def test_a_transform_is_seven_finite_numbers_with_a_unit_quaternion_xyzw():
    scene = Scene()
    with pytest.raises(ValueError, match="7 numbers"):
        scene.add(scene.new_id(), ROOT, "group", "physics", transform=(0, 0, 0))
    with pytest.raises(ValueError, match="length 1"):
        scene.add(scene.new_id(), ROOT, "group", "physics", transform=(0, 0, 0, 1, 0, 0, 1))
    with pytest.raises(ValueError, match="finite"):
        scene.add(scene.new_id(), ROOT, "group", "physics", transform=(math.nan, 0, 0, 0, 0, 0, 1))
    id = scene.new_id()
    scene.add(id, ROOT, "group", "physics")
    assert scene.node(id).transform == IDENTITY


def test_removing_a_node_removes_everything_under_it():
    scene = Scene()
    arm, forearm, hand, lamp = (scene.new_id() for _ in range(4))
    scene.add(arm, ROOT, "group", "physics")
    scene.add(forearm, arm, "mesh", "physics")
    scene.add(hand, forearm, "mesh", "physics")
    scene.add(lamp, ROOT, "light", "sketch")
    assert scene.remove(arm) == [hand, forearm, arm]          # children before their parents
    assert len(scene) == 1 and lamp in scene and scene.ids == (lamp,)
    with pytest.raises(KeyError, match="no node"):
        scene.remove(arm)


def test_ids_list_parents_before_children_in_the_order_added():
    scene = Scene()
    a, b, c, d = (scene.new_id() for _ in range(4))
    scene.add(a, ROOT, "group", "circuits")
    scene.add(b, ROOT, "group", "circuits")
    scene.add(c, a, "mesh", "circuits")
    scene.add(d, b, "mesh", "circuits")
    assert scene.ids == (a, c, b, d)


def test_a_child_follows_its_parent():
    scene = Scene()
    base, arm, horn = (scene.new_id() for _ in range(3))
    scene.add(base, ROOT, "group", "physics", transform=turn_z(90, x=1.0))
    scene.add(arm, base, "group", "physics", transform=(0.5, 0, 0, 0, 0, 0, 1))
    scene.add(horn, arm, "mesh", "circuits", transform=turn_z(90, x=0.1))
    # base at x = 1 turned 90° about z: its +x is the world's +y
    assert close(scene.world_pose(arm)[:3], (1.0, 0.5, 0.0))
    # the horn: 0.1 along the arm's +x (the world's +y), and turned 180° in all
    assert close(scene.world_pose(horn), (1.0, 0.6, 0.0) + turn_z(180)[3:])
    scene.node(base).transform = turn_z(0, x=2.0)              # the parent moves: the children follow
    assert close(scene.world_pose(horn)[:3], (2.6, 0.0, 0.0))


def test_compose_is_associative_and_has_identity_on_random_poses():
    rng = random.Random(12)

    def pose():
        q = [rng.gauss(0, 1) for _ in range(4)]
        n = math.sqrt(sum(v * v for v in q))
        return tuple(rng.uniform(-2, 2) for _ in range(3)) + tuple(v / n for v in q)

    for _ in range(200):
        a, b, c = pose(), pose(), pose()
        assert close(compose(compose(a, b), c), compose(a, compose(b, c)), 1e-9)
        assert close(compose(IDENTITY, a), a) and close(compose(a, IDENTITY), a, 1e-12)


def test_the_scene_is_not_on_f_and_imports_only_the_standard_library():
    import funground as f
    assert not hasattr(f, "Scene")
    source = open(scene_module.__file__, encoding="utf-8").read()
    imports = [line for line in source.splitlines() if line.startswith(("import ", "from "))]
    assert imports == ["from __future__ import annotations", "import array", "import base64", "import hashlib",
                       "import json", "import math", "import struct", "import sys",
                       "from .honest import Explanation, Value, untraced"]


# ---- meshes (story 2): the key, and release by node count

TETRA_V = [[0, 0, 0], [0.04, 0, 0], [0, 0.04, 0], [0, 0, 0.08]]      # metres
TETRA_T = [[0, 2, 1], [0, 1, 3], [0, 3, 2], [1, 2, 3]]
TETRA_KEY = "66767cb1a5324c30"     # numpy: sha1(float32 vertices .tobytes() + int32 triangles .tobytes())[:16], 17 Dec


def test_the_key_is_the_one_physics_and_solids_make():
    scene = Scene()
    assert scene.define(TETRA_V, TETRA_T) == TETRA_KEY
    flat = scene.define([v for row in TETRA_V for v in row], [i for row in TETRA_T for i in row])
    assert flat == TETRA_KEY                                        # flat or in rows: the same bytes
    import array
    assert scene.define(array.array("d", [v for row in TETRA_V for v in row]), TETRA_T) == TETRA_KEY


def test_the_key_matches_numpy_and_the_solid_library_when_they_are_installed():
    np = pytest.importorskip("numpy")
    v, t = np.array(TETRA_V, dtype=np.float64), np.array(TETRA_T, dtype=np.int64)
    import hashlib
    assert hashlib.sha1(v.astype("float32").tobytes() + t.astype("int32").tobytes()).hexdigest()[:16] == TETRA_KEY
    assert Scene().define(v, t) == TETRA_KEY                         # a numpy array is a buffer
    try:
        from funground_solid._resource import content_key
    except ImportError:
        return
    assert content_key(v, t) == TETRA_KEY


def test_a_1000_mm_box_from_solids_arrives_one_metre_tall_along_z():
    # solids converts at its own edge, with its one constant; the scene never converts. Read from the source, as
    # test_core_contracts_honest does, so the check runs without the solid library's engine installed.
    import re
    from conftest import ROOT as REPO
    source = (REPO / "solid" / "funground_solid" / "_resource.py").read_text(encoding="utf-8")
    metres_per_mm = float(re.search(r"^METRES_PER_MM = ([0-9.e-]+)", source, re.M).group(1))
    scene = Scene()
    mm = 1000.0
    corners = [(x, y, z) for z in (0, mm) for y in (0, mm) for x in (0, mm)]
    key = scene.define([[c * metres_per_mm for c in p] for p in corners],
                       [[0, 1, 2], [1, 3, 2], [4, 6, 5], [5, 6, 7]])
    mesh = scene.mesh(key)
    import struct
    zs = struct.unpack(f"<{mesh.vertex_count * 3}f", mesh.vertices)[2::3]
    assert (min(zs), max(zs)) == (0.0, 1.0)


def test_defining_the_same_mesh_again_is_free_and_bad_meshes_are_refused():
    scene = Scene()
    scene.define(TETRA_V, TETRA_T)
    scene.define(TETRA_V, TETRA_T)
    assert scene.meshes == (TETRA_KEY,)
    with pytest.raises(ValueError, match="x, y, z for each point"):
        scene.define([0, 0], TETRA_T)
    with pytest.raises(ValueError, match="names point 4"):
        scene.define(TETRA_V, [[0, 1, 4]])
    with pytest.raises(ValueError, match="three point numbers"):
        scene.define(TETRA_V, [0, 1])
    with pytest.raises(ValueError, match="finite"):
        scene.define([[0, 0, math.inf], [1, 0, 0], [0, 1, 0]], [[0, 1, 2]])


def mesh_node(scene, parent=ROOT, key=TETRA_KEY, owner="solids"):
    id = scene.new_id()
    scene.add(id, parent, "mesh", owner, mesh=key)
    return id


def test_a_mesh_is_released_when_no_node_names_it():
    scene = Scene()
    scene.define(TETRA_V, TETRA_T)
    first, second = mesh_node(scene), mesh_node(scene)
    assert scene.mesh(TETRA_KEY).users == 2
    scene.remove(first)
    assert scene.meshes == (TETRA_KEY,) and scene.released == []
    scene.remove(second)
    assert scene.meshes == () and scene.released == [TETRA_KEY]
    with pytest.raises(KeyError, match="define"):
        mesh_node(scene)


def test_removing_a_subtree_releases_every_mesh_it_named():
    scene = Scene()
    other = scene.define([[0, 0, 0], [1, 0, 0], [0, 1, 0]], [[0, 1, 2]])
    scene.define(TETRA_V, TETRA_T)
    body = scene.new_id()
    scene.add(body, ROOT, "group", "physics")
    mesh_node(scene, body, owner="physics")
    mesh_node(scene, body, key=other, owner="physics")
    scene.remove(body)
    assert sorted(scene.released) == sorted([TETRA_KEY, other]) and scene.meshes == ()


def test_changing_a_nodes_mesh_moves_the_count():
    scene = Scene()
    other = scene.define([[0, 0, 0], [1, 0, 0], [0, 1, 0]], [[0, 1, 2]])
    scene.define(TETRA_V, TETRA_T)
    id = mesh_node(scene)
    scene.set(id, mesh=other)
    assert scene.released == [TETRA_KEY] and scene.mesh(other).users == 1
    with pytest.raises(KeyError):
        scene.set(id, mesh="0000000000000000")
    assert scene.node(id).fields["mesh"] == other


def test_a_released_mesh_defined_again_is_no_longer_released():
    scene = Scene()
    scene.define(TETRA_V, TETRA_T)
    scene.remove(mesh_node(scene))
    assert scene.released == [TETRA_KEY]
    scene.define(TETRA_V, TETRA_T)
    assert scene.released == [] and scene.meshes == (TETRA_KEY,)


def test_only_a_mesh_node_names_a_mesh_and_an_unknown_key_changes_nothing():
    scene = Scene()
    scene.define(TETRA_V, TETRA_T)
    with pytest.raises(ValueError, match="only a node of kind 'mesh'"):
        scene.add(scene.new_id(), ROOT, "light", "sketch", mesh=TETRA_KEY)
    id = scene.new_id()
    with pytest.raises(KeyError):
        scene.add(id, ROOT, "mesh", "solids", mesh="ffffffffffffffff")
    assert id not in scene and scene.mesh(TETRA_KEY).users == 0
    assert mesh_key(b"", b"") == "da39a3ee5e6b4b0d"                  # sha1 of nothing, as a check of the function


# ---- owners, moves, glow, labels and the frame (story 3)

from funground.core_contracts.honest import Value, untraced  # noqa: E402


def ops(frame):
    return [m["op"] for m in frame["control"]]


def known_scene():
    """A scene whose first frame has gone: a physics body with a mesh, and a circuits LED on it."""
    scene = Scene()
    scene.define(TETRA_V, TETRA_T)
    body, led = scene.new_id(), scene.new_id()
    scene.add(body, ROOT, "mesh", "physics", mesh=TETRA_KEY, name="arm")
    scene.add(led, body, "mesh", "circuits", mesh=TETRA_KEY, name="LED1")
    first = scene.frame(0, 0.0)
    assert ops(first) == ["mesh.define", "node.add", "node.add"]
    return scene, body, led


def test_the_first_frame_defines_meshes_then_adds_nodes_parents_first():
    scene, body, led = known_scene()
    again = scene.frame(1, 1 / 60)
    assert again["control"] == [] and len(again["transforms"]["ids"]) == 0 and again["labels"] == []
    assert (again["v"], again["type"], again["step"]) == (2, "frame", 1)


def test_node_add_carries_the_transform_as_it_is_at_the_frame():
    scene = Scene()
    id = scene.new_id()
    scene.add(id, ROOT, "group", "physics")
    scene.move("physics", [id], turn_z(90, x=1.0))
    frame = scene.frame(0, 0.0)
    (add,) = frame["control"]
    assert add["transform"] == list(turn_z(90, x=1.0)) and len(frame["transforms"]["ids"]) == 0


def test_only_moved_nodes_travel_in_the_transform_channel():
    scene, body, led = known_scene()
    assert scene.move("physics", [body], turn_z(30, z=0.2)) == 1
    frame = scene.frame(1, 1 / 60)
    assert list(frame["transforms"]["ids"]) == [body]
    assert list(frame["transforms"]["values"]) == pytest.approx(turn_z(30, z=0.2), abs=1e-7)   # float32
    assert frame["control"] == []


def test_a_node_another_producer_owns_is_refused_counted_and_said_once():
    scene, body, led = known_scene()
    assert scene.move("circuits", [body, led], list(IDENTITY) * 2) == 1      # the LED is circuits'; the arm is not
    scene.move("circuits", [body], IDENTITY)
    assert scene.refused == {("circuits", "not the owner"): 2}
    (problem,) = scene.problems
    assert problem.kind == "diagnostic" and untraced(problem) == []
    assert problem.text == f"circuits tried to move node {body}, which belongs to physics; only a node's owner changes it."
    with pytest.raises(ValueError, match="owner is one of"):
        scene.move("audio", [body], IDENTITY)


def test_unknown_nodes_and_bad_transforms_are_refused_and_the_rest_taken():
    scene, body, led = known_scene()
    taken = scene.move("physics", [body, 999, body], list(turn_z(10)) + list(IDENTITY) + [0, 0, 0, 0, 0, 0, 2])
    assert taken == 1 and scene.node(body).transform == turn_z(10)
    assert scene.refused == {("physics", "unknown node"): 1, ("physics", "bad transform"): 1}
    assert all(untraced(p) == [] for p in scene.problems)
    with pytest.raises(ValueError, match="7 numbers a node"):
        scene.move("physics", [body], [0, 0, 0])


def test_glow_is_zero_to_one_from_its_owner_and_travels_as_set():
    scene, body, led = known_scene()
    assert scene.glow("circuits", [led], [0.75]) == 1
    assert scene.glow("circuits", [led], [1.5]) == 0
    problem = scene.problems[-1]
    assert problem.text == f"circuits gave node {led} a glow of 1.5; a glow is from 0 to 1." and untraced(problem) == []
    frame = scene.frame(1, 1 / 60)
    assert list(frame["emissive"]["ids"]) == [led] and list(frame["emissive"]["values"]) == [0.75]
    assert scene.frame(2, 2 / 60)["emissive"]["ids"].tolist() == []      # sent once, not every frame


def test_labels_are_for_one_frame_and_their_numbers_must_have_values():
    scene, body, led = known_scene()
    scene.label(led, (0, 0, 0.005), "12.2 mA", [Value("LED1.amps", 12.2, "mA")])
    with pytest.raises(ValueError, match="no value behind it"):
        scene.label(led, (0, 0, 0), "20 mA", [])
    with pytest.raises(KeyError):
        scene.label(999, (0, 0, 0), "here")
    (label,) = scene.frame(1, 1 / 60)["labels"]
    assert label == {"anchor": {"node": led, "at": [0.0, 0.0, 0.005]}, "text": "12.2 mA",
                     "values": [{"name": "LED1.amps", "value": 12.2, "unit": "mA"}], "size_px": 12}
    assert scene.frame(2, 2 / 60)["labels"] == []


def test_changed_fields_go_as_node_set_and_a_removal_as_one_node_remove():
    scene, body, led = known_scene()
    scene.set(led, color="#f00")
    scene.set(led, visible=False)
    assert scene.frame(1, 1 / 60)["control"] == [{"op": "node.set", "id": led, "color": "#f00", "visible": False}]
    scene.move("physics", [body], IDENTITY)
    scene.remove(body)
    frame = scene.frame(2, 2 / 60)
    assert ops(frame) == ["node.remove", "mesh.release"] and frame["control"][0]["id"] == body
    assert len(frame["transforms"]["ids"]) == 0                         # a removed node's move is dropped


def test_a_node_added_and_removed_between_frames_sends_nothing():
    scene, body, led = known_scene()
    extra = scene.new_id()
    scene.add(extra, body, "group", "physics")
    scene.remove(extra)
    assert scene.frame(1, 1 / 60)["control"] == []


def test_a_mesh_defined_and_released_between_frames_sends_nothing():
    scene = Scene()
    scene.define(TETRA_V, TETRA_T)
    id = mesh_node(scene)
    scene.remove(id)
    assert scene.frame(0, 0.0)["control"] == []


def test_a_known_mesh_released_and_defined_again_before_the_frame_sends_nothing():
    scene, body, led = known_scene()
    scene.remove(body)
    scene.define(TETRA_V, TETRA_T)
    assert ops(scene.frame(1, 1 / 60)) == ["node.remove"]


def test_the_frame_has_no_alpha_labels_and_glow_are_the_published_values():
    import inspect
    assert list(inspect.signature(Scene.frame).parameters) == ["self", "step", "time"]


# ---- the two encodings, the snapshot and encoded_size (story 4)

from funground.core_contracts.scene import (decode_file, decode_live, encode_file, encode_live,  # noqa: E402
                                            encoded_size)


def busy_frame():
    scene, body, led = known_scene()
    scene.move("physics", [body], turn_z(45, x=0.1, z=0.3))
    scene.glow("circuits", [led], [0.5])
    scene.label(led, (0, 0, 0.005), "12.2 mA", [Value("LED1.amps", 12.2, "mA", source="Ohm's law")])
    small = scene.define([[0, 0, 0], [0.01, 0, 0], [0, 0.01, 0]], [[0, 1, 2]])
    knob = scene.new_id()
    scene.add(knob, led, "mesh", "circuits", mesh=small, ext={"circuit": {"part": "R1", "fidelity": "typical"}})
    return scene, scene.frame(7, 7 / 60)


def test_both_encodings_give_back_the_same_frame():
    _, frame = busy_frame()
    header, buffers = encode_live(frame)
    assert decode_live(header, buffers) == frame
    assert decode_file(encode_file(frame)) == frame
    assert all(isinstance(b, bytes) for b in buffers) and len(buffers) == 6     # mesh 2, transforms 2, emissive 2


def test_the_live_header_is_json_with_buffer_references_and_v_2():
    import json
    _, frame = busy_frame()
    header, buffers = encode_live(frame)
    parsed = json.loads(header)
    assert parsed["v"] == 2 and parsed["transforms"]["ids"] == {"$buf": 2, "type": "array", "dtype": "u4"}
    assert parsed["control"][0]["vertices"] == {"$buf": 0, "type": "bytes"}
    assert buffers[0] == busy_frame()[1]["control"][0]["vertices"]               # float32 little-endian, as defined


def test_another_version_is_refused_and_unknown_fields_pass_through():
    import json
    _, frame = busy_frame()
    line = json.loads(encode_file(frame))
    line["v"] = 3
    with pytest.raises(ValueError, match="version 2"):
        decode_file(json.dumps(line))
    line["v"], line["future"] = 2, {"anything": [1, 2]}
    assert decode_file(json.dumps(line))["future"] == {"anything": [1, 2]}
    with pytest.raises(ValueError, match="version 2"):
        decode_live("[]", [])


def test_encoded_size_is_the_bytes_actually_encoded():
    _, frame = busy_frame()
    header, buffers = encode_live(frame)
    size = encoded_size(frame)
    assert size["live"] == len(header.encode()) + sum(map(len, buffers))
    assert size["file"] == len(encode_file(frame).encode())
    assert size["file"] > size["live"]                                          # base64 costs a third more


def test_a_snapshot_lets_a_late_receiver_rebuild_the_scene_and_changes_nothing():
    scene, _ = busy_frame()
    snap = scene.snapshot(8, 8 / 60)
    assert snap["type"] == "snapshot" and decode_file(encode_file(snap)) == snap
    adds = [m for m in snap["control"] if m["op"] == "node.add"]
    assert [m["id"] for m in adds] == list(scene.ids)                            # parents first
    defined = {m["key"] for m in snap["control"] if m["op"] == "mesh.define"}
    assert defined == {m["mesh"] for m in adds if m.get("mesh")}
    assert list(snap["emissive"]["values"]) == [0.5]
    assert scene.frame(8, 8 / 60)["control"] == []                               # the snapshot took nothing


def test_only_uint32_and_float32_arrays_go_on_the_wire():
    import array
    with pytest.raises(TypeError, match="uint32 and float32"):
        encode_file({"v": 2, "bad": array.array("d", [1.0])})


def test_a_frame_with_nothing_changed_is_small():
    scene, _ = busy_frame()
    quiet = scene.frame(9, 9 / 60)
    assert encoded_size(quiet)["live"] < 300
