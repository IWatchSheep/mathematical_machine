# PROJECT-03 — Completion Record

**Status (2026-12-02): PUBLISHED. PROJECT-03 version 1.0.0 is accepted and published for the verified Windows 11 AMD64 environment (§11, §12), commit `7c20667b8b69d644f817a9ac45f4b2ea555969ed`. The accepted executable must not be rebuilt. PROJECT-04 has not been started.**

The Author authorized the mathematical core after ChatGPT accepted the documentation checkpoint (archive `94c4ee1c9ed1e1ae970b24fa3cb36258f28a12a2fb7e74fb9d315eede4fbd317`). Stage 2 was later accepted and committed. This record now also covers that container and the stage 3 candidate. PROJECT-04 has not been started.

## 1. Project and source

- **Project:** PROJECT-03, Common subdivisions and cycles (README §C, Stage B).
- **Sources:** README §F.3, §G.5.3, §F.5.2 M-B1 … M-B5 and M-0, §F.5.3 N-1, §G.7.2 B, §G.7.3 S-1, §G.8 N-12.
- **Reused, not copied:** PROJECT-02's exported `rational_gcd` and `Lattice`; PROJECT-01's `join`, `meet`, `equal_partition_cuts`, and `SegmentedChain`.
- **Proofs:** `PROOFS.md` in this package.

## 2. Implemented files

| File | Purpose |
|---|---|
| `core.py` | M1, the common period, M2 or its absence, the four identities, and the conditional union |
| `__init__.py`, `demo.py` | exports; fixture M stage B, M-0, N-1, N-12 |
| `tests/test_core.py` | hand-stated examples, a gcd oracle that does not call `rational_gcd`, the union check through 30 |
| `INTERFACE.md`, `PROOFS.md`, `COMPLETION_RECORD.md` | this stage's contract, arguments, and status |

There is no `cli.py`, container, packaging, or evidence tree.

## 3. What the core reports

`merge(lattice_a, lattice_b, cycle_start=None)` returns M1, `lcm(width_a, width_b)`, and either a `CommonCycle` or `NoCommonCycle`.

`width-product` applies to every pair. `m1-product`, `coprime-units`, and `cycle-units` apply only when M2 exists. The union is one cycle of the boundary join. It is omitted when M2 is absent, and when a supplied `cycle_start` is not on both lattices. A start that is not shared does not remove M2.

## 4. Contract points recorded during review

ChatGPT's first reading of this core (archive `e24f6d498771418ec713b8adb3c22011bdde4c7637b6c192137041a83c3c01bd`) accepted the merger mathematics and asked for two contract points to be made explicit.

- **Fitted results stay outside this core.** README §F.3 allows two `Fitted` results or two `Lattice` values. Stage 1 implements the lattice operation. The Stage 2 adapter is the part that will read `.lattice` from two fitted results of one mode. `merge` rejects a `Fitted` value with `TypeError`.
- **`shared_lines` checks the interval first.** A float or an inverted interval is the same error when the cycle is absent as when it exists. `NoCommonCycle` returns no lines only after that check.

## 5. Not in this stage

No executable, no backup, and no change to PROJECT-01, PROJECT-02, the three infrastructure packages, the trusted records, or the published README. The published README still says PROJECT-03 has not been started; that sentence belongs to commit `5bf54626dbfc9e1fb97020c75bb004d5e7beb782`.

## 6. Accepted core fingerprint

Stage 1 was committed before this stage was written. The commit is `d76b9d2e69b0552e2f33a80777ffe0d6aae7675b`, parent `5bf54626dbfc9e1fb97020c75bb004d5e7beb782`. It is local only.

`core.py` is SHA-256 `2aa598d0a50d98f7e2a2f6ef61b0ff37590472e842b4499fced850a2412ddc1e`. That is the file ChatGPT accepted in archive `4193ee516fc8aa680a0fb716c45875d8d81122268a020f54e8ba616961ee6955`. Stage 2 does not change it.

## 7. Stage 2

The container is two independent transcriptions of README §G.5.3. The frozen sorter approves them and sorts every request and result. The command is `merge`.

`adapter.lattices_from_fitted` reads `.lattice` from two `Fitted` results and refuses a different mode or an unconstrained fit. The core still refuses a `Fitted` value directly.

Readings R-1 through R-6 are in `container/rules_source.py`. The two points that the rule language cannot express are checked by the command: the two lattice names are distinct and name the two rows (P03.E1), and the union is omitted unless the cycle exists and a supplied start is shared.

Trusted container digests, recorded after S.OP.CHECK passed:

