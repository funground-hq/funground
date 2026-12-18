# 3 weeks (outline): a desk display in a case that fits it

> **A design note, not a page yet (FS-S-024).** No code goes with it. It proposes the 3-week rung after the
> [30-minute](30_minutes.md), [3-hour](3_hours.md) and [3-day](3_days.md) pages, and lists what would have to exist
> first. The `solid` names follow D-222 (17 Dec 2026); any new name proposed here would need
> the maintainer's approval in the same way. Every size marked *typical* or *datasheet* is not yet checked against a part in hand.

## The project

An Arduino Uno shows a reading on a 16×2 character display (an LCD on the I2C bus, which needs only four wires).
The learner builds the circuit and its program in the circuits library, then designs, prints and assembles a case
that holds the board and the display, with a window for the screen and an opening for the USB cable.

```
  week 1: circuits              week 2: solid                    week 3: both, and a printer
  ┌──────────────┐   sizes     ┌──────────────────────┐  .3mf   ┌──────────────────────────┐
  │ Uno + LCD    │ ──────────► │ tray, lid, standoffs │ ──────► │ print, fit, measure,     │
  │ the program  │  parts list │ window, USB opening  │         │ revise, show it working  │
  └──────────────┘             └──────────────────────┘         └──────────────────────────┘
```

**Why this project.** It joins two lanes at a real seam: the circuit decides the case's sizes, and the case must fit
parts the learner did not design. The 3-day stand fitted parts to each other. This case fits parts to a board and
a display made by someone else, which adds measuring and tolerance. It also has a clear finish: the display reads,
inside its case, on a desk.

**What exists to build on** (checked on the branches, 16 Dec 2026):

| Lane | What | Where | Status |
|---|---|---|---|
| circuits | `c.i2c_lcd(...)` on an `Uno`; a compiled sketch fills the screen; checks for wrong address, swapped SDA/SCL, too many pull-ups | funground-circuits `circuits/fc-s-038-i2c-lcd` (FC-S-038) | on a branch |
| circuits | `bodies.py`: each part's nominal outside size, with tolerance and source; `needs_hole` | funground-circuits `main` | merged, Nano, LED, LDR, resistor and USB only |
| circuits | `case.plan()` and `case.make_solids()`: a tray, a lid and a test coupon for the Nano night light, sized from its parts list | funground-circuits `circuits/fc-s-020-case` (FC-S-020) | on a branch; Nano only |
| solid | extrude, `&` / `.volume` to test fit, `check`, `lay_flat`, `stamp`, several parts in one 3MF | funground #51 to #56 | open PRs |

The 3-week page should build on FC-S-020's case, not beside it: the same idea (a case sized from a parts list, every
hole saying why it is that size, a coupon for clearance), grown from a Nano night light to an Uno and a display.

## Week by week

| Week | The learner makes | Skills learned | Lane |
|---|---|---|---|
| **1 Circuit and parts** | The Uno and display wired in simulation; the program writes a reading; the parts list with every size | Reading a module's label (VCC, GND, SDA, SCL); I2C addresses; finding the three common wiring faults; telling a nominal size from a measured one | circuits |
| **2 The case on screen** | A tray with four standoffs under the Uno's mounting holes, a lid with a window over the screen and its own standoffs, an opening for USB; a coupon with the window's corner, one standoff and the USB opening | Designing from a datasheet; a datum (one corner everything is measured from); clearance where parts slide and interference where screws bite; testing every pair of parts for overlap before printing; building each part lying as it prints | solid, with circuits' sizes |
| **3 Print, fit, revise** | The coupon, then the case; measuring the real board and display with calipers; a second version with the measurements put in; the display running inside the case | Measuring with calipers; recording predicted against measured; changing one number and printing again (v1 to v2); writing up what changed and why | solid, circuits, a printer |

**Predictions to write down**, one or more each week, in the style of the shorter rungs:

