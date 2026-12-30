"""Parts out to a 3D program and back (.glb with several parts, and solid.load()).

tests/data: tea_set_moved.glb and tea_set_reshaped.glb were written by Blender 5.3.1 on 30 Dec 2026 from the .glb
that examples/make/solid/tea_set.py saves. In the first, the parts were put together with G, R and S; in the second
the saucer's rim was also widened in Edit Mode (S, Shift+Z, 1.25).
"""
from __future__ import annotations

import json
import struct
from pathlib import Path

import pytest

from funground import solid
from funground_solid import _glb

DATA = Path(__file__).parent / "data"


def _gltf(path):
    data = path.read_bytes()
    return json.loads(data[20:20 + struct.unpack_from("<I", data, 12)[0]])


def _parts():
    cup = solid.revolve([(0, 0), (30, 0), (36, 80), (33, 80), (27, 4), (0, 4)])
    bar = solid.box(10, 30, 40).scale(1, 1.5, 1).rotate(10, 20, 30).translate(40, 1, 20)
    return cup, bar


def test_parts_come_back_the_same_size_and_in_the_same_place(tmp_path):
    cup, bar = _parts()
    solid.save([cup, bar], tmp_path / "set.glb", color=["orange", "teal"], names=["cup", "bar"])
    back = solid.load(tmp_path / "set.glb")
    assert list(back) == ["cup", "bar"]
    for one, name in ((cup, "cup"), (bar, "bar")):
        assert back[name].bounds() == pytest.approx(one.bounds(), abs=1e-4)
        assert back[name].volume == pytest.approx(one.volume, rel=1e-5)
        assert back[name].is_printable() and _glb.same_shape(one, back[name])


def test_a_part_keeps_its_name_colour_and_place_in_the_file(tmp_path):
    cup, bar = _parts()
    solid.save([cup, bar], tmp_path / "set.glb", color=["white", "red"], names=["cup", "bar"])
    gltf = _gltf(tmp_path / "set.glb")
    assert [n["name"] for n in gltf["nodes"]] == ["cup", "bar"]
    assert "rotation" not in gltf["nodes"][0] and "translation" not in gltf["nodes"][0]     # nothing odd to undo
    assert gltf["nodes"][1]["translation"] == pytest.approx([0.040, 0.020, -0.001])          # metres, y up
    assert gltf["nodes"][1]["scale"] == pytest.approx([1, 1, 1.5])
    assert gltf["materials"][1]["pbrMetallicRoughness"]["baseColorFactor"] == [1, 0, 0, 1]


def test_one_part_with_a_colour_keeps_it(tmp_path):
    solid.box(10, 10, 10).save(tmp_path / "box.glb", color="red")
    assert _gltf(tmp_path / "box.glb")["materials"][0]["pbrMetallicRoughness"]["baseColorFactor"] == [1, 0, 0, 1]


def test_placement_reads_the_last_calls_and_placed_makes_them_again():
    bar = _parts()[1]
    base, move, turn, scale = _glb.placement(bar)
    assert (move, turn, scale) == (pytest.approx((40, 1, 20)), pytest.approx((10, 20, 30)), pytest.approx((1, 1.5, 1)))
    assert base.size == pytest.approx((10, 30, 40))
    assert _glb.placed(base, move, turn, scale).bounds() == pytest.approx(bar.bounds())


@pytest.mark.parametrize("turn", [(90, 0, 0), (0, 90, 0), (0, -90, 25), (12, 90, -40), (180, 0, 45), (-30, 75, 200)])
def test_every_turn_survives_the_file(turn, tmp_path):
    part = solid.box(10, 20, 30).rotate(*turn).translate(5, 6, 7)
    solid.save([part, part], tmp_path / "t.glb", names=["a", "b"])
    assert solid.load(tmp_path / "t.glb")["a"].bounds() == pytest.approx(part.bounds(), abs=1e-3)


def test_a_mirrored_or_slanted_part_keeps_its_shape(tmp_path):
    wedge = solid.extrude([(0, 0), (30, 0), (0, 10)], 5)
    mirrored = wedge.rotate(z=20).mirror("x")
    slanted = wedge.rotate(z=30).scale(1, 3, 1).translate(4, 0, 0)
    solid.save([mirrored, slanted], tmp_path / "m.glb", names=["mirrored", "slanted"])
    back = solid.load(tmp_path / "m.glb")
    for one, name in ((mirrored, "mirrored"), (slanted, "slanted")):
        assert back[name].bounds() == pytest.approx(one.bounds(), abs=1e-4), name
        assert back[name].volume == pytest.approx(one.volume, rel=1e-5), name


def test_the_plain_one_part_file_loads_too(tmp_path):
    cup = _parts()[0]
    cup.save(tmp_path / "cup.glb")
    assert solid.load(tmp_path / "cup.glb")["cup"].bounds() == pytest.approx(cup.bounds(), abs=1e-4)


def test_what_blender_moved_comes_back_as_places():
    parts = solid.load(DATA / "tea_set_moved.glb")
    assert _glb.placement(parts["cup"])[1] == pytest.approx((0, 0, 5), abs=1e-4)
    _, move, turn, _ = _glb.placement(parts["handle"])
    assert (move, turn) == (pytest.approx((32, 0, 50), abs=1e-4), pytest.approx((90, 0, 0), abs=1e-3))
    assert _glb.placement(parts["saucer"])[3] == pytest.approx((1.2, 1.2, 1), abs=1e-5)


def test_what_blender_reshaped_is_a_solid_to_cut_and_save(tmp_path):
    moved, reshaped = (solid.load(DATA / f"tea_set_{n}.glb") for n in ("moved", "reshaped"))
    assert _glb.same_shape(moved["cup"], reshaped["cup"])
    assert not _glb.same_shape(moved["saucer"], reshaped["saucer"])
    saucer = reshaped["saucer"]
    assert saucer.size[0] == pytest.approx(46 * 2 * 1.25 * 1.2, abs=0.2)
    drilled = saucer - solid.cylinder(50, 6, center=True)
    assert 0 < drilled.volume < saucer.volume
    drilled.save(tmp_path / "saucer.3mf")
    assert any("tea_set_reshaped.glb" in str(line) for line in solid.mesh_resource(saucer).approximations)


def test_a_part_with_a_hole_in_its_surface_is_an_error_that_names_it(tmp_path):
    solid.save([solid.box(10, 10, 10)], tmp_path / "box.glb", names=["lid"])
    data = bytearray((tmp_path / "box.glb").read_bytes())
    gltf = _gltf(tmp_path / "box.glb")
    start = 28 + struct.unpack_from("<I", data, 12)[0] + gltf["bufferViews"][1]["byteOffset"]
    data[start:start + 12] = bytes(12)                     # the first triangle becomes a point
    (tmp_path / "open.glb").write_bytes(data)
    with pytest.raises(ValueError, match=r'open\.glb: "lid" is not a closed solid: 3 of its edges'):
        solid.load(tmp_path / "open.glb")


def test_the_wrong_file_is_a_plain_error(tmp_path):
    with pytest.raises(ValueError, match=r"reads \.glb files, not \.obj"):
        solid.load("cup.obj")
    (tmp_path / "not.glb").write_text("hello, this is only text, not a model")
    with pytest.raises(ValueError, match="is not a .glb file"):
        solid.load(tmp_path / "not.glb")
    with pytest.raises(TypeError, match="must be text"):
        solid.load(3)


def test_several_parts_still_do_not_go_in_an_stl(tmp_path):
    with pytest.raises(ValueError, match=r"only as \.3mf or \.glb"):
        solid.save(list(_parts()), tmp_path / "set.stl")
