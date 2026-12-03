# PROJECT-04 — Completion Record

**Status (2026-12-02): PUBLISHED. PROJECT-04 version 1.0.0 is accepted and published for the verified Windows 11 AMD64 environment (§9, §10), commit `47bdb9fd2160455141330e720f58debefccdc775`. The accepted executable must not be rebuilt. PROJECT-05 has not been started.**

**Stage 1 record:** the mathematical core was implemented for review. The paragraphs below are that record.

**Current status:** ChatGPT accepted stage 1, archive `7e9e2d8ddb5b86c61c3e6417bc7712e4cdfde4bdc58c43cf8cad4127bef60522`. The Author authorized a local commit only. That commit is `1999262228f8e5b5d1d67933774df838a7b4763e`, parent `3212e1156e0534279210b105c6c0c4b949525624`. `origin/main` is still `3212e1156e0534279210b105c6c0c4b949525624`. Stage 2, the container and command, is implemented for review and is not committed. PROJECT-05 has not been started. No executable has been built.

The Author authorized this stage after ChatGPT accepted the PROJECT-03 publication-status documentation, archive `02887935e597fee9b57ddd6dc6baf6e6bc4e54dce6754a0be091aeefba781df4`. That documentation was then committed and pushed as `3212e1156e0534279210b105c6c0c4b949525624`, parent `7c20667b8b69d644f817a9ac45f4b2ea555969ed`. Local `main` and `origin/main` were both that documentation commit before this core was written.

## 1. Project and source

- **Project:** PROJECT-04, Row 1 and boundary preservation (README §C, Stage C).
- **Sources:** README §F.3, §F.4 (A1, A2, A4), §F.5.2 M-C1 through M-C5, §F.5.3 N-4 and N-5, §G.1.3, §G.5.4, §G.7.3 S-1 and S-2, §G.8.
- **Reused, not copied:** PROJECT-02's `Lattice.index_of`, `boundaries`, `group_spans`, `fit`, and `exact`; PROJECT-03's `merge`, to obtain the master lattice from the accepted row fits.
- **Proofs:** `PROOFS.md` in this package.

## 2. Implemented files

| File | Purpose |
|---|---|
| `core.py` | Row 1 columns, both index systems, alignments, group spans, and the six terminal statuses |
| `__init__.py`, `demo.py` | exports; fixture M, M′, N-4, and both N-5 results |
| `tests/test_core.py` | the master example, an index oracle that does not call `index_of`, the coordinate fixtures, and the precedence cases |
| `INTERFACE.md`, `PROOFS.md`, `COMPLETION_RECORD.md` | this stage's contract, arguments, and status |
| `run_regression.py` | the seven published suites plus this one |

There is no `cli.py`, container, packaging, or evidence tree.

## 3. What the core reports

`row1(lattice, mode, rows, piece)` returns the columns of the supplied lattice over the piece. Required boundaries off that lattice are an input error. Sound boundaries under G-fit keep their coordinates and are `aligned` or `non-aligned`. The terminal status is the first match in the order `absent`, `not-at-finish`, `off-grid`, `invalid-span`, `outside-piece`, `valid`.

## 4. Not in this stage

No executable and no change to PROJECT-01, PROJECT-02, PROJECT-03, the three infrastructure packages, or the trusted records. The published README still says PROJECT-04 has not been started; that sentence belongs to the documentation commit above. This core does not edit it.

The published README's active status is unchanged on purpose. A later documentation change would be a separate authorization.

## 5. Limits

Stage 1 does not decide whether the supplied lattice is M1 or a refinement of M1. It refuses a value that is not a lattice, including a common cycle and a fitted result. The stage 2 adapter is the part that would check a merger result before calling `row1`.

Native execution, an executable, and portability are not claims of this stage. PROJECT-05 has not been started.

## 6. Stage 2

The command is `row1`. The rule document and the architecture reference are independent transcriptions of README §G.5.4. `S.OP.CHECK` passes. The trusted digests, recorded in `cli.py`, are:

