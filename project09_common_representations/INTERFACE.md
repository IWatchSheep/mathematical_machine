# PROJECT-09 interface

Stage 3 executable, interface version 0.2.0, artifact version 1.0.0. The
accepted core is commit `513ee23674194bc7170dba211edf85e7b458045e`. The
executable was built from packaging commit
`932d5fa1fe1da0e58acd0202024d3455c256b6f8`.

```
python -m project09_common_representations.cli project --input <file> --output <file>
python -m project09_common_representations.cli correspond --input <file> --output <file>
python -m project09_common_representations.cli losses --input <file> --output <file>
```

The same executable is at `dist/project09/v1.0.0/`. It was copied from the
staged release and was not rebuilt. The expanded records index
`d87f2836d4a988bdb26a452a99d57aff60476b03120969e4e52eb5223242e503` is
designated trusted. The seven-record candidate index is preserved separately.
Both permanent backups verified, and the external backup was restored with
`dist/` unavailable. PROJECT-10 has not been started.

**Current status:** accepted and published (completion record §8 and §9),
commit `8971a7d33c1a05a1b6215637c89717300e45e4e7`. Local `main` and
`origin/main` are both that commit. The executable was not rebuilt. The
trusted index bytes are unchanged. PROJECT-10 has not been started.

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

## SourceRef

Each cited row carries a source document, a source table, and a source key.
The key has exactly the upstream columns, and its values name that row.
The episode, its skeleton chain, and its phase rows share one source
document. The journey in a loss request is the journey named by that episode,
and the two rows share that document. A boundary union and its chain share
one source document. The arithmetic rows share one source document. `w1` and
offsets cite one lattice, the same document and the same lattice key, in
both `project` and `losses`. A witness carries the skeleton chain of each
fixture it compares. The same relationship is copied once. A conflicting
origin or source run is refused. The command does not open the upstream file.

## Problems

A refusal is an error document plus a problems CSV. P09.E1 names a bad
reading, a different arithmetic chain, a story-step request without both
phases, a missing correspondence row, an inexact source identity, and the
sorter rejections for a missing citation or a repeated request key. Other
sorter sentences keep their own names. The frozen sorter is not modified.

## 8. Technical acceptance, publication pending

Completion record §8 records full technical approval of version 1.0.0.
Section 9 records publication in commit
`8971a7d33c1a05a1b6215637c89717300e45e4e7`. The trusted index bytes and the
indexed limitations were not changed. Earlier sentences record the checkpoints
at which publication was still pending. PROJECT-10 has not been started.
