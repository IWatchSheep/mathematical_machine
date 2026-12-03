# PROJECT-09 completion record

**Status: STAGE 2 PREPARED FOR REVIEW.** The mathematical core is local commit
`513ee23674194bc7170dba211edf85e7b458045e`. Its `core.py` is SHA-256
`15475a8c08dc0762bb2720a03c82ddd6ad94a8755b6d0000ba6fdc5f4e78072d`. The three
commands are `project`, `correspond`, and `losses`. There is no executable.
This stage is not pushed. PROJECT-10 has not been started.

## 1. Scope of this stage

`project` keeps four readings distinct.

- `row1-columns` is the supplied episode skeleton, unit `cols1`.
- `arithmetic` is that same chain read as `n = n2 + n3 + n1`, unit `unit(n)`.
  A different sum or a different composition is refused.
- `story-steps` is exactly two positive integers, the step counts of phase A
  and phase B, unit `step`. A one-part or three-part composition is refused.
  A difference from the column chain is reported. The column chain is not
  rewritten, and the step total is not forced to equal the column total.
- `boundary-union`, when the union row is present, is the supplied union
  chain, unit `cols1`, reading `boundary-union`. It is not Row 1. When the
  row is absent, the reading is absent.

`correspond` stores five pairs of counts. The right-hand cut-set count is
this component's enumeration of the cut sets of `[n]`. Every other count is
taken from the supplied upstream rows. `holds` is their equality. A
disagreement is stored as supplied.

`losses` uses the specified classification. `forgotten` means the full values
differ and the row1-columns projections are equal. The properties `n`, block
order, block lengths, equality, and cuts are functions of that chain, so the
classification never marks them `forgotten`.

The general arguments are in `PROOFS.md`. `tests/test_core.py` checks the
master fixture, the integer twin, E1 against E3, genuine upstream counts, and
supplied disagreements.

## 2. What this stage does not do

The command does not recompute an episode, a census, a factorisation, or a
fit. It does not replace a supplied count. It checks the source document,
table, and exact key carried on each SourceRef, and it does not open the
upstream file. A one-phase request is refused. The two phase counts are not
forced to equal Row 1. PROJECT-01 through PROJECT-08 and the frozen sorter
are not modified.

## 3. Checks named by the specification

| Check | Where it is answered |
|---|---|
| P09.V1 | the arithmetic reading is accepted only when it is the episode chain |
| P09.V2 | story-steps uses unit `step`, and a difference is reported |
| P09.V3 | genuine upstream counts for `n = 6` give five correspondences that hold; a changed count does not |
| P09.V4 | M and its integer twin share the skeleton and differ in carried properties; E1 and E3 differ in valence |
| P09.V5 | `PROOFS.md` §6, and the loss rows of both an equal pair and an unequal pair |
| P09.E1 | an unknown reading, a different arithmetic chain, a story-step request that does not contain phase A and phase B, a missing correspondence row, an inexact SourceRef, and the named sorter rejections |

## 4. Command

`python -m project09_common_representations.cli <project|correspond|losses> --input <file> --output <file>`

The container is `project09.io` 0.2.0. Story-steps counts the phase A rows
and the phase B rows. Correspond stores the supplied counts, including a
disagreement. Losses uses the accepted classification. The loss journey is
the episode's journey, on that episode's source document. `w1` and offsets
cite one lattice. A witness carries both skeleton chains. Identical source
relationships are kept once. A conflicting origin or source run is refused.
A refusal writes the error document and a problems CSV.

## 5. Review

Stage 1 is the local commit above. This record is the Stage 2 review
checkpoint. A push, executable packaging, and PROJECT-10 wait for a separate
authorization.