- `project04_rules.json` SHA-256 `31db4d91ae4b7eb40a94139b40265e700e30171c604cd2102df9b27a884207df`
- `project04_reference.json` SHA-256 `a6b33f9a5a018f2f6315527efe28683feb83ad48bb862b816871e4757a86cd5f`

Readings where the section does not name a rule-language detail: the terminal row has an identifier; optional piece times stay optional; a lattice offset is a non-negative rational strictly less than the width; one phase-A row and one phase-B row are checked by the command; M1 or M4 is checked by the adapter; a copied group span that disagrees with the sounds is an input error; alignment indices are present only when the boundary is aligned.

The adapter fits both rows in the requested mode and accepts the supplied lattice only when its width is `w/n` and its offset is the M1 offset modulo that width. `core.py` was not edited. Its SHA-256 remains `05738407ab86570d3d279baaa6e1c2b6ab37b46f5c0a9e576183b2d272180392`.

Source references are copied onto the result rows that come from the input row. One shared original source is one relationship. Conflicting origin or source run is exit 2, with the problems CSV, and is not an internal error. Input errors and unsupported input also write that CSV.

This stage does not push, package an executable, or start PROJECT-05. The published README is unchanged.

## 7. Stage 3 packaging

Stage 2 is local commit `f7bca5648c93c7929a30fc4e5258e964009ccf7d`, parent `1999262228f8e5b5d1d67933774df838a7b4763e`. It has not been pushed. `origin/main` remains `3212e1156e0534279210b105c6c0c4b949525624`.

The packaging loads PROJECT-01's accepted build and backup tools as separate module objects and gives them PROJECT-04's names. The executable is onedir, interface 0.2.0, artifact 1.0.0. It is built from the commit that contains this packaging, using that commit's stored blobs, after the commit. The build does not write `dist/`. No permanent backup is made. A records index made from the staged release is proposed until review. It is not trusted. PROJECT-05 has not been started. The published README is unchanged.

The packaging implementation is local commit `52acc2f6f1c589eedd648eac1570104044a9ba1c`, parent `f7bca5648c93c7929a30fc4e5258e964009ccf7d`. It has not been pushed.

The executable was built once from that commit's blobs, label `p04-rev-52acc2f`, with the pinned environment (CPython 3.15.2, PyInstaller 6.22.3). It is staged at `build/stage/p04-rev-52acc2f/release/project04/v1.0.0/`. It has not been copied to `dist/` and has not been rebuilt.

- executable SHA-256 `dd82653ef54efc746e4348ad213141c658bd7d4ebe21b6eaeb5a28ec21356b9a`
- manifest SHA-256 `8ba70042a5af29a33b00ad13ceac350f3f3b47197cbc2dea569561af80f75891`
- 22 artifact files, 21,945,536 bytes
- committed-source fingerprint `3a7a79864aba205039e0c64f8c1444a781f63a4959ed912123800b9078873863` (67 files)
- candidate records index `a25da3663581da9a265574c76e98b8baafa07885f71ec2cb16c9930d7b96f894` (seven records, preserved, not trusted)
- proposed records index `045c2e097a2e8725788cf3c73b3904e1a888fcdee66a3096e7158a593e64f16d` (89 records, not trusted)

The proposed records include the manifest, the 67-file snapshot, a recoverable git bundle of `52acc2f6`, the five recipe files, the build log, the wheel-download log and wheel hashes, and the native acceptance log. Native Windows tests of the source launcher and the staged executable passed: 19 tests, 0 failures. Text evidence was searched for personal information before either index was written.

These hash sentences, and the evidence files, are not in commit `52acc2f6`. They are uncommitted review material. Neither index is trusted. No permanent backup was made. PROJECT-05 has not been started.

## 8. Trusted records, promotion, backups and restoration

ChatGPT granted full approval of the executable packaging and the expanded release evidence. The Author then authorized designation of the expanded index, promotion of the existing executable, and the two permanent backups. These documentation changes are in the working tree and are not committed. PROJECT-05 has not been started. The sentences in §7 describe the evidence before this authorization. §7 is unchanged.

