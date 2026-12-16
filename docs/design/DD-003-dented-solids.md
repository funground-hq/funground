# DD-003: Dented solids collide as they look

| | |
|---|---|
| Stories | FP-40 |
| Status | Accepted |
| ADRs | [ADR-0025](../adr/0025-dented-solids-collide-as-boxes-from-voxels.md) (how solids are split) |

## Problem

MuJoCo collides a mesh as its **convex hull**: the shape a sheet of cling film would make if wrapped round it.
A cup collides as if it were full, so a ball dropped into it rests on the rim. That is wrong for printed parts
(cups, hooks, brackets, gears), which are the reason Manifold is in the project.

```
   what it looks like         what MuJoCo collides (hull)      what we want (convex pieces)
      │       │                    ┌───────┐                     ┌┐     ┌┐
      │   ●   │                    │   ●   │ ← ball on the lid   ││  ●  ││
      │       │                    │       │                     ││     ││
      └───────┘                    └───────┘                     └┴─────┴┘
```

**Convex** means "no dents": a straight line between any two points of the shape stays inside it. Collision
engines are fast with convex shapes, so a dented shape is split into convex **pieces** that together fill it.

## Goals and non-goals

- **Goals:**
  - `world.mesh(..., collide="pieces")` makes a dented solid collide as it looks
  - the same result on the desktop and in the browser
  - built in, with numpy only
  - fast enough to run when the world is built
  - the default (`collide="hull"`) is unchanged
- **Non-goals:**
  - perfect smoothness on curved inner surfaces; a finer `detail` or the user's own pieces cover that
  - solids that move their shape while running

## Options

Measured on a cup (192 vertices, 380 triangles) on this machine:

| Option | For | Against |
|---|---|---|
| **CoACD** (a research library for "approximate convex decomposition"; pip `coacd`) | the best-fitting pieces | 3.5–4.6 s for one cup; no Pyodide build, so the same sketch would collide differently in the browser; results change with its random seed |
| V-HACD | well known | not on PyPI as a maintained package; native code; also slow |
| Split with Manifold (`split_by_plane`) | exact cuts | Manifold would become required for 3D; choosing the cut planes well is the hard part of the whole problem |
| **Voxels merged into boxes**, built in | numpy only, so it runs in Pyodide; milliseconds; the same everywhere; boxes are MuJoCo's cheapest collisions | steps on sloped and curved surfaces, one voxel high; walls thinner than a voxel are lost (raise `detail`) |

A **voxel** is a small cube of a 3D grid, the 3D cousin of a pixel.

**Chosen:** voxels merged into boxes, built in. CoACD, or any other tool, is still usable: `collide=` also
takes a list of pieces made by hand, by Manifold or by `three.convex_pieces(mesh, method="coacd")`. ADR-0025
records why the better tool is not used automatically when installed.

## Design

```
 Mesh ──▶ voxel grid (detail cells on the longest side) ──▶ which cells are inside? ──▶ merge into boxes
          ┌┬┬┬┬┬┬┐                                         ██░░░░░██                     ┌┐┌───┐┌┐
          ├┼┼┼┼┼┼┤          a ray up each column of cells,  ██░░░░░██                     ││└───┘││
          └┴┴┴┴┴┴┘          counting the surfaces it        █████████                     └┴─────┴┘
                            crosses: odd = inside
```

1. **Grid.** The cell is the longest side of the mesh's bounding box divided by `detail` (default 24).
2. **Inside test.** For each column of cells, a ray goes up along z through the column's centre (nudged by a
   tiny fixed amount, so that it never runs exactly along an edge). The heights where it crosses triangles are
   sorted. A cell is inside when an odd number of crossings lie below its centre. This needs a closed
   (watertight) mesh, which Manifold always gives.
3. **Merge.** Greedy, in a fixed order: take the first inside cell not yet used; grow it along x while the
   cells are inside and unused, then along y while whole rows are, then along z while whole layers are. Each
   result is a box.
4. **Limit.** At most `most` pieces (default 64). With more, `detail` is lowered by a quarter and the steps
   run again.
5. **Cache.** The pieces of a mesh are kept by (mesh key, detail, most), so rebuilding the world does not split
   it again.

**In the world.** A body made with `collide="pieces"` gets:
- one geom for the solid as it looks: drawn, but it does not collide (`contype = conaffinity = 0`) and has no
  mass
- one hidden box geom per piece: they collide and carry the mass

`Part` gains two flags, `collide` and `visible`. `frame()` skips hidden parts, so the wire format and every
renderer are unchanged. `touching()` and mouse picking work as before: every geom maps back to its body.

```
 world.mesh(position, cup, collide="pieces", detail=24)
   body ─┬─ Part("mesh", cup, collide=False)            drawn, no mass
         ├─ Part("box", piece 1, visible=False)         collides, has mass
         └─ …
 world.mesh(position, cup, collide=[piece_a, piece_b])  the user's own convex pieces (each used as its hull)
 three.convex_pieces(cup, method="voxels" | "coacd")    the pieces, to look at or to save
```

## Testing

| Criterion | Check |
|---|---|
| a ball dropped into a cup stays inside it | `test_ball_stays_in_a_cup`: with `"pieces"` it ends below the rim, inside the walls; with `"hull"` it rests on top |
| the default is unchanged | the existing mesh tests, unchanged |
| no extra packages | the decomposition imports only numpy; `test_pieces_cover_the_solid`: the boxes' volume is within 15 % of the solid's, and every box centre is inside it |
| the same everywhere | `test_pieces_are_deterministic`, and a run in Pyodide |
| fast | the decomposition time for the cup is measured and recorded |
| guide and example | chapter 5 and example 11 use a cup |

## Risks and open questions

- **Stairs on slopes.** A ball rolling in a bowl will feel steps one voxel high. Choose `detail` for the job,
  or give pieces from CoACD.
- **Thin walls.** A wall thinner than a cell can fall between cell centres and vanish. The guide says to raise
  `detail`. A later change could mark a cell inside when any part of it is inside, not only its centre.
- **Mass.** It comes from the boxes, so it is off by the same few percent as their volume.

## Changes while building

| Story | Change | Why |
|---|---|---|

## In short

Dented solids are split into boxes: voxelise the solid, keep the cells that are inside, merge them greedily into
at most 64 boxes, and collide with those while drawing the real shape. It is numpy only, takes milliseconds
and gives the same result on the desktop and in the browser. CoACD and hand-made pieces are an explicit choice.
