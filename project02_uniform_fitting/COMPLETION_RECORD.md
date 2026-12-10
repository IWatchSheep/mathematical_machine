# PROJECT-02 — Completion Record

**Status (2026-12-10): PROJECT-02 version 1.0.1 is accepted (§16). Its authoritative source commit and its release evidence are published (§17, §18), publication commit `76cbd2403515c9ce94029c450afe4d5c9ac08032`. The executable binary is not a Git object and was not uploaded as a GitHub Release asset. Version 1.0.0 remains the previously published executable release and must not be rebuilt.**

**Status (2026-12-02): PUBLISHED. PROJECT-02 version 1.0.0 is accepted and published for the verified Windows 11 AMD64 environment (§14, §15), commit `6ce4845ca44002ee6d00d231d13ab3ce54bca9a6`. The accepted executable must not be rebuilt.**

Stage 1 (the mathematical core) is accepted (§6) and committed (`c646f1f`). Stage 2 (the production container and the CLI, §7) is accepted (§8). Authorized by the Author on 2026-11-28, after PROJECT-01 1.1.0's full acceptance. Implemented by Claude (Opus 5.5); reviewed by ChatGPT. Sections 9 through 11 record the executable work as it stood while it was in progress.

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

## 7. Stage 2: the production container and the CLI (submitted for review)

Authorized by the Author on 2026-11-28 with stage 1's acceptance. Authority: README §G.5.2, ChatGPT's stage-2 assignment.

### 7.1 Files

| File | Purpose |
|---|---|
| `container/rules_source.py` | the rule document `project02.io` 1.0.0, built from §G.5.2 (rule language 1.1.0) |
| `container/reference_source.py` | the approved architecture reference as **literal rows**, transcribed separately (it imports nothing of the rules) |
| `container/make_container.py` | writes and verifies `project02_rules.json` (`80aaea1790c83e2e830a5f3533770a6f03085728fbb7d2003828c572e7c535ca`) and `project02_reference.json` (`e3a28d38e742f86ad4899c74763f13a1cdd26348e8152b802c80b083d087ed20`); never overwrites |
| `cli.py` | the three commands; the category-E checks; original locations; C7 |
| `tests/expected_cli.py` | requests and README-derived expected results; the refusal tables |
| `tests/test_cli.py`, `tests/artifact_lab.py`, `tests/test_runner_store.py` | the container, the CLI, V1–V8 through the CLI, errors; INFRA-02 runs and INFRA-03 STORE/LOAD (source launcher; the native classes wait for stage 3) |
| `evidence/mutation_check_cli.py` | the CLI mutation check |
| root `.gitattributes` | LF for `container/*.py`, `-text` for `container/*.json` (set before they were written) |

The sorter was **not** changed: every requirement is expressible in rule language 1.1.0 or is category E. S.OP.CHECK passed **at the first attempt with no findings**, in both gates.

### 7.2 Transcription readings (for review; *I guess* where §G.5.2 is not explicit)

| # | Reading |
|---|---|
| R-1 | OFFSET is not a rule-language type: `Lattice.offset` is RAT (u) with S.C.nonneg and the relation offset < width (CONTAINER.md: "OFFSET as a relation") |
| R-2 | `Fit.row_id` "C: from fit-rows" has no same-row controller, so it is optional (CR-08), as is its FK to Row |
| R-3 | P02.V1 is the relation Sound.start < end; Group.span_start < span_end likewise |
| R-4 | P02.E2 is the list constraint S.C.strictly-increasing on BoundarySet.points |
| R-5 | `Gap.gap` > 0 is RAT with S.C.nonneg and S.C.nonzero |
| R-6 | *I guess* implied FKs not written in §G.5.2: Group→Row, Boundary→Fit, Fit.lattice_id→Lattice (optional), Gap→Fit, SkeletonBlock→GroupSkeleton |
| R-7 | *I guess* two bundle fields §G.5.2's command table does not list but its own tables need: SkeletonResult `blocks` (P02.V8 verifies blocks) and FitSetResult `boundaries` (Membership's FK targets Boundary) |
| R-8 | FitSetResult `lattices`, `memberships`, `gaps`, `boundaries`: required, min_rows 0 (every set may be unconstrained) |
| R-9 | "chains: P01 Chain" is the table `Chain`, architecture id P01.T.Chain |
| R-10 | `modes` is a required scalar LIST⟨ENUM(G, S)⟩; non-emptiness and no repeats are checked by the CLI |

### 7.3 Verification

