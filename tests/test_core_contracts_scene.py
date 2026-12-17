"""ADR-012 (scene model v2) in core: nodes with one parent, ids from the scene, removal that cascades (PLT-7, stories 1 and 2:
meshes held once by key, released when no node names them).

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
    assert imports == ["from __future__ import annotations", "import hashlib", "import math", "import struct",
                       "import sys"]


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