**Accepted evidence archive:** `6b62008f9ef27fe5b73d7347994a75edf83ebc10969868393519a6a2b76670aa` (10,639,015 bytes, 835 members). Preserved unmodified as `build/review_6b62008f.zip` before this backup-review archive replaced `CHATGPT_REVIEW.zip`.

**ChatGPT's independent Linux regressions** of that archive: two complete runs, eight suites, 710 executions per run, 39 reported skip records including class-level skips, zero failures and errors. All 835 extracted files stayed byte-identical. Those runs did not execute the Windows backup or restoration below.

**Designation.** The expanded records index bytes were unchanged, so the fingerprint ChatGPT approved is now designated trusted configuration. The 89 indexed records were not modified. The original seven-record candidate index is preserved separately and was not replaced.

| Identity | Kind | Value |
|---|---|---|
| source commit | Git commit | `52acc2f6f1c589eedd648eac1570104044a9ba1c` |
| committed-source snapshot (67 files) | SHA-256 | `3a7a79864aba205039e0c64f8c1444a781f63a4959ed912123800b9078873863` |
| executable | SHA-256 | `dd82653ef54efc746e4348ad213141c658bd7d4ebe21b6eaeb5a28ec21356b9a` |
| artifact manifest | SHA-256 | `8ba70042a5af29a33b00ad13ceac350f3f3b47197cbc2dea569561af80f75891` |
| records index (89 records), designated trusted | SHA-256 | `045c2e097a2e8725788cf3c73b3904e1a888fcdee66a3096e7158a593e64f16d` |
| candidate records index (7 records), preserved | SHA-256 | `a25da3663581da9a265574c76e98b8baafa07885f71ec2cb16c9930d7b96f894` |
| `core.py` | SHA-256 | `05738407ab86570d3d279baaa6e1c2b6ab37b46f5c0a9e576183b2d272180392` |
| frozen sorter | SHA-256 | `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` |

Before the copy, the release was checked again: the manifest, the executable, the records index rebuilt from the 89 records, the mathematical core, both production container documents, the frozen sorter, and the accepted PROJECT-01, PROJECT-02, and PROJECT-03 executables, manifests, and records indexes. There were no discrepancies. The indexed files `records/logs/limitations.txt` and `source_commit.txt` still say the index is proposed and that no backup has been made. Those sentences describe the evidence as assembled. They were not edited, because editing them would change the index ChatGPT accepted.

**Promotion.** `dist/project04/` did not exist. The staged release was copied to `dist/project04/v1.0.0/` and nothing already there was overwritten. The copy is 23 files: the manifest plus the 22 artifact files, 21,951,717 bytes. INFRA-02 `verify_artifact` reported 22 artifact files and 0 findings. No copied file is a link or a hard link. The executable hash was the same in the staged folder and in `dist/` after the copy. The executable was not rebuilt, and the staged folder was not deleted.

**Verified environment.** Windows 11, version 10.0.26300, 64-bit AMD64. The executable was not run on a second computer, on Windows 10, or on a 32-bit or ARM installation. Portability beyond this computer has not been established.

**Backups.** Made with the accepted PROJECT-04 wrapper around PROJECT-01's frozen backup tool, into the two locations the Author authorized on 2026-11-28. The external drive was used only after its existing backups verified with 0 findings: PROJECT-01 (62 artifact files), PROJECT-02 (22 artifact files), the PROJECT-02 supplemental investigation (3 files), and PROJECT-03 (22 artifact files), on both the local and external copies. Nothing of those projects was deleted or overwritten. `project04/v1.0.0` was absent from both locations. Each PROJECT-04 backup then verified at creation and again separately: 22 artifact files, 0 findings, manifest `8ba70042…5891`, records index `045c2e09…f16d`. After both backups, the PROJECT-01, PROJECT-02, PROJECT-03, and supplemental copies still verified with 0 findings. Reports: `evidence/v1.0.0/final/backups/`. Private paths are not recorded here.

**Restoration from the external backup** (`final/restore_test.py`, label `p04-external1`):

