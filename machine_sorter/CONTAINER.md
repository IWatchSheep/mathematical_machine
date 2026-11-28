# INFRA-03 — The permanent sorter and its plug-in containers

**The Author's proposal:** finish the sorter once, then build and reshape only a variable-size container that plugs into it, to fit the literal machine being designed.

**Finding:** the architecture already has this shape. This document makes the boundary explicit, tests it, and states honestly what is still unknown.

**The two completion points (ChatGPT):**
- *The sorter is finished* when it accepts every supported container without changing its implementation.
- *The machine is finished* when its containers, executables, operations and verification conditions are complete.

## 1. The boundary

| | Permanent sorter | Plug-in container |
|---|---|---|
| **What** | the code of `machine_sorter` (every module outside `tests/` and `evidence/`): bootstrap, checker, generator, values, tagged, sorter, tagger, router, store | a **rule document** (`machine-sorter.rules` 1.0.0, `RuleDocument`) plus its **approved architecture reference** (`ArchitectureReference`) |
| **Says** | *how* to handle tags, rows, keys, columns, values, units, relationships, ownership, routing, assembly, storage and loading | *what* exists in one machine: its executables (component), jobs (Command), tables, columns, types, units, keys, foreign keys, conditions, relations, bundles, routing edges, sections, writers, producers and consumers, and the approved contracts (scope, tables, columns, fields, operations) |
| **Identity** | the SHA-256 of each module, and of their list (`test_container_boundary.sorter_fingerprint`) | the SHA-256 of the canonical rule document and of the canonical reference; versions in RuleSet (`version`, `schema`, `schema_version`) |
| **Changes when** | a genuine general-purpose defect or missing capability is found (rare; each needs review) | the machine changes: a new table, column, key, relationship, edge or project (normal; each new container needs review and a new approval) |

**The plug-in contract:**

| Step | Interface | The sorter refuses |
|---|---|---|
| plug in | `approve_rules(rule_bytes, reference_bytes, trusted_digest=…, trusted_reference_digest=…)` | bytes that are not exactly the trusted ones (checked **before** they are read); a container that fails S.OP.CHECK (structure or conformity); a container the generator cannot express |
| shape | every rule table of `bootstrap.RULE_TABLES`; the reference tables of `bootstrap.REFERENCE_TABLES` | unknown rule tables or columns (INFRA-01 strict reading) |
| use | GENERATE, SORT, TAG, ROUTE, ASSEMBLE, STORE, LOAD: all take the approved container, regenerate it from its bytes at each use (L-2), and never guess | data that does not fit the container; sections written under another container (`ruleset-not-approved`) |
| reshape | a new rule document version, with a new reviewed reference and a new trusted digest | the old digest for the new bytes; an unapproved reshape |

**A frozen sorter does not make a new container correct.** Every container needs its own independent review:
- its reference transcribed from the architecture and reviewed;
- its acceptance examples, with independently stated expected results (J-1);
- its own approval.

## 2. Evidence that the boundary holds

| Test | What it shows |
|---|---|
| `test_container_boundary.Boundary.test_no_knowledge_of_a_particular_machine_in_the_sorter_code` | the sorter's **code** (identifiers and string constants, read with `ast`; documentation excluded) holds no knowledge of a particular machine: no project identifiers, no mathematical table, column or concept names of §G.5, no musical or journey concepts, no fixture identities, no test-container names. Nine reviewed uses of listed words are allowed by name, with reasons (a dependency-graph *cycle*; a literal that *fits* a type; Python's `str.partition`). Any new occurrence fails |
| `…test_the_scan_finds_machine_knowledge_where_it_is` | a control: the same scan finds such knowledge in the test containers |
| `test_containers.OneSorterManyContainers` | **one unchanged sorter** (its fingerprint taken before and after) runs nine substantially different containers: the approved PROJECT-01; PROJECT-01 expanded; PROJECT-01 reduced to `count`; rational fitting; journeys with all-key tables; a **library** unrelated to the machine; **measurements** with a four-part key of three value kinds; routing and ownership; and the example rule sets. For each: a valid payload survives TAG → SORT exactly, a broken one is rejected with exactly the expected checks, and random valid payloads of every bundle are accepted by the generated schemas. **Seven invalid containers are refused**, and so is a valid container under the wrong digest |

