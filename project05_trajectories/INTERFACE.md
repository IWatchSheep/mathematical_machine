# PROJECT-05 interface — trajectories

**Interface version:** 0.2.0 for the three commands. **Artifact version:** 1.0.0, accepted and published (completion record §9 and §10), commit `9ff243f9614d5affa33a11f7cde505b9ed144f02`. The stage 1 function contract below was reviewed as 0.1.0 and is unchanged.

**Stage 1 status, as reviewed:** accepted and committed locally as `219db56f704c3e545bf452923a1869a50ad6c4e6`. That commit has not been pushed.

**Current status:** published in commit `9ff243f9614d5affa33a11f7cde505b9ed144f02`. Local `main` and `origin/main` are both that commit. `core.py` is still SHA-256 `e3b1006e9f8a1a6666992b64d1d59a605af4beffdf634f0e5e5ec451454bb2d7`. The executable was not rebuilt. PROJECT-06 has not been started.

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

## Not in stage 1

No JSON command, no `SourceRef`, no executable, and no edit to PROJECT-01 through PROJECT-04. The published README still says PROJECT-05 has not been started. The stage 1 core does not edit it.

## Limits

Supplied heights are classified as given. The core does not fill a gap or fit a composition to them. Two samples are affine because they have no second difference; that does not prove an unsampled curve was straight. No pitch or emotion is inferred. The census is an exact enumeration.

## Stage 2 commands

```text
python -m project05_trajectories.cli trajectory --input <file> --output <file>
python -m project05_trajectories.cli refine --input <file> --output <file>
python -m project05_trajectories.cli census --input <file> --output <file>
```

The container `project05.io` 0.2.0 is approved at every start. The frozen sorter checks the request and the result. `core.py` does every calculation. It is the accepted file, SHA-256 `e3b1006e9f8a1a6666992b64d1d59a605af4beffdf634f0e5e5ec451454bb2d7`, from local commit `219db56f704c3e545bf452923a1869a50ad6c4e6`.

`trajectory` takes one or more curves. The result has the curves, the knots, both sample sequences, both second-difference sequences, and both shapes. A one-column curve has an empty second-difference field. Heights stay exact rationals in `[0, 1]`. A second difference is a rational and may be negative.

`refine` takes one curve and a positive integer factor. The result has the original curve and the refined curve, their knots, samples, and shapes, and one refinement row. The refined curve id is the original id, `.f`, and the factor. An id that is not a legal identifier is `P05.E1`. The polygon comparison is reported from the calculation. The staircase comparison is reported from the calculation and may be false. The result has no second-difference field.

`census` takes a positive integer `n` and returns four polygon rows, including a zero count. The classes are affine, convex, concave, and mixed. `n` above 20 is an engineering size limit: the count is still defined, and the command reports unsupported input. It does not change the core.

A `SourceRef` on a request curve is copied onto every result row derived from that curve. Role `terminal_span` is kept when `n1` comes from a valid PROJECT-04 terminal. The source document, table, key, origin, and source run are not rewritten to this request. The same relationship is kept once. A conflicting origin or source run is a provenance error. A row with no `SourceRef` adds none. `refine` carries the request curve's sources onto both curves and onto the refinement row. `census` has no source row and invents none.

A composition that does not sum to `n1` is `P05.E1` from the core. An empty composition, a part at or below zero, and a factor at or below zero are rejected by the sorter before the core runs. The adapter keeps that sorter sentence and adds `P05.E1`. A nonpositive `n1`, a nonpositive census `n`, a repeated curve id, a float, and a Boolean are input errors and are not named `P05.E1`. Each of these exits 2 and writes an error document and a problems CSV. A generated identifier longer than 64 characters is `P05.E1`, not an internal error.

## Stage 3 executable

The candidate is an onedir executable, interface 0.2.0, artifact 1.0.0, built from packaging commit `18f59f5acefa0ce55f957d47b9464931762fa37e`. Its executable is SHA-256 `0e6050dd125a1aee2d9110d9932dd4739f35113388343b61abf5b612fac3ea8d`. Its manifest is SHA-256 `eb71a1d9ac48b5cabde5112b453144d4da07bd5f0c1e4cbc7a5c8d9431818826`. It accepts `trajectory`, `refine`, and `census` with `--input` and `--output`. It has not been copied to `dist/`. The proposed records index `73f5d14137d49aebafdad4686adf41a8b38af3363f8df9f7f02079125cc2c5f0` is not trusted.

The expanded records index `73f5d14137d49aebafdad4686adf41a8b38af3363f8df9f7f02079125cc2c5f0` is designated trusted configuration. Its bytes were not changed. The seven-record candidate index `dcbd246846967397313a02bc5d23a4de9c4a746dbaae73cb16a1ff9b0d9a68fd` is preserved separately. The same executable is at `dist/project05/v1.0.0/`. It was not rebuilt. Permanent local and external backups were made with the accepted backup tool and were verified. Completion record §8 records that checkpoint. The sentences above describe the evidence before this authorization. PROJECT-06 has not been started.

## 9. Technical acceptance, publication pending

Completion record §9 records full technical approval of version 1.0.0. Section 10 records publication in commit `9ff243f9614d5affa33a11f7cde505b9ed144f02`. The trusted index bytes and the indexed limitations were not changed. Earlier sentences record the checkpoints at which publication was still pending. PROJECT-06 has not been started.
