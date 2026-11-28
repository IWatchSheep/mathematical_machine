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

---

# PROJECT-01 1.1.0 — the executable pattern (candidate, under review)

**Status (2026-11-28, current): FULL ACCEPTANCE: PROJECT-01 1.1.0 is complete, accepted and frozen (§27).** *History:* after review round 1 this read "corrected and resubmitted; not accepted, not committed, not backed up". ChatGPT's round-1 decision: protected infrastructure approval retained; the production container **accepted**; **onedir accepted**; E7, E9, E10, E11 accepted; E8 revised; P01-R1 … P01-R3 required (all done, §21). Authorized by the Author on 2026-11-28 (begin PROJECT-01 1.1.0). Requirements: README §F.0 steps 4–7, §F.2.6, §G.4.3, §G.5.1; ChatGPT's assignment (INFRA-03 publication acknowledgment, §4–§8). Implemented by Claude (Opus 5.5).

**Not yet done, by design:** full acceptance needs (1) ChatGPT's review of this candidate, (2) the Author's commit authorization, (3) the accepted executable rebuilt from that commit and moved into `dist/` (§15), and (4) the two backups at locations the Author chooses (§16). Until then no executable is declared accepted.

## 11. What 1.1.0 adds, and what it leaves unchanged

| File | Purpose |
|---|---|
| `cli.py` | the program: five commands; container approval; the category-E checks; exit codes |
| `container/project01_rules.json`, `container/project01_reference.json` | the plug-in container: **byte-identical** to the accepted transcription `machine_sorter/evidence/p01_rules.json` / `p01_reference.json` (SHA-256 `cb315d04…8534`, `bbd46231…0d09`) |
| `packaging/exe_entry.py`, `packaging/build_exe.py`, `packaging/requirements-build.txt` | the PyInstaller entry, the build script and the pinned, hashed build environment |
| `tests/expected.py` | acceptance examples with **hand-stated** expected results, and the refusal table |
| `tests/test_cli.py` | the source CLI: examples, P01.V1–V8 exhaustively with oracles that do not use `core.py`, P01.E1/E2, container identity |
| `tests/artifact_lab.py`, `tests/test_runner_store.py` | INFRA-02 runs, INFRA-03 STORE and LOAD, identities and tampering, for the source launcher **and** the two real executables |
| `evidence/v1.1.0/` | every run, the fingerprints before and after, the build records, the comparisons, the mutation check |
| `INTERFACE.md` | header 1.1.0 and §6–§9; §1–§5 unchanged |
| root `.gitattributes`, `.gitignore` | LF for PROJECT-01's Python files, `-text` for the container; `build/` and `dist/` ignored |

**Unchanged (fingerprints in §14):** `core.py`, `__init__.py`, `demo.py`, `reliability_check.py`, the 29 accepted tests (`test_project01.py` 25, `test_reliability_check.py` 4), INFRA-01, INFRA-02 and the frozen sorter. The sorter was **not** changed for the container: everything PROJECT-01 needs was already expressible in rule language 1.1.0, and the rest is category E in `cli.py` (INTERFACE §7).

## 12. Verification

### 12.1 Source program (`test_cli.py`)

| Requirement | How it is checked |
|---|---|
| acceptance examples X-DESC, X-DESC-C, X-DESC-UNSORTED, X-EQ, X-EQ-D, X-REF, X-JM, X-CNT, X-CNT-1, X-CNT-12 | the whole result payload equals the hand-stated one in `expected.py` (each derivation is written there) |
| P01.V1, V2, V3, V4 | `describe` of **every** cut set of n = 1 … 8, given as cuts and, in a second request, as compositions (510 chains): lengths sum to n and are positive; starts are 0 and cumulative; indices contiguous; both forms give the same cuts and the oracle's lengths; `is_equal` ⇔ all lengths equal, and then `block_length` ∣ n, otherwise absent |
| P01.V5 | `refine` of every ordered pair for n = 1 … 6 (1 365 pairs) against inclusion **and** a block-membership oracle |
| P01.V6 | `equal-partitions` for n = 1 … 30, then `refine` over every pair of its chains: K_d ⊇ K_e ⇔ d ∣ e |
| P01.V7 | `join-meet` of every ordered pair for n = 1 … 5: the join refines both and is refined by every common refinement; the meet dually (searched over all partitions) |
| P01.V8 | `count` for n = 1 … 12 against enumeration and an independent divisor count; and at n = 10 000: 2^9999 and τ = 25 |
| P01.E1 | 26 refusals (`expected.REFUSALS`), each with its exit code, category, kind and JSON location decided beforehand, including E8 (both forms) and six **unsorted** requests whose bad row is not first in key order (P01-R1); problems CSV row 1 is the rejection |
| P01-R1 | additionally, one bad row inserted at each of 4 positions among every ordering of 3 good rows (24 requests): the location is always the bad row's own original index |
| P01.E2 | 8 raw-JSON refusals (float, bool, string, duplicate key, NaN, unknown field, null, syntax) plus wrong schema version, invalid UTF-8, BOM, not a document |
| container | byte identity with the accepted transcription; only the production rule set; an altered rule or reference file is `NotApproved`; a wrong trusted digest is exit 1 |
| outputs | canonical; provenance; deterministic; request row order irrelevant; no temporary files left; every expected result passes TAG → SORT as an output section |
| internal failures | an exception is exit 1; a result that fails SORT is never written (exit 1) |

The oracles are independent of `core.py`: `itertools.combinations` for cut sets, a block-membership test for refinement, and divisor search by multiplication.

### 12.2 Runner and section store (`test_runner_store.py`)

The same cases run on three artifacts: the **source launcher** (always; also where no executable exists), the **onedir executable** and the **onefile executable** (`launcher` `native`, through `P01_EXE_ARTIFACT` / `P01_EXE_ONEFILE`).

