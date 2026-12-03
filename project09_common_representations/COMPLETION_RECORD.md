# PROJECT-09 completion record

**Status: STAGE 1 PREPARED FOR REVIEW.** The mathematical core implements
`project`, `correspond`, and `losses`. It is not committed. There is no
command, no container, and no executable. PROJECT-10 has not been started.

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

It does not recompute an episode, a census, a factorisation, or a fit. It
does not open upstream documents. It records the source table and role that a
later SourceRef check will cite. It does not implement a command or a
container. PROJECT-01 through PROJECT-08 are not modified.

## 3. Checks named by the specification

| Check | Where it is answered |
|---|---|
| P09.V1 | the arithmetic reading is accepted only when it is the episode chain |
| P09.V2 | story-steps uses unit `step`, and a difference is reported |
| P09.V3 | genuine upstream counts for `n = 6` give five correspondences that hold; a changed count does not |
| P09.V4 | M and its integer twin share the skeleton and differ in carried properties; E1 and E3 differ in valence |
| P09.V5 | `PROOFS.md` §6, and the loss rows of both an equal pair and an unequal pair |
| P09.E1 | an unknown reading, a different arithmetic `n`, a story-step composition other than the two phase counts, and a missing correspondence row |

## 4. Review

This record is the Stage 1 review checkpoint. A commit, Stage 2, and
PROJECT-10 wait for a separate authorization.
