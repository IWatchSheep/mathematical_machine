# INFRA-03 `machine_sorter` — Completion record for stages S-1 and S-2

**Review status:** **FULL APPROVAL (2026-11-28): S-1 … S-7, CR-07, V-3 and the container architecture accepted; the sorter is frozen (§17).** S-1 … S-5 published (`de24c4c`, `85fb3a1`); the rest awaits publication.
**Authorized commit ID:** S-1 + S-2: `de24c4cee19c5bf71be7d27b09c139a9c68ee0e8`; S-3 … S-5: `85fb3a18f6d0c0ee9405dad70b9354e00e9aa7f6`; S-6: none (not committed).

## 1. Scope and source

- **Authority:** README section G, approved architecture revision 9:
  - §G.4.4.2 bootstrap schema and rule tables;
  - §G.4.4.4 routing rules;
  - §G.4.4.7 checks S.K1–S.K11;
  - §G.4.4.11 stages;
  - §G.4.4.12 sections and writers;
  - §G.5.1 PROJECT-01.
- **S-1:** the bootstrap schema `machine-sorter.rules` 1.0.0 and S.OP.READ.
- **S-2:** the rule checker S.OP.CHECK, checks S.K1–S.K11. The stage table names S.K1–S.K10; S.K11 was added by revision 8, so it is included.
- **Not in scope:** the generator, SORT, TAG, ROUTE, ASSEMBLE, STORE, LOAD, the meta rule set, a CLI and approval configuration. No PyInstaller, no PROJECT-02.
- INFRA-01, INFRA-02 and PROJECT-01 are unchanged.

## 2. Findings and interpretations, for review

These came up while building the rules into code. They are localized; none adds a mechanism.

| ID | Finding | What I did | Needs agreement |
|---|---|---|---|
| **F-1** | BundleRule cannot describe a **LIST or ENUM scalar** field: `FitRowsRequest.modes` = [G, S] needs an item type and values, and §G.4.4.2 has only `scalar_type` and `scalar_unit` | added the optional `scalar_list_item_type` and `scalar_enum_values`, mirroring ColumnRule's `list_item_type` and `enum_values`; checked by K6 `scalar-list-mismatch` and `scalar-enum-mismatch` | yes |
| **F-2** | **A real architecture conflict found by the checker:** PROJECT-01's table `P01.T.CountResult` and the result bundle of `count` (named `CountResult` by the §G.4.3 rule `<Command>Result`) share a name. In a generated registry, tables and bundles become INFRA-01 types in one namespace | the transcription keeps the architecture ID `P01.T.CountResult` but names the rule-set table **`Count`**. The literal transcription is refused with K1 `name-collision` (test, and evidence `check_p01_literal_countresult_*.csv`). K1 will catch any similar case in P02–P10 | yes: the table name, or a README note |
| **F-3** | ColumnRule's column `type` (§G.4.4.2) cannot be an INFRA-01 field name, because `type` is every object's own tag | written **`column_type`** on the wire, also in ArchColumn. A test shows that the README spelling is refused | yes |
| **F-4** | S.K10 and S.K11 need **the rule set's commands** and their request and result bundles, but §G.4.4.2 lists no such table | added the rule table **`Command`** (`ruleset_id`, `version`, `command` PK · `component` · `request_bundle` · `result_bundle`). A rule set's executable is the single component of its commands (K10 `mixed-components`) | yes |
| **F-5** | S.K9–S.K11 compare rules with "the §G.5 dictionary" and "§G.2 commands", which must be available to the checker as data | the trusted **ArchitectureReference** document (ArchColumn, ArchCommand, ArchOperation) in the same bootstrap schema. **For P01, I transcribed both the rules and the dictionary from §G.5.1, so S.K9 compares two transcriptions by the same author.** Please check `evidence/p01_reference.json` (or the rule-table CSVs) against §G.5.1 independently | yes, plus an independent check of the P01 transcription |
| **F-6** | S.K7 says both columns have "the same rational type", but the README's own example compares `offset` (RAT) with `width` (WIDTH) | read as "both of a rational type (RAT, TIME, WIDTH, HEIGHT) and the same unit" | yes |
| **F-7** | S.K8's coverage check ("across all edges and the fixture feeding a **planned stage**") needs PROJECT-10's StagePlan, which does not exist yet | implemented at the rule level: a routed request section without a fixture writer must have, for every required field, at least one edge map (`uncovered-field`). The planned-stage level is deferred to S-6 and PROJECT-10 | yes |
| **F-8** | the acyclicity of S.K8 needs a graph definition | nodes are (rule set, command); an edge runs from the command producing `from_bundle` to the command consuming `to_bundle` | yes |
| **F-9** | wider K1 and K2 scope | K1 also reports a row whose parent row is missing (`orphan-*`), a table and bundle with the same name, and several versions of one rule set in one document (edges name rule sets without a version). K2 also checks ID, version and name formats, because the S-3 generator turns names into INFRA-01 type and field names | yes |
| **F-10** | a stale sentence in §G.4.4.12: the bullet list "New checker rule S.K11" still says "an output section's `writers` = [`owner`]" (revision 7), while the revision-8 text and §G.4.4.7 use SectionWriter rows | implemented the §G.4.4.7 / revision-8 version | a README wording fix at the next documentation update |
| **F-11** | how K8 knows a map's cardinality | the pipeline's last `expect` must come after its last `start` or `join`; maps use that cardinality (`map-not-expected`, `map-cardinality`) | yes |

**PROJECT-01 transcription choices**, all from §G.5.1 except where noted:
- **Units:** `n` is `unit(n)`. Also `unit(n)`, where §G.5.1 does not state a unit: `cuts`, `parts`, `start`, `length`, `block_length` and `composition`. IDs, BOOLs, `block_index`, `block_count` and the counts use `—`.
- **Constraints:** `cuts` is strictly increasing; `parts` is a non-empty list. The range of `cuts` (1 … n−1) stays a P01 check, as E-S2 says.
- **Foreign keys:**
  - those stated in §G.5.1: Block→Chain, ChainPair a/b→Chain, JoinMeet join/meet→Chain;
  - **added:** ChainProperties.chain_id → Chain. It is not written in §G.5.1. Please confirm or remove it.
- **Condition:** `block_length` is present iff `is_equal` = true.
- **Bundles:**
  - Required table fields have `min_rows` 1.
  - `describe`'s Chain **or** Composition: both fields are optional. The rule language cannot say "exactly one of these fields", so that stays P01.E1.
- **Sections:**
  - inputs are written by `fixture`;
  - outputs are written by the job (P01, command);
  - operations: `P01.OP.DESCRIBE`, `EQUAL`, `REFINE`, `JOINMEET`, `COUNT`.

## 3. Files

| File | Contents |
|---|---|
| `bootstrap.py` | the fixed registry, primary keys, `read_rules`, `read_reference`, `encode_*`, `explain` |
| `checker.py` | `check_rules`, checks K1–K11, `Finding`, `CheckReport`, the CSV reports |
| `tests/fixtures.py` | the P01 rule set (§G.5.1), the routing rule sets (edge `I-T1`, shaped like I-01), their dictionaries |
| `tests/test_bootstrap.py` | S-1: schema identity, independence, valid reads, 17 refusals with their paths |
| `tests/test_checker.py` | S-2: positive fixtures and variants; **132 negative cases**; every code and every check covered; CSV and determinism |
| `evidence/mutation_check.py` | 148 mutants, generated from the source |
| `evidence/make_evidence.py` | the P01 rule document and dictionary as canonical JSON, each rule table as CSV, the check reports |
| `evidence/run*` | the runs listed in §5 |
| `INTERFACE.md` | the interface |

## 4. Verification and traceability

| README requirement | Implementation | Evidence |
|---|---|---|
| §G.4.4.2 fixed bootstrap schema, independent of checker, generator and sorter | `bootstrap.REGISTRY` | `test_schema_identity`, `test_bootstrap_depends_only_on_infra01`, `test_primary_key_columns_are_required_columns` |
| S.OP.READ, INFRA-01 strict | `read_rules`, `read_reference` | `ReadValid` (round trips; exact rationals; canonical option); `ReadRefused` (17 refusals, each asserting the error class **and** its JSON path, plus a problems CSV) |
| **S-1 accepted when** valid and invalid rule documents are read or refused with INFRA-01 errors and paths | | the two test classes above |
| S.OP.CHECK, S.K1–S.K11 | `check_k1` … `check_k11` | negative cases containing each check: K1 9, K2 17, K3 7, K4 8, K5 8, K6 13, K7 5, K8 42, K9 2, K10 10, K11 27 |
| **S-2 accepted when** each check has a passing rule set and a failing one | | passing: P01, routing, combined, 5 positive variants (all 11 checks `pass`). Failing: `test_every_check_has_a_failing_case` |
| … and mutation of every check is caught (S.V9, S.K part) | | `run1_mutation_check.txt`: **148 mutants, 148 caught**. That is 131 silenced finding sites (each code at each place), 11 removed checks and 6 weakened bootstrap safeguards |
| every finding code is tested | | `test_every_code_has_a_case` |
| a CSV of checks (§G.4.4.5) | `checks_csv`, `findings_csv` | `Reports` tests; `evidence/check_*.csv` |

**Expected results were stated independently of the checker:** each negative case's expected finding set was written by hand, from the README rule and the change made, before the case was run. Cases where one change correctly gives two findings say so (for example, removing a condition's column gives `unknown-column` and `missing-condition`). Each changed document first passes READ, so the case shows the checker, not READ, refusing it.

## 5. Environment, commands and results

*Round 1 results; the current results are in §8 (round 2). Round-1 evidence files are preserved in the review archive `24eb894d…0135`.*

Windows 11 Pro (10.0.26300), CPython 3.15.2 (venv, system, free-threaded). From the repository root:

| Run | Command | Result |
|---|---|---|
| run1 | `python machine_sorter/evidence/mutation_check.py --csv …/run1_mutation_results.csv` | unmodified copy passes; **148/148 mutants caught** |
| run2 | `python machine_sorter/evidence/make_evidence.py` | P01 rules `6152259a…c96a` (18,459 bytes), dictionary `afefabba…13a6` (3,825 bytes); P01 PASS, combined PASS, literal transcription FAIL with exactly K1 `name-collision` |
| run3 | `.venv\Scripts\python.exe -m unittest discover -s machine_sorter/tests -t . -v` | 33 tests OK |
| run4 | the same with `C:\Program Files\Python315\python.exe` | 33 tests OK |
| run5 | the same with `python3.15t.exe` (free-threaded) | 33 tests OK |
| run6 | 5 fresh processes | 5 × 33 OK |

