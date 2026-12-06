"""Tests of ``ml.doodle_shape()`` (spike 39, twist 3): the doodle's twin with a second model file of 9 simple shapes.

The real-model tests use ``doodle_9_shapes.onnx`` in ml/tests/.models/ (FUNGROUND_ML_MODELS); a run without it skips them.
"""
from __future__ import annotations

import json
import math
import struct

import numpy as np
import pytest

import funground_ml
from funground import host_services
from funground.platform.browser_models import HostModels
from funground_ml import _doodle

from conftest import MODELS_FOLDER
from test_doodle import Page, drawn, model_input, ring


def triangle(cx, cy, r):
    corners = [(cx + r * math.sin(a), cy - r * math.cos(a)) for a in (0, 2 * math.pi / 3, 4 * math.pi / 3)]
    return [corners + [corners[0]]]


def square(cx, cy, r):
    return [[(cx - r, cy - r), (cx + r, cy - r), (cx + r, cy + r), (cx - r, cy + r), (cx - r, cy - r)]]


# ---- the words and the choosing
def test_the_nine_shapes_and_the_fit():
    assert len(_doodle.SHAPE_WORDS) == 9 and _doodle.SHAPE_FIT == 27 and _doodle.FIT == 24 and len(_doodle.WORDS) == 15


def test_choose_takes_the_words_it_is_given():
    scores = [0.0] * 9
    scores[2], scores[8] = 0.6, 0.4
    assert _doodle.choose(scores, 2, _doodle.SHAPE_WORDS) == [("triangle", 0.6), ("rectangle", 0.4)]
    assert _doodle.choose([0.0] * 9, 1, _doodle.SHAPE_WORDS) is None
    with pytest.raises(ValueError, match="9 scores, not 15"):
        _doodle.choose([0.1] * 15, 1, _doodle.SHAPE_WORDS)


def test_a_longer_side_of_27_takes_27_of_28_pixels_and_the_doodle_fit_is_unchanged():
    picture = drawn(300, 300, [ring(150, 150, 100)])
    rows, columns = np.nonzero(model_input(picture) > 0.5)
    assert 22 <= columns.max() - columns.min() + 1 <= 26                       # ink_picture's default: 24
    from funground_ml._source import Frame

    wide = _doodle.ink_picture(*Frame(picture, mirrored=False).rgba(), fit=_doodle.SHAPE_FIT)
    rows, columns = np.nonzero(wide > 0.5)
    assert 25 <= columns.max() - columns.min() + 1 <= 28


@pytest.mark.parametrize("k, error", [(0, ValueError), (10, ValueError), (2.0, TypeError), (True, TypeError), ("2", TypeError)])
def test_k_must_be_a_whole_number_from_1_to_9(k, error):
    with pytest.raises(error, match="k must be"):
        funground_ml.doodle_shape(drawn(40, 40, []), k)


def test_a_source_that_is_not_a_picture_or_camera_is_refused():
    with pytest.raises(TypeError):
        funground_ml.doodle_shape("a drawing")



# ---- in a web page
@pytest.fixture
def page(monkeypatch):
    stand_in = Page()
    monkeypatch.setattr(host_services, "models", stand_in.models)
    return stand_in


def test_in_a_page_the_picture_goes_out_as_a_shape_task_and_nine_scores_come_back(page):
    picture = drawn(120, 90, [ring(60, 45, 30)])
    assert funground_ml.doodle_shape(picture) is None
    [request] = page.requests()
    assert (request["task"], request["key"]) == ("doodle_shape", id(picture))
    page.models.push_scores("doodle_shape", id(picture), struct.pack("<9f", 0.1, 0.0, 0.7, 0, 0, 0, 0, 0, 0.2))
    found = funground_ml.doodle_shape(picture, 2)
    assert (found.name, round(found.score, 3)) == ("triangle", 0.7)
    assert [(g.name, round(g.score, 3)) for g in found.next] == [("rectangle", 0.2)]
    page.models.push_scores("doodle_shape", id(picture), bytes(36))                 # (a result for a request not in flight is ignored)
    assert funground_ml.doodle_shape(picture).name == "triangle"


def test_in_a_page_nine_zeros_give_none(page):
    picture = drawn(60, 60, [])
    funground_ml.doodle_shape(picture)
    page.models.push_scores("doodle_shape", id(picture), bytes(36))
    assert funground_ml.doodle_shape(picture) is None


# ---- the real model on a computer
@pytest.fixture(scope="module")
def shape_model():
    from funground_ml import _fetch

    path = MODELS_FOLDER / _fetch.MODELS["doodle_shape"].local_name
    if not path.exists():
        pytest.skip(f"the shape model is not in {MODELS_FOLDER} (it is downloaded once it is published)")
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv(_fetch.ENVIRONMENT, str(MODELS_FOLDER))
        yield path


@pytest.mark.model
def test_the_model_file_knows_the_9_shapes_in_the_order_of_shape_words_and_the_fit(shape_model):
    from funground_ml import _runtime

    facts = _runtime.session(str(shape_model)).get_modelmeta().custom_metadata_map
    assert tuple(json.loads(facts["words"])) == _doodle.SHAPE_WORDS and float(facts["fit"]) == _doodle.SHAPE_FIT


@pytest.mark.model
@pytest.mark.parametrize("name, strokes", [("circle", [ring(200, 160, 110)]), ("triangle", triangle(200, 170, 120)),
                                            ("square", square(200, 160, 100))])
def test_a_drawn_shape_is_named(shape_model, name, strokes):
    found = funground_ml.doodle_shape(drawn(400, 320, strokes, pen=6), 3)
    assert found.name == name
    assert 0 < found.score <= 1 and sum([found.score] + [g.score for g in found.next]) <= 1.0 + 1e-6


@pytest.mark.model
def test_a_blank_picture_gives_none(shape_model):
    assert funground_ml.doodle_shape(drawn(100, 100, [])) is None


@pytest.mark.model
def test_guess_drawing_is_the_shape_model_s_own_28_by_28_at_a_fit_of_27(shape_model):
    from funground_ml._source import Frame

    picture = drawn(400, 320, [ring(200, 160, 110)], pen=6)
    read = _doodle.ink_picture(*Frame(picture, mirrored=False).rgba(), fit=_doodle.SHAPE_FIT)
    assert funground_ml.doodle_shape(picture).drawing._snapshot().pixels == _doodle.drawing_pixels(read.ravel().tolist())


def test_in_a_page_a_shape_s_drawing_comes_back_too(page):
    picture = drawn(80, 80, [ring(40, 40, 30)])
    funground_ml.doodle_shape(picture)
    page.models.push_scores("doodle_shape", id(picture), struct.pack("<9f", 1, 0, 0, 0, 0, 0, 0, 0, 0), bytes(4 * 784))
    assert (funground_ml.doodle_shape(picture).drawing.width, funground_ml.doodle_shape(picture).drawing.height) == (28, 28)
