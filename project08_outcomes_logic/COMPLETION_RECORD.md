# PROJECT-08 completion record

**Status (2026-12-03): PUBLISHED. PROJECT-08 version 1.0.0 is accepted and
published for the verified Windows 11 AMD64 environment (§8, §9), commit
`d48ddb3e790cca64badd071fc7af748dc8aae522`. The accepted executable must not
be rebuilt. PROJECT-09 has not been started.**

**Current status:** published in commit
`d48ddb3e790cca64badd071fc7af748dc8aae522`. Local `main` and `origin/main` are
both that commit. The executable was not rebuilt. `core.py` is unchanged:
SHA-256 `7ec78e148ba5376374fc0260609d3f8a7b728ae56a038a233df9cc83a46c6a77`.
PROJECT-09 has not been started.

## 1. Scope of this stage

`outcome` evaluates one PROJECT-07 journey.

- `not-first-arrival` is not evaluated, and the reason names that status.
- `not-arrived` is evaluated as `incomplete`. A valence on that journey is
  refused.
- A main journey is evaluated as the supplied valence. The valence is not
  read from the polygon.
- A produced episode reports the PROJECT-05 polygon of its terminal
  composition. The training match is reported only when `c*` is supplied,
  and it means every part equals `c*`.
- The composition is accepted only when its knots are the episode's terminal
  knot columns. The result records that `curve_id` and composition for a
  later SourceRef check.

`catalogue` returns the intersection of the supplied attribute sets, checks
each complement pair, and classifies each implication as valid, vacuous, or
witnessed by a counterexample.

`training_relation` reports the match, the polygon, and whether
`n1 = J × c*`. It does not treat those three facts as one fact.

## 2. Proofs and checks

`PROOFS.md` proves that the polygon is affine exactly when all parts are
equal, that a training match implies that shape, and that the two agree
exactly under `n1 = J × c*`. The master examples M-G4 and N-9 are
counterexamples to the unrestricted converse. They are finite witnesses.
The tests in `tests/test_core.py` are finite checks of journeys and
catalogues. They are not the proof.

## 3. What this stage does not do

No command, container, or executable is defined. No SourceRef rows are
copied. PROJECT-01 through PROJECT-07, their executables, trusted records,
permanent backups, and frozen infrastructure are unchanged. The published
README was not edited. The new core is not committed.

## 4. Stage 1 commit

ChatGPT accepted archive `32f90f5823a9a92faa5416ea2adee6487c837c029c40c729b17e186c0644fdc7`.
The local commit is `342567c8e8cc3735a269365879966ab62e46b723`, parent
`aac93453424aef64c8cd1dad696f66c8f17c8704`, nine files. It is not pushed.
`core.py` is SHA-256 `7ec78e148ba5376374fc0260609d3f8a7b728ae56a038a233df9cc83a46c6a77`.
Stage 2 does not edit it.

## 5. Stage 2

`outcome` and `catalogue` are the two commands. The container is `project08.io`
0.2.0. A produced episode is accepted only when the curve and the episode
share one `terminal_curve` source: one source document and the exact Curve
key. A second distinct identity is an input error. The shape's
`terminal_shape` source uses that same document and the exact polygon key.
An unrelated key field is an input error. A different polygon class is an
input error. The command does not write a corrected shape. Matching
composition parts is not that identity. Identical relationships are still
kept once, and a conflicting origin or source run is still refused. The
valuation names the episode, and the episode names the journey. The frozen
sorter is not modified. The named sorter rejections are `P08.E1`.

## 6. Stage 3 — candidate executable and release evidence

ChatGPT accepted the stage 2 archive
`b575e63abc8119176e7b2fbc1ff57841652c1e1a11db45d7099a34a5077fc1a7`, including
the upstream source-identity correction. The Author authorized the local stage
2 commit and this stage.

Stage 2 commit `d1aca7a0e8ff25475c5bf2dccd46e9190367399b` has parent
`342567c8e8cc3735a269365879966ab62e46b723`. Packaging commit
`76d587a01340ebbf205c79be576cc0bb1e4f78af` has parent
`d1aca7a0e8ff25475c5bf2dccd46e9190367399b`. `origin/main` remains
`aac93453424aef64c8cd1dad696f66c8f17c8704`. Neither commit is pushed.