| Requirement | Check |
|---|---|
| exact request, producing invocation, result | for each of the 8 examples: status `ok`; the result payload equals the hand-stated one; the sealed result row has the invocation's `run_id` and `command`, the request's SHA-256 and the output's SHA-256; provenance names P01, 1.1.0, the artifact version and the input |
| STORE and LOAD of real results | each result stored as an output section `project01.io/<ResultBundle>/<run_id>` (INFRA-03 `store_output`, unchanged); LOAD returns exactly the published bytes, the expected payload, and a ledger entry with writer kind `invocation`, component, command and run; 8 ledger entries; a second STORE is `section-exists` |
| wrong identities | X-CNT's answer with X-CNT-1's invocation: `publication-refused`, nothing stored; a request sent to the wrong command: `input-rejected` at `$.payload.type`, not storable |
| invalid inputs | a schema-valid but mathematically invalid request (d ∤ n): the **program** refuses it (exit 2), with its own problems CSV; a float request: the **runner** refuses it before anything runs |
| altered artifacts | a modified file (the `.exe`), a **modified library with the `.exe` unchanged** (onedir, E-E.2), a missing file, an unexpected file, an altered manifest: each `refused` before execution, with the named finding |
| altered section | a stored section changed afterwards: LOAD refuses it (`section-modified`) |

### 12.3 Mutation check (`evidence/v1.1.0/mutation_check.py`)

Each deliberate error in `cli.py` is applied to a copy of the packages (never to the repository), and the source tests run there. Round 1: **32/32 caught** (`mutation_run4.csv`). After the round-1 corrections: **34/34 caught** (`mutation_run10.csv`, `run10_mutation_check.txt`). The list gained mutants for E8 and P01-R1 and lost the one whose code E8 removed. The first run after the corrections (`mutation_run7.csv`) caught 33 and recorded one as **not applied**, because its text still named the line P01-R1 had changed; its text was updated and the whole check rerun. They cover the limit E7, every result column, each operation, each category-E check, the request SORT and bundle checks, normalization, the self-check, provenance, exit codes, the problem report and the container digest.

## 13. Packaging: onedir and onefile compared (README §F.2.6 E-G.3)

**Build environment:** a new virtual environment of the system CPython 3.15.2 (64-bit), with exactly PyInstaller **6.22.3** and its dependencies, hash-pinned (`packaging/requirements-build.txt`, `evidence/v1.1.0/build_env_packages.csv`). **Verified before installing:** the 6.22.3 wheel's METADATA declares `Requires-Python <3.16,>=3.8` and a Python 3.15 classifier, which confirms ChatGPT's report. Documented support is not a guarantee; the builds and tests below are the actual evidence. No antivirus or other protection was disabled; none interfered.

**Build command** (recorded exactly in each `candidates/<label>/build_record.json`; `<repo>` is the repository):

    <repo>\build\env-pyinstaller\Scripts\python.exe -m PyInstaller --noconfirm --clean --onedir|--onefile --console
        --name project01_v1.1.0 --distpath … --workpath … --specpath … --paths <snapshot>
        --add-data <snapshot>\project01_ordered_units\container;project01_ordered_units/container <snapshot>\p01_exe_entry.py

| | onedir (`cand1-onedir`) | onefile (`cand1-onefile`) |
|---|---|---|
| build time | 9.0 s | 7.9 s |
| files, bytes | 62 files, 23 934 804 | 1 file, 10 697 843 |
| artifact manifest SHA-256 | `377537bf…9641` | `cc66fd7d…f0b` |
| `.exe` SHA-256 | `f2fac1b1…6fb0` | `d32f8389…d564` |
| runner, store and tampering tests | all pass | all pass |
| time per call (20 calls, `join-meet`; `run2_…timing.csv`) | median **167 ms** (163–179) | median **1 012 ms** (953–1 178) |
| processes while running (`run3_…kill.csv`) | **1** | **2** (the bootloader and its child) |
| killed after 0.3 s and 0.8 s, as a runner timeout kills its direct child | nothing survives; nothing left | **the child process survived both times, and its `_MEI…` temporary folder was left** |
| what the manifest covers | every file that runs | the outer file only; the unpacked files are not verified when they run |

**Recommendation: onedir.** The I-guesses of E-G.3 are now measured. The single-file build is six times slower to start. It runs as two processes, and INFRA-02's timeout kills only the direct child (a documented INFRA-02 limit), so on a timeout the program keeps running and leaves its temporary folder. And it executes files unpacked into a temporary folder, which the artifact manifest does not cover at run time. The folder build has none of these problems, and every file it runs is verified before and after each run. The survivors of the kill test were stopped and their temporary folders removed afterwards.

PyInstaller's warning list names only optional standard-library modules for other platforms (`posix`, `pwd`, `grp`, `fcntl`, `resource`, `_scproxy`, …). None is needed on Windows, and every executable test passes.

**Not reproducible byte-for-byte (E-G.2):** each build is a new candidate with its own manifest. Neither candidate above is the accepted artifact: that will be built from the authorized commit (§15).

## 14. Fingerprints before and after

Computed by `evidence/v1.1.0/baseline_fingerprints.py` from **the bytes Git stores** (HEAD blobs), with each file also compared to the working tree.