## 3. What is known, what is not (the investigation)

Status: **implemented** = code exists and its tests pass. **verified** = accepted after independent review. **under review** = submitted, not yet accepted.

| ID | Required capability | Known | Implemented | Independently verified | Belongs to | Source | Remaining uncertainty |
|---|---|---|---|---|---|---|---|
| CR-01 | typed scalar columns (ID, RUN, SHA, VER, NAT, POS, INT, RAT, TIME, WIDTH, HEIGHT, BOOL, ENUM, TEXT) | yes | yes | yes (S-3/S-4) | sorter | §G.1.2 | none for §G.5: every type §G.5 uses is supported (OFFSET as a relation) |
| CR-02 | lists of scalars, with item types and ENUM values | yes | yes | yes | sorter | §G.1.2 | lists of lists or of objects are not supported; §G.5 needs none ("nothing deeper", §G.4.4.3) |
| CR-03 | KEY-valued columns | yes | yes | yes (L-3) | sorter | §G.1.2 | no §G.5 table uses one yet |
| CR-04 | composite primary keys of int, rat and text parts | yes | yes | yes | sorter | §G.1.4 | BOOL keys refused (F-13); §G.5 needs none |
| CR-05 | composite foreign keys (same-bundle, upstream, either) | yes | yes | yes (S-4; upstream verification accepted with S-6, V-1 … V-3) | sorter | §G.4.4.2 | SORT checks only the **claimed** typed source identity of an upstream target. Verification against the actual source documents is done by `verify_sources` / LOAD: `complete` only with no problems and nothing identity-only. A fixture known only by its trusted digest is **identity-only**, never complete. An unanchored ledger rewrite needs the trusted ledger head |
| CR-06 | a column present iff a same-row ENUM or BOOL column has given values | yes | yes | yes | sorter | §G.4.4.2 | conditions on two columns, or on other rows, are not supported; §G.5 needs none |
| **CR-07** | **a bundle FIELD (a whole table) present iff a value elsewhere in the bundle has given values** | **yes** | **yes** (rule language 1.1.0: FieldConditionRule; approved in principle by ChatGPT, authorized by the Author) | yes (accepted 2026-11-28) | **sorter (a general capability)** | §G.5.3 `union`, `cycle_check`; §G.5.7 `prefix`, `episode`, `terminal_steps`, `chains`; §G.5.8 | combined conditions (P03 `union`) need the executable to write one status value (§4); the projects' reviewed contracts must then carry those status columns |
| CR-08 | a column present depending on the command that produced the row (§G.5.2 Fit.row_id "C: from fit-rows") | yes | modelled as optional, or by separate tables | — | container (a design choice) | §G.5.2 | no sorter change needed |
| CR-09 | index contiguity (0 … k−1), sums, "exactly one A row", gap and order rules | yes | no, by design | — | each executable (category E) | §G.5.x E | not the sorter's job (§G.4.4.10: structure, not meaning) |
| CR-10 | comparisons lt and le between rational columns of one row | yes | yes | yes | sorter | §G.4.4.2 | other comparisons are mathematics of the executables |
| CR-11 | field row counts (min, max), empty tables, absent fields | yes | yes | yes | sorter | §G.4.4.3 | — |
| CR-12 | routing: select, join, filter, expect, status, maps, one producer per edge | yes | yes | under review (S-6) | sorter | §G.4.4.4 | joins across documents are excluded by design |
| CR-13 | fixture-qualified destination keys | yes | yes | under review (S-6) | sorter | §G.5.9 | — |
| CR-14 | ownership: sections, writers, producers, consumers | yes | yes | yes (S-4); STORE under review | sorter (the mechanism) + container (the rows) | §G.4.4.12 | — |
| CR-15 | section storage, ledger, restart, interruption | yes | yes | under review (S-6) | sorter | §G.4.4.13 | power-loss durability is not claimed |
| CR-16 | planned stages: required and optional contributions of each consumer stage | yes | the mechanism (AssemblyPlan) | under review | container (P10's StagePlan rows) + P10 code | §G.5.10 | the binding to P10's StagePlan comes with PROJECT-10 |
| CR-17 | a home for the trusted ledger head | yes | no | — | P10 (MachineReport) and backups | §G.4.4.13 SS-6 | with PROJECT-10 and the backup step |
| CR-18 | the tables and columns of PROJECT-02 … 10 | yes, as architecture (§G.5) | no rule sets yet | — | container | §G.5 | each needs its transcribed, reviewed reference; implementation may still change details |
| **CR-19** | **structures that §G.5 does not foresee** | **unknown** | — | — | either | — | can be shown only by building PROJECT-02 … 10. The container demonstration shows that new tables, columns, keys, relationships and edges need **no** sorter change. A genuinely new *kind* of rule would, and it would be reviewed as a general capability (like CR-07) |
| CR-20 | unit conversions | yes: forbidden (U1) | n/a | — | executables (P02.OP.INDEX) | §G.1.3 | — |
| CR-21 | reshaping a container (a new version) | yes | yes: a new digest, reference and approval | partly | container | §G.4.4.2 | — |
## 4. CR-07, conditional bundle fields: implemented (rule language 1.1.0)

ChatGPT approved this in principle and the Author authorized it. It is a **general** capability: a whole bundle field (a table or a scalar) present iff a controller's value is listed. The controller is a scalar field, or a column of a table field with at most one row. The rules are in INTERFACE §12.
- **No project mathematics is in the sorter.** A combined condition such as P03 `union` ("M2 exists **and**, if a cycle start was given, it is shared") becomes one status value that P03 itself writes. The sorter checks only that value.
- **New status columns** of that kind must be added to the projects' reviewed contracts when their rule sets are transcribed.
- **The rule language changed version, 1.0.0 → 1.1.0,** because a new capability is a new version. The containers themselves only gained an empty `field_conditions` table.

## 5. S-7: the general sorter, frozen for its verified rule language

**The sorter is frozen for rule language 1.1.0**, with this code fingerprint (`evidence/sorter_fingerprint.csv`, 11 modules):

    e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7

(LF line endings in every stored form, through `.gitattributes`. The same code was first approved as `c03fbc4e…7e18`, over mixed CRLF/LF working-tree bytes; the difference is CRLF → LF only.)

(After V-3; the code ChatGPT accepted at S-7 had `0c852136…1843`.) **Fully approved and frozen (2026-11-28); README §G.4.4.14.**

**What that freeze means:**

| A later project brings | What changes | The sorter |
|---|---|---|
| more tables, columns, keys, foreign keys, conditions, relations, field conditions, edges, sections, writers | **only its container**: a new rule document version, a reviewed reference, acceptance examples, a new approval | **unchanged** (shown by `test_containers`: nine containers on one fingerprint) |
| a different number of columns or rows, other names, other value kinds already in §G.1.2 | only its container | unchanged |
| a **new kind of rule** the language cannot express (as CR-07 was) | the sorter, **as a separately reviewed and versioned capability** (rule language 1.2.0 …), never inside an accepted version | a new version, with its own review, tests and fingerprint |

**Evidence of the separation** (S-7's acceptance demonstration):
- one unchanged sorter on nine containers, two of them unrelated to the machine;
- the meta rule set: the sorter describes and sorts its **own** rule tables, and every rule document of the tests round-trips through it, the meta rule set included (S.V10);
- the AST boundary scan (supporting evidence, not proof);
- invalid containers refused.

**Remaining genuinely unknown requirements:**
- **CR-19**: structures that §G.5 does not foresee. These appear only when the later projects are built. If one needs a new *kind* of rule, it is reviewed and versioned as above.
- Everything else known from §G.5 is either supported (CR-01 … CR-07, CR-10 … CR-15, CR-21), or assigned outside the sorter by design (CR-08 to the container, CR-09 and CR-20 to the executables, CR-16 and CR-17 to PROJECT-10 and the backups, CR-18 to each project's container).
