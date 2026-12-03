# PROJECT-07 interface — Stage 1

**Artifact:** `project07_main_terminal_journeys`, mathematical core, version 0.1.0.

**Current status:** Stage 1 is prepared for mathematical review. It is not
committed. The published specification still records PROJECT-07 as not started.
This file is the Stage 1 contract. It does not change that specification.

Stage 1 is one function, `journey`. There is no container, command-line
program, executable, or records index.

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
