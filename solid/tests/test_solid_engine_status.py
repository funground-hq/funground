"""When manifold3d gives no answer, solids says so with manifold3d's own status (FS-S-006; ADR-P3, "engine failure").

The statuses below are the ones a learner's solid can reach through the public functions, found by trying
(16 Dec 2026, manifold3d 4.0.0): an infinite size, a point moved by infinity or by nan, and a twist too large to
build. An empty solid is not an engine failure: the engine answered, and the answer is "nothing".
"""
from __future__ import annotations

import pytest

from funground import solid
from funground.capabilities import FungroundError
from funground_solid._engine import EngineFailure

INF, NAN = float("inf"), float("nan")

REACHABLE = [
    ("an infinite width", lambda: solid.box(INF, 10, 10), "InvalidConstruction"),
    ("moved by infinity", lambda: solid.box(10, 10, 10).translate(INF, 0, 0), "NonFiniteVertex"),
    ("moved by nan", lambda: solid.box(10, 10, 10).translate(0, NAN, 0), "NonFiniteVertex"),
    ("turned by nan", lambda: solid.box(10, 10, 10).rotate(NAN, 0, 0), "NonFiniteVertex"),
    ("scaled by infinity", lambda: solid.box(10, 10, 10).scale(INF), "NonFiniteVertex"),
    ("a twist of a billion degrees", lambda: solid.extrude([(0, 0), (10, 0), (10, 10)], 5, twist=1e9), "ResultTooLarge"),
]


@pytest.mark.parametrize("what, make, status", REACHABLE, ids=[r[0] for r in REACHABLE])
def test_save_names_the_engine_status(tmp_path, what, make, status):
    with pytest.raises(EngineFailure) as caught:
        make().save(tmp_path / "x.3mf")
    error = caught.value
    assert error.status == status and error.kind == "engine failure" and error.engine == "manifold3d"
    assert f"it reported {status}" in str(error)
    assert not (tmp_path / "x.3mf").exists()


@pytest.mark.parametrize("what, make, status", REACHABLE, ids=[r[0] for r in REACHABLE])
def test_is_printable_does_not_guess_false(what, make, status):
    with pytest.raises(EngineFailure, match=status):
        make().is_printable()


def test_the_message_guesses_no_cause():
    with pytest.raises(EngineFailure) as caught:
        solid.box(10, 10, 10).translate(INF, 0, 0).is_printable()
    text = str(caught.value)
    assert text == ("manifold3d could not make this solid: it reported NonFiniteVertex (Non-finite vertex). "
                    "Nothing was made, so there is nothing to draw, measure or save.")
    assert "because" not in text and "probably" not in text


def test_every_way_in_meets_the_same_failure(tmp_path):
    import funground as f
    bad = solid.box(10, 10, 10).translate(INF, 0, 0)
    f.size(100, 100)
    for call in (lambda: bad.size, lambda: bad.volume, lambda: solid.mesh_resource(bad),
                 lambda: solid.draw(bad, 50, 50), lambda: solid.render(bad, 32), lambda: bad.save(tmp_path / "x.glb")):
        with pytest.raises(EngineFailure, match="NonFiniteVertex"):
            call()


def test_it_is_a_funground_error_so_the_learner_sees_one_sentence():
    assert issubclass(EngineFailure, FungroundError)


def test_an_empty_solid_is_said_to_be_empty_not_an_engine_failure(tmp_path):
    empty = solid.box(10, 10, 10) - solid.box(50, 50, 50).translate(-20, -20, -20)
    assert empty.is_printable() is False
    with pytest.raises(ValueError, match="this solid is empty"):
        empty.save(tmp_path / "x.3mf")


def test_a_good_solid_is_unchanged():
    assert solid.cylinder(10, 10).is_printable()