The packaging commit loads PROJECT-01's accepted build and backup tools and
gives them PROJECT-08's names. The executable was built once from that
commit's stored blobs, with the pinned environment CPython 3.15.2 and
PyInstaller 6.22.3. It was not rebuilt for the evidence. It has not been
copied to `dist/`.

| item | value |
|---|---|
| executable | `9c899560734a267ae5611c41613067a284d33413e5dfc8e8552ec74b7ce49399` |
| manifest | `f1b8cc29c57ec75fea67ede13f4cb70d0ec412a1a3610f7ae48975fb28c36ce7` |
| artifact | 22 files, 21,983,783 bytes, onedir, interface 0.2.0, artifact 1.0.0 |
| source fingerprint | `56dcbe4d39d17ce2763542b3b7959cc277ff06700fa73000befc7e2d71c3dfe3` (114 files) |
| candidate index | `abbd1441ba6c2fe67bdf29b146abd81d3dd874834ff9cb673dc50798cb699141`, seven records |
| proposed index | `d59eb16abb6c172aa3c36ce29050ef716aa1706f63201f6c07e367e7b7d5a9b7`, 140 records |
| native acceptance | 29 tests, OK, 8.759s |

The candidate index is the seven required records. The proposed index adds the
manifest, the committed-source snapshot, the recoverable git bundle, the
recipe files, the build log, the wheel fingerprints, and the native acceptance
log. The native run covers the three corrected source-identity refusals on
the executable: a different Shape source document, an unrelated Shape key
field, and a second distinct upstream Curve identity. Text evidence was
searched for the account name and the home directory before either index was
written. The proposed index is not trusted. No permanent backup has been made.
`core.py` remains SHA-256
`7ec78e148ba5376374fc0260609d3f8a7b728ae56a038a233df9cc83a46c6a77`. The rules
and the reference are unchanged. PROJECT-09 has not been started. The hash
sentences in this section are not part of the packaging commit.

## 7. Trusted records, promotion, backups and restoration

ChatGPT granted full approval of the executable packaging and the expanded
release evidence. The Author then authorized designation of the expanded
index, promotion of the existing executable, and the two permanent backups.
These documentation changes are in the working tree and are not committed.
PROJECT-09 has not been started. The sentences in §6 describe the evidence
before this authorization. §6 is unchanged.

**Accepted evidence archive:** `75264e3e40e7391d1eae50c2a30319dd2cfcc288558a6e884387d6c7429c47e6`
(37,345,558 bytes, 1,485 indexed files). Preserved unmodified as
`build/review_75264e3e.zip` before this backup-review archive replaced
`CHATGPT_REVIEW.zip`.

**ChatGPT's independent Linux regression** of that archive: twelve suites,
990 executions, 63 reported skip records including class-level skips, zero
failures and errors. All twelve processes exited successfully. All 1,487
extracted files stayed byte-identical. That run did not execute the Windows
backup or restoration below.

**Designation.** The expanded records index bytes were unchanged, so the
fingerprint ChatGPT approved is now designated trusted configuration. The 140
indexed records were not modified. The original seven-record candidate index
is preserved separately and was not replaced.

| Identity | Kind | Value |
|---|---|---|
| packaging commit | Git commit | `76d587a01340ebbf205c79be576cc0bb1e4f78af` |
| committed-source snapshot (114 files) | SHA-256 | `56dcbe4d39d17ce2763542b3b7959cc277ff06700fa73000befc7e2d71c3dfe3` |
| executable | SHA-256 | `9c899560734a267ae5611c41613067a284d33413e5dfc8e8552ec74b7ce49399` |
| artifact manifest | SHA-256 | `f1b8cc29c57ec75fea67ede13f4cb70d0ec412a1a3610f7ae48975fb28c36ce7` |
| records index (140 records), designated trusted | SHA-256 | `d59eb16abb6c172aa3c36ce29050ef716aa1706f63201f6c07e367e7b7d5a9b7` |
| candidate records index (7 records), preserved | SHA-256 | `abbd1441ba6c2fe67bdf29b146abd81d3dd874834ff9cb673dc50798cb699141` |
| `core.py` | SHA-256 | `7ec78e148ba5376374fc0260609d3f8a7b728ae56a038a233df9cc83a46c6a77` |
| frozen sorter | SHA-256 | `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` |

