# PROJECT-05 — Completion Record

**Status: stage 1 mathematical core, prepared for review. Not committed.**

**Current status:** stage 1 is local commit `219db56f704c3e545bf452923a1869a50ad6c4e6`, parent `5a633a5786ae18c9514d70ed0fb219e7864545e4`. It has not been pushed. `origin/main` remains `5a633a5786ae18c9514d70ed0fb219e7864545e4`. Stage 2, the production container and the three commands, is prepared for review and is not committed. `core.py` is unchanged: SHA-256 `e3b1006e9f8a1a6666992b64d1d59a605af4beffdf634f0e5e5ec451454bb2d7`.

The Author authorized this stage after ChatGPT accepted the PROJECT-04 publication-status documentation, archive `00289cc9e5feb0f492aab22ef3ba32d51c2ed632c826b1b368404ffbe37f1534`. That documentation was then committed and pushed as `5a633a5786ae18c9514d70ed0fb219e7864545e4`, parent `47bdb9fd2160455141330e720f58debefccdc775`. The stage 1 core was not part of that documentation commit. The sentences below in §§1–5 are the stage 1 record and are left as reviewed.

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

## 6. Stage 2 — production container and commands

The Author authorized this stage after ChatGPT accepted the stage 1 archive `78606f026b44352fdf035feb56de1dafa5df2c60fc90364944ca50a64c1058f3`. The accepted core was committed locally and was not changed afterward.

| File | Purpose |
|---|---|
| `cli.py` | `trajectory`, `refine`, and `census` |
| `adapter.py` | names `P05.E1` on the three sorter rejections in §G.5.5(F) and keeps the sorter sentence |
| `container/rules_source.py`, `container/reference_source.py` | two independent transcriptions of §G.5.5 |
| `container/project05_rules.json`, `container/project05_reference.json` | the generated container, checked by `S.OP.CHECK` |
| `container/make_container.py` | writes those files once and never overwrites different bytes |
| `tests/test_cli.py` | the container, the three commands, the errors, and the unchanged core |

The container is `project05.io` 0.2.0. It is approved at every start. The frozen sorter reads the request and the result. Provenance consolidation is PROJECT-04's accepted functions, imported and not copied. A `SourceRef` on a request curve, including role `terminal_span`, is copied onto the rows derived from that curve. The source identity is not rewritten. `refine` carries that source onto both curves and the refinement row. `census` invents none.

A composition that does not sum to `n1` remains `P05.E1` from the core. An empty composition, a part at or below zero, and a factor at or below zero are sorter rejections. The adapter adds `P05.E1` to those three messages and leaves the sorter sentence in place. A nonpositive `n1`, a nonpositive census `n`, a repeated curve id, a float, and a Boolean stay unlabeled. A refined curve id that is not a legal identifier is `P05.E1`. Census of `n` above 20 is an engineering size limit and is reported as unsupported input. The mathematical count is unchanged. `core.py`, the production rules, and the reference are unchanged. There is no executable, no packaging, and no edit to PROJECT-01 through PROJECT-04.