- rules `42bd301b6f189b69d78e557169b47c06d747c12bf252b742c26763bc4a9cf18d`
- reference `bc6713492dcb7fff598fe1c85b4bf8a58005b47dd02e9cd38c9d7c5584a8c59a`

## 8. Contract corrections, accepted with stage 2

ChatGPT's review of archive `a299b3be496c07658c0461d0a040f5616388b1d9fff5b63313cc15c795207f10` accepted the mathematics and named two command defects. `core.py` was not changed. Archive `3b8163f650a214214c2e8102fca469c2bb19f7ce52f3b971d816f7fcedf25a05` then accepted the corrections, including the shared-source case.

- **Sources.** A request lattice's SourceRef is copied onto every result row derived from that lattice. The source document, run, table and key stay the original upstream or fixture identity. They are not rewritten to the request. A lattice with no SourceRef adds none (§G.1.4, §G.5.3). When both lattices cite the same original source and role, a shared result row keeps that relationship once. If the origin or source run disagrees, the command reports the conflict and does not choose one copy.
- **Diagnostics.** P03.E1 is still exit 2, and it now writes the problems CSV beside the error document, by the same path PROJECT-02 uses (§G.1.6).

## 9. Stage 3 candidate

The packaging loads PROJECT-01's accepted build and backup tools as separate module objects and gives them PROJECT-03's names. PROJECT-01, PROJECT-02, the frozen sorter, and `core.py` are unchanged. The executable is onedir, interface `0.2.0`, artifact `1.0.0`, built from commit `fb3c0f5f7390c0636bb38df12268c6ec831336e0` with the pinned environment (CPython 3.15.2, PyInstaller 6.22.3). It is staged at `build/stage/p03-rev-fb3c0f5/release/project03/v1.0.0/` and is not a trusted release. It has not been copied to `dist/`. No permanent backup has been made.