Before the copy, the release was checked again: the manifest, the executable,
both records indexes, the mathematical core, both production container
documents, and the accepted PROJECT-01 through PROJECT-07 executables,
manifests, and records indexes. There were no discrepancies. The indexed files
`records/logs/limitations.txt` and `source_commit.txt` still say the index is
proposed and that no backup has been made. Those sentences describe the
evidence as assembled. They were not edited, because editing them would change
the index ChatGPT accepted.

**Promotion.** `dist/project08/` did not exist. The staged release was copied
to `dist/project08/v1.0.0/` and nothing already there was overwritten. The
copy is 23 files: the manifest plus the 22 artifact files, 21,990,870 bytes.
INFRA-02 `verify_artifact` reported 22 artifact files and 0 findings. No
copied file is a link or a hard link. The executable hash was the same in the
staged folder and in `dist/` after the copy. The executable was not rebuilt,
and the staged folder was not deleted.

**Verified environment.** Windows 11, version 10.0.26300, 64-bit AMD64. The
executable was not run on a second computer, on Windows 10, or on a 32-bit or
ARM installation. Portability beyond this computer has not been established.

**Backups.** Made with the accepted PROJECT-08 wrapper around PROJECT-01's
frozen backup tool, into the two locations the Author authorized on
2026-11-28. The external drive was used only after its existing backups
verified with 0 findings: PROJECT-01 (62 artifact files), PROJECT-02 (22
artifact files), the PROJECT-02 supplemental investigation (3 files),
PROJECT-03 (22 artifact files), PROJECT-04 (22 artifact files), PROJECT-05
(22 artifact files), PROJECT-06 (22 artifact files), and PROJECT-07 (22
artifact files), on both the local and external copies. Nothing of those
projects was deleted or overwritten. `project08/v1.0.0` was absent from both
locations. Each PROJECT-08 backup then verified at creation and again
separately: 22 artifact files, 0 findings, manifest `f1b8cc29…6ce7`, records
index `d59eb16a…a9b7`. After both backups, and again after the restoration
test, the PROJECT-01 through PROJECT-07 and supplemental copies still verified
with 0 findings. Reports: `evidence/v1.0.0/final/backups/`. Private paths are
not recorded here.

**Restoration from the external backup** (`final/restore_test.py`, label
`p08-external1`):

| Step | Result |
|---|---|
| external backup before the restore | pass, 22 artifact files, 0 findings |
| restored copy | pass, 22 artifact files, 0 findings |
| `dist/` renamed away, so the tests could not use the original executable | pass |
| 14 native acceptance tests on the restored executable, including the three source-identity corrections | pass, 14/14 in 7.733s |
| restored copy after the tests | pass, 0 findings |
| `dist/` returned and verified; executable hash unchanged | pass |
| external backup after the test | pass, 0 findings |
| original trusted records index | unchanged |
| original seven-record candidate index | unchanged |

The original artifact was not deleted. PROJECT-08 has no supplemental
investigation, so this restore follows PROJECT-01's procedure. The local
backup, the external backup, and the restored copy were verified again after
the test: each has 22 artifact files and 0 findings.

**Regression.** The twelve suites are run for this review archive.
`TEST_RESULTS.csv` is that run. The protected fingerprints were identical
before it: the PROJECT-08 executable, manifest, trusted index, and candidate
index; `core.py`; the accepted PROJECT-01 through PROJECT-07 executables,
manifests, and records indexes; and the PROJECT-02 supplemental index.

**Known limits.** Native Windows execution and the physical backup checks were
performed on this computer. ChatGPT has not repeated them. Portability beyond
this Windows 11 AMD64 computer is unverified. The executable and the backup
mechanisms are not security sandboxes. The local commits are not pushed.

