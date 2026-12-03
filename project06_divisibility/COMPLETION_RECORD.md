# PROJECT-06 — Completion Record

**Status (2026-12-02): PUBLISHED. PROJECT-06 version 1.0.0 is accepted and published for the verified Windows 11 AMD64 environment (§10, §11), commit `1e9965d58d377218d33ccd6e437506be2f38d09d`. The accepted executable must not be rebuilt. PROJECT-07 has not been started.**

**Current status:** published in commit `1e9965d58d377218d33ccd6e437506be2f38d09d`. Local `main` and `origin/main` are both that commit. The executable was not rebuilt. `core.py` is unchanged: SHA-256 `aebf0d1d4e95f0ff8ad26303334bfef8c95e9acef16c967bd1ebf0d15e84fa2e`. PROJECT-07 has not been started.

The Author authorized stage 1 after ChatGPT accepted the PROJECT-05 publication-status documentation, archive `500c5ac5bfa422b7bf12352cc877de94ccd6751f42f915665a53504aa42ce00a`, and authorized committing and pushing those three files. That documentation commit is `87cd127ef39a3f21c4e8fa7e083dd1001bc36f82`, parent `9ff243f9614d5affa33a11f7cde505b9ed144f02`. Stage 1 commit `2905be525d646634548c5822fc4599a6f734ff52` has that parent. `origin/main` remains the documentation commit.

## 1. Project and source

- **Project:** PROJECT-06, divisibility and counting identities (README §C, Stage E).
- **Sources:** README §F.3, §F.5.2 M-E1 through M-E4, §F.5.3 N-8, §G.5.6, §G.7.2 stage E, 03a B1–B3, 04a M11, and 05 Bijections 3.1, 4.1, and 7.1.
- **Reused, not copied:** PROJECT-01's `divisors`, `count_equal_partitions`, `count_partitions`, and `all_cut_sets`; PROJECT-05's `census` and `trajectory`. The demonstration reads the master integers from PROJECT-03's `merge` and PROJECT-04's `row1`.
- **Proofs:** `PROOFS.md` in this package. Those arguments are for every positive integer. The tests are exact checks on a finite range.

## 2. Implemented files

| File | Purpose |
|---|---|
| `core.py` | one integer's arithmetic, the pair check, and the affine-census comparison |
| `__init__.py`, `demo.py` | exports; fixture M's integers, the stage E rows, and the prime-total counterexample |
| `tests/test_core.py` | the master rows, an independent trial oracle through 240, the census comparison through 12, and the counterexamples |
| `INTERFACE.md`, `PROOFS.md`, `COMPLETION_RECORD.md` | this stage's contract, arguments, and status |
| `run_regression.py` | the nine published suites plus this one |

There is no `cli.py`, container, packaging, or evidence tree.

## 3. What the core reports

`counting` returns the divisor list, the prime powers, the class, `tau`, `omega`, `B = 2^omega`, the squarefree test, the factor pairs, the coprime pairs, the square factors, the terms of `Σ B(N/d^2)`, and the affine structures `(J, c)`.

`arithmetic` repeats that analysis for every supplied integer. A pair check reports coprimality and the product. It names the cycle-count integer of that product only when exactly one such integer was supplied.

`verify_affine_census` compares `tau(N)` with the affine row of PROJECT-05's census of that same `N`.

## 4. Not in this stage

No executable and no change to PROJECT-01, PROJECT-02, PROJECT-03, PROJECT-04, PROJECT-05, the three infrastructure packages, the trusted records, or the permanent backups. The published README still says PROJECT-06 has not been started. This core does not edit it.

## 5. Limits

The enumeration oracle covers `1` through `240`. The census comparison covers `1` through `12`. A pass on those ranges is not the proof, and the proof is not a claim that a larger range was executed.

Zeta identities are recorded as reference and are not computed. No claim is made about the Riemann hypothesis. The terminal count and the cycle length are separate integers. Portability of the earlier executables is unchanged, and this stage builds none.

## 6. Review

This section is the stage 1 review checkpoint. ChatGPT accepted it, and the Author authorized the local commit recorded in §7.

## 7. Stage 2 — container and command

