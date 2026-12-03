# PROJECT-05 — Completion Record

**Status: stage 1 mathematical core, prepared for review. Not committed.**

The Author authorized this stage after ChatGPT accepted the PROJECT-04 publication-status documentation, archive `00289cc9e5feb0f492aab22ef3ba32d51c2ed632c826b1b368404ffbe37f1534`. That documentation was then committed and pushed as `5a633a5786ae18c9514d70ed0fb219e7864545e4`, parent `47bdb9fd2160455141330e720f58debefccdc775`. Local `main` and `origin/main` are both that documentation commit. This core is not part of it.

## 1. Project and source

- **Project:** PROJECT-05, polygon and staircase trajectories (README §C, Stage D).
- **Sources:** README §F.3, §F.5.2 M-D1 through M-D7, §F.5.3 N-8, §G.5.5, 02 Props. 13–16, 02a K6a, 06 Props. 5.1–5.4.
- **Reused, not copied:** PROJECT-01's `validate_n`, `validate_composition`, `composition_to_cuts`, `all_cut_sets`, `cuts_to_composition`, `count_partitions`, and `count_equal_partitions`; PROJECT-02's `exact` and `UnsupportedInput`; PROJECT-03's `merge` and PROJECT-04's `row1`, in the demonstration and the Row 1 count test, to obtain the accepted terminal count.
- **Proofs:** `PROOFS.md` in this package.

## 2. Implemented files

| File | Purpose |
|---|---|
| `core.py` | knots, both sample sequences, second differences, both classes, refinement, census, and classification of a supplied sequence |
| `__init__.py`, `demo.py` | exports; fixture M, the stage D examples, refinement, and the census of 6 |
| `tests/test_core.py` | the master samples, a part-order oracle that builds no second difference, the census identities, and the accepted Row 1 count |
| `INTERFACE.md`, `PROOFS.md`, `COMPLETION_RECORD.md` | this stage's contract, arguments, and status |
| `run_regression.py` | the eight published suites plus this one |

There is no `cli.py`, container, packaging, or evidence tree.

## 3. What the core reports

`trajectory` returns the knots `(C_j, j/J)` and both representations. Polygon samples use the piece slopes `1/(J c_j)`. Staircase samples hold level `(j-1)/J` for `c_j` samples and end at 1. The class is affine, convex, concave, or mixed, in that order, from the second differences.

`refine` multiplies every part by a positive integer and compares the two classes. `census` classifies the polygon of every composition of `n`.

## 4. Not in this stage

No executable and no change to PROJECT-01, PROJECT-02, PROJECT-03, PROJECT-04, the three infrastructure packages, the trusted records, or the permanent backups. The published README still says PROJECT-05 has not been started. This core does not edit it.

## 5. Limits

A supplied sequence is not completed by interpolation, and it is not fitted by a composition. Two heights have no second difference, so they are classified affine; that is an observation limit. Staircase class is not invariant under refinement. The census enumerates `2^{n-1}` compositions exactly. No pitch, emotion, or zeta value is produced. Native checks of this core are on this computer. Portability is not claimed.

Stage 2 has not been started. This core is not committed.