- executable SHA-256 `797c57d10a5a3321912615a4e3dd4d20d903aaf4c26942a80f769a749ee3ce9c`
- manifest SHA-256 `12eaf1e40232ede3fde049d21cb0274d72a0c847526501666c455a9908cba370`
- source fingerprint `cffc4d8190983a67b15d2f383a24bd4a9d568269dedad5c8e74b58293002d4c2`
- candidate records index `90a5eaee7d0ca1f40351498fa0b001251e4dd71807a036f173e196162bdd9a8a` (the original seven records, preserved, not trusted)
- proposed records index `97f8f76dea7926e5ae3630fab2e65e78b4da31499a8652c16173c20110c2f8ff` (expanded evidence, not trusted; the wheel-download log's personal paths are redacted)

The expanded records are under `evidence/v1.0.0/proposed/`. They add the original manifest, the 55-file committed snapshot, a recoverable git bundle of `fb3c0f5`, the four recipe files, the build log, the detailed native test log, and the seven downloaded wheel hashes. The executable was not rebuilt.

Native Windows tests of that staged executable passed: 23 tests, 0 failures. The accepted PROJECT-01 and PROJECT-02 executables, manifests, and PROJECT-02 records index were unchanged.

The sentences above describe that candidate checkpoint. Section 10 records what the Author authorized after ChatGPT accepted archive `10e27872ac0cf6eef7ef167c6065a65607ea2d50abe7ae3ff52b2e6536122872`.

## 10. Trusted records, promotion, backups and restoration

ChatGPT granted full approval of the expanded release evidence and the privacy correction. The Author then authorized designation of the expanded index, promotion of the existing executable, and the two permanent backups. These documentation changes are in the working tree and are not committed. Publication is not declared. PROJECT-04 has not been started.

**Accepted evidence archive:** `10e27872ac0cf6eef7ef167c6065a65607ea2d50abe7ae3ff52b2e6536122872` (6,942,131 bytes, 697 members). Preserved unmodified as `build/review_10e27872.zip` before the backup-review archive replaced `CHATGPT_REVIEW.zip`.

**ChatGPT's independent Linux regression** of that archive: seven suites, 637 executions, 608 passes, 29 method skips, four additional class-level skips, zero failures and errors. All 697 extracted files stayed byte-identical. That run did not execute the Windows backup or restoration below.

**Designation.** The expanded records index bytes were unchanged, so the fingerprint ChatGPT approved is now designated trusted configuration. The 76 indexed records were not modified. The original seven-record candidate index is preserved separately and was not replaced.

| Identity | Kind | Value |
|---|---|---|
| source commit | Git commit | `fb3c0f5f7390c0636bb38df12268c6ec831336e0` |
| committed-source snapshot (55 files) | SHA-256 | `cffc4d8190983a67b15d2f383a24bd4a9d568269dedad5c8e74b58293002d4c2` |
| executable | SHA-256 | `797c57d10a5a3321912615a4e3dd4d20d903aaf4c26942a80f769a749ee3ce9c` |
| artifact manifest | SHA-256 | `12eaf1e40232ede3fde049d21cb0274d72a0c847526501666c455a9908cba370` |
| records index (76 records), designated trusted | SHA-256 | `97f8f76dea7926e5ae3630fab2e65e78b4da31499a8652c16173c20110c2f8ff` |
| candidate records index (7 records), preserved | SHA-256 | `90a5eaee7d0ca1f40351498fa0b001251e4dd71807a036f173e196162bdd9a8a` |
| `core.py` | SHA-256 | `2aa598d0a50d98f7e2a2f6ef61b0ff37590472e842b4499fced850a2412ddc1e` |
| frozen sorter | SHA-256 | `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` |

Before the copy, the release was checked again: 22 artifact files, the manifest, the executable, all 76 indexed records, the records index rebuilt from those records, the 55-file source snapshot, the git bundle (clone HEAD equals `fb3c0f5`, `fsck --full` exit 0), the mathematical core, both production container documents, the frozen sorter, and the accepted PROJECT-01 and PROJECT-02 executables, manifests, and records indexes. There were no discrepancies. The indexed file `records/logs/limitations.txt` still says the index is proposed and that no backup has been made. Those sentences describe the evidence as assembled. They were not edited, because editing them would change the index ChatGPT accepted. The same is true of `source_commit.txt`.

**Promotion.** `dist/project03/` did not exist. The staged release was copied to `dist/project03/v1.0.0/` and nothing already there was overwritten. The copy is 23 files: the manifest plus the 22 artifact files, 21,922,232 bytes. INFRA-02 `verify_artifact` reported 22 artifact files and 0 findings. No copied file is a link or a hard link. The executable hash was the same in the staged folder and in `dist/` after the copy. The executable was not rebuilt, and the staged folder was not deleted.

**Verified environment.** Windows 11, version 10.0.26300, 64-bit AMD64 (PE machine `0x8664`). The executable was not run on a second computer, on Windows 10, or on a 32-bit or ARM installation. Portability beyond this computer has not been established.

**Backups.** Made with the accepted PROJECT-03 wrapper around PROJECT-01's frozen backup tool, into the two locations the Author authorized on 2026-11-28. The external drive was used only after its existing PROJECT-01 1.1.0 and PROJECT-02 1.0.0 backups verified (62 and 22 artifact files, 0 findings), including the PROJECT-02 supplemental investigation (3 files). Nothing of PROJECT-01 or PROJECT-02 was deleted or overwritten. `project03/v1.0.0` was absent from both locations. Each PROJECT-03 backup then verified at creation and again separately: 22 artifact files, 0 findings, manifest `12eaf1e4…a370`, records index `97f8f76d…f8ff`. After both backups, the PROJECT-01 and PROJECT-02 copies still verified with 0 findings. Reports: `evidence/v1.0.0/final/backups/`. Private paths are not recorded here.

**Restoration from the external backup** (`final/restore_test.py`, label `p03-external1`):

| Step | Result |
|---|---|
| external backup before the restore | pass, 22 artifact files, 0 findings |
| restored copy | pass, 22 artifact files, 0 findings |
| `dist/` renamed away, so the tests could not use the original executable | pass |
| 8 native acceptance tests on the restored executable | pass, 8/8 in 4.740s |
| restored copy after the tests | pass, 0 findings |
| `dist/` returned and verified; executable hash unchanged | pass |
| external backup after the test | pass, 0 findings |
| original trusted records index | unchanged |
| original seven-record candidate index | unchanged |

The original artifact was not deleted. PROJECT-03 has no supplemental investigation, so this restore follows PROJECT-01's procedure.

**Regression after the restoration.** All seven suites passed on this computer, and the protected fingerprints were identical before and after: the executable, the manifest, both PROJECT-03 records indexes, `core.py`, both container documents, the frozen sorter, the accepted PROJECT-01 and PROJECT-02 executables, manifests and records indexes, and the PROJECT-02 supplemental index.

| Suite | Executions | Passed | Method skips | Class skips |
|---|---|---|---|---|
| machine_exchange | 59 | 59 | 0 | 0 |
| machine_runner | 69 | 65 | 4 | 0 |
| machine_sorter | 243 | 243 | 0 | 0 |
| project01_ordered_units | 118 | 109 | 9 | 1 |
| project02_uniform_fitting | 101 | 97 | 4 | 0 |
| project03_subdivisions_cycles | 61 | 61 | 0 | 0 |
| tools | 5 | 5 | 0 | 0 |
| Total | 656 | 639 | 17 | 1 |

Zero failures. The class skip is PROJECT-01's onefile executable, which is not configured. The method skips are symbolic links this account cannot create, PROJECT-01 onefile cases, and the source-launcher library tests that have no separate library. ChatGPT's Linux run of the earlier archive passed the symbolic-link cases. The archive tool runs these seven suites again for `TEST_RESULTS.csv`.

**Known limits.** Native Windows execution and the physical backup checks were performed on this computer. ChatGPT has not repeated them. Portability beyond this Windows 11 AMD64 computer is unverified. The seven pinned wheel hashes were checked by download; that is not a byte audit of every installed file. The executable and the backup mechanisms are not security sandboxes. The local commits are not pushed.

**Still required before publication.** ChatGPT's review of this backup, restoration and documentation evidence. No publication, no commit of these documentation updates, and no push, until that review and the Author's authorization. The executable must not be rebuilt for that review. PROJECT-04 has not been started.

## 11. Final technical acceptance (ChatGPT, 2026-12-02)

**FULL TECHNICAL APPROVAL. PROJECT-03 version 1.0.0 is technically accepted** for the verified Windows 11 AMD64 environment. Publication of this record and the release evidence is pending the Author's authorization. This section supersedes the "still required" note in §10. §10 is unchanged. PROJECT-04 has not been started.

**Accepted review archive:** `ea7cc9a21003eb4b7e8ee84f75b10e41af28692adb8ee340c06e05034169c04e` (6,956,753 bytes, 708 members, 706 indexed files, all sizes and hashes verified).

**Accepted identities**

| Identity | Kind | Value |
|---|---|---|
| source commit | Git commit | `fb3c0f5f7390c0636bb38df12268c6ec831336e0` |
| committed-source snapshot (55 files) | SHA-256 | `cffc4d8190983a67b15d2f383a24bd4a9d568269dedad5c8e74b58293002d4c2` |
| executable | SHA-256 | `797c57d10a5a3321912615a4e3dd4d20d903aaf4c26942a80f769a749ee3ce9c` |
| artifact manifest | SHA-256 | `12eaf1e40232ede3fde049d21cb0274d72a0c847526501666c455a9908cba370` |
| trusted release records index (76 records) | SHA-256 | `97f8f76dea7926e5ae3630fab2e65e78b4da31499a8652c16173c20110c2f8ff` |
| preserved candidate records index (7 records) | SHA-256 | `90a5eaee7d0ca1f40351498fa0b001251e4dd71807a036f173e196162bdd9a8a` |
| `core.py` | SHA-256 | `2aa598d0a50d98f7e2a2f6ef61b0ff37590472e842b4499fced850a2412ddc1e` |
| frozen sorter | SHA-256 | `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` |

The trusted records and the preserved candidate records were not altered for this acceptance. `records/logs/limitations.txt` and `candidate/CANDIDATE.txt` still describe the earlier checkpoint, including the sentences that say the index is not trusted and that no backup was made. Those files were not rewritten. The executable was not rebuilt.

**Independent Linux regression** of archive `ea7cc9a2…c04e`: seven suites, 637 executions, 608 passes, 29 method skips, four additional class-level skips, zero failures and errors. All seven processes completed. All 708 extracted files remained byte-identical. That run did not execute the Windows executable or the physical backups.

**Scope of the acceptance.** ChatGPT verified the submitted source, the mathematical regression, the archive integrity, both records indexes, and the nine restoration checks, including the eight native tests. Native Windows execution and the physical backup checks were performed on this computer and are recorded in §10. Second-computer portability has not been established. The executable was not run on Windows 10, 32-bit Windows, or ARM Windows.

**Backups confirmed again** on 2026-12-02 at 16:04 local, after this acceptance, with 0 findings: PROJECT-01 local and external (62 files each, manifest `e0436267…5427`, records index `e5b42e21…113a`); PROJECT-02 local and external (22 files each, manifest `52ee92ba…b9e4`, records index `e1da95da…5992`); both supplemental copies (3 files, index `a54e9f42…0d92`); PROJECT-03 local and external (22 files each, manifest `12eaf1e4…a370`, records index `97f8f76d…f8ff`). No backup was replaced.

**Known limits, retained.** Native Windows execution was not repeated by ChatGPT. Portability beyond this computer is unverified. The seven pinned wheel hashes are not a byte audit of every installed file. The executable and the backup mechanisms are not security sandboxes. The indexed limitations file remains the historical statement from the evidence assembly.

**Publication checkpoint, this computer** (CPython 3.15.2, Windows 11 AMD64). The seven suites passed after the acceptance status was recorded, and the protected fingerprints were identical before and after. Counts: machine_exchange 59 passed; machine_runner 69 executions, 65 passed, 4 method skips; machine_sorter 243 passed; project01_ordered_units 118 executions, 109 passed, 9 method skips, plus 1 class skip; project02_uniform_fitting 101 executions, 97 passed, 4 method skips; project03_subdivisions_cycles 61 passed; tools 5 passed. Zero failures. The archive tool runs these seven suites again for `TEST_RESULTS.csv`.

**Line endings.** `.gitattributes` now marks both PROJECT-03 records collections and both records indexes `-text`, so Git does not convert their line endings. The rules are limited to `evidence/v1.0.0/candidate/records/**`, `candidate/records_index.json`, `evidence/v1.0.0/proposed/records/**`, and `proposed/records_index.json`. The check passed after staging: 105 files are staged, 85 of them are those two collections and their indexes, and every staged blob matches its working-tree bytes. The candidate index is still `90a5eaee…9a8a` and the trusted index is still `97f8f76d…f8ff`.

**Staged, not committed.** The publication set is the README status lines, this completion record, the interface status line, the `.gitattributes` rules, and `evidence/v1.0.0/`. Review-only files, including the handoff and this review archive, are not in that set. Root `main.py` and `%SystemDrive%/` stay untracked. Nothing is committed, pushed, or published until ChatGPT reviews this checkpoint and the Author authorizes it. PROJECT-04 has not been started.

## 12. Publication (Author authorized, 2026-12-02)

This section records the publication that §11 said was still pending. §11 is unchanged. The historical sentences in §1 through §11, including the statements that publication was pending and that the local commits were not pushed, remain the record of those checkpoints.

| Fact | Value |
|---|---|
| publication commit | `7c20667b8b69d644f817a9ac45f4b2ea555969ed` |
| parent | `fb3c0f5f7390c0636bb38df12268c6ec831336e0` |
| files in that commit | 105, the reviewed set |
| local `main` and `origin/main` | both that commit |

The push also published three earlier local commits that were not yet on GitHub: `d76b9d2e69b0552e2f33a80777ffe0d6aae7675b` (stage 1), `17d4418d0f5fd9f94fb847b4003fa72e4425d102` (stage 2), and `fb3c0f5f7390c0636bb38df12268c6ec831336e0` (stage 3). The published range is `5bf54626dbfc9e1fb97020c75bb004d5e7beb782..7c20667b8b69d644f817a9ac45f4b2ea555969ed`.

ChatGPT's publication review archive was `f6ad5905173f54006a56084721b6214c1cb3e23512d0f23e62f48389668d80d7` (6,966,705 bytes, 712 members). ChatGPT accepted the publication report, and the uploaded archive retained that fingerprint. The committed blobs matched the approved 105-file manifest before the commit.

The protected identities in §11 were rechecked after the push and were unchanged. The executable was not rebuilt. Portability beyond this Windows 11 AMD64 computer remains unverified. PROJECT-04 has not been started.

**Four working-tree status lines.** After the push, `git status` listed four files as modified. Their raw working-copy bytes are identical to the blobs in `7c20667`. `git hash-object`, with and without filters, equals each committed blob. `git diff` showed no content change. `core.autocrlf` is true on this checkout. These paths are outside the `text eol=lf` rules and outside the `-text` records rules, so Git warns that LF would be replaced by CRLF the next time Git rewrites them. `git update-index --refresh` reported that each file needs update and did not change the index blobs. A following `git status` no longer lists them. No file was rewritten, and no repository-wide line-ending conversion was performed. The records collections and both indexes were not touched.

| File | Bytes | SHA-256 |
|---|---|---|
| `evidence/v1.0.0/final/regression/post_restore.json` | 6,831 | `913dd56d736f0452f5ee841e084222f7635be3a193fd8f1e72c0c53e5b52a495` |
| `evidence/v1.0.0/final/regression/publication_checkpoint.json` | 6,831 | `d2be5516ef08870862a265b3ea889f8446dd5062ec15ee60778824f94314cd8e` |
| `evidence/v1.0.0/final/restore_test.py` | 5,545 | `6376fbec6a2314004ad9ae6af363b2352326243491fb97828864052ea7335c69` |
| `evidence/v1.0.0/final/run_regression.py` | 3,347 | `662f913b68810243a5e7a8e0c7a9921420ca63280d5c3b44651fbd358e51f414` |

This documentation correction is not part of commit `7c20667`. It is not committed until ChatGPT reviews it and the Author authorizes the commit.
