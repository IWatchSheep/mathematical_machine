# PROJECT-05 interface — stage 1 mathematical core

**Interface version:** 0.1.0. This is the mathematical core only. There is no artifact, container, or command executable.

**Source:** README §C PROJECT-05, §F.3 Stage D, §F.5.2 M-D1 through M-D7, §F.5.3 N-8, §G.5.5, and the propositions those sections cite (02 Props. 13–16, 02a K6a, 06 Props. 5.1–5.4). The arguments are in `PROOFS.md`.

## Functions

```python
from project05_trajectories import census, classify_samples, refine, trajectory

trajectory((2, 2, 2), n1=6, curve_id="M")
refine((1, 1), 2)
census(6)
classify_samples((0, F(1, 5), F(2, 5), F(7, 10), 1))
```

| Spec command | Function | Result |
|---|---|---|
| `trajectory` | `trajectory(composition, n1=None, curve_id="curve")` | knots, polygon samples, staircase samples, both second-difference sequences, both shapes |
| `refine` | `refine(composition, factor, n1=None, curve_id="curve")` | both trajectories, `polygon_class_same`, `staircase_class_same` |
| `census` | `census(n)` | four polygon rows: affine, convex, concave, mixed |
| `OP.CLASSIFY` on a supplied sequence | `classify_samples(heights)` | one shape class; no sample is invented |

`n1`, when supplied, is the composition's sum. For a valid PROJECT-04 terminal that sum is `Terminal.n1`. This core does not compute the lattice.

## Objects

- `Curve`: `curve_id`, `n1`, `composition`. The parts are positive integers and sum to `n1`.
- `Knot`: `j` from 0 through `J`, `column = C_j`, `height = j/J`.
- `Sample`: representation `polygon` or `staircase`, `k` from 0 through `n1`, rational `height`.
- `SecondDifference`: the same representation, `k` from 1 through `n1 - 1`, rational `value`. A one-column trajectory has none.
- `Shape`: representation and `classification`. The field is the spec column `class`. The values are `affine`, `convex`, `concave`, and `mixed`. Convex and concave exclude affine.
- `CensusRow`: `n`, `classification`, `count`. Zero counts are included. The rows are polygon classes only.

`Trajectory.heights`, `differences`, and `shape` select one representation.

## Rules the core checks

- Polygon: `y_k = j/J + (k - C_j) / (c_{j+1} J)` on each piece.
- Staircase: `y_k = j/J` with `j = max{ j : C_j ≤ k }`.
- Class: all second differences 0, then all at least 0, then all at most 0, otherwise mixed.
- Refinement multiplies every part by a positive integer `factor` and compares the two classes. The polygon comparison is true. The staircase comparison records the calculated classes and may be false.
- Census classifies every composition of `n`. There are `2^{n-1}` of them.

## Errors

A float, Boolean, decimal, string, or `Fraction` used as a column count or factor raises `UnsupportedInput`. That class is PROJECT-02's class, not a second definition. `classify_samples` accepts an int or a `Fraction` through PROJECT-02's `exact`.

`P05.E1` is a `ValueError`: an empty composition, a part below 1, a sum different from `n1`, `n` or `factor` below 1, a container that is not a list or tuple, an empty curve id, or fewer than two supplied heights.

## Not in this stage

No JSON command, no `SourceRef`, no executable, and no edit to PROJECT-01 through PROJECT-04. The published README still says PROJECT-05 has not been started. This core does not edit it.

## Limits

Supplied heights are classified as given. The core does not fill a gap or fit a composition to them. Two samples are affine because they have no second difference; that does not prove an unsampled curve was straight. No pitch or emotion is inferred. The census is an exact enumeration.
