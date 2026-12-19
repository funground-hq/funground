"""funground-solid's own boundary (D-224): manifold3d only in _engine.py, numpy only in _raster.py.

The core's side, that funground never imports manifold3d, numpy or funground_solid, is checked by the core's
tests/test_boundaries.py.
"""
from __future__ import annotations

import ast
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent.parent / "funground_solid"
ALLOWED = {"manifold3d": {"_engine.py"}, "numpy": {"_raster.py"}}


def _imports(path: Path) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module.split(".")[0])
    return names


def test_each_outside_library_is_imported_by_one_module():
    offenders = [(path.name, name) for path in PACKAGE.glob("*.py") for name in _imports(path)
                 if name in ALLOWED and path.name not in ALLOWED[name]]
    assert offenders == []


def test_no_index_is_fixed_at_64_bits():
    """In the browser Python is 32-bit, and numpy refuses a 64-bit array as an index there (solid.render() failed in
    Play, S-451). np.intp is the size the machine indexes with: 64 bits on the desktop, 32 in the browser."""
    from pathlib import Path
    import funground_solid
    for path in Path(funground_solid.__file__).parent.glob("*.py"):
        assert "int64" not in path.read_text(encoding="utf-8"), f"{path.name}: use np.intp"