Full regression of all components: see the archive's `TEST_RESULTS.csv`.

## 6. Failures and corrections (kept honest)

1. **Test-helper errors on the first checker test run:** 17 errors and 1 failure, **all in my test code**.
   - Helper arguments named `field` and `kind` clashed with rule columns of the same name. They are now positional-only.
   - One lookup was ambiguous because two rule sets both have a table `Lattice`; a rule-set filter was added.
   - After these fixes, every one of the 132 cases gave exactly its hand-written expected findings. No expectation was changed.
2. **First bootstrap test run:** 2 failures and 1 error, again in test code.
   - A rational literal was given as text instead of a `Fraction` for encoding.
   - Two byte substitutions searched for `"position":0`, but the JSON dump wrote `"position": 0`; it now writes compact JSON.
3. **A checker defect found while writing the cases, before the first run:** a command using one bundle as both request and result would also have been reported as `shared-section`. The bundle users are now a set; that case is K10 `same-bundle` only.
4. **A design error of mine, found by INFRA-01:** I first gave ColumnRule a field named `type`, which INFRA-01 reserves (F-3).
5. My first draft of `tests/fixtures.py` contained muddled, self-overwriting code. It was rewritten before any test ran.

6. A test opened the checker's source without closing it. Python's ResourceWarning then printed the file's full path, which contained a private folder name, into the verbose test logs. The test now uses `pathlib.read_text`; the suite also passes with `-W error::ResourceWarning`. All evidence runs were regenerated afterwards, and no evidence file contains a private path.

The outputs of the failed runs in items 1 and 2 were not saved; they are described here.

## 7. Limitations

- See INTERFACE §4.
- Only the PROJECT-01 rule set is transcribed. P02–P10 come with their projects, and each must pass this checker.
- The mutation suite silences whole findings. It does not mutate every comparison inside a condition: for example, it does not check that `<` could not be `<=` in `min-gt-max`.
- TableRule `producers` and `consumers` are checked only as IDs. No S.K check gives them a meaning.

## 8. Round 2: the S-2 correction (after ChatGPT's first implementation review)

**ChatGPT's decisions:**
- **S-1:** ACCEPTED, within the structural-reading scope.
- **S-2:** NOT YET ACCEPTED.
- **F-1 … F-11:**
  - accepted: F-1, F-2 (table `Count`, bundle `CountResult`), F-3, F-4, F-6, F-8, F-9, F-10 (README wording at the next authorized documentation update);
  - accepted with obligations: F-7 (planned-stage coverage is an obligation of S-6 and PROJECT-10), F-11 (in principle; to be verified at the ROUTE checkpoint);
  - **revise:** F-5.
- **P01 transcription:** reviewed and accepted, including the added FK ChainProperties → Chain, the `unit(n)` choices, and Chain-or-Composition as an explicit P01 input check.

**The defect ChatGPT found (H-1 … H-9).** The checker established **internal consistency** but not **conformity to the approved architecture**. Its dictionary held only column types and units. So the following all passed, with zero findings:
- an empty document;
- a different primary key;
- a wrong list item type;
- a wrong request field type;
- a renamed result field;
- a reversed condition;
- a wrong operation for a command;
- a deleted foreign key;
- an unmapped required routed column.

ChatGPT's verdict: internally consistent rules must not be treated as approved rules.

**The correction.** No architecture redesign and no new package; rows and columns only.

1. **An approved-architecture contract.** `ArchitectureReference` now holds the complete contract (INTERFACE §1): ArchScope, ArchTable, ArchColumn, ArchForeignKey, ArchCondition, ArchRelation, ArchCommand, ArchBundleField and ArchOperation.
   - The P01 contract is written as **literal rows**, transcribed from §G.5.1 **separately** from the P01 rule builder (`fixtures.py`, `P01_*` tables). The rule builder no longer writes any reference row, so the positive checks compare two independent transcriptions.
   - The reference is `evidence/p01_reference.json` (SHA-256 `f26bec09…7b8c`), with its tables as CSV in `evidence/p01_reference_tables/`.
2. **Two gates.** Every finding has `gate` = `structure` (responsibility A) or `conformity` (responsibility B; `CONFORMITY_CODES`). INTERFACE §3 states what each gate establishes and what it does not. A document passes only if **both** have no findings.
3. **Conformity checks**, within the existing check IDs:
   - **K9, the table contract:** each table's key, columns (type, list item type, unit, presence, values, constraints), foreign keys (by content, with targets named by architecture ID), conditions and relations equal the contract. Every table a scoped command needs is present. Codes: `key-mismatch`, `column-mismatch` (now complete), `fk-mismatch`, `condition-mismatch`, `relation-mismatch`, `missing-table`, `duplicate-architecture-id`.
   - **K10, scope and command contracts:** every scoped command is present in its rule set (`missing-ruleset`, `missing-command`). Nothing outside the scope is present (`unscoped-command`). The bundle names and **every request and result field** equal the contract (`bundle-mismatch`, `field-missing`, `field-extra`, `field-mismatch`).
   - **K11, operations:** each section's operations equal **its command's** approved operations (`operation-mismatch`).
4. **Scope, so that partial development stays possible:**
   - PROJECT-01 `count` alone, checked against the full P01 contract with its scope narrowed to `count`, **passes**;
   - P01 against a reference that also knows T1 and T2, which are out of scope, **passes**;
   - an empty document fails (H-1).
5. **K8 static column coverage** (`uncovered-column`): in a routed request section without a fixture writer, every required non-key column of a table that edges route into needs a cell map from some edge into that section. It accounts for:
   - keys (they come from the key rule);
   - fixtures (a fixture writer may supply anything);
   - optional and conditional columns (they may stay absent);
   - several contributing edges (their maps count together).

**Changes to the original 132 cases:**
- **All are retained.** Their structure findings are still compared exactly. A conformity finding counts for them only when the case names it, because a change that breaks a rule usually also departs from the approved contract, and conformity is tested exactly by its own cases.
- **Four expectations were extended,** each with `K8 uncovered-column`: `bad-to-kind`, both `map-bad-destination` cases, and `map-to-key`. Their change also leaves the routed column `width` without a valid cell map, which the new check now correctly reports.
- **Two positive variants now extend the reference too,** because they add approved architecture: the LIST-of-ENUM scalar `modes`, and the optional upstream FK. The join variant's Tag table is added to both as well.
- **One CSV test** now changes the column in the rules and the reference alike.

**New cases** (`tests/test_conformity.py`), 24 in all:
- **H-1 … H-9**, reproduced exactly as ChatGPT specified, with the approved reference unchanged. That is asserted in each case.
- **15 further cases,** one for every new finding site and several variations: an FK scope, a removed constraint, a required column made optional, an added ENUM value, a renamed bundle, a changed `min_rows`, an out-of-scope rule set, a document of other executables, a count-only build without its table, a second unmapped column.
- **Every case states its complete expected finding set, written by hand before running.**
- **A further test,** `test_internally_consistent_is_not_approved`: H-2 has no structure finding, yet it does not pass.

**Results (round 2):**

| Run | Result |
|---|---|
| run1, mutation | unmodified copy passes; **165/165 caught**. That is 145 silenced finding sites (all sites, generated from the source), 11 removed checks, 7 weakened bootstrap safeguards, and 2 checker mechanisms (the conformity gate label, and an ignored scope) |
| run2, evidence | P01 rules `6152259a…c96a` (unchanged); P01 reference `f26bec09…7b8c` (11,561 bytes). P01, combined and count-only PASS; the literal transcription FAILs with exactly K1 `name-collision`. `negative_cases.csv`: **156 cases, 156 match** their hand-written expectation |
| run3–run5 | 37 tests OK on the venv, system and free-threaded CPython 3.15.2 |
| run6 | 5 fresh processes, 5 × 37 OK |

Full regression of all components: see the archive's `TEST_RESULTS.csv`.

**Failures and corrections in round 2:**
1. **One of my expectations was incomplete:** "count-only build without its table". I expected `missing-table` and `unknown-table`; the checker also gave `field-mismatch`, correctly, because the field `counts` names a table that does not exist and so cannot match the contract's `P01.T.CountResult`. The expectation was extended and is recorded here.
2. **The CSV-format test** changed `Chain.n`'s presence in the rules only. The new conformity gate then also failed K9, and the test expected only K2 to fail. The test now changes the rules and the reference alike, as the other column tests do.
3. **A mutant pattern became ambiguous** (`"list_item_type": _opt(_S), "unit": _S,` now also occurs in ArchColumn). The mutation script's guard stopped with "stale mutant pattern" before running any mutant. The pattern was made specific to ColumnRule.
4. **My edit of that pattern** wrote a real line break into a string and broke the mutation script's syntax. It was fixed with the Edit tool.
5. **Two shell heredoc edits failed to parse** before running. They changed nothing, which I checked each time, and were redone through script files.
6. **Round-1 evidence files** (`run1` … `run6`, and the round-1 check CSVs) were replaced by the round-2 runs. The round-1 versions are preserved in the previous review archive, SHA-256 `24eb894d…0135`.

**Limitations (round 2):**
- The conformity gate depends on the reviewed reference. Only P01 and the routing test architecture have one.
- Mutants silence whole findings. They do not change every comparison inside a condition.
- Planned-stage coverage and runtime completeness remain S-6/P10 obligations.
- The README wording fix (F-10) awaits an authorized documentation update.

## 9. Independent acceptance (ChatGPT, review of round 2)

- **Decision:** **S-1 ACCEPTED. S-2 ACCEPTED WITHIN ITS DOCUMENTED SCOPE.** No further S-2 correction round is requested.
- **Independent regression** (Linux, CPython 3.13.5):
  - five components, 199 tests: 196 passed, 3 skipped (the Windows junction tests), 0 failures;
  - INFRA-03: 37 passed;
  - no archived file was modified during the run.
