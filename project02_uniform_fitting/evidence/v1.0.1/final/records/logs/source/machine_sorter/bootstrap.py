"""INFRA-03 stage S-1: the bootstrap schema and S.OP.READ (README §G.4.4.2).

The bootstrap schema ``machine-sorter.rules`` 1.0.0 is a fixed, hand-written
``machine_exchange`` registry. It defines the rule tables and nothing else.
It depends only on INFRA-01 and the standard library: never on the rule
checker, the schema generator or the sorter (no circular dependency).

READ checks structure only (INFRA-01 strict decoding: JSON, kinds, required
and unknown fields, exact numbers). The meaning of the values (closed lists,
names, keys, references) is checked by S.OP.CHECK (``checker.py``).
"""

from machine_exchange import (
    BOOLEAN,
    INTEGER,
    RATIONAL,
    STRING,
    Field,
    ListOf,
    Obj,
    ObjectSchema,
    Registry,
    decode_document,
    encode_document,
    explain_rejection,
)

SCHEMA_NAME = "machine-sorter.rules"
SCHEMA_VERSION = "1.1.0"   # 1.1.0: FieldConditionRule (conditional bundle fields, CR-07)

_S, _I, _B = STRING, INTEGER, BOOLEAN
_L = ListOf(STRING)


def _opt(kind):
    return Field(kind, required=False)


# One entry per rule table: (type name, payload field, columns). Order = README order.
# README column `type` is written `column_type`: INFRA-01 reserves the field name `type` for the
# object's own tag (finding F-3 of the S-2 record).
RULE_TABLES = (
    ("RuleSet", "rulesets", {
        "ruleset_id": _S, "version": _S, "schema": _S, "schema_version": _S,
        "description": _opt(_S)}),
    ("Command", "commands", {
        "ruleset_id": _S, "version": _S, "command": _S, "component": _S,
        "request_bundle": _S, "result_bundle": _S}),
    ("TableRule", "tables", {
        "ruleset_id": _S, "version": _S, "table": _S, "architecture_id": _S,
        "row_statement": _S, "key_columns": _L, "producers": _L, "consumers": _L}),
    ("ColumnRule", "columns", {
        "ruleset_id": _S, "version": _S, "table": _S, "column": _S, "rule_id": _S,
        "position": _I, "column_type": _S, "list_item_type": _opt(_S), "unit": _S,
        "presence": _S, "is_key": _B, "enum_values": _opt(_L), "constraints": _L}),
    ("ForeignKeyRule", "foreign_keys", {
        "ruleset_id": _S, "version": _S, "fk_id": _S, "table": _S, "columns": _L,
        "target_table": _S, "target_columns": _L, "presence": _S, "scope": _S}),
    ("ConditionRule", "conditions", {
        "ruleset_id": _S, "version": _S, "table": _S, "column": _S,
        "when_column": _S, "when_values": _L}),
    ("RelationRule", "relations", {
        "ruleset_id": _S, "version": _S, "table": _S, "relation_id": _S,
        "left": _S, "op": _S, "right": _S}),
    ("BundleRule", "bundles", {
        "ruleset_id": _S, "version": _S, "bundle": _S, "field": _S, "field_kind": _S,
        "table": _opt(_S), "scalar_type": _opt(_S), "scalar_list_item_type": _opt(_S),
        "scalar_enum_values": _opt(_L), "scalar_unit": _opt(_S), "presence": _S,
        "min_rows": _opt(_I), "max_rows": _opt(_I)}),
    ("SectionRule", "sections", {
        "ruleset_id": _S, "version": _S, "bundle": _S, "owner": _S, "operations": _L,
        "role": _S, "command": _S, "verification_tables": _opt(_L)}),
    # CR-07 (rule language 1.1.0): a bundle field present iff a controller value is one of when_values.
    # The controller is a scalar field of the bundle (when_column absent) or one column of a table
    # field with at most one row (when_column present).
    ("FieldConditionRule", "field_conditions", {
        "ruleset_id": _S, "version": _S, "bundle": _S, "field": _S, "when_field": _S,
        "when_column": _opt(_S), "when_values": _L}),
    ("SectionWriter", "section_writers", {
        "ruleset_id": _S, "version": _S, "bundle": _S, "writer_id": _S, "kind": _S,
        "component": _opt(_S), "command": _opt(_S), "edge_id": _opt(_S)}),
    ("Edge", "edges", {
        "edge_id": _S, "from_ruleset": _S, "from_bundle": _S,
        "to_ruleset": _S, "to_bundle": _S}),
    ("EdgeStep", "edge_steps", {
        "edge_id": _S, "pipeline": _S, "step": _I, "op": _S, "table": _opt(_S),
        "on_left": _opt(_L), "on_right": _opt(_L), "column": _opt(_S),
        "values": _opt(ListOf(Obj("Literal"))), "cardinality": _opt(_S),
        "ok_values": _opt(ListOf(Obj("Literal"))),
        "blocked_values": _opt(ListOf(Obj("Literal"))), "scope": _opt(_S)}),
    ("EdgeMap", "edge_maps", {
        "edge_id": _S, "pipeline": _S, "item": _I, "from": _S, "to_kind": _S,
        "to_table": _opt(_S), "to_column": _opt(_S), "to_field": _opt(_S),
        "to_key": _opt(_S), "key_columns": _opt(_L), "role": _S}),
)

