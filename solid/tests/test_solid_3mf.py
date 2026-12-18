"""Into the slicer (FS-S-018, card FAB-20): a 3MF with its unit, each part's name and colour, where it was built."""
from __future__ import annotations

import warnings
import xml.etree.ElementTree as ET
import zipfile

import pytest

from funground import solid
from funground.capabilities import FungroundWarning

NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}


def _model(path):
    with zipfile.ZipFile(path) as z:
        return ET.fromstring(z.read("3D/3dmodel.model"))


def _objects(root):
    return root.findall("m:resources/m:object", NS)


def _box_of(obj):
    points = [(float(v.get("x")), float(v.get("y")), float(v.get("z"))) for v in obj.iter(f"{{{NS['m']}}}vertex")]
    return tuple(min(p[i] for p in points) for i in range(3)) + tuple(max(p[i] for p in points) for i in range(3))


def _parts():
    box = solid.box(40, 40, 20) - solid.box(36, 36, 20).translate(2, 2, 2)
    lid = solid.box(40, 40, 3).translate(50, 0, 0)
    return box, lid


def test_several_solids_are_separate_objects_with_names_and_colours(tmp_path):
    box, lid = _parts()
    solid.save([box, lid], tmp_path / "set.3mf", color=["cornflowerblue", (255, 215, 0)], names=["box", "lid"])
    root = _model(tmp_path / "set.3mf")
    assert root.get("unit") == "millimeter"
    bases = root.findall("m:resources/m:basematerials/m:base", NS)
    assert [(b.get("name"), b.get("displaycolor")) for b in bases] == [("box", "#6495EDFF"), ("lid", "#FFD700FF")]
    group = root.find("m:resources/m:basematerials", NS).get("id")
    objects = _objects(root)
    assert [(o.get("name"), o.get("pid"), o.get("pindex")) for o in objects] == [("box", group, "0"),
                                                                                ("lid", group, "1")]
    items = [i.get("objectid") for i in root.findall("m:build/m:item", NS)]
    assert items == [o.get("id") for o in objects]
    assert all(i.get("transform") is None for i in root.findall("m:build/m:item", NS))   # nothing is moved


def test_each_part_stays_where_it_was_built_at_true_size(tmp_path):
    box, lid = _parts()
    solid.save([box, lid], tmp_path / "set.3mf")
    boxes = [_box_of(o) for o in _objects(_model(tmp_path / "set.3mf"))]
    assert boxes == [pytest.approx((0, 0, 0, 40, 40, 20)), pytest.approx((50, 0, 0, 90, 40, 3))]


def test_one_solid_keeps_a_colour_and_a_name_and_the_file_its_title(tmp_path):
    solid.cylinder(10, 10).save(tmp_path / "peg.3mf", color="#336699", name="peg")
    root = _model(tmp_path / "peg.3mf")
    (obj,) = _objects(root)
    assert obj.get("name") == "peg" and obj.get("pindex") == "0"
    assert root.find("m:resources/m:basematerials/m:base", NS).get("displaycolor") == "#336699FF"
    titles = [m.text for m in root.findall("m:metadata", NS) if m.get("name") == "Title"]
    assert titles == ["peg"]


def test_without_a_colour_no_material_is_written(tmp_path):
    solid.box(10, 10, 10).save(tmp_path / "plain.3mf")
    root = _model(tmp_path / "plain.3mf")
    assert root.find("m:resources/m:basematerials", NS) is None
    (obj,) = _objects(root)
    assert obj.get("pid") is None and obj.get("name") is None


def test_only_some_parts_coloured_point_at_their_own(tmp_path):
    a, b = _parts()
    c = solid.sphere(10).translate(0, 60, 5)
    solid.save([a, b, c], tmp_path / "mixed.3mf", color=[None, "red", "blue"])
    objects = _objects(_model(tmp_path / "mixed.3mf"))
    assert [o.get("pindex") for o in objects] == [None, "0", "1"]


def test_names_are_escaped_and_one_name_numbers_several(tmp_path):
    a, b = _parts()
    solid.save([a, b], tmp_path / "x.3mf", names="tray <big> & \"deep\"")
    names = [o.get("name") for o in _objects(_model(tmp_path / "x.3mf"))]
    assert names == ['tray <big> & "deep" 1', 'tray <big> & "deep" 2']


def test_save_with_a_printer_warns_about_each_part_and_still_saves(tmp_path):
    big = solid.box(300, 20, 3)
    small = solid.box(10, 10, 10)
    with pytest.warns(FungroundWarning, match=r"solid 1: fits the bed"):
        solid.save([big, small], tmp_path / "two.3mf", printer="Prusa MINI+")
    assert (tmp_path / "two.3mf").stat().st_size > 0
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        solid.save(small, tmp_path / "one.3mf", printer="Prusa MINI+")


@pytest.mark.parametrize("call, error, words", [
    (lambda p: solid.save(list(_parts()), p / "set.stl"), ValueError, "only as .3mf"),
    (lambda p: solid.save(list(_parts()), p / "set.3mf", names=["one"]), ValueError, "one name for each"),
    (lambda p: solid.save(list(_parts()), p / "set.3mf", color=["red"]), ValueError, "one colour for each"),
    (lambda p: solid.save([solid.box(5, 5, 5), solid.box(5, 5, 5) - solid.box(9, 9, 9).translate(-1, -1, -1)],
                          p / "set.3mf"), ValueError, "solid 2 of 2 is empty"),
    (lambda p: solid.save([], p / "set.3mf"), ValueError, "at least one"),
    (lambda p: solid.save(["box"], p / "set.3mf"), TypeError, "needs a solid"),
    (lambda p: solid.box(5, 5, 5).save(p / "x.3mf", name=3), TypeError, "name must be text"),
])
def test_a_mistake_is_said_plainly(tmp_path, call, error, words):
    with pytest.raises(error, match=words):
        call(tmp_path)


def test_one_solid_still_saves_as_stl_and_glb(tmp_path):
    solid.save(solid.box(5, 5, 5), tmp_path / "a.stl", color="red")          # STL has no colours: it is left out
    solid.save(solid.box(5, 5, 5), tmp_path / "a.glb")
    assert (tmp_path / "a.stl").stat().st_size == 84 + 12 * 50
    assert (tmp_path / "a.glb").read_bytes()[:4] == b"glTF"
