"""INFRA-03 stage S-7: the meta rule set, the sorter describing its own rules (README §G.4.4.6 S.V10).

``meta_rules()`` GENERATES, from the bootstrap schema itself (``bootstrap.RULE_TABLES`` and
``PRIMARY_KEYS``), an ordinary rule document ``machine-sorter.meta`` in which every rule table is a
table:
- each column of a rule table is a column of the same name: strings are TEXT, integers INT,
  booleans BOOL, lists of strings LIST of TEXT; optional columns are optional;
- each rule table's primary key is the table's key;
- foreign keys connect rule rows to their parents (a column to its table, a table to its rule
  set, a writer to its section, a step or map to its edge, a field condition to its rule set), so
  a missing parent is an ordinary SORT finding (``missing-reference``);
- the only nested values of the rule language, the literal lists of a routing step (``values``,
  ``ok_values``, ``blocked_values``), become rows of a ``StepLiteral`` table (one row per literal),
  the rows-and-columns form.

``to_meta(rule_payload)`` and ``from_meta(meta_payload)`` convert between a rule document's
payload and the meta request bundle; they only move values between those two shapes.

**This is a cross-check, never the trusted path** (§G.4.4.2): rule documents are always read by
the bootstrap reader and checked by S.OP.CHECK.
"""

import copy

from machine_exchange import BOOLEAN, INTEGER, RATIONAL, STRING, ListOf, Obj

from .bootstrap import PRIMARY_KEYS, RULE_TABLES

META_RULESET, META_COMPONENT, META_COMMAND = "machine-sorter.meta", "META", "describe-rules"
REQUEST, RESULT = "RulesRequest", "RulesResult"
LITERAL_LISTS = ("values", "ok_values", "blocked_values")
LITERAL_TABLE = "StepLiteral"
STEP_LISTS = {"filter": ("values",), "status": ("ok_values", "blocked_values")}   # S.K8 step-columns

# (child table, child columns, parent table): parent key columns in the parent's key order
PARENTS = (
    ("Command", ("ruleset_id", "version"), "RuleSet"),
    ("TableRule", ("ruleset_id", "version"), "RuleSet"),
    ("ColumnRule", ("ruleset_id", "version", "table"), "TableRule"),
    ("ForeignKeyRule", ("ruleset_id", "version", "table"), "TableRule"),
    ("ConditionRule", ("ruleset_id", "version", "table"), "TableRule"),
    ("RelationRule", ("ruleset_id", "version", "table"), "TableRule"),
    ("BundleRule", ("ruleset_id", "version"), "RuleSet"),
    ("SectionRule", ("ruleset_id", "version"), "RuleSet"),
    ("FieldConditionRule", ("ruleset_id", "version"), "RuleSet"),
    ("SectionWriter", ("ruleset_id", "version", "bundle"), "SectionRule"),
    ("EdgeStep", ("edge_id",), "Edge"),
    ("EdgeMap", ("edge_id",), "Edge"),
    (LITERAL_TABLE, ("edge_id", "pipeline", "step"), "EdgeStep"),
)


def _column_type(kind):
    """(column_type, list_item_type) of an INFRA-01 kind of the bootstrap schema."""
    if kind is STRING:
        return "TEXT", None
    if kind is INTEGER:
        return "INT", None
    if kind is BOOLEAN:
        return "BOOL", None
    if kind is RATIONAL:
        return "RAT", None
    if isinstance(kind, ListOf) and kind.item is STRING:
        return "LIST", "TEXT"
    raise ValueError(f"no meta column for {kind!r}")


def _meta_tables():
    """[(table, field, key, [(column, column_type, list_item_type, required)])], from the bootstrap."""
    out = []
    for name, field, columns in RULE_TABLES:
        cols = []
        for column, spec in columns.items():
            kind = getattr(spec, "kind", spec)
            required = getattr(spec, "required", True)
            if isinstance(kind, ListOf) and isinstance(kind.item, Obj):
                continue                                   # literal lists: rows of StepLiteral
            ctype, item = _column_type(kind)
            cols.append((column, ctype, item, required))
        out.append((name, field, PRIMARY_KEYS[name], cols))
    out.append((LITERAL_TABLE, "step_literals", ("edge_id", "pipeline", "step", "list", "item"), [
        ("edge_id", "TEXT", None, True), ("pipeline", "TEXT", None, True), ("step", "INT", None, True),
        ("list", "ENUM", None, True), ("item", "INT", None, True), ("int", "INT", None, False),
        ("rat", "RAT", None, False), ("text", "TEXT", None, False), ("bool", "BOOL", None, False)]))
    return out


