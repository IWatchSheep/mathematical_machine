# PROJECT-07 completion record

**Status (2026-12-03): PUBLISHED. PROJECT-07 version 1.0.0 is accepted and
published for the verified Windows 11 AMD64 environment (§8, §9), commit
`5fc4ce7e67d99dd4fa45fe330d5939ef1a9cd02a`. The accepted executable must not
be rebuilt. PROJECT-08 has not been started.**

**Current status:** published in commit
`5fc4ce7e67d99dd4fa45fe330d5939ef1a9cd02a`. Local `main` and `origin/main` are
both that commit. The executable was not rebuilt. `core.py` is unchanged:
SHA-256 `71ba9968f25cd06393fd7ecc6d21d758e7eb822bc87bdacaec2d99a9c46cf392`.
PROJECT-08 has not been started.

## 1. Scope of this stage

Stage 1 implements `journey` for one supplied path.

- The path is accepted only when every consecutive pair is a supplied edge.
- The journey status is the first arrival in the supplied goal set.
- A prefix is reported only for `not-first-arrival`, and the supplied path is
  returned unchanged.
- Each step's phase is the phase field of the GroupSpan named by its StepGroup.
  A missing or duplicate lookup is refused.
- Phase A precedes phase B, and successive absolute ranges meet, or the request
  is refused.
- An episode is built only for a main journey with a valid terminal aligned to
  the end of phase B. Its skeleton is the PROJECT-01 chain `(n2, n3, n1)`. Its
  knots are the PROJECT-05 knots of the supplied composition.

The arguments are in `PROOFS.md`. The contract is in `INTERFACE.md`.
The Stage 1 tests are 24 checks in `tests/test_core.py`: the master example,
an independent reading of V1 through V6, N-6, N-7, N-11, missing and duplicate
phase lookups, and the boundary cases named in the interface.

## 2. Reuse

The master request reads group spans and the terminal from PROJECT-04's `row1`
on the accepted master fitting. The skeleton is
`SegmentedChain.from_composition`. The knots are `trajectory(...).knots`. No
chain arithmetic and no knot column is reimplemented here.

## 3. What this stage does not change

PROJECT-01 through PROJECT-06, their executables, trusted records, and
permanent backups are unchanged. The published README is unchanged.
`.gitattributes` gained the two line-ending rules for this package's Python
files. No container, command, or executable is part of this stage.

## 4. Review

This section records the Stage 1 checkpoint. ChatGPT accepted archive
`280da039960c26c716c3e7f98fbec1124bb95d3a5a77763ad01671ad0a38e0f2`. The Author
then authorized the local Stage 1 commit and Stage 2 through this review.

## 5. Stage 2 command

`python -m project07_main_terminal_journeys.cli journey --input <file> --output <file>`

Container `project07.io` 0.2.0. The rules are SHA-256
`5fff3f6cf896bffe75235f3b9baa35d96b19fe7e990966415aeebae68747df7b`. The reference
is SHA-256 `c778b5cf345e6307e920dbebdf2229347355d19e53ad4b034f31fac13758a207`.
`core.py` is unchanged: SHA-256
`71ba9968f25cd06393fd7ecc6d21d758e7eb822bc87bdacaec2d99a9c46cf392`.

The command checks a supplied curve's knots against that composition before it
calls the core. A disagreement is an input error. The knots are not replaced.
The supplied path indices must be `0, 1, ..., n - 1` before the states are
read. A gap or a nonzero start is an input error named P07.E1. A valid path
may arrive unsorted.

PROJECT-04 and PROJECT-05 source identities are copied onto the derived rows
with PROJECT-04's consolidation. A StepGroup or GroupSpan that determines a
phase is also copied onto the produced episode and its skeleton chain. When no
episode is produced, those sources stay on the phase. A missing source adds
none. The same relationship is kept once. Conflicting origin or source run is
refused.

An unknown state, a step group with no span, and a repeated group span are
sorter rejections named P07.E1. The frozen sorter was not modified.

