# PROJECT-07 completion record

**Status (2026-12-02): STAGE 2 PREPARED FOR REVIEW.** Stage 1 is local commit
`87dc56e0a15cfdcea8c18665208652b360cf2232`. That commit is not pushed. The
journey command is not committed. No executable has been built. PROJECT-08 has
not been started.

The published specification still records PROJECT-07 as not started. This
record does not edit that specification. `origin/main` remains
`acc5478161fa3a494b54a1309809abfa7901840e`.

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

This section records the Stage 1 checkpoint. ChatGPT accepted archive
`280da039960c26c716c3e7f98fbec1124bb95d3a5a77763ad01671ad0a38e0f2`. The Author
then authorized the local Stage 1 commit and Stage 2 through this review.

## 5. Stage 2 command

`python -m project07_main_terminal_journeys.cli journey --input <file> --output <file>`

Container `project07.io` 0.2.0. The rules are SHA-256
`5fff3f6cf896bffe75235f3b9baa35d96b19fe7e990966415aeebae68747df7b`. The reference
is SHA-256 `c778b5cf345e6307e920dbebdf2229347355d19e53ad4b034f31fac13758a207`.
`core.py` is unchanged: SHA-256
`71ba9968f25cd06393fd7ecc6d21d758e7eb822bc87bdacaec2d99a9c46cf392`.

The command checks a supplied curve's knots against that composition before it
calls the core. A disagreement is an input error. The knots are not replaced.
The supplied path indices must be `0, 1, ..., n - 1` before the states are
read. A gap or a nonzero start is an input error named P07.E1. A valid path
may arrive unsorted.

PROJECT-04 and PROJECT-05 source identities are copied onto the derived rows
with PROJECT-04's consolidation. A StepGroup or GroupSpan that determines a
phase is also copied onto the produced episode and its skeleton chain. When no
episode is produced, those sources stay on the phase. A missing source adds
none. The same relationship is kept once. Conflicting origin or source run is
refused.

An unknown state, a step group with no span, and a repeated group span are
sorter rejections named P07.E1. The frozen sorter was not modified.

The command tests are in `tests/test_cli.py`. Together with the 24 core checks,
the package has 47 tests.
