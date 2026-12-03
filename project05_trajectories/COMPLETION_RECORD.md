# PROJECT-05 — Completion Record

**Status (2026-12-02): PUBLISHED. PROJECT-05 version 1.0.0 is accepted and published for the verified Windows 11 AMD64 environment (§9, §10), commit `9ff243f9614d5affa33a11f7cde505b9ed144f02`. The accepted executable must not be rebuilt. PROJECT-06 has not been started.**

**Status: stage 1 mathematical core, prepared for review. Not committed.**

**Current status:** published in commit `9ff243f9614d5affa33a11f7cde505b9ed144f02`. Local `main` and `origin/main` are both that commit. The executable was not rebuilt. `core.py` is unchanged: SHA-256 `e3b1006e9f8a1a6666992b64d1d59a605af4beffdf634f0e5e5ec451454bb2d7`. PROJECT-06 has not been started.

The Author authorized this stage after ChatGPT accepted the PROJECT-04 publication-status documentation, archive `00289cc9e5feb0f492aab22ef3ba32d51c2ed632c826b1b368404ffbe37f1534`. That documentation was then committed and pushed as `5a633a5786ae18c9514d70ed0fb219e7864545e4`, parent `47bdb9fd2160455141330e720f58debefccdc775`. The stage 1 core was not part of that documentation commit. The sentences below in §§1–5 are the stage 1 record and are left as reviewed.

## 1. Project and source

- **Project:** PROJECT-05, polygon and staircase trajectories (README §C, Stage D).
- **Sources:** README §F.3, §F.5.2 M-D1 through M-D7, §F.5.3 N-8, §G.5.5, 02 Props. 13–16, 02a K6a, 06 Props. 5.1–5.4.
- **Reused, not copied:** PROJECT-01's `validate_n`, `validate_composition`, `composition_to_cuts`, `all_cut_sets`, `cuts_to_composition`, `count_partitions`, and `count_equal_partitions`; PROJECT-02's `exact` and `UnsupportedInput`; PROJECT-03's `merge` and PROJECT-04's `row1`, in the demonstration and the Row 1 count test, to obtain the accepted terminal count.
- **Proofs:** `PROOFS.md` in this package.

## 2. Implemented files

| File | Purpose |
|---|---|
| `core.py` | knots, both sample sequences, second differences, both classes, refinement, census, and classification of a supplied sequence |
| `__init__.py`, `demo.py` | exports; fixture M, the stage D examples, refinement, and the census of 6 |
| `tests/test_core.py` | the master samples, a part-order oracle that builds no second difference, the census identities, and the accepted Row 1 count |
| `INTERFACE.md`, `PROOFS.md`, `COMPLETION_RECORD.md` | this stage's contract, arguments, and status |
| `run_regression.py` | the eight published suites plus this one |

There is no `cli.py`, container, packaging, or evidence tree.

## 3. What the core reports

`trajectory` returns the knots `(C_j, j/J)` and both representations. Polygon samples use the piece slopes `1/(J c_j)`. Staircase samples hold level `(j-1)/J` for `c_j` samples and end at 1. The class is affine, convex, concave, or mixed, in that order, from the second differences.

`refine` multiplies every part by a positive integer and compares the two classes. `census` classifies the polygon of every composition of `n`.

## 4. Not in this stage

No executable and no change to PROJECT-01, PROJECT-02, PROJECT-03, PROJECT-04, the three infrastructure packages, the trusted records, or the permanent backups. The published README still says PROJECT-05 has not been started. This core does not edit it.

## 5. Limits

A supplied sequence is not completed by interpolation, and it is not fitted by a composition. Two heights have no second difference, so they are classified affine; that is an observation limit. Staircase class is not invariant under refinement. The census enumerates `2^{n-1}` compositions exactly. No pitch, emotion, or zeta value is produced. Native checks of this core are on this computer. Portability is not claimed.

Stage 2 has not been started. This core is not committed.

## 6. Stage 2 — production container and commands

The Author authorized this stage after ChatGPT accepted the stage 1 archive `78606f026b44352fdf035feb56de1dafa5df2c60fc90364944ca50a64c1058f3`. The accepted core was committed locally and was not changed afterward.

