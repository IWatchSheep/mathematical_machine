# PROJECT-02 — Completion Record

**Status: STAGE 1 (the mathematical core) ACCEPTED (ChatGPT, full stage-1 approval, 2026-11-28; §6), committed with the Author's authorization. Stages 2 and 3 in progress.** Authorized by the Author on 2026-11-28, after PROJECT-01 1.1.0's full acceptance. Implemented by Claude (Opus 5.5); reviewed by ChatGPT.

**Plan** (each stage reviewed before the next):
1. the mathematical core with independent acceptance tests (this record);
2. the production container (the rule document plus an independently transcribed reference from §G.5.2) and the CLI `fit-rows`, `fit-set`, `skeleton`, with P02.E1's key and phase checks;
3. the onedir executable, its records, the two backups and the restore test, reusing PROJECT-01's accepted procedures.

## 1. Project and source

- **Project:** PROJECT-02, Independent uniform column fitting (README §C): Stage A, Statements 16, 28, 29.
- **Sources:** README §G.5.2 (authoritative), §F.3, §F.5.2 M-A1 … M-A4, §F.5.3 N-2, N-3, §G.7.2 A; study 02 Defs. 7, 9–11, Props. 1–3, Cor. 2.1, Remark 2.3, CE 3.1; 02a K1; 06 §3.
- **Dependency:** PROJECT-01 1.0.0, only `SegmentedChain`, for the skeleton (AR-12). The fitting does not use PROJECT-01.

## 2. Implemented files

| File | Purpose |
|---|---|
| `core.py` | the objects and functions of INTERFACE §1–§2 |
| `__init__.py`, `demo.py` | exports; the fixture-M demonstration |
| `tests/test_core.py` | 28 tests: hand-stated examples, errors, non-existence, exhaustive checks |
| `evidence/` | every run, the mutation check, the protected baseline |
| `INTERFACE.md`, `COMPLETION_RECORD.md` | interface 1.0.0 candidate, this record |
| root `.gitattributes` | LF for PROJECT-02's Python files, set before any of them was written |

## 3. Verification

**Hand-stated results** (README values, not program output):

| ID | Checked |
|---|---|
| M-A1 | G-boundaries {0, 2, 4} and {4, 11/2, 7, 17/2, 10} |
| M-A2 | row2 G: g = 2, φ = 0; row3 G: g = 3/2, φ = 1 |
| M-A3 | S: 1/2 and 1/2; g^G/g^S = 4 and 3 |
| §G.7.2 A | the four rows exactly: boundaries, width, offset, native indices, multiples |
| M-A4 | row2 (1, 1) on [2]; row3 (1, 1, 1, 1) on [4], all `group` |
| §G.5.2 C | [0, 2], [4, 6] → (1, 1, 1) on [3]: group, gap, group |
| AR-18 | [0, 2], [3, 5] → width 1, (2, 1, 2) |
| CE 3.1 | g^G = 4, g^S = 1/2 |
| M′ | G unchanged (2); S width 1/4 |
| 06 §3 | {1/2, 7/2, 13/2} → width 3, offset 1/2 |
| N-2, P02.N1 | empty and singleton sets → `Unconstrained`, reason "fewer than 2 boundary points"; valid rows are never unconstrained |
| N-3, P02.E3 | float, Decimal, string, bool, None → `UnsupportedInput` |
| P02.E1 | end = start, end < start, no groups, an empty group, overlapping, out-of-order and contained groups → `ValueError` |
| P02.E2 | not strictly increasing points, including a repeat after a valid gap → `ValueError` |

**Exhaustive checks against independent oracles:**

| Check | Scope | Oracle |
|---|---|---|
| coarsest width (Cor. 2.1), V3, V4 (gcd of multiples = 1), V6 (0 ≤ φ < w) | all 1 079 subsets of size 2, 3, 4 of {k/6 : 0 ≤ k ≤ 12} | scaling by the **product** of denominators, then the largest common divisor of the integer gaps found by **enumeration** |
| the fitting widths are exactly g/n | w = g·p/q, 1 ≤ p, q ≤ 6, on a sample of the sets | direct membership: every (b − b₀)/w an integer |
| translation and scaling | shifts −7/3, 5/4, 3 and factors 3/2, 1/5, 4 | width unchanged or scaled; offset shifted mod the width |
| V2 (B^G ⊆ B^S), V5 (g^G/g^S a positive integer), V7, both widths against the oracle | all 497 rows of 1 or 2 groups with 1 or 2 sounds (including overlapping sounds) from a grid of halves on [0, 3] | the count is checked by an independent weighted formula (91 + 406) |
| V8 skeleton: lengths, chronological order, group indices, no two adjacent gap blocks, Σ = n | the same 497 rows | an independent walk along the spans in u |

**Mutation check:**
- Run 1: 26 mutants, **23 caught** (`mutation_run1.csv`). Three survived, each a real gap in the tests:
  - (12) a repeated point after a valid gap was accepted; my cases all failed for other reasons;
  - (23) an off-lattice point passed to `native_indices` or `gaps` was never tested;
  - (26) the reason text was compared with the imported constant, which changes with the code, instead of the README's literal text.