The command tests are in `tests/test_cli.py`. Together with the 24 core checks,
the package has 47 tests.

## 6. Stage 3 — candidate executable and release evidence

ChatGPT accepted the stage 2 archive
`80d95084c938444c1769508f35f567c6738475c26a515d46938c98695a48d2b3`, including
both interface corrections. The Author authorized the local stage 2 commit and
this stage.

Stage 2 commit `0fd9494c189d9c581c1dac4ea9a0037f765667b4` has parent
`87dc56e0a15cfdcea8c18665208652b360cf2232`. Packaging commit
`4e40aaf4a71bd04617e6c9d91e39236156441d4b` has parent
`0fd9494c189d9c581c1dac4ea9a0037f765667b4`. `origin/main` remains
`acc5478161fa3a494b54a1309809abfa7901840e`. Neither commit is pushed.

The packaging commit loads PROJECT-01's accepted build and backup tools and
gives them PROJECT-07's names. The executable was built once from that
commit's stored blobs, with the pinned environment CPython 3.15.2 and
PyInstaller 6.22.3. It was not rebuilt for the evidence. It has not been
copied to `dist/`.

| item | value |
|---|---|
| executable | `57f22adb19ca75615a1d17f2a1acbb470b322c20ef52da73d01987a6b02df6be` |
| manifest | `13017c1cd993a21dc5b0211f027fa0f66def6c0da78c7924b3cd57a3e9f82028` |
| artifact | 22 files, 21,989,900 bytes, onedir, interface 0.2.0, artifact 1.0.0 |
| source fingerprint | `2997017fd268e5b2bd549b3adcdf09f483e8c339379a76f3b6a5debf58b750cf` (103 files) |
| candidate index | `3193b9a697cf109c1f273d3dff6d592a4982b28ee36be828edb6030bc22fbf36`, seven records |
| proposed index | `f84445162db07536f0612fd9474ae1ec6efc50522f50d5b9af3e30bb6858d122`, 128 records |
| native acceptance | 25 tests, OK, 6.902s |

The candidate index is the seven required records. The proposed index adds the
manifest, the committed-source snapshot, the recoverable git bundle, the
recipe files, the build log, the wheel fingerprints, and the native acceptance
log. Text evidence was searched for the account name and the home directory
before either index was written. The proposed index is not trusted. No
permanent backup has been made. `core.py` remains SHA-256
`71ba9968f25cd06393fd7ecc6d21d758e7eb822bc87bdacaec2d99a9c46cf392`. The rules
and the reference are unchanged. PROJECT-08 has not been started. The hash
sentences in this section are not part of the packaging commit.

## 7. Trusted records, promotion, backups and restoration

ChatGPT granted full approval of the executable packaging and the expanded
release evidence. The Author then authorized designation of the expanded
index, promotion of the existing executable, and the two permanent backups.
These documentation changes are in the working tree and are not committed.
PROJECT-08 has not been started. The sentences in §6 describe the evidence
before this authorization. §6 is unchanged.

**Accepted evidence archive:** `4f2c29c97b2aff95d1e110c937ac451e2f5611252f8dd74073e1451cf93a11a0`
(28,661,504 bytes, 1308 members). Preserved unmodified as
`build/review_4f2c29c9.zip` before this backup-review archive replaced
`CHATGPT_REVIEW.zip`.

**ChatGPT's independent Linux regression** of that archive: eleven suites,
919 executions, 57 reported skip records including class-level skips, zero
failures and errors. All eleven processes exited successfully. All 1308
extracted files stayed byte-identical. That run did not execute the Windows
backup or restoration below.

**Designation.** The expanded records index bytes were unchanged, so the
fingerprint ChatGPT approved is now designated trusted configuration. The 128
indexed records were not modified. The original seven-record candidate index
is preserved separately and was not replaced.