| File | Purpose |
|---|---|
| `cli.py` | `trajectory`, `refine`, and `census` |
| `adapter.py` | names `P05.E1` on the three sorter rejections in §G.5.5(F) and keeps the sorter sentence |
| `container/rules_source.py`, `container/reference_source.py` | two independent transcriptions of §G.5.5 |
| `container/project05_rules.json`, `container/project05_reference.json` | the generated container, checked by `S.OP.CHECK` |
| `container/make_container.py` | writes those files once and never overwrites different bytes |
| `tests/test_cli.py` | the container, the three commands, the errors, and the unchanged core |

The container is `project05.io` 0.2.0. It is approved at every start. The frozen sorter reads the request and the result. Provenance consolidation is PROJECT-04's accepted functions, imported and not copied. A `SourceRef` on a request curve, including role `terminal_span`, is copied onto the rows derived from that curve. The source identity is not rewritten. `refine` carries that source onto both curves and the refinement row. `census` invents none.

A composition that does not sum to `n1` remains `P05.E1` from the core. An empty composition, a part at or below zero, and a factor at or below zero are sorter rejections. The adapter adds `P05.E1` to those three messages and leaves the sorter sentence in place. A nonpositive `n1`, a nonpositive census `n`, a repeated curve id, a float, and a Boolean stay unlabeled. A refined curve id that is not a legal identifier is `P05.E1`. Census of `n` above 20 is an engineering size limit and is reported as unsupported input. The mathematical count is unchanged. `core.py`, the production rules, and the reference are unchanged. There is no executable in the stage 2 commit, and no edit to PROJECT-01 through PROJECT-04.

## 7. Stage 3 — candidate executable and release evidence

The packaging commit `18f59f5acefa0ce55f957d47b9464931762fa37e` loads PROJECT-01's accepted build and backup tools and gives them PROJECT-05's names. The executable was built once from that commit's stored blobs, with the pinned environment CPython 3.15.2 and PyInstaller 6.22.3. It was not rebuilt for the evidence. It has not been copied to `dist/`.

| Item | Value |
|---|---|
| label | `p05-rev-18f59f5` |
| executable | `0e6050dd125a1aee2d9110d9932dd4739f35113388343b61abf5b612fac3ea8d` |
| manifest | `eb71a1d9ac48b5cabde5112b453144d4da07bd5f0c1e4cbc7a5c8d9431818826` |
| artifact | 22 files, 21,958,645 bytes, onedir, interface 0.2.0, artifact 1.0.0 |
| source fingerprint | `c7fa5826abb77553662fcf47db33b1d4be4d3a03c1fa24f437d4a6773e040bba` |
| candidate records index | `dcbd246846967397313a02bc5d23a4de9c4a746dbaae73cb16a1ff9b0d9a68fd` |
| proposed records index | `73f5d14137d49aebafdad4686adf41a8b38af3363f8df9f7f02079125cc2c5f0` |

The candidate index is the seven required records. The proposed index adds the manifest, the committed-source snapshot, the recoverable git bundle, the recipe files, the build log, the wheel fingerprints, and the native acceptance log. Text evidence was searched for the account name and the home directory before either index was written. The proposed index is not trusted. No permanent backup has been made. PROJECT-06 has not been started. The hash sentences in this section are not part of the packaging commit.

## 8. Trusted records, promotion, backups and restoration

ChatGPT granted full approval of the executable packaging and the expanded release evidence. The Author then authorized designation of the expanded index, promotion of the existing executable, and the two permanent backups. These documentation changes are in the working tree and are not committed. PROJECT-06 has not been started. The sentences in §7 describe the evidence before this authorization. §7 is unchanged.

**Accepted evidence archive:** `d75c1eb9d9802b43ba726f8a19f87c48e98f076b0966d849acd554f49b419f78` (15,421,654 bytes, 981 members). Preserved unmodified as `build/review_d75c1eb9.zip` before this backup-review archive replaced `CHATGPT_REVIEW.zip`.