# The approved architecture contract (README §G.2 and §G.5), as rows: what a rule document must
# conform to (S.K9-S.K11, revised after the S-2 review). It is trusted input, reviewed on its own.
REFERENCE_TABLES = (
    ("ArchScope", "scope", {"component": _S, "command": _S, "ruleset_id": _S}),
    ("ArchTable", "tables", {"architecture_id": _S, "key_columns": _L}),
    ("ArchColumn", "columns", {
        "architecture_id": _S, "column": _S, "column_type": _S, "list_item_type": _opt(_S), "unit": _S,
        "presence": _S, "enum_values": _opt(_L), "constraints": _L}),
    ("ArchForeignKey", "foreign_keys", {
        "fk_id": _S, "architecture_id": _S, "columns": _L, "target_architecture_id": _S,
        "target_columns": _L, "presence": _S, "scope": _S}),
    ("ArchCondition", "conditions", {
        "architecture_id": _S, "column": _S, "when_column": _S, "when_values": _L}),
    ("ArchRelation", "relations", {
        "architecture_id": _S, "relation_id": _S, "left": _S, "op": _S, "right": _S}),
    ("ArchCommand", "commands", {
        "component": _S, "command": _S, "request_bundle": _S, "result_bundle": _S}),
    ("ArchFieldCondition", "field_conditions", {
        "component": _S, "bundle": _S, "field": _S, "when_field": _S, "when_column": _opt(_S), "when_values": _L}),
    ("ArchBundleField", "bundle_fields", {
        "component": _S, "bundle": _S, "field": _S, "field_kind": _S, "architecture_id": _opt(_S),
        "scalar_type": _opt(_S), "scalar_list_item_type": _opt(_S), "scalar_enum_values": _opt(_L),
        "scalar_unit": _opt(_S), "presence": _S, "min_rows": _opt(_I), "max_rows": _opt(_I)}),
    ("ArchOperation", "operations", {"component": _S, "command": _S, "operation_id": _S}),
)

# Primary keys of every rule table (README §G.4.4.2, §G.4.4.4, §G.4.4.12); S.K1 checks them.
PRIMARY_KEYS = {
    "RuleSet": ("ruleset_id", "version"),
    "Command": ("ruleset_id", "version", "command"),
    "TableRule": ("ruleset_id", "version", "table"),
    "ColumnRule": ("ruleset_id", "version", "table", "column"),
    "ForeignKeyRule": ("ruleset_id", "version", "fk_id"),
    "ConditionRule": ("ruleset_id", "version", "table", "column"),
    "RelationRule": ("ruleset_id", "version", "table", "relation_id"),
    "BundleRule": ("ruleset_id", "version", "bundle", "field"),
    "SectionRule": ("ruleset_id", "version", "bundle"),
    "FieldConditionRule": ("ruleset_id", "version", "bundle", "field"),
    "SectionWriter": ("ruleset_id", "version", "bundle", "writer_id"),
    "Edge": ("edge_id",),
    "EdgeStep": ("edge_id", "pipeline", "step"),
    "EdgeMap": ("edge_id", "pipeline", "item"),
    "ArchScope": ("component", "command"),
    "ArchTable": ("architecture_id",),
    "ArchColumn": ("architecture_id", "column"),
    "ArchForeignKey": ("fk_id",),
    "ArchCondition": ("architecture_id", "column"),
    "ArchRelation": ("architecture_id", "relation_id"),
    "ArchCommand": ("component", "command"),
    "ArchFieldCondition": ("component", "bundle", "field"),
    "ArchBundleField": ("component", "bundle", "field"),
    "ArchOperation": ("component", "command", "operation_id"),
}


def _payload_schema(type_name, tables):
    return ObjectSchema(type_name, {field: ListOf(Obj(name)) for name, field, _ in tables})


REGISTRY = Registry(SCHEMA_NAME, SCHEMA_VERSION, [
    *(ObjectSchema(name, columns) for name, _, columns in RULE_TABLES),
    *(ObjectSchema(name, columns) for name, _, columns in REFERENCE_TABLES),
    ObjectSchema("Literal", {"int": _opt(INTEGER), "rat": _opt(RATIONAL),
                             "text": _opt(STRING), "bool": _opt(BOOLEAN)}),
    _payload_schema("RuleDocument", RULE_TABLES),
    _payload_schema("ArchitectureReference", REFERENCE_TABLES),
])

RULES = frozenset({"RuleDocument"})
REFERENCE = frozenset({"ArchitectureReference"})


def read_rules(data, *, require_canonical=False):
    """S.OP.READ: strictly decode a rule document; returns an INFRA-01 Document.

    Any problem raises the INFRA-01 ExchangeError subclass, whose .location is
    the JSON path of the problem (for example $.payload.columns[3].position).
    """
    return decode_document(data, REGISTRY, allowed=RULES, require_canonical=require_canonical)


def read_reference(data, *, require_canonical=False):
    """Strictly decode the approved architecture reference (the contract of §G.2 and §G.5)."""
    return decode_document(data, REGISTRY, allowed=REFERENCE, require_canonical=require_canonical)


def encode_rules(payload):
    """Canonical bytes of a RuleDocument payload."""
    return encode_document(payload, REGISTRY, allowed=RULES)


def encode_reference(payload):
    """Canonical bytes of an ArchitectureReference payload."""
    return encode_document(payload, REGISTRY, allowed=REFERENCE)


def explain(data, *, reference=False):
    """INFRA-01 problem rows for refused bytes ([] if accepted); feed to problems_to_csv."""
    return explain_rejection(data, REGISTRY, allowed=REFERENCE if reference else RULES)
