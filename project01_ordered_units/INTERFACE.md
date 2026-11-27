# PROJECT-01 — Interface: Ordered units and partitions

**Interface version:** 1.0.0
**Status:** accepted (ChatGPT review, rounds 1 and 2); published with the Author's authorization.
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
