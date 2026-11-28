# INFRA-02 — Completion Record: `machine_runner`

**Review decision:** **ACCEPTED: FULL APPROVAL** of `machine_runner` 1.0.0 within its documented scope (ChatGPT; see section 9b).
**Authorized commit ID:** `a46656adc356bcba5f885b7068c5079e98f715a1` (published with the Author's authorization, 2026-11-27). *This line was corrected by a later documentation-only commit; the published commit itself was not amended.*
**Date:** 2026-11-27 · **Implemented by:** Claude (Opus 5.5) · **Authorized to begin by:** the Author (after INFRA-01 publication, commit `adada2c`)

## 1. Scope and source

- **What:** INFRA-02, the process runner of README §F.2.6: protected manifests (E-E), complete artifact verification (E-A.4, E-E.2), separate processes in fresh folders (E-B), exit-code handling (E-C), output validation and provenance (E-B.3, E-D.5), and fault tests (E-F.2). It follows ChatGPT's eight-stage assignment.
- **Not a mathematical project; no domain mathematics.** All documents use `machine_exchange` 1.0.0, which is accepted and published and was **not modified**. PROJECT-01 was not modified.
- **Standard library only.** No PyInstaller. Only small controlled test programs were used, no packaged exes.

## 2. Design decisions, for review

| # | Decision | Reason |
|---|---|---|
| R1 | **Two manifests, never self-referential:** the call manifest holds each artifact manifest's SHA-256; the call manifest's own SHA-256 comes from the caller's trusted configuration; the artifact manifest sits beside the folder and hashes every payload file | ChatGPT's instruction to avoid self-referential hashing; README E-E.1–3 |
| R2 | Manifests are `machine_exchange` documents | one exact, canonical format; their fingerprints are stable |
| R3 | Artifact and run problems are **returned** (findings, statuses); exceptions only for a broken trusted configuration (`ManifestError`) or misuse (`RunnerError`) | failures must be recordable, not lost in a traceback |
| R4 | Statuses: `ok`, `refused`, `input-rejected`, `internal-failure`, `crash`, `timeout`, `invalid-output`, `artifact-changed` | the E-C exit codes, plus the cases where nothing runs or the artifact changes |
| R5 | The artifact is verified **before and after** each run | a program that alters its own artifact is detected (time-of-check limit stated) |
| R6 | A working directory that is not empty is **refused**, not just warned about | stale files are never read (E-B.2, E-F.2) |
| R7 | `exit 0` output must be canonical, include provenance, name this exact component and both versions, and list the input's SHA-256 | E-B.3, E-D.5 |
| R8 | `launcher="python"` runs the entry with `-B -E -s` | no bytecode in the artifact (it would fail the post-run check); user and environment settings cannot change behaviour |
| R9 | `publish_result` refuses unsuccessful runs and writes through a flushed temporary file, read back before the rename | "a failed invocation does not overwrite previously accepted results" |
| R10 | Path rules include Windows device names, trailing dots and spaces, case-insensitive duplicates, and links or junctions | files on Windows can otherwise alias or escape |

## 3. Files

| File | Stage | Purpose |
|---|---|---|
| `paths.py` | 1 | safe relative paths |
| `manifest.py` | 1 | artifact and call manifests: schemas, builders, loaders |
| `integrity.py` | 2 | complete artifact verification |
| `runner.py` | 3–7 | processes, folders, timeouts, exit codes, validation, records, publishing |
| `errors.py`, `__init__.py` | — | exceptions, exports (`__version__ = "1.0.0"`) |
| `demo.py` | — | standalone demonstration |
| `tests/fixtures.py` | — | controlled test programs and artifact builders |
| `tests/test_runner.py` | 1–8 | 30 tests, one class per stage |
| `evidence/mutation_check.py`, `evidence/run*.txt` | — | negative controls and raw outputs |

## 4. Verification

**Controlled test programs** (`tests/fixtures.py`) are one tiny program whose behaviour is fixed per artifact: `ok`, `crash` (exit 7), `sleep`, `no_output`, `float`, `noncanonical`, `no_provenance`, `wrong_version`, `wrong_input_hash`, `reject` (exit 2 with an error document and problems CSV), `internal` (exit 1), `internal_no_doc`, `bad_error_doc`, `modify_self`, and `exit3` (writes a valid output, then exits 3). It imports a bundled `helper.py`, so a missing dependency can be tested. It writes its documents **without** `machine_exchange`, as an independent producer would.

| Stage | Tests | What is shown |
|---|---|---|
| 1 Manifests | 6 | path rules (21 bad paths); manifest lists every file with true size and hash; manifest outside the folder; trusted digest required (wrong, malformed, tampered copy); call and artifact manifest rules |
| 2 Integrity | 7 (1 skipped) | intact; modified (same size and different size); **missing dependency**; unexpected file in a subfolder; digest mismatch; identity mismatch; folder missing; manifest missing; digest-matching but invalid manifest; links refused (skipped here: no symlink privilege) |
| 3–5 Processes | 10 | separate process; fresh folder per run; **stale output never read** (a later no-output program after a successful one); **a stale `output.json` forced into the folder is refused, never executed, and left untouched**; crash; abnormal exit 3 with a valid-looking output not read; **timeout kill**; missing entry refused; self-modifying program → `artifact-changed`; no bytecode left in the artifact |
| 6 Validation | 4 | float, non-canonical, missing provenance, wrong version, wrong input hash → `invalid-output`; CSV problem report for the float; exit 2, exit 1, exit 1 with no document, an invalid error document; **invalid input is never sent** (the program would have crashed) |
| 7 Reporting | 2 | `run_record.json` canonical with findings and digests; `run_findings.csv`; no temporary files left; output hash equals the document fingerprint |
| 8 Acceptance | 3 | **a failed run cannot overwrite an accepted result** (publish refused, bytes unchanged, no temporary file left); a tampered call manifest stops everything; two components chained, with the second's provenance naming the first's output |

**Negative controls** (`evidence/mutation_check.py`). The two packages are copied to a new folder, one safeguard is removed, and the whole suite runs in a separate process. **All 9 mutants are caught**, and the unmodified copy passes:

| Mutant | Result |
|---|---|
| integrity ignores unexpected files | caught (2 failures) |
| sizes only, hashes not compared | caught (1) |
| call-manifest digest not checked | caught (2) |
| no verification after the run | caught (1) |
| provenance not checked | caught (2) |
| one shared working directory | caught (5) |
| stale files in the working directory ignored | caught (1) |
| `publish_result` accepts failed runs | caught (1) |
| output after an abnormal exit trusted | caught (1) |

## 5. Environment and commands

Windows 11 Pro (10.0.26300), CPython 3.15.2 in three configurations (venv, system, free-threaded). From the repository root:

```
.venv\Scripts\python.exe -m unittest discover -s machine_runner/tests -t . -v
"C:\Program Files\Python315\python.exe"      -m unittest discover -s machine_runner/tests -t . -v
"C:\Program Files\Python315\python3.15t.exe" -m unittest discover -s machine_runner/tests -t . -v
(5 times) .venv\Scripts\python.exe -m unittest discover -s machine_runner/tests -t .
.venv\Scripts\python.exe machine_runner/evidence/mutation_check.py
.venv\Scripts\python.exe -m machine_runner.demo
```

## 6. Results

| Run | Evidence | Result |
|---|---|---|
| 0 | `run0_first_run.txt` | **FAILED (errors=1, skipped=1)**: test bug, see §7 |
| 1 | `run1_mutation_check.txt` | PASS, 8 of 8 mutants caught (first version) |
| 2 | `run2_mutation_check.txt` | PASS, 9 of 9 caught (stale-file mutant added) |
| 3 | `run3_tests_venv.txt` | 30 tests, OK (skipped=1) |
| 4 | `run4_tests_system_cpython3152.txt` | 30 tests, OK (skipped=1) |
| 5 | `run5_tests_freethreaded_cpython3152.txt` | 30 tests, OK (skipped=1) |
| 6 | `run6_repeat_5_fresh_processes.txt` | 5 × OK (skipped=1) |
| 7 | `run7_demo_output.txt` | ok, crash, timeout, invalid output with CSV, publish refused with the accepted result unchanged, tampered artifact refused |

All other suites still pass: INFRA-01 59, PROJECT-01 29, tools 4.

## 7. Failures and corrections

- **Run 0, test bug:** `test_crash_and_abnormal_exit` built two artifacts with the same name in one temporary folder (`FileExistsError`). A `fresh()` helper now gives each case its own folder, and replaces four copies of the same manual reset. Runner code was not changed for this.
- **Design strengthening after run 1:** the "one shared working directory" mutant was caught, but by incidental errors rather than a specific stale-file test. The runner now **refuses** any non-empty working directory (it used to raise an exception), and a new test forces a stale `output.json` into the folder. A ninth mutant removing this check is caught (run 2), and the shared-directory mutant is now caught by 5 real failures.
- **Tooling slips, recorded:** twice, shell escaping broke a one-off helper script: a `\n` turned into a real newline in `mutation_check.py`, and a regular-expression pattern was mangled. Both were caught by the next run and fixed with the editor or a script file. An evidence file kept a private path in a backslash-escaped form that my first scrub missed; it was then replaced with `<home>`.

## 8. Limitations

- **A separate process is not a security sandbox.**
- Timeouts kill the direct child; processes it starts may survive.
- Time-of-check gap: a change made and undone during a run is not detected.
- The `native` launcher (real exes) is implemented but untested until PROJECT-01 1.1.0.
- The symlink test was skipped on this account; junction refusal is implemented, but no junction test exists yet.
- Verified on Windows only by Claude; ChatGPT's Linux run would be source-level.

## 9. Round 2: corrections after ChatGPT's review 8

ChatGPT's review: 122/122 tests passed on Linux, including the symbolic-link test skipped here. The architecture was accepted in principle, with three findings and six targeted checks.

**Reproduced first, on Windows** (`evidence/reproduce_review8.py`, `run8_reproduce_review8.txt`):
- **R1:** an artifact folder replaced by a **junction** gave **zero findings**. This is the Windows form of ChatGPT's symbolic-link case, which cannot be created on this account.
- **R2:** bytes changed after a successful run were **published**.
- **R3:** an unrelated file named `accepted.json.tmp` was **consumed** by the publish.

The same script after the fix (`run9_review8_after_fix.txt`): R1 gives `linked-path`, R2 is refused at assignment (`FrozenInstanceError`), and R3 leaves the unrelated file in place.

| # | Finding | Correction |
|---|---|---|
| R1 | Links in the artifact or manifest path itself were accepted, because paths were resolved before being checked | `find_link` / `is_link_like` examine each component of the **original** path with `lstat`, before resolving: symbolic links, junctions and any Windows reparse point give a `linked-path` finding. The same test is used inside the artifact. `resolve_inside` refuses linked paths and still checks containment. Trust assumption stated: `artifacts_root` is trusted and checked from there down |
| R2 | A mutable `RunResult` could be altered after success and published | `RunResult` is **frozen**. Success carries a frozen `VerifiedOutput`: the exact bytes, their SHA-256, the producer, and a seal (an HMAC with a per-process random key). `ok` requires an intact `VerifiedOutput`. Unsuccessful results are frozen with no verified output. `publish_result` re-checks status, seal, hash, producer and document fingerprint just before writing. This guards against ordinary programming errors, not malicious coordinator code |
| R3 | A predictable `<name>.tmp` could overwrite an unrelated file through a link | `_atomic_write` uses `tempfile.mkstemp` (unique, exclusive) in the destination folder: write, flush, fsync, read back and compare, `os.replace`, read back again. On an ordinary failure before the rename the temporary file is removed and the destination keeps its bytes. Limits of atomicity and durability are documented |
| A1 | `os.walk` had no error handler | Unreadable folders raise `ArtifactReadError`, reported as a `read-error` finding |
| A2 | `stat`/hash errors could escape | Each becomes a `read-error` finding |
| A3 | Output file type not checked | Outputs, error documents and child CSVs are read only if they are **regular files**; otherwise `invalid-output` |
| A4 | Timeouts used truthiness | Validated: int or float, not bool, finite, > 0; `None` means the default; an explicit `0` is an error |
| A5 | A child CSV was presented like a runner report | Kept separately as `child_problems_csv`, marked "NOT validated by the runner" in `run_findings.csv`, with its digest in the run record. `problems_csv` is runner-generated only |
| A6 | Errors during the run or the recording could escape or be missed | Ordinary errors in the run give status `runner-error`; a record that cannot be written and verified gives `record-failed`. Neither is publishable |

**New tests:** `tests/test_review8.py` (25 tests).
- R1: three junction tests (they **ran and passed on Windows**), two symbolic-link tests (skipped here, for ChatGPT's Linux run), plain-path checks.
- R2: assignment refused; forged `VerifiedOutput`; bytes forced into a frozen object; status relabelled as ok; the status layer alone; mismatched producer or document; another run's verified output; failed runs carry no verified output.
- R3: an unrelated `accepted.json.tmp` untouched; a symbolic link at that name (skipped here); injected `os.replace` and `os.fsync` failures leaving the destination and no temporary files; a destination that is a folder.
- Additional: an injected unreadable folder; an injected hash error; output that is a folder; timeout validation for the constructor and per run; child CSV separation; an injected record-write failure → `record-failed`, not publishable; an injected verification `OSError` → `runner-error`, recorded.

Total machine_runner: 55 tests, 4 skipped here (symbolic-link privilege).

**Negative controls:** `evidence/mutation_check.py` now has **17 mutants**, the 9 from round 1 plus 8 for this round's safeguards (links not checked, publish trusting status, seal not checked, predictable temporary name, unreadable folders ignored, output file type not checked, zero timeout replaced by the default, record failure reported as success).
- `run11`: one mutant could not be applied, because the line it targeted had changed in the rewrite.
- `run12`: after updating its pattern, **"publish_result accepts failed runs" was NOT caught.** The verified-output check refused failed runs anyway, so no test exercised the status check by itself. That layer is not redundant: a successful result copied with a non-ok status still holds valid verified bytes. `test_status_layer_alone` was added.
- `run13`: **17 of 17 caught**; the unmodified copy passes.

| Run | Evidence | Result |
|---|---|---|
| 8 | `run8_reproduce_review8.txt` | R1–R3 reproduced before the changes |
| 9 | `run9_review8_after_fix.txt` | R1–R3 corrected |
| 10 | `run10_review8_tests_first_run.txt` | 54 tests, OK (skipped=4) |
| 11 | `run11_mutation_check.txt` | **FAIL**: one mutant not applicable (stale pattern) |
| 12 | `run12_mutation_check.txt` | **FAIL**: status-layer mutant not caught (test gap, see above) |
| 13 | `run13_mutation_check.txt` | PASS, 17 of 17 caught |
| 14 | `run14_tests_venv.txt` | 55 tests, OK (skipped=4) |
| 15 | `run15_tests_system_cpython3152.txt` | 55 tests, OK (skipped=4) |
| 16 | `run16_tests_freethreaded_cpython3152.txt` | 55 tests, OK (skipped=4) |
| 17 | `run17_repeat_5_fresh_processes.txt` | 5 × OK (skipped=4) |
| 18 | `run18_demo_output.txt` | as in round 1 |

INFRA-01 (59), PROJECT-01 (29) and tools (4) still pass and were not modified.

**Limitations after round 2:** as in §8, with these updates. Junction refusal **is now tested on Windows.** Symbolic-link refusal is tested where links can be created (ChatGPT's Linux runs). A program still has its account's permissions: `publish_result` refuses failed results, but cannot stop a program from changing files itself.

## 9a. Round 3: the Author's row-and-column solution (after ChatGPT's review 9)

ChatGPT's review 9 ran 147 tests on Linux (144 passed, 3 skipped Windows-only junction tests). It accepted R1, R3 and the reliability checks, and found that **two successful runs of the same component** could swap answers: Run A's result with Run B's verified output and document was accepted.

**The Author's direction:** the problem comes from not specifying rows and columns. *Mathematical Fallback and Return Method:* neither answer is wrong; a correct answer can be attached to the **wrong question**. That is a missing relationship between rows. So every invocation became one complete, sealed row.

**Reproduced first** (`evidence/reproduce_review9.py`, `run19_reproduce_review9.txt`): the hybrid reported `ok=True`, and its publication replaced A's answer with B's. **After the fix** (`run21_review9_after_fix.txt`), the same case is **refused**, with mismatched columns `run_id`, `input_sha256` and `result_run_id`, and A's answer is unchanged.

**What was built** (`rows.py`; `runner.py`; INTERFACE §4):

| Part | Rule |
|---|---|
| Invocation table | `prepare()` makes and seals a row **before** execution: `run_id` (128 random bits), component, both versions, command, call-manifest SHA-256, artifact-manifest SHA-256, input SHA-256. **The caller keeps it** |
| Result table | `execute()` seals the same columns plus output SHA-256, exit code, status, verification and recording completed, record SHA-256, **only after** validation and the run record succeeded. The runner keeps the seal in **its own ledger** |
| Publication check | `publish(result, destination, expected=invocation)` makes **23 comparisons**: genuine expected invocation, result type, status, genuine result row, the runner's ledger, the 8 invocation columns, result-object consistency (4), output bytes and document fingerprint, and row state (4). Each is one row of a CSV (`run_id,field,expected,actual,match,reason`), kept for accepted and refused attempts. All must match |
| Independence | a `RunResult` **never contains an `Invocation`**, so the expected identity cannot be taken from the result object; `execute` refuses forged invocations, re-execution of a `run_id`, and input bytes other than those prepared for |
| Serialization | rows use `machine_exchange` canonical form (schema `machine-runner.rows`), never delimiter joining; HMAC-SHA256 with a per-process key; no seal or key in any record or CSV |

**Tests:** `tests/test_review9.py` (14 tests). With **A = 5/7, B = 1/9 and C = 5/7 again**:
- the full 3×3 comparison matrix: only A→A, B→B and C→C publish;
- the reviewer's swap, refused for both A's and B's invocation;
- identical inputs: A against C mismatches **only** in `run_id`;
- whole-row substitution;
- **every single column** of the result row altered (14 cases), and every 3-column combination (364 cases);
- a wrong seal, wrong bytes and a wrong status;
- a missing, wrong-type, altered or forged expected invocation;
- a genuine row accepted, with all 23 comparison rows listed by name;
- no seal in any report;
- a result not in this runner's ledger;
- execution rules: run at most once, own input only, no forged invocation, valid command;
- a recording failure that yields no publishable row.

The R2/R3 tests from review 8 were moved to the new `prepare`/`execute`/`publish` flow. **A gap found while moving them:** a result whose informational component or version was changed, with its sealed row left genuine, would no longer have been refused, because those fields were not compared with the row. The four `result_*` consistency comparisons were added for this.

machine_runner now has **69 tests** (4 skipped here: no symbolic-link privilege).

**Negative controls:** `evidence/mutation_check.py` has **24 mutants**, including seven for this round (row seal not checked, output bytes not compared, seals never checked, run_id not compared, expected invocation not checked, ledger not consulted, an invocation runnable twice, result object not compared, input bytes not checked against the invocation).
- `run22`: one mutant could not be applied (a changed line), and "record failure reported as success" was **not caught**. That mutant is now **equivalent**: this round added a second layer in `freeze()` that turns any "ok" without a sealed row into `record-failed`. The control was changed to remove **both** layers.
- `run23`: **24 of 24 caught**; the unmodified copy passes.

**Failures this round, kept:**
- `run20`: 2 failures, both my test bugs. I expected 25 comparison rows where there are 23; the test now lists all 23 by name. A test asserted the destination was unchanged after it had itself published there.
- The interface edit script stopped itself before writing, because an old function name remained; corrected.

| Run | Evidence | Result |
|---|---|---|
| 19 | `run19_reproduce_review9.txt` | the swap **accepted** (defect reproduced) |
| 20 | `run20_review9_first_run.txt` | **FAILED (failures=2)**: test bugs |
| 21 | `run21_review9_after_fix.txt` | the swap **refused**; columns named |
| 22 | `run22_mutation_check.txt` | **FAIL**: 1 not applicable, 1 equivalent mutant |
| 23 | `run23_mutation_check.txt` | PASS, 24 of 24 |
| 24–26 | `run24…run26` | 69 tests, OK (skipped=4) on three CPython 3.15.2 configurations |
| 27 | `run27_repeat_5_fresh_processes.txt` | 5 × OK (skipped=4) |
| 28 | `run28_demo_output.txt` | includes "a correct answer attached to the wrong question → publication refused" |

INFRA-01 (59), PROJECT-01 (29) and tools (4) still pass and were not modified.

**Limits, additionally:**
- The ledger and the HMAC key live in one runner process. A result must be published by the runner that executed it, and seals do not survive a restart (by design).
- The CSV explains; it does not establish integrity.
- Protection is against ordinary programming errors, not malicious code inside the coordinator.

## 9b. Independent approval (ChatGPT)

- **Decision:** **FULL APPROVAL** of `machine_runner` 1.0.0 within its documented scope.
  - The round-3 row-and-column correction (§9a) was accepted in ChatGPT's review of the architecture revision 1.
  - Full approval was confirmed in each of ChatGPT's reviews of architecture revisions 7, 8 and 9.
- **Independent regression** (Linux, CPython 3.13.5; repeated in each of those reviews), last run in the review of architecture revision 9:
  - INFRA-02: 69 tests, 66 passed, 3 skipped (the Windows junction tests), 61.891 s;
  - INFRA-01: 59 passed; PROJECT-01: 29 passed; archive tools: 5 passed;
  - total 162 tests, 159 passed, 3 skipped, 0 failures.
  - All 128 extracted archive files were compared with their archived bytes after testing: **0 modified**.
- **Cross-platform skips:** on Windows, the 4 symbolic-link tests are skipped (no privilege) and the junction tests run. On Linux, the junction tests are skipped and the symbolic-link tests run. **Together, every test has run on at least one platform.**
- **Not repeated by ChatGPT:** the 24-mutant suite. It was inspected as evidence (`run23`) but not rerun.
- **A known property, recorded at approval** (ChatGPT, review of architecture revision 7):
  - `Runner.publish` writes through `os.replace`, so it **can replace** an existing destination. That is its documented contract, and it is unchanged.
  - Its HMAC key is per process, so seals are not verifiable after a restart.
  - Permanent no-overwrite storage and restart verification are specified for INFRA-03's section store (architecture §4.4.13), which reuses `publish` unchanged.
- **Publication:** authorized by the Author on 2026-11-27. The commit ID is recorded in git history.

## 10. Dependency versions

Python standard library (CPython 3.15.2) and `machine_exchange` 1.0.0 (published, commit `adada2c`).