**ChatGPT's independent Linux regression** of that archive: nine suites, 789 executions, 45 reported skip records including class-level skips, zero failures and errors. All nine processes exited successfully. All 981 extracted files stayed byte-identical. That run did not execute the Windows backup or restoration below.

**Designation.** The expanded records index bytes were unchanged, so the fingerprint ChatGPT approved is now designated trusted configuration. The 102 indexed records were not modified. The original seven-record candidate index is preserved separately and was not replaced.

| Identity | Kind | Value |
|---|---|---|
| source commit | Git commit | `18f59f5acefa0ce55f957d47b9464931762fa37e` |
| committed-source snapshot (79 files) | SHA-256 | `c7fa5826abb77553662fcf47db33b1d4be4d3a03c1fa24f437d4a6773e040bba` |
| executable | SHA-256 | `0e6050dd125a1aee2d9110d9932dd4739f35113388343b61abf5b612fac3ea8d` |
| artifact manifest | SHA-256 | `eb71a1d9ac48b5cabde5112b453144d4da07bd5f0c1e4cbc7a5c8d9431818826` |
| records index (102 records), designated trusted | SHA-256 | `73f5d14137d49aebafdad4686adf41a8b38af3363f8df9f7f02079125cc2c5f0` |
| candidate records index (7 records), preserved | SHA-256 | `dcbd246846967397313a02bc5d23a4de9c4a746dbaae73cb16a1ff9b0d9a68fd` |
| `core.py` | SHA-256 | `e3b1006e9f8a1a6666992b64d1d59a605af4beffdf634f0e5e5ec451454bb2d7` |
| frozen sorter | SHA-256 | `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` |

Before the copy, the release was checked again: the manifest, the executable, both records indexes, the mathematical core, both production container documents, and the accepted PROJECT-01, PROJECT-02, PROJECT-03, and PROJECT-04 executables, manifests, and records indexes. There were no discrepancies. The indexed files `records/logs/limitations.txt` and `source_commit.txt` still say the index is proposed and that no backup has been made. Those sentences describe the evidence as assembled. They were not edited, because editing them would change the index ChatGPT accepted.

**Promotion.** `dist/project05/` did not exist. The staged release was copied to `dist/project05/v1.0.0/` and nothing already there was overwritten. The copy is 23 files: the manifest plus the 22 artifact files, 21,965,030 bytes. INFRA-02 `verify_artifact` reported 22 artifact files and 0 findings. No copied file is a link or a hard link. The executable hash was the same in the staged folder and in `dist/` after the copy. The executable was not rebuilt, and the staged folder was not deleted.

**Verified environment.** Windows 11, version 10.0.26300, 64-bit AMD64. The executable was not run on a second computer, on Windows 10, or on a 32-bit or ARM installation. Portability beyond this computer has not been established.

**Backups.** Made with the accepted PROJECT-05 wrapper around PROJECT-01's frozen backup tool, into the two locations the Author authorized on 2026-11-28. The external drive was used only after its existing backups verified with 0 findings: PROJECT-01 (62 artifact files), PROJECT-02 (22 artifact files), the PROJECT-02 supplemental investigation (3 files), PROJECT-03 (22 artifact files), and PROJECT-04 (22 artifact files), on both the local and external copies. Nothing of those projects was deleted or overwritten. `project05/v1.0.0` was absent from both locations. Each PROJECT-05 backup then verified at creation and again separately: 22 artifact files, 0 findings, manifest `eb71a1d9…8826`, records index `73f5d141…5f0`. After both backups, and again after the restoration test, the PROJECT-01, PROJECT-02, PROJECT-03, PROJECT-04, and supplemental copies still verified with 0 findings. Reports: `evidence/v1.0.0/final/backups/`. Private paths are not recorded here.

**Restoration from the external backup** (`final/restore_test.py`, label `p05-external1`):

| Step | Result |
|---|---|
| external backup before the restore | pass, 22 artifact files, 0 findings |
| restored copy | pass, 22 artifact files, 0 findings |
| `dist/` renamed away, so the tests could not use the original executable | pass |
| 12 native acceptance tests on the restored executable | pass, 12/12 in 5.168s |
| restored copy after the tests | pass, 0 findings |
| `dist/` returned and verified; executable hash unchanged | pass |
| external backup after the test | pass, 0 findings |
| original trusted records index | unchanged |
| original seven-record candidate index | unchanged |