- Tests were added for all three. Run 2: **26/26 caught** (`mutation_run2.csv`).
- Mathematically equivalent changes are not listed, because no test can distinguish them (for example, gaps measured from the first point instead of between neighbours).

**Runs** (Windows 11, CPython 3.15.2):

| Run | Result |
|---|---|
| `run0_core_tests_first_run.txt` | 27 tests, **1 failure**: a test bug (below) |
| `run3_tests_venv.txt`, `run4_tests_system_cpython3152.txt`, `run5_tests_freethreaded_cpython3152.txt` | 28/28 on each of the three interpreter configurations |
| `run6_demo_output.txt` | the demonstration reproduces §G.7.2 A |
| `run7_regression_*.txt` | INFRA-01 59/59; INFRA-02 69 (4 skipped, symbolic links); INFRA-03 243/243; tools 5/5; PROJECT-01 109 run, 0 failures (17 executable tests skipped without the environment variables) |
| `run8_protected_baseline.txt` | INFRA-01, INFRA-02, INFRA-03, PROJECT-01 and tools unchanged against `d0cb00c`; sorter fingerprint `e24a99c1…5dd7` = frozen; PROJECT-01's accepted manifest `e0436267…5427` unchanged |

## 4. Failures and corrections

- **`run0`: a test bug, no code bug.** The row-enumeration test asserted "more than 500 rows", a guessed threshold; the enumeration yields 497. The guess was replaced by an exact count derived independently (91 one-group rows + 406 two-group rows).
- **Mutation run 1:** three missing tests (§3), added; no code change.

## 4a. Review round 1 (ChatGPT): P02-R1

**Decisions:** the mathematical algorithms, E2 (the row representation), exact arithmetic and the skeleton construction **accepted**; the frozen sorter's approval retained. ChatGPT also ran independent experiments (1 573 boundary sets of 2 to 5 points, including negative coordinates; 300 random rows of 1 to 6 groups, seed 20261128): all passed.

**P02-R1, a public internal helper:** `fit_points` had an unchecked precondition (strictly increasing points) but was exported, so `fit_points((2, 1))` returned a lattice. **Correction:** renamed `_fit_points` and removed from `__all__`; the validated `fit_set` stays the public operation for supplied sets; the algorithm is unchanged. E7 and the interface table now say that `fit(row, mode)` requires G or S, that `fit_set`'s default GIVEN is a Python convenience only, and that the wire `BoundarySet` must state its mode explicitly. **Tests added:** the helper is not exported, no exported name is private, the exported names are exactly the documented ones, and descending points are refused through the package.

## 5. Limitations

- Irrational boundaries cannot be represented, so "no exact fit" (02 Cor. 2.2) is documented, not tested (§F.2.2).
- Approximate fit is out of scope (02 §4.2, an open problem).
- The width found is the exact coarsest one; whether it is musically meaningful is a separate question (02 Remark 2.4).
- Exhaustiveness: sets of 2 to 4 points on a grid of sixths in [0, 2]; rows of up to 2 groups of up to 2 sounds on a grid of halves in [0, 3]. Larger cases rest on the proofs in 02 and the hand examples.
- Key-gap and phase checks of P02.E1 belong to stage 2 (the CLI).

## 6. Stage-1 acceptance and the protected core fingerprint

**ChatGPT: FULL STAGE-1 APPROVAL** (review archive `545108d2…68fa`): the derived group-span representation, the rational gcd and coarsest exact fit, the canonical offsets, the exact native index, the separate G and S modes, the non-existence results, the refusal of malformed input, the chronological group and gap skeletons, the reuse of PROJECT-01, and correction P02-R1 (verified by an AST comparison: the algorithm is unchanged). ChatGPT's independent experiments passed again: 1 573 boundary sets, 300 random rows (seed 20261128), and the regression of all six suites (515 executed, 498 passed, 0 failures).

**Protected during stages 2 and 3** (SHA-256 of the stored LF bytes; the combined value is the SHA-256 of the `path:sha256` lines, as for PROJECT-01):

| File | SHA-256 |
|---|---|
| `project02_uniform_fitting/__init__.py` | `2a3d6bfa5a9c2c6b92fd6c1e5b71fa781904f8888fa9047cdd93b4d42303bdb9` |
| `project02_uniform_fitting/core.py` | `a190935af608b0c629fc532f1c3e1ee17ee2d6eb15702d556dee1f1835669490` |
| `project02_uniform_fitting/demo.py` | `c6687ec4c7372f3be082f3a26e01bff5df8eaee5a3b1ceb42200b2d9b218df3b` |
| `project02_uniform_fitting/tests/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `project02_uniform_fitting/tests/test_core.py` | `afd923b5dad91c0d638ab9dd0d17ab60633ff5367f690b6124cbbc269c7ed2b5` |
| **combined (accepted stage-1 core)** | **`2a92e8f711db5582c6f596a935b8fcb920864ed1fef6973e355caa59767f386f`** |

The accepted core is not modified for CLI convenience; a genuine change would be a reviewed change with a new fingerprint.