| Step | Result |
|---|---|
| external backup before the restore | pass, 22 artifact files, 0 findings |
| restored copy | pass, 22 artifact files, 0 findings |
| `dist/` renamed away, so the tests could not use the original executable | pass |
| 9 native acceptance tests on the restored executable | pass, 9/9 in 4.744s |
| restored copy after the tests | pass, 0 findings |
| `dist/` returned and verified; executable hash unchanged | pass |
| external backup after the test | pass, 0 findings |
| original trusted records index | unchanged |
| original seven-record candidate index | unchanged |

The original artifact was not deleted. PROJECT-04 has no supplemental investigation, so this restore follows PROJECT-01's procedure. The local backup, the external backup, and the restored copy were verified again after the test: each has 22 artifact files and 0 findings.

**Regression.** The eight suites are run for this review archive. `TEST_RESULTS.csv` is that run. The protected fingerprints were identical before it: the PROJECT-04 executable, manifest, trusted index, and candidate index; `core.py`; the accepted PROJECT-01, PROJECT-02, and PROJECT-03 executables, manifests, and records indexes; and the PROJECT-02 supplemental index.

**Known limits.** Native Windows execution and the physical backup checks were performed on this computer. ChatGPT has not repeated them. Portability beyond this Windows 11 AMD64 computer is unverified. The executable and the backup mechanisms are not security sandboxes. The local commits are not pushed.

**Still required.** ChatGPT's review of this backup, restoration, and documentation evidence. No commit of these documentation updates, no push, and no rebuild, until that review and the Author's authorization. PROJECT-05 has not been started.

## 9. Final technical acceptance (ChatGPT, 2026-12-02)

**FULL TECHNICAL APPROVAL. PROJECT-04 version 1.0.0 is technically accepted** for the verified Windows 11 AMD64 environment. Publication of this record and the release evidence is pending the Author's authorization. This section supersedes the "still required" note in §8. §1 through §8 are unchanged, including their statements that publication was not yet accepted and that no backup had yet been made. Those sentences remain the record of those checkpoints. PROJECT-05 has not been started.

**Accepted review archive:** `0f8d3388009857956679fd3f8f7b8db1f443c427f9c8c46e72b8b7f7e6d75f81` (10,647,581 bytes, 842 members, 840 indexed files, all sizes and hashes verified). Preserved unmodified as `build/review_0f8d3388.zip`.

**Accepted identities**

| Identity | Kind | Value |
|---|---|---|
| source commit | Git commit | `52acc2f6f1c589eedd648eac1570104044a9ba1c` |
| committed-source snapshot (67 files) | SHA-256 | `3a7a79864aba205039e0c64f8c1444a781f63a4959ed912123800b9078873863` |
| executable | SHA-256 | `dd82653ef54efc746e4348ad213141c658bd7d4ebe21b6eaeb5a28ec21356b9a` |
| artifact manifest | SHA-256 | `8ba70042a5af29a33b00ad13ceac350f3f3b47197cbc2dea569561af80f75891` |
| trusted release records index (89 records) | SHA-256 | `045c2e097a2e8725788cf3c73b3904e1a888fcdee66a3096e7158a593e64f16d` |
| preserved candidate records index (7 records) | SHA-256 | `a25da3663581da9a265574c76e98b8baafa07885f71ec2cb16c9930d7b96f894` |
| `core.py` | SHA-256 | `05738407ab86570d3d279baaa6e1c2b6ab37b46f5c0a9e576183b2d272180392` |
| frozen sorter | SHA-256 | `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` |

The trusted records and the preserved candidate records were not altered for this acceptance. `records/logs/limitations.txt` and `source_commit.txt` still describe the evidence as assembled, including the sentences that say the index is proposed and that no backup was made. Those files were not rewritten. The executable was not rebuilt.

**Independent Linux regression** of archive `0f8d3388…5f81`: eight suites, 710 executions, 39 reported skip records including class-level skips, zero failures and errors. All eight processes exited successfully. All 842 extracted files remained byte-identical. That run did not execute the Windows executable or the physical backups.

