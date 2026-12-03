# PROJECT-04 — Completion Record

**Status: stage 1, the mathematical core, is implemented and awaiting review. It is not committed. Stage 2 has not been started. PROJECT-05 has not been started.**

The Author authorized this stage after ChatGPT accepted the PROJECT-03 publication-status documentation, archive `02887935e597fee9b57ddd6dc6baf6e6bc4e54dce6754a0be091aeefba781df4`. That documentation was then committed and pushed as `3212e1156e0534279210b105c6c0c4b949525624`, parent `7c20667b8b69d644f817a9ac45f4b2ea555969ed`. Local `main` and `origin/main` were both that documentation commit before this core was written.

## 1. Project and source

- **Project:** PROJECT-04, Row 1 and boundary preservation (README §C, Stage C).
- **Sources:** README §F.3, §F.4 (A1, A2, A4), §F.5.2 M-C1 through M-C5, §F.5.3 N-4 and N-5, §G.1.3, §G.5.4, §G.7.3 S-1 and S-2, §G.8.
- **Reused, not copied:** PROJECT-02's `Lattice.index_of`, `boundaries`, `group_spans`, `fit`, and `exact`; PROJECT-03's `merge`, to obtain the master lattice from the accepted row fits.
- **Proofs:** `PROOFS.md` in this package.

## 2. Implemented files

| File | Purpose |
|---|---|
| `core.py` | Row 1 columns, both index systems, alignments, group spans, and the six terminal statuses |
| `__init__.py`, `demo.py` | exports; fixture M, M′, N-4, and both N-5 results |
| `tests/test_core.py` | the master example, an index oracle that does not call `index_of`, the coordinate fixtures, and the precedence cases |
| `INTERFACE.md`, `PROOFS.md`, `COMPLETION_RECORD.md` | this stage's contract, arguments, and status |
| `run_regression.py` | the seven published suites plus this one |

There is no `cli.py`, container, packaging, or evidence tree.

## 3. What the core reports

`row1(lattice, mode, rows, piece)` returns the columns of the supplied lattice over the piece. Required boundaries off that lattice are an input error. Sound boundaries under G-fit keep their coordinates and are `aligned` or `non-aligned`. The terminal status is the first match in the order `absent`, `not-at-finish`, `off-grid`, `invalid-span`, `outside-piece`, `valid`.

## 4. Not in this stage

No executable and no change to PROJECT-01, PROJECT-02, PROJECT-03, the three infrastructure packages, or the trusted records. The published README still says PROJECT-04 has not been started; that sentence belongs to the documentation commit above. This core does not edit it.

The published README's active status is unchanged on purpose. A later documentation change would be a separate authorization.

## 5. Limits

Stage 1 does not decide whether the supplied lattice is M1 or a refinement of M1. It refuses a value that is not a lattice, including a common cycle and a fitted result. The stage 2 adapter is the part that would check a merger result before calling `row1`.

Native execution, an executable, and portability are not claims of this stage. PROJECT-05 has not been started.