ChatGPT accepted the stage 1 archive `1bdcd7459c3e486ee0fcfd0b6d2ab42755a91b1758ec8e39fb194a93e2ec390c`. The Author authorized the local stage 1 commit and this stage. The commit is `2905be525d646634548c5822fc4599a6f734ff52`, parent `87cd127ef39a3f21c4e8fa7e083dd1001bc36f82`. It is the nine accepted files. `core.py` is unchanged: SHA-256 `aebf0d1d4e95f0ff8ad26303334bfef8c95e9acef16c967bd1ebf0d15e84fa2e`. The commit is not pushed.

The command is `arithmetic`. The container is `project06.io` 0.2.0. It carries every §G.5.6 object. `product_integer_id` and `is_coprime_pair_of_product` are present only when `cycle_count_supplied` is true, and that is true only when exactly one cycle-count integer has the product. Two such integers are not resolved by choosing one. A nonpositive value and a duplicate integer id are sorter rejections named P06.E1; the sorter sentence is kept. A Boolean, a float, and a duplicate pair id are not given that name.

A SourceRef on a request integer is copied with PROJECT-04's consolidation functions. A PROJECT-03 source and a PROJECT-04 source keep their document, table, key, and role. A pair check carries the sources of its endpoints and of the one selected product integer. An unselected cycle-count integer keeps its source on its own rows and does not place that source on the pair check. The same relationship is kept once. Conflicting origin or source run remains a provenance error.

No executable is built. PROJECT-01 through PROJECT-05, the trusted records, the permanent backups, and the frozen sorter are unchanged. This section is the stage 2 review checkpoint. ChatGPT accepted it, and the Author authorized the local commit recorded in §8.

## 8. Stage 3 — candidate executable and release evidence

ChatGPT accepted the stage 2 archive `fc22bddc75bed3917a867ff45201d03274f63d5afa4d92d5ca434acf3cc0976f`, including the PairCheck provenance correction. The Author authorized the local stage 2 commit and this stage.

Stage 2 commit `db6560d9fb80fbbb6b8b715ee9652bb547a6eb5a` has parent `2905be525d646634548c5822fc4599a6f734ff52`. Packaging commit `fa94a5418017929da25592f48622049d5f672ebf` has parent `db6560d9fb80fbbb6b8b715ee9652bb547a6eb5a`. `origin/main` remains `87cd127ef39a3f21c4e8fa7e083dd1001bc36f82`. Neither commit is pushed.

The packaging commit loads PROJECT-01's accepted build and backup tools and gives them PROJECT-06's names. The executable was built once from that commit's stored blobs, with the pinned environment CPython 3.15.2 and PyInstaller 6.22.3. It was not rebuilt for the evidence. It has not been copied to `dist/`.

| item | value |
|---|---|
| executable | `10f3725089b598fa23dd9d23d4ae750adc33684e8b797a1a4b9a5a7b2149cc87` |
| manifest | `06f105df19a8a221fad4aa10b5caea5bf3184827e8267ef1519b3eaec857c189` |
| artifact | 22 files, 21,974,623 bytes, onedir, interface 0.2.0, artifact 1.0.0 |
| source fingerprint | `26a80e0091678af310117b7f0614268942ce0f4c42b6f92b4e254d6dde25097c` (91 files) |
| candidate index | `dfa6392f3cd3a926ec3c35813cdcb8a661a7e2ab8cd00c2c778feb0364587b26`, seven records |
| proposed index | `c0ddfc37612f00fff4f8066ddf346dffee4ab6c09256a36fd07f932c03f1ef5a` |
| native acceptance | 25 tests, OK |

The candidate index is the seven required records. The proposed index adds the manifest, the committed-source snapshot, the recoverable git bundle, the recipe files, the build log, the wheel fingerprints, and the native acceptance log. Text evidence was searched for the account name and the home directory before either index was written. The proposed index is not trusted. No permanent backup has been made. `core.py` remains SHA-256 `aebf0d1d4e95f0ff8ad26303334bfef8c95e9acef16c967bd1ebf0d15e84fa2e`. The rules and the reference are unchanged. PROJECT-07 has not been started. The hash sentences in this section are not part of the packaging commit.

## 9. Trusted records, promotion, backups and restoration

ChatGPT granted full approval of the executable packaging and the expanded release evidence. The Author then authorized designation of the expanded index, promotion of the existing executable, and the two permanent backups. These documentation changes are in the working tree and are not committed. PROJECT-07 has not been started. The sentences in §8 describe the evidence before this authorization. §8 is unchanged.

**Accepted evidence archive:** `3f1a5eb034d42ad459288eac0b1d1aa9fc1610db302e9e6330a8108b3c42de9a` (21,384,731 bytes, 1138 members). Preserved unmodified as `build/review_3f1a5eb0.zip` before this backup-review archive replaced `CHATGPT_REVIEW.zip`.

