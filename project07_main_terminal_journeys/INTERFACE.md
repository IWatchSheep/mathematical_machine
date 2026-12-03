# PROJECT-07 interface

**Artifact:** `project07_main_terminal_journeys`. Stage 1 core, version 0.1.0.
Stage 2 container `project07.io`, version 0.2.0. **Artifact version:** 1.0.0,
accepted and published (completion record §8 and §9), commit
`5fc4ce7e67d99dd4fa45fe330d5939ef1a9cd02a`.

**Current status:** published in commit
`5fc4ce7e67d99dd4fa45fe330d5939ef1a9cd02a`. Local `main` and `origin/main` are
both that commit. `core.py` is still SHA-256
`71ba9968f25cd06393fd7ecc6d21d758e7eb822bc87bdacaec2d99a9c46cf392`. The
executable was not rebuilt. PROJECT-08 has not been started.

## Command

```text
python -m project07_main_terminal_journeys.cli journey --input <file> --output <file>
```

The request is `JourneyRequest`. The result is `JourneyResult`. The frozen
sorter checks both. The accepted core classifies the path.

- `states`, `edges`, `goals`, and `path` are the supplied graph and path. The path
  indices must be exactly `0, 1, ..., n - 1`. A gap or a nonzero start is
  P07.E1. A valid path may arrive unsorted; the command orders it by index.
- `step_groups` names each step's group. The phase is not in that row.
- `group_spans` and `terminal` are PROJECT-04 rows. `terminal` may be absent.
- `curve` and `knots` are PROJECT-05 rows. Both may be absent. When a curve is
  supplied, its knots must be the knots of that composition. A disagreement is
  P07.E1, and the command does not substitute the computed knots.
- `prefix` is present only for `not-first-arrival`.
- `terminal_steps`, `episode`, and `chains` are present only when the episode
  status is `produced`.
- `first_arrival_index` is present unless the status is `not-arrived`.
- A SourceRef on a request row is copied onto the derived rows. The source
  document, table, key, and role stay as supplied. A StepGroup or GroupSpan
  that determines a phase is also copied onto the produced episode and its
  skeleton chain. When no episode is produced, those sources stay on the phase.

An unknown state, a step group with no span, and a repeated group span are
sorter rejections named P07.E1. The sorter's sentence is kept.

## Core

Stage 1 is the function `journey`. The command checks the path indices and the
knots, then calls it.

## Request

```text
journey(path, states, edges, goals, step_groups, group_spans,
        terminal=None, composition=None, journey_id="journey")
```

- `states` is a non-empty list of distinct non-empty state names.
- `edges` is a list of distinct pairs of those states.
- `goals` is a list of distinct states. It may be empty.
- `path` is a non-empty list of states. The function does not modify this list.
- `step_groups` has one entry for each step `1 .. len(path) - 1`. An entry is a
  `StepGroup` or a triple `(step, row_id, group_index)`.
- `group_spans` is a list of spans. Each span exposes `row_id`, `group_index`,
  `phase`, `start_abs`, and `end_abs`. The phase is `project04_row1_boundaries.Phase`.
  A PROJECT-04 `Row1GroupSpan` is accepted. The lookup key is
  `(row_id, group_index)`.
- `terminal` is a PROJECT-04 `Terminal`, or absent.
- `composition` is the positive-integer composition of the terminal column,
  or absent. It is required only when an episode would otherwise be produced.

A Boolean is not an integer. Duplicate states, edges, goals, steps, or span
keys are input errors.

## Result

`JourneyResult` carries:

- `journey`, with `status` one of `main-journey`, `not-first-arrival`, and
  `not-arrived`, and `episode_status` one of `produced`, `journey-not-main`,
  `not-arrived`, `terminal-not-valid`, and `no-terminal-supplied`.
- `path`, one `PathStep` for every supplied state, including every state after
  the first arrival.
- `prefix`, the states from index 0 through the first arrival, and only when
  the status is `not-first-arrival`. Otherwise it is empty.
- `phases`, one `PhaseRow` per step, copied from the looked-up span.
- `episode`, present only when `episode_status` is `produced`. Its skeleton is
  the PROJECT-01 chain of `(n2, n3, n1)`. Its terminal steps are the PROJECT-05
  knots shifted by `finish_abs`.
- copies of `states`, `edges`, and `goals`.

`n2` is the Row 1 length of phase A and `n3` is the Row 1 length of phase B.
`n1` is the terminal's column count.

## Decisions

1. A consecutive pair that is not an edge raises `InputError` (P07.E1) and
   names that edge. This includes the sequence `(A, M)`.
2. An unknown state, a missing step, a missing span, or a duplicated span key
   raises `InputError`. The phase is never inferred.
3. A path with steps whose phases are not one block of A followed by one block
   of B, or whose successive absolute ranges do not meet, raises `InputError`.
   A returned result therefore satisfies the phase order and the continuity
   condition.
4. `not-first-arrival`, `not-arrived`, `journey-not-main`,
   `terminal-not-valid`, and `no-terminal-supplied` are returned results.
5. An episode is produced only for a main journey whose terminal is valid,
   whose terminal start equals its finish, and whose finish equals the end of
   the last B step. The composition must then sum to `n1`.
6. The supplied path is returned in full. The prefix is an additional sequence.

## Master example

The demo builds the request from the accepted Row 1 of the master fitting.
Path `(A, A1, M, B1, B2, B3, B)` with goal `{B}` is a main journey. Its phase
lengths are `n2 = 8` and `n3 = 12`. With the master terminal and composition
`(2, 2, 2)`, the episode has `n1 = 6`, skeleton cuts `{8, 20}`, and terminal
steps `(0, 0, 20)`, `(1, 2, 22)`, `(2, 4, 24)`, `(3, 6, 26)`. The chain
stores those cuts as the increasing tuple `(8, 20)`.

## Outside this stage

Outcomes, valence, and the catalogue are not implemented. Source references
belong to a later container. PROJECT-01 through PROJECT-06 are used and not
modified.

## 8. Technical acceptance, publication pending

Completion record §8 records full technical approval of version 1.0.0.
Section 9 records publication in commit
`5fc4ce7e67d99dd4fa45fe330d5939ef1a9cd02a`. The trusted index bytes and the
indexed limitations were not changed. Earlier sentences record the checkpoints
at which publication was still pending. PROJECT-08 has not been started.
