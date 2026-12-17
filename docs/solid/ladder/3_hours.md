# 3 hours: predict, then measure

> **Not yet released.** The names follow D-222, the maintainer's choice of the solid library's names, 17 Dec 2026. [All three rungs](README.md).

You will work out on paper how much your cup holds, let the computer measure it, find that the two disagree, and
explain the difference with a number, not a guess.

## 1. Predict (about an hour, on paper)

Use the cup from [30 minutes](30_minutes.md) as it started. Its inside is a cone with the top cut off, a
**frustum**:

- radius at the floor, r₁ = `RADIUS − WALL` = 27.5 mm
- radius at the rim, r₂ = `RADIUS + FLARE − WALL` = 33.5 mm
- depth, h = `HEIGHT − FLOOR` = 76 mm

A frustum holds π × h × (r₁² + r₁ × r₂ + r₂²) ÷ 3. Work it out in mm³, then divide by 1,000 for millilitres.
Write your answer down before you go on. (Check: about 222.8 ml.)

## 2. Measure (ten minutes)

Run [`examples/make/solid/cup_predict.py`](../../../examples/make/solid/cup_predict.py). It makes the inside of the
cup four times, with 8, 16, 64 and 256 flat sides, and prints a table. **Cover the last column with your hand.**

```
sides   predicted    measured  difference  flat sides cut off
    8    222.82 ml    200.61 ml   22.212 ml           22.212 ml
   16    222.82 ml    217.14 ml    5.683 ml            5.683 ml
   64    222.82 ml    222.47 ml    0.358 ml            0.358 ml
  256    222.82 ml    222.80 ml    0.022 ml            0.022 ml
```

The measurement is always a little smaller than the prediction, and the gap shrinks as the sides grow.

## 3. Explain (the rest of the time)

The sketch also prints what the computer says about its own cup:

```
the computer says: a revolved shape of radius up to 33.5 mm turns in 8 steps a full turn: at most 2.55 mm inside the true curve
```

A computer cannot make a true circle: it makes one out of flat sides, like a coin with many edges. Every flat side
cuts a sliver off the circle. Your task is to work out how much.

1. Draw a circle and, inside it, a shape with 8 equal flat sides whose corners touch the circle.
2. Cut that shape into 8 thin triangles from the middle. Each has two sides of length r and an angle of
   360° ÷ 8 between them, so its area is ½ × r² × sin(360° ÷ 8).
3. Add up the 8 triangles and divide by the circle's area, π × r². That is the **share** of the circle the flat
   shape covers: n × sin(360° ÷ n) ÷ (2π). For 8 sides it is about 0.900.
4. Every slice of the cup, at every height, is the same kind of shape, so the whole inside loses the same share.
   What is lost is: prediction × (1 − share).

Now uncover the last column. It is exactly that sum, and it matches the difference to the last digit shown. The
tests check that it matches to a millionth of a millilitre for every row.

## You have done it when

You have a table with your own prediction, the measurement and the difference for at least two numbers of sides,
and next to each difference the number your share sum gives. You can say why 256 sides is so close and 8 is not.

## Try next

- The cup the [30-minute sketch](../../../examples/make/solid/cup_spark.py) prints is made with 64 sides. How
  much does that lose? Is it more or less than a drop (about 0.05 ml)?
- A printer lays plastic in lines about 0.4 mm wide. Is a gap of "at most 2.55 mm" (8 sides) something you would
  see on the print? Is "at most 0.0404 mm" (64 sides, at radius 33.5 mm)? Work it out with the formula in the
  approximation line: radius × (1 − cos(180° ÷ sides)).

## Words

| Word | Means |
|---|---|
| **frustum** | a cone with its top cut off flat, the shape of most cups and buckets |
| **share** | the fraction of the circle's area the flat-sided shape covers |
| **approximation** | a shape the computer uses instead of the true one, close but not the same; funground says how close |

Next: [3 days, design it, drop it, print it](3_days.md).
