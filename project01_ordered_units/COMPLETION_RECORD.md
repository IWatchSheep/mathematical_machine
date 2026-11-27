# PROJECT-01 — Completion Record

**Review decision:** **ACCEPTED** as version 1.0.0. The mathematical core was accepted by ChatGPT in round 1, and the round-2 verification improvements (§7) were accepted in ChatGPT's next review.
**Authorized commit ID:** the commit that publishes this version, with the Author's authorization (2026-11-27). It is recorded in the git history of this file; a commit cannot contain its own ID.
**Date:** 2026-11-27 · **Implemented by:** Claude (Opus 5.5) · **Reviewed by:** ChatGPT

## 1. Project and source

- **Project:** PROJECT-01, Ordered units and partitions (README §C).
- **Source theorems:** 05 Def. 1.1 (unit chain), Bijection 2.1 (cuts ↔ compositions ↔ subsets, $2^{N-1}$), Bijection 3.1 (equal partitions ↔ divisors, $\tau(N)$), Def. 3.2 (refinement, join, meet), Prop. 3.3 (refinement = divisibility), with the 05a P2 order convention (inclusion; anti-isomorphism by block length, isomorphism by block count). Summary in 06 §§1, 8.
- **Assumptions:** $N$ is a positive integer; units are abstract, with no attached meaning.
- **Dependencies:** none (README roadmap). Python standard library only.

## 2. Approved interface

See `INTERFACE.md`. ChatGPT's round-1 review found the interface and implementation mathematically correct. Engineering decisions E1–E6 (input types, duplicate cuts, empty composition) are documented there. They are not mathematical results.

## 3. Implemented files

| File | Purpose | Changed in round 2? |
|---|---|---|
| `core.py` | implementation | **no** |
| `__init__.py` | public exports | no |
| `demo.py` | standalone demonstration | no |
| `reliability_check.py` | repeated fresh-process runs with a result fingerprint | **yes** (§7) |
| `tests/test_project01.py` | 25 tests (hand examples, exhaustive N = 1..8, invalid input) | no |
| `tests/test_reliability_check.py` | 4 tests of the reliability helpers | **new** |
| `INTERFACE.md` | interface documentation | commands section only |
| `COMPLETION_RECORD.md` | this record | yes |
| `evidence/round1/*.txt` | raw outputs of round 1, including the failed run | moved, not edited |
| `evidence/round2/*.txt` | raw outputs of round 2 | new |

## 4. Tests and independent oracles

The oracles are written in the test file without calling the code under test:

| Requirement | Test | Independent oracle |
|---|---|---|
| Enumerate every cut subset, N = 1..8 | `test_cut_enumeration_matches_oracle` | `itertools.combinations` by size (code uses bit masks) |
| Enumerate compositions independently | `test_bijection_cuts_compositions` | recursion on the first part |
| Bijection cuts ↔ compositions | same | image of all cut sets is injective and equals the oracle set |
| Both round trips | `test_round_trips` | cuts→comp→cuts and comp→cuts→comp for every object; block lengths also checked against a unit-walking oracle |
| Positivity, total length | `test_positivity_and_total_length` | direct checks; block count = cuts + 1 |
| $2^{N-1}$ | `test_partition_count` | formula vs both enumerations |
| Equal partitions vs divisors | `test_equal_partitions_against_divisors` | **hand-written** divisor table for 1..8; brute-force all-equal compositions |
| Refinement | `test_refinement_against_block_oracle` | every ordered pair: "each coarser block is a sum of consecutive finer blocks" |
| Join / meet | `test_join_and_meet_by_brute_force_lattice_search` | N = 1..6: least common refinement and greatest common coarsening found by searching all partitions; each exists uniquely and equals ∪ / ∩ |
| Prop. 3.3, 05a P2 | `test_prop_3_3_refinement_equals_divisibility` | $K_d\supseteq K_e \iff d\mid e$; block counts $b\mid b'$ |
| Hand examples | `TestHandExamples` | N = 6, K = {2,4} → (2,2,2); all 8 partitions of 4 listed by hand; N = 1; (1,2,1) valid but unequal; 06 §8 example $K_4\cup K_3$ on [12] → [3,1,2,2,1,3], meet empty |
| Invalid input | `TestInvalidInput` (10 tests) | nonpositive N; wrong types (float, Fraction, str, bool, None); out-of-range cuts; duplicate cuts; bad containers; empty/zero/negative parts; wrong sum; non-divisor block length; mismatched N; immutability |
| Reliability helpers | `tests/test_reliability_check.py` | run count: default, valid, and rejection of 0, negatives, non-integers, extra arguments; SHA-256 format: reference accepted; wrong length, uppercase, non-hex, non-string rejected |

