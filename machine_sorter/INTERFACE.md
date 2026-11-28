# INFRA-03 — Interface: `machine_sorter` (stages S-1 … S-7)

**Package version:** 0.7.0, **retained** for the frozen sorter (ChatGPT's decision: the version string is inside the fingerprinted code and is not changed for a cosmetic label). **Rule language 1.1.0.** The implementation's identity is its combined SHA-256 (README §G.4.4.14).
**Status:** **all stages S-1 … S-7 accepted; the sorter is frozen** at fingerprint `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7` (LF bytes; historically approved as `c03fbc4e…7e18` over mixed line endings), rule language 1.1.0 (README §G.4.4.14; COMPLETION_RECORD §17–§18). S-1 … S-5 published (`de24c4c`, `85fb3a1`); S-6, S-7 and the freeze await publication.
**Authority:** README §G.4.4 (approved architecture revision 9). Python standard library and INFRA-01; INFRA-02 for the section store (its `Runner.publish`, unchanged, and its path rules).

## 1. Bootstrap schema (S-1, §G.4.4.2)

`machine_sorter.bootstrap.REGISTRY` is the fixed, hand-written registry **`machine-sorter.rules` 1.0.0**. It depends only on `machine_exchange` (a test checks the imports), never on the checker, the generator or the sorter.

| Payload type | Fields (each a list of rows) |
|---|---|
| `RuleDocument` (the rules under review) | `rulesets` RuleSet · `commands` Command · `tables` TableRule · `columns` ColumnRule · `foreign_keys` ForeignKeyRule · `conditions` ConditionRule · `relations` RelationRule · `bundles` BundleRule · `sections` SectionRule · `section_writers` SectionWriter · `edges` Edge · `edge_steps` EdgeStep · `edge_maps` EdgeMap |
| `ArchitectureReference` (the **approved contract**, trusted input) | `scope` ArchScope · `tables` ArchTable · `columns` ArchColumn · `foreign_keys` ArchForeignKey · `conditions` ArchCondition · `relations` ArchRelation · `commands` ArchCommand · `bundle_fields` ArchBundleField · `operations` ArchOperation |

**Approved-contract rows** (round 2, after the S-2 review):

| Table | One row = | Columns |
|---|---|---|
| ArchScope | one command that **must** be present in the document | `component`, `command` PK · `ruleset_id` |
| ArchTable | one approved table | `architecture_id` PK · `key_columns` (ordered) |
| ArchColumn | one approved column | (`architecture_id`, `column`) PK · `column_type` · `list_item_type` (O) · `unit` · `presence` · `enum_values` (O) · `constraints` |
| ArchForeignKey | one approved relationship | `fk_id` PK · `architecture_id` · `columns` · `target_architecture_id` · `target_columns` · `presence` · `scope` |
| ArchCondition | one approved conditional presence | (`architecture_id`, `column`) PK · `when_column` · `when_values` |
| ArchRelation | one approved comparison | (`architecture_id`, `relation_id`) PK · `left` · `op` · `right` |
| ArchCommand | one approved command | (`component`, `command`) PK · `request_bundle` · `result_bundle` |
| ArchBundleField | one approved request or result field | (`component`, `bundle`, `field`) PK · `field_kind` · `architecture_id` (C: table) · `scalar_type`, `scalar_list_item_type`, `scalar_enum_values`, `scalar_unit` (C: scalar) · `presence` · `min_rows`, `max_rows` (O) |
| ArchOperation | one operation of one command | (`component`, `command`, `operation_id`) PK |

Differences from the README columns, all accepted by ChatGPT: ColumnRule `type` is written **`column_type`** (F-3); **`Command`** is a rule table (F-4); BundleRule has **`scalar_list_item_type`** and **`scalar_enum_values`** (F-1). Primary keys: `bootstrap.PRIMARY_KEYS`.

## 2. Reading (S.OP.READ)

| Function | Result |
|---|---|
| `read_rules(data, *, require_canonical=False)` | an INFRA-01 `Document` with payload type `RuleDocument` |
| `read_reference(data, *, require_canonical=False)` | an INFRA-01 `Document` with payload type `ArchitectureReference` |
| `encode_rules(payload)`, `encode_reference(payload)` | canonical bytes |
| `explain(data, *, reference=False)` | INFRA-01 problem rows (`[]` if accepted), for `problems_to_csv` |

**READ is structural only:** strict JSON, kinds, required and unknown fields, exact numbers. Any refusal is the INFRA-01 `ExchangeError` subclass, with `.location` set to the JSON path.

## 3. Checking (S.OP.CHECK, S-2, §G.4.4.7)

`check_rules(rules_payload, reference_payload) -> CheckReport`

**Two gates; both must pass.** Every finding carries `gate`:

| Gate | Responsibility | Checks | What it establishes | What it does not establish |
|---|---|---|---|---|
| **structure** | A: internal consistency | K1–K8, and the structural parts of K10 and K11 | the rule document is well-formed and self-consistent, so that the generator and the sorter can use it | that the rules are the approved ones: a consistent document can still describe the wrong architecture (H-2) |
| **conformity** | B: conformity to the approved architecture | K9 all; K10 scope and contracts; K11 operation association (`CONFORMITY_CODES`) | within the reference's **scope**, the document's tables, keys, columns (type, list item type, unit, presence, values, constraints), foreign keys, conditions, relations, commands, request and result fields, and operations **equal** the approved contract | that the reference itself is right: it is trusted input and must be reviewed on its own. Mathematical invariants (category E) stay in each executable |

- `report.passed`: true iff there are no findings in either gate. **Only a passed rule document may be approved.** Its approval is then its exact SHA-256 (configuration, later stages), so an approved rule set cannot change silently afterwards.
- `report.findings`: sorted `Finding(check, code, gate, ruleset, rule_table, key, column, expected, actual, reason)`. `report.by_gate("structure" | "conformity")`.
- `report.checks`: one row per check S.K1–S.K11, with `(check, description, findings, "pass" | "fail")`.
- `findings_csv(report)`, `checks_csv(report)`: UTF-8 CSV, with formula-leading cells neutralized.

**Scope makes partial development possible.** ArchScope lists the commands the document must contain. A document with only PROJECT-01's `count`, checked against the full P01 contract with its scope narrowed to `count`, passes. Each scoped command must be present with its exact contract (`missing-ruleset`, `missing-command`). A command outside the scope is refused (`unscoped-command`). An empty document fails when the scope is non-empty (H-1).

The checker never changes its input, is deterministic, and reports and continues without cascading (orphans are reported once).

**Finding codes** (each has at least one negative test). Conformity codes are in *italics*:

| Check | Codes |
|---|---|
| K1 | duplicate-key · duplicate-rule-id · duplicate-position · orphan-ruleset · orphan-table · orphan-section · orphan-edge · name-collision · ambiguous-ruleset |
| K2 | bad-id · bad-number · bad-version · bad-name (also the reserved type names `KeyPart`, `SourceRef` and the bundle field `sources`, F-14) · bad-type · list-item-mismatch · bad-list-item-type · bad-unit · bad-presence · enum-values-mismatch · bad-enum-values · unknown-constraint · constraint-unsuitable |
| K3 | empty-key · duplicate-key-column · missing-key-column · key-not-required · key-is-list · **key-type** (F-13: a key column must be a type a KeyPart carries; BOOL and KEY key columns are refused, KEY non-key columns are allowed) · is-key-mismatch |
| K4 | bad-enum · bad-columns · unknown-column · unknown-target · target-not-key · arity-mismatch · type-mismatch |
| K5 | unknown-column · not-conditional · unknown-when-column · bad-when-type · bad-when-value · missing-condition · cycle |
| K6 | bad-field-kind · bad-presence · field-kind-columns · table-field-incomplete · unknown-table · table-in-two-fields · min-gt-max · scalar-field-incomplete · bad-scalar-type · bad-scalar-unit · scalar-list-mismatch · scalar-enum-mismatch |
| K7 | bad-op · same-column · unknown-column · not-rational · unit-mismatch |
| K8 | unknown-ruleset · unknown-bundle · from-not-result · to-not-request · bad-op · step-columns · first-not-start · second-start · table-not-in-bundle · table-twice · join-arity · join-type · unknown-reference · bad-cardinality · bad-literal · literal-type · bad-scope · status-overlap · bad-to-kind · map-not-expected · map-columns · map-cardinality · map-bad-destination · map-to-key · map-type · bad-to-key · key-mismatch · unknown-pipeline · uncovered-field · **uncovered-column** · cycle |
| K9 | *duplicate-architecture-id* · *unknown-architecture-id* · *key-mismatch* · *column-mismatch* · *fk-mismatch* · *condition-mismatch* · *relation-mismatch* · *missing-table* |
| K10 | no-commands · mixed-components · *unknown-command* · duplicate-command · unknown-bundle · same-bundle · *unscoped-command* · *missing-ruleset* · *missing-command* · *bundle-mismatch* · *field-missing* · *field-extra* · *field-mismatch* |
| K11 | missing-section · unknown-bundle · shared-section · unknown-command · bad-role · role-mismatch · bad-owner · no-operations · *unknown-operation* · *operation-mismatch* · bad-verification-table · bad-writer-kind · writer-columns · output-writer · output-writer-mismatch · no-writer · input-writer-kind · edge-writer-target · unlisted-edge |

**K8 static coverage** (round 2), for a routed request section without a fixture writer:
- every required field has at least one edge map (`uncovered-field`);
- every **required, non-key** column of a table that edges route into has a cell map from some edge into that section (`uncovered-column`). Key columns come from the key rule; optional and conditional columns may stay absent; maps from several edges count together.

Runtime completeness (actual rows and values) remains the job of ASSEMBLE and SORT, and planned-stage coverage that of S-6 and PROJECT-10.

## 4. Limits (stated, not hidden)

- The conformity gate is only as good as the **approved reference**. The P01 reference is transcribed separately from the P01 rules (literal rows in `tests/fixtures.py`, exported as `evidence/p01_reference_tables/`), and ChatGPT reviewed the transcription. Each new project needs its own reviewed reference.
- Rule-level checks only: no rows of data are sorted yet.
- Not yet built: the meta rule set (S-7), approval configuration, PROJECT-10's StagePlan and any CLI.

## 5. Commands (from the repository root)

```
python -m unittest discover -s machine_sorter/tests -t . -v      (243 tests)
python machine_sorter/evidence/mutation_check.py                  (385 mutants; about 30 minutes, because the
                                                                   S-6 tests run real programs through INFRA-02)
python machine_sorter/evidence/make_evidence.py                   (documents, tables and case results as CSV)
```

## 6. Schema generator (S-3, S.OP.GENERATE)

`generate(rules_payload, ruleset_id) -> GeneratedSchema`, for a **checked** rule document. **No schema is hand-written:** a test shows that renaming a column in the rules renames the generated field.

| Generated | From | Rule |
|---|---|---|
| `registry` (INFRA-01) | RuleSet | name = `schema`, version = `schema_version` |
| one `ObjectSchema` per table | TableRule + ColumnRule | field per column. Kind per §G.1.2: integers → INTEGER, rationals → RATIONAL, BOOL → BOOLEAN, text types → STRING, LIST → ListOf(item kind), KEY → ListOf(KeyPart). **required iff presence = required** (optional and conditional columns are optional fields) |
| one `ObjectSchema` per bundle | BundleRule | table field → ListOf(Obj(table)); scalar field → its kind; required iff presence = required; plus an optional `sources`: ListOf(SourceRef) |
| `KeyPart`, `SourceRef` | §G.1.4 | shared by every registry |
| `tables`, `bundles` | all rule rows | the specifications SORT and TAG use: keys, columns, value rules, FKs, conditions, relations, producers, consumers, sections, writers |

**What `encode`/`decode` check (S.V8), per field:**
- INFRA-01 structure: fields, kinds, required, unknown and `null`;
- the per-value rules of `values.py`: type ranges and formats (NAT ≥ 0, POS ≥ 1, WIDTH > 0, HEIGHT in [0, 1], ID, RUN, SHA, VER), ENUM values, list item types, and the S.C constraints.

Refusals are INFRA-01 `SchemaError`s with the JSON path.

**What they do not check:** primary-key uniqueness, foreign keys, conditional presence, relations, cardinality and writers. These are SORT's job; a test shows such payloads are accepted by the schema. Mathematical invariants are the executables' category E.

`GenerationError`:
- a table named `KeyPart` or `SourceRef`;
- a bundle field named `sources`;
- a key column that a KeyPart cannot carry (BOOL, LIST, KEY);
- a rule set not exactly once in the document, or not of exactly one component.

`field_rows()` lists the generated fields as rows (evidence `s3_generated_fields_project01.csv`).

## 7. Approval and SORT (S-4, S.OP.SORT)

`approve_rules(rule_bytes, reference_bytes, *, trusted_digest, trusted_reference_digest) -> ApprovedRules`, or `NotApproved`.
- Both documents must be **exactly** the trusted ones (SHA-256). That is verified **before the bytes are read**, so untrusted bytes are never parsed.
- The rules must then pass S.OP.CHECK against that reference.

**`ApprovedRules` holds only the trusted bytes and their digests** (L-2): `digest`, `reference_digest`, `rule_bytes`, `reference_bytes`, frozen.
- `verify()` rechecks the bytes against the digests.
- `fresh()` verifies them and **regenerates** the rule payload and schemas, as a `RulesView` for one use.
- `.payload` and `.schemas` return fresh copies.
- SORT and TAG each start from `fresh()`, so changing any object obtained from an `ApprovedRules` cannot change a later SORT or TAG. This protects against ordinary accidental changes, not deliberate tampering with Python's internals.

`WriterContext(kind, ruleset_sha256, …)` is given by the **trusted caller**, never read from records:

| kind | fields | permitted for |
|---|---|---|
| `invocation` | component, command, run_id | an **output** section whose owner and command these are |
| `fixture` | fixture_document_sha256, to_command | an input section with a fixture writer, whose command is `to_command` |
| `edge` | edge_id, from_run, to_command | an input section listing that edge as a writer |
| `assembled` | to_command, contributors | an input section; **every** contributor (fixture or edge) must be permitted on its own |

`to_command` stands for the planned consumer stage's command until PROJECT-10 has its StagePlan.

`sort(approved, tagged_bytes, writer) -> SortResult(rejections, payload, document, placements)`:
- **Steps (§G.4.4.5):**
  1. the rule set and its digest;
  2. INFRA-01 decoding (its errors are raised: the exit-2 path);
  3a. the writer, plus producers and consumers (below);
  3–6. tag, key, value, unit;
  7. duplicate and conflict;
  8. required, condition, relation;
  9. foreign keys (whole tuples; `same-bundle` within the bundle, `upstream` through a SourceRef naming the target table and key, `either` one of these);
  10. fields and cardinality;
  11. the canonical payload and document (rows ordered by typed key, S.V3) and the Placements.
- **Producers and consumers (J-3):** the writer's identity must be among each supplied table's `producers` (for an edge, the producing component; for `assembled`, any contributor). For an input section, the owner must be among each table's `consumers` (`unauthorized-reader`).
- **SourceRef rows** are checked:
  - formats; the `origin` values; `source_run` iff upstream;
  - unique `ref_id` and unique full tuple;
  - the derived row exists in the bundle.

  A record's `source_refs` must name SourceRefs **of its own row**.
- **Rejections** are `S.T.Rejection` rows (`rejections_csv`). **Any rejection → no payload, no document** (S.V6).
- **Codes:** those of §G.4.4.8 plus `unauthorized-reader`.
- **Round-2 rules:**
  - a `record_id` must be an ID (`wrong-type`, L-5);
  - a row is declared once: a second **row record** for the same (table, key) is `duplicate`, while several cells of one row, or a row record plus cells, are one row (L-1);
  - SourceRef KeyParts are checked as rejections (`bad-key`, L-4);
  - an `upstream`/`either` FK target counts only if the SourceRef's source key has the target table's key **column names in order, value kinds and values**. That is a statement about the upstream row, not proof that it exists; the source document is verified at S-6 (L-4);
  - `source_refs` are allowed only on cell and row records (`bad-reference`, L-4).

## 8. TAG (S-5, S.OP.TAG)

- `tag(approved, ruleset_id, payload)` returns a TaggedDocument payload, and `tag_bytes` returns it as canonical bytes. The payload is first validated by the generated schema.
- **Records:**
  - a cell record per present non-key cell;
  - a row record for every row of an all-key table, and for any row with no present non-key cell;
  - a scalar record per present scalar;
  - an empty-table record per present empty table field;
  - nothing for an absent field.
- Units are written when the rule's unit is not `—`. Each SourceRef is attached to the first record of its row.
- TAG is deterministic: rows in canonical order, records numbered r00001, r00002, ….
- `normalize(schema, payload)`:
  - rows ordered by key, and SourceRefs by `ref_id`;
  - an empty `sources` is removed;
  - nothing else changes: list order, scalars, empty tables, absent fields and index columns are kept.
- **S.V2: SORT(TAG(p)) = normalize(p).** For canonical payloads the document is byte-for-byte the payload's.

**Tagged-document schema** `machine-sorter.tagged` 1.0.0 (`tagged.py`, fixed):
- TaggedDocument;
- TaggedRecord, whose list value is `list`: Value rows {int | rat | text | bool} (F-12), and whose **KEY value is `key_value`**: KeyPart rows. That is a column separate from the record's own address `key`, so a KEY value never replaces its destination (L-3). KeyParts are checked as values: an ID column and exactly one of int, rat, text, of the right kind;
- KeyPart and SourceRef.

## 9. ROUTE and ASSEMBLE (S-6a, S-6b; `router.py`), round 2

**One rule for the whole chain (N-1 … N-5): each step re-derives what it uses from bytes it verifies itself; no object handed over by a previous step is trusted.**

`route(approved, edge_id, store, instance_id, *, to_stage, source_fixture=None, trusted_head=None) -> Contribution`
- **The producer section is given by its address,** and ROUTE LOADs it itself with the approved rules: chain, entry and metadata, SHA-256 and size, rule digest, canonical decode, and the trusted head if given. A section object is never accepted; the old form raises `TypeError`. A section that cannot be loaded → `routing-error`, with the LOAD code.
- **Pipelines** (§G.4.4.4): start, join, filter, expect, status; then maps (`same-key`, `from-columns`, `fixture-qualified`; scalars). Also: map-collision, explicit empty tables, SourceRefs (origin upstream: the document's SHA-256 and run, typed source key, role), and the contribution-level SORT.
- **`fixture-qualified`** needs `source_fixture = (fixture_id, fixture_document_sha256)`. Every routed source row must carry a fixture SourceRef to exactly that document.
- **J-1:** a structurally valid rule can select the wrong object, so every real edge is accepted on its own acceptance examples with independently stated expected results.

`AssemblyPlan(ruleset_id, bundle, to_stage, sources, required, optional=())`, with sources of two kinds:
- `EdgeSource(edge_id, instance_id, source_fixture=None)`;
- `FixtureSource(tagged_bytes, trusted_sha256)`, where the digest comes from trusted configuration.

`assemble(approved, store, plan, *, trusted_head=None) -> Assembly`
1. **ASSEMBLE builds every contribution itself:** ROUTE for each edge source; for each fixture source, bytes that must hash to their trusted digest (`fixture-mismatch`).
2. **Authorization:** each contribution must be planned, not repeated, for this section, and its writer must be a writer of the section (`refused`, `unauthorized-writer` / `contribution-conflict`).
3. Any `routing-error` → `not-run`.
4. A missing required source → `waiting`.
5. A blocked required one → `blocked`; a blocked optional one is dropped.
6. The same cell or row from two contributions → `contribution-conflict`.
7. The request-level SORT → `sorted` or `rejected`.

- **J-2:** a fixture writer does not mean a value was supplied.
- `Assembly.writer` is the single contributor's own context (fixture or edge), or `assembled` with every contributor. `Assembly.contributions` is for inspection only: it is never accepted back.

`verify_sources(approved, store, ruleset_id, payload, *, fixture_shas=(), trusted_head=None) -> [(rule, ref_id, reason)]`: the reference rules of §G.1.4 against the store.
- **X.V1:** an upstream source is the recorded published output of its run, with that SHA-256 and loadable; a fixture source is one of the trusted fixtures.
- **X.V2:** the source table, and exactly one row with the source key.
- **X.V3:** every value copied by an approved edge map with the ref's role equals the source value.
- **X.V4:** typed key parts.

## 10. STORE and LOAD (S-6c, S-6d; `store.py`)

`SectionStore(root)`:
- `sections/<ruleset_id>/<bundle>/<instance_id>.json`;
- `ledger/<seq>.json`, an append-only hash chain;
- `ledger/.lock`.

| Operation | Steps | Refusals (`StoreRefused.code`) |
|---|---|---|
| `store_output(approved, runner, result, expected)` | the section is taken **from the document** (its schema and bundle); the writer from the expected **Invocation**; TAG → SORT must reproduce the payload exactly; **under the ledger lock**: `runner.publish(result, <unique temp>, expected=…)` unchanged; temp SHA-256 = the sealed `output_sha256`; `os.link(temp, final)`; remove temp; read back; ledger entry (writer: component, command, run) | `unauthorized-writer` (another program, **or another job of the same program**: E-S13 … E-S15); `normalization-mismatch`; `publication-refused` (INFRA-02 refused, no verified output, or published bytes not the sealed ones); `section-exists` (E-S18; `os.link` is the only guard); `ledger-busy`; `store-unsupported` (no links: fail closed) |
| `store_request(approved, plan, *, machine_run, trusted_head=None)` (round 2, replaces `store_input`) | **only from an AssemblyPlan:** STORE runs ASSEMBLE itself and stores exactly the request it produced, for exactly the plan's stage (N-3); output bundles are refused (N-5); then the same temp, link, read-back and entry steps; instance `in-<128 random bits>` (SS-5); the entry keeps the fixture SHA, the edge and run, or the **contributors** with `contributors_sha256` | `unauthorized-writer` (not an input section; bad stage or machine-run ID); `assembly-refused` (the plan did not sort); and those of STORE above |
| `load(ruleset_id, bundle, instance_id, *, approved=None, trusted_head=None, verify_sources=False)` | (1) the chain from entry 1 to the head; (2) the section's entry, whose **metadata must fit its writer kind** (`entry_problem`: exactly the fields of that kind; an output's instance is its run; an input's is `in-…`; assembled contributors complete, consistent and with a **recomputed `contributors_sha256`**: N-4); (3) the file's SHA-256 and size; (4) the trusted head, if given; then, with `approved`: the rule-set digest, **the section's role against its writer kind** (N-5), a canonical decode, and with `verify_sources` the X.V1–X.V4 checks of an input's SourceRefs. **Never writes** | `ledger-mismatch` (a broken or truncated chain, a head that is not the trusted one, or inconsistent metadata); `section-unrecorded`; `section-modified` (changed or missing); `ruleset-not-approved`; `source-mismatch` |

- `LoadedSection.anchor` is `anchored` (a trusted head was given and matched) or `chain-intact-unanchored`. **Without an anchor, the removal of final entries cannot be detected;** a test shows it.
- `state(…)` gives `absent`, `file-created` (no entry: never used), `accepted` (entry and bytes verify; an entry is written only after every check has passed, so a verified entry *is* accepted) or `modified`.
- `leftovers()` lists untrusted temporary files: they are never used or deleted.
- `entries()` and `head()` give the verified chain.

**Interruption (SS-3).** `SectionStore(root, crash_at=<boundary>)` is a test-only fault injection: a simulated process death with no cleanup, at `before-temp`, `temp-written`, `final-linked`, `temp-removed`, `entry-temp-written` or `entry-linked`. After each one, a restarted store finds a defined state:
- the lock is left, so the next STORE is `ledger-busy` until a person resolves it;
- leftover temps are listed;
- a final file without an entry → `section-unrecorded`;
- an entry linked → accepted;
- earlier sections are unchanged.

## 11. The permanent sorter and its plug-in containers

See **CONTAINER.md**:
- the boundary between the sorter (code) and a container (rule document plus approved reference);
- the plug-in contract;
- the evidence: the boundary scan, and one unchanged sorter on nine containers;
- the investigation of known and unknown requirements (CR-01 … CR-21);
- the one known gap, conditional bundle fields (CR-07), proposed and not implemented.

## 12. Conditional bundle fields (CR-07; rule language 1.1.0)

**The bootstrap schema is now `machine-sorter.rules` 1.1.0.** A new capability is a new version. Documents of 1.0.0 are refused, as INFRA-01 requires exact versions.

`S.T.FieldConditionRule`: (`ruleset_id`, `version`, `bundle`, `field`) PK · `when_field` · `when_column` (O) · `when_values` LIST⟨TEXT⟩. Its reference counterpart is `ArchFieldCondition` (`component`, `bundle`, `field`) PK, with the same columns.

| Item | Rule |
|---|---|
| the controlled field | a BundleRule field of presence **`conditional`** (table or scalar) |
| the controller | `when_field`: a **scalar** field of the bundle (`when_column` absent), or a **table** field with `max_rows` 1 and one of its columns `when_column` |
| its type | ENUM or BOOL. Values are typed members: ENUM values verbatim, BOOL as `true`/`false` |
| true | the field must be **present**. A present empty table is present |
| false | the field must be **absent**: no records, not even an empty table |
| controller missing | refused (`condition`), with one exception, the **chained** case: if the controller is itself a conditional field and is absent, the dependent field must be absent |
| controller ambiguous | a controlling table with other than one row is refused (`condition`; `max_rows` also gives `cardinality`) |
| controller value rejected | no cascade: the condition is not judged |
| cardinality | when present, the field's own `min_rows` and `max_rows` apply |
| where | SORT step 10, at **request level** only. A contribution may lack a controller that another contribution supplies. Generated schemas let conditional fields be absent |

**Checker** (S.K6; conformity S.K10): `not-conditional-field`, `missing-field-condition`, `unknown-controller`, `controller-not-singleton`, `bad-controller-type`, `bad-controller-value`, `field-condition-cycle`, and the conformity code `field-condition-mismatch`.

**Combined conditions** (for example P03 `union`: "M2 exists **and** the cycle start, if given, is shared") are computed by the executable as one status value, which the sorter then checks. No mathematics is in the sorter.

## 13. Source verification report (V-1, V-2)

`verify_sources(approved, store, ruleset_id, payload, *, fixtures=(), fixture_shas=(), trusted_head=None) -> SourceVerification(problems, identity_only)`. Its `.complete` is true only if there are no problems **and** nothing is identity-only.

- **V-1:** an upstream SourceRef is a claimed **routed copy**. It is verified only if an approved edge into this bundle copies with that role, from that producer bundle and source table, into the derived table; otherwise it is an `X.V3` problem ("the claimed copy cannot be verified"). Then every value it copies is compared.
- **V-2:** a fixture SourceRef's digest must be trusted (`X.V1`):
  - **With the fixture's bytes** (`fixtures`: FixtureSource rows that hash to their digest), the fixture is **first validated by the contribution-level SORT** (V-3: tags, typed keys, values, units, and no duplicate or conflicting cell or repeated row; a partial fixture is allowed). A fixture that fails is an `X.V2` problem ("not a valid, unambiguous document"), never complete. Then its table (`X.V2`), typed key (`X.V4`), row (`X.V2`) and same-table copied values (`X.V3`) are verified.
  - **Without them**, the reference is reported in `identity_only`, never as complete.
- `LOAD(…, verify_sources=True, fixtures=…)` raises `source-mismatch` on problems. Otherwise `LoadedSection.sources` is `complete` or `fixture-identity-only`; without `verify_sources` it is `None` (not claimed).

## 14. The meta rule set (S-7, S.V10; `meta.py`)

- `meta_rules()` **generates**, from the bootstrap schema, the ordinary rule set `machine-sorter.meta`:
  - one table per rule table, with its columns (TEXT, INT, BOOL, LIST⟨TEXT⟩; optional as in the bootstrap) and its primary key;
  - **foreign keys** from rule rows to their parents;
  - a `StepLiteral` table for the literal lists of routing steps.
- `to_meta(rules)` and `from_meta(meta)` convert.
- **S.V10:** `from_meta(SORT(TAG(to_meta(r))))` equals `r` with its tables in key order, for every rule document of the tests, including the meta rule set itself.
- Faults of the rule tables' structure (a repeated row; an orphan column, writer or map) are found by the meta SORT as ordinary rejections, in agreement with S.K1.
- **A cross-check, never the trusted path:** rule documents are read only by the bootstrap reader.
