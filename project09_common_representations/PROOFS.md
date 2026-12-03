# PROJECT-09 proofs

Stage 1 separates two kinds of support. The arguments in this file hold for
every positive integer and every pair of chains. The master examples and
`tests/test_core.py` check particular fixtures and particular supplied counts.
A passing test is not the proof, and the proof does not depend on those
examples.

## 1. Definitions

A chain of `[n]` is a cut set `K`, a subset of `{1, ..., n − 1}`. PROJECT-01
sends `K` to the composition of successive differences of `(0) + K + (n)`, and
sends a composition back to its proper partial sums. Those two maps are
inverse, so a chain may be written as `(n, K)` or as its composition. This
module uses that translation. It does not rebuild a chain from sounds, times,
or a graph.

The row1-columns reading of a fixture is the episode skeleton already computed
by PROJECT-07. The arithmetic reading is that same chain, read as the sum
`n = n2 + n3 + n1`. The story-steps reading is the chain of exactly two
positive integers, the step counts of phase A and phase B, on the unit
`step`. The boundary-union reading, when the union
row is present, is the PROJECT-03 union chain, on the unit `cols1` and on
`[ℓ]`. Its reading name is `boundary-union`.

A correspondence stores two counts and `holds`, which is true exactly when
those two counts are equal. The left counts, and every right count except the
cut-set enumeration, are the numbers in the supplied upstream rows.

For a property `P` and two fixtures, the loss status is `forgotten` exactly
when the full values of `P` differ and the row1-columns projections are equal.
Otherwise the status is `preserved`.

## 2. Cut sets and compositions are equinumerous with 2^(n−1)

`{1, ..., n − 1}` has `n − 1` elements. Each subset is obtained by choosing,
for each element, whether it belongs to the subset. There are two choices for
each of the `n − 1` elements, and the choices are independent, so there are
`2^(n − 1)` subsets.

PROJECT-01 lists them by the integers `0, ..., 2^(n − 1) − 1`, one bit for
each possible cut. `correspond` counts that list. The count is the right-hand
side of `cuts-compositions`. The left-hand side is the supplied
`Count.partitions`. When that supplied count is `2^(n − 1)`, the
correspondence holds. When it is some other number, `holds` is false and both
numbers stay as they were.

## 3. The other four correspondences compare upstream counts

`equal-divisors` compares the supplied `Count.equal_partitions` with the
supplied `Class.tau`.

`affine-divisors` compares the supplied `CensusRow.affine` with the same
supplied `tau`.

`coprime-subsets` compares the supplied number of `CoprimePair` rows with
`2^ω`, where `ω` is the supplied `Class.omega`. The power is computed from
that supplied `ω`. The integer `n` is not factored again to obtain a different
`ω`.

`factor-square` compares the supplied number of `FactorPair` rows with the
supplied number of `SquareFactor` rows.

In each case `holds` is the equality of the two stored numbers. Replacing
either number would make the row report a different request. PROJECT-01,
PROJECT-05 and PROJECT-06 explain why the genuine counts agree: equal
partitions are indexed by the divisors, affine polygon compositions of `n`
are indexed by the divisors, the coprime factor pairs are indexed by the
square-free divisors and there are `2^ω` of them, and the map
`(a, b) ↦ (gcd(a, b), a/gcd(a, b))` pairs the factor rows with the square
rows. Those arguments belong to those components. This component records
whether the rows it was given agree.

## 4. The four readings stay distinct

The arithmetic reading uses the episode skeleton. It is accepted only when
`(n2, n3, n1)` is that skeleton's composition, so the two readings have the
same `n` and the same composition. A different sum, or the same sum in a
different order, is refused. The skeleton that was supplied is left as it was.

The story-steps chain is built from exactly two positive integers, the step
counts of phase A and phase B. A one-part or three-part composition is
refused. Its unit is `step`. Nothing in the definition equates a step with a
Row 1 column, or equates the step total with the column total. If the step
composition differs from the column composition, both chains are kept and the
difference is reported. The column chain is not rewritten so that the two
readings match.

The boundary-union chain is stored under the reading `boundary-union`, with
source table `Union`. Sharing the unit name `cols1` does not make that chain
Row 1. Its `n` is the union's `ℓ`, which the episode skeleton does not
determine. When the union row is absent, that reading is absent. An equal
composition, if one is supplied, still occupies a separate projection row.

## 5. A shared skeleton need not share the full object

The row1-columns chain determines `n`, the ordered composition, the block
lengths, whether the blocks are equal, and the cut set. It does not determine
`w1`, durations, sound attributes, heights, offsets, the fit mode, the states,
the graph, the goal, or the valence. Two fixtures may therefore be given with
the same skeleton and different values of any of those carried properties.
The witness records `same_skeleton` and the list of properties whose full
values differ. The existence of one such pair is the content of P09.V4. The
master pair is fixture M and its integer twin. E1 and E3 are a second pair:
one composition, two valences.

## 6. Five properties are never forgotten

Let `P` be one of `n`, block order, block lengths, equality, and cuts. Define
the full value of `P` on a fixture to be `P` evaluated on its row1-columns
chain, and define the projection of `P` to be that same value. There is no
second stored copy that could be altered while the chain stayed fixed.

If the two row1-columns chains are equal, the two values of `P` are equal,
because both are `P` of that chain. The definition of `forgotten` requires
the full values to differ. That requirement fails, so the status is
`preserved`.

If the two chains differ, their projections differ. The definition of
`forgotten` requires the projections to be equal. That requirement fails, so
the status is `preserved`. The difference remains visible as the two
projection rows.

In both cases the status is `preserved`. A structural property therefore has
no fixture pair on which it is `forgotten`.

A carried property is not a function of the chain. When the row1-columns
chains are equal and the supplied full values differ, both requirements in
the definition hold, and the status is `forgotten`. When the chains differ,
the projections differ, so the status is `preserved` even if the carried
values differ: the fixtures are already distinguished by their projections.

## 7. What this stage does not claim

These arguments do not identify a step with a column, a boundary union with
Row 1, or a skeleton with the sounds, heights, states, or valence that were
projected away. They do not turn a pair of unequal supplied counts into a
bijection. The production command cites these chains and counts with the SourceRef
rows it was given. It checks the source document, the table, and the exact
key. It does not open an upstream file, and it does not change the
classification proved above.
