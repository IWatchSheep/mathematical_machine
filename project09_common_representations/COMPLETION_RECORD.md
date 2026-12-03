# PROJECT-09 completion record

**Status (2026-12-03): PUBLISHED. PROJECT-09 version 1.0.0 is accepted and
published for the verified Windows 11 AMD64 environment (§8, §9), commit
`8971a7d33c1a05a1b6215637c89717300e45e4e7`. The accepted executable must not
be rebuilt. PROJECT-10 has not been started.**

**Current status:** published in commit
`8971a7d33c1a05a1b6215637c89717300e45e4e7`. Local `main` and `origin/main` are
both that commit. The executable was not rebuilt. `core.py` is unchanged:
SHA-256 `15475a8c08dc0762bb2720a03c82ddd6ad94a8755b6d0000ba6fdc5f4e78072d`.
PROJECT-10 has not been started.

## 1. Scope of this stage

`project` keeps four readings distinct.

- `row1-columns` is the supplied episode skeleton, unit `cols1`.
- `arithmetic` is that same chain read as `n = n2 + n3 + n1`, unit `unit(n)`.
  A different sum or a different composition is refused.
- `story-steps` is exactly two positive integers, the step counts of phase A
  and phase B, unit `step`. A one-part or three-part composition is refused.
  A difference from the column chain is reported. The column chain is not
  rewritten, and the step total is not forced to equal the column total.
- `boundary-union`, when the union row is present, is the supplied union
  chain, unit `cols1`, reading `boundary-union`. It is not Row 1. When the
  row is absent, the reading is absent.

`correspond` stores five pairs of counts. The right-hand cut-set count is
this component's enumeration of the cut sets of `[n]`. Every other count is
taken from the supplied upstream rows. `holds` is their equality. A
disagreement is stored as supplied.

`losses` uses the specified classification. `forgotten` means the full values
differ and the row1-columns projections are equal. The properties `n`, block
order, block lengths, equality, and cuts are functions of that chain, so the
classification never marks them `forgotten`.

The general arguments are in `PROOFS.md`. `tests/test_core.py` checks the
master fixture, the integer twin, E1 against E3, genuine upstream counts, and
supplied disagreements.

## 2. What this stage does not do

The command does not recompute an episode, a census, a factorisation, or a
fit. It does not replace a supplied count. It checks the source document,
table, and exact key carried on each SourceRef, and it does not open the
upstream file. A one-phase request is refused. The two phase counts are not
forced to equal Row 1. PROJECT-01 through PROJECT-08 and the frozen sorter
are not modified.

## 3. Checks named by the specification

| Check | Where it is answered |
|---|---|
| P09.V1 | the arithmetic reading is accepted only when it is the episode chain |
| P09.V2 | story-steps uses unit `step`, and a difference is reported |
| P09.V3 | genuine upstream counts for `n = 6` give five correspondences that hold; a changed count does not |
| P09.V4 | M and its integer twin share the skeleton and differ in carried properties; E1 and E3 differ in valence |
| P09.V5 | `PROOFS.md` §6, and the loss rows of both an equal pair and an unequal pair |
| P09.E1 | an unknown reading, a different arithmetic chain, a story-step request that does not contain phase A and phase B, a missing correspondence row, an inexact SourceRef, and the named sorter rejections |

## 4. Command

`python -m project09_common_representations.cli <project|correspond|losses> --input <file> --output <file>`

The container is `project09.io` 0.2.0. Story-steps counts the phase A rows
and the phase B rows. Correspond stores the supplied counts, including a
disagreement. Losses uses the accepted classification. The loss journey is
the episode's journey, on that episode's source document. `w1` and offsets
cite one lattice. A witness carries both skeleton chains. Identical source
relationships are kept once. A conflicting origin or source run is refused.
A refusal writes the error document and a problems CSV.

## 5. Review

Stage 1 is commit `513ee23674194bc7170dba211edf85e7b458045e`. Stage 2 is commit
`b04269d2a33d60e0c77ba17d748ace902a819505`, accepted as archive
`a653b50d069071b6493bb1105925dd0368fcab9c49e5dc8a18ee2eb1dc8f5af1`.

## 6. Executable