The original artifact was not deleted. PROJECT-05 has no supplemental investigation, so this restore follows PROJECT-01's procedure. The local backup, the external backup, and the restored copy were verified again after the test: each has 22 artifact files and 0 findings.

**Regression.** The nine suites are run for this review archive. `TEST_RESULTS.csv` is that run. The protected fingerprints were identical before it: the PROJECT-05 executable, manifest, trusted index, and candidate index; `core.py`; the accepted PROJECT-01, PROJECT-02, PROJECT-03, and PROJECT-04 executables, manifests, and records indexes; and the PROJECT-02 supplemental index.

**Known limits.** Native Windows execution and the physical backup checks were performed on this computer. ChatGPT has not repeated them. Portability beyond this Windows 11 AMD64 computer is unverified. The executable and the backup mechanisms are not security sandboxes. The local commits are not pushed.

**Still required.** ChatGPT's review of this backup, restoration, and documentation evidence. No commit of these documentation updates, no push, and no rebuild, until that review and the Author's authorization. PROJECT-06 has not been started.

## 9. Final technical acceptance (ChatGPT, 2026-12-02)

**FULL TECHNICAL APPROVAL. PROJECT-05 version 1.0.0 is technically accepted** for the verified Windows 11 AMD64 environment. Publication of this record and the release evidence is pending the Author's authorization. This section supersedes the "still required" note in §8. §1 through §8 are unchanged, including their statements that publication was not yet accepted and that no backup had yet been made. Those sentences remain the record of those checkpoints. PROJECT-06 has not been started.

**Accepted review archive:** `1c858dd75363cc77ca17fcc1d61815c11b9c95063c22b9ae7a20a52c860af515` (15,430,326 bytes, 988 members, 986 indexed files, all sizes and hashes verified). Preserved unmodified as `build/review_1c858dd7.zip`.

**Accepted identities**

| Identity | Kind | Value |
|---|---|---|
| source commit | Git commit | `18f59f5acefa0ce55f957d47b9464931762fa37e` |
| committed-source snapshot (79 files) | SHA-256 | `c7fa5826abb77553662fcf47db33b1d4be4d3a03c1fa24f437d4a6773e040bba` |
| executable | SHA-256 | `0e6050dd125a1aee2d9110d9932dd4739f35113388343b61abf5b612fac3ea8d` |
| artifact manifest | SHA-256 | `eb71a1d9ac48b5cabde5112b453144d4da07bd5f0c1e4cbc7a5c8d9431818826` |
| trusted release records index (102 records) | SHA-256 | `73f5d14137d49aebafdad4686adf41a8b38af3363f8df9f7f02079125cc2c5f0` |
| preserved candidate records index (7 records) | SHA-256 | `dcbd246846967397313a02bc5d23a4de9c4a746dbaae73cb16a1ff9b0d9a68fd` |
| `core.py` | SHA-256 | `e3b1006e9f8a1a6666992b64d1d59a605af4beffdf634f0e5e5ec451454bb2d7` |
| frozen sorter | SHA-256 | `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` |

The trusted records and the preserved candidate records were not altered for this acceptance. `records/logs/limitations.txt` and `source_commit.txt` still describe the evidence as assembled, including the sentences that say the index is proposed and that no backup was made. Those files were not rewritten. The executable was not rebuilt.

**Independent Linux regression** of archive `1c858dd7…f515`: nine suites, 789 executions, 45 reported skip records including class-level skips, zero failures and errors. All nine processes exited successfully. All 988 extracted files remained byte-identical. That run did not execute the Windows executable or the physical backups.

**Scope of the acceptance.** ChatGPT verified the submitted source, the mathematical regression, the archive integrity, all seven candidate records, all 102 trusted records, and the nine restoration checks, including the twelve native tests. Native Windows execution and the physical backup checks were performed on this computer and are recorded in §8. Second-computer portability has not been established. The executable was not run on Windows 10, 32-bit Windows, or ARM Windows.

