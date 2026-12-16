// Time the quick preview's numeric work in Pyodide under Node (FS-S-002): the mesh (simplify, refine) once, then
// _raster.preview and the Python side of draw() for ten views. The 2D drawing itself (paths to pixels) is not in it.
// Usage: node solid/tools/time_preview_pyodide.mjs PYODIDE_DIR MANIFOLD3D_WHEEL solid/funground_solid/_raster.py
import { readFileSync } from "node:fs";
import { basename, join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
const [dist, wheel, raster] = process.argv.slice(2);
const { loadPyodide } = await import(pathToFileURL(join(resolve(dist), "pyodide.mjs")).href);
const py = await loadPyodide({ indexURL: dist });
await py.loadPackage(["numpy", "micropip"]);
py.FS.writeFile("/tmp/" + basename(wheel), readFileSync(wheel));
await py.runPythonAsync(`import micropip; await micropip.install("emfs:/tmp/${basename(wheel)}")`);
py.FS.writeFile("/home/pyodide/_raster.py", readFileSync(raster));
console.log(py.runPython(`
import sys, time, math, statistics
sys.path.insert(0, "/home/pyodide")
import manifold3d as mf, numpy as np, _raster
M = mf.Manifold
def cs(p): return mf.CrossSection([p])
models = {
 "vase": cs([(0,0),(20,0),(28,40),(22,60),(0,60)]).revolve(64, 360) - cs([(0,2),(18,2),(26,40),(20,61),(0,61)]).revolve(64,360),
 "coaster": M.cylinder(4, 50, 50, 64, False) - M.cylinder(2, 46, 46, 64, False).translate((0,0,2.5)),
 "twisted": cs([(-15,-15),(15,-15),(15,15),(-15,15)]).extrude(60, 30, 90, (0.6,0.6)),
}
out = []
for name, man in models.items():
    lo = np.array(man.bounding_box()[:3]); hi = np.array(man.bounding_box()[3:])
    radius = float(np.linalg.norm(hi-lo))/2; centre = (lo+hi)/2
    scale = 400/(2*radius); tol = 2.0**math.floor(math.log2(0.5/scale))
    t = time.perf_counter()
    m = man.simplify(tol).refine_to_length(radius/10).to_mesh()
    V = m.vert_properties[:, :3].astype("float64"); F = m.tri_verts.astype("int64")
    t_mesh = (time.perf_counter()-t)*1000
    runs_t = []
    for turn in range(-30, 30, 6):
        t = time.perf_counter()
        runs = _raster.preview(V, F, centre, scale, 200, 200, turn, 30)
        # the Python side of draw(): one path per run, a tuple per point
        n = sum(len([tuple(p) for tri in tris for p in tri]) for _, _, tris in runs)
        runs_t.append((time.perf_counter()-t)*1000)
    out.append(f"{name}: {len(F)} triangles; first mesh {t_mesh:.0f} ms; each frame median {statistics.median(runs_t):.0f} ms (max {max(runs_t):.0f})")
"\\n".join(out)
`));