## 5. Environment and exact commands

- **Claude:** Windows 11 Pro (10.0.26300). **Three interpreter configurations of the same release, CPython 3.15.2.** These are not three different Python versions:
  1. the project virtual environment (`.venv`, no packages beyond pip);
  2. the system installation (`python.exe`);
  3. the system free-threaded build (`python3.15t.exe`).
- **ChatGPT (independent):** Linux, CPython 3.13.5.
- All commands run from the repository root:

```
.venv\Scripts\python.exe -m unittest discover -s project01_ordered_units/tests -t . -v
.venv\Scripts\python.exe -m project01_ordered_units.demo
.venv\Scripts\python.exe -m project01_ordered_units.reliability_check 5
"C:\Program Files\Python315\python.exe"      -m project01_ordered_units.reliability_check 3
"C:\Program Files\Python315\python3.15t.exe" -m project01_ordered_units.reliability_check 3
.venv\Scripts\python.exe -m project01_ordered_units.reliability_check 1
.venv\Scripts\python.exe -m project01_ordered_units.reliability_check 0     (and -1, abc, 2.5)
```

Negative control (round 2, run 7): the reference fingerprint is replaced in-process by `"0"*64` and `main(["2"])` is called. It must return 1 (FAIL).

## 6. Expected and actual results

**Round 1** (`evidence/round1/`; core as reviewed by ChatGPT)