| Check | Result |
|---|---|
| container | the files are exactly the two transcriptions; S.OP.CHECK passes; the reference does not import the rules; **the conformity gate refuses** a reference differing in one column type, one unit, one relation, one condition, one FK or one bundle field; only the production rule set; an altered container is `NotApproved` and exit 1 |
| acceptance examples (README values) | X-FIT-M and X-FIT-M-G (§G.7.2 A in full), X-SKEL-M (M-A4), X-SKEL-GAP (§G.5.2 C), X-SKEL-AR18 (AR-18), X-SET (N-2, 06 §3, negative coordinates), X-FIT-ORDER (key order) |
| copies, order, provenance | Row and Sound copied exactly, `attribute` included; request order irrelevant; canonical, deterministic, provenance; every expected result passes TAG → SORT as an output section; fitted and unconstrained rows carry exactly their conditional fields |
| P02.V1 … V7 through the CLI | all 497 enumerated rows (5 requests of up to 100 rows), both modes, against the oracle width; native indices = (t − φ)/w; gcd of multiples 1; 0 ≤ φ < w; integer G/S ratio; no overlapping groups |
| P02.V8 through the CLI | all 497 rows (249 requests): blocks against an independent walk, block indices, n, Σ lengths, cuts = partial sums |
| negative coordinates | a row on [−7/2, −1/2]: width 3/2, offset 1, natives −3, −2, −1 |
| refusals (17 + 5 raw) | each with exit 2, category, kind and its original location decided beforehand; the missing wire `mode` refused (never defaulted); C7 (an exact answer of 4 205 digits) → UnsupportedInput |
| integration (source launcher) | every example through INFRA-02: status ok, the expected result, invocation/row/provenance agreement; STORE and LOAD of every result; `section-exists`; another run's answer refused (`publication-refused`); a wrong-command request rejected; a program-level refusal with its own problems CSV; a float refused by the runner; an altered section refused on LOAD; tampering (modified, missing, unexpected file; altered manifest) refused |

**Mutation check of `cli.py`:**
- Run 1 (`mutation_cli_run1.csv`): 27 mutants, **24 caught**. The three survivors, each followed up:
  - (2) "the culprit is the last sound": every index-gap case had a single offending sound. A case with two was added (`E1-group-index-gap-two`);
  - (3) "a row without sounds accepted": **equivalent**, because the core's `RowData` already refuses a row with no groups, at the same location. The duplicate CLI check was removed, and the mutant with it;
  - (18) "result not normalized": it survived because the operations kept SORT's key order in every test. Row ids `a` and `a-b` sort differently from their set ids (`a-b.G` < `a.G`), so normalization does matter. The example `X-FIT-ORDER` was added.
- Run 2 (`mutation_cli_run2.csv`): 26 mutants, **26/26 caught** (`run16_mutation_check_cli.txt`).

**Runs:**
- `run12_cli_tests_first_run.txt`: **4 failures**, three wrong expectations and one CLI bug (§7.4);
- `run13_runner_store_first_run.txt`: **errors**, test data (§7.4);
- `run15_protected_fingerprints_stage2.txt`: the accepted stage-1 core `2a92e8f7…386f` (working tree = commit), the sorter `e24a99c1…`, PROJECT-01's exe manifest `e0436267…`, and PROJECT-01, INFRA-01/02/03 and tools all unchanged;
- regression: Windows 11, CPython 3.15.2, each suite in its own run (`run17_regression_*.txt`), no executable enabled: INFRA-01 59 OK; INFRA-02 69 OK (4 skipped, symbolic links); INFRA-03 243 OK; tools 5 OK; PROJECT-01 109 OK (17 skip entries, its executable classes without the environment variables); PROJECT-02 75 OK (8 skip entries: the stage-3 native classes and the library test on the source launcher). 0 failures. The review archive's `TEST_RESULTS.csv` (built with PROJECT-01's executable enabled) lists every test's outcome.

### 7.4 Failures and corrections (kept in `evidence/`)

- **run 12**, `test_cli`, first run:
  - **a CLI bug:** for a foreign-key rejection, the sorter names the column as a list (`[row_id]`), and the location became `….[row_id]`. Fixed by `_column_suffix`: one column gives `.row_id`; several columns give none;
  - **three wrong expectations:**
    - an end ≤ start rejection is located more precisely than expected (`.end`);
    - a repeated key is reported at the first row with it, at the conflicting cell (`.start`). This is now a stated limitation (C4);
    - a hand-arithmetic error: −7/2 mod 3/2 is 1, not 1/2.
- **run 13**, integration, first run:
  - the X-SET request wrote the point −1 as a Python `int`. The generated schema requires an exact `Fraction` for TIME, so `SCHEMA.encode` refused it; the CLI tests had not shown this because they bypass the value checks. The request now uses `F(-1)`;
  - a runner test sent a non-canonical request, which INFRA-02 refuses before running it. It now uses INFRA-01's canonical `encode_document`.
- **CLI draft, before any run:** a self-review found three bugs:
  - the "first" sound was chosen by comparing path strings (`[10]` < `[2]`);
  - the phase check walked the rows in key order;
  - the size check could call `str()` on a huge integer.

  All three were fixed before the first run.

### 7.5 Limitations (stage 2)