- **Re-executed by ChatGPT:**
  - **H-1 … H-9,** each giving exactly its expected finding set;
  - the P01 reference compared with README §G.5.1, and accepted: 8 tables, 26 columns, 6 foreign keys, 1 condition, 5 commands, 16 table fields and 3 scalar fields.
- **Inspected, but not re-executed:**
  - `negative_cases.csv`: 156 rows, all matching;
  - `run1_mutation_results.csv`: 165 rows, all caught.

  **The 165-mutant run is Claude's execution, not an independent ChatGPT result.**
- **Verification boundaries ChatGPT found (J-1 … J-3).** These rule documents pass the S-2 checker today:

| ID | Change | Result | Outstanding obligation |
|---|---|---|---|
| J-1 | the routing fixture's `Row.phase` filter changed from A to B | 0 findings | **S-6:** independently review routing selections against the intended architectural operations |
| J-2 | the `width` map removed, and a fixture writer added to the consumer section | 0 findings | **S-6/P10:** fixture permission alone must not establish that a required value actually has a contributor |
| J-3 | the Chain TableRule's `producers` and `consumers` emptied | 0 findings | **S-4/S-6:** enforce the permitted producers, consumers and section writers |

  In general: **before any real rule-set digest is approved, its routing and ownership contracts are independently reviewed.** Static rule validity is not correct runtime routing, and it is not complete architecture approval. These obligations do not block S-3 with the reviewed PROJECT-01 rules.
- **Publication:** subject to the Author's explicit authorization.

## 10. Stages S-3, S-4 and S-5 (submitted for the S-5 review checkpoint)

**Publication of S-1 and S-2:** commit `de24c4cee19c5bf71be7d27b09c139a9c68ee0e8` (parent `2791dbd`), with the Author's authorization. Local and remote `main` agree. S-3 … S-5 are **not** committed.