| Group | Files | Before (`baseline_before_groups.csv`) | After (`baseline_after_groups.csv`) |
|---|---|---|---|
| INFRA-03 sorter (frozen) | 11 | `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` = the frozen fingerprint | identical: `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` |
| PROJECT-01 accepted core and tests | 7 | `da0c01cccc18b0adb7e3ef16aa9862e02b32f89617ac6b3a96e90b7f058e97cf` | identical: `da0c01cccc18b0adb7e3ef16aa9862e02b32f89617ac6b3a96e90b7f058e97cf` |
| INFRA-01 `machine_exchange` | 13 | `e18f15db12a93890cec41f52096daf96b2162eee96c7569bcaf8f6ef21f09a06` | identical: `e18f15db12a93890cec41f52096daf96b2162eee96c7569bcaf8f6ef21f09a06` |
| INFRA-02 `machine_runner` | 16 | `42e6af3578fdb35862b42a1d4711622abc3f1940c835b0e93b84b319afbd518b` | identical: `42e6af3578fdb35862b42a1d4711622abc3f1940c835b0e93b84b319afbd518b` |

Git reports every protected file unchanged, before and after, and the per-file tables `baseline_before.csv` and `baseline_after.csv` are identical (stored and working-tree hashes). Both candidate builds also checked the **snapshot's** sorter against the frozen fingerprint before building (`build_record.json`: `sorter_fingerprint`).

## 15. The accepted executable: how it will be made (after review)

*Corrected after review round 1 (P01-R3): the earlier text here expected the commit build to reproduce the working-tree fingerprint `bcbff2ed…008d2c`. That was unsupported: four protected files (`machine_exchange/document.py`, `machine_runner/__init__.py`, `machine_runner/demo.py`, `machine_runner/runner.py`) are CRLF in this working tree and LF as stored by Git, so a working-tree snapshot can never equal a commit snapshot. The infrastructure is not normalized to match; the committed bytes are authoritative.*

ChatGPT's sequence (review round 1, §11):
1. The Author authorizes the commit of the accepted source.
2. `build_exe.py --mode onedir --source <commit>` builds from that commit's **stored blobs** (each checked against its git object id), the entry script included; it refuses if the running build script or requirements differ from the commit's.
3. The complete source snapshot, its fingerprint and the artifact fingerprints are recorded as **actually computed** from that build; no earlier candidate's value is expected or reused.
4. The executable acceptance, runner, storage and tampering tests run on that specific build, and the complete artifact folder is verified.
5. It is moved to `dist/project01/v1.1.0/` (never overwriting an accepted version).
6. The two backups (§16) are made and verified.
7. The final artifact identity and the verification results are recorded here.

## 16. Backup (required before full acceptance; E-A.5)

**Destinations authorized by the Author (2026-11-28), for PROJECT-01 1.1.0 and every later executable:** (a) a dedicated backup folder in the Author's documents, outside the repository; (b) a dedicated folder on an external USB drive or SSD (its drive letter is established when it is connected). Their full paths are not written into the repository.

**What each backup holds**, in a new versioned folder `project01/v<version>/` (never overwritten): the complete onedir folder with every library and supporting file; the artifact manifest; and `records/` with the source commit identity, the build record, the build environment and dependency records, the verification results, the approved container fingerprints and the frozen sorter fingerprint.

**Tool:** `packaging/backup_artifact.py` (`index`, `backup`, `verify`), corrected in review round 2 (P01-R4, §22): a fixed evidence-record contract, a canonical records index whose SHA-256 is kept as trusted configuration outside the backups, and both copies verified against the same trusted manifest and index digests. Tested in `tests/test_packaging.Backup` (10 tests) on a constructed artifact.

**Not done yet:** there is no accepted executable to back up until §15 is complete.

## 17. Environment and commands

- **Claude:** Windows 11 Pro 10.0.26300; CPython 3.15.2 (`.venv`, no packages beyond pip) for the source tests; the build environment above for packaging. The native executables were run by INFRA-02 with `launcher` `native`, its first real use, as INFRA-02 §5 anticipated.
- **ChatGPT's Linux runs can verify the source only**, through the source launcher. The executable classes skip there and say so. **The Windows executable has been tested only here, by Claude;** no independent Windows verification exists yet (§F.2.6 E-F.3).

```
python -m unittest discover -s project01_ordered_units/tests -t . -v
python -m unittest project01_ordered_units.tests.test_runner_store -v     (with P01_EXE_ARTIFACT / P01_EXE_ONEFILE set)
python project01_ordered_units/evidence/v1.1.0/mutation_check.py <label>
python project01_ordered_units/evidence/v1.1.0/baseline_fingerprints.py <label>
python project01_ordered_units/packaging/build_exe.py --mode onedir|onefile --label <label>
```

## 18. Regression

Claude, Windows 11, CPython 3.15.2 (`.venv`), each suite in its own run (`evidence/v1.1.0/run5_*.txt`):

| Suite | Tests | Passed | Skipped | Failed |
|---|---|---|---|---|
| INFRA-01 `machine_exchange` | 59 | 59 | 0 | 0 |
| INFRA-02 `machine_runner` | 69 | 65 | 4 (symbolic links: not permitted for this Windows account, as before) | 0 |
| INFRA-03 `machine_sorter` | 243 | 243 | 0 | 0 |
| archive tool `tools` | 5 | 5 | 0 | 0 |
| PROJECT-01 (29 accepted, 27 CLI, 45 runner/store/tampering; **both executables enabled**) | 101 | 99 | 2 (the bundled-library test on artifacts with no separate libraries: source launcher, onefile) | 0 |
| **total** | **477** | **471** | **6** | **0** |

**After the round-1 corrections:** each suite in its own run (`run9_regression_*.txt`, `run8_regression_project01_cand2_onedir.txt`):

| Suite | Tests | Passed | Skipped | Failed |
|---|---|---|---|---|
| INFRA-01 | 59 | 59 | 0 | 0 |
| INFRA-02 | 69 | 65 | 4 (symbolic links, as before) | 0 |
| INFRA-03 | 243 | 243 | 0 | 0 |
| archive tool | 5 | 5 | 0 | 0 |
| PROJECT-01 (29 accepted, 28 CLI, 10 packaging, 36 runner/store/tampering; executable **`cand2-onedir`** enabled) | 103 run | 96 | 7 (6 onefile tampering tests and the library test on the source launcher), **plus the onefile class skipped in its setup** (its 9 tests are not run: onefile is no longer built since onedir was accepted) | 0 |
| **total** | **479 run** | **468** | **11, plus the one skipped class** | **0** |

