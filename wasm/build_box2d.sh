#!/usr/bin/env bash
# Builds box2d-python for Pyodide 314.0.7 (the Pyodide that funground's Play page runs), from the PyPI source release.
#
# The toolchain is funground-cairo-wasm's, unchanged: run its scripts/setup_toolchain.sh first, with the same
# EMSDK_DIR, VENV_DIR and PYODIDE_XBUILDENV_PATH as here. Box2D is plain C with no other libraries, so no patches.
#     EMSDK_DIR=... VENV_DIR=... PYODIDE_XBUILDENV_PATH=... WORK=... wasm/build_box2d.sh
# Leaves dist/box2d_python-3.2.0rc1-cp314-cp314-pyemscripten_2026_0_wasm32.whl (about 420 KB). Then:
#     node wasm/smoke.mjs PYODIDE_DIR dist/box2d_python-...wasm32.whl .
set -euo pipefail
cd "$(dirname "$0")/.."
source wasm/versions.env
: "${EMSDK_DIR:?the emsdk folder}" "${VENV_DIR:?the Python 3.14 venv with pyodide-build}" "${PYODIDE_XBUILDENV_PATH:?the xbuildenv}"
WORK=${WORK:-build}
mkdir -p "$WORK" dist
sdist="$WORK/box2d_python-$BOX2D_PYTHON_VERSION.tar.gz"
[ -s "$sdist" ] || python3 -m pip download --no-deps --no-binary :all: --pre \
    "box2d-python==$BOX2D_PYTHON_VERSION" -d "$WORK"
echo "$BOX2D_PYTHON_SHA256  $sdist" | sha256sum -c -
rm -rf "$WORK/box2d_python-$BOX2D_PYTHON_VERSION"
tar xzf "$sdist" -C "$WORK"
export PATH="$VENV_DIR/bin:$PATH" PYODIDE_XBUILDENV_PATH
source "$EMSDK_DIR/emsdk_env.sh" >/dev/null 2>&1
[ "$(pyodide config get pyodide_abi_version)" = "$PYODIDE_ABI" ] || { echo "the xbuildenv is not Pyodide $PYODIDE_VERSION"; exit 1; }
(cd "$WORK/box2d_python-$BOX2D_PYTHON_VERSION" && pyodide build --outdir "$OLDPWD/dist")
ls -l dist/*pyemscripten_${PYODIDE_ABI}_wasm32.whl
