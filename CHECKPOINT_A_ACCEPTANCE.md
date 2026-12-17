# Checkpoint A acceptance record

**Date:** 2026-12-16
**Subject:** Registration of the Checkpoint A acceptance given for Assignment 14

ChatGPT accepts Assignment 14 and the completed Checkpoint A archival procedure. This record registers that acceptance. The publication set that accompanies this record is a proposal. This registration did not commit, push, rerun Checkpoint A, rerun the archival producer, rebuild an executable, or modify the accepted parser.

## Accepted archive

| Field | Value |
| --- | --- |
| Producer filename | `CHATGPT_REVIEW.zip` |
| Size | 4,489,660 bytes |
| SHA-256 | `a6544343548fcf6e9fd0c9211343b7f5a58f4ae63c688313fedcb10e8dd34e2c` |
| Zip members | 645 |
| Indexed files | 643 |
| `testzip` | no bad member |
| Files modified during tests | 0 |
| Preserved copy | `checkpoint_a_assignment_15_2026-12-16/preserved/CHATGPT_REVIEW_a6544343548fcf6e9fd0c9211343b7f5a58f4ae63c688313fedcb10e8dd34e2c.zip` |

The producer file remains at the candidate root under the name `CHATGPT_REVIEW.zip`. The preserved copy is the same bytes. `TEST_RESULTS.csv` inside the archive is 72,828 bytes, SHA-256 `42c4fc089a1e190caeb1ce4eb3c25aab7ad965e4c5a458d90a54248fe3e3250a`.

The archive members are `.gitignore`, `README.md`, `ARCHIVE_INDEX.csv`, `TEST_RESULTS.csv`, and the five Checkpoint A components. The `README.md` member matches the candidate working tree and differs from commit `e28eabe5fdc3f70a53b87d72cdb7e7f2939a9f90`. The archive also contains `project02_uniform_fitting/INTERFACE_CANDIDATE.md`. It does not contain `run_all_checks.py`, the regression file, or `master_example/`.

## Accepted parser and regression fingerprints

These are SHA-256 digests of the candidate working-tree bytes.

| File | Bytes | SHA-256 |
| --- | --- | --- |
| `run_all_checks.py` | 16,698 | `85104750bc95db9a2b72f3d19755f699c7af6636bec68728e7e6959c9d35c761` |
| `tools/tests/test_run_all_checks.py` | 25,217 | `b1c53114ea4c95709db50e31fce4440c3ed61748612848c2023a42c81b56b831` |

The same two digests were recorded before the Assignment 14 run. This registration measured them again and they still match. The parser and the regression file were not modified.

## Assignment 07

Evidence remains in `checkpoint_a_assignment_07_2026-12-16/`. Its report is 6,328 bytes, SHA-256 `cd7e05da495e221bbf52df88e29a56ccdce8c074b18d12d2ffdd40feed6d43fe`.

The native procedure was `python -B run_all_checks.py --execute --through A --mode native`. Counted tests: 594. Skipped: 25. Failure entries: 0. Required-executable misses: 0. `source_verification` passed. `native_verification` passed. Result fingerprint `e37acea849e6a070886d75fdfc4045a8c6146cbf888ffdf0ba4d107830ee7227`. Environment fingerprint `96092c752c3f5c6dbec37c5a1a08c2223cecbb4fa86f0117cf58ebcca1ffd9c2`.

| Suite | Counted tests | Skipped | Failures | Errors |
| --- | --- | --- | --- | --- |
| `machine_exchange/tests` | 59 | 0 | 0 | 0 |
| `machine_runner/tests` | 69 | 4 | 0 | 0 |
| `machine_sorter/tests` | 243 | 0 | 0 | 0 |
| `project01_ordered_units/tests` | 118 | 10 | 0 | 0 |
| `project02_uniform_fitting/tests` | 105 | 11 | 0 | 0 |

All 31 mandatory outcomes named in that report are `ok`:

