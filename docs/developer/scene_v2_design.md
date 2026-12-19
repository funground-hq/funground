# Scene v2 in core: how ADR-P1 becomes code

**Design note, 17 Dec 2026, sprint 38.** Backlog PLT-7 (its S- number is to be issued by the organisation
session). For Architecture to see before any code (Definition of Ready: the scene model). ADR-P1 decides *what*
the scene is; this note says *where and how* core builds it, and splits the work into stories of a day or less.
The code itself is sprint 39 work.

```
 producers (one writer per transform)          funground/core_contracts/scene.py             receivers
 ──────────────────────────────────            ─────────────────────────────────             ─────────
 physics  ─ add/set/move (owner="physics") ─►  Scene                                    ─►   Play's 3D view (PLT-14/15)
 circuits ─ add/set/glow (owner="circuits")─►    ids: uint32, 0 = root, never reused          a .fgscene recording
 solids   ─ define mesh, add node ────────────►  nodes: parent, owner, static fields          a desktop viewer
 a sketch ─ (later, owner="sketch") ──────────►  meshes: key → arrays, count of users
                                                 changed since last frame ──► frame(step, time, alpha)
```

## 1. Where

`funground/core_contracts/scene.py`, beside `clock.py` and `honest.py` (C1: one internal package, not on `f`,
imports nothing outside the standard library). Arrays are anything with the buffer protocol (`array.array`,
`memoryview`, a numpy array); core never imports numpy.

**Units and axes (ADR-P1 § 5, unchanged).** Lengths are **metres**, in a right-handed frame with **x right, y away,
z up**. Quaternions are **xyzw**. Each producer converts at its own edge:

- **Solids** works in millimetres and divides by 1000. Its `mesh_resource` already does this, at one point
  (`METRES_PER_MM`).
- **Physics** gives MuJoCo's poses, which are already z up. MuJoCo's quaternions are wxyz, so physics' producer
  reorders them to xyzw.
- **Circuits** places parts in metres.

The scene never converts. The renderer turns z up into three.js's y up once, at the page: a −90° turn about x, the
same turn solids' `.glb` writer makes. D-222's "y up" (Q8) is about points a learner types in the solid library,
not about the scene. A test checks that a 1000 mm solids box arrives as 1 m tall along z.

## 2. The shape of the module

| Part | What it does | ADR-P1 |
|---|---|---|
| `Scene()` | one scene; holds nodes, meshes and what changed since the last frame | § 1 |
| `scene.new_id()` | the next uint32 id; never reused in the session; 0 is the root | § 1, ids |
| `scene.define(vertices, triangles) -> key` | stores a mesh under its key: a **16-character hex string**, the first 16 hex digits of the sha1 of the float32 vertex bytes followed by the int32 triangle-index bytes, little-endian. Defining the same mesh again is free | § 1, key |
| `scene.add(id, parent, kind, owner, **static, transform=…)` | a node; the parent must exist; `kind` is mesh, camera, light or group; `owner` is one of the closed tuple `OWNERS = ("physics", "circuits", "solids", "sketch")`, checked like `LABELS` in `honest.py` | § 2 |
| `scene.set(id, **static)` | changes static fields (colour, visible, name …); not the parent (no reparenting in v1) | § 2, § 6 |
| `scene.move(owner, ids, values)` | transforms: 7 floats a node (xyz, quaternion xyzw), local to the parent; a node whose owner differs is refused and counted | § 2 |
| `scene.glow(owner, ids, values)` | emissive, 0..1; refused for a non-owner like `move`; never blended | § 2 |
| `scene.label(anchor, text, values, size_px)` | a label for this frame; `values` are ADR-P3 `Value`s, so the label is traceable | § 3 |
| `scene.remove(id)` | the node and all its descendants; a mesh no node names any more is released | § 1, release |
| `scene.frame(step, time)` | the messages since the last frame: control plane (define, add, set, remove, release, labels) and data plane (changed transforms, changed emissive) | § 2, § 5 |
| `encoded_size(messages)` | the bytes a frame takes in each encoding, a helper for tests and for PLT-20's measuring | § 5 |
| `scene.snapshot()` | everything a late receiver needs, as one message list | § 5 |
| `world_pose(id)` | the node's pose in the world: parent's pose times its local | tests |
| `encode_live(messages)` / `encode_file(messages)` | JSON headers with typed arrays to transfer / the same with arrays as base64; `v: 2` on each | § 5 |
| `decode(...)` | the reverse; unknown fields ignored, an unknown `v` refused | § 5 |

**Blending is not in the scene.** The scene keeps the newest published state. The presentation side keeps the last
two and blends transforms only, with the clock's `alpha` (ADR-P2 § 4).

**The honest model:** a node's `ext.<owner>.fidelity` is one of ADR-P3's labels, checked against `LABELS`. Its
sentences stay with the owner (`assumptions()`), never copied into the scene.

## 3. Stories, each a day or less (sprint 39)

| # | Story | Points | Needs | Tests (ADR-P1's list) |
|---|---|---|---|---|
| 1 | ids, nodes with one parent, remove with cascade, `world_pose` | 3 | PLT-6 (accepted), #40 | a child's world pose follows its parent; remove cascades; ids never reused |
| 2 | meshes by key, counted, released at zero | 2 | 1 | known answer: one shared mesh (float32 vertices, int32 triangle indices) gives the same 16-hex key in core, physics and solids; release after the last node goes; a 1000 mm solids box arrives 1 m tall along z |
| 3 | owners, `move`, `glow`, labels, `frame` with only what changed | 3 | 1, 2, PLT-9 | an owner outside `OWNERS` is refused; a non-owner's transform is refused and counted, and the first refusal per (owner, reason) is one diagnostic `Explanation`; labels and emissive are the same at any alpha; only changed nodes are sent |
| 4 | the two encodings, `snapshot`, `v: 2`, `encoded_size` | 3 | 3 | live and file round-trip to the same messages; unknown `v` refused; unknown fields ignored; `encoded_size` matches the bytes actually encoded |

Then physics' v2 producer (PHY-8) and Play's worker message (PLT-14) can start, in their own sessions.

## 4. Architecture's answers (coordination, 17 Dec)

All three proposals are accepted: the owner is named on every call, checked against `OWNERS`; refusals are counted
and the first refusal per (owner, reason) becomes a diagnostic; there is no frame-size limit in v1, and
`encoded_size` lets PLT-20 measure it. Coordination also asked for units and axes, and for the quaternion order, to
be stated (§ 1), and for the key to be worded so that it cannot be misread (§ 2, story 2).

The questions as they were put:

1. **`scene.move(owner, …)` names its owner on every call.** The alternative is a handle per producer
   (`scene.producer("physics").move(...)`). Explicit is simpler to test and reads plainly; a handle saves typing.
   Proposed: explicit now; a handle can wrap it later without a format change.
2. **Counting refusals:** the counts live on the scene (`scene.refused`, by reason). The page can show them in
   developer mode. Is that enough, or should a refusal also be an ADR-P3 `Explanation(kind="diagnostic")`?
   Proposed: both. The count is for tools, and the first refusal per owner and reason becomes one diagnostic.
3. **Frame size:** no limit in v1. PLT-20 (long work off the page) measures it before any limit is set.