unittest's "Ran 103" does not count a class skipped in `setUpClass`, while its "skipped=8" and the archive's `TEST_RESULTS.csv` (468 pass, 12 skip) count it once; the passes agree (96 in both).

The 1.0.0 `reliability_check 5` again **PASS**, matching `f62d9083…099d` (`run11_reliability_check_1_0_0.txt`). The protected fingerprints are again identical to those before 1.1.0 (`baseline_after2*.csv`).

- The 1.0.0 `reliability_check 5`: **PASS**. Five fresh-process runs give the reference result fingerprint `f62d9083…099d`. Its test discovery now also finds the new test files (83 tests, the 15 executable tests skipped without the environment variables); the script itself is unchanged.
- The archive tool reruns every listed suite and writes `TEST_RESULTS.csv` (with the executables enabled).

## 19. Failures and corrections (all kept in `evidence/v1.1.0/`)

- **`run0_cli_tests_first_run_2_failures_1_error.txt`: three test bugs, no program bug.**
  - An invalid request was built with the generated schema's `encode`, which refuses it before the CLI is reached. The test now writes the canonical JSON directly.
  - My expected location for an unknown field was `$.payload.m`. INFRA-01 (accepted) locates an unknown field at its object, `$.payload`. The expectation was corrected to INFRA-01's behaviour, not the reverse.
  - The V6 test compared the wrong column (`b_refines_a` instead of `a_refines_b`). K_d ⊇ K_e ⇔ d ∣ e, with a = d_d and b = d_e, is `a_refines_b`.
- **`run0_runner_store_tests_first_run_2_errors.txt`: one test bug.** `RunResult.error` is already the decoded error payload; the test decoded it again.
- **`run6_packaging_tests_first_run_git_archive_converts_line_endings.txt` (round-1 corrections): a real defect, found by the new test.** The first P01-R2 fix still used `git archive` for commit snapshots. On this computer (`core.autocrlf=true`) `git archive` converts files without an `eol` attribute to CRLF, so its bytes are **not** the stored blobs: confirmed on this repository's HEAD, where `machine_exchange/codec.py` and `document.py` from `git archive` differ from their blobs. The snapshot now reads the stored blobs (`git ls-tree` + `git cat-file --batch`), and each file's bytes must hash to its git object id. A test on this repository's HEAD checks the frozen sorter fingerprint and the CRLF-in-working-tree file against the stored blob.
- **Edit-script escape (round-1 corrections), caught before any run:** a shell-written edit script turned `\x00`, `\t` and `\n` escapes into real characters inside `build_exe.py`. A NUL-byte check found it; the function was rewritten from a raw-string script, and the file was checked to compile and to hold no control characters other than LF.
- **Evidence privacy:** tracebacks and the PyInstaller logs printed the repository and home paths. They were replaced by `<repo>` and `<home>`; nothing else in those files was changed (line endings were normalized to LF when they were rewritten).

## 20. Limitations

- **The source launcher's manifest covers only its entry script,** not the repository source it imports. Only the executables are fully covered by their manifests.
- **The onefile build is not recommended** (§13). Its kill behaviour follows from an INFRA-02 limit ("timeouts kill the direct child process"); it is not a fault of the runner.
- **E7:** n ≤ 10 000. Larger inputs are refused as unsupported, never answered.
- **E8:** a describe request has exactly one input form (revised in review round 1); combined requests need the Author's explicit authorization.
- Exhaustiveness as in 1.0.0: n ≤ 8 (describe), ≤ 6 (refine), ≤ 5 (join-meet lattice), ≤ 30 (V6), ≤ 12 (count), plus n = 10 000 for count.
- No `SourceRef` rows (E11); upstream sources and routing start with PROJECT-02.
- A separate process is not a security sandbox (INFRA-02 §5).

## 21. Review round 1: corrections (ChatGPT, PROJECT-01 1.1.0 independent review)