- `project02_uniform_fitting.tests.test_core.MasterExample.test_m_a1_to_m_a3_and_g72`
- `project02_uniform_fitting.tests.test_core.MasterExample.test_m_a3_ratios`
- `project02_uniform_fitting.tests.test_core.MasterExample.test_m_a4_skeletons`
- `project02_uniform_fitting.tests.test_core.HandExamples.test_ce31_g_and_s_differ`
- `project02_uniform_fitting.tests.test_core.NonExistence.test_n2_p02_n1_empty_and_singleton`
- `project02_uniform_fitting.tests.test_core.Errors.test_p02_e3_floats_and_other_inexact_types`
- `project01_ordered_units.tests.test_runner_store.NativeOnedir.test_every_example_runs_ok_with_the_expected_result`
- `project01_ordered_units.tests.test_runner_store.NativeOnedir.test_request_invocation_and_provenance_agree`
- `project01_ordered_units.tests.test_runner_store.NativeOnedir.test_store_then_load_the_real_results`
- `project01_ordered_units.tests.test_runner_store.NativeOnedir.test_a_result_is_stored_once`
- `project01_ordered_units.tests.test_runner_store.NativeOnedir.test_the_answer_of_another_question_is_refused`
- `project01_ordered_units.tests.test_runner_store.NativeOnedir.test_a_request_sent_to_the_wrong_command_is_rejected`
- `project01_ordered_units.tests.test_runner_store.NativeOnedir.test_a_mathematically_invalid_request_is_rejected_by_the_program`
- `project01_ordered_units.tests.test_runner_store.NativeOnedir.test_a_malformed_request_is_never_executed`
- `project01_ordered_units.tests.test_runner_store.NativeOnedirTampering.test_intact_artifact_runs`
- `project01_ordered_units.tests.test_runner_store.NativeOnedirTampering.test_modified_file`
- `project01_ordered_units.tests.test_runner_store.NativeOnedirTampering.test_modified_library_with_the_exe_unchanged`
- `project01_ordered_units.tests.test_runner_store.NativeOnedirTampering.test_missing_file`
- `project01_ordered_units.tests.test_runner_store.NativeOnedirTampering.test_unexpected_file`
- `project01_ordered_units.tests.test_runner_store.NativeOnedirTampering.test_altered_manifest`
- `tools.candidate_executable_tests.P02Behavior.test_master_requests_match_the_stored_payloads`
- `tools.candidate_executable_tests.P02Behavior.test_two_fixture_documents_on_one_row_are_refused`
- `tools.candidate_executable_tests.P02Faults.test_a_modified_file_is_refused_before_execution`
- `tools.candidate_executable_tests.P02Faults.test_a_missing_executable_is_refused_before_execution`
- `tools.candidate_executable_tests.P02Faults.test_an_unexpected_file_is_refused_before_execution`
- `tools.candidate_executable_tests.P02Faults.test_an_altered_manifest_is_refused_before_execution`
- `tools.candidate_executable_tests.P02Faults.test_an_incompatible_schema_version_is_not_executed`
- `tools.candidate_executable_tests.P02Faults.test_a_stale_output_file_is_not_read`
- `tools.candidate_executable_tests.P02Faults.test_malformed_output_is_not_trusted`
- `tools.candidate_executable_tests.P02Faults.test_a_timeout_trusts_no_output`
- `tools.candidate_executable_tests.P02Faults.test_abnormal_termination_trusts_no_output`

## Assignment 14

The corrected producer ran once. Start `2026-12-16T18:59:48.1529464-07:00`. End `2026-12-16T19:02:57.4613991-07:00`. Exit 0. Evidence remains in `checkpoint_a_assignment_14_2026-12-16/`.

`TEST_RESULTS.csv` has 596 result records: 571 `pass`, 25 `skip`, zero failures, and zero errors.

| Suite | Result records | Pass | Skip | Fail | Error |
| --- | --- | --- | --- | --- | --- |
| `machine_exchange` | 59 | 59 | 0 | 0 | 0 |
| `machine_runner` | 69 | 65 | 4 | 0 | 0 |
| `machine_sorter` | 243 | 243 | 0 | 0 | 0 |
| `project01_ordered_units` | 119 | 109 | 10 | 0 | 0 |
| `project02_uniform_fitting` | 106 | 95 | 11 | 0 | 0 |
| Total | 596 | 571 | 25 | 0 | 0 |

### Result records and unique test identifiers

The 596 rows are result records. They contain 591 unique `test_id` values. Five PROJECT-02 Exhaustive identifiers each have two records, and both records are `pass`:

- `project02_uniform_fitting.tests.test_core.Exhaustive.test_coarsest_width_against_enumeration`
- `project02_uniform_fitting.tests.test_core.Exhaustive.test_fitting_widths_are_exactly_g_over_n`
- `project02_uniform_fitting.tests.test_core.Exhaustive.test_rows_v2_v5_v7`
- `project02_uniform_fitting.tests.test_core.Exhaustive.test_skeleton_v8`
- `project02_uniform_fitting.tests.test_core.Exhaustive.test_translation_and_scaling`

Assignment 07's count of 594 is the runner's counted-test total. It is a third figure beside the 596 result records and the 591 unique identifiers. These three figures are registered as measured. They are not collapsed into one number.

## Executable invocation