- Week 1: which I2C address the module answers on, before running the scan; how many wires the display needs.
- Week 2: the case's outside size from the board, the walls and the clearance (a sum the learner can do by hand,
  then the plan prints); the overlap of the lid's standoffs with the display's board when the clearance is negative
  (rectangles and cylinders, so exact, as in the 3-day page's 61.44 mm³).
- Week 3: how far the real Uno's holes are from the datasheet's; the print's weight; whether v2 needs a bigger or
  smaller window than v1.

**Sizes the case would start from.** These are *datasheet* or *typical* figures. They are not yet checked:
week 3 checks them.

| Part | Size the page would use | Kind |
|---|---|---|
| Arduino Uno board | 68.6 × 53.4 mm, four mounting holes of about 3.2 mm | datasheet, not yet checked |
| 16×2 LCD module with an I2C backpack | board about 80 × 36 mm, screen window about 64.5 × 16 mm, four holes near the corners; the backpack adds height behind | typical; modules differ between makers |
| USB-B socket on the Uno | the opening the plug needs, larger than the socket | to measure |

## What it needs that does not exist yet

None of these are built. Each is a proposal for the lane that owns it, to be agreed before the page is written.

| Need | Lane | Why | Note |
|---|---|---|---|
| Bodies for the **Uno** and the **I2C LCD module** in `bodies.py`, with their mounting holes | circuits | The case is sized from the parts list; today it knows only the Nano | Extends FC-S-020's data. Hole positions are new: today a body has a size, not holes |
| `case.plan()` for an **Uno**, a **display window**, and **standoffs** | circuits | FC-S-020's plan raises for anything but a Nano | Its frame and its "every hole says why" lines carry over |
| A way to read where a solid **is**, not only how big (its lowest corner) | solid | Laying parts out on the bed meant building them at known places; the 3-day page did this by hand because `size` gives no position | **Proposed** in FS-S-031 (SOL-29): `part.bounds()` and `part.center`; names provisional |
| A **standoff** or **screw boss**: a post with a hole sized for a self-tapping screw | solid, or circuits' case | Every board case needs them; the hole is smaller than the screw on purpose | Done: `solid.standoff(height)` (FS-S-037) |
| Checking **every pair of parts** for overlap at once | solid | The 3-day page tests overlaps pair by pair with `&` | Done: `solid.clashes(parts)` (FS-S-037) |
| The display's **screen picture** inside the rendered case | circuits and solid | So week 2 can show the case with the reading in its window | `run.lcd()` gives the text; drawing it on the window is a picture task |

### Started: two example helpers (FS-S-025), now library calls (FS-S-037)

The standoff and the check of every pair began as functions inside an example and are now in the library, with
provisional names until the maintainer approves them (ADR-007).
[`examples/make/solid/board_tray.py`](../../../examples/make/solid/board_tray.py) makes a tray for a made-up
60 × 40 mm board with them.

- `solid.standoff(height, diameter=6, pilot=2.5)`: a post standing on the bed, its middle at (0, 0), with a pilot
  hole 2.5 mm across for an M3 self-tapping screw (typical, not yet checked). `translate()` it under the board's
  hole; the floor it stands on closes the hole's bottom.
- `solid.clashes(parts)`: every pair of named parts that overlap, and by how much, largest first. A screw biting
  into its standoff is meant: 9.5 mm³ for each, as π/4 × (3² − 2.5²) × 4.4 mm predicts. Any other clash is a
  mistake, such as a board hole 1 mm off.

![A green tray with four standoffs, and the same tray with a board screwed onto them](../images/board_tray.png)

## Open questions

1. **Which lane owns the case?** FC-S-020 put `case.py` in circuits, using solid through an optional install. Does
   the Uno and display case grow there, with this page in circuits' docs and solid's page pointing to it, or the
   other way round?
2. **Screws or snap fits?** Screws (M3 or self-tapping) are forgiving and need standoffs. Snap fits need no parts,
   but they depend on the plastic's flex, which is a material figure we do not hold (FS-S-021's open questions).
3. **Where do the Uno's and the display's outlines come from,** and may we ship them? The page should cite each
   size's source and its licence, and for the display say plainly that modules differ.
4. **Real hardware.** Week 3 needs an Uno, a display, a printer and calipers. Is there a path for a learner without
   them: the simulation and a printed coupon only?
5. **The browser.** Both lanes have a Pyodide build. Does the 3-week page promise that it runs in the browser, or
   only on a computer?
6. **The other proposal.** A printed base for the balance figure, with the physics lane, is a smaller seam (one part,
   no bought parts). It may suit a 3-week rung for learners without electronics. Should both be offered?

## In short

- Proposed: an Uno and a 16×2 I2C display in a case sized from the circuit's own parts list. Week 1 is the circuit,
  week 2 the case on screen, week 3 printing, measuring and a second version.
- It builds on circuits' FC-S-038 (the display) and FC-S-020 (the Nano case), both on branches.
- Before it can be written: Uno and display bodies with holes, an Uno case plan, a way to read a solid's position
  (a new name, for the maintainer to approve; D-222's `on_bed()` and `centered()` place a solid, but do not say where it is), and answers to the six questions above.
