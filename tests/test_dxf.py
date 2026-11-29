"""DXF for laser cutters (S-346, contract D6): what f.save("x.dxf") writes, read back with a small reader."""
from __future__ import annotations

import math

import pytest

import funground as p
from funground import api, ir
from funground.color import Color
from funground.export import save_frame
from funground.export.dxf import layer_name, nearest_aci
from funground.state import GraphicsState

MM = 72 / 25.4                       # points in a millimetre
RED, BLUE = Color(255, 0, 0), Color(0, 0, 255)


def read_dxf(path):
    """{"header": {name: value}, "layers": {name: aci}, "shapes": [(layer, closed, [(x, y), ...])]}."""
    lines = path.read_text(encoding="ascii").splitlines()
    assert len(lines) % 2 == 0
    pairs = [(int(code), value) for code, value in zip(lines[0::2], lines[1::2])]
    assert pairs[-1] == (0, "EOF")
    header, layers, shapes, section, entity, var = {}, {}, [], None, None, None
    poly = None
    for code, value in pairs + [(0, "END")]:
        if code == 0 and entity is not None:                       # finish the entity before
            kind, data = entity
            if section == "TABLES" and kind == "LAYER":
                layers[data[2][0]] = int(data[62][0])
            elif kind == "LINE":
                shapes.append((data[8][0], False, [(float(data[10][0]), float(data[20][0])),
                                                   (float(data[11][0]), float(data[21][0]))]))
            elif kind == "POLYLINE":
                poly = (data[8][0], bool(int(data[70][0]) & 1), [])
            elif kind == "VERTEX":
                poly[2].append((float(data[10][0]), float(data[20][0])))
            elif kind == "SEQEND":
                shapes.append(poly)
                poly = None
            entity = None
        if code == 0:
            if value == "SECTION":
                section = "?"
            elif value not in ("ENDSEC", "EOF", "END", "TABLE", "ENDTAB"):
                entity = (value, {})
        elif code == 2 and section == "?":
            section = value
        elif section == "HEADER":
            if code == 9:
                var = value
            else:
                header.setdefault(var, []).append(value)
        elif entity is not None:
            entity[1].setdefault(code, []).append(value)
    return {"header": header, "layers": layers, "shapes": shapes}


def save(tmp_path, ops, width=MM * 100, height=MM * 50):
    out = tmp_path / "out.dxf"
    save_frame(ir.Frame([ir.Clear(Color(255, 255, 255)), *ops]), str(out), width, height)
    return read_dxf(out)


def stroked(color=RED, **kw):
    return GraphicsState(fill=None, stroke=color, **kw)


def test_a_rectangle_is_one_closed_line_in_millimetres_with_y_up(tmp_path):
    dxf = save(tmp_path, [ir.Rect(10 * MM, 5 * MM, 30 * MM, 20 * MM, stroked())])
    assert dxf["header"]["$INSUNITS"] == ["4"] and dxf["header"]["$ACADVER"] == ["AC1009"]
    [(layer, closed, points)] = dxf["shapes"]
    assert layer == "RED" and closed and dxf["layers"] == {"RED": 1}
    assert sorted(points) == [(10, 25), (10, 45), (40, 25), (40, 45)]     # the page is 50 mm tall: y = 50 - y


def test_a_circle_is_closed_and_within_a_hundredth_of_a_millimetre(tmp_path):
    dxf = save(tmp_path, [ir.Circle(50 * MM, 25 * MM, 20 * MM, stroked())])
    [(_, closed, points)] = dxf["shapes"]
    assert closed and len(points) > 16
    assert all(abs(math.hypot(x - 50, y - 25) - 10) <= 0.011 for x, y in points)


def test_the_same_line_drawn_twice_is_written_once(tmp_path):
    rect = ir.Rect(10 * MM, 5 * MM, 30 * MM, 20 * MM, stroked())
    line = ir.Line(0, 0, 50 * MM, 0, stroked())
    back = ir.Line(50 * MM, 0, 0, 0, stroked())                         # the same line, drawn the other way
    assert len(save(tmp_path, [rect, rect, line, back])["shapes"]) == 2