| Identity | Kind | Value |
|---|---|---|
| packaging commit | Git commit | `4e40aaf4a71bd04617e6c9d91e39236156441d4b` |
| committed-source snapshot (103 files) | SHA-256 | `2997017fd268e5b2bd549b3adcdf09f483e8c339379a76f3b6a5debf58b750cf` |
| executable | SHA-256 | `57f22adb19ca75615a1d17f2a1acbb470b322c20ef52da73d01987a6b02df6be` |
| artifact manifest | SHA-256 | `13017c1cd993a21dc5b0211f027fa0f66def6c0da78c7924b3cd57a3e9f82028` |
| records index (128 records), designated trusted | SHA-256 | `f84445162db07536f0612fd9474ae1ec6efc50522f50d5b9af3e30bb6858d122` |
| candidate records index (7 records), preserved | SHA-256 | `3193b9a697cf109c1f273d3dff6d592a4982b28ee36be828edb6030bc22fbf36` |
| `core.py` | SHA-256 | `71ba9968f25cd06393fd7ecc6d21d758e7eb822bc87bdacaec2d99a9c46cf392` |
| frozen sorter | SHA-256 | `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` |

Before the copy, the release was checked again: the manifest, the executable,
both records indexes, the mathematical core, both production container
documents, and the accepted PROJECT-01 through PROJECT-06 executables,
manifests, and records indexes. There were no discrepancies. The indexed files
`records/logs/limitations.txt` and `source_commit.txt` still say the index is
proposed and that no backup has been made. Those sentences describe the
evidence as assembled. They were not edited, because editing them would change
the index ChatGPT accepted.

**Promotion.** `dist/project07/` did not exist. The staged release was copied
to `dist/project07/v1.0.0/` and nothing already there was overwritten. The
copy is 23 files: the manifest plus the 22 artifact files, 21,996,809 bytes.
INFRA-02 `verify_artifact` reported 22 artifact files and 0 findings. No
copied file is a link or a hard link. The executable hash was the same in the
staged folder and in `dist/` after the copy. The executable was not rebuilt,
and the staged folder was not deleted.

**Verified environment.** Windows 11, version 10.0.26300, 64-bit AMD64. The
executable was not run on a second computer, on Windows 10, or on a 32-bit or
ARM installation. Portability beyond this computer has not been established.

**Backups.** Made with the accepted PROJECT-07 wrapper around PROJECT-01's
frozen backup tool, into the two locations the Author authorized on
2026-11-28. The external drive was used only after its existing backups
verified with 0 findings: PROJECT-01 (62 artifact files), PROJECT-02 (22
artifact files), the PROJECT-02 supplemental investigation (3 files),
PROJECT-03 (22 artifact files), PROJECT-04 (22 artifact files), PROJECT-05
(22 artifact files), and PROJECT-06 (22 artifact files), on both the local
and external copies. Nothing of those projects was deleted or overwritten.
`project07/v1.0.0` was absent from both locations. Each PROJECT-07 backup then
verified at creation and again separately: 22 artifact files, 0 findings,
manifest `13017c1c…2028`, records index `f8444516…d122`. After both backups,
and again after the restoration test, the PROJECT-01 through PROJECT-06 and
supplemental copies still verified with 0 findings. Reports:
`evidence/v1.0.0/final/backups/`. Private paths are not recorded here.

**Restoration from the external backup** (`final/restore_test.py`, label
`p07-external1`):

| Step | Result |
|---|---|
| external backup before the restore | pass, 22 artifact files, 0 findings |
| restored copy | pass, 22 artifact files, 0 findings |
| `dist/` renamed away, so the tests could not use the original executable | pass |
| 12 native acceptance tests on the restored executable | pass, 12/12 in 5.344s |
| restored copy after the tests | pass, 0 findings |
| `dist/` returned and verified; executable hash unchanged | pass |
| external backup after the test | pass, 0 findings |
| original trusted records index | unchanged |
| original seven-record candidate index | unchanged |

The original artifact was not deleted. PROJECT-07 has no supplemental
investigation, so this restore follows PROJECT-01's procedure. The local
backup, the external backup, and the restored copy were verified again after
the test: each has 22 artifact files and 0 findings.