| Run | Evidence file | Expected | Actual |
|---|---|---|---|
| 0 | `run0_failed_test_bug.txt` | 25 tests pass | **FAILED (failures=36)**, see §8 |
| 1 | `run1_tests_venv.txt` | 25 tests OK | Ran 25 tests, OK |
| 2 | `run2_reliability_venv.txt` | 5 fresh runs, one fingerprint | PASS |
| 3 | `run3_reliability_system315.txt` | 3 runs, same fingerprint | PASS |
| 4 | `run4_reliability_system315t.txt` | 3 runs, same fingerprint | PASS |
| 5 | `run5_demo_output.txt` | $2^{N-1}$ = 1,2,4,…,128; τ = 1,2,2,3,2,4,2,4 | as expected |
| ChatGPT | (ChatGPT's review report) | independent Linux run | 25 tests passed in 0.352 s; demo passed; 3 fresh-process runs passed; **same fingerprint** |

**Round 2** (`evidence/round2/`; revised reliability script, core unchanged)

| Run | Evidence file | Expected | Actual |
|---|---|---|---|
| 1 | `r2_run1_tests_venv.txt` | 29 tests OK | Ran 29 tests, OK |
| 2 | `r2_run2_reliability_venv.txt` | PASS, 5 consistent runs matching reference | PASS (5 consistent runs, matching reference) |
| 3 | `r2_run3_reliability_system_cpython3152.txt` | PASS, 3 runs | PASS (3 consistent runs, matching reference) |
| 4 | `r2_run4_reliability_freethreaded_cpython3152.txt` | PASS, 3 runs | PASS (3 consistent runs, matching reference) |
| 5 | `r2_run5_single_run.txt` | single run reported as such | SINGLE RUN PASSED (no repeated-run consistency evidence) |
| 6 | `r2_run6_invalid_run_counts.txt` | 0, −1, abc, 2.5 refused, rc = 2 | all refused, rc = 2 |
| 7 | `r2_run7_negative_control_wrong_reference.txt` | FAIL, rc = 1 | FAIL, rc = 1 |
| 8 | `r2_run8_demo_output.txt` | identical to round 1 | identical |

**Reference fingerprint:** `f62d9083be9d3d64626b3e42b57dda72587d4dfada3771ca0d71a930b1c3099d`. It hashes every output for N = 1..12: compositions, round trips, equal-block classification, counts and divisors, plus refinement, join and meet on up to 64×64 pairs of cut sets. It was obtained independently on Windows (CPython 3.15.2, three configurations) and Linux (CPython 3.13.5, ChatGPT). The reference is valid only for the fingerprint code exactly as written in `reliability_check.py`.

**Runtime reliability:** no crash, test failure or fingerprint difference occurred in any round on any configuration. The component uses only integer arithmetic. This cross-platform agreement is evidence of reproducibility. **It does not establish that the earlier computer reliability problem is resolved**, and no hardware root cause is inferred (README §B).

## 7. Round-2 localized verification improvements (requested by ChatGPT)

| # | Request | Done |
|---|---|---|
| 1 | Reject zero and negative run counts; distinguish one run from repeated-run consistency | `parse_runs` refuses 0, negatives, non-integers and extra arguments (exit code 2). One run reports "SINGLE RUN PASSED … no repeated-run consistency evidence"; ≥ 2 runs report "PASS (n consistent runs …)". |
| 2 | Validate fingerprint format | `is_sha256_hex`: exactly 64 lowercase hex characters, otherwise MALFORMED → FAIL. |
| 3 | Compare against the reference fingerprint as well as between runs | `REFERENCE_FINGERPRINT` constant; every run is compared to it; negative control shows a mismatch fails. |
| 4 | Clarify interpreter configurations | §5: three configurations of CPython 3.15.2, not three releases. |
| 5 | Preserve limitations of exhaustive verification | §9, unchanged. |

`core.py` and `tests/test_project01.py` were not changed in round 2.

## 8. Failures and corrections

- **Round 1, run 0: test bug, not code bug.** The block-count half of `test_prop_3_3_refinement_equals_divisibility` expected `b % b2 == 0`. 05a P2 says $K_{N/b}\subseteq K_{N/b'}\iff b\mid b'$. With `refines(n, ke, kd)` asking whether $K_d\subseteq K_e$, the correct expectation is `b2 % b == 0`. The block-length half of the same test passed throughout, and the code was not changed. The 36 failures are exactly the divisor pairs (N = 1..8) where the reversed condition differs; a separate count confirmed 36. The test was corrected; the failed output is kept. ChatGPT's review confirmed the explanation.
- **Round 1, evidence privacy:** the first reliability logs printed the full interpreter path. The script now prints only the file name, and the local repository path in the run-0 traceback was replaced by `<repo>`. No result changed.
- **Round 2, evidence filing:** a first attempt to move the round-1 logs into `evidence/round1/` silently did nothing, because `git mv` on untracked files exits without error. The files were then moved with `mv`. Their contents were not edited.

## 9. Unresolved limitations

- **Exhaustive verification covers N = 1..8** for enumeration, bijection, round trips, counts, equal partitions and refinement. **The brute-force join/meet lattice search covers N = 1..6.** Larger N are covered only by the proofs in 05 and by the N = 12 regression example. The fingerprint covers N = 1..12 but checks only consistency, not correctness.
- `all_cut_sets(n)` produces $2^{N-1}$ items, so it is practical only for small N. The other functions run in time roughly proportional to N.
- `divisors` uses trial division up to N. It is fine for the small N in scope; PROJECT-06 may need something faster.
- `join` is the boundary union among *all* partitions. It is deliberately not the uniform merger (that is M1, PROJECT-03).
- Passing tests confirm that the code matches the stated definitions. They do not validate any musical or narrative claim (06 §13).

## 10. Dependency versions

None. Python standard library only (CPython 3.15.2 on Windows; also run by ChatGPT on CPython 3.13.5).