**Still required.** ChatGPT's review of this backup, restoration, and
documentation evidence. No commit of these documentation updates, no push, and
no rebuild, until that review and the Author's authorization. PROJECT-09 has
not been started.

## 8. Final technical acceptance (ChatGPT, 2026-12-03)

**FULL TECHNICAL APPROVAL. PROJECT-08 version 1.0.0 is technically accepted**
for the verified Windows 11 AMD64 environment. Publication of this record and
the release evidence is pending the Author's authorization. This section
supersedes the "still required" note in §7. §1 through §7 are unchanged,
including their statements that publication was not yet accepted and that no
backup had yet been made. Those sentences remain the record of those
checkpoints. PROJECT-09 has not been started.

**Accepted review archive:** `9a46eda46538f87389f161d54b326ef27dc8f20a3d1b158d4e3c32745cdd1fda`
(37,354,492 bytes, 1,494 members, 1,492 indexed files, all sizes and hashes
verified). Preserved unmodified as `build/review_9a46eda4.zip`.

**Accepted identities**

| Identity | Kind | Value |
|---|---|---|
| packaging commit | Git commit | `76d587a01340ebbf205c79be576cc0bb1e4f78af` |
| committed-source snapshot (114 files) | SHA-256 | `56dcbe4d39d17ce2763542b3b7959cc277ff06700fa73000befc7e2d71c3dfe3` |
| executable | SHA-256 | `9c899560734a267ae5611c41613067a284d33413e5dfc8e8552ec74b7ce49399` |
| artifact manifest | SHA-256 | `f1b8cc29c57ec75fea67ede13f4cb70d0ec412a1a3610f7ae48975fb28c36ce7` |
| trusted release records index (140 records) | SHA-256 | `d59eb16abb6c172aa3c36ce29050ef716aa1706f63201f6c07e367e7b7d5a9b7` |
| preserved candidate records index (7 records) | SHA-256 | `abbd1441ba6c2fe67bdf29b146abd81d3dd874834ff9cb673dc50798cb699141` |
| `core.py` | SHA-256 | `7ec78e148ba5376374fc0260609d3f8a7b728ae56a038a233df9cc83a46c6a77` |
| production rules | SHA-256 | `4741fd612cbb4aa679771e95ed727d5e15f92f6e48a717954b4e9deeedf900ea` |
| production reference | SHA-256 | `acede71cfe64e903e823a9d01aa3b797c63f1808f6aff4e0681b08c6de7832b8` |
| frozen sorter | SHA-256 | `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` |

The trusted records and the preserved candidate records were not altered for
this acceptance. `records/logs/limitations.txt` and `source_commit.txt` still
describe the evidence as assembled, including the sentences that say the index
is proposed and that no backup was made. Those files were not rewritten. The
executable was not rebuilt.

**Independent Linux regression** of archive `9a46eda4…1fda`: twelve suites,
990 executions, 63 reported skip records including class-level skips, zero
failures and errors. All twelve processes exited successfully. All 1,494
extracted files remained byte-identical. That run did not execute the Windows
executable or the physical backups.

**Scope of the acceptance.** ChatGPT verified the submitted source, the
mathematical regression, the archive integrity, all seven candidate records,
all 140 trusted records, and the nine restoration checks, including the
fourteen native tests and the three source-identity corrections. Native
Windows execution and the physical backup checks were performed on this
computer and are recorded in §7. Second-computer portability has not been
established. The executable was not run on Windows 10, 32-bit Windows, or ARM
Windows.

