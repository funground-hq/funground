"""Tests of ``ml.doodle()`` (S-414, contract ML9): the drawing the model reads, choosing the answer, the page's path, and the
real model on drawn pictures.

The real-model tests use ``doodle_15_things.onnx`` in ml/tests/.models/ (FUNGROUND_ML_MODELS); a run without it skips them.
"""
from __future__ import annotations

import json
import math
import struct

import numpy as np
import pytest

import funground_ml
from funground import host_services
from funground.platform.browser_models import HostModels, ScoresResult, SoundResult
from funground.picture import Picture
from funground_ml import _doodle

from conftest import FakeCamera, MODELS_FOLDER


def drawn(width: int, height: int, strokes, pen: float = 4.0, ink=(0, 0, 0), paper=(255, 255, 255), alpha: int = 255):
    """A picture of *strokes* (each a list of (x, y)), lines *pen* wide in *ink* on *paper*: an opaque Picture."""
    ys, xs = np.mgrid[:height, :width] + 0.5
    near = np.full((height, width), np.inf)
    for stroke in strokes:
        for (x0, y0), (x1, y1) in zip(stroke, stroke[1:]):
            dx, dy = x1 - x0, y1 - y0
            t = np.clip(((xs - x0) * dx + (ys - y0) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
            near = np.minimum(near, np.hypot(xs - x0 - t * dx, ys - y0 - t * dy))
    cover = np.clip(pen / 2 + 0.5 - near, 0, 1)[:, :, None]
    rgb = np.asarray(paper, float) * (1 - cover) + np.asarray(ink, float) * cover
    bgra = np.dstack([rgb[:, :, 2], rgb[:, :, 1], rgb[:, :, 0], np.full((height, width), alpha)]).astype(np.uint8)
    if alpha < 255:                                           # premultiplied, as a Picture keeps them
        bgra[:, :, :3] = (bgra[:, :, :3].astype(int) * alpha // 255).astype(np.uint8)
    return Picture.from_pixels(width, height, bgra.tobytes(), "test")


def ring(cx, cy, r, points=48):
    return [(cx + r * math.cos(2 * math.pi * i / points), cy + r * math.sin(2 * math.pi * i / points)) for i in range(points + 1)]


def clock(cx, cy, r):
    return [ring(cx, cy, r), [(cx, cy), (cx, cy - 0.7 * r)], [(cx, cy), (cx + 0.5 * r, cy)]]


def ladder(left, top, width, height, rungs=5):
    sides = [[(left, top), (left, top + height)], [(left + width, top), (left + width, top + height)]]
    return sides + [[(left, top + height * (i + 0.5) / rungs), (left + width, top + height * (i + 0.5) / rungs)] for i in range(rungs)]


def model_input(picture):
    from funground_ml._source import Frame

    return _doodle.ink_picture(*Frame(picture, mirrored=False).rgba())


# ---- the drawing the model reads
def test_a_blank_picture_has_no_drawing():
    assert model_input(drawn(80, 60, [])) is None


def test_the_drawing_is_fitted_so_its_longer_side_takes_24_of_28_pixels_in_the_middle():
    found = model_input(drawn(300, 200, clock(150, 100, 60)))
    assert found.shape == (28, 28) and found.dtype == np.float32 and found.max() == pytest.approx(1.0, abs=0.01)
    rows, columns = np.nonzero(found > 0.5)
    assert 22 <= columns.max() - columns.min() + 1 <= 26 and 22 <= rows.max() - rows.min() + 1 <= 26
    assert abs((columns.max() + columns.min()) / 2 - 13.5) <= 1 and abs((rows.max() + rows.min()) / 2 - 13.5) <= 1


def test_where_the_drawing_is_and_how_big_does_not_change_it_much():
    small = model_input(drawn(400, 400, clock(70, 80, 40), pen=3))
    big = model_input(drawn(400, 400, clock(210, 200, 150), pen=8))
    assert np.abs(small - big).mean() < 0.08


def test_light_lines_on_dark_read_as_dark_lines_on_light():
    dark_on_light = model_input(drawn(200, 200, clock(100, 100, 70)))
    light_on_dark = model_input(drawn(200, 200, clock(100, 100, 70), ink=(255, 255, 255), paper=(0, 0, 0)))
    assert np.abs(dark_on_light - light_on_dark).max() < 0.02           # the same, but for the bytes rounding the grey edges


def test_a_see_through_picture_drawn_in_black_has_no_drawing_and_one_in_white_has():
    assert model_input(drawn(200, 200, clock(100, 100, 70), paper=(0, 0, 0), alpha=0)) is None   # black lines on nothing
    white = drawn(200, 200, clock(100, 100, 70), ink=(255, 255, 255), paper=(0, 0, 0))
    assert model_input(white) is not None


# ---- choosing the answer
def test_choose_ranks_the_things_and_a_tie_keeps_the_models_order():
    scores = [0.0] * 15
    scores[3], scores[7], scores[9] = 0.5, 0.25, 0.25
    assert _doodle.choose(scores, 3) == [("clock", 0.5), ("ladder", 0.25), ("pizza", 0.25)]
    assert _doodle.choose(scores, 1) == [("clock", 0.5)]


def test_fifteen_zeros_mean_nothing_is_drawn_and_another_length_is_an_error():
    assert _doodle.choose([0.0] * 15, 3) is None
    with pytest.raises(ValueError, match="15 scores, not 14"):
        _doodle.choose([0.1] * 14, 1)


@pytest.mark.parametrize("k, error", [(0, ValueError), (16, ValueError), (2.0, TypeError), (True, TypeError), ("2", TypeError)])
def test_k_must_be_a_whole_number_from_1_to_15(k, error):
    with pytest.raises(error, match="k must be"):
        funground_ml.doodle(drawn(40, 40, []), k)


def test_a_source_that_is_not_a_picture_or_camera_is_refused():
    with pytest.raises(TypeError):
        funground_ml.doodle("a drawing")


# ---- in a web page: the page makes the scores
class Page:
    def __init__(self) -> None:
        self.asked: list[tuple[str, dict]] = []
        self.models = HostModels(lambda command, fields: self.asked.append((command, fields)))

    def requests(self):
        return [fields for command, fields in self.asked if command == "request"]


@pytest.fixture
def page(monkeypatch):
    stand_in = Page()
    monkeypatch.setattr(host_services, "models", stand_in.models)
    return stand_in


def scores(**named) -> bytes:
    values = [named.get(word.replace(" ", "_").replace("-", "_"), 0.0) for word in _doodle.WORDS]
    return struct.pack("<15f", *values)


def test_in_a_page_the_picture_goes_to_the_page_and_its_scores_come_back(page):
    picture = drawn(120, 90, clock(60, 45, 30))
    assert funground_ml.doodle(picture) is None
    [request] = page.requests()
    assert (request["task"], request["key"], request["width"], request["height"]) == ("doodle", id(picture), 120, 90)
    page.models.push_scores("doodle", id(picture), scores(clock=0.7, wheel=0.2, compass=0.1))
    found = funground_ml.doodle(picture, 3)
    assert (found.name, round(found.score, 3)) == ("clock", 0.7)
    assert [(g.name, round(g.score, 3)) for g in found.next] == [("wheel", 0.2), ("compass", 0.1)]
    assert funground_ml.doodle(picture).next == ()                       # the same frame, fewer guesses: no new request
    assert len(page.requests()) == 1


def test_in_a_page_fifteen_zeros_give_none_and_a_changed_picture_is_sent_again(page):
    picture = drawn(60, 60, [])
    funground_ml.doodle(picture)
    page.models.push_scores("doodle", id(picture), bytes(60))
    assert funground_ml.doodle(picture) is None
    picture._write_pixels(drawn(60, 60, clock(30, 30, 20))._snapshot().pixels)
    funground_ml.doodle(picture)
    assert len(page.requests()) == 2


def grey_levels(picture) -> list[int]:
    """The red of each pixel of a grey picture, row by row (BGRA, so byte 2 of 4)."""
    return list(picture._snapshot().pixels[2::4])


def test_in_a_page_the_drawing_the_page_read_comes_back_as_guess_drawing(page):
    picture = drawn(120, 90, clock(60, 45, 30))
    funground_ml.doodle(picture)
    ink = [0.0] * 784
    ink[0], ink[29], ink[783] = 1.0, 0.5, 0.25                   # row 0 column 0, row 1 column 1, the last pixel
    page.models.push_scores("doodle", id(picture), scores(clock=0.7, wheel=0.3), struct.pack("<784f", *ink))
    found = funground_ml.doodle(picture, 2)
    assert (found.drawing.width, found.drawing.height) == (28, 28)
    greys = grey_levels(found.drawing)
    assert (greys[0], greys[29], greys[783], greys[1]) == (0, 128, 191, 255)      # dark ink on white: 255 x (1 - ink)
    assert found.next[0].drawing is None
    assert funground_ml.doodle(picture).drawing is found.drawing          # the same frame: the same picture, not a new one


def test_in_a_page_with_no_drawing_sent_the_guess_has_none(page):
    picture = drawn(120, 90, clock(60, 45, 30))
    funground_ml.doodle(picture)
    page.models.push_scores("doodle", id(picture), scores(clock=1.0))
    assert funground_ml.doodle(picture).drawing is None


def test_a_drawing_from_the_page_must_be_28_by_28(page):
    picture = drawn(60, 60, clock(30, 30, 20))
    funground_ml.doodle(picture)
    with pytest.raises(ValueError, match="28 x 28"):
        page.models.push_scores("doodle", id(picture), scores(clock=1.0), bytes(4 * 783))


def test_drawing_pixels_is_dark_ink_on_white_and_opaque():
    assert _doodle.drawing_pixels([0.0, 1.0, 0.5, 2.0, -1.0]) == bytes([255, 255, 255, 255, 0, 0, 0, 255, 128, 128, 128, 255,
                                                                         0, 0, 0, 255, 255, 255, 255, 255])


def test_push_sound_scores_is_the_older_name_of_push_scores():
    assert HostModels.push_sound_scores is HostModels.push_scores and SoundResult is ScoresResult


# ---- the real model on a computer
@pytest.fixture(scope="module")
def doodle_model(monkeypatch_module):
    from funground_ml import _fetch

    path = MODELS_FOLDER / _fetch.MODELS["doodle"].local_name
    if not path.exists():
        pytest.skip(f"the doodle model is not in {MODELS_FOLDER} (it is downloaded once it is published)")
    monkeypatch_module.setenv(_fetch.ENVIRONMENT, str(MODELS_FOLDER))
    return path


@pytest.fixture(scope="module")
def monkeypatch_module():
    with pytest.MonkeyPatch.context() as patch:
        yield patch


@pytest.mark.model
def test_the_model_file_knows_the_15_things_in_the_order_of_words_and_the_fit(doodle_model):
    from funground_ml import _runtime

    facts = _runtime.session(str(doodle_model)).get_modelmeta().custom_metadata_map
    assert tuple(json.loads(facts["words"])) == _doodle.WORDS and float(facts["fit"]) == _doodle.FIT


@pytest.mark.model
@pytest.mark.parametrize("name, strokes", [("clock", clock(200, 160, 110)), ("ladder", ladder(150, 30, 90, 260))])
def test_a_drawn_thing_is_named_in_the_first_three(doodle_model, name, strokes):
    found = funground_ml.doodle(drawn(400, 320, strokes), 3)
    assert name in [found.name] + [g.name for g in found.next]
    assert sum([found.score] + [g.score for g in found.next]) <= 1.0 + 1e-6


@pytest.mark.model
def test_guess_drawing_is_exactly_what_the_model_read(doodle_model):
    picture = drawn(400, 320, clock(200, 160, 110))
    found = funground_ml.doodle(picture, 3)
    assert found.drawing._snapshot().pixels == _doodle.drawing_pixels(model_input(picture).ravel().tolist())
    assert all(g.drawing is None for g in found.next)


@pytest.mark.model
def test_a_camera_held_up_to_a_drawing_works_as_the_picture_does(doodle_model):
    picture = drawn(400, 320, clock(200, 160, 110))
    assert funground_ml.doodle(FakeCamera(picture, mirror=False)).name == funground_ml.doodle(picture).name