**ChatGPT's independent Linux regression** of that archive: ten suites, 848 executions, 51 reported skip records including class-level skips, zero failures and errors. All ten processes exited successfully. All 1138 extracted files stayed byte-identical. That run did not execute the Windows backup or restoration below.

**Designation.** The expanded records index bytes were unchanged, so the fingerprint ChatGPT approved is now designated trusted configuration. The 115 indexed records were not modified. The original seven-record candidate index is preserved separately and was not replaced.

| Identity | Kind | Value |
|---|---|---|
| packaging commit | Git commit | `fa94a5418017929da25592f48622049d5f672ebf` |
| committed-source snapshot (91 files) | SHA-256 | `26a80e0091678af310117b7f0614268942ce0f4c42b6f92b4e254d6dde25097c` |
| executable | SHA-256 | `10f3725089b598fa23dd9d23d4ae750adc33684e8b797a1a4b9a5a7b2149cc87` |
| artifact manifest | SHA-256 | `06f105df19a8a221fad4aa10b5caea5bf3184827e8267ef1519b3eaec857c189` |
| records index (115 records), designated trusted | SHA-256 | `c0ddfc37612f00fff4f8066ddf346dffee4ab6c09256a36fd07f932c03f1ef5a` |
| candidate records index (7 records), preserved | SHA-256 | `dfa6392f3cd3a926ec3c35813cdcb8a661a7e2ab8cd00c2c778feb0364587b26` |
| `core.py` | SHA-256 | `aebf0d1d4e95f0ff8ad26303334bfef8c95e9acef16c967bd1ebf0d15e84fa2e` |
| frozen sorter | SHA-256 | `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` |

Before the copy, the release was checked again: the manifest, the executable, both records indexes, the mathematical core, both production container documents, and the accepted PROJECT-01 through PROJECT-05 executables, manifests, and records indexes. There were no discrepancies. The indexed files `records/logs/limitations.txt` and `source_commit.txt` still say the index is proposed and that no backup has been made. Those sentences describe the evidence as assembled. They were not edited, because editing them would change the index ChatGPT accepted.

**Promotion.** `dist/project06/` did not exist. The staged release was copied to `dist/project06/v1.0.0/` and nothing already there was overwritten. The copy is 23 files: the manifest plus the 22 artifact files, 21,981,230 bytes. INFRA-02 `verify_artifact` reported 22 artifact files and 0 findings. No copied file is a link or a hard link. The executable hash was the same in the staged folder and in `dist/` after the copy. The executable was not rebuilt, and the staged folder was not deleted.

**Verified environment.** Windows 11, version 10.0.26300, 64-bit AMD64. The executable was not run on a second computer, on Windows 10, or on a 32-bit or ARM installation. Portability beyond this computer has not been established.

**Backups.** Made with the accepted PROJECT-06 wrapper around PROJECT-01's frozen backup tool, into the two locations the Author authorized on 2026-11-28. The external drive was used only after its existing backups verified with 0 findings: PROJECT-01 (62 artifact files), PROJECT-02 (22 artifact files), the PROJECT-02 supplemental investigation (3 files), PROJECT-03 (22 artifact files), PROJECT-04 (22 artifact files), and PROJECT-05 (22 artifact files), on both the local and external copies. Nothing of those projects was deleted or overwritten. `project06/v1.0.0` was absent from both locations. Each PROJECT-06 backup then verified at creation and again separately: 22 artifact files, 0 findings, manifest `06f105df…c189`, records index `c0ddfc37…ef5a`. After both backups, and again after the restoration test, the PROJECT-01, PROJECT-02, PROJECT-03, PROJECT-04, PROJECT-05, and supplemental copies still verified with 0 findings. Reports: `evidence/v1.0.0/final/backups/`. Private paths are not recorded here.

**Restoration from the external backup** (`final/restore_test.py`, label `p06-external1`):

| Step | Result |
|---|---|
| external backup before the restore | pass, 22 artifact files, 0 findings |
| restored copy | pass, 22 artifact files, 0 findings |
| `dist/` renamed away, so the tests could not use the original executable | pass |
| 12 native acceptance tests on the restored executable | pass, 12/12 in 5.202s |
| restored copy after the tests | pass, 0 findings |
| `dist/` returned and verified; executable hash unchanged | pass |
| external backup after the test | pass, 0 findings |
| original trusted records index | unchanged |
| original seven-record candidate index | unchanged |