def test_a_filled_and_stroked_shape_is_written_once_as_its_stroke(tmp_path):
    both = GraphicsState(fill=Color(255, 255, 255), stroke=RED)
    [(layer, _, _)] = save(tmp_path, [ir.Rect(10 * MM, 5 * MM, 30 * MM, 20 * MM, both)])["shapes"]
    assert layer == "RED"


def test_a_fill_with_no_stroke_keeps_its_outline_on_the_fill_colour(tmp_path):
    fill_only = GraphicsState(fill=Color(0x1F, 0x5F, 0xBF), stroke=None)
    [(layer, closed, _)] = save(tmp_path, [ir.Circle(50 * MM, 25 * MM, 20 * MM, fill_only)])["shapes"]
    assert layer == "1F5FBF" and closed


def test_a_dashed_stroke_is_written_as_its_dashes(tmp_path):
    dashed = stroked(BLUE, dash=(2 * MM, 1 * MM))
    shapes = save(tmp_path, [ir.Line(0, 10 * MM, 30 * MM, 10 * MM, dashed)])["shapes"]
    assert len(shapes) == 10 and all(layer == "BLUE" for layer, _, _ in shapes)
    assert sum(abs(pts[-1][0] - pts[0][0]) for _, _, pts in shapes) == pytest.approx(20, abs=0.01)


def test_a_transform_is_applied_and_the_width_is_not_kept(tmp_path):
    ops = [ir.Save(), ir.Concat(_scale(MM)), ir.Rect(0, 0, 10, 10, stroked(stroke_width=8)), ir.Restore()]
    [(_, _, points)] = save(tmp_path, ops)["shapes"]
    assert sorted(points) == [(0, 40), (0, 50), (10, 40), (10, 50)]


def test_backgrounds_and_see_through_colours_are_left_out(tmp_path):
    clear = GraphicsState(fill=None, stroke=Color(255, 0, 0, 0))
    assert save(tmp_path, [ir.Rect(0, 0, 10, 10, clear)])["shapes"] == []


def test_layer_names_and_colour_indexes():
    assert layer_name((255, 0, 0)) == "RED" and layer_name((31, 95, 191)) == "1F5FBF"
    assert nearest_aci((0, 0, 0)) == 7 and nearest_aci((255, 255, 255)) == 7 and nearest_aci((31, 95, 191)) == 5


def test_f_save_and_a_picture_save_write_a_dxf(tmp_path, canvas):
    sheet = p.create_graphics(round(p.mm(60)), round(p.mm(30)))
    sheet.no_fill()
    sheet.stroke("red")
    sheet.rect(p.mm(10), p.mm(10), p.mm(20), p.mm(10))
    sheet.save(str(tmp_path / "sheet.dxf"))
    [(layer, closed, points)] = read_dxf(tmp_path / "sheet.dxf")["shapes"]
    assert layer == "RED" and closed
    assert {round(x, 1) for x, _ in points} == {10.0, 30.0}

    api.active_sketch()._script = True
    p.no_fill()
    p.stroke("blue")
    p.circle(50, 50, 40)
    p.save(str(tmp_path / "canvas.dxf"))
    assert [layer for layer, _, _ in read_dxf(tmp_path / "canvas.dxf")["shapes"]] == ["BLUE"]


def test_a_document_of_several_pages_writes_one_dxf_per_page(tmp_path, canvas):
    api.active_sketch()._script = True
    p.no_fill()
    p.stroke("red")
    p.circle(50, 50, 40)
    p.new_page()
    p.no_fill()
    p.stroke("blue")
    p.rect(10, 10, 20, 20)
    p.save(str(tmp_path / "box.dxf"))
    assert [layer for layer, _, _ in read_dxf(tmp_path / "box_1.dxf")["shapes"]] == ["RED"]
    assert [layer for layer, _, _ in read_dxf(tmp_path / "box_2.dxf")["shapes"]] == ["BLUE"]


def test_bleed_and_marks_are_for_a_pdf_not_a_dxf(canvas):
    with pytest.raises(ValueError, match="bleed and marks are for a PDF"):
        p.save("box.dxf", bleed=3)


def test_dpi_is_for_a_png_not_a_dxf(canvas):
    with pytest.raises(ValueError, match="PDF, SVG or DXF is vector"):
        p.save("box.dxf", dpi=300)


def _scale(k):
    from funground.geometry import Transform
    return Transform(k, 0, 0, k, 0, 0)


