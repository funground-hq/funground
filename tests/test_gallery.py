"""Examples Gallery (S-068): every example runs, is pinned, and together they cover the API.

Goldens live in tests/golden/gallery/, IR snapshots in tests/snapshots/gallery/, both
named '<area>-<stem>'. Same policy as the Session-1 suite: exact goldens on the golden
platform only, snapshots everywhere; time-dependent examples are smoke-tested only.
Write new goldens/snapshots by running the suite once; never edit them by hand.
"""
from __future__ import annotations

import importlib.metadata
import importlib.util
import json
import os
import platform
import re
from pathlib import Path

import pygame
import pytest

import funground
from funground import api, ir

from conftest import GOLDEN, ROOT, assert_json_documents_close, golden_matches, run_sketch, surface_from_frame

TOOL = ROOT / "tools" / "make_gallery.py"
_spec = importlib.util.spec_from_file_location("make_gallery", TOOL)
gallery = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gallery)

EXAMPLES = gallery.examples()
DETERMINISTIC = [e for e in EXAMPLES if not gallery.is_time_dependent(e)]
GALLERY_GOLDEN = GOLDEN / "gallery"
GALLERY_SNAPSHOTS = ROOT / "tests" / "snapshots" / "gallery"
GOLDEN_PLATFORM = "Windows"

# Public names not yet shown by any example. This list may only shrink: the test below
# fails if a listed name is now covered, and S-072 (release 0.1) requires it empty.
# S-132: the six studios (examples/gallery/studios/) show Ground, Area and Grid, Mark and Play.
# CONSTANTS (D-103, S-174) is shown by the project Moving the paper (paper-07, 27 Oct: was listed here).
NOT_YET_IN_GALLERY: set[str] = set()


def _installed(distribution: str) -> bool:
    try:
        importlib.metadata.distribution(distribution)
    except importlib.metadata.PackageNotFoundError:
        return False
    return True


# The models area (S-232) needs funground-ml, a separate install the core environment may not have. The examples are still
# listed (the index, the images and the coverage counts stay right) but they are only run when funground-ml is installed.
# Their model files come from ml/tests/.models (git-ignored), so a test never writes a models/ folder into the repository.
MODELS_AREA = "models"
# How far a models example's points may move between processors, in px. onnxruntime's last digits differ: CI's
# Windows runner moved a point by 0.00004 px from this machine, macOS on Apple silicon by 0.012 px (15, which scales
# its bones to your arms). A real change moves the figure by whole pixels.
MODEL_POINT_TOLERANCE = 0.1
MODELS_FOLDER = ROOT / "ml" / "tests" / ".models"
# Installed, not merely importable: tools/make_api_reference.py puts ml/ on sys.path to read the docstrings, and a test
# that imports it in the same process would make funground_ml importable without its numpy, Pillow and onnxruntime.
HAS_ML = _installed("funground-ml")


def _needs_models(path: Path, monkeypatch) -> None:
    """Skip a models example when funground-ml is not installed; otherwise point it at the shared model folder."""
    if path.parent.name != MODELS_AREA:
        return
    if not HAS_ML:
        pytest.skip("the models examples need funground-ml (python -m pip install -e ml); it is not installed here")
    monkeypatch.setenv("FUNGROUND_ML_MODELS", os.environ.get("FUNGROUND_ML_MODELS") or str(MODELS_FOLDER))


def _run(path: Path, frames: int = 30):
    """run_sketch, except that a models example whose model files cannot be downloaded (offline) is skipped, as in ml/tests.
    So is a word game (S-427) whose word files are not in projects/data/ (git-ignored) and cannot be downloaded."""
    try:
        return run_sketch(path, frames=frames)
    except ConnectionError as error:
        if "from meaning import" in path.read_text(encoding="utf-8"):
            pytest.skip(f"the word files are not in examples/gallery/projects/data/ and cannot be downloaded: {error}")
        if path.parent.name != MODELS_AREA:
            raise
        pytest.skip(f"the model files are not in ml/tests/.models/ and cannot be downloaded: {error}")