**Scope of the acceptance.** ChatGPT verified the submitted source, the mathematical regression, the archive integrity, all seven candidate records, all 89 trusted records, and the nine restoration checks, including the nine native tests. Native Windows execution and the physical backup checks were performed on this computer and are recorded in §8. Second-computer portability has not been established. The executable was not run on Windows 10, 32-bit Windows, or ARM Windows.

**Backups confirmed again** on 2026-12-02 at 18:06 local, after this acceptance, with 0 findings: PROJECT-01 local and external (62 files each, manifest `e0436267…5427`, records index `e5b42e21…113a`); PROJECT-02 local and external (22 files each, manifest `52ee92ba…b9e4`, records index `e1da95da…5992`); both supplemental copies (3 files, index `a54e9f42…0d92`); PROJECT-03 local and external (22 files each, manifest `12eaf1e4…a370`, records index `97f8f76d…f8ff`); PROJECT-04 local and external (22 files each, manifest `8ba70042…5891`, records index `045c2e09…f16d`). No backup was replaced.

**Known limits, retained.** Native Windows execution was not repeated by ChatGPT. Portability beyond this computer is unverified. The seven pinned wheel hashes are not a byte audit of every installed file. The executable and the backup mechanisms are not security sandboxes. The indexed limitations file remains the historical statement from the evidence assembly.

**Line endings.** The existing `.gitattributes` rules already mark both PROJECT-04 records collections, both records indexes, and `candidate/CANDIDATE.txt` as `-text`. No attribute rule was added or changed for this checkpoint. The check passed after staging: 109 files are staged and every staged blob matches its working-tree bytes. The candidate index is still `a25da366…f894` and the trusted index is still `045c2e09…f16d`.

**Staged, not committed.** The publication set is the README status lines, this completion record, the interface status, and `evidence/v1.0.0/`. The attribute rules are already in the packaging commit and are not part of this change. Review-only files, including the handoff, the scope manifest, and this review archive, are not in that set. Root `main.py` and `%SystemDrive%/` stay untracked. Nothing is committed, pushed, or published until ChatGPT reviews this checkpoint and the Author authorizes it. PROJECT-05 has not been started. The executable was not rebuilt.

## 10. Publication (Author authorized, 2026-12-02)

This section records the publication that §9 said was still pending. §9 is unchanged. The historical sentences in §1 through §9, including the statements that publication was pending and that the local commits were not pushed, remain the record of those checkpoints.

| Fact | Value |
|---|---|
| publication commit | `47bdb9fd2160455141330e720f58debefccdc775` |
| parent | `52acc2f6f1c589eedd648eac1570104044a9ba1c` |
| files in that commit | 109, the reviewed set |
| local `main` and `origin/main` | both that commit |

The push also published three earlier local commits that were not yet on GitHub: `1999262228f8e5b5d1d67933774df838a7b4763e` (stage 1), `f7bca5648c93c7929a30fc4e5258e964009ccf7d` (stage 2), and `52acc2f6f1c589eedd648eac1570104044a9ba1c` (stage 3 packaging). The published range is `3212e1156e0534279210b105c6c0c4b949525624..47bdb9fd2160455141330e720f58debefccdc775`.

ChatGPT's publication review archive was `321279cde52e2c73872e296f8f10300a930bc9b28f62313bd2cd47544d30b209` (10,656,626 bytes, 843 members, 841 indexed files). ChatGPT accepted the publication report. The committed blobs matched the approved 109-file manifest before the commit. `make_release_records.py` was already in the packaging commit and was correctly outside that 109-file set.

**Independent Linux regression** of that archive: eight suites, 710 executions, 39 reported skip records including class-level skips, zero failures and errors. All eight processes exited successfully. All 843 extracted files remained byte-identical.

The protected identities in §9 were unchanged. The executable was not rebuilt. Portability beyond this Windows 11 AMD64 computer remains unverified. PROJECT-05 has not been started.

After the push, `git status` listed only the untracked root `main.py` and `%SystemDrive%/`. No tracked file was modified. The records collections and both indexes were not touched.

This documentation correction is not part of commit `47bdb9fd`. It is not committed until ChatGPT reviews it and the Author authorizes the commit.
