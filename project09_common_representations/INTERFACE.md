# PROJECT-09 interface

Stage 1 mathematical core, version 0.1.0. There is no command, no container,
and no executable. The three operations are `project`, `correspond`, and
`losses`. PROJECT-10 has not been started.

## project

`project` reads fixture rows that upstream components have already computed.

| Reading | Chain | Unit | Source |
|---|---|---|---|
| `row1-columns` | the episode skeleton | `cols1` | Episode skeleton |
| `arithmetic` | the same chain, as `n = n2 + n3 + n1` | `unit(n)` | Episode parts |
| `story-steps` | the step counts of phase A and phase B | `step` | Phase steps |
| `boundary-union` | the union chain, when that row is present | `cols1` | Union chain |

The arithmetic reading is accepted only when `(n2, n3, n1)` is the skeleton
composition. Story-steps is exactly two positive integers, the step counts of
phase A and phase B. Their total and composition may differ from the column
chain. The difference is reported, and the skeleton is not rewritten. A
one-part or three-part step composition is refused. A boundary union keeps the reading name
`boundary-union`. It is not a Row 1 chain. When the union row is absent, that
reading is absent.

A witness compares two fixtures. `same_skeleton` is equality of the
row1-columns chains. `differs_in` lists the properties whose full values
differ.

## correspond

`correspond` compares five pairs of counts for one positive integer `n`.

| Name | Left count | Right count |
|---|---|---|
| `cuts-compositions` | supplied `Count.partitions` | the number of cut sets of `[n]`, enumerated here |
| `equal-divisors` | supplied `Count.equal_partitions` | supplied `Class.tau` |
| `affine-divisors` | supplied `CensusRow.affine` | supplied `Class.tau` |
| `coprime-subsets` | supplied number of `CoprimePair` rows | `2` to the supplied `Class.omega` |
| `factor-square` | supplied number of `FactorPair` rows | supplied number of `SquareFactor` rows |

`holds` is true exactly when the two stored counts are equal. A supplied
count is not replaced by another computation.

## losses

For each property in

`n`, block order, block lengths, equality, cuts, `w1`, durations, sound
attributes, heights, offsets, fit mode, states, graph, goal, valence,

the status is `forgotten` exactly when the full values differ and the
row1-columns projections are equal. Otherwise the status is `preserved`.

The five structural properties are read from the row1-columns chain. They are
the chain's `n`, composition, composition, equal-block test, and cut set.
Section 6 of `PROOFS.md` shows that none of them is `forgotten`.

## P09.E1

The operation refuses:

- a reading name outside the four readings;
- an arithmetic sum or composition that is not the episode skeleton;
- a story-step composition that is not exactly the two phase counts;
- a missing count on `correspond`.

The supplied chain and the supplied counts are left unchanged.

## Later SourceRef

Each projection records its source table, its role, and the source id it was
given. Each correspondence records the upstream table of each count. This
stage does not open an upstream document and does not check a document hash.
