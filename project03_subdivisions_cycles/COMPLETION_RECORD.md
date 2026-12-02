# PROJECT-03 — Completion Record

**Status: stage 1 is accepted and committed locally as `d76b9d2e69b0552e2f33a80777ffe0d6aae7675b`. Stage 2 is accepted (archive `3b8163f650a214214c2e8102fca469c2bb19f7ce52f3b971d816f7fcedf25a05`) and committed locally. Neither commit is pushed. Stage 3, the onedir executable, is a candidate built from committed source and is awaiting review. It is not in `dist/`, not trusted, and not backed up. PROJECT-04 has not been started.**

The Author authorized the mathematical core after ChatGPT accepted the documentation checkpoint (archive `94c4ee1c9ed1e1ae970b24fa3cb36258f28a12a2fb7e74fb9d315eede4fbd317`). Stage 2 was later accepted and committed. This record now also covers that container and the stage 3 candidate. PROJECT-04 has not been started.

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

No executable, no backup, and no change to PROJECT-01, PROJECT-02, the three infrastructure packages, the trusted records, or the published README. The published README still says PROJECT-03 has not been started; that sentence belongs to commit `5bf54626dbfc9e1fb97020c75bb004d5e7beb782`.

## 6. Accepted core fingerprint

Stage 1 was committed before this stage was written. The commit is `d76b9d2e69b0552e2f33a80777ffe0d6aae7675b`, parent `5bf54626dbfc9e1fb97020c75bb004d5e7beb782`. It is local only.

`core.py` is SHA-256 `2aa598d0a50d98f7e2a2f6ef61b0ff37590472e842b4499fced850a2412ddc1e`. That is the file ChatGPT accepted in archive `4193ee516fc8aa680a0fb716c45875d8d81122268a020f54e8ba616961ee6955`. Stage 2 does not change it.

## 7. Stage 2

The container is two independent transcriptions of README §G.5.3. The frozen sorter approves them and sorts every request and result. The command is `merge`.

`adapter.lattices_from_fitted` reads `.lattice` from two `Fitted` results and refuses a different mode or an unconstrained fit. The core still refuses a `Fitted` value directly.

Readings R-1 through R-6 are in `container/rules_source.py`. The two points that the rule language cannot express are checked by the command: the two lattice names are distinct and name the two rows (P03.E1), and the union is omitted unless the cycle exists and a supplied start is shared.

Trusted container digests, recorded after S.OP.CHECK passed:

- rules `42bd301b6f189b69d78e557169b47c06d747c12bf252b742c26763bc4a9cf18d`
- reference `bc6713492dcb7fff598fe1c85b4bf8a58005b47dd02e9cd38c9d7c5584a8c59a`

## 8. Contract corrections, accepted with stage 2

ChatGPT's review of archive `a299b3be496c07658c0461d0a040f5616388b1d9fff5b63313cc15c795207f10` accepted the mathematics and named two command defects. `core.py` was not changed. Archive `3b8163f650a214214c2e8102fca469c2bb19f7ce52f3b971d816f7fcedf25a05` then accepted the corrections, including the shared-source case.

- **Sources.** A request lattice's SourceRef is copied onto every result row derived from that lattice. The source document, run, table and key stay the original upstream or fixture identity. They are not rewritten to the request. A lattice with no SourceRef adds none (§G.1.4, §G.5.3). When both lattices cite the same original source and role, a shared result row keeps that relationship once. If the origin or source run disagrees, the command reports the conflict and does not choose one copy.
- **Diagnostics.** P03.E1 is still exit 2, and it now writes the problems CSV beside the error document, by the same path PROJECT-02 uses (§G.1.6).

## 9. Stage 3 candidate

The packaging loads PROJECT-01's accepted build and backup tools as separate module objects and gives them PROJECT-03's names. PROJECT-01, PROJECT-02, the frozen sorter, and `core.py` are unchanged. The executable is onedir, interface `0.2.0`, artifact `1.0.0`, built from the stage-3 commit's stored blobs with the pinned environment. It is staged for review and is not a trusted release. No permanent backup has been made. The digest is recorded with the review evidence after the build.
