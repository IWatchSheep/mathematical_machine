# PROJECT-01 — Interface: Ordered units and partitions

**Interface version:** 1.1.0. 1.1.0 adds the command-line program and its executable (§6–§9). The Python interface of §1–§5 is unchanged from 1.0.0, and so are `core.py` and its 29 accepted tests.
**Status:** 1.0.0 accepted (ChatGPT review, rounds 1 and 2) and published with the Author's authorization. **1.1.0: source fully approved (ChatGPT, review round 4) and published in commit `62f7292`. The executable built from it (artifact manifest `e0436267…5427`, trusted records index `e5b42e21…113a`) is preserved, backed up twice and restore-tested. FULL ACCEPTANCE (ChatGPT's final independent review, 2026-11-28): complete, accepted and frozen.**
**Source:** README embedded study, 05 Def. 1.1, Bijection 2.1, Bijection 3.1, Def. 3.2, Prop. 3.3; 05a P2 (order convention); 06 §§1, 8.
**Language:** Python 3 standard library only. Integers only, with no floating point.

Import from the repository root:

```python
from project01_ordered_units import SegmentedChain, cuts_to_composition, ...
```

## 1. Mathematical objects

| Object | Meaning | Python representation |
|---|---|---|
| Unit chain $[N]$ | units $1..N$ in order, $N\ge1$ | positive `int` `n` |
| Cut set $K$ | $K\subseteq\{1,\dots,N-1\}$; cut $k$ lies between units $k$ and $k+1$ | input: list/tuple/set/frozenset of `int`; output: strictly increasing `tuple` |
| Composition | positive integers $(c_1,\dots,c_J)$ summing to $N$ (block lengths, in order) | input: list/tuple of `int`; output: `tuple` |
| Segmented chain $(N,K)$ | a chain with its cuts | `SegmentedChain(n, cuts)`: frozen, hashable |
| Equal partition $K_d$ | all blocks of length $d$, where $d\mid N$ | `equal_partition_cuts(n, d)` |
| Refinement | $(N,K)$ refines $(N,K')$ iff $K'\subseteq K$ (more cuts = finer; reflexive) | `refines(n, finer, coarser)` |

## 2. Functions

| Function | Returns | Raises |
|---|---|---|
| `validate_n(n)` | `n` | `TypeError` if not `int` (bool, float, Fraction refused); `ValueError` if `n < 1` |
| `validate_cuts(n, cuts)` | canonical sorted tuple | see §3 |
| `validate_composition(c, n=None)` | tuple of parts | see §3; `ValueError` if `n` given and the sum differs |
| `cuts_to_composition(n, cuts)` | block lengths (consecutive differences of $0,K,N$) | as `validate_cuts` |
| `composition_to_cuts(c)` | `(N, cuts)`: $N=\sum c_j$, cuts = proper partial sums | as `validate_composition` |
| `is_equal_partition(n, cuts)` | `True` iff all blocks are equal | as `validate_cuts` |
| `equal_block_length(n, cuts)` | common block length `d`, or `None` if the partition is unequal | as `validate_cuts` |
| `equal_partition_cuts(n, d)` | $K_d=\{d,2d,\dots\}\cap\{1..N-1\}$ | `ValueError` unless $d\ge1$ and $d\mid N$; `TypeError` if `d` is not an int |
| `equal_partitions(n)` | tuple of `SegmentedChain`, one per divisor, ascending block length | as `validate_n` |
| `divisors(n)` | divisors of $N$, ascending | as `validate_n` |
| `refines(n, finer, coarser)` | `True` iff `coarser` ⊆ `finer` | as `validate_cuts` |
| `join(n, a, b)` | $a\cup b$: coarsest common refinement (among **all** partitions; it need not be uniform) | as `validate_cuts` |
| `meet(n, a, b)` | $a\cap b$: finest common coarsening | as `validate_cuts` |
| `all_cut_sets(n)` | generator over all $2^{N-1}$ cut sets | as `validate_n` |
| `count_partitions(n)` | $2^{N-1}$ | as `validate_n` |
| `count_equal_partitions(n)` | $\tau(N)$ | as `validate_n` |

`SegmentedChain` has fields `n`, `cuts`; properties `composition`, `block_count`; methods `from_composition(c)` (class method), `is_equal()`, `block_length()`, `refines(other)`, `join(other)`, `meet(other)`. Methods comparing two chains raise `ValueError` if their `N` differ and `TypeError` if `other` is not a `SegmentedChain`.

## 3. Input rules (engineering decisions, not mathematics)

| # | Decision | Reason |
|---|---|---|
| E1 | Cut sets may be `list`, `tuple`, `set` or `frozenset`. Strings, bytes, dicts, ranges, generators and other iterables raise `TypeError`. | Malformed input is never silently reinterpreted. |
| E2 | Compositions must be `list` or `tuple`. A `set` raises `TypeError`. | Compositions are ordered; a set loses order and repeated parts. |
| E3 | Integers must be `int`, not `bool`. `6.0`, `Fraction(6)` and `"6"` raise `TypeError` even when numerically integral. | Exact integer semantics; `True == 1` in Python would otherwise pass silently. |
| E4 | **Duplicate cuts raise `ValueError`.** Element order is ignored, and output is always sorted. | A cut set is a set: a repeat signals an input error, so it is reported, not merged. |
| E5 | The empty composition raises `ValueError`; parts must be ≥ 1. | It sums to 0, which is not a positive N. |
| E6 | Cuts must lie in 1..N−1. For N = 1 the only cut set is empty. | Def. 1.1: internal cut positions only. |

## 4. What this component does not do

No sound, music, story or meaning is attached to units or cuts. No widths, durations, offsets or rational coordinates (PROJECT-02). No merger M1/M2 (PROJECT-03). `join` is the plain boundary union, which 06 §8 shows is *not* the uniform merger. No shape classification (PROJECT-05). No arithmetic beyond divisors (PROJECT-06).

## 5. Commands (from the repository root)

```
python -m unittest discover -s project01_ordered_units/tests -t . -v
python -m project01_ordered_units.demo
python -m project01_ordered_units.reliability_check 5
```

`reliability_check [runs]`: `runs` must be a positive integer (default 5). Anything else exits with code 2. Each run executes the full test suite and computes a SHA-256 result fingerprint in fresh processes. The check fails (exit 1) on any test failure, malformed fingerprint, mismatch with `REFERENCE_FINGERPRINT`, or difference between runs. One run is reported as a single successful run, not as consistency evidence.

## 6. The command-line program (1.1.0; README §G.5.1, §G.4.3)

```
python -m project01_ordered_units.cli <command> --input <file> --output <file>     (source; artifact version "source")
project01_v1.1.0.exe <command> --input <file> --output <file>                     (the executable; artifact version 1.1.0)
```

| Command | Request bundle | Result bundle | Core functions used |
|---|---|---|---|
| `describe` | `DescribeRequest`: `chains` (Chain) and/or `compositions` (Composition) | `DescribeResult`: `chains`, `blocks`, `properties` | `validate_cuts`, `composition_to_cuts`, `SegmentedChain` |
| `equal-partitions` | `EqualPartitionsRequest`: `n`, `d` (optional) | `EqualPartitionsResult`: `chains`, `blocks`, `properties` | `divisors`, `equal_partition_cuts` |
| `refine` | `RefineRequest`: `chains`, `pairs` (ChainPair) | `RefineResult`: `refinements` | `refines` |
| `join-meet` | `JoinMeetRequest`: `chains`, `pairs` | `JoinMeetResult`: `chains` (input, join and meet chains), `joinmeet` | `join`, `meet` |
| `count` | `CountRequest`: `n` | `CountResult`: `counts` (table `Count`, finding F-2) | `count_partitions`, `count_equal_partitions` |

**Documents.** Requests and results are `machine-exchange` documents of schema **`project01.io` 1.0.0**, whose registry is **generated** by INFRA-03 from the container (no schema is hand-written). Results are canonical, carry provenance (component `P01`, interface `1.1.0`, the artifact version, and the SHA-256 of the input as `input`), and their rows are in canonical key order. A request need not be canonical.

**Three responsibilities, none duplicated:**

| Part | What it does here |
|---|---|
| **container** (`container/project01_rules.json`, `container/project01_reference.json`) | the accepted PROJECT-01 transcription, **byte-identical** to `machine_sorter/evidence/p01_rules.json` and `p01_reference.json` (SHA-256 `cb315d04…8534` and `bbd46231…0d09`, the trusted digests in `cli.py`). Approved at every start with INFRA-03 `approve_rules` (digests checked before reading, then S.OP.CHECK). It holds only the production rule set `project01.io`; test-only rule sets stay in `machine_sorter/tests` |
| **frozen sorter** (INFRA-03, unchanged) | the generated schema reads the request (INFRA-01 strict JSON, then the value rules: POS, NAT, ID, `S.C.strictly-increasing`, `S.C.nonempty-list`); **SORT** checks the request as a fixture-written input section (keys, duplicates, foreign keys, the `block_length` condition, cardinality); before writing, the result must pass **TAG → SORT unchanged** as an output section (S.V2), exactly as STORE will later require |
| **core** (`core.py`, unchanged) | every calculation |

## 7. Input conditions checked by the program (category E)

These cannot be expressed in the rule language, so the program checks them after SORT. Each refusal is **P01.E1**: `InputError` / `schema`, located at the JSON path of the row **at its original position in the request** (finding P01-R1). SORT returns rows in key order, so the program finds each row's original index again by its primary key; the result stays in canonical order.

| Condition | Location |
|---|---|
| every cut lies in 1 … n−1 (`core.validate_cuts`) | `$.payload.<field>[i].cuts` |
| `d` divides `n` | `$.payload.d` |
| the two chains of a pair have the same `n` | `$.payload.pairs[i]` |
| `describe` has **exactly one** of `chains` and `compositions` (E8) | `$.payload` |
| the generated identities `<pair_id>.join` and `<pair_id>.meet` are at most 64 characters and not already used | `$.payload.pairs[i].pair_id` |
| the request bundle is the command's (`count` needs a `CountRequest`) | `$.payload.type` |

**Engineering decisions of 1.1.0** (reviewable; none changes the mathematics):

| # | Decision | Reason |
|---|---|---|
| E7 | `n`, and the sum of a composition's parts, are at most **10 000**; a larger value is `UnsupportedInput` (exit 2) | 2^(n−1) must stay inside INFRA-01's integer limit (4300 digits; 2^9999 has 3010), and results stay small. A limit is never reported as a mathematical result |
| E8 | `describe` accepts **exactly one** input form: `chains` or `compositions`, never both and never neither | revised in ChatGPT's 1.1.0 review: the earlier PROJECT-01 container review established "Chain **or** Composition, exactly one". The first candidate accepted both, which silently replaced that decision. The rule language cannot say "exactly one of two optional fields", so the program checks it (no container or sorter change). Combined requests would need the Author's explicit authorization |
| E9 | `equal-partitions` names its chains `d<d>` (`d1`, `d2`, `d3`, `d6` for n = 6); `join-meet` names its new chains `<pair_id>.join` and `<pair_id>.meet` | §G.5.1 needs chain identities in the result but does not name them |
| E10 | `join-meet` lists every input chain, plus one join and one meet chain per pair, even when a join or meet equals an input chain | §G.5.1: "the input, join and meet chains"; each `JoinMeet` row then points to its own two rows |
| E11 | The results carry no `SourceRef` rows | PROJECT-01 runs alone: its requests are local fixtures, so no row is copied from another document |

"Sum mismatch" (§G.5.1 F) cannot occur in these requests: a composition carries no `n` of its own, so its `n` *is* its sum.

## 8. Exit codes and error documents (README §F.2.6 E-C)

| Exit | Meaning | Written |
|---|---|---|
| 0 | a result | the result document |
| 2 | the input is refused: P01.E1 (above, and the schema and SORT refusals), P01.E2 (any INFRA-01 refusal), E7, a usage error, or an unreadable input file | an INFRA-01 error document, and `<output>.problems.csv` (header `role,kind,line,column,path,text,message`; row 1 is the rejection). For SORT refusals there is one row per rejection, with the table, key and column in `text`. A usage error writes nothing (there may be no output path) and prints the usage to stderr |
| 1 | an internal failure: the container is not the approved one, a computed result fails its SORT self-check, or any unexpected exception | an error document if possible (`InternalError` / `internal`) |

Every output (result, error document, CSV) is written to a unique temporary file in the output folder and then renamed.

## 9. The executable (README §F.2.6)

- Built with **PyInstaller 6.22.3** on **CPython 3.15.2** (64-bit) in a separate build environment pinned with hashes (`packaging/requirements-build.txt`), by `packaging/build_exe.py`. The entry `packaging/exe_entry.py` only calls `cli.main` with artifact version `1.1.0`.
- The build works from a **snapshot** of the four packages (tests and evidence excluded) **and the entry script, all from one source**: the working tree, or a selected commit's stored blobs (`git cat-file`, each checked against its git object id; not `git archive`, which applies the local line-ending conversion). The entry is inside the source fingerprint (P01-R2). It refuses to build unless the snapshot's sorter has the frozen fingerprint, the container files have the trusted digests, the build environment has exactly the pinned packages, and, for a commit build, the running `build_exe.py` and `requirements-build.txt` are byte-identical to that commit's.
- **Backups:** `packaging/backup_artifact.py` (`index`, `backup`, `verify`). A release's evidence records must satisfy a fixed contract: source commit, build record, build environment and dependencies, verification results, container fingerprints and frozen sorter fingerprint, as seven required non-empty files, plus optional `supporting` files. `index` writes their canonical records index, tied to the artifact manifest's SHA-256, and refuses an incomplete collection. **The index's SHA-256 is trusted configuration, kept outside every backup** (finding P01-R4). `backup` copies into a new `<backup root>/project01/v<version>/` (an existing version is refused) only after the manifest, the index and the records check out, then verifies the copy. `verify` checks each copy against the same two trusted digests: every artifact file (INFRA-02 `verify_artifact`) and every record. A backup's own index is never trusted by itself. **A backup must be an independent copy** (P01-R4a): symbolic links, Windows junctions and other reparse points are refused on their original paths, never followed. This covers the index, the records folder and every record folder and file, using INFRA-02 `find_link`, `is_link_like` and `check_relative_path`. Hard-linked artifact files, manifests, indexes and records are refused as shared.
- **Recommended form: the folder build (`--onedir`).** Both forms were built and tested; see COMPLETION_RECORD §13. The artifact is `dist/project01/v1.1.0/project01_v1.1.0/` with `manifest.json` beside it (INFRA-02 artifact manifest: every file's size and SHA-256, `launcher` `native`). A new build is a new candidate, never the same artifact (E-A.5a).

```
python -m unittest discover -s project01_ordered_units/tests -t . -v
python project01_ordered_units/packaging/build_exe.py --mode onedir --label <new label> [--source <git revision>]
set P01_EXE_ARTIFACT=<release folder>/project01/v1.1.0       (then the executable tests run instead of being skipped)
python project01_ordered_units/evidence/v1.1.0/baseline_fingerprints.py <label>
python project01_ordered_units/evidence/v1.1.0/mutation_check.py <label>
```