**Scope (ChatGPT's assignment):**
- S-3, the generator;
- S-4, approval and SORT;
- S-5, TAG and normalize.

Stop after S-5; no S-6; no PyInstaller; no PROJECT-02.

### 10.1 Files

| File | Contents |
|---|---|
| `values.py` | the per-value rules of §G.1.2 and the S.C catalogue, used by both the generated schemas and SORT step 5 (one definition) |
| `generator.py` | S-3: `generate`, `GeneratedSchema` (registry, specs, `encode`, `decode`, `field_rows`), `GenerationError` |
| `tagged.py` | the fixed tagged-document schema `machine-sorter.tagged` 1.0.0 |
| `sorter.py` | S-4: `approve_rules`, `ApprovedRules`, `NotApproved`, `WriterContext`, `sort`, `SortResult`, `Rejection`, `Placement`, `rejections_csv` |
| `tagger.py` | S-5: `tag`, `tag_bytes`, `normalize` |
| `tests/sort_fixtures.py` | **test-only** rule sets for E-S1 … E-S11 (see F-16); the tagged-document builder `Doc` |
| `tests/test_values.py` | 64 value-rule cases from §G.1.2 and the S.C catalogue |
| `tests/test_generator.py` | S-3: preservation of names, kinds, presence, item types, ENUM values, constraints, units, bundle memberships and identity; the S.V8 property test; boundaries; errors |
| `tests/test_sorter.py` | S-4: E-S1 … E-S11; approval; writers (invocation, fixture, edge, assembled, forged SourceRefs, producers); **45 rejection-site cases**; 3 positive variants; INFRA-01 errors; S.V3 shuffling; canonical document; Placements; CSV |
| `tests/test_tagger.py` | S-5: S.V2 on PROJECT-01 payloads computed with PROJECT-01's own functions and on all example payloads; byte-for-byte equality for canonical payloads; S.V4; record kinds; units; SourceRef attachment; determinism |

### 10.2 Traceability

| README requirement | Implementation | Evidence |
|---|---|---|
| §G.4.4.5 S.OP.GENERATE, from approved rows only | `generate` | `test_schemas_follow_the_rows_and_nothing_else`; `s3_generated_fields_project01.csv` (55 fields) |
| preserve field names, types and list item types, required/optional, ENUM values, bundle memberships, schema identity | `generate` | `Preservation` (4 tests over 7 rule sets: every column and every bundle field compared with the rule rows using an **independent** type → kind table from §G.1.2) |
| S.V8: the schema accepts exactly the per-field-valid payloads; table-wide rules are not schema properties | `GeneratedSchema.encode`/`decode`, `values.check_value` | `GeneratedSchemaProperty`: 720 random valid payloads accepted, and 3,484 one-field breaks (wrong kind, missing required, unknown field, null, bad ENUM, bad format, broken constraint) each refused **with a SchemaError**; `test_table_wide_rules_are_not_schema_properties` |
| trusted approved rule-set fingerprints | `approve_rules` | `Approval` (5 tests: wrong rule digest, wrong reference digest, a trusted but failing rule set, non-canonical bytes) |
| SORT steps 1–11 (§G.4.4.5) | `sort` | E-S1 … E-S11 (`Acceptance`, 10 tests); `RejectionSites`: 45 cases, **each with its hand-written exact set of rejection checks**, and no payload and no document for every one (S.V6) |
| writer authorization (step 3a, §G.4.4.12) | `_writer_ok` | `Writers`: 7 tests, among them another program, **another job of the same program**, wrong digest, bad run, a job into an input, the wrong stage command, a bad fixture SHA, an unknown edge, a bad from_run, a fixture into an edge-only section, assembled with one bad contributor, empty assembled, a non-context, **forged SourceRefs** |
| J-3: permitted producers and consumers (S-4 part) | `sort` step 3a (continued) | `test_producers_are_enforced`; the `writer not a producer` and `owner not a consumer` cases |
| S.V3 canonical order; shuffling gives the same payload | step 11 | `test_shuffled_records_give_the_same_payload_and_bytes` (20 shuffles), `test_shuffled_rows_tag_identically` |
| S.V4 placement correspondence | `Placement`, `tag` | `test_s_v4` over 70 payloads |
| S.V5 all rejections reported (E-S6) | | `test_e_s6_eight_faults_eight_rejections`: exactly 8 |
| S.V6 no partial output | | every rejection case asserts `payload is None` and `document is None` |
| S.V2 SORT(TAG(p)) = normalize(p) | `tag`, `normalize`, `sort` | `RoundTrip`: **70 payloads, 70 equal** (`s5_round_trips.csv`), of which 59 are PROJECT-01 payloads computed with `project01_ordered_units.core`; canonical payloads are equal byte-for-byte |
| preserve empty tables, absent fields, scalars, all-key rows, index columns | `tag`, `normalize` | example payloads (OptRequest with and without `notes`, JourneyRequest, FitSetRequest with `points: []`, Block `block_index`, PathStep `step_index`), `test_normalize_keeps_order_inside_values` |
| S.V9 mutation (SORT steps, ROUTE later) | | `run1_mutation_check.txt` |

### 10.3 Results

| Run | Result |
|---|---|
| run0 (kept) | **the first mutation run of S-3 … S-5: 254 mutants, 236 caught, 18 SURVIVED** (see 10.5) |
| run1, mutation | unmodified copy passes; **253/253 caught**. The mutants are: 156 checker; 38 SORT rejection sites; 20 value-rule refusals; 11 generator refusals; 7 bootstrap; 2 checker mechanisms; and 20 S-3 … S-5 mechanisms (approval digests, a failing check, canonical order, partial output, dropped SourceRefs, the writer check, edge identity, assembled contributors, conditional-as-required, bundle requirement, schema checks on encode and on decode, TAG empty-table and row records, units, SourceRef attachment, normalize sorting, empty `sources`, strictly-increasing) |
| run2, evidence | P01 rules and reference unchanged (`6152259a…c96a`, `f26bec09…7b8c`); 156/156 S-2 negative cases; 55 generated P01 fields; **45/45 SORT cases**; **70/70 round trips** |
| run3–run5 | **92 tests** OK on the venv, system and free-threaded CPython 3.15.2 |
| run6 | 5 fresh processes, 5 × 92 OK; also OK with `-W error::ResourceWarning` |

Full regression of all components: see the archive's `TEST_RESULTS.csv`.

### 10.4 Findings and interpretations, for review

| ID | Finding | What I did |
|---|---|---|
| **F-12** | §G.4.4.3 gives TaggedRecord a `list` value field but does not say how a list of rationals, ENUM values or booleans is written. INFRA-01 lists hold one kind | `list` is a list of **`Value` rows**, each with exactly one of int, rat, text, bool (`tagged.py`) |
| **F-13** | §G.1.4 KeyPart has only `int`, `rat` and `text`, so a BOOL (or LIST, KEY) key column cannot be addressed | the generator refuses such rule sets (`GenerationError`). Proposed: add the rule to S.K3 at the next authorized checker update |
| **F-14** | the generated registries need the reserved names `KeyPart`, `SourceRef` (types) and `sources` (bundle field) | the generator refuses rule sets that use them. Proposed: add them to S.K2 |
| **F-15** | where SourceRef rows live in a payload | every generated bundle has an optional field `sources`: ListOf(SourceRef). An empty list and an absent field both mean "no SourceRef rows", and `normalize` removes an empty list (S.V2) |
| **F-16** | E-S1, E-S3, E-S4, E-S5, E-S6 and E-S10 name PROJECT-02, -03, -04 and -07 tables, which have no approved rule sets (and PROJECT-02 is not authorized) | they run on **test-only rule sets** (`sort_fixtures.py`) whose tables copy the README columns of exactly those tables; TerminalSpan is reduced to the columns E-S5 needs. Their reference restates the rules (test material, not a contract). **S.V1 "the same sorter over P01, P02 and P07 rule sets" therefore holds for P01 plus six test rule sets, not yet for approved P02 and P07 rule sets** |
| **F-17** | "trusted approved rule-set fingerprints" | `approve_rules` needs the trusted SHA-256 of the canonical rule document **and** of the reference, and a passing S.OP.CHECK. `ruleset_sha256` in a tagged document is the rule **document**'s digest (a document may hold several rule sets) |
| **F-18** | §G.4.4.12 checks "to_stage's command"; P10's StagePlan does not exist yet | WriterContext carries `to_command`, resolved by the trusted caller. S-6/P10 binds it to the StagePlan |
| **F-19** | J-3 (producers, consumers) | the writer's identity must be in each supplied table's `producers` (an invocation: its component; a fixture: `fixture`; an edge: the producing component from the approved Edge row; assembled: any contributor). For input sections the owner must be in each table's `consumers`, with a new rejection code **`unauthorized-reader`** (not in §G.4.4.8; proposed for the README). For `assembled`, the per-contribution producer check belongs to ASSEMBLE (S-6) |
| **F-20** | FK scopes `upstream` and `either` need documents SORT does not have | statically: an `upstream` target is proved by a SourceRef on the referencing row whose `source_table` and `source_key` are the target table and tuple. The source document itself is verified by X.V1–X.V4 at S-6 |
| **F-21** | SourceRef rows in tagged documents | each is checked: formats; `origin`; `source_run` iff upstream; unique `ref_id` and unique full tuple; and its derived row must exist in the bundle. A record's `source_refs` must name SourceRefs of its own row |
| **F-22** | uses of existing codes for cases §G.4.4.8 does not name | `duplicate`: a repeated `record_id`, a second empty-table record. `unknown-tag`: an unknown bundle or record kind. `wrong-type`: a row or empty-table record carrying a value. `bad-key`: a scalar or empty-table record with a key, or an invalid key-part value |
| **F-23** | BOOL `when_values` | a BOOL condition value is compared as the text `true` or `false`, as S.K5 already reads them |

**Obligations still open:**
- J-1 and J-2: S-6;
- planned-stage coverage: S-6/P10;
- the S.V2 master-example payloads (fixture M): they need the PROJECT-02+ rule sets.

### 10.5 Failures and corrections (kept honest)

1. **The first S-3 … S-5 mutation run: 18 survivors** (kept as `run0_s3to5_mutation_first_run_18_survived.txt`). Each was a real gap:
   - **The property test accepted `TypeError` as a refusal**, so with a kind check removed a crash counted as "refused". It now requires `SchemaError`, and it passes, so no break ends in a crash.
   - **No direct test of the value rules:** HEIGHT, VER, `S.C.nonzero`, `S.C.unit-interval`, `S.C.unique-elements`, equal neighbours under strictly-increasing, and the kind checks. `tests/test_values.py` was added (64 cases from the README).
   - **Dead code:** `generator.check_keyparts` was never called; SORT has its own key check. It was deleted.
   - **Missing generator tests:** an unknown bundle; SourceRef value checks; value checks on `decode`; a rule set of two components. All four were added.
   - **Two multi-line `raise` statements** were invisible to the mutation generator. They were made single-line, so they are now mutated too.
2. **A test-helper bug:** the tagged-document builder numbered records by the current list length, so after a test removed a record a later record reused its ID. **SORT correctly reported the reused `record_id`.** The builder now uses a counter.
3. **One expectation of mine was wrong:** a SourceRef attaches to the first record of its row, which is `width`, not `offset`, because columns are tagged in position order. The expected value was corrected.
4. **My first property-test minimum (500 payloads) was arbitrary** and not met (360). The iterations were raised to 30 per bundle (720 payloads); the bar was not lowered.
5. **The mutation runner copied only `machine_exchange` and `machine_sorter`**, but the TAG tests import PROJECT-01's core. Every mutant would have "failed" for the wrong reason. It now copies `project01_ordered_units` too, which was found before the first run.
6. In the first draft of `sorter.py`, a confusing `approved and …` expression, an unreadable upstream test and a placeholder line keeping unused imports alive were found on reading and corrected before any test ran.

### 10.6 Limitations

- SORT checks structure, not meaning. Upstream FK targets are checked through SourceRefs, not by opening the source documents (S-6).
- `assembled` writers are checked per contributor at section level; per-contribution producer checks belong to ASSEMBLE (S-6).
- The S.V2 round trip covers PROJECT-01 and the test rule sets. Fixture M follows with the PROJECT-02+ rule sets.
- Mutants change single lines and mechanisms. They do not change every comparison inside a condition.
- The 253-mutant run is Claude's execution.

## 11. Round 2 of S-4 and S-5: corrections L-1 … L-5 (after ChatGPT's review of S-3 … S-5)

**ChatGPT's decisions on §10:**
- S-1 and S-2: approvals retained.
- **S-3: accepted within its reviewed scope.**
- S-4 and S-5: localized corrections required.
- F-12, F-15, F-16, F-18, F-19, F-22, F-23: accepted.
- F-13: provisionally; enforce in S.K3, without prohibiting KEY non-key columns.
- F-14: enforce in S.K2.
- F-17: subject to L-2.
- F-20 and F-21: revise per L-4.

**ChatGPT's independent findings and what changed:**

| ID | Finding (ChatGPT's reproduction) | Correction | Evidence (`tests/test_corrections.py` unless stated) |
|---|---|---|---|
| **L-1** | a second State A row record was silently merged; TAG/SORT of a payload with a repeated State row removed the copy | a second **row record** for the same (table, key) is `duplicate`, and nothing is accepted. Several cells of one row, or a row record plus cells, are still one row. A payload with a repeated row now gives records that SORT refuses (`duplicate`, or `conflict` when the copies differ) | `Uniqueness`: the exact reproduction; key-only rows and rows with cells through TAG/SORT; a row record plus a cell accepted as one row |
| **L-2** | `ApprovedRules` was frozen only at the outer level. Replacing the generated phase rule (A, B → A, B, C) made SORT accept phase C under the unchanged digest | **`ApprovedRules` now holds only the trusted bytes and digests.** `verify()` rechecks them; `fresh()` verifies and regenerates everything. `approve_rules` verifies **before reading**, and SORT and TAG start from `fresh()`. Every object a caller can reach is a throw-away copy | `ApprovedRulesCannotDrift`: the exact reproduction gives `bad-enum`. Changing the payload has no effect; changing TAG's schema has no effect; attributes cannot be reassigned; bytes swapped behind the dataclass → `NotApproved`. Plus `test_sorter.Approval.test_bytes_are_verified_before_they_are_read` |
| **L-3** | TAG put a KEY-valued cell into the record's address field `key` (`id = y` replaced `id = x`) | the tagged schema has a separate value field **`key_value`** (KeyPart rows). `kind_of("KEY")` = `key_value`. KeyParts are checked as values (`values.check_keypart`: an ID column and exactly one of int, rat, text, of the right kind) by the schema and by SORT. A test-only rule set `test.links` (Link: `id` ID key, `target` KEY) was added | `KeyValuedColumns`: both keys kept; exact round trips (text, rational, composite); three invalid structures → `wrong-type`; the old form (value in `key`) refused; the schema refuses invalid KEY values. The property test now also covers KEY |
| **L-4** | (A) right values under wrong column names were accepted as an upstream target; (B) a KeyPart with two values failed only at final encoding; (C) `source_refs` on a scalar record were accepted | (A) `_ref_points` compares the **typed key**: the target table's key column names in order, kinds and values. (B) every KeyPart of `derived_key` and `source_key` is checked as a rejection (`bad-key`), before any payload is built. (C) `source_refs` only on cell and row records (`bad-reference`). An unverified SourceRef is a statement, not proof: the documents are verified at S-6 | `SourceRefIdentity`: the three experiments exactly, plus a reordered key and a key part of the wrong kind |
| **L-5** | an empty `record_id` was accepted | a `record_id` must be an ID (`wrong-type`), checked with the existing value rule | `RecordIdentity`: four invalid IDs refused on their own; a refused record forms no row (its consequences are reported); valid IDs accepted |
| **F-13** | | S.K3 `key-type`: a key column must be of a type a KeyPart carries. BOOL and KEY key columns are refused (LIST was already refused); **KEY non-key columns stay allowed** (`test.links` passes S.OP.CHECK) | `test_checker`: BOOL key, KEY key |
| **F-14** | | S.K2 `bad-name` also refuses the type names `KeyPart` and `SourceRef`, and the bundle field `sources` | `test_checker`: a table named SourceRef; a field named `sources` |

**Mutation controls added for the new safeguards.** These are in addition to the generated rejection and finding sites, which include all new ones:
- L-2: the rule payload cached; the schemas cached; the bytes never checked; approval does not verify;
- L-3: the KEY value carried in the address field;
- L-4: target compared by values only;
- F-14: the `sources` field allowed; KeyPart and SourceRef allowed as type names.

**Results (round 2):**

| Run | Result |
|---|---|
| run1, mutation | unmodified copy passes; **266/266 caught** |
| run2, evidence | P01 rules and reference unchanged; **160/160** S-2 negative cases (four added for F-13 and F-14); 55 generated fields; **45/45** SORT cases; **70/70** round trips |
| run3–run5 | **113 tests** OK on the venv, system and free-threaded CPython 3.15.2 |
| run6 | 5 fresh processes, 5 × 113 OK; also OK with `-W error::ResourceWarning` |

The test time rose from about 2.7 s to about 7 s, because every SORT and TAG now regenerates the approved rules from their bytes (L-2). That is the cost of the guarantee; it is not a defect.

**Failures and corrections in round 2:**
1. **The first mutation run after the L-2 change: 267 mutants, 2 survived** ("approval ignores the rule digest" and "… the reference digest"). They were **equivalent mutants** I had created: `approve_rules` checked the digests, and the new `fresh()` checked them again. The duplicate was replaced by one `verify()`, used by approval and by every later use.
2. **The next run: 266 mutants, 1 survived** ("approval does not verify the bytes"). It was not equivalent: without the up-front check, bytes that are not the approved ones would be **parsed** before being refused. `test_bytes_are_verified_before_they_are_read` now shows the property (unreadable bytes with a wrong digest → `NotApproved`, not a parse error).
3. **Those two intermediate mutation outputs were overwritten before I saved them**; they are described here. The final run is `run1_mutation_check.txt`.
4. **My independent type table** in the generator tests had no entry for KEY; it was added from §G.1.2.
5. **My first L-5 test** gave the *first* record the bad ID. That correctly also removed the row it would have formed, with the findings that follow. The test now adds an extra record with the bad ID. The cascade is kept as its own test, whose hand-written expectation (`wrong-type`, `missing-reference`, `cardinality`) matched.
6. Two shell heredocs failed to parse in this round, as before. They changed nothing, and the edits were made through script files.

**Open obligations (unchanged):**
- J-1, J-2;
- per-contribution authorization in ASSEMBLE;
- planned-stage coverage;
- verified upstream references (S-6);
- exact section storage and restart behaviour (S-6);
- S.V1 and S.V2 on the approved later-project rule sets.

## 12. Independent acceptance of S-3 … S-5 (ChatGPT, review of round 2)

- **Decision:** S-1 and S-2 approvals retained; **S-3, S-4 and S-5 ACCEPTED**. L-1 … L-5, F-13 and F-14 are accepted, with **L-2 accepted within the documented trust model** ("retain this approach; do not optimize away the protection"). No further S-4/S-5 round is requested.
- **Independent regression** (Linux, CPython 3.13.5):
  - five components, 275 tests: **272 passed, 3 skipped** (the Windows junction tests), 0 failures; every suite's exit code was 0;
  - INFRA-03: 113 passed;
  - all 195 extracted archive files were unchanged after the run.
- **Inspected, but not re-executed:**
  - `negative_cases.csv` 160/160;
  - `s4_sort_cases.csv` 45/45;
  - `s5_round_trips.csv` 70/70;
  - `run1_mutation_results.csv` 266/266.

  **The 266-mutant run is Claude's execution, not an independent ChatGPT result.**
- **Evidence rule adopted:** from now on, every unsuccessful verification run, including mutation runs, is saved under a **unique filename before** the next run begins. Nothing is overwritten.
- **Open obligations for S-6 and later:**
  - J-1 and J-2;
  - per-contribution authorization;
  - planned-stage coverage;
  - verified upstream documents and source references;
  - exact section storage;
  - concurrent and interrupted publication;
  - restart and trusted-head verification;
  - S.V1 across approved later-project rule sets;
  - S.V2 across fixture M.

  Test-only rule sets remain test-only; no later project is claimed to have passed its acceptance requirements.

## 13. Stage S-6: ROUTE, ASSEMBLE, STORE, LOAD (submitted for the S-6 review checkpoint)

**Publication of S-3 … S-5:** commit `85fb3a18f6d0c0ee9405dad70b9354e00e9aa7f6` (parent `de24c4c`), with the Author's authorization. S-6 is **not** committed. A further review is requested after S-6 and before S-7 (ChatGPT's recommendation).

**Substeps**, built in dependency order. ROUTE reads what LOAD returns.

| Substep | File | Built |
|---|---|---|
| 6c STORE | `store.py` | `SectionStore.store_output` (INFRA-02 `Runner.publish` unchanged) and `store_input`; the ledger lock; hash-chained entries; test-only crash points |
| 6d LOAD | `store.py` | `load`, `entries`, `head`, `state`, `leftovers` |
| 6a ROUTE | `router.py` | `route` over a LOADed producer section; `fixture_contribution`; SORT gained `level="contribution"` |
| 6b ASSEMBLE | `router.py` | `assemble`: per-contribution authorization and recheck, planned contributions, conflicts, the request-level SORT, the `assembled` writer |
| tests | `tests/route_fixtures.py`, `tests/test_s6.py` | **test-only** rule sets RA, RB, RC, RD; `Lab` (controlled programs run through the accepted INFRA-02 runner); 54 tests |

### 13.1 Traceability

| Requirement | Evidence (`tests/test_s6.py`) |
|---|---|
| **ROUTE** pipeline: start, join, filter, expect, status, maps | `Route`: E-S7a (singleton: exactly `row2.G`, width 2, offset 0, with its SourceRef to the producing run and document); E-S7b (routing-error at step 6); E-S7c (blocked); E-S7d (a collection of 4 lattices, 8 records; and a one-or-more error); zero tuples → an explicit empty table → `lattices: []`; a status value neither ok nor blocked; map-collision (keyed by row → ambiguous; keyed by lattice → routed); routed values that break the consumer's S.C rule → routing-error with the rejection; only published output sections of the edge's producer are routed |
| **J-1:** a structurally valid filter can select the wrong object | `test_j1_a_structurally_valid_rule_can_select_the_wrong_object`: phase filter A → B is approved (it passes S.OP.CHECK) and routes `row3.G`; only the independent expected result `row2.G` shows the error. **Conclusion recorded:** every real edge is accepted on its own acceptance examples, with independently stated expected results, before its rule-set digest is approved |
| **fixture-qualified keys from the verified source fixture** | `test_fixture_qualified_keys_come_from_the_source_fixture`: (M, row2.G) and (Twin, row2.G) both survive (8 rows); a stated fixture that disagrees with the producer rows' fixture SourceRefs → routing-error; a missing identity → routing-error |
| **ASSEMBLE**, E-S7e | `Assemble`: waits without E-PD; sorted when complete (`label` L1, `total` 32, lattice `row2.G`); a cell from two contributions → contribution-conflict; another stage, an unplanned edge, a forged writer → refused; a hand-built Contribution with a table its writer may not produce → refused (rechecked even if not from ROUTE); blocked → blocked; routing-error → not-run |
| **J-2:** fixture permission is not a supplied value | `test_j2_fixture_permission_is_not_a_supplied_value`: the fixture omits `label` → `rejected` (`cardinality`), no document |
| contributor identities recorded | `test_assembled_input_is_stored_with_its_contributors`: the entry lists the edges E-PA and E-PD and the fixture SHA, plus `contributors_sha256` |
| **STORE**: E-S12, E-S13 (with E-S15), E-S14, E-S16, E-S17, E-S18 | `Store`: the owner's job stores exactly the verified bytes (entry: invocation, RA, make, run); **another program** (RD answering in RA's schema, with fixture SourceRefs) → unauthorized-writer; **the same program's other job** (RB `collect` answering a UseResult) → unauthorized-writer; SourceRefs kept; two runs → two instances, the first unchanged; a second STORE → section-exists. **Every refusal leaves the store byte-for-byte unchanged** (`refused()` compares snapshots) |
| STORE refusals | normalization-mismatch (a document INFRA-02 accepted but SORT refuses: duplicate rows); publication-refused (the right job with the wrong question; published bytes that are not the sealed ones; a run without verified output); store-unsupported (no links; read-back failures; a link or junction in the path); ledger-busy; an unknown rule set or schema; stage and machine-run IDs |
| **SS-1** lock | `test_ss1_existing_lock_refuses`; the lock is taken **before** any permanent file is created |
| **SS-2** entries committed by `os.link` of a fsynced, read-back temp | `_append`; `test_read_back_failures_fail_closed` (entry) |
| **SS-3** interruption at every boundary | `test_ss3_interruption_at_every_boundary`: 6 boundaries, each a simulated process death with no cleanup. After restart, the expected state (absent / file-created / accepted) and leftover count; the next STORE is ledger-busy or section-exists; file-created → LOAD `section-unrecorded`; accepted → LOAD gives the bytes; earlier sections are unchanged |
| **SS-4** states | `state()`; tests for `file-created`, `modified`, `accepted` |
| **SS-5** unique input instances, full digests in the entry | `test_ss5_input_instances_are_unique` |
| **SS-6** restart with the trusted head; the truncation limit | `test_e_s21_restart_with_the_trusted_head` (a new process: anchored; a changed entry → ledger-mismatch); `test_truncation_needs_the_anchor` (the final entry removed: unanchored LOAD cannot tell; anchored → ledger-mismatch) |
| **SS-7** concurrency, repetition, unchanged earlier sections | two threads × 4 on one path: exactly one stored, three section-exists; two store objects on one folder × 3 rounds: never a corrupt ledger, and every recorded section loads; E-S17; the SS-3 checks of earlier sections |
| **LOAD**: E-S19, E-S20, E-S21 | `Load`: one changed byte → section-modified; a missing file → section-modified; a file without an entry → section-unrecorded; anchored and unanchored; a broken chain (edited, or first entry removed) → ledger-mismatch; other rules → ruleset-not-approved; **LOAD never writes** (snapshot equal); a reader routes RA's section and nothing changes |
| chain details | `Hardening`: a renamed entry file; a valid entry with a wrong previous hash; an entry with a wrong size but the right SHA-256; an entry naming another path |