- C4: for a repeated key, the location names the first row with that key.
- C5 is an interpretation (*I guess*), as are R-6 and R-7.
- The native executable is stage 3; its classes are skipped until then.

## 8. Stage-2 acceptance

**ChatGPT: FULL STAGE-2 APPROVAL** (review archive `b7b9a1e5…d06f`, compared directly against the accepted stage-1 archive `545108d2…68fa`):
- accepted: the production container (rules `80aaea17…35ca`, reference `e3a28d38…ed20`), the architecture reference, the CLI, the readings R-1 … R-10 (including the five implied FKs and the two added result fields), and the decisions C1 … C7;
- runner and section-storage integration accepted at source level;
- ChatGPT's independent experiments through `compute` and the self-check: 150 supplied boundary sets and 40 skeleton requests (seed 20261128), all passed; the regression of all six suites: 560 executed, 536 passed, 0 failures.

**Clarifications recorded with the approval:**
- every wire BoundarySet needs an explicit mode;
- a skeleton request allows at most one row per phase, while the episode model's "exactly one A row and one B row" stays a separate, later requirement;
- the first-row convention for a repeated key is the documented diagnostic convention;
- the 4 000-digit limit is an engineering limit: oversized exact results are refused, never rounded.

**README §G.5.2** was synchronized with R-6, R-7, R-8 and C5 (marked "accepted R-n"); the mathematical study is unchanged.

**Protected from here on** (with the stage-1 core `2a92e8f7…386f`): `cli.py` and `container/` as committed.

## 9. Stage 3: the executable (candidate, submitted for review)

Authorized by the Author on 2026-11-28 with stage 2's acceptance.

**Why a candidate first:** the final executable must be built from committed bytes, and the stage-3 packaging code (below) is new and not yet reviewed. As for PROJECT-01, a candidate is built from the working tree and tested natively. After review and the Author's commit authorization, the final executable is built from the commit, its evidence records are reviewed, and then come the backups and the restore test.

### 9.1 Packaging, reusing PROJECT-01's accepted procedure

| File | What it does |
|---|---|
| `packaging/exe_entry.py` | calls `cli.main(..., artifact_version="1.0.0")` |
| `packaging/build_exe.py` | loads PROJECT-01's accepted `build_exe.py` as its **own module object**, sets PROJECT-02's names (`PACKAGES` + `project02_uniform_fitting`, the entry, the recipe files), and reuses its accepted functions unchanged. Its own `main` adds three refusals: the PROJECT-02 stage-1 core must be the accepted one; the PROJECT-01 files must equal PROJECT-01's accepted commit `d0cb00c`; the container must have the trusted digests. The recipe files it checks are its own script, PROJECT-01's `build_exe.py` and PROJECT-01's pinned requirements |
| `packaging/backup_artifact.py` | loads PROJECT-01's accepted `backup_artifact.py` the same way, with component `P02`, folders `project02/v<version>/` and index format `project02.records-index/1.0.0`; everything else is PROJECT-01's |
| `tests/test_packaging.py` | 6 tests: PROJECT-02's names are set; **PROJECT-01's own module objects keep PROJECT-01's names**; the loaded PROJECT-01 files are byte-identical to PROJECT-01's accepted final records; the stage-1 pins; the reused backup tool writes `project02/v1.0.0/` beside an existing PROJECT-01 backup, which stays untouched; a PROJECT-01 index is refused |

### 9.2 Candidates (working tree; neither is the final executable)