**Backups confirmed again** on 2026-12-02 at 20:43 local, after this acceptance, with 0 findings: PROJECT-01 local and external (62 files each, manifest `e0436267…5427`, records index `e5b42e21…113a`); PROJECT-02 local and external (22 files each, manifest `52ee92ba…b9e4`, records index `e1da95da…5992`); both supplemental copies (3 files, index `a54e9f42…0d92`); PROJECT-03 local and external (22 files each, manifest `12eaf1e4…a370`, records index `97f8f76d…f8ff`); PROJECT-04 local and external (22 files each, manifest `8ba70042…5891`, records index `045c2e09…f16d`); PROJECT-05 local and external (22 files each, manifest `eb71a1d9…8826`, records index `73f5d141…c5f0`). No backup was replaced.

**Known limits, retained.** Native Windows execution was not repeated by ChatGPT. Portability beyond this computer is unverified. The seven pinned wheel hashes are not a byte audit of every installed file. The executable and the backup mechanisms are not security sandboxes. The indexed limitations file remains the historical statement from the evidence assembly.

**Line endings.** The existing `.gitattributes` rules already mark both PROJECT-05 records collections, both records indexes, and `candidate/CANDIDATE.txt` as `-text`. No attribute rule was added or changed for this checkpoint. The check passed after staging: 122 files are staged and every staged blob matches its working-tree bytes. The candidate index is still `dcbd2468…68fd` and the trusted index is still `73f5d141…c5f0`.

**Staged, not committed.** The publication set is the README status lines, this completion record, the interface status, and `evidence/v1.0.0/` except `proposed/make_release_records.py`, which is already in the packaging commit. The attribute rules are already in the packaging commit and are not part of this change. Review-only files, including the handoff, the scope manifest, and this review archive, are not in that set. Root `main.py` and `%SystemDrive%/` stay untracked. Nothing is committed, pushed, or published until ChatGPT reviews this checkpoint and the Author authorizes it. PROJECT-06 has not been started. The executable was not rebuilt.

## 10. Publication (Author authorized, 2026-12-02)

This section records the publication that §9 said was still pending. §9 is unchanged. The historical sentences in §1 through §9, including the statements that publication was pending and that the local commits were not pushed, remain the record of those checkpoints.

| Fact | Value |
|---|---|
| publication commit | `9ff243f9614d5affa33a11f7cde505b9ed144f02` |
| parent | `18f59f5acefa0ce55f957d47b9464931762fa37e` |
| files in that commit | 122, the reviewed set |
| local `main` and `origin/main` | both that commit |

The push also published three earlier local commits that were not yet on GitHub: `219db56f704c3e545bf452923a1869a50ad6c4e6` (stage 1), `3b5cbaca42f2de4b9ab1630cdff4f2f02951da4f` (stage 2), and `18f59f5acefa0ce55f957d47b9464931762fa37e` (stage 3 packaging). The published range is `5a633a5786ae18c9514d70ed0fb219e7864545e4..9ff243f9614d5affa33a11f7cde505b9ed144f02`.

ChatGPT's publication review archive was `4032762b0a550be321e9332fdf87cc8a3faf72a486ee415f3ebd490ce485a9f6` (15,432,395 bytes, 988 members, 986 indexed files). ChatGPT accepted the publication report. The committed blobs matched the approved 122-file manifest before the commit. `make_release_records.py` was already in the packaging commit and was correctly outside that 122-file set.

**Independent Linux regression** of that archive: nine suites, 789 executions, 45 reported skip records including class-level skips, zero failures and errors. All nine processes exited successfully. All 988 extracted files remained byte-identical.

The protected identities in §9 were unchanged. The executable was not rebuilt. Portability beyond this Windows 11 AMD64 computer remains unverified. PROJECT-06 has not been started.

After the push, `git status` listed only the untracked root `main.py` and `%SystemDrive%/`. No tracked file was modified. The records collections and both indexes were not touched.

This documentation correction is not part of commit `9ff243f`. It is not committed until ChatGPT reviews it and the Author authorizes the commit.