### 13.2 Results

| Run | Result |
|---|---|
| run0 (kept) | `run0_s6_tests_first_run_1_failure_1_error.txt`, `run0_s6_tests_hardening_1_failure.txt`, `run0_s6_mutation_first_run_17_survived.txt/.csv`, `run0_s6_mutation_second_run_1_survived.txt/.csv` (see 13.4) |
| run1, mutation | unmodified copy passes; **327/327 caught**. Generated: 157 checker, 42 SORT, 25 STORE/LOAD, 17 ROUTE/ASSEMBLE, 22 value-rule and 10 generator sites. Hand-written: 54, among them 19 for S-6 (join, filter, expect, both status branches, map-collision, fixture qualification, empty-table records, the SourceRef run, contribution checks in ROUTE and ASSEMBLE, the empty-table conflict exception, ledger lock, thread lock, chaining, chain links, sizes, the anchor, unique input IDs) |
| run2, evidence | P01 rules and reference unchanged; 160/160 S-2 cases; 45/45 SORT cases; 70/70 round trips |
| run3–run5 | **167 tests** OK on the venv, system and free-threaded CPython 3.15.2 (0 skipped: the junction test ran) |
| run6 | 5 fresh processes, 5 × 167 OK; also OK with `-W error::ResourceWarning` |

Full regression of all components: see the archive's `TEST_RESULTS.csv`.

### 13.3 Findings and interpretations, for review