| | `p02-cand1` | `p02-cand2` |
|---|---|---|
| source | working tree, parent `e42de01` | the same, after the data-file fix |
| source fingerprint | `647b5b95…abac` (44 files, entry included) | `647b5b95…abac`, the same: only the build script changed, a recipe file outside the snapshot (its hash is in the build record's `recipe_files`) |
| refusal checks | all passed: sorter frozen, P01 files = `d0cb00c` (7 files), container digests trusted, pins exact | all passed |
| artifact | 66 files, manifest `e1382f11…a9a8` | **62 files**, 23 972 108 bytes, manifest `e23ce39e…521a`, `.exe` `129ba2e1…939f` |
| native tests | 12/12 native tests pass (`run18`) | all pass, the new refusal sweep included (`run19`) |

**Finding on candidate 1, corrected in candidate 2:** `--add-data` named the whole `container/` folder, so the artifact carried the container's Python **source** (`rules_source.py`, `reference_source.py`, `make_container.py`, `__init__.py`) as inert data, beside the two documents it needs. Those files never ran, but they do not belong in the artifact. Candidate 2 adds only `project02_rules.json` and `project02_reference.json`: 62 files, and the only container files are those two.

### 9.3 Native verification of candidate 2 (Claude, Windows 11; not independently executed)

Through INFRA-02 with `launcher` `native` (`tests/test_runner_store.py`, `NativeOnedir` and `NativeOnedirTampering`):
- **commands and results:** all three commands; every acceptance example of `expected_cli.py` (the master example, the skeletons, the supplied sets with negative coordinates, the key-order example), with exact rationals, canonical output and provenance (P02, 1.0.0, artifact 1.0.0);
- **refusals:** **every refusal of `expected_cli.REFUSALS` through the executable** (exit 2, category and original location, the program's own problems CSV); a float refused by the runner;
- **storage and identity:** STORE and LOAD of every real result; `section-exists`; another run's answer refused; an altered stored section refused on LOAD;
- **tampering:** a modified `.exe`, a **modified library with the `.exe` unchanged**, a missing file, an unexpected file and an altered manifest are each refused before execution.

### 9.4 Regression and protected fingerprints

- `run22_regression_*.txt`: INFRA-01 59 OK; INFRA-02 69 OK (4 skipped); INFRA-03 243 OK; tools 5 OK; PROJECT-01 109 OK (17 skip entries); PROJECT-02 82 OK (8 skip entries without `P02_EXE_ARTIFACT`). 0 failures.
- `run21_protected_fingerprints_stage3.txt`: everything unchanged:
  - INFRA-01/02/03, PROJECT-01 and tools since `e42de01`;
  - PROJECT-02 `core.py`, `cli.py` and both container documents since their accepted commits;
  - the sorter `e24a99c1…`;
  - PROJECT-01's exe manifest `e0436267…`.

### 9.5 Next (after review)

1. Commit the stage-3 packaging and tests (Author's authorization).
2. Build the final onedir executable from that commit.
3. Run the native tests on it.
4. Preserve it in `dist/project02/v1.0.0/`.
5. Prepare the evidence records and the proposed index, and submit them for review.
6. After review, make both backups and run the restore test from the external copy.

## 10. Stopping point (2026-11-28)

**ChatGPT approved the stage-3 packaging and candidate 2** (review archive `5e50a04e0bdaec1437f26e0c7cbe0178f08077f5a62ba6aca23ab51c7ae1dcda`); no further packaging corrections are required. Work stopped here at the Author's request, before any further build.

**State:** stage 1 committed (`c646f1f`), stage 2 committed (`e42de01`); the approved stage-3 files are in the working tree, not yet committed. The frozen sorter is `e24a99c1…5dd7`.

**Next:**
1. Commit the approved stage-3 packaging.
2. Build the final onedir executable from that exact commit.
3. Run the native verification.
4. Preserve it in `dist/project02/v1.0.0/`.
5. Prepare the evidence records and the proposed index for review.
6. Make the two backups and run the restore test.
7. Final acceptance.

## 11. Notes recorded with the stage-3 packaging commit

### 11.1 Duplicate test collection

`tests/test_cli.py` imports `Exhaustive` from `tests/test_core.py`. Unittest discovery therefore collects those five test methods twice. A reported execution count is not necessarily a count of unique tests. The previously accepted test implementation remains unchanged for this release.

### 11.2 README §G introductory status

The opening of README §G still says that INFRA-03 is not built and that PROJECT-02 through PROJECT-10 are only planned. Later sections (§F.0, §G.2 and §G.5.2) record the accepted infrastructure and PROJECT-02's accepted core and CLI. This discrepancy is recorded for correction during the final PROJECT-02 documentation update. This packaging commit does not change the README.

## 12. Executable identity, trusted records, backups and restoration

Prepared after ChatGPT accepted the runtime investigation. These documentation changes are in the working tree and are not committed. Full final acceptance is not declared.

**Accepted identities**

| Identity | Kind | Value |
|---|---|---|
| source commit | Git commit | `c1c59fd6f10afd27d626faffda4bdb8b77426304` |
| committed-source snapshot (44 files) | SHA-256 | `e4f737512bd365a88a3306504b06658664b07c0f8f40ae58c82b9983eeac9570` |
| executable | SHA-256 | `fa9799fab0038078d956b339a003b61ec7e480b39422e6c47b758ca681ba1010` |
| artifact manifest | SHA-256 | `52ee92bad2c9fb9de5f4661db65ff9344632713fb53a0b09cf0af8424969b9e4` |
| records index (63 records), designated trusted | SHA-256 | `e1da95da7bfcfdf86c5696be3ed6f7e2a6f029beb7f72da0bf260bcbbebb5992` |

Before the backups, the release was checked again: 22 artifact files, the manifest, the executable, all 63 indexed records, the records index, the 44-file source snapshot, the git bundle (clone HEAD equals the source commit, `fsck` exit 0), the five-file mathematical core `2a92e8f7…386f`, both production container documents, and the frozen sorter `e24a99c1…5dd7`. There were no discrepancies. The records index bytes were unchanged, so the fingerprint ChatGPT approved is now designated trusted configuration. The indexed records were not modified.

**Supplemental runtime investigation.** Kept at `evidence/v1.0.0/runtime_investigation/`, outside the trusted records. Its index is `evidence/v1.0.0/runtime_investigation_index.json`, format `project02.runtime-investigation-index/1.0.0`, SHA-256 `a54e9f4217ff596e92a6813e5766dc6a290620a49e6b10e83c639b88fec80d92` (3 files). The index names the executable, the manifest and the trusted records index above. ChatGPT accepted the explanation of the 40 omitted Windows DLLs and accepted the 22-file artifact for this Windows 11 AMD64 computer. No rebuild was made, and those DLLs were not added back. ChatGPT did not itself run the Windows isolation tests.

**Verified environment.** Windows 11, version 10.0.26300, 64-bit AMD64 (PE machine `0x8664`). The executable was not run on a second computer, on Windows 10, or on a 32-bit or ARM installation. Portability beyond this computer has not been established.

**Backups.** Made with the accepted PROJECT-02 wrapper around PROJECT-01's frozen backup tool, into the two locations the Author authorized on 2026-11-28 for every later executable. The external drive was used only after its existing PROJECT-01 1.1.0 backup verified against `e0436267…5427` and `e5b42e21…113a` (62 files, 0 findings). The earlier local PROJECT-01 backup folder was not present on this computer; nothing of PROJECT-01 was deleted or overwritten. That local copy was later recovered from the external backup (§13). Each PROJECT-02 backup then verified at creation and again separately: 22 artifact files, 0 findings. The supplemental investigation was copied beside each backup, not into the folder the frozen tool verifies, and each copy verified against the supplemental index. After both backups, the external PROJECT-01 backup still verified (62 files, 0 findings). Reports: `evidence/v1.0.0/final/backups/`. Private paths are not recorded here.

**Restoration from the external backup** (`final/restore_test.py`, label `p02-external1`):

| Step | Result |
|---|---|
| external backup and supplemental evidence, before the restore | pass, 0 findings |
| restored copy of the release and the investigation | pass, 0 findings |
| `dist/` renamed away, so the tests could not use the original executable | pass |
| 13 native acceptance tests on the restored executable | pass, 13/13 in 13.787s |
| restored release and investigation after the tests | pass, 0 findings |
| `dist/` returned and verified; executable hash unchanged | pass |
| external backup and supplemental evidence after the test | pass, 0 findings |
| original trusted records index | unchanged |

The original artifact was not deleted.

**Regression after the restoration.** All six suites passed with the protected fingerprints identical before and after: the executable, the manifest, the trusted records index, the mathematical core, both container documents, the frozen sorter and the 44-file source snapshot. machine_exchange 59 passed; machine_runner 65 passed and 4 method skips (this account cannot create symbolic links); machine_sorter 243 passed; PROJECT-01 109 passed, 9 method skips and 1 class skip (no onefile executable is configured); PROJECT-02 88 passed and 1 method skip (the source launcher has no separate library); tools 5 passed. No failures. The five PROJECT-02 exhaustive methods are collected twice, as recorded in §11.1.

**Still required before final acceptance.** ChatGPT's review of this backup, restoration and documentation evidence. No publication, and no commit of these documentation updates, until that review and the Author's authorization. PROJECT-03 has not been started.

## 13. Supplemental link check, local PROJECT-01 recovery, and one wording clarification

ChatGPT's review of archive `3ab3c2fa…d236` accepted the backup and restoration evidence and found that `preserve_supplemental.py` treated a linked investigation directory or a linked supplemental index as verified. The helper now uses INFRA-02 `find_link` and `is_link_like`, and judges those paths before opening them. It refuses a linked supplemental folder, a linked investigation folder, a linked nested folder, a linked or hard-linked index, and a linked or hard-linked investigation file. The frozen backup tool was not modified. The indexed investigation files were not modified. Focused tests are in `tests/test_supplemental_preservation.py`; on this computer the three symbolic-link cases are skipped because this account cannot create symbolic links, and the junction and hard-link cases passed. Both existing supplemental copies were checked again with the corrected helper and still verify. They were not replaced. The new reports are `local_supplemental_reverify.json` and `external_supplemental_reverify.json`.

The local PROJECT-01 1.1.0 backup, absent after the reformat, was recovered from the verified external backup with PROJECT-01's accepted `backup` procedure. The external backup verified before and after (62 files, 0 findings). The local destination was absent. The recovered copy verifies against manifest `e0436267…5427` and records index `e5b42e21…113a`, and its files are not links or hard links. The local PROJECT-02 backup still verifies. The accepted PROJECT-01 executable was not rebuilt. Evidence: `project01_ordered_units/evidence/v1.1.0/final/backups/local_recovery.json`.

One wording clarification, kept outside the indexed investigation: the final binaries declare 14 API-set imports. Thirteen of those names are among the 40 omitted files. `api-ms-win-core-path-l1-1-0.dll` is one of the 14 declared imports and is not one of the 40. See `evidence/v1.0.0/api_set_clarification.md`. This does not change the runtime acceptance of the 22-file artifact.

After these corrections the six suites passed again. The protected fingerprints were identical before and after. PROJECT-02 ran 101 tests: 97 passed and 4 method skips (the source-launcher library test, and three symbolic-link tests this account cannot create). No failures.

## 14. Final independent acceptance (ChatGPT, 2026-12-02)

**FULL ACCEPTANCE. PROJECT-02 version 1.0.0 is technically accepted** for the verified Windows 11 AMD64 environment. Publication of this record and the release evidence is pending the Author's authorization. This section supersedes the "still required" note in §12. PROJECT-03 has not been started.

**Accepted review archive:** `279065e83f24435968a4ed19340abc211eacbd601d9c83a3635fe0ecac850912` (4,297,685 bytes, 586 members, 584 indexed files, all sizes and hashes verified).

**Accepted identities**

| Identity | Kind | Value |
|---|---|---|
| source commit | Git commit | `c1c59fd6f10afd27d626faffda4bdb8b77426304` |
| committed-source snapshot (44 files) | SHA-256 | `e4f737512bd365a88a3306504b06658664b07c0f8f40ae58c82b9983eeac9570` |
| executable | SHA-256 | `fa9799fab0038078d956b339a003b61ec7e480b39422e6c47b758ca681ba1010` |
| artifact manifest | SHA-256 | `52ee92bad2c9fb9de5f4661db65ff9344632713fb53a0b09cf0af8424969b9e4` |
| trusted release records index | SHA-256 | `e1da95da7bfcfdf86c5696be3ed6f7e2a6f029beb7f72da0bf260bcbbebb5992` |
| supplemental runtime investigation index | SHA-256 | `a54e9f4217ff596e92a6813e5766dc6a290620a49e6b10e83c639b88fec80d92` |
| frozen sorter | SHA-256 | `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` |
| protected mathematical core | SHA-256 | `2a92e8f711db5582c6f596a935b8fcb920864ed1fef6973e355caa59767f386f` |

The trusted records and the supplemental investigation were not altered for this acceptance. The executable was not rebuilt.

**Independent Linux regression** (CPython 3.13.5), not including a second count of the focused preservation tests:

| Suite | Executions | Passed | Method skips |
|---|---|---|---|
| machine_exchange | 59 | 59 | 0 |
| machine_runner | 69 | 66 | 3 |
| machine_sorter | 243 | 243 | 0 |
| project01_ordered_units | 109 | 95 | 14 |
| project02_uniform_fitting | 94 | 87 | 7 |
| tools | 5 | 5 | 0 |
| Total | 579 | 555 | 24 |

Three further class-level skips. Zero failures and zero errors. ChatGPT also ran the twelve focused supplemental tests separately: 12 passed, 0 skips, including the three symbolic-link cases that this Windows account cannot create.

**Scope of the acceptance.** ChatGPT verified the submitted source, the mathematical regression, the archive integrity and the release evidence. Native Windows execution and the physical backup checks were performed on this computer and are recorded here. Second-computer portability has not been established. The executable was not run on Windows 10, 32-bit Windows, or ARM Windows.

**Backups confirmed again** on 2026-12-02, after this acceptance, with 0 findings: PROJECT-01 local and external (62 files each, manifest `e0436267…5427`, records index `e5b42e21…113a`); PROJECT-02 local and external (22 files each, manifest `52ee92ba…b9e4`, records index `e1da95da…5992`); both supplemental copies against `a54e9f42…0d92`. No backup was replaced.

**Known limits, retained.** Native Windows execution was not repeated by ChatGPT. Portability beyond this computer is unverified. The 22-file artifact is the accepted one; the 40 Windows API-set DLLs omitted from candidate 2 are not part of it (`api_set_clarification.md`). The executable and the backup mechanisms are not security sandboxes.

**Publication checkpoint, this computer** (CPython 3.15.2, Windows 11 AMD64). The six suites passed again after the acceptance above was recorded, and the protected fingerprints were identical before and after. Counts: machine_exchange 59 passed; machine_runner 69 executions, 65 passed, 4 method skips; machine_sorter 243 passed; project01_ordered_units 118 executions, 109 passed, 9 method skips, plus 1 class skip; project02_uniform_fitting 101 executions, 97 passed, 4 method skips; tools 5 passed. Zero failures. The three PROJECT-02 method skips are symbolic links this account cannot create; ChatGPT's Linux run passed those cases.

## 15. Publication (Author authorized, 2026-12-02)

This section records the publication that §14 said was still pending. §14 is unchanged.

| Fact | Value |
|---|---|
| publication commit | `6ce4845ca44002ee6d00d231d13ab3ce54bca9a6` |
| parent | `c1c59fd6f10afd27d626faffda4bdb8b77426304` |
| files in that commit | 99, the reviewed set |
| local `main` and `origin/main` | both that commit |

The push also published three earlier local commits that were not yet on GitHub: `c646f1f` (stage 1), `e42de01` (stage 2) and `c1c59fd` (stage 3).

ChatGPT's publication review archive was `789ff4abb532581b56e582a973fee2a6342c470bd16f8e2108ed54c4c52dc04f` (8,474,548 bytes). The later retrospective audit, `88a62cf41af5219960619c8915d64f977e350b3e4908b260d506a7e469a81ee1` (4,315,431 bytes), was accepted and did not change the mathematics.

The protected identities in §14 were rechecked after the push and were unchanged. The executable was not rebuilt. Portability beyond this Windows 11 AMD64 computer remains unverified. PROJECT-03 had not been started at publication.

## 16. Version 1.0.1 acceptance and local promotion (Author authorized, 2026-12-10)

Authorization `AUTHOR-P10-P02-RELEASE-PROMOTION-2026-12-10-01`. §14 and §15 are unchanged. Version 1.0.0 remains the published release. Version 1.0.1 is accepted and locally promoted into `dist/`. It is not published. No publication commit is recorded.

**Independent acceptance.** ChatGPT accepted the permanent-backup and runtime-restoration evidence within the reviewed scope. Review archive `a7afb2df8f5fbc9b89db557656514eff1a6f380d3bc1cae4c140f73d086b7135` (248,463 bytes; 78 unique members; 77/77 outer checksums; ZIP integrity passed; 58/58 records-index fingerprints and sizes matched; complete records-index path coverage; 45 preserved source snapshot files). Nine backup and restoration verification reports recorded successful verification and zero findings. Eleven recorded restored native tests passed without skips. Backup inventory arithmetic reconciled exactly. The before and after candidate identity records matched. ChatGPT inspected the submitted records, the source snapshot and the manifests. ChatGPT did not execute the Windows executable and did not inspect the physical backup devices. The build review archive `233631269960e69ad2154fbc3b0d6354059ced15b636eefbb5b1f4d2cca46d24` (32,684 bytes) remains preserved. The executable was not rebuilt for this promotion.

**Accepted identities**

| Identity | Kind | Value |
|---|---|---|
| artifact version | version | `1.0.1` |
| interface version | version | `1.0.0` |
| source commit | Git commit | `56ad7727cdc823569f4faa22ebec89e809caa5a4` |
| committed-source snapshot (45 files) | SHA-256 | `6194035170b3b6f43018b120c4ffe9ecdfd08e88bad0384cc9cfaeb4ce89f3d1` |
| executable | SHA-256 | `ff2dad5453efeace9f892b69449f778fb27eae3ff9cb0381631d2f71f62333f1` |
| artifact manifest | SHA-256 | `06d9d30c7890cb90688ec85f9cc736a7f065a13c55eb760d194610e77081cfee` |
| records index (58 records), designated trusted for artifact 1.0.1 | SHA-256 | `5e9be1559d9d407a18e0bdfb89eaa5421325cb5a7104b688fcb822f112512730` |
| trusted release records index for artifact 1.0.1 | SHA-256 | `5e9be1559d9d407a18e0bdfb89eaa5421325cb5a7104b688fcb822f112512730` |
| frozen sorter | SHA-256 | `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` |
| protected mathematical core | SHA-256 | `2a92e8f711db5582c6f596a935b8fcb920864ed1fef6973e355caa59767f386f` |

The records-index bytes are the bytes ChatGPT accepted. They were not regenerated, and the indexed records were not modified. Inside those sealed bytes, `source_commit.txt` still says the index was proposed and that distribution promotion had not happened. That sentence describes the collection when it was sealed. This section designates those unchanged bytes as the trusted records index for version 1.0.1. The file is `evidence/v1.0.1/final/records_index.json`, with the indexed records beside it. The version 1.0.0 index `e1da95da7bfcfdf86c5696be3ed6f7e2a6f029beb7f72da0bf260bcbbebb5992` remains the first trusted-index row in this record. The existing nine-release checker reads that first row for every version named in this file, so it still selects the 1.0.0 index. Version 1.0.1 was not added to that checker's release list.

**Local promotion.** The accepted staged release was copied to `dist/project02/v1.0.1/` and verified against manifest `06d9d30c7890cb90688ec85f9cc736a7f065a13c55eb760d194610e77081cfee` (22 artifact files, 0 findings). `dist/project02/v1.0.0/` was not overwritten. The nine previously accepted executables were hashed again and were unchanged. Both permanent copies of version 1.0.1 and of version 1.0.0 were verified again, each with 0 findings. Those backups were not replaced. Private paths are not recorded here.

**Publication.** Not done. Version 1.0.1 is accepted and present in `dist/`. It is not published. PROJECT-04, PROJECT-07, PROJECT-08, PROJECT-09 and PROJECT-10 are not accepted by this record. Checkpoint A was not generated.

## 17. Publication of version 1.0.1 source and evidence (Author authorized, 2026-12-10)

Authorization `AUTHOR-P10-P02-PUBLICATION-AND-CHECKPOINT-A-2026-12-10-01`. Choice A. §14 and §15 are unchanged. §16 remains the acceptance and local promotion. Its statement that publication was not done describes the state before this section. This section records the publication.

**Source commit.** `56ad7727cdc823569f4faa22ebec89e809caa5a4` is published unchanged. Its parent on `main` was `77ddbcea9394914a9e86550c365bd88385c2ba6b`. It was not rewritten. It is the only commit between that parent and this publication commit. It adds 30 paths and modifies none.

Nine of those paths are the PROJECT-02 1.0.1 release source and the checkpoint runner: `project02_uniform_fitting/cli_1_0_1.py`, `project02_uniform_fitting/packaging/exe_entry_1_0_1.py`, `project02_uniform_fitting/packaging/build_exe_1_0_1.py`, `project02_uniform_fitting/tests/test_candidate_executable.py`, `run_all_checks.py`, `tools/candidate_packaging.py`, `tools/candidate_executable_tests.py`, `tools/tests/test_candidate_packaging.py` and `tools/tests/test_run_all_checks.py`.

Twenty-one paths are unfinished candidate sources for PROJECT-04, PROJECT-07, PROJECT-08, PROJECT-09 and PROJECT-10. They are published as development source. Their executable releases are not accepted. This publication does not accept PROJECT-04, PROJECT-07, PROJECT-08, PROJECT-09 or PROJECT-10.

Verified Git blob sizes in that commit: `project09_common_representations/container/project09_rules_0.3.0.json` is 59,789 bytes and is the largest of the 30 blobs. `tools/candidate_packaging.py` is 31,311 bytes. An earlier summary that called 31,311 the largest blob was wrong.

**This commit.** It publishes this completion record and the 59 accepted evidence files at `evidence/v1.0.1/final/`. The records-index bytes `5e9be1559d9d407a18e0bdfb89eaa5421325cb5a7104b688fcb822f112512730` were not regenerated. The indexed records were not modified. `source_commit.txt` inside those bytes still says the index was proposed and that publication had not happened. That sentence describes the sealed collection. This section publishes those unchanged bytes.

**Executable binary.** The version 1.0.1 executable is not in Git. It was not uploaded as a GitHub Release asset. Its accepted SHA-256 remains `ff2dad5453efeace9f892b69449f778fb27eae3ff9cb0381631d2f71f62333f1`. It remains the local file in `dist/project02/v1.0.1/`. Version 1.0.0 remains `fa9799fab0038078d956b339a003b61ec7e480b39422e6c47b758ca681ba1010` and was not replaced.

**Destination.** `https://github.com/IWatchSheep/mathematical_machine.git`, branch `main`, fast-forward from `77ddbcea9394914a9e86550c365bd88385c2ba6b`. The publication commit is the child of `56ad7727cdc823569f4faa22ebec89e809caa5a4` that contains this section. Its hash is recorded after `git ls-remote` confirms `refs/heads/main`, because writing the hash into this commit would change it.

The historical nine-release checker is not part of this commit and was not modified. Its first trusted-index row remains the version 1.0.0 index `e1da95da7bfcfdf86c5696be3ed6f7e2a6f029beb7f72da0bf260bcbbebb5992`. Version 1.0.1 is not in that checker's release list.

Git author and committer remain the identity already on `main`: `IWatchSheep <171172067+IWatchSheep@users.noreply.github.com>`.

## 18. Confirmed publication identity (2026-12-10)

This section names the publication commit that §17 said would be recorded after `git ls-remote` confirmed `refs/heads/main`. §14, §15, §16 and the publication text in §17 are unchanged. The publication commit was not rewritten.

| Fact | Value |
|---|---|
| publication commit | `76cbd2403515c9ce94029c450afe4d5c9ac08032` |
| parent | `56ad7727cdc823569f4faa22ebec89e809caa5a4` |
| files in that commit | 60: this completion record and the 59 accepted evidence files |
| remote | `https://github.com/IWatchSheep/mathematical_machine.git` |
| branch | `main` |
| confirmed by | `git ls-remote` of `refs/heads/main` returned that commit |
| fast-forward | `77ddbcea9394914a9e86550c365bd88385c2ba6b` to `76cbd2403515c9ce94029c450afe4d5c9ac08032` |

That confirmation was made before this follow-up commit. This follow-up records the hash. It does not change the 59 evidence files or the records index `5e9be1559d9d407a18e0bdfb89eaa5421325cb5a7104b688fcb822f112512730`. The executable was not uploaded as a GitHub Release asset and was not rebuilt. Version 1.0.0 remains `fa9799fab0038078d956b339a003b61ec7e480b39422e6c47b758ca681ba1010`.

The source commit `56ad7727cdc823569f4faa22ebec89e809caa5a4` remains unchanged. Its 21 unfinished candidate source paths stay development source. Their executable releases are not accepted.
