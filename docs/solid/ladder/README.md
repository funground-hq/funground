# The learner ladder for solids: one cup, three rungs

> **Not yet released.** The solid library is the separate package funground-solid, and its names follow
> D-222, the maintainer's choice of the solid library's names, 17 Dec 2026. These pages run on a computer today; in the browser they wait for Play to carry the library.

Each rung ends with something you can show and explain. The same object runs through all three, a cup you design,
so each rung builds on the one before.

| Rung | You do | You can show | Sketch |
|---|---|---|---|
| [30 minutes](30_minutes.md) | change one number, see what it does | "I made the wall 4 mm: it holds 201 ml, not 222, and takes 90 g of plastic, not 64" | [`cup_spark.py`](../../../examples/make/solid/cup_spark.py) |
| [3 hours](3_hours.md) | predict on paper, measure with the computer, explain the difference | a table of predicted and measured, each difference explained by a number | [`cup_predict.py`](../../../examples/make/solid/cup_predict.py) |
| [3 days](3_days.md) | design your own cup, drop it in a physics world, print it | a printed cup, and your predictions next to what happened | [`cup_profile.py`](../../../examples/make/solid/cup_profile.py), then physics' [example 20](https://github.com/funground-hq/funground-physics/blob/main/examples/20_print_and_drop.py) |

Every rung's path is run end to end in `tests/test_solid_ladder.py`, so the numbers on these pages are the ones
the sketches print.
