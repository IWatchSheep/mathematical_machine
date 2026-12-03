# PROJECT-07 completion record

**Status (2026-12-02): STAGE 1 PREPARED FOR REVIEW.** The mathematical core is
not committed. Stage 2 has not been started. PROJECT-08 has not been started.

The published specification still records PROJECT-07 as not started. This
record does not edit that specification. The documentation commit
`acc5478161fa3a494b54a1309809abfa7901840e` remains the current published commit.

## 1. Scope of this stage

Stage 1 implements `journey` for one supplied path.

- The path is accepted only when every consecutive pair is a supplied edge.
- The journey status is the first arrival in the supplied goal set.
- A prefix is reported only for `not-first-arrival`, and the supplied path is
  returned unchanged.
- Each step's phase is the phase field of the GroupSpan named by its StepGroup.
  A missing or duplicate lookup is refused.
- Phase A precedes phase B, and successive absolute ranges meet, or the request
  is refused.
- An episode is built only for a main journey with a valid terminal aligned to
  the end of phase B. Its skeleton is the PROJECT-01 chain `(n2, n3, n1)`. Its
  knots are the PROJECT-05 knots of the supplied composition.

The arguments are in `PROOFS.md`. The contract is in `INTERFACE.md`.
The Stage 1 tests are 24 checks in `tests/test_core.py`: the master example,
an independent reading of V1 through V6, N-6, N-7, N-11, missing and duplicate
phase lookups, and the boundary cases named in the interface.

## 2. Reuse

The master request reads group spans and the terminal from PROJECT-04's `row1`
on the accepted master fitting. The skeleton is
`SegmentedChain.from_composition`. The knots are `trajectory(...).knots`. No
chain arithmetic and no knot column is reimplemented here.

## 3. What this stage does not change

PROJECT-01 through PROJECT-06, their executables, trusted records, and
permanent backups are unchanged. The published README is unchanged.
`.gitattributes` gained the two line-ending rules for this package's Python
files. No container, command, or executable is part of this stage.

## 4. Review

This core is at the Stage 1 mathematical review checkpoint. The review archive
is not permission to commit it, to begin Stage 2, or to begin PROJECT-08.