`REGRESSION_R4.md` states: "This report does NOT establish whether any executable was run: that is checked independently after the run." The executable variables it names, at the start and after the last suite, are `P01_EXE_ARTIFACT` only. Its requested mode is not source-only. This acceptance record uses that sentence as written. The regression report is not treated as an independent demonstration that an executable was invoked.

Assignment 07 is the separate native procedure. It reports `source_verification` passed, `native_verification` passed, and required-executable misses 0. That procedure set `P01_EXE_ARTIFACT` to the PROJECT-01 1.1.0 directory and `P02_CANDIDATE_EXE` to the PROJECT-02 1.0.1 directory. `P02_EXE_ARTIFACT` was unset.

The archive records 11 `pass` rows whose identifiers are `tools.candidate_executable_tests.P02Behavior` (2) and `tools.candidate_executable_tests.P02Faults` (9). Those rows are result records in `TEST_RESULTS.csv`.

## Post-test reports

ChatGPT accepts the reported results of the three reports supplied after Assignment 14. Current bytes, copied unchanged into `checkpoint_a_assignment_15_2026-12-16/preserved/posttest/`:

| Report | Bytes | SHA-256 |
| --- | --- | --- |
| `REGRESSION_R4.md` | 3,337 | `b74e12d2e8209ae5200e86858f8f3dda39a4e3b7199ae98f0bebc0b61cc0efcd` |
| `PRESERVATION_POSTTEST_R4.md` | 5,932 | `8fb692103803970ead8a15848a773b611bdd86763d3382796cbfc92f1bfb8b17` |
| `BACKUPS_POSTTEST_R4.md` | 2,263 | `cfc18930a66ca0bab08f9ac704b9514f3ebbe80acd9bbf5a22c8792a4f6594ce` |

The source paths are under `project10_integrated_coordinator/evidence/compatibility/`. Before Assignment 14, the regression report was 5,108 bytes, `b6d5eb14ca02c63dca62e2837fc9ee754836bfa8851d8f9c947d2dab853eaa3b`, and the preservation report was 6,178 bytes, `745dc53d7a868b3a02fe202b17430321803704460c91f472e3ed9a51c2d94c12`. The backup report's current digest is the same digest recorded before that run.

The regression report's section "Second-interpreter reliability results (README §F.7)" reprints stored results. Assignment 14 did not rerun that investigation. This registration does not reopen it.

The backup report's own text still says: "No candidate (1.0.1, 1.1.0) backup exists, because no candidate is packaged." Its result line is "all verified." That checker covers the nine releases through PROJECT-02 1.0.0. PROJECT-02 `COMPLETION_RECORD.md` §16 records that version 1.0.1 was not added to that checker's release list.

## Backup designations

| Role | Designation | Older-PC location used for the accepted run |
| --- | --- | --- |
| Permanent external backup | `AUTHOR-BACKUP-DESIGNATION-2026-12-07-01` | `E:\MathematicalMachineBackups`, volume serial `4E3DF933` |
| Permanent internal backup | `AUTHOR-BACKUP-DESIGNATION-2026-12-07-02` | `D:\MathematicalMachineBackups` |

The preservation report reads the external location by designation `-01`. Its result is "all checks pass." The restored system-disk copy is a migration copy. It is neither designation.

## PROJECT-02 v1.0.1 backup verification

This verification is separate from the nine-release checker. Read-only `backup_artifact.py verify` on 2026-12-16, recorded in `checkpoint_a_local_backup_2026-12-16/P02_V101_EXTERNAL.json` and `P02_V101_LOCAL.json`:

| Copy | Verified | Artifact files | Findings | Manifest | Records index |
| --- | --- | --- | --- | --- | --- |
| External `-01` | true | 22 | 0 | `06d9d30c7890cb90688ec85f9cc736a7f065a13c55eb760d194610e77081cfee` | `5e9be1559d9d407a18e0bdfb89eaa5421325cb5a7104b688fcb822f112512730` |
| Internal `-02` | true | 22 | 0 | `06d9d30c7890cb90688ec85f9cc736a7f065a13c55eb760d194610e77081cfee` | `5e9be1559d9d407a18e0bdfb89eaa5421325cb5a7104b688fcb822f112512730` |

The stored `project02/v1.0.1/backup_verification.json` inside the trees was left as it was. The external designation and the restored system-disk copy each hold 342 bytes, SHA-256 `400b77beeef5a2e1b55f4f9a1de1005e933ff7a32269be9677482de1072ab5f5`, mtime `2026-12-10T13:50:29.588`. The internal designation holds 342 bytes, SHA-256 `d88207b5501fe88a00e0b80cebf14260afc13bf7f32f587c3fe1daf57b2980ae`, mtime `2026-12-10T13:50:25.853`. That timestamp difference was not synchronized. No backup tree was modified.

