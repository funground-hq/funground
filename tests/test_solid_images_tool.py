"""tools/make_solid_images.py runs every example in examples/make/solid/ and finishes (FS-S-019).

It used to wait forever on the learner ladder's sketches, which end with f.run(). Here its example step runs in a
fresh Python with a time limit, writing into a scratch folder, and each picture it keeps must be made.
"""
from __future__ import annotations

import os
import subprocess
import sys

import pytest

pytest.importorskip("funground_solid")    # a separate install (D-224)

from conftest import ROOT

SCRIPT = """
import runpy, sys
from pathlib import Path
tool = runpy.run_path(sys.argv[1], run_name="make_solid_images")
out = Path(sys.argv[2])
tool["run_examples"].__globals__["OUT"] = out
tool["run_examples"]()
print(sorted(p.name for p in out.glob("*.png")))
"""


def test_the_example_step_finishes_and_makes_each_picture_it_keeps(tmp_path):
    done = subprocess.run([sys.executable, "-c", SCRIPT, str(ROOT / "tools" / "make_solid_images.py"), str(tmp_path)],
                          capture_output=True, text=True, timeout=300, cwd=tmp_path,
                          env={**os.environ, "FUNGROUND_HEADLESS": "1"})
    assert done.returncode == 0, done.stderr[-2000:]
    made = sorted(p.name for p in tmp_path.glob("*.png"))
    assert made == sorted(["twisted_vase.png", "parametric_box.png", "noise_coaster.png", "massing_study.png",
                           "house_section.png"])
    for name in made:
        assert (tmp_path / name).read_bytes() == (ROOT / "docs" / "solid" / "images" / name).read_bytes(), name