**Backups confirmed again** on 2026-12-03 at 02:54 local, after this
acceptance, with 0 findings: PROJECT-01 local and external (62 files each,
manifest `e0436267…5427`, records index `e5b42e21…113a`); PROJECT-02 local and
external (22 files each, manifest `52ee92ba…b9e4`, records index
`e1da95da…5992`); both supplemental copies (3 files, index `a54e9f42…0d92`);
PROJECT-03 local and external (22 files each, manifest `12eaf1e4…a370`,
records index `97f8f76d…f8ff`); PROJECT-04 local and external (22 files each,
manifest `8ba70042…5891`, records index `045c2e09…f16d`); PROJECT-05 local and
external (22 files each, manifest `eb71a1d9…8826`, records index
`73f5d141…c5f0`); PROJECT-06 local and external (22 files each, manifest
`06f105df…c189`, records index `c0ddfc37…ef5a`); PROJECT-07 local and external
(22 files each, manifest `13017c1c…2028`, records index `f8444516…d122`);
PROJECT-08 local and external (22 files each, manifest `f1b8cc29…6ce7`,
records index `d59eb16a…a9b7`). No backup was replaced.

**Known limits, retained.** Native Windows execution was not repeated by
ChatGPT. Portability beyond this computer is unverified. The seven pinned
wheel hashes are not a byte audit of every installed file. The executable and
the backup mechanisms are not security sandboxes. The indexed limitations file
remains the historical statement from the evidence assembly.

**Line endings.** The existing `.gitattributes` rules already mark both
PROJECT-08 records collections, both records indexes, and
`candidate/CANDIDATE.txt` as `-text`. No attribute rule was added or changed
for this checkpoint. The check passed after staging: 160 files are staged and
every staged blob matches its working-tree bytes. The 150 exact-byte paths
have `text` unset. The candidate index is still `abbd1441…9141` and the
trusted index is still `d59eb16a…a9b7`.

**Staged, not committed.** The publication set is the README status lines,
this completion record, the interface status, and `evidence/v1.0.0/` except
`proposed/make_release_records.py`, which is already in the packaging commit.
The attribute rules are already in the packaging commit and are not part of
this change. Review-only files, including the handoff, the scope manifest, and
this review archive, are not in that set. Root `main.py` and `%SystemDrive%/`
stay untracked. Nothing is committed, pushed, or published until ChatGPT
reviews this checkpoint and the Author authorizes it. PROJECT-09 has not been
started. The executable was not rebuilt.

## 9. Publication (Author authorized, 2026-12-03)

This section records the publication that §8 said was still pending. §8 is
unchanged. The historical sentences in §1 through §8, including the statements
that publication was pending and that the local commits were not pushed,
remain the record of those checkpoints.

| Fact | Value |
|---|---|
| publication commit | `d48ddb3e790cca64badd071fc7af748dc8aae522` |
| parent | `76d587a01340ebbf205c79be576cc0bb1e4f78af` |
| files in that commit | 160, the reviewed set |
| local `main` and `origin/main` | both that commit |

The push also published three earlier local commits that were not yet on
GitHub: `342567c8e8cc3735a269365879966ab62e46b723` (stage 1),
`d1aca7a0e8ff25475c5bf2dccd46e9190367399b` (stage 2), and
`76d587a01340ebbf205c79be576cc0bb1e4f78af` (stage 3 packaging). The published
range is `aac93453424aef64c8cd1dad696f66c8f17c8704..d48ddb3e790cca64badd071fc7af748dc8aae522`.

ChatGPT's publication review archive was
`95cc780333f6dfae4080801909be2e2335a97e5428c4b2fc14c07e72f9a6c8f9`
(37,367,917 bytes, 1,495 members, 1,493 indexed files). ChatGPT accepted the
publication report. The committed blobs matched the approved 160-file manifest
before the commit. `make_release_records.py` was already in the packaging
commit and was correctly outside that 160-file set.

**Independent Linux regression** of that archive: twelve suites, 990
executions, 63 reported skip records including class-level skips, zero
failures and errors. All twelve processes exited successfully. All 1,495
extracted files remained byte-identical.

ChatGPT then confirmed that the uploaded archive exactly matches that
approved publication archive. The protected identities in §8 were unchanged.
The executable was not rebuilt. Portability beyond this Windows 11 AMD64
computer remains unverified. PROJECT-09 has not been started.

After the push, `git status` listed only the untracked root `main.py` and
`%SystemDrive%/`. No tracked file was modified. The records collections and
both indexes were not touched.

This documentation correction is not part of commit `d48ddb3`. It is not
committed until ChatGPT reviews it and the Author authorizes the commit.
