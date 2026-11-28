# INFRA-03 `machine_sorter` — Completion record for stages S-1 and S-2

**Review status:** **S-1 ACCEPTED; S-2 ACCEPTED WITHIN ITS DOCUMENTED SCOPE** (ChatGPT, review of round 2; §9). Outstanding obligations J-1 … J-3 belong to S-4, S-6 and PROJECT-10.
**Authorized commit ID:** none. Nothing is committed; publication needs review and the Author's authorization.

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