def meta_rules():
    """The meta rule set (a RuleDocument payload), generated from the bootstrap schema."""
    rs = {"ruleset_id": META_RULESET, "version": "1.0.0"}
    p = {"type": "RuleDocument", **{field: [] for _, field, _ in RULE_TABLES}}
    p["rulesets"].append({"type": "RuleSet", **rs, "schema": META_RULESET, "schema_version": "1.0.0"})
    for name, field, key, cols in _meta_tables():
        p["tables"].append({"type": "TableRule", **rs, "table": name, "architecture_id": f"META.T.{name}",
                            "row_statement": f"one row = one {name} row", "key_columns": list(key),
                            "producers": ["fixture", META_COMPONENT], "consumers": [META_COMPONENT]})
        for position, (column, ctype, item, required) in enumerate(cols):
            row = {"type": "ColumnRule", **rs, "table": name, "column": column, "rule_id": f"META.R.{name}.{column}",
                   "position": position, "column_type": ctype, "unit": "—",
                   "presence": "required" if required or column in key else "optional", "is_key": column in key,
                   "constraints": []}
            if item:
                row["list_item_type"] = item
            if ctype == "ENUM":
                row["enum_values"] = list(LITERAL_LISTS)
            p["columns"].append(row)
        for presence in ("request", "result"):
            if presence == "result" and name != "RuleSet":
                continue
            p["bundles"].append({"type": "BundleRule", **rs, "bundle": REQUEST if presence == "request" else RESULT,
                                 "field": field, "field_kind": "table", "table": name, "presence": "required",
                                 "min_rows": 0})
    keys = {name: key for name, _, key, _ in _meta_tables()}
    for child, columns, parent in PARENTS:
        p["foreign_keys"].append({"type": "ForeignKeyRule", **rs, "fk_id": f"META.F.{child}.{parent}",
                                  "table": child, "columns": list(columns), "target_table": parent,
                                  "target_columns": list(keys[parent]), "presence": "required",
                                  "scope": "same-bundle"})
    p["commands"].append({"type": "Command", **rs, "command": META_COMMAND, "component": META_COMPONENT,
                          "request_bundle": REQUEST, "result_bundle": RESULT})
    for bundle, role in ((REQUEST, "input"), (RESULT, "output")):
        p["sections"].append({"type": "SectionRule", **rs, "bundle": bundle, "owner": META_COMPONENT,
                              "operations": ["META.OP.DESCRIBE"], "role": role, "command": META_COMMAND})
    p["section_writers"].append({"type": "SectionWriter", **rs, "bundle": REQUEST, "writer_id": "fixture",
                                 "kind": "fixture"})
    p["section_writers"].append({"type": "SectionWriter", **rs, "bundle": RESULT, "writer_id": "META.describe",
                                 "kind": "job", "component": META_COMPONENT, "command": META_COMMAND})
    return p


def to_meta(rules):
    """A RuleDocument payload as the meta request bundle (literal lists become StepLiteral rows)."""
    out = {"type": REQUEST}
    for name, field, _ in RULE_TABLES:
        out[field] = []
        for row in rules[field]:
            new = {k: copy.deepcopy(v) for k, v in row.items() if k not in LITERAL_LISTS}
            out[field].append(new)
    out["step_literals"] = []
    for row in rules["edge_steps"]:
        for list_name in LITERAL_LISTS:
            for i, lit in enumerate(row.get(list_name, ())):
                lit_row = {"type": LITERAL_TABLE, "edge_id": row["edge_id"], "pipeline": row["pipeline"],
                           "step": row["step"], "list": list_name, "item": i}
                lit_row.update({k: v for k, v in lit.items() if k != "type"})
                out["step_literals"].append(lit_row)
    return out


def from_meta(meta):
    """The meta request bundle back as a RuleDocument payload."""
    out = {"type": "RuleDocument"}
    for name, field, _ in RULE_TABLES:
        out[field] = [copy.deepcopy(r) for r in meta[field]]
    for row in out["edge_steps"]:
        mine = sorted((lit for lit in meta["step_literals"] if (lit["edge_id"], lit["pipeline"], lit["step"]) ==
                       (row["edge_id"], row["pipeline"], row["step"])), key=lambda lit: (lit["list"], lit["item"]))
        for list_name in STEP_LISTS.get(row["op"], ()):        # the rule language fixes which lists a step has,
            row[list_name] = [{"type": "Literal", **{k: lit[k] for k in ("int", "rat", "text", "bool") if k in lit}}
                              for lit in mine if lit["list"] == list_name]   # so an empty list comes back too
    return out