## Command argument correction

`checkpoint_a_assignment_14_2026-12-16/COMMAND_CORRECTION.md` records the correction. The December 10 procedure was not rewritten. Assignment 13 passed the five `/tests` paths as arguments. `tools/make_review_archive.py` discovers tests at `{component}/tests`, so those arguments looked for a nested `tests/tests` directory. The producer rejected that invocation and wrote no archive.

The accepted Assignment 14 command passes the five component roots:

```
python -B -X faulthandler -m project10_integrated_coordinator.evidence.archive_checkpoint_r4_3 E:\MathematicalMachineBackups D:\MathematicalMachineBackups --external-designation AUTHOR-BACKUP-DESIGNATION-2026-12-07-01 --local-designation AUTHOR-BACKUP-DESIGNATION-2026-12-07-02 -- machine_exchange machine_runner machine_sorter project01_ordered_units project02_uniform_fitting
```

`--source-only` stayed omitted. No further component was added.

## Unresolved December 16 access violations

Two access violations remain unresolved. This registration does not investigate them.

Assignment 07 records that the cause of the 1:53 PM access violation remains unresolved.

Assignment 10 did not complete. `checkpoint_a_archive_2026-12-16/INTERRUPTION_RECORD.md` records an access violation in the agent host at 2026-12-16 14:47:30.688 local time, exception code `0xc0000005`. The producer stdout and stderr from that launch are empty. Their SHA-256 is `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. `Report.wer` remains 51,092 bytes, SHA-256 `c9ebbdd618ef430d89435be73cdbc9ffcfae1cccda4d56a187a337b3d21953c6`. The raw Windows crash records stay in that evidence directory. They are excluded from the publication proposal.

The Assignment 10 and Assignment 13 sentinel files were hashed again during this registration and still match the digests recorded before Assignment 14. Those historical files were not rewritten.

## Multiline parser limitation

The limitation documented in `checkpoint_a_execution_2026-12-16/REVIEW_RECORD.md` remains in force. That file was not rewritten. Its statement is:

> The accepted parser keeps a documented limitation. An exact mandatory unittest header followed immediately by a line that ends in a terminal status is accepted as a docstring result. CPython 3.15 writes the test's own first docstring line in that position, then ` ... `, then the status. The current trusted suites do not print an arbitrary second line. The three mandatory docstring tests are `test_ce31_g_and_s_differ`, `test_the_answer_of_another_question_is_refused`, and `test_modified_library_with_the_exe_unchanged`. Their docstring sentences are not pinned into the runner.

## Working tree and clean committed snapshot

The clean committed snapshot is commit `e28eabe5fdc3f70a53b87d72cdb7e7f2939a9f90`.

| File | Working-tree git blob | Snapshot git blob at HEAD |
| --- | --- | --- |
| `run_all_checks.py` | `1978e4b87c7c5c28bf473f0c1c88be577961810f` | `dfecabd1d2de9f661e7f588b36ce662de898c75e` |
| `tools/tests/test_run_all_checks.py` | `5ee55fb1f75ad5d923ddb23ad81b63b39bd231c1` | `df854591b528fa865cb0b2c722f4d383b32299cf` |

The SHA-256 fingerprints in this record are the working-tree file bytes. The clean snapshot's blobs are different objects. The accepted parser is the working-tree file.

The working tree also contains other uncommitted modifications: `README.md` and five files under `project10_integrated_coordinator/` (`COMPLETION_RECORD.md`, `INTERFACE.md`, `__init__.py`, `core.py`, and `tests/test_core.py`). Those modifications are outside the publication proposal. The accepted archive was produced from this working tree. Publishing the archive would publish the working-tree README and the PROJECT-02 candidate interface file. This proposal does not do that.

## Preserved evidence left in place

- Assignment 07: `checkpoint_a_assignment_07_2026-12-16/`
- Assignment 14 execution and command correction: `checkpoint_a_assignment_14_2026-12-16/`
- Assignment 13 failed invocation, including the fingerprinted earlier archive `CHATGPT_REVIEW_22e734efcddd3de05e956c6d4f14fca31dda101e42777e8293ef74770529b2ee.zip`: `checkpoint_a_assignment_13_2026-12-16/`
- Assignment 10 interruption: `checkpoint_a_archive_2026-12-16/`
- Migration and backup-verification records: `checkpoint_a_local_backup_2026-12-16/`
- Parser-correction history: `checkpoint_a_parser_review_2026-12-16/` and `checkpoint_a_execution_2026-12-16/`