@pytest.fixture(autouse=True)
def _scratch_cwd(tmp_path, monkeypatch):
    """Examples that f.save() write into a throwaway directory, never the repo. They also run with no
    sound device and a silent microphone: a test must not open the real microphone (two examples that
    do, in one process, made the suite hang at the second one)."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("FUNGROUND_HEADLESS", "1")


def test_gallery_exists_and_every_example_has_a_docstring():
    assert len(EXAMPLES) >= 15
    for path in EXAMPLES:
        title, description = gallery.title_and_description(path)
        assert title != path.stem and description, f"{path.name} needs a docstring: title line + description"


@pytest.mark.parametrize("path", EXAMPLES, ids=gallery.example_id)
def test_example_runs_headless(path: Path, monkeypatch):
    _needs_models(path, monkeypatch)
    (w, h), data = _run(path)
    assert len(data) == w * h * 3


@pytest.mark.parametrize("path", DETERMINISTIC, ids=gallery.example_id)
def test_example_matches_golden(path: Path, monkeypatch):
    _needs_models(path, monkeypatch)
    frame = _run(path)
    golden = GALLERY_GOLDEN / f"{gallery.example_id(path)}.png"
    if not golden.exists():
        GALLERY_GOLDEN.mkdir(parents=True, exist_ok=True)
        pygame.image.save(surface_from_frame(frame), str(golden))
        pytest.skip(f"golden written: {golden.name}")
    if platform.system() != GOLDEN_PLATFORM:
        pytest.skip(f"goldens were produced on {GOLDEN_PLATFORM}")
    # A models example draws where the model found the body, and its points move a little between processors
    # (MODEL_POINT_TOLERANCE): an edge can move by 1 or 2 of 255 (measured on CI: 231 pixels of 432,000, in
    # 15 and 16). Its picture matches within the golden tolerance; every other example matches byte for byte.
    same = golden_matches(pygame.image.tobytes(pygame.image.load(str(golden)), "RGB"), frame[1],
                          tolerant=path.parent.name == MODELS_AREA)
    if not same:
        actual = GOLDEN / "_actual"
        actual.mkdir(exist_ok=True)
        pygame.image.save(surface_from_frame(frame), str(actual / golden.name))
    assert same, f"{path.name} differs from its golden; actual saved to tests/golden/_actual/"


@pytest.mark.parametrize("path", DETERMINISTIC, ids=gallery.example_id)
def test_example_ops_match_snapshot(path: Path, monkeypatch):
    _needs_models(path, monkeypatch)
    _run(path)
    actual = json.dumps(ir.Frame(list(api.active_sketch().last_ops)).to_jsonable(), indent=1, sort_keys=True) + "\n"
    snap = GALLERY_SNAPSHOTS / f"{gallery.example_id(path)}.json"
    if not snap.exists():
        GALLERY_SNAPSHOTS.mkdir(parents=True, exist_ok=True)
        snap.write_text(actual, encoding="utf-8", newline="\n")
        pytest.skip(f"snapshot written: {snap.name}")
    expected = snap.read_text(encoding="utf-8")
    if actual != expected:
        out = ROOT / "tests" / "snapshots" / "_actual"
        out.mkdir(parents=True, exist_ok=True)
        (out / snap.name).write_text(actual, encoding="utf-8")
    # A models example draws where the model found the body, so its points match to MODEL_POINT_TOLERANCE.
    tolerance = {"abs_tol": MODEL_POINT_TOLERANCE} if path.parent.name == MODELS_AREA else {}
    try:
        assert_json_documents_close(json.loads(actual), json.loads(expected), **tolerance)
    except AssertionError as exc:
        raise AssertionError(
            f"{path.name}: op list differs from its snapshot; actual saved to tests/snapshots/_actual/: {exc}"
        ) from exc


def _names_used() -> set[str]:
    used = set()
    for path in EXAMPLES:
        source = path.read_text(encoding="utf-8")
        used |= set(re.findall(r"\bf\.([A-Za-z_]+)\b", source))
        if "from funground import *" in source:          # the global style (D-088): names without f.
            code = source.split('"""', 2)[-1]              # not the docstring's mentions
            used |= set(re.findall(r"\b([a-z_]+)\b", code)) & set(funground.__all__)
    return used


def test_every_public_name_is_shown_by_an_example():
    """D-015, D-019: release 0.1 ships a gallery that highlights every feature."""
    public = set(funground._PUBLIC_NAMES)
    uncovered = public - _names_used()
    unexpected = uncovered - NOT_YET_IN_GALLERY
    assert not unexpected, f"public names with no gallery example: {sorted(unexpected)}"
    stale = NOT_YET_IN_GALLERY & (_names_used() | (NOT_YET_IN_GALLERY - public))
    assert not stale, f"now covered or no longer public - remove from NOT_YET_IN_GALLERY: {sorted(stale)}"


def test_index_is_up_to_date():
    index = gallery.INDEX
    assert index.exists(), "run: python tools/make_gallery.py"
    assert index.read_text(encoding="utf-8") == gallery.build_index(), "run: python tools/make_gallery.py --index"


def test_every_example_has_a_gallery_image():
    missing = [gallery.example_id(p) for p in EXAMPLES if not (gallery.IMAGES / f"{gallery.example_id(p)}.png").exists()]
    assert not missing, f"run: python tools/make_gallery.py  (missing images: {missing})"
