# PROJECT-07 Stage 1 — Arguments

These arguments are about the definitions in README §G.5.7. The tests in
`tests/test_core.py` check particular paths. They are not the arguments.

## What is supplied

A request supplies states, edges, goals, a path, a StepGroup for every step,
and a collection of GroupSpans. A terminal and a composition may be supplied.
A StepGroup names a step, a row, and a group index. It does not name a phase.
The phase of a step is the `phase` field of the one GroupSpan whose
`(row_id, group_index)` equals that name.

The path is a sequence of states. Its last index is one less than its length.
Its first-arrival index is the smallest index whose state is a goal, when such
an index exists.

## P07.V1

Every consecutive pair of the path is an edge.

The core compares each pair with the supplied edge set before it classifies
the path. A pair that is not in that set raises P07.E1 and names the missing
edge. A result is returned only after every pair has been found, so every
returned path satisfies V1. Non-existence of a journey is a different outcome:
it is returned only for a path that does exist in the graph.

## P07.V2

The journey is a main journey exactly when the first-arrival index equals the
last index.

This is the definition of the status `main-journey`. The status
`not-first-arrival` is the case where a goal occurs and an earlier goal index
is strictly smaller than the last index. The status `not-arrived` is the case
where no index meets a goal. These three cases partition the paths that exist
in the graph.

The final state being a goal is not the same statement. If the final state is
a goal and an earlier state is also a goal, the first-arrival index is the
earlier one, so the status is `not-first-arrival`. The master path that
continues `(B, B3, B)` after the first visit to `B` is that case: its final
state is a goal, and it is not a main journey.

## Prefix

When the status is `not-first-arrival`, the prefix is the states from the start
through the first-arrival index, with those same indices. It is a separate
sequence. The path field is built from every state of the supplied path, in
the supplied order. Nothing in the construction assigns the prefix to the path
field, and nothing shortens the supplied sequence. When the status is
`main-journey` or `not-arrived`, there is no prefix: in the first of those the
main journey is the whole path, and in the second there is no arrival to stop at.

## P07.V3

Every A step precedes every B step, successive steps meet, and phase B starts
where phase A ends.

After the lookup, the core reads the phase sequence. If an A occurs after a B,
or if either phase is absent, it raises P07.E1. It then requires each step's
start to equal the preceding step's end. The pair in which A changes to B is
one of those successive pairs, so that pair says that B starts where A ends.
A result is returned only when all of these hold. A path whose phases do not
meet is therefore not a journey result.

Both phases are required whenever the path has a step. A path of one state has
no step. It can be a main journey when that state is a goal, and it cannot
carry a positive phase length.

The lengths used later are read from these ranges. `n2` is the end of the last
A step minus the start of the first A step. `n3` is the end of the last B step
minus the start of the first B step. Contiguity makes each of those differences
the sum of the lengths of its phase, and each step advances, so both are
positive integers.

## Phase lookup

For each step there is exactly one StepGroup. Its `(row_id, group_index)` is
looked up in the supplied GroupSpans. Two spans with the same key are P07.E1,
as are a step with no group and a group whose key is absent. The phase row
copies `phase`, `start_abs`, and `end_abs` from the span that was found. The
row id is only part of the key. A span whose row id is `row2` and whose phase
field is B contributes phase B. The core never chooses A or B by comparing
times or by reading the spelling of the row id.

## P07.V4

A produced episode has a valid terminal whose start is the finish, and that
absolute index is the end of the last B step.

The core reaches the episode only for a main journey. No terminal yields
`no-terminal-supplied`. A terminal whose status is not `valid` yields
`terminal-not-valid`. A valid terminal whose start differs from its finish, or
whose finish differs from the end of the last B step, yields the same
non-existence. A one-state main journey has no B step to meet, so a supplied
terminal is `terminal-not-valid` as well. Only the remaining case continues.
For `not-first-arrival` and `not-arrived`, the episode status is
`journey-not-main` or `not-arrived` whether or not a terminal was supplied.

## P07.V5

The skeleton composition is `(n2, n3, n1)`.

In the one case that produces an episode, `n1` is the terminal's positive
column count. The composition is the supplied composition, and PROJECT-05
places its knots only when that composition sums to `n1`. PROJECT-01's
`SegmentedChain.from_composition((n2, n3, n1))` is the skeleton. By the chain
bijection already accepted for PROJECT-01, that chain has length `n2 + n3 + n1`
and cuts `{n2, n2 + n3}`. No comparison between `n1` and `n2 + n3` is required,
and none is made. The master values are `n2 = 8`, `n3 = 12`, and `n1 = 6`, so
the chain has length 26 and cuts `{8, 20}`.

## Terminal knots

The knots are the PROJECT-05 knots of the supplied composition. For knot `j`
with column `C_j`, the terminal step is `(j, C_j, finish_abs + C_j)`. The core
does not recompute the partial sums. If the composition is omitted in the one
case that would otherwise produce an episode, the knots are not determined and
the request is P07.E1. Omitting it in every other case leaves the non-existence
result unchanged.

## P07.V6

Episode rows exist exactly when the episode status is `produced`.

The episode object, its skeleton, and its terminal steps are created in that
one branch and are not created in any other branch. Every other status returns
no episode. A returned result therefore has episode rows if and only if its
status is `produced`.

## Two consequences

First-arrival paths are not closed under concatenation. The master path arrives
first at its last state. Extending it by the edge `B → B3` and then `B3 → B`
is another path in the same graph, and its first arrival is the earlier visit.
The extension is a supplied path with a supplied continuation of phase B. It is
classified `not-first-arrival`, and its prefix is the master path.

Paths that do not meet at an edge cannot be concatenated inside this graph.
The sequence `(A, M)` has no edge `A → M`, so it is P07.E1 rather than a
journey of either non-existence status.

## What Stage 1 does not claim

It does not claim an outcome, a valence, or a catalogue. Those are later work.
The function above is the Stage 1 operation.

## Stage 2

The command reads the supplied path indices before it reads the states. Those
indices must be exactly `0, 1, ..., n - 1`. A missing index, including a final
index that is not `n - 1`, and a sequence that does not start at zero are both
input errors. The command stops and does not give the core a renumbered path.
A path whose indices are those values in another row order is sorted by index.
That sort does not change the sequence the indices name.

The command reads the supplied curve and knots before it calls the core. The
knots of a composition are the PROJECT-05 knots of that same composition. The
supplied rows are accepted only when they are exactly those knots. Otherwise
the command stops. It does not pass a corrected composition to the core, and
it does not write the computed knots in place of the supplied ones.

A source on a PROJECT-04 group span is copied onto the phase row of each step
that names that span. The same source, and a source on the step group that
names the span, is copied onto the produced episode and its skeleton chain.
Those rows record `n2` and `n3`, and both lengths are read from the phase
ranges. When no episode is produced, the episode and the chain are absent, and
the phase sources stay on the phase rows. A source on the terminal, the curve,
or a knot is copied onto the episode, the skeleton, and the terminal step that
the row determines. The copy uses the accepted consolidation: the same
relationship is one row, and a second copy with a different origin or source
run is refused. A request row with no source contributes none. The source
document, table, key, and role are the ones that were supplied.