| ID | Finding | What I did |
|---|---|---|
| **F-24** | ROUTE must know that its source is a published output (X.V1) | ROUTE takes a **`LoadedSection`**: a verified, ledger-recorded output section written by an invocation. Its SHA-256 and run go into every SourceRef |
| **F-25** | §G.4.4.13 orders STORE as "WriterContext check; path exists → section-exists; publish; …". To make SS-1 hold before anything permanent exists, and E-S13/E-S14 possible at all | the section is taken **from the output document** (schema and bundle) and the writer from the Invocation. The normalization check runs **before** anything is written. The ledger lock is taken **before** the temp and the link and held until the entry is committed. `os.link` is the only existence guard, because a separate pre-check was an equivalent duplicate (13.4) |
| **F-26** | the normalization check compares what? | **payloads**, as S.V2 defines: TAG → SORT must reproduce the canonical bytes of the payload. The stored bytes are exactly the verified output document, **provenance included**. SORT does not regenerate the envelope |
| **F-27** | SS-4's middle state `ledger-recorded` | an entry is written only after every check passes (normalization, publication, temp SHA, link, read-back), so a recorded entry whose bytes verify **is** accepted. `state()` reports absent, file-created, accepted or modified |
| **F-28** | contribution labels | `fixture`, or `edge:run`, so one edge can contribute once per producing run (fixture M and its twin through E-Q). A plan entry may name the edge (any run) or `edge:run` |
| **F-29** | the per-contribution authorization obligation (F-19) | ASSEMBLE checks each contribution's writer, plan, stage and section, then **re-runs the contribution-level SORT on every contribution**, so producers and record rules hold even for a Contribution object that did not come from ROUTE |
| **F-30** | §G.4.4.4 does not order a status step's two failures | a value that is neither ok nor blocked (routing-error) is reported before blocked values |
| **F-31** | STORE failure codes not named in §G.4.4.13 | `publication-refused` (INFRA-02's `PublicationRefused`, no verified output, or published bytes that are not the sealed ones) and `ruleset-not-approved` on LOAD (a section stored under other rules) |
| **F-32** | interruption tests need a process death without cleanup | `SectionStore(root, crash_at=…)` raises a `BaseException` at the named boundary. It is a test-only fault injection; in normal use `crash_at` is None |
| **F-33** | concurrent writers | within one process, a thread lock serializes the writers of one SectionStore. Across store objects or processes, the `ledger/.lock` file refuses (`ledger-busy`), never breaking an existing lock |

**Still open (unchanged):**
- the StagePlan binding (`to_command` and `to_stage` come from the trusted caller until PROJECT-10);
- planned-stage coverage at the P10 boundary;
- S.V1 on approved later-project rule sets, and S.V2 on fixture M;
- the trusted head digest's home (the MachineReport and backups) belongs to PROJECT-10 and the backup step.

### 13.4 Failures and corrections (each failing run saved under its own name, as now required)

1. **The first S-6 test run** (`run0_s6_tests_first_run_1_failure_1_error.txt`): two mistakes **in my tests**.
   - The `routed` helper stored the producer section on every call, so a second use was **correctly refused by STORE as `section-exists`**. The helper now stores each run once per store.
   - My expected contributor order followed the plan; ASSEMBLE orders contributors by label (deterministic). The expectation was corrected.
2. **My first map-collision test** was muddled (dead code, a roundabout construction). It was rewritten before any mutation run, as a clear pair: keyed by row → ambiguous; keyed by lattice → routed.
3. **The first S-6 mutation run: 329 mutants, 17 survived** (`run0_s6_mutation_first_run_17_survived`). For each, a test was added, or a redundant check removed:
   - **Tests added** (`Hardening`, `AssembleHardening`): a link or junction in the section path; a renamed entry; a wrong previous hash; a wrong size; a wrong entry path; read-back failures of the temp, the final file and the entry (by an injected bad read); an unknown rule set for an input; an output in a schema no approved rule set has; a run without verified output; bad stage and machine-run IDs; the same contribution twice; a contribution whose writer is not a writer of the section (also asserting the refusal's reason).
   - **Redundant check removed:** `store_input`'s own writer-kind check duplicated `_validated`.
4. **Before the second run, another redundant check was removed:** STORE's `if final.exists()` pre-check duplicated `os.link`'s refusal.
5. **The hardening test's first run** (`run0_s6_tests_hardening_1_failure.txt`): my "temp read-back" case failed, because for an output section the temporary file is first read for its sealed SHA-256 comparison. **The store correctly reported `publication-refused`.** The plain temp read-back check is reached through `store_input`, and the test now covers both paths.
6. **The second mutation run: 328 mutants, 1 survived** (`run0_s6_mutation_second_run_1_survived`): `_ruleset_of`'s refusal duplicated `_validated`'s, with the same code. They were merged into one check.
7. **The third run: 327/327 caught.**
8. **Three shell heredocs failed to parse** during S-6. They changed nothing, which I checked each time, and the edits were made through script files.
9. Two saved failing test runs contained private paths in their tracebacks; they were scrubbed to `<home>` before archiving.

### 13.5 Limitations

- The rule sets RA–RD are **test-only**; no later project is claimed to have passed its acceptance requirements.
- The store detects alteration; it does not prevent a person or a program with file access from changing or deleting files.
- Crash durability depends on the filesystem and operating system.
- Interruptions are simulated within one process (a `BaseException`), not by killing a process.
- Concurrency across real processes is represented by two store objects in two threads; the `.lock` file is the cross-process guard.
- **The 327-mutant run is Claude's execution.**

## 14. Round 2 of S-6: corrections N-1 … N-5, and the plug-in container (the Author's direction)

**ChatGPT's decisions on §13:**
- F-25, F-26, F-30, F-31: accepted;
- F-24: subject to N-1;
- F-27: provided every verification precedes acceptance;
- F-28: provisionally (exact stage and producer-run binding still required);
- F-29: revise per N-2 and N-3;
- F-32: as simulated interruption, not power-loss proof;
- F-33: within its documented scope.

S-1 … S-5 keep their approvals. **S-6 needed corrections N-1 … N-5.**

### 14.1 One binding principle, not five mechanisms

All five findings had one cause: **a step trusted an object handed over by the previous step.** The correction is one rule: **each step re-derives what it uses from bytes it verifies itself.**

| Step | Before | Now |
|---|---|---|
| ROUTE | accepted a `LoadedSection` object | takes the producer section's **address** (instance) and the store, and **LOADs and verifies it itself**: chain, entry, SHA-256 and size, rule digest, canonical decode, entry metadata, the trusted head if given (N-1) |
| ASSEMBLE | accepted Contribution objects | takes an **`AssemblyPlan`**: `EdgeSource` addresses and `FixtureSource` bytes with their trusted SHA-256. It **builds every contribution itself**: ROUTE for edges; for fixtures, bytes that must hash to their trusted digest (`fixture-mismatch`). Scalars are re-derived like rows (N-2) |
| STORE (inputs) | `store_input(any bytes, any writer, any stage)` | **removed.** `store_request(approved, plan, machine_run)` runs ASSEMBLE itself and stores exactly the request it produced, for exactly the plan's stage. Output bundles are refused; failed assemblies are `assembly-refused` (N-3, N-5) |
| LOAD | trusted the entry's metadata | `entry_problem`: the fields each writer kind must have, and no others. An output's instance is its run_id; an input's is `in-<random>`. Assembled contributors: two or more, numbered, complete, consistent, and **`contributors_sha256` recomputed**. With `approved`, the section's role must match its writer kind. Inconsistency → `ledger-mismatch` (N-4, N-5) |
| X.V1–X.V4 | not exercised | `verify_sources` checks every SourceRef of a request against the store, and `LOAD(…, verify_sources=True)` runs it for input sections (`source-mismatch`): X.V1 (the run's recorded published output, its SHA-256, or a trusted fixture), X.V2 (the table and exactly one row), X.V3 (every value copied by an approved edge map equals the source), X.V4 (typed key parts) |

**The distinctions ChatGPT asked to keep:**

| Distinction | Shown by |
|---|---|
| writer authorization | the WriterContext checks |
| object identity | addresses, never objects |
| byte integrity | SHA-256, ledger, anchor |
| source provenance | SourceRefs |
| copied-value equality | X.V3 |
| destination binding | the plan's ruleset, bundle and stage; the stored entry |

### 14.2 Each finding, reproduced

| ID | ChatGPT's reproduction | Now | Test (`test_s6.py`) |
|---|---|---|---|
| N-1 | LoadedSection with replaced bytes → routed width 99 | the old call form is gone (`TypeError`). Changed stored bytes → routing-error `section-modified`. A consistent unanchored ledger rewrite is routed (the stated limit), and refused with the trusted head | `RouteBinding` (4 tests) |
| N-2 | the E-PD record's `total` changed to 999 → sorted with 999 | changing a returned contribution changes nothing: the next ASSEMBLE rebuilds it (total 32). Changed producer bytes → not-run (`section-modified`). Fixture bytes that do not hash to their trusted digest → `fixture-mismatch` | `AssembleBinding` (3 tests) |
| N-3 | changed assembled bytes stored under another stage | no such entry point: `store_request` stores exactly what it assembled, for the plan's stage; `test_there_is_no_way_to_store_arbitrary_input_bytes` | `StoreRequest` (8 tests) |
| N-4 | `contributors_sha256` zeroed, chain rewritten, LOAD accepted | `ledger-mismatch`; and incomplete, inconsistent, renumbered or single contributors are refused too | `LedgerMetadata` (8 tests) |
| N-5 | an output document stored through `store_input` with an invocation context | `store_request` refuses output bundles. LOAD refuses an output section recorded with an input writer, and the reverse | `StoreRequest.test_n5_…`, `LedgerMetadata.test_n5_…` |
| X.V | — | X.V1 (wrong SHA, unknown run, an untrusted fixture), X.V2 (unknown table, no row), X.V3 (a changed copied value), X.V4 (wrong key names); on LOAD, a changed request whose ledger was rewritten consistently passes without the check and is refused with it (`source-mismatch`) | `SourceRules` (6 tests), `LedgerMetadata.test_verify_sources_on_load` |

### 14.3 The plug-in container (the Author's direction)

The Author asked whether enough is known about the rows and columns of every part to finish the sorter, and proposed a variable-size container that plugs into a finished sorter. **Answer, with evidence (`CONTAINER.md`):**

1. **The architecture already has this shape.** The container is the rule document plus its approved reference. The permanent sorter is the code. The plug-in contract (approve → generate → use → reshape) is written out in CONTAINER.md §1.
2. **The sorter's code holds no knowledge of a particular machine.** `test_container_boundary` reads every sorter module with `ast` (documentation excluded) and refuses project identifiers, mathematical table, column and concept names, musical and journey concepts, fixture identities and test-container names.
   - The first scan found 16 hits (`run0_container_boundary_first_scan.txt`), all general uses: a dependency-graph *cycle* (12), a literal that *fits* a type (3), and Python's `str.partition` (4; 19 lines in all, the same text counted per module).
   - They are allowed **by name, with reasons**, so any new occurrence fails, and a test removes any allowance that no longer exists.
   - A control test shows the scan does find machine knowledge in the test containers.
3. **One unchanged sorter, nine containers.** `test_containers` runs them with the sorter fingerprint taken before and after (final: `454ee558…9db7`) (`evidence/sorter_fingerprint.csv`, 10 modules). The containers are:
   - the approved PROJECT-01, PROJECT-01 expanded, and PROJECT-01 reduced to `count`;
   - fitting and journeys;
   - a library and measurements, **unrelated to the machine**;
   - routing and ownership.

   For each: a valid payload round-trips, a broken one is rejected exactly, and random valid payloads of every bundle pass the generated schemas. Seven invalid containers are refused, and so is a valid container under another digest.
4. **What is known and what is not:** CONTAINER.md §3 and `evidence/container_requirements.csv` (21 requirements).
   - **Known gap CR-07, conditional bundle fields.** P03 `union` and `cycle_check`, and P07 `prefix`, `episode`, `terminal_steps` and `chains`, exist only in some outcomes. A bundle field can only be required or optional, so the rule would be lost. This is a general sorter capability. **It is proposed (`S.T.FieldConditionRule`, CONTAINER.md §4) and not implemented, pending agreement.**
   - **Genuinely unknown CR-19:** structures §G.5 does not foresee. Only building PROJECT-02 … 10 can show them. The demonstration shows that new tables, columns, keys, relationships and edges need no sorter change; a new *kind* of rule would.

### 14.4 Results (round 2)

| Run | Result |
|---|---|
| run0 (kept) | `run0_s6_round2_tests_first_run.txt`, `run0_container_boundary_first_scan.txt`, `run0_containers_first_run.txt`, `run0_containers_second_run.txt`, `run0_s6_round2_mutation_first_run_2_survived.txt/.csv` (14.5) |
| run1, mutation | unmodified copy passes; **354/354 caught** (Claude's execution). New controls: every reason of `entry_problem` (10), every X.V problem of `verify_sources` (8), fixture bytes not checked, the contributor digest not recomputed, role and writer kind not compared, `store_request` accepting outputs, ROUTE not passing the trusted head; plus all generated STORE/LOAD and ROUTE/ASSEMBLE sites |
| run2, evidence | P01 rules and reference unchanged; 160/160 S-2 cases; 45/45 SORT cases; 70/70 round trips; `sorter_fingerprint.csv` (10 modules, `454ee558…9db7`); `container_requirements.csv` (21 rows) |
| run3–run5 | **197 tests** OK on the venv, system and free-threaded CPython 3.15.2 |
| run6 | 5 fresh processes, 5 × 197 OK; also OK with `-W error::ResourceWarning` |

Full regression of all components: see the archive's `TEST_RESULTS.csv`.

*Order of the final runs, stated exactly:* the mutation run and runs 3–6 used the code with fingerprint `3095b487…118b`. After them, only the **docstring** of `store.py` was corrected (it still described the removed `store_input`), which gives `454ee558…9db7`. All five suites were run again after that change (the archive's `TEST_RESULTS.csv`: sorter 197 passed).

### 14.5 Failures and corrections in round 2 (each failing run saved under its own name)

1. `run0_s6_round2_tests_first_run.txt`: an import error. The package still exported the removed `fixture_contribution`. The exports were corrected.
2. `run0_container_boundary_first_scan.txt`: 16 scan hits, all reviewed as general uses and allowed by name with reasons (14.3).
3. `run0_containers_first_run.txt`: 2 errors **in my test data**. My "broken" payloads broke per-field rules, which TAG correctly refuses before SORT. The broken cases were changed to table-level faults (a repeated row).
4. `run0_containers_second_run.txt`: 1 failure. My expectation for two rows with one key was `conflict`; the sorter also correctly reported `duplicate`, because the rows agree on one column. The expectation was extended.
5. **Two heredoc edits broke escapes in `make_evidence.py` and `mutation_check.py`** (a written `\n` became a real line break). They were found at once (syntax errors) and repaired with the Edit tool. Several other heredocs failed to parse and changed nothing; long edits now go through script files.
6. **The first round-2 mutation run: 355 mutants, 2 survived** (`run0_s6_round2_mutation_first_run_2_survived`).
   - **ROUTE's own "is this an output section" check had become an equivalent duplicate** of the N-5 role check in LOAD (an edge's producer bundle is always an output bundle, S.K8). It was removed.
   - **A real test gap:** `verify_sources` had no test in which the source section is changed after the request was built. `test_x_v1_a_source_section_changed_after_assembly` was added.
   - Rerun: **354/354 caught.**
7. Saved failing test outputs with private paths in their tracebacks were scrubbed to `<home>` before archiving.

### 14.6 Limitations and open points

- The rule sets RA–RD and the demonstration containers (except PROJECT-01) are **test-only**.
- **CR-07 (conditional bundle fields) is open** until the Author and ChatGPT decide on the proposal in CONTAINER.md §4.
- **CR-19 (structures §G.5 does not foresee) can only be settled by building the later projects.**
- An unanchored ledger can be rewritten consistently. Then only the trusted head, or X.V3 for copied values, detects it; tests show both.
- Simulated interruptions are not power-loss proof.

## 15. V-1, V-2, CR-07 and S-7: the final checkpoint of the general sorter

**ChatGPT's decisions on §14:**
- N-1 … N-5: accepted.
- The container separation: accepted. The AST scan is supporting evidence; the behavioural demonstrations are kept.
- CR-01 … CR-21: accepted within their limits.
- **CR-07: approved in principle.**
- S-6 final acceptance is pending V-1 and V-2.
- S-7 is to be the final checkpoint of the general sorter.

The Author authorized CR-07, V-1, V-2 and S-7, stopping for review before anything is published.

### 15.1 What was built

| Item | Files | Summary |
|---|---|---|
| **V-1** | `router.py` `verify_sources` | an upstream SourceRef is a claimed routed copy. Without an approved edge into this bundle that copies with that role, from that producer bundle and source table, into the derived table, it is an `X.V3` problem ("the claimed copy cannot be verified") |
| **V-2** | `router.py`, `store.py` | `verify_sources` returns a `SourceVerification(problems, identity_only)`. Fixture rows are verified against the fixture's actual bytes (table, typed key, row, same-table copied values); without the bytes they are **identity-only**, and the result is never called complete. LOAD reports `sources = complete / fixture-identity-only` |
| **CR-07** | `bootstrap.py` (rule language **1.1.0**), `checker.py`, `generator.py`, `sorter.py` | `FieldConditionRule` and `ArchFieldCondition`; presence `conditional`; scalar or singleton-table ENUM/BOOL controllers; chained conditions; request-level enforcement; 7 S.K6 codes and 1 S.K10 conformity code (INTERFACE §12) |
| **S-7** | `meta.py` | the meta rule set, generated from the bootstrap schema; `to_meta` / `from_meta`; S.V10 (INTERFACE §14) |

### 15.2 Traceability

| Requirement (ChatGPT) | Evidence |
|---|---|
| V-1: an unrecognized role is not a verified copy | `test_s6.SourceRulesV.test_v1_an_unrecognized_role_is_not_a_verified_copy` (your exact reproduction → `X.V3`); `…test_v1_the_copy_must_come_from_the_edges_producer`; `…test_v1_the_copy_must_come_from_that_edges_producer_bundle` (an approved variant where E-PA copies from RB: the same payload fails there and verifies under the genuine rules); `…test_the_derived_row_must_be_in_the_request` |
| V-2: a permitted digest does not prove a row | `…test_v2_a_permitted_digest_is_identity_only` (your exact reproduction → no problems but `identity_only`, `complete` false); `…test_v2_fixture_rows_verified_against_the_fixture_bytes` (complete, then a changed copied value → `X.V3`); `…test_v2_fixture_table_key_and_row` (`X.V2`, `X.V4`, `X.V2`); `…test_v2_fixture_bytes_must_hash_to_their_digest`; `…test_v2_on_load` (an untrusted fixture → `source-mismatch`; with its bytes → `complete`; not verified → `None`) |
| CR-07 cases 1–4, 6, 9 | `test_cr07.Cases`: required present/missing, forbidden absent/present, present-empty versus absent, round trips (each accepted case asserts SORT(TAG(p)) = normalize(p)); plus chained conditions, scalar controllers and scalar fields |
| CR-07 case 5: missing or ambiguous controller | `test_5_missing_or_ambiguous_controller`: an absent controlling table (`cardinality` + `condition`), two controlling rows (`cardinality` + `condition`), a missing scalar controller (`cardinality` + `condition`); and no cascade from a rejected controller value |
| CR-07 cases 7, 8: invalid controller type; cycles | `test_checker`: `bad-controller-type`, `field-condition-cycle`, plus `unknown-controller` (4 ways), `controller-not-singleton`, `bad-controller-value` (2), `not-conditional-field` (2), `missing-field-condition`; `test_conformity`: `field-condition-mismatch`, and a conditional field the architecture has as optional |
| CR-07 case 10: ROUTE/ASSEMBLE | `test_cr07.RouteAndAssemble` (a real run through INFRA-02, stored and loaded): the edge alone is a valid contribution; mode with + routed → sorted (4 lattices); mode without + routed → `condition`; mode with, no edge → `condition`; mode without, no edge → sorted; stored through its plan |
| S-7 / S.V10 | `test_meta.SelfDescription`: the meta rule set passes S.OP.CHECK; **every rule document of the tests round-trips through the sorter (16 documents, including the meta rule set itself)**; empty literal lists come back. `AgreesWithTheChecker`: a repeated row, and orphan columns, writers and maps, found by the meta SORT and by S.K1 alike. `NotTheTrustedPath` |
| the container separation kept | `test_container_boundary` (now 11 modules, `meta.py` included; 2 new reviewed allowances for the S.K6 dependency cycle); `test_containers` (9 containers on one unchanged sorter) |

### 15.3 Results

| Run | Result |
|---|---|
| run0 (kept) | `run0_cr07_tests_first_run.txt`, `run0_s7_mutation_first_run_1_survived.txt/.csv` (15.4) |
| run1, mutation | unmodified copy passes; **383/383 caught** (Claude's execution). The 314 generated mutants include every new S.K6/S.K10 finding site, every CR-07 rejection site in SORT and every X.V problem site, and `check_field_conditions` removed from CHECKS. The 69 hand-written ones include 4 for CR-07 (the chained case, a rejected controller judged anyway, empty treated as absent, conditional fields required by the schema), 3 for V-1/V-2 (the producer bundle not compared, fixture bytes trusted without their digest, identity-only reported as complete) and 4 for the meta rule set (every column required, no foreign keys, literals not flattened, empty literal lists not restored) |
| run2, evidence | P01 rules and reference re-encoded in rule language 1.1.0 (the same rows, plus an empty `field_conditions` table); **174/174** S-2 negative cases; 45/45 SORT cases; 70/70 round trips; `sorter_fingerprint.csv`: **11 modules, `0c852136…1843`**; `container_requirements.csv` (21 rows) |
| run3–run5 | **238 tests** OK on the venv, system and free-threaded CPython 3.15.2 |
| run6 | 5 fresh processes, 5 × 238 OK; also OK with `-W error::ResourceWarning` |

No code changed after these runs (only Markdown documents), so the fingerprint above is the tested one. Full regression of all components: see the archive's `TEST_RESULTS.csv`.

### 15.4 Failures and corrections (each failing run saved under its own name)

1. `run0_cr07_tests_first_run.txt`: 1 error **in my test**. TAG first checks a payload against the generated schema, where `outcome` is required, so it correctly refused my "controller missing" payload before SORT. That case now tags its records directly.
2. A checker case of mine was wrongly built: my cycle went through `steps.level`, a NAT column, so the checker also correctly reported `bad-controller-type`. The cycle is now a BOOL field controlling itself. No run was saved; it was seen in the test output and corrected before any other run.
3. The boundary scan caught the two new uses of "cycle" (the S.K6 dependency-cycle code and its reason). They were allowed by name, with reasons, like the earlier ones.
4. **My first `from_meta`** would have lost an empty literal list (a status step with `blocked_values: []`). This was found on reading, before any test: the lists a step has are fixed by its operation (S.K8), and `from_meta` now restores them that way. `test_literal_lists_including_empty_ones` covers it.
5. `run0_s7_mutation_first_run_1_survived`: 383 mutants, 1 survived. `verify_sources` had no test with a SourceRef whose derived row is missing from the request. `test_the_derived_row_must_be_in_the_request` was added.

### 15.5 The final checkpoint of the general sorter (S-7)

- **Frozen for rule language 1.1.0, fingerprint `0c852136…1843`** (CONTAINER.md §5). Reshaping a supported container needs no sorter change. A genuinely new kind of rule is a separately reviewed, versioned capability.
- **Remaining genuinely unknown:** CR-19 (structures §G.5 does not foresee).
- **Open obligations, unchanged** (outside the sorter, or for later projects):
  - the StagePlan binding and planned-stage coverage (PROJECT-10);
  - the trusted head's home (PROJECT-10 and the backups);
  - S.V1 and the fixture-M S.V2 on approved later-project rule sets;
  - each later project's reviewed container, including any status columns for combined conditions.
- **README:** §G.4.4.2 should gain FieldConditionRule and rule language 1.1.0, and F-10's wording fix is still due. That needs an authorized documentation update after this review.

## 16. V-3: fixture sources are validated by the existing SORT (after ChatGPT's final-checkpoint review)

**ChatGPT's decisions on §15:**
- S-1 … S-5: approvals retained.
- **CR-07, rule language 1.1.0, S-7 and the container separation: accepted.** No further rule-language capability is requested.
- S-6: pending one localized correction, V-3.

**V-3 (ChatGPT's reproduction).**
- **The defect:** F0 was given a second `Lattice.width` record for row2.G (99, inserted before the original 2) and supplied with its genuine SHA-256. `verify_sources` reported **complete**. It had read the fixture's cells into a dictionary, so the later cell silently replaced the earlier one: a weaker, parallel sorting of the fixture.
- **The correction (`router._fixture_rejections`):** before a fixture is read, it passes the **existing contribution-level SORT**, with its fixture WriterContext. That covers tags, typed keys, values and units, and refuses a duplicate or conflicting cell and a repeated row. It still allows partial fixtures. A fixture that fails is an `X.V2` problem ("not a valid, unambiguous document of its rules: …"), never complete. Only a fixture that passes is read. No new validation logic was written.

**Tests** (`test_s6.SourceRulesV`):
- your exact reproduction (99 before 2) → `X.V2`, conflict, not complete;
- the reversed order (99 after 2) → `X.V2`;
- an identical repeated cell → `X.V2`, duplicate;
- a repeated row declaration → `X.V2`;
- a genuine fixture, and a **partial** one (width only), still verify completely.

**Results:**

| Run | Result |
|---|---|
| run1, mutation | unmodified copy passes; **385/385 caught** (Claude's execution). The targeted mutant "fixtures read without the contribution-level SORT" is caught by 4 tests, and the new `X.V2` site by 4 |
| run2, evidence | 174/174 S-2 cases; 45/45 SORT cases; 70/70 round trips; **sorter fingerprint `c03fbc4ed81de6e9f914014f16212bbca8d0d518730491970e97cb0743e17e18`** (11 modules) |
| run3–run5 | **243 tests** OK on the venv, system and free-threaded CPython 3.15.2 |
| run6 | 5 fresh processes, 5 × 243 OK; also OK with `-W error::ResourceWarning` |

No code changed after these runs (only Markdown documents). The V-3 tests passed on their first run, so no failing run was produced in this round.

**The accepted general sorter, if V-3 is accepted:** rule language 1.1.0, fingerprint `c03fbc4ed81de6e9f914014f16212bbca8d0d518730491970e97cb0743e17e18`.

**Then (subject to the Author's authorization):**
1. Freeze it, recording this fingerprint.
2. Update the README (§G.4.4.2 FieldConditionRule and rule language 1.1.0; F-10's wording; the approved documentation corrections).
3. Publish.
4. Proceed to PROJECT-01 1.1.0 with the approved sorter and the PROJECT-01 container.

PROJECT-02 is not begun.

## 17. Full approval and the freeze

**ChatGPT's decision on §16 (archive `22ac6218…8820`): FULL APPROVAL.**
- S-1 … S-7, CR-07, V-3 and the variable-size plug-in container architecture are accepted.
- No further correction round and no further rule-language capability are requested.
- **ChatGPT's independent checks:**
  - a Linux regression: 405 tests, 402 passed, 3 skipped, 0 failures, 0 files modified;
  - the V-3 mutant run independently: 4 expected failures, 1 positive pass;
  - all 11 module fingerprints recomputed.

**The freeze (authorized by the Author, 2026-11-28):**
- The sorter is frozen at `c03fbc4ed81de6e9f914014f16212bbca8d0d518730491970e97cb0743e17e18`, rule language 1.1.0.
- The package version string stays `0.7.0`. It is inside the fingerprinted code, and changing it would change the approved fingerprint.
- No sorter code changed in this step.
- The README was updated: the F.0 sequence, the component table, §G.4.4 status, FieldConditionRule in §G.4.4.2, the F-10 wording in §G.4.4.12, and the new §G.4.4.14 (freeze, boundary, accepted readings, results, limits, obligations). The mathematical study and the approved architecture are unchanged.

**Next (each subject to the Author's authorization):**
1. ChatGPT verifies this documentation archive.
2. Publish.
3. PROJECT-01 1.1.0, with the sorter fingerprint recorded before and after.

**ChatGPT's documentation review (archive `df4ae1df…3cc4`):**
- Accepted: the freeze is confirmed, the package version **0.7.0 is retained**, and rule language 1.1.0 is accepted.
- Four clarifications, made without changing code, tests or rule language:
  - (A) INTERFACE no longer says 1.0.0;
  - (B) the README's [A] is stated as the state of the publication commit, and [R] applies before it;
  - (C) the F-19 … F-21 row distinguishes a claimed typed source identity from verification against the actual source documents;
  - (D) CONTAINER CR-05 records the accepted S-6 verification and its identity-only and ledger-head limits.

## 18. Line-ending normalization (a reproducibility correction)

**Found while verifying the staged files for publication (Claude).**
- `sorter_fingerprint()` hashes raw bytes.
- In the Windows working tree, 10 of the 11 modules had CRLF line endings and `meta.py` had LF. The approved `c03fbc4ed81de6e9f914014f16212bbca8d0d518730491970e97cb0743e17e18` was computed over those bytes, and ChatGPT reproduced it from the archive.
- Git (`core.autocrlf=true`) stores LF, so the commit and a Linux checkout give `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7`, and a fresh Windows checkout gives `a585cae4…5b08`.
- Publication was paused, with nothing committed.

**ChatGPT's decision:**
- Approve the correction. Raw-byte fingerprinting is retained, and `sorter_fingerprint()` is not changed.
- ChatGPT independently reproduced all three fingerprints and confirmed that the eleven syntax trees are identical.
- In a disposable Linux repository, it reproduced `e24a99c1…5dd7` under `core.autocrlf` true, false and input.

**The correction (authorized by the Author; no Python logic, test, rule language or algorithm change):**
- The 10 CRLF modules were converted to LF. `meta.py` was left unchanged.
- A repository-root `.gitattributes` now holds `machine_sorter/*.py text eol=lf`.
- The README (§G.4.4.14 and the component table), CONTAINER §5 and INTERFACE now carry `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7`, with `c03fbc4ed81de6e9f914014f16212bbca8d0d518730491970e97cb0743e17e18` kept as the historical approved form.
- Package version 0.7.0 and rule language 1.1.0 are retained.

**Verification:** `evidence/run7_line_endings.txt`.

**Verification** (`evidence/run7_line_endings.txt`):
- **Each module against the approved archive `3af4d499…30f7`:** 10 are CRLF → LF only (no CR remains) and `meta.py` is unchanged. All 11 syntax trees are equal.
- **The fingerprint, `e24a99c1…5dd7` in every form:**
  - the working tree;
  - the staged blobs of the main repository;
  - an isolated test commit;
  - fresh Windows checkouts of it with `core.autocrlf` true, false and input.
- **The review archive's modules:** checked after it is built (see the message to ChatGPT).

**Failure (kept):** `run0_line_endings_first_run_clone_folder_existed.txt`. The first verification script could not delete a scratch Git folder from a previous run (Windows read-only objects), so `git clone` refused. The rerun uses a new, timestamped folder. It produced no fingerprint result.

**Also regenerated:** `container_requirements.csv` is generated from CONTAINER.md §3. It had not been regenerated after clarification D and the CR-07 status update, so it was stale. It now matches.
