# INFRA-03 — Interface: `machine_sorter` (stages S-1 and S-2)

**Package version:** 0.2.0 (stages S-1 and S-2 only; 1.0.0 when all seven stages are accepted)
**Status:** S-1 accepted; S-2 accepted within its documented scope (ChatGPT). Outstanding obligations J-1 … J-3 (COMPLETION_RECORD §9) belong to S-4, S-6 and PROJECT-10.
**Authority:** README §G.4.4 (approved architecture revision 9). Python standard library and INFRA-01 only.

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
| K2 | bad-id · bad-number · bad-version · bad-name · bad-type · list-item-mismatch · bad-list-item-type · bad-unit · bad-presence · enum-values-mismatch · bad-enum-values · unknown-constraint · constraint-unsuitable |
| K3 | empty-key · duplicate-key-column · missing-key-column · key-not-required · key-is-list · is-key-mismatch |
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
- Not yet built: the generator (S-3), SORT (S-4), TAG (S-5), ROUTE/ASSEMBLE/STORE/LOAD (S-6), the meta rule set (S-7), approval configuration and any CLI.

## 5. Commands (from the repository root)

```
python -m unittest discover -s machine_sorter/tests -t . -v      (37 tests: 132 structure + 24 conformity negative cases as subtests)
python machine_sorter/evidence/mutation_check.py                  (165 mutants)
python machine_sorter/evidence/make_evidence.py                   (documents, tables and case results as CSV)
```
