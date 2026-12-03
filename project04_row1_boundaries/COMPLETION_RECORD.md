# PROJECT-04 — Completion Record

**Stage 1 record:** the mathematical core was implemented for review. The paragraphs below are that record.

**Current status:** ChatGPT accepted stage 1, archive `7e9e2d8ddb5b86c61c3e6417bc7712e4cdfde4bdc58c43cf8cad4127bef60522`. The Author authorized a local commit only. That commit is `1999262228f8e5b5d1d67933774df838a7b4763e`, parent `3212e1156e0534279210b105c6c0c4b949525624`. `origin/main` is still `3212e1156e0534279210b105c6c0c4b949525624`. Stage 2, the container and command, is implemented for review and is not committed. PROJECT-05 has not been started. No executable has been built.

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

## 6. Stage 2

The command is `row1`. The rule document and the architecture reference are independent transcriptions of README §G.5.4. `S.OP.CHECK` passes. The trusted digests, recorded in `cli.py`, are:

- `project04_rules.json` SHA-256 `31db4d91ae4b7eb40a94139b40265e700e30171c604cd2102df9b27a884207df`
- `project04_reference.json` SHA-256 `a6b33f9a5a018f2f6315527efe28683feb83ad48bb862b816871e4757a86cd5f`

Readings where the section does not name a rule-language detail: the terminal row has an identifier; optional piece times stay optional; a lattice offset is a non-negative rational strictly less than the width; one phase-A row and one phase-B row are checked by the command; M1 or M4 is checked by the adapter; a copied group span that disagrees with the sounds is an input error; alignment indices are present only when the boundary is aligned.

The adapter fits both rows in the requested mode and accepts the supplied lattice only when its width is `w/n` and its offset is the M1 offset modulo that width. `core.py` was not edited. Its SHA-256 remains `05738407ab86570d3d279baaa6e1c2b6ab37b46f5c0a9e576183b2d272180392`.

Source references are copied onto the result rows that come from the input row. One shared original source is one relationship. Conflicting origin or source run is exit 2, with the problems CSV, and is not an internal error. Input errors and unsupported input also write that CSV.

This stage does not push, package an executable, or start PROJECT-05. The published README is unchanged.

## 7. Stage 3 packaging

Stage 2 is local commit `f7bca5648c93c7929a30fc4e5258e964009ccf7d`, parent `1999262228f8e5b5d1d67933774df838a7b4763e`. It has not been pushed. `origin/main` remains `3212e1156e0534279210b105c6c0c4b949525624`.

The packaging loads PROJECT-01's accepted build and backup tools as separate module objects and gives them PROJECT-04's names. The executable is onedir, interface 0.2.0, artifact 1.0.0. It is built from the commit that contains this packaging, using that commit's stored blobs, after the commit. The build does not write `dist/`. No permanent backup is made. A records index made from the staged release is proposed until review. It is not trusted. PROJECT-05 has not been started. The published README is unchanged.