The onedir executable is
`build/stage/p09-rev-932d5fa/release/project09/v1.0.0/`. It was built from
commit `932d5fa1fe1da0e58acd0202024d3455c256b6f8` with the pinned environment,
CPython 3.15.2 and PyInstaller 6.22.3. The manifest is SHA-256
`17d9536435cf36f96b59a2874bfeb0831ccdb48ac5bb1de78e908966565dfbee`. The
executable is SHA-256
`b7af03c5686062a3bdc3529118305790175316fd67fce9366a624132d6fed731`. The source
fingerprint is
`bccd6bba629801b28228c613dc139016b32a6fcf079a11acc16fb6e90c17ae76`, 125 files.
The candidate index is SHA-256
`1e3f8c9f412e214a5a0a45cdb4296a928c6f823a795c373ab2c5336d124e293b`. The
proposed index is SHA-256
`d87f2836d4a988bdb26a452a99d57aff60476b03120969e4e52eb5223242e503`. Neither
index is trusted. Designating the records, a permanent backup, a push, and
PROJECT-10 wait for a separate authorization.

## 7. Trusted records, promotion, backups and restoration

ChatGPT granted full approval of the executable packaging and the expanded
release evidence. The Author then authorized designation of the expanded
index, promotion of the existing executable, and the two permanent backups.
These documentation changes are in the working tree and are not committed.
PROJECT-10 has not been started. The sentences in §6 describe the evidence
before this authorization. §6 is unchanged.

**Accepted evidence archive:** `a5a88bfe10f9aa077ab0928e5ffcd14c6d2be065c3938f235fb703bb4fa99cce`
(47,541,001 bytes, 1,678 indexed files). Preserved unmodified as
`build/review_a5a88bfe.zip` before this backup-review archive replaced
`CHATGPT_REVIEW.zip`.

**ChatGPT's independent Linux regression** of that archive: thirteen suites,
1,059 executions, 69 reported skip records including class-level skips, zero
failures and errors. All thirteen processes exited successfully. All 1,680
extracted files stayed byte-identical. That run did not execute the Windows
backup or restoration below.

**Designation.** The expanded records index bytes were unchanged, so the
fingerprint ChatGPT approved is now designated trusted configuration. The 152
indexed records were not modified. The original seven-record candidate index
is preserved separately and was not replaced.

| Identity | Kind | Value |
|---|---|---|
| packaging commit | Git commit | `932d5fa1fe1da0e58acd0202024d3455c256b6f8` |
| committed-source snapshot (125 files) | SHA-256 | `bccd6bba629801b28228c613dc139016b32a6fcf079a11acc16fb6e90c17ae76` |
| executable | SHA-256 | `b7af03c5686062a3bdc3529118305790175316fd67fce9366a624132d6fed731` |
| artifact manifest | SHA-256 | `17d9536435cf36f96b59a2874bfeb0831ccdb48ac5bb1de78e908966565dfbee` |
| records index (152 records), designated trusted | SHA-256 | `d87f2836d4a988bdb26a452a99d57aff60476b03120969e4e52eb5223242e503` |
| candidate records index (7 records), preserved | SHA-256 | `1e3f8c9f412e214a5a0a45cdb4296a928c6f823a795c373ab2c5336d124e293b` |
| `core.py` | SHA-256 | `15475a8c08dc0762bb2720a03c82ddd6ad94a8755b6d0000ba6fdc5f4e78072d` |
| frozen sorter | SHA-256 | `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` |

Before the copy, the release was checked again: the manifest, the executable,
both records indexes, and the accepted PROJECT-01 through PROJECT-08
executables. There were no discrepancies. The indexed files
`records/logs/limitations.txt` and `source_commit.txt` still say the index is
proposed and that no backup has been made. Those sentences describe the
evidence as assembled. They were not edited, because editing them would change
the index ChatGPT accepted.

**Promotion.** `dist/project09/` did not exist. The staged release was copied
to `dist/project09/v1.0.0/` and nothing already there was overwritten. The
copy is 23 files: the manifest plus the 22 artifact files, 22,029,928 bytes.
INFRA-02 `verify_artifact` reported 22 artifact files and 0 findings. No
copied file is a link or a hard link. The executable hash was the same in the
staged folder and in `dist/` after the copy. The executable was not rebuilt,
and the staged folder was not deleted.

**Verified environment.** Windows 11, version 10.0.26300, 64-bit AMD64. The
executable was not run on a second computer, on Windows 10, or on a 32-bit or
ARM installation. Portability beyond this computer has not been established.

**Backups.** Made with the accepted PROJECT-09 wrapper around PROJECT-01's
frozen backup tool, into the two locations the Author authorized on
2026-11-28. The external drive was used only after its existing backups
verified with 0 findings: PROJECT-01 (62 artifact files), PROJECT-02 (22
artifact files), the PROJECT-02 supplemental investigation (3 files),
PROJECT-03 through PROJECT-08 (22 artifact files each), on both the local and
external copies. Nothing of those projects was deleted or overwritten.
`project09/v1.0.0` was absent from both locations. Each PROJECT-09 backup then
verified at creation and again separately: 22 artifact files, 0 findings,
manifest `17d95364…fbee`, records index `d87f2836…e503`. After both backups,
and again after the restoration test, the PROJECT-01 through PROJECT-08 and
supplemental copies still verified with 0 findings. Reports:
`evidence/v1.0.0/final/backups/`. Private paths are not recorded here.

