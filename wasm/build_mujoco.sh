#!/usr/bin/env bash
# Builds the MuJoCo Python bindings (mujoco-core 4.1.0) as a Pyodide 314.0.7 wheel.
# See docs/developer/mujoco_pyodide_spike.md for the why of every step.
#
# Same toolchain as build_box2d.sh (funground-cairo-wasm's scripts/setup_toolchain.sh):
#     EMSDK_DIR=... VENV_DIR=... PYODIDE_XBUILDENV_PATH=... [WORK=...] [DIST=...] wasm/build_mujoco.sh
# Needs github.com, gitlab.com (Eigen) and PyPI. About 10 minutes on 4 cores.
# Leaves $DIST/mujoco_core-4.1.0-cp314-cp314-pyemscripten_2026_0_wasm32.whl (about 3.7 MB). Then:
#     node wasm/mujoco_smoke.mjs PYODIDE_DIR $DIST/mujoco_core-...wasm32.whl wasm/mujoco_bench.py
#
# Shape of the build:
#   1. MuJoCo C (git tag 4.1.0) -> static libmujoco.a with emcmake, Pyodide's compile flags, patch 0001
#      (no JS bindings, no -pthread, no -fexceptions; a 32-bit-size_t fix in mju_writeNumBytes).
#   2. libmujoco.a + its static deps -> one Emscripten side module libmujoco.so.4.1.0 (--whole-archive so the
#      mesh decoder plugins that register themselves in static constructors are kept).
#   3. mujoco-core sdist + patch 0002 (no _simulate/GLFW, no _render/OpenGL, no -Werror, two wasm32 narrowing
#      casts, -rpath $ORIGIN) -> `pyodide build`; the nine extension modules link against libmujoco.so.4.1.0,
#      which setup.py copies into the wheel next to them; the loader finds it through the rpath.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cd "$here/.."
: "${EMSDK_DIR:?the emsdk folder}" "${VENV_DIR:?the Python 3.14 venv with pyodide-build}" "${PYODIDE_XBUILDENV_PATH:?the xbuildenv}"
source "$here/versions.env"
MUJOCO_VERSION=$MUJOCO_CORE_VERSION
WORK=$(mkdir -p "${WORK:-build/mujoco}" && cd "${WORK:-build/mujoco}" && pwd)
DIST=$(mkdir -p "${DIST:-dist}" && cd "${DIST:-dist}" && pwd)
JOBS=${JOBS:-$(nproc)}
# The bindings' source release, fetched with the system Python (the pyodide-build venv has no pip).
sdist="$WORK/mujoco_core-$MUJOCO_VERSION.tar.gz"
[ -s "$sdist" ] || python3 -m pip download --no-deps --no-binary :all: "mujoco-core==$MUJOCO_VERSION" -d "$WORK"
echo "$MUJOCO_CORE_SHA256  $sdist" | sha256sum -c - || { echo "the mujoco-core source archive does not match versions.env"; exit 1; }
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
rm -rf "$WORK/mujoco_core-$MUJOCO_VERSION"
tar xzf "$sdist" -C "$WORK"
(cd "$WORK/mujoco_core-$MUJOCO_VERSION" && patch -p1 < "$here/patches/mujoco/0002-mujoco-core-bindings-pyodide.patch")
# setup.py hands CMake the *build* Python's headers and pybind11 asks the build Python for the extension
# suffix; both are x86_64 here. Override them with the target's (MUJOCO_CMAKE_ARGS come last on the line).
pyinc=$(pyodide config get cflags | tr ' ' '\n' | sed -n 's/^-I//p' | head -1)
suffix=.cpython-314-wasm32-emscripten.so
export MUJOCO_PYODIDE=1 MUJOCO_PATH="$inst" MUJOCO_PLUGIN_PATH="$inst/plugin" SETUPTOOLS_EXT_SUFFIX=$suffix
export MUJOCO_CMAKE_ARGS="-DMUJOCO_LIBRARY=$inst/lib/libmujoco.so.$MUJOCO_VERSION -DMUJOCO_INCLUDE=$inst/include \
  -DCMAKE_INTERPROCEDURAL_OPTIMIZATION=OFF -DPython3_INCLUDE_DIR=$pyinc -DPYBIND11_USE_CROSSCOMPILING=ON \
  -DPYTHON_MODULE_EXTENSION=$suffix"
(cd "$WORK/mujoco_core-$MUJOCO_VERSION" && pyodide build --outdir "$DIST")
ls -l "$DIST"/mujoco_core-*pyemscripten_2026_0_wasm32.whl
# 4. optionally, a slim copy for the browser: no docs, headers, test data or tests (3.67 MB -> 2.58 MB)
if [ "${SLIM:-0}" = 1 ]; then
  python3 "$here/slim_wheel.py" "$DIST"/mujoco_core-"$MUJOCO_VERSION"-*pyemscripten_2026_0_wasm32.whl "$DIST/slim"
fi
