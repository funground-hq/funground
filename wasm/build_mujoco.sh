#!/usr/bin/env bash
# Spike: builds the MuJoCo Python bindings (mujoco-core 4.1.0) as a Pyodide 314.0.7 wheel.
# See docs/developer/mujoco_pyodide_spike.md for the why of every step.
#
# Same toolchain as build_box2d.sh (funground-cairo-wasm's scripts/setup_toolchain.sh):
#     EMSDK_DIR=... VENV_DIR=... PYODIDE_XBUILDENV_PATH=... WORK=... wasm/build_mujoco.sh
# Needs github.com, gitlab.com (Eigen) and PyPI. Takes about 15-25 minutes on 4 cores.
# Leaves dist/mujoco_core-4.1.0-cp314-cp314-pyemscripten_2026_0_wasm32.whl.
#
# Shape of the build:
#   1. MuJoCo C (git tag 4.1.0) -> static libmujoco.a with emcmake, Pyodide's compile flags, patch 0001
#      (no JS bindings, no -pthread, no -fexceptions).
#   2. libmujoco.a + its static deps -> one Emscripten side module libmujoco.so.4.1.0 (--whole-archive so the
#      mesh decoder plugins that register themselves in static constructors are kept).
#   3. mujoco-core sdist + patch 0002 (no _simulate/GLFW, no -Werror) -> `pyodide build`; the ten extension
#      modules link against libmujoco.so.4.1.0, which setup.py copies into the wheel next to them.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cd "$here/.."
: "${EMSDK_DIR:?the emsdk folder}" "${VENV_DIR:?the Python 3.14 venv with pyodide-build}" "${PYODIDE_XBUILDENV_PATH:?the xbuildenv}"
MUJOCO_VERSION=4.1.0
WORK=$(mkdir -p "${WORK:-build/mujoco}" && cd "${WORK:-build/mujoco}" && pwd)
DIST=$(mkdir -p dist && cd dist && pwd)
JOBS=${JOBS:-$(nproc)}
export PATH="$VENV_DIR/bin:$PATH" PYODIDE_XBUILDENV_PATH
source "$EMSDK_DIR/emsdk_env.sh" >/dev/null 2>&1
[ "$(pyodide config get pyodide_abi_version)" = "2026_0" ] || { echo "the xbuildenv is not Pyodide 314.0.7"; exit 1; }

# Pyodide's side-module flags, but -O2 instead of -Oz: this is the physics inner loop.
FLAGS="-O2 -g0 -fPIC -fwasm-exceptions -sSUPPORT_LONGJMP=wasm"

# 1. MuJoCo C
src="$WORK/mujoco-src"
if [ ! -d "$src" ]; then
  git clone --depth 1 --branch "$MUJOCO_VERSION" https://github.com/google-deepmind/mujoco.git "$src"
  git -C "$src" apply "$here/patches/mujoco/0001-mujoco-c-pyodide-mode.patch"
fi
emcmake cmake -S "$src" -B "$WORK/build-c" -DCMAKE_BUILD_TYPE=Release -DMUJOCO_PYODIDE=ON \
  -DMUJOCO_ENABLE_AVX=OFF -DMUJOCO_ENABLE_AVX_INTRINSICS=OFF -DBUILD_SHARED_LIBS=OFF \
  -DCMAKE_POSITION_INDEPENDENT_CODE=ON -DCMAKE_INTERPROCEDURAL_OPTIMIZATION=OFF \
  -DCMAKE_C_FLAGS="$FLAGS" -DCMAKE_CXX_FLAGS="$FLAGS"
cmake --build "$WORK/build-c" --target mujoco -j"$JOBS"

# 2. libmujoco side module
inst="$WORK/install-c"; L="$WORK/build-c/lib"
rm -rf "$inst"; mkdir -p "$inst/lib" "$inst/include" "$inst/plugin"
cp -r "$src/include/mujoco" "$inst/include/"
emcc $FLAGS -sSIDE_MODULE=1 -o "$inst/lib/libmujoco.so.$MUJOCO_VERSION" \
  -Wl,--whole-archive "$L/libmujoco.a" -Wl,--no-whole-archive \
  "$L/libccd.a" "$L/libqhullstatic_r.a" "$L/libtinyxml2.a" "$L/libtinyobjloader.a" "$L/libminiz.a"

# 3. bindings
sdist="$WORK/mujoco_core-$MUJOCO_VERSION.tar.gz"
[ -s "$sdist" ] || python3 -m pip download --no-deps --no-binary :all: "mujoco-core==$MUJOCO_VERSION" -d "$WORK"
rm -rf "$WORK/mujoco_core-$MUJOCO_VERSION"
tar xzf "$sdist" -C "$WORK"
(cd "$WORK/mujoco_core-$MUJOCO_VERSION" && patch -p1 < "$here/patches/mujoco/0002-mujoco-core-bindings-pyodide.patch")
export MUJOCO_PYODIDE=1 MUJOCO_PATH="$inst" MUJOCO_PLUGIN_PATH="$inst/plugin"
export MUJOCO_CMAKE_ARGS="-DMUJOCO_LIBRARY=$inst/lib/libmujoco.so.$MUJOCO_VERSION -DMUJOCO_INCLUDE=$inst/include -DCMAKE_INTERPROCEDURAL_OPTIMIZATION=OFF"
(cd "$WORK/mujoco_core-$MUJOCO_VERSION" && pyodide build --outdir "$DIST")
ls -l "$DIST"/mujoco_core-*pyemscripten_2026_0_wasm32.whl
