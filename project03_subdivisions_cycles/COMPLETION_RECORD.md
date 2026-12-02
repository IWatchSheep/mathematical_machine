# PROJECT-03 — Completion Record

**Status: stage 1 implemented, awaiting review. Not accepted. Not published. Not committed.**

The Author authorized the mathematical core after ChatGPT accepted the documentation checkpoint (archive `94c4ee1c9ed1e1ae970b24fa3cb36258f28a12a2fb7e74fb9d315eede4fbd317`). This record covers that core only. Stage 2 (container, command line, executable, backups) has not been started. PROJECT-04 has not been started.

## 1. Project and source

- **Project:** PROJECT-03, Common subdivisions and cycles (README §C, Stage B).
- **Sources:** README §F.3, §G.5.3, §F.5.2 M-B1 … M-B5 and M-0, §F.5.3 N-1, §G.7.2 B, §G.7.3 S-1, §G.8 N-12.
- **Reused, not copied:** PROJECT-02's exported `rational_gcd` and `Lattice`; PROJECT-01's `join`, `meet`, `equal_partition_cuts`, and `SegmentedChain`.
- **Proofs:** `PROOFS.md` in this package.

## 2. Implemented files

| File | Purpose |
|---|---|
| `core.py` | M1, the common period, M2 or its absence, the four identities, and the conditional union |
| `__init__.py`, `demo.py` | exports; fixture M stage B, M-0, N-1, N-12 |
| `tests/test_core.py` | hand-stated examples, a gcd oracle that does not call `rational_gcd`, the union check through 30 |
| `INTERFACE.md`, `PROOFS.md`, `COMPLETION_RECORD.md` | this stage's contract, arguments, and status |

There is no `cli.py`, container, packaging, or evidence tree.

## 3. What the core reports

`merge(lattice_a, lattice_b, cycle_start=None)` returns M1, `lcm(width_a, width_b)`, and either a `CommonCycle` or `NoCommonCycle`.

`width-product` applies to every pair. `m1-product`, `coprime-units`, and `cycle-units` apply only when M2 exists. The union is one cycle of the boundary join. It is omitted when M2 is absent, and when a supplied `cycle_start` is not on both lattices. A start that is not shared does not remove M2.

## 4. Contract points recorded during review

ChatGPT's first reading of this core (archive `e24f6d498771418ec713b8adb3c22011bdde4c7637b6c192137041a83c3c01bd`) accepted the merger mathematics and asked for two contract points to be made explicit.

- **Fitted results stay outside this core.** README §F.3 allows two `Fitted` results or two `Lattice` values. Stage 1 implements the lattice operation. The Stage 2 adapter is the part that will read `.lattice` from two fitted results of one mode. `merge` rejects a `Fitted` value with `TypeError`.
- **`shared_lines` checks the interval first.** A float or an inverted interval is the same error when the cycle is absent as when it exists. `NoCommonCycle` returns no lines only after that check.

## 5. Not in this stage

No wire document, no command line, no executable, no backup, and no change to PROJECT-01, PROJECT-02, the three infrastructure packages, the trusted records, or the published README. The published README still says PROJECT-03 has not been started; that sentence belongs to commit `5bf54626dbfc9e1fb97020c75bb004d5e7beb782`. This core is review material and is not part of that commit.