**Restoration from the external backup** (`final/restore_test.py`, label
`p09-external1`):

| Step | Result |
|---|---|
| external backup before the restore | pass, 22 artifact files, 0 findings |
| restored copy | pass, 22 artifact files, 0 findings |
| `dist/` renamed away, so the tests could not use the original executable | pass |
| 10 native acceptance tests on the restored executable, including the unrelated journey, both lattice refusals, and both skeleton chains | pass, 10/10 in 6.652s |
| restored copy after the tests | pass, 0 findings |
| `dist/` returned and verified; executable hash unchanged | pass |
| external backup after the test | pass, 0 findings |
| original trusted records index | unchanged |
| original seven-record candidate index | unchanged |

The original artifact was not deleted. PROJECT-09 has no supplemental
investigation, so this restore follows PROJECT-01's procedure. The local
backup, the external backup, and the restored copy were verified again after
the test: each has 22 artifact files and 0 findings.

**Regression.** The thirteen suites are run for this review archive.
`TEST_RESULTS.csv` is that run. The protected fingerprints were identical
before it: the PROJECT-09 executable, manifest, trusted index, and candidate
index; `core.py`; the accepted PROJECT-01 through PROJECT-08 executables,
manifests, and records indexes; and the PROJECT-02 supplemental index.

**Known limits.** Native Windows execution and the physical backup checks were
performed on this computer. ChatGPT has not repeated them. Portability beyond
this Windows 11 AMD64 computer is unverified. The executable and the backup
mechanisms are not security sandboxes. The local commits are not pushed.

**Still required.** ChatGPT's review of this backup, restoration, and
documentation evidence. No commit of these documentation updates, no push, and
no rebuild, until that review and the Author's authorization. PROJECT-10 has
not been started.

## 8. Final technical acceptance (ChatGPT, 2026-12-03)

**FULL TECHNICAL APPROVAL. PROJECT-09 version 1.0.0 is technically accepted**
for the verified Windows 11 AMD64 environment. Publication of this record and
the release evidence is pending the Author's authorization. This section
supersedes the "still required" note in §7. §1 through §7 are unchanged,
including their statements that publication was not yet accepted and that no
backup had yet been made. Those sentences remain the record of those
checkpoints. PROJECT-10 has not been started.

**Accepted review archive:** `7f543f65769d5e735f0ec376fff35aac291fcb4a4ab5abf88549d8161c87322b`
(47,550,746 bytes, 1,689 members, 1,687 indexed files, all sizes and hashes
verified). Preserved unmodified as `build/review_7f543f65.zip`.

**Accepted identities**

| Identity | Kind | Value |
|---|---|---|
| packaging commit | Git commit | `932d5fa1fe1da0e58acd0202024d3455c256b6f8` |
| committed-source snapshot (125 files) | SHA-256 | `bccd6bba629801b28228c613dc139016b32a6fcf079a11acc16fb6e90c17ae76` |
| executable | SHA-256 | `b7af03c5686062a3bdc3529118305790175316fd67fce9366a624132d6fed731` |
| artifact manifest | SHA-256 | `17d9536435cf36f96b59a2874bfeb0831ccdb48ac5bb1de78e908966565dfbee` |
| trusted release records index (152 records) | SHA-256 | `d87f2836d4a988bdb26a452a99d57aff60476b03120969e4e52eb5223242e503` |
| preserved candidate records index (7 records) | SHA-256 | `1e3f8c9f412e214a5a0a45cdb4296a928c6f823a795c373ab2c5336d124e293b` |
| `core.py` | SHA-256 | `15475a8c08dc0762bb2720a03c82ddd6ad94a8755b6d0000ba6fdc5f4e78072d` |
| production rules | SHA-256 | `81e42d24fd193e732d090254a3cd5033e3b9ddfb8a173da9bf0413ba42467837` |
| production reference | SHA-256 | `2a8b8dec2a897fc1edc4d1a8334efbb6d674d08ebe7ccfa34d6143cad1c64bdb` |
| frozen sorter | SHA-256 | `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` |

The trusted records and the preserved candidate records were not altered for
this acceptance. `records/logs/limitations.txt` and `source_commit.txt` still
describe the evidence as assembled, including the sentences that say the index
is proposed and that no backup was made. Those files were not rewritten. The
executable was not rebuilt.

**Independent Linux regression** of archive `7f543f65…322b`: thirteen suites,
1,059 executions, 69 reported skip records including class-level skips, zero
failures and errors. All thirteen processes exited successfully. All 1,689
extracted files remained byte-identical. That run did not execute the Windows
executable or the physical backups.

