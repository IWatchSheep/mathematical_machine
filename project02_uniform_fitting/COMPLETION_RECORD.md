# PROJECT-02 — Completion Record

**Status: STAGE 1 (the mathematical core) ACCEPTED (§6) and committed (`c646f1f`). STAGE 2 (the production container and the CLI, §7) ACCEPTED (§8) and committed with the Author's authorization.** Stage 3 (the executable, §9): candidate packaging and native tests submitted for review; the final build comes from the commit afterwards. Authorized by the Author on 2026-11-28, after PROJECT-01 1.1.0's full acceptance. Implemented by Claude (Opus 5.5); reviewed by ChatGPT.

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
