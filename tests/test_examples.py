"""Every example compiles, and the quick 2D and 3D ones run for a few frames without a window."""
import os
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXAMPLES = sorted((ROOT / "examples").glob("*.py"))
QUICK = [e for e in EXAMPLES if int(e.name[:2]) <= 12]      # 13 onwards train agents first: slow for a test


@pytest.mark.parametrize("example", EXAMPLES, ids=lambda p: p.name)
def test_every_example_compiles(example):
    compile(example.read_text(encoding="utf-8"), str(example), "exec")


@pytest.mark.parametrize("example", QUICK, ids=lambda p: p.name)
def test_quick_examples_run_headless(example, tmp_path):
    if "3d" in example.name or "printed" in example.name or "robot" in example.name:
        pytest.importorskip("mujoco")
    if "printed" in example.name:
        pytest.importorskip("manifold3d")
    out = tmp_path / "frame.png"
    env = dict(os.environ, FUNGROUND_HEADLESS="1")
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "record_example.py"), str(example), str(out), "0.3"],
                            capture_output=True, text=True, env=env, timeout=120)
    assert result.returncode == 0, result.stderr[-2000:]
    assert out.exists()