The original artifact was not deleted. PROJECT-06 has no supplemental investigation, so this restore follows PROJECT-01's procedure. The local backup, the external backup, and the restored copy were verified again after the test: each has 22 artifact files and 0 findings.

**Regression.** The ten suites are run for this review archive. `TEST_RESULTS.csv` is that run. The protected fingerprints were identical before it: the PROJECT-06 executable, manifest, trusted index, and candidate index; `core.py`; the accepted PROJECT-01 through PROJECT-05 executables, manifests, and records indexes; and the PROJECT-02 supplemental index.

**Known limits.** Native Windows execution and the physical backup checks were performed on this computer. ChatGPT has not repeated them. Portability beyond this Windows 11 AMD64 computer is unverified. The executable and the backup mechanisms are not security sandboxes. The local commits are not pushed.

**Still required.** ChatGPT's review of this backup, restoration, and documentation evidence. No commit of these documentation updates, no push, and no rebuild, until that review and the Author's authorization. PROJECT-07 has not been started.

## 10. Final technical acceptance (ChatGPT, 2026-12-02)

**FULL TECHNICAL APPROVAL. PROJECT-06 version 1.0.0 is technically accepted** for the verified Windows 11 AMD64 environment. Publication of this record and the release evidence is pending the Author's authorization. This section supersedes the "still required" note in §9. §1 through §9 are unchanged, including their statements that publication was not yet accepted and that no backup had yet been made. Those sentences remain the record of those checkpoints. PROJECT-07 has not been started.

**Accepted review archive:** `72f4d502221eb1cb70154639f2bc5df1c31246fa136f8c5ef6710f7063178968` (21,393,047 bytes, 1145 members, 1143 indexed files, all sizes and hashes verified). Preserved unmodified as `build/review_72f4d502.zip`.

**Accepted identities**

| Identity | Kind | Value |
|---|---|---|
| source commit | Git commit | `fa94a5418017929da25592f48622049d5f672ebf` |
| committed-source snapshot (91 files) | SHA-256 | `26a80e0091678af310117b7f0614268942ce0f4c42b6f92b4e254d6dde25097c` |
| executable | SHA-256 | `10f3725089b598fa23dd9d23d4ae750adc33684e8b797a1a4b9a5a7b2149cc87` |
| artifact manifest | SHA-256 | `06f105df19a8a221fad4aa10b5caea5bf3184827e8267ef1519b3eaec857c189` |
| trusted release records index (115 records) | SHA-256 | `c0ddfc37612f00fff4f8066ddf346dffee4ab6c09256a36fd07f932c03f1ef5a` |
| preserved candidate records index (7 records) | SHA-256 | `dfa6392f3cd3a926ec3c35813cdcb8a661a7e2ab8cd00c2c778feb0364587b26` |
| `core.py` | SHA-256 | `aebf0d1d4e95f0ff8ad26303334bfef8c95e9acef16c967bd1ebf0d15e84fa2e` |
| production rules | SHA-256 | `28fbdd72b3138cc59dc0ae6c7041eafe6442bd2db4902d41070403e1dab8364f` |
| production reference | SHA-256 | `81b9ac75b8943b08366bbf9f2dd881014311e885a559cdfe27f649b9915ccecf` |
| frozen sorter | SHA-256 | `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` |

The trusted records and the preserved candidate records were not altered for this acceptance. `records/logs/limitations.txt` and `source_commit.txt` still describe the evidence as assembled, including the sentences that say the index is proposed and that no backup was made. Those files were not rewritten. The executable was not rebuilt.

**Independent Linux regression** of archive `72f4d502…8968`: ten suites, 848 executions, 51 reported skip records including class-level skips, zero failures and errors. All ten processes exited successfully. All 1145 extracted files remained byte-identical. That run did not execute the Windows executable or the physical backups.

**Scope of the acceptance.** ChatGPT verified the submitted source, the mathematical regression, the archive integrity, all seven candidate records, all 115 trusted records, and the nine restoration checks, including the twelve native tests. Native Windows execution and the physical backup checks were performed on this computer and are recorded in §9. Second-computer portability has not been established. The executable was not run on Windows 10, 32-bit Windows, or ARM Windows.