**Scope of the acceptance.** ChatGPT verified the submitted source, the
mathematical regression, the archive integrity, all seven candidate records,
all 152 trusted records, and the nine restoration checks, including the ten
native tests and the four identity corrections. Native Windows execution and
the physical backup checks were performed on this computer and are recorded
in §7. Second-computer portability has not been established. The executable
was not run on Windows 10, 32-bit Windows, or ARM Windows.

**Backups confirmed again** on 2026-12-03 at 05:07 local, after this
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
records index `d59eb16a…a9b7`); PROJECT-09 local and external (22 files each,
manifest `17d95364…fbee`, records index `d87f2836…e503`). No backup was
replaced.

**Known limits, retained.** Native Windows execution was not repeated by
ChatGPT. Portability beyond this computer is unverified. The seven pinned
wheel hashes are not a byte audit of every installed file. The executable and
the backup mechanisms are not security sandboxes. The indexed limitations file
remains the historical statement from the evidence assembly.

**Line endings.** The existing `.gitattributes` rules already mark both
PROJECT-09 records collections, both records indexes, and
`candidate/CANDIDATE.txt` as `-text`. No attribute rule was added or changed
for this checkpoint. The check passed after staging: 174 files are
staged and every staged blob matches its working-tree bytes. The 162
exact-byte paths have `text` unset. The candidate index is still
`1e3f8c9f…293b` and the trusted index is still `d87f2836…e503`.

**Staged, not committed.** The publication set is the README status lines,
this completion record, the interface status, and `evidence/v1.0.0/` except
`proposed/make_release_records.py`, which is already in the packaging commit.
The attribute rules are already in the packaging commit and are not part of
this change. Review-only files, including the handoff, the scope manifest, and
this review archive, are not in that set. Root `main.py` and `%SystemDrive%/`
stay untracked. Nothing is committed, pushed, or published until ChatGPT
reviews this checkpoint and the Author authorizes it. PROJECT-10 has not been
started. The executable was not rebuilt.

## 9. Publication (Author authorized, 2026-12-03)

This section records the publication that §8 said was still pending. §8 is
unchanged. The historical sentences in §1 through §8, including the statements
that publication was pending and that the local commits were not pushed,
remain the record of those checkpoints.

| Fact | Value |
|---|---|
| publication commit | `8971a7d33c1a05a1b6215637c89717300e45e4e7` |
| parent | `932d5fa1fe1da0e58acd0202024d3455c256b6f8` |
| files in that commit | 174, the reviewed set |
| local `main` and `origin/main` | both that commit |

The push also published three earlier local commits that were not yet on
GitHub: `513ee23674194bc7170dba211edf85e7b458045e` (stage 1),
`b04269d2a33d60e0c77ba17d748ace902a819505` (stage 2), and
`932d5fa1fe1da0e58acd0202024d3455c256b6f8` (stage 3 packaging). The published
range is `be12bf09032008a6127a2a2e80e3bbc44408318d..8971a7d33c1a05a1b6215637c89717300e45e4e7`.

ChatGPT's publication review archive was
`84a404a39fa93880241b278789c8c5679944ee46716ee0da4a15b5d31ef1efe7`
(47,564,875 bytes, 1,690 members, 1,688 indexed files). ChatGPT approved
publication. The committed blobs matched the approved 174-file manifest
`55e35fd412078771bcd127df94a17373dd9e9a36158142afd98d9a76c538a137` before the
commit. `make_release_records.py` was already in the packaging commit and was
correctly outside that 174-file set.

**Independent Linux regression** of that archive: thirteen suites, 1,059
executions, 69 reported skip records including class-level skips, zero
failures and errors. All thirteen processes exited successfully. All 1,690
extracted files remained byte-identical.

ChatGPT then granted full approval of the published repository snapshot at
commit `8971a7d33c1a05a1b6215637c89717300e45e4e7`. All 174 approved publication
file sizes, SHA-256 hashes, and Git blob identifiers were verified again. All
195 PROJECT-09 files are byte-identical to the accepted publication archive.
The repository comparison was 1,471 byte-identical files, 215 line-ending-only
differences, zero unexpected content changes, and zero unexpected published
files. The protected identities in §8 were unchanged. The executable was not
rebuilt. Portability beyond this Windows 11 AMD64 computer remains unverified.
PROJECT-10 has not been started.

After the push, `git status` listed only the untracked root `main.py` and
`%SystemDrive%/`. No tracked file was modified. The records collections and
both indexes were not touched.

This documentation correction is not part of commit `8971a7d`. It is not
committed until ChatGPT reviews it and the Author authorizes the commit.
