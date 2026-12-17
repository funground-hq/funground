"""ADR-012 (scene model v2) in core: nodes with one parent, ids from the scene, removal that cascades (PLT-7, story 1).

The design note is docs/developer/scene_v2_design.md. Later stories add meshes by key, owners' transforms and the
frame, and the two encodings.
"""
from __future__ import annotations

import math
import random

import pytest

from funground.core_contracts import scene as scene_module
from funground.core_contracts.scene import IDENTITY, OWNERS, ROOT, Scene, compose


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
    assert imports == ["from __future__ import annotations", "import math"]