**Regression.** The eleven suites are run for this review archive.
`TEST_RESULTS.csv` is that run. The protected fingerprints were identical
before it: the PROJECT-07 executable, manifest, trusted index, and candidate
index; `core.py`; the accepted PROJECT-01 through PROJECT-06 executables,
manifests, and records indexes; and the PROJECT-02 supplemental index.

**Known limits.** Native Windows execution and the physical backup checks were
performed on this computer. ChatGPT has not repeated them. Portability beyond
this Windows 11 AMD64 computer is unverified. The executable and the backup
mechanisms are not security sandboxes. The local commits are not pushed.

**Still required.** ChatGPT's review of this backup, restoration, and
documentation evidence. No commit of these documentation updates, no push, and
no rebuild, until that review and the Author's authorization. PROJECT-08 has
not been started.

## 8. Final technical acceptance (ChatGPT, 2026-12-03)

**FULL TECHNICAL APPROVAL. PROJECT-07 version 1.0.0 is technically accepted**
for the verified Windows 11 AMD64 environment. Publication of this record and
the release evidence is pending the Author's authorization. This section
supersedes the "still required" note in §7. §1 through §7 are unchanged,
including their statements that publication was not yet accepted and that no
backup had yet been made. Those sentences remain the record of those
checkpoints. PROJECT-08 has not been started.

**Accepted review archive:** `376e153d8914ef1fe886a1f91f3e2aefc69bc2a82e2a9f722e56d2b7b5681ad9`
(28,672,039 bytes, 1315 members, 1313 indexed files, all sizes and hashes
verified). Preserved unmodified as `build/review_376e153d.zip`.

**Accepted identities**

| Identity | Kind | Value |
|---|---|---|
| packaging commit | Git commit | `4e40aaf4a71bd04617e6c9d91e39236156441d4b` |
| committed-source snapshot (103 files) | SHA-256 | `2997017fd268e5b2bd549b3adcdf09f483e8c339379a76f3b6a5debf58b750cf` |
| executable | SHA-256 | `57f22adb19ca75615a1d17f2a1acbb470b322c20ef52da73d01987a6b02df6be` |
| artifact manifest | SHA-256 | `13017c1cd993a21dc5b0211f027fa0f66def6c0da78c7924b3cd57a3e9f82028` |
| trusted release records index (128 records) | SHA-256 | `f84445162db07536f0612fd9474ae1ec6efc50522f50d5b9af3e30bb6858d122` |
| preserved candidate records index (7 records) | SHA-256 | `3193b9a697cf109c1f273d3dff6d592a4982b28ee36be828edb6030bc22fbf36` |
| `core.py` | SHA-256 | `71ba9968f25cd06393fd7ecc6d21d758e7eb822bc87bdacaec2d99a9c46cf392` |
| production rules | SHA-256 | `5fff3f6cf896bffe75235f3b9baa35d96b19fe7e990966415aeebae68747df7b` |
| production reference | SHA-256 | `c778b5cf345e6307e920dbebdf2229347355d19e53ad4b034f31fac13758a207` |
| frozen sorter | SHA-256 | `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` |

The trusted records and the preserved candidate records were not altered for
this acceptance. `records/logs/limitations.txt` and `source_commit.txt` still
describe the evidence as assembled, including the sentences that say the index
is proposed and that no backup was made. Those files were not rewritten. The
executable was not rebuilt.

**Independent Linux regression** of archive `376e153d…1ad9`: eleven suites,
919 executions, 57 reported skip records including class-level skips, zero
failures and errors. All eleven processes exited successfully. All 1315
extracted files remained byte-identical. That run did not execute the Windows
executable or the physical backups.

**Scope of the acceptance.** ChatGPT verified the submitted source, the
mathematical regression, the archive integrity, all seven candidate records,
all 128 trusted records, and the nine restoration checks, including the twelve
native tests. Native Windows execution and the physical backup checks were
performed on this computer and are recorded in §7. Second-computer portability
has not been established. The executable was not run on Windows 10, 32-bit
Windows, or ARM Windows.