**Backups confirmed again** on 2026-12-02 at 22:46 local, after this acceptance, with 0 findings: PROJECT-01 local and external (62 files each, manifest `e0436267…5427`, records index `e5b42e21…113a`); PROJECT-02 local and external (22 files each, manifest `52ee92ba…b9e4`, records index `e1da95da…5992`); both supplemental copies (3 files, index `a54e9f42…0d92`); PROJECT-03 local and external (22 files each, manifest `12eaf1e4…a370`, records index `97f8f76d…f8ff`); PROJECT-04 local and external (22 files each, manifest `8ba70042…5891`, records index `045c2e09…f16d`); PROJECT-05 local and external (22 files each, manifest `eb71a1d9…8826`, records index `73f5d141…c5f0`); PROJECT-06 local and external (22 files each, manifest `06f105df…c189`, records index `c0ddfc37…ef5a`). No backup was replaced.

**Known limits, retained.** Native Windows execution was not repeated by ChatGPT. Portability beyond this computer is unverified. The seven pinned wheel hashes are not a byte audit of every installed file. The executable and the backup mechanisms are not security sandboxes. The indexed limitations file remains the historical statement from the evidence assembly.

**Line endings.** The existing `.gitattributes` rules already mark both PROJECT-06 records collections, both records indexes, and `candidate/CANDIDATE.txt` as `-text`. No attribute rule was added or changed for this checkpoint. The check passed after staging: 135 files are staged and every staged blob matches its working-tree bytes. The candidate index is still `dfa6392f…7b26` and the trusted index is still `c0ddfc37…ef5a`.

**Staged, not committed.** The publication set is the README status lines, this completion record, the interface status, and `evidence/v1.0.0/` except `proposed/make_release_records.py`, which is already in the packaging commit. The attribute rules are already in the packaging commit and are not part of this change. Review-only files, including the handoff, the scope manifest, and this review archive, are not in that set. Root `main.py` and `%SystemDrive%/` stay untracked. Nothing is committed, pushed, or published until ChatGPT reviews this checkpoint and the Author authorizes it. PROJECT-07 has not been started. The executable was not rebuilt.

## 11. Publication (Author authorized, 2026-12-02)

This section records the publication that §10 said was still pending. §10 is unchanged. The historical sentences in §1 through §10, including the statements that publication was pending and that the local commits were not pushed, remain the record of those checkpoints.

| Fact | Value |
|---|---|
| publication commit | `1e9965d58d377218d33ccd6e437506be2f38d09d` |
| parent | `fa94a5418017929da25592f48622049d5f672ebf` |
| files in that commit | 135, the reviewed set |
| local `main` and `origin/main` | both that commit |

The push also published three earlier local commits that were not yet on GitHub: `2905be525d646634548c5822fc4599a6f734ff52` (stage 1), `db6560d9fb80fbbb6b8b715ee9652bb547a6eb5a` (stage 2), and `fa94a5418017929da25592f48622049d5f672ebf` (stage 3 packaging). The published range is `87cd127ef39a3f21c4e8fa7e083dd1001bc36f82..1e9965d58d377218d33ccd6e437506be2f38d09d`.

ChatGPT's publication review archive was `0871b0d78587ce7499406fe8e43763afbf94002f1b9c36763710c18df5fabcb1` (21,395,447 bytes, 1144 members, 1142 indexed files). ChatGPT accepted the publication report. The committed blobs matched the approved 135-file manifest before the commit. `make_release_records.py` was already in the packaging commit and was correctly outside that 135-file set.

**Independent Linux regression** of that archive: ten suites, 848 executions, 51 reported skip records including class-level skips, zero failures and errors. All ten processes exited successfully. All 1144 extracted files remained byte-identical.

ChatGPT then approved the published repository snapshot at commit `1e9965d58d377218d33ccd6e437506be2f38d09d`. All 135 publication-file sizes, SHA-256 hashes, and Git blob identifiers matched. All 157 PROJECT-06 files were byte-identical to the accepted publication archive. The repository comparison was 925 byte-identical files, 215 line-ending-only differences, zero unexpected content changes, and zero unexpected published files.

The protected identities in §10 were unchanged. The executable was not rebuilt. Portability beyond this Windows 11 AMD64 computer remains unverified. PROJECT-07 has not been started.

After the push, `git status` listed only the untracked root `main.py` and `%SystemDrive%/`. No tracked file was modified. The records collections and both indexes were not touched.

This documentation correction is not part of commit `1e9965d`. It is not committed until ChatGPT reviews it and the Author authorizes the commit.