| Item | Decision | What was done | Tests |
|---|---|---|---|
| E7 (n ≤ 10 000) | accepted | unchanged | — |
| **E8** | **revised: exactly one input form** | `describe` refuses a request with both `chains` and `compositions` (and, as before, with neither) at `$.payload`. The example X-DESC became two requests (X-DESC, X-DESC-C); the V1–V4 test describes cuts and compositions in two requests. The container is unchanged: the rule language cannot express "exactly one of two optional fields", so this is category E | `E1-describe-both`, `E1-describe-empty`; mutants "E8: both input forms accepted" and "empty describe accepted" |
| E9, E10, E11 | accepted | unchanged | — |
| **P01-R1** error locations after SORT | corrected | `cli.Positions` maps each table row's primary key to its index in the request **as written** (the decoded payload, before SORT). Every category-E location uses it: chains, compositions, pairs and generated identities. The result keeps canonical order; the sorter is unchanged | `R1-chain-first` (ChatGPT's exact case: `$.payload.chains[0].cuts`), `R1-chain-second`, `R1-chain-n`, `R1-composition`, `R1-pair`, `R1-generated-id`; every ordering test (24 requests); X-DESC-UNSORTED (positive); refine and join-meet with reversed rows (positive); two mutants |
| **P01-R2** entry outside the source identity | corrected | the entry script comes from the **same source** as the packages (working tree, or the selected commit's blob) and is inside the source fingerprint (`entry_sha256` and `source_files` record it; 34 files); for a commit build the running `build_exe.py` and `requirements-build.txt` must equal the commit's or the build is refused; their SHA-256 are recorded and written into the manifest's recipe; the build environment must have exactly the pinned packages | `test_packaging.Snapshot`: an isolated git repository; a changed working-tree entry does not reach the commit snapshot (and does reach a working-tree one); a changed recipe file refuses a commit build |
| **P01-R3** snapshot line endings | corrected | §15 no longer expects `bcbff2ed…`; committed bytes are authoritative; the final build's actual fingerprint will be recorded. The infrastructure was **not** normalized. In doing so, `git archive` was found to convert line endings here (§19), and was replaced by blob reads verified against their object ids | `test_this_repository_head_gives_the_stored_bytes` (skipped outside a git checkout) |

**New candidate `cand2-onedir`** (working tree, after the corrections), only to show the corrected build works: 34 source files including `p01_exe_entry.py` (`entry_sha256` `6bf625e5…9de5`), source fingerprint `5393a8a4…cef0`, build environment exactly the pins, 62 files, 23 935 791 bytes, manifest `6c99a195…2b19`, `.exe` `b74a4e29…47b2`. The whole PROJECT-01 suite passes against it (`run8_regression_project01_cand2_onedir.txt`). It is **not** the final executable: that is built from the authorized commit (§15).

**Unchanged by the corrections:** the accepted core and its 29 tests, INFRA-01, INFRA-02, the frozen sorter, and the production container (fingerprints in §14, rechecked in `baseline_after2*.csv`).

## 22. Review round 2 (ChatGPT): P01-R4, backup evidence completeness

**Decisions:** E8 and P01-R1 … P01-R3 accepted; the PROJECT-01 mathematical CLI **accepted**; the corrected source snapshot mechanism accepted; the production container, the frozen sorter and onedir packaging: approval retained. One localized correction was required, P01-R4.

**P01-R4 (reproduced first, `run13_reproduce_p01_r4.txt`, by `reproduce_p01_r4.py` on the old tool taken from the round-2 archive `799b370d…`):**
- Experiment A, an empty records folder: the old tool gave `verified=True`, findings `[]`.
- Experiment B, a record deleted from a backup and removed from that backup's own index: the old tool gave `verified=True`, findings `[]`.

**Correction** (only `packaging/backup_artifact.py` and its tests; the sorter, core, CLI and container are untouched):

| Part | What it does |
|---|---|
| evidence-record contract | `REQUIRED_RECORDS`: `source_commit.txt` (source-commit), `build_record.json` (build-record), `build_env_packages.csv` and `requirements-build.txt` (build-environment), `verification_results.csv` (verification-results), `container_fingerprints.csv` (container-fingerprints), `sorter_fingerprint.csv` (sorter-fingerprint). Each must be present and non-empty, and every category covered; any other file is indexed as `supporting` |
| records index | `index` builds the canonical index: format `project01.records-index/1.0.0`, component, artifact version, **the artifact manifest's SHA-256**, and each record's path, category, size and SHA-256. An incomplete or empty collection is refused. An existing index file is never overwritten |
| trusted fingerprint | the index's SHA-256 is recorded in this completion record as trusted configuration and supplied to `backup` and `verify`; a backup's own `records_index.json` must have exactly that digest |
| backup | refused unless the manifest digest, the index digest, the index's link to this release, its completeness, the records folder against the index, and the release (`verify_artifact`) all check out; then the copy is made into a new versioned folder and verified |
| verify | for each copy, against the same two digests: INFRA-02 `verify_artifact` (unchanged), the index's digest and link and completeness, and every record (missing, modified, unexpected) |

**Tests** (`tests/test_packaging.Backup`, expected outcomes stated from the contract): the index's categories; Experiment A refused both when indexing and when backing up; each of the seven required files needed, and needed non-empty; an index of another release refused; backup and verify; **two copies against the same trusted digests**, one damaged and only that one failing; no overwrite; untrusted manifest or index digest, or a damaged release, refused before copying; **Experiment B found** (`records-index-mismatch`); nine kinds of damage on fresh copies, each with exactly the expected finding kinds.

After the correction, the same two experiments on the corrected tool: A is refused at `index` and at `backup`; B gives `verified=False`, `records-index-mismatch` (`run13_reproduce_p01_r4.txt`).

**Regression after round 2:** Windows 11, CPython 3.15.2, each suite in its own run (`run14_regression_*.txt`), executable `cand2-onedir` enabled:

| Suite | Run | Passed | Skipped | Failed |
|---|---|---|---|---|
| INFRA-01 | 59 | 59 | 0 | 0 |
| INFRA-02 | 69 | 65 | 4 (symbolic links, as before) | 0 |
| INFRA-03 | 243 | 243 | 0 | 0 |
| archive tool | 5 | 5 | 0 | 0 |
| PROJECT-01 (29 accepted, 28 CLI, 16 packaging, 36 runner/store/tampering) | 109 | 102 | 7, plus the onefile class skipped in its setup | 0 |
| **total** | **485** | **474** | **11, plus one skipped class** | **0** |

As in §18, unittest's run count leaves out the class skipped in `setUpClass`, while `TEST_RESULTS.csv` lists it as one skip row (474 pass, 12 skip). The protected fingerprints are again identical to those before 1.1.0 (`baseline_after3*.csv`). The mutation check was **not** rerun: `cli.py` is unchanged since run 10 (34/34), and the backup tool is outside its scope; the backup tool's own negative tests and the reproduction above are its evidence.

## 23. Review round 3 (ChatGPT): P01-R4a, backup independence

**Decisions:** the P01-R4 completeness and trusted-index corrections were **accepted**. The CLI, the production container, the build-source mechanism, onedir packaging and the frozen sorter keep their approval. One localized correction was required, P01-R4a.

**The finding.** ChatGPT replaced a backed-up `records/build_record.json` with a symbolic link to the identical original outside the backup, and `verify` said `verified=True`. The old record reader used `pathlib.is_file()`, which follows links, so it hashed the link's target.

**Reproduced on the old tool** (`reproduce_p01_r4a.py`, old tool from the round-3 archive `82eb2b73…`, `run16_reproduce_p01_r4a.txt`). This Windows account may not create symbolic links, so ChatGPT's exact case is **skipped here, with that reason recorded**. Two link kinds that need no privilege show the same defect:

| Case (identical bytes outside the backup) | old tool | corrected tool |
|---|---|---|
| symbolic link to a record | skipped here (no privilege) | skipped here (no privilege) |
| hard link to a record | `verified=True`, no findings | `verified=False`, `record-shared` |
| junction for the folder `records/logs` | `verified=True`, no findings | `verified=False`, `record-link`, `record-missing` |

**Correction** (only `packaging/backup_artifact.py` and its tests; INFRA-02, the sorter, the core, the CLI and the container are unchanged):
- **Records are scanned without following anything.** `os.walk(followlinks=False)` plus INFRA-02 `is_link_like` (lstat) on every original entry. A link, junction or reparse point, whether the records folder itself, a subfolder or a file, is `record-link` and is not used, so a required record behind a link is also `record-missing`. A non-regular file is `record-not-regular`. Every name must pass INFRA-02 `check_relative_path` (`record-unsafe-path`).
- **Backup-relative paths:** before anything is read, `<version>/records_index.json` and `<version>/records` are checked with INFRA-02 `find_link` from the trusted backup root down (`linked-path`). The artifact's own paths are checked by INFRA-02 `verify_artifact`, unchanged.
- **Hard links:** a second name for the same bytes is not an independent copy either. A hard-linked record is `record-shared`. A hard-linked artifact file, manifest or index is `shared-file`; INFRA-02 `verify_artifact` accepts such a file because its bytes are right, so the backup tool adds this check. Source records may be hard-linked, because they are copied, not referenced. Links in the source records are refused before anything is copied.
- **Not a security sandbox:** files could still change between the check and the read. The aim is that a verified backup is a real, separate copy.

**Tests** (`tests/test_packaging.Independence`, 9; each replaces a genuine backed-up item with a link to identical bytes, so only the link can be detected):

| Test | Expected | Here |
|---|---|---|
| a genuine backup: no link, every file has one name | verified | pass |
| ChatGPT's case: a record replaced by a symbolic link | `record-link`, `record-missing` | **skipped**: symbolic links not permitted for this account (runs on Linux) |
| a record replaced by a hard link | `record-shared` | pass |
| the folder `records/logs` replaced by a junction | `record-link`, `record-missing` | pass |
| the whole `records` folder replaced by a junction | `linked-path` | pass |
| the index replaced by a hard link | `shared-file` | pass |
| the index replaced by a symbolic link | `linked-path` | **skipped** (as above) |
| an artifact library replaced by a hard link (INFRA-02 accepts its bytes) | `shared-file` | pass |
| a junction inside the source records | `index` and `backup` refused; nothing copied | pass |

**Regression after round 3:** Windows 11, CPython 3.15.2, each suite in its own run (`run17_regression_*.txt`), executable `cand2-onedir` enabled:

| Suite | Run | Passed | Skipped | Failed |
|---|---|---|---|---|
| INFRA-01 | 59 | 59 | 0 | 0 |
| INFRA-02 | 69 | 65 | 4 (symbolic links, as before) | 0 |
| INFRA-03 | 243 | 243 | 0 | 0 |
| archive tool | 5 | 5 | 0 | 0 |
| PROJECT-01 (29 accepted, 28 CLI, 25 packaging, 36 runner/store/tampering) | 118 | 109 | 9 (6 onefile tampering, 1 library test on the source launcher, **2 symbolic-link independence tests**), plus the onefile class skipped in its setup | 0 |
| **total** | **494** | **481** | **13, plus one skipped class** | **0** |

`TEST_RESULTS.csv` counts the skipped class as one more skip row (481 pass, 14 skip). The protected fingerprints are again identical to those before 1.1.0 (`baseline_after4*.csv`). The CLI mutation check was not rerun (`cli.py` unchanged since run 10, 34/34).

**Before the trusted index is designated** (ChatGPT's note): hashes establish identity and integrity, not the truth of the recorded results. So the final release's evidence records will be submitted for independent review **before** their records-index fingerprint is recorded here as trusted, and only then will the backups be made.

## 24. Review round 4: full source approval, the commit, and the final executable

**ChatGPT, round 4: FULL SOURCE APPROVAL** (E8, P01-R1 … P01-R4a, the CLI, the container, the committed-source snapshot mechanism, onedir packaging and the backup utility; frozen sorter approval retained). **The Author authorized** the commit and the construction of the final executable.

**Note on ChatGPT's round-4 reproduction.** On Linux, `reproduce_p01_r4a.py` exited non-zero. The third case there is a *directory symbolic link* rather than a Windows junction, and with it the old tool already reported `record-missing`, whereas with a junction on Windows it reported nothing. The script expected the old tool to accept that case. The corrected tool refused all three cases on both systems. The script is evidence and is left as it was.

### 24.1 The commit

| Item | Value |
|---|---|
| commit | `62f729271449b883b868a411e0e3123ce14e69ad` (parent `c35056c…`, tree `5901dbb2…`) |
| author | the repository's configured GitHub noreply identity |
| files | 81: exactly the approved archive's changed and new PROJECT-01, `.gitattributes` and `.gitignore` files; the stray root `main.py` excluded |
| bytes | the working tree equalled the approved archive `6cc9530a…b027` in all 304 indexed files. **34 staged blobs differ from the archived bytes by CRLF → LF only** (Git's `core.autocrlf` on evidence text files, the three candidate `build_record.json` files and `.gitignore`); **no `.py` file and no container file differs**. This is how the earlier components' evidence is stored too |
| private paths | none in the staged content |
| published | **no**, a local commit; pushing needs the Author's separate authorization |

### 24.2 The final executable (a new artifact, not `cand2-onedir`)

`build_exe.py --mode onedir --label final-62f7292 --source 62f729271449b883b868a411e0e3123ce14e69ad`:

| Item | Value |
|---|---|
| source | the commit's stored blobs, each checked against its git object id |
| source snapshot fingerprint (actual) | `7dc530da8d85c1c87d37f35c6ab7b8de0807989278f2158abd103d1e27313059` (34 files). It differs from `cand2-onedir`'s `5393a8a4…` in exactly the four files P01-R3 named (`machine_exchange/document.py`, `machine_runner/__init__.py`, `machine_runner/demo.py`, `machine_runner/runner.py`), and every snapshot file equals its committed blob |
| entry script | `6bf625e5…9de5`, from the commit |
| recipe | `build_exe.py` `d646089d…6764` and `requirements-build.txt` `9f068d6b…3b38`, equal at the commit and running |
| build environment | exactly the pins (PyInstaller 6.22.3 on CPython 3.15.2) |
| frozen sorter in the snapshot | `e24a99c1…5dd7` = frozen |
| container in the snapshot | `cb315d04…8534`, `bbd46231…0d09` = trusted |
| artifact | 62 files, 23 935 791 bytes |
| **artifact manifest SHA-256** | **`e0436267d18a65c08d91924d8b5219e74323520669220dbc4e0eb15023bb5427`** |
| `.exe` SHA-256 | `d1e197682d49b27edb53131d48538bb0b266344ca98134233482d6fef07f476e` |

### 24.3 Native verification of this build (Claude, Windows 11; not independently executed)

| Check | Result | Evidence |
|---|---|---|
| the whole PROJECT-01 suite with this build enabled | run 118, passed 109, failed 0 (skips: 7 onefile, not built; 2 symbolic links, no privilege; 1 library test on the source launcher) | `final/run18_final_exe_project01_suite.txt` |
| of which on the native executable: 9 runner/STORE/LOAD and 6 tampering tests | 15/15 pass | same |
| the staged release after the tests (INFRA-02 `verify_artifact`) | 62 files, 0 findings | `final/preserve_release.csv` |
| preserved into `dist/project01/v1.1.0/` (an existing version would have been refused), then verified, with no link and no hard link | 62 files, 0 findings | same |
| the 15 native tests again, on the `dist` copy itself; `verify_artifact` afterwards | 15/15 pass; 0 findings | `final/run19_dist_exe_runner_store_tampering.txt` |

### 24.4 Evidence records and the PROPOSED trusted index (for review before designation)

`final/make_release_records.py` assembled `final/records/` from its sources of truth: the commit, the build record, the committed requirements, the `dist` manifest and the logs. The seven required files are `source_commit.txt`, `build_record.json`, `build_env_packages.csv`, `requirements-build.txt`, `verification_results.csv`, `container_fingerprints.csv` and `sorter_fingerprint.csv`; the supporting files are in `logs/`. `verification_results.csv` names who executed each check, and **separates Claude's native Windows runs from ChatGPT's Linux source verification**.

`backup_artifact.py index` produced `final/records_index.json` (12 records, bound to manifest `e0436267…`):

    PROPOSED records-index SHA-256: 730701b3aac63b257525e767c8763b52343c1d5460d223221dcc06ad213a3a65

**It is not trusted yet:** hashes establish identity and integrity, not the truth of the recorded results, so ChatGPT reviews the records first.

**Dry run** (`final/run20_backup_dry_run.txt`): the real release and records, backed up into a throw-away folder under `build/` (not a backup location) with the proposed digests: `verified: true`, 62 artifact files, no findings.

### 24.5 Remaining before full acceptance

1. ChatGPT reviews the release records and the proposed index; the fingerprint is then designated trusted here.
2. The local backup (the Author's documents backup folder) and the external-drive backup, each verified against `e0436267…` and the trusted index.
3. The Author authorizes committing these final records (and any push).

## 25. Final evidence review (ChatGPT): source preservation, antivirus, the new proposed index

**ChatGPT's decision:** the final build evidence is consistent with the approved source. ChatGPT reconstructed the artifact manifest independently (`e0436267…` matched) and found the records index internally correct. The Windows results were reviewed but **not independently executed**. Full source approval retained. Before the fingerprint is designated trusted, the source-preservation records must be added. **The executable was not rebuilt.**

**Added as supporting records** (`final/add_source_preservation.py`, `final/run22_add_source_preservation.txt`, checks in `records/logs/source_preservation_check.csv`):

| Record | Check |
|---|---|
| `logs/source/…`: the 34 build-source files, exact bytes and relative paths (from the final build's own snapshot) | each equals its `build_record.json` hash **and** its committed blob; together they give `7dc530da…3059` |
| `logs/recipe/build_exe.py` (the pinned `requirements-build.txt` is already a required record) | equals the recorded recipe hash `d646089d…6764` |
| `logs/artifact_manifest.json`, the original canonical manifest | its SHA-256 is `e0436267…5427` |
| `logs/project01_source.bundle`: a git bundle of `main`, 10 commits, the whole repository history up to the source commit (with the study, the tests and the documentation) | `git bundle verify` passed; an independent clone into a new folder has HEAD `62f72927…`, the commit's tree, `git fsck --full` exit 0, and all 34 build-source files with the recorded hashes |
| `logs/defender_scan.txt` | an ordinary Windows Defender custom scan of `dist/project01/v1.1.0` (`-DisableRemediation` makes the scan only report; real-time protection stayed on; no exclusion made). Product 4.18.26100.4, engine 1.1.26100.4, signatures 1.463.514.0: **no threats found**. The artifact was verified again afterwards: 0 findings (`final/run23_…`). A clean scan does not establish correctness or future safety |

**Failed run kept** (`final/run21_failed_bundle_clone_without_branch/`): the first attempt stopped at the bundle check. The bundle names only `main`, so a plain clone checked nothing out (`git rev-parse HEAD` exit 128). Its partial outputs were moved there unchanged, out of `records/`, and the clone now uses `-b main` (run 22).

**Indexes:**
- the earlier proposed index is kept unchanged as `final/records_index_730701b3_superseded.json`;
- **the new PROPOSED trusted index:** `final/records_index.json`, 51 records (the 7 required, 44 supporting), bound to the unchanged manifest `e0436267…`:

      PROPOSED records-index SHA-256: e5b42e216c46bb73ed148ea770332d6101663e150a8da03a0546107aba17113a

- a dry run with it, into a throw-away folder under `build/`: `verified: true`, 62 artifact files, no findings (`final/run24_…`).

**Second Windows computer:** none available here. Native portability beyond the development computer **has not been demonstrated**.

**Trusted fingerprints kept independently** (after designation): the completion record (and publication, when the Author authorizes it), ChatGPT's review texts, and a separate copy the Author keeps.

**Next:** ChatGPT reviews the new index. Then the two backups, each verified against `e0436267…` and the trusted index, and the restore test from the external copy, run on disposable restored copies only (ChatGPT §8 D).

## 26. Trusted designation, the two backups and the restore test

**Trusted fingerprints of PROJECT-01 1.1.0** (designated after ChatGPT's FULL EVIDENCE APPROVAL; the indexed records are not changed afterwards):

| | SHA-256 |
|---|---|
| artifact manifest | `e0436267d18a65c08d91924d8b5219e74323520669220dbc4e0eb15023bb5427` |
| records index (51 records) | `e5b42e216c46bb73ed148ea770332d6101663e150a8da03a0546107aba17113a` |

They are kept independently of the backups and of this computer: in this record, published on GitHub with it; in ChatGPT's review texts; and in the Author's own copy.

**The backups** (each made with `backup_artifact.py backup` into a new `MathematicalMachineBackups/project01/v1.1.0/`, then checked again with `verify`; the reports are in `final/backups/`, outside the trusted records, and hold no private paths):

| Copy | Location (generic) | Contents | Backup | Separate verify |
|---|---|---|---|---|
| local | the Author's documents backup folder, outside the repository | 116 files, 25 MB: the 62-file onedir folder, the manifest, the records index, the 51 records, and the copy's verification report | verified, 0 findings | verified, 0 findings |
| external | a dedicated USB drive (NTFS, healthy) | the same 116 files | verified, 0 findings | verified, 0 findings |

**About the external drive:** the first drive offered (a TOSHIBA USB disk) reported its volume as "dirty, Full Repair Needed", so nothing was written to it. The Author then connected a different, empty and healthy USB drive, which holds the external backup. The TOSHIBA's state does not affect this backup.

**Restore test from the external copy** (`final/restore_test.py`; `final/backups/restore_external1.csv`, `restore_external1_tests.txt`):

| Step | Check | Result |
|---|---|---|
| 1 | the permanent external backup, against both trusted fingerprints | pass, 62 artifact files, 0 findings |
| 2 | its whole version folder restored into a new disposable folder under `build/`, then verified | pass, 0 findings |
| 3 | `dist/` renamed away for the tests, so the original executable could not be used | pass |
| 4 | the 15 native acceptance tests (9 runner and STORE/LOAD, 6 tampering on their own disposable copies) on the **restored** executable, in a fresh process | pass, 15/15 |
| 5 | the restored copy verified again | pass, 0 findings |
| 6 | `dist/` put back and verified | pass, 0 findings |
| 7 | the permanent external backup verified again | pass, 0 findings |

**What remained** at this point (since completed, §27): ChatGPT's review of this final checkpoint. These are Claude's native Windows results; the executable has not been run on a second Windows computer.

## 27. Final independent acceptance (ChatGPT, 2026-11-28)

**FULL ACCEPTANCE. PROJECT-01 1.1.0: complete, accepted and frozen.** ChatGPT verified the final checkpoint archive `945e8a60…9053` against the approved evidence archive `68524f9a…9267`:
- the frozen sorter `e24a99c1…5dd7`, unchanged throughout 1.1.0;
- all 51 records, against the trusted index;
- the source recovered from the git bundle (34 files, `7dc530da…3059`);
- both backup reports and the restore test;
- the full Linux regression of the source: 485 executed, 468 passed, 0 failures;
- the mathematical checks.

**Accepted:** the mathematical core, the production container, the CLI, the executable construction procedure, the native Windows verification evidence, the artifact identity (`e0436267d18a65c08d91924d8b5219e74323520669220dbc4e0eb15023bb5427`), the trusted records index (`e5b42e216c46bb73ed148ea770332d6101663e150a8da03a0546107aba17113a`), the source-recovery package, both backups and the restore test.

**Published:** the source in `62f7292`, the final records in `3db28b8` (parent `62f7292`), and this status in the commit that adds this section.

**Known limits (retained):**
- Native Windows execution was performed by Claude, not independently by ChatGPT.
- Portability to a second Windows computer is unverified.
- **Windows checkout path length:** the longest repository path is 152 characters, so a Windows clone must lie in a folder whose own path is shorter than about 107 characters (260 − 152 − 1). A clone into a deep temporary folder failed with "Filename too long"; a clone in an ordinary location verified completely.
- The executable and the backup mechanisms are not security sandboxes.

**Permanent rules:** the accepted executable is never rebuilt or overwritten; the indexed records are immutable; the frozen sorter is not modified.