**Backups confirmed again** on 2026-12-03 at 00:55 local, after this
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
(22 files each, manifest `13017c1c…2028`, records index `f8444516…d122`). No
backup was replaced.

**Known limits, retained.** Native Windows execution was not repeated by
ChatGPT. Portability beyond this computer is unverified. The seven pinned
wheel hashes are not a byte audit of every installed file. The executable and
the backup mechanisms are not security sandboxes. The indexed limitations file
remains the historical statement from the evidence assembly.

**Line endings.** The existing `.gitattributes` rules already mark both
PROJECT-07 records collections, both records indexes, and
`candidate/CANDIDATE.txt` as `-text`. No attribute rule was added or changed
for this checkpoint. The check passed after staging: 148 files are staged and
every staged blob matches its working-tree bytes. The candidate index is still
`3193b9a6…bf36` and the trusted index is still `f8444516…d122`.

**Staged, not committed.** The publication set is the README status lines,
this completion record, the interface status, and `evidence/v1.0.0/` except
`proposed/make_release_records.py`, which is already in the packaging commit.
The attribute rules are already in the packaging commit and are not part of
this change. Review-only files, including the handoff, the scope manifest, and
this review archive, are not in that set. Root `main.py` and `%SystemDrive%/`
stay untracked. Nothing is committed, pushed, or published until ChatGPT
reviews this checkpoint and the Author authorizes it. PROJECT-08 has not been
started. The executable was not rebuilt.

## 9. Publication (Author authorized, 2026-12-03)

This section records the publication that §8 said was still pending. §8 is
unchanged. The historical sentences in §1 through §8, including the statements
that publication was pending and that the local commits were not pushed,
remain the record of those checkpoints.

| Fact | Value |
|---|---|
| publication commit | `5fc4ce7e67d99dd4fa45fe330d5939ef1a9cd02a` |
| parent | `4e40aaf4a71bd04617e6c9d91e39236156441d4b` |
| files in that commit | 148, the reviewed set |
| local `main` and `origin/main` | both that commit |

The push also published three earlier local commits that were not yet on
GitHub: `87dc56e0a15cfdcea8c18665208652b360cf2232` (stage 1),
`0fd9494c189d9c581c1dac4ea9a0037f765667b4` (stage 2), and
`4e40aaf4a71bd04617e6c9d91e39236156441d4b` (stage 3 packaging). The published
range is `acc5478161fa3a494b54a1309809abfa7901840e..5fc4ce7e67d99dd4fa45fe330d5939ef1a9cd02a`.

ChatGPT's publication review archive was
`a20d35b2597f222277bbc8466685e3ff08e7a10b400082aea3a7e4580c2a3a77`
(28,674,277 bytes, 1314 members, 1312 indexed files). ChatGPT accepted the
publication report. The committed blobs matched the approved 148-file manifest
before the commit. `make_release_records.py` was already in the packaging
commit and was correctly outside that 148-file set.

**Independent Linux regression** of that archive: eleven suites, 919
executions, 57 reported skip records including class-level skips, zero
failures and errors. All eleven processes exited successfully. All 1314
extracted files remained byte-identical.

ChatGPT then approved the published repository snapshot at commit
`5fc4ce7e67d99dd4fa45fe330d5939ef1a9cd02a`. All 148 publication-file sizes,
SHA-256 hashes, and Git blob identifiers matched. All 170 PROJECT-07 files
were byte-identical to the accepted publication archive. The repository
comparison was 1,095 byte-identical files, 215 line-ending-only differences,
zero unexpected content changes, and zero unexpected published files.

The protected identities in §8 were unchanged. The executable was not rebuilt.
Portability beyond this Windows 11 AMD64 computer remains unverified.
PROJECT-08 has not been started.

After the push, `git status` listed only the untracked root `main.py` and
`%SystemDrive%/`. No tracked file was modified. The records collections and
both indexes were not touched.

This documentation correction is not part of commit `5fc4ce7`. It is not
committed until ChatGPT reviews it and the Author authorizes the commit.
