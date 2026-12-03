"""INFRA-03 stage S-2: the rule checker S.OP.CHECK, checks S.K1-S.K11 (README §G.4.4.7).

Input: a RuleDocument payload (read by S.OP.READ) and the trusted architecture
reference (the dictionary of README §G.2 and §G.5). Output: a CheckReport whose
findings are rows (check, code, rule set, rule table, key, column, expected,
actual, reason), also written as CSV. A rule document may be approved only if
it has no findings.

Every finding has a precise code. The checker reports and continues: a row
whose parent is missing is reported once (S.K1 orphan) and its dependent checks
are skipped, so one fault does not cascade into many.
"""

import csv
import io
import re
from dataclasses import dataclass

from machine_exchange import safe_text

from .bootstrap import PRIMARY_KEYS, REFERENCE_TABLES, RULE_TABLES

# ------------------------------------------------------------------ closed lists (§G.1.2, §G.1.3, §G.4.4.2)
SCALAR_TYPES = ("ID", "RUN", "SHA", "VER", "NAT", "POS", "INT", "RAT", "TIME", "WIDTH",
                "HEIGHT", "BOOL", "ENUM", "TEXT")
TYPES = SCALAR_TYPES + ("LIST", "KEY")          # OFFSET is not used in rules (a relation rule instead)
INTEGER_TYPES = ("NAT", "POS", "INT")
RATIONAL_TYPES = ("RAT", "TIME", "WIDTH", "HEIGHT")
NUMERIC_TYPES = INTEGER_TYPES + RATIONAL_TYPES
TEXT_TYPES = ("ID", "RUN", "SHA", "VER", "ENUM", "TEXT")
PLAIN_UNITS = ("u", "abs1", "piece", "term", "cols1", "level", "transition", "step", "—")
_PARAM_UNIT = re.compile(r"(nat|cols|unit)\([A-Za-z0-9_.-]+\)", re.ASCII)
NUMERIC_CONSTRAINTS = ("S.C.nonneg", "S.C.nonzero", "S.C.unit-interval")
LIST_CONSTRAINTS = ("S.C.nonempty-list", "S.C.strictly-increasing", "S.C.unique-elements")
PRESENCE = ("required", "optional", "conditional")
FIELD_PRESENCE = ("required", "optional")
BUNDLE_PRESENCE = ("required", "optional", "conditional")   # CR-07: a bundle field may be conditional
FK_SCOPES = ("same-bundle", "upstream", "either")
RELATION_OPS = ("lt", "le")
FIELD_KINDS = ("table", "scalar")
ROLES = ("input", "output")
WRITER_KINDS = ("job", "fixture", "edge")
STEP_OPS = ("start", "join", "filter", "expect", "status")
CARDINALITIES = ("exactly-one", "zero-or-one", "one-or-more", "zero-or-more")
SCALAR_CARDINALITIES = ("exactly-one", "zero-or-one")
TO_KINDS = ("cell", "scalar")
TO_KEYS = ("same-key", "from-columns", "fixture-qualified")
RESERVED_TYPE_NAMES = ("Document", "Provenance", "Producer", "InputFile", "Error", "KeyPart", "SourceRef")
RESERVED_BUNDLE_FIELDS = ("sources",)              # every generated bundle carries its SourceRef rows here (F-14)
KEY_COLUMN_TYPES = ("ID", "RUN", "SHA", "VER", "ENUM", "TEXT", "NAT", "POS", "INT", "RAT", "TIME", "WIDTH",
                    "HEIGHT")                         # carried by a KeyPart: text, int or rat (F-13)

_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", re.ASCII)
_SEMVER = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", re.ASCII)
_SCHEMA = re.compile(r"[a-z][a-z0-9_.-]*", re.ASCII)
_TYPE_NAME = re.compile(r"[A-Z][A-Za-z0-9]*", re.ASCII)
_FIELD_NAME = re.compile(r"[a-z][a-z0-9_]*", re.ASCII)

# Columns holding IDs (strings or lists of strings), in any rule table.
ID_COLUMNS = ("ruleset_id", "table", "column", "rule_id", "architecture_id", "command", "component",
              "request_bundle", "result_bundle", "bundle", "field", "fk_id", "relation_id",
              "when_column", "when_field", "left", "right", "owner", "writer_id", "edge_id", "from_ruleset",
              "from_bundle", "to_ruleset", "to_bundle", "pipeline", "from", "to_table", "to_column",
              "to_field", "role", "target_table", "key_columns", "producers", "consumers", "columns",
              "target_columns", "operations", "verification_tables", "constraints", "on_left",
              "on_right")
NAT_COLUMNS = ("position", "step", "item", "min_rows", "max_rows")

STEP_COLUMNS = {   # required columns per op; every other optional step column must be absent
    "start": ("table",),
    "join": ("table", "on_left", "on_right"),
    "filter": ("column", "values"),
    "expect": ("cardinality",),
    "status": ("column", "ok_values", "blocked_values", "scope"),
}
OPTIONAL_STEP_COLUMNS = ("table", "on_left", "on_right", "column", "values", "cardinality",
                         "ok_values", "blocked_values", "scope")

CHECK_DESCRIPTIONS = {
    "K1": "rule-table keys, rule_ids and positions unique; every row's parent exists; names do not collide",
    "K2": "types, list item types, units, constraints and names in their closed lists and formats",
    "K3": "key columns exist, are required, are not LIST, and agree with is_key",
    "K4": "composite foreign keys: columns, target key, types and units, presence and scope",
    "K5": "conditions: when_column ENUM or BOOL, typed values, presence conditional, acyclic",
    "K6": "bundles: table or scalar fields, a table in at most one field, scalar types and units, min <= max; "
          "conditional fields with one valid, acyclic field condition each (CR-07)",
    "K7": "relations: both columns exist, rational, the same unit",
    "K8": "routing: producer and consumer bundles, pipelines, joins, statuses, maps, coverage, acyclic",
    "K9": "conformity: each table's key, columns, foreign keys, conditions and relations equal the approved "
          "architecture; every table a scoped command needs is present",
    "K10": "every command has one request and one result bundle; the approved scope is present, exactly, "
           "with its approved request and result fields",
    "K11": "sections: one per bundle, its command and role, its owner, its approved operations and writers",
}

# Findings about conformity to the approved architecture reference (responsibility B). All other
# findings are about the internal consistency of the rule document (responsibility A).
CONFORMITY_CODES = frozenset({
    ("K9", "duplicate-architecture-id"), ("K9", "unknown-architecture-id"), ("K9", "key-mismatch"),
    ("K9", "column-mismatch"), ("K9", "fk-mismatch"), ("K9", "condition-mismatch"),
    ("K9", "relation-mismatch"), ("K9", "missing-table"),
    ("K10", "unknown-command"), ("K10", "unscoped-command"), ("K10", "missing-ruleset"),
    ("K10", "missing-command"), ("K10", "bundle-mismatch"), ("K10", "field-missing"),
    ("K10", "field-extra"), ("K10", "field-mismatch"), ("K10", "field-condition-mismatch"),
    ("K11", "unknown-operation"), ("K11", "operation-mismatch"),
})

FINDINGS_HEADER = ("check", "code", "gate", "ruleset", "rule_table", "key", "column", "expected", "actual",
                   "reason")
CHECKS_HEADER = ("check", "description", "findings", "status")


@dataclass(frozen=True)
class Finding:
    check: str
    code: str
    gate: str                # "structure" (internal consistency) or "conformity" (to the approved reference)
    ruleset: str
    rule_table: str
    key: str
    column: str
    expected: str
    actual: str
    reason: str


@dataclass(frozen=True)
class CheckReport:
    findings: tuple          # Finding rows, sorted
    checks: tuple            # (check, description, number of findings, "pass" | "fail")

    @property
    def passed(self):
        return not self.findings

    def codes(self):
        """The set of (check, code) pairs found."""
        return {(f.check, f.code) for f in self.findings}

    def by_gate(self, gate):
        """The findings of one gate: 'structure' or 'conformity'."""
        return tuple(f for f in self.findings if f.gate == gate)


def _text(value):
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(_text(v) for v in value) + "]"
    if isinstance(value, dict):
        return _literal_text(value)
    return str(value)


def _literal_text(lit):
    parts = [f"{k}={lit[k]}" for k in ("int", "rat", "text", "bool") if k in lit]
    return "{" + ", ".join(parts) + "}"


class _Findings:
    def __init__(self):
        self.rows = []

    def add(self, check, code, rule_table, row, column="", expected="", actual="", reason=""):
        row = row or {}
        key = "/".join(_text(row.get(c)) for c in PRIMARY_KEYS.get(rule_table, ()))
        gate = "conformity" if (check, code) in CONFORMITY_CODES else "structure"
        self.rows.append(Finding(check, code, gate, _text(row.get("ruleset_id")), rule_table, key,
                                 column, _text(expected), _text(actual), reason))


def _rs(row):
    return (row.get("ruleset_id"), row.get("version"))


def _sig(col):
    """The comparable value kind of a column: (type, list item type, unit)."""
    return (col.get("column_type"), col.get("list_item_type"), col.get("unit"))


def _scalar_sig(field):
    return (field.get("scalar_type"), field.get("scalar_list_item_type"), field.get("scalar_unit"))


def _valid_unit(unit):
    return isinstance(unit, str) and (unit in PLAIN_UNITS or bool(_PARAM_UNIT.fullmatch(unit)))


def _has_cycle(graph):
    """True if the directed graph {node: [nodes]} has a cycle (iterative DFS)."""
    state = {}
    for start in sorted(graph, key=repr):
        if start in state:
            continue
        stack = [(start, iter(graph.get(start, ())))]
        state[start] = 1
        while stack:
            node, children = stack[-1]
            for child in children:
                if state.get(child) == 1:
                    return True
                if child not in state:
                    state[child] = 1
                    stack.append((child, iter(graph.get(child, ()))))
                    break
            else:
                state[node] = 2
                stack.pop()
    return False


class _Model:
    """Indexes of the rule document. Duplicated keys keep their first row (S.K1 reports them)."""

    def __init__(self, payload, reference):
        self.p = payload
        self.ref = reference
        self.rulesets = {}
        for r in payload["rulesets"]:
            self.rulesets.setdefault(_rs(r), r)
        versions = {}
        for rs_id, ver in self.rulesets:
            versions.setdefault(rs_id, set()).add(ver)
        self.versions = versions
        self.tables = {}
        for r in payload["tables"]:
            self.tables.setdefault(_rs(r) + (r["table"],), r)
        self.cols = {}
        for r in payload["columns"]:
            self.cols.setdefault(_rs(r) + (r["table"],), {}).setdefault(r["column"], r)
        self.bundles = {}
        for r in payload["bundles"]:
            self.bundles.setdefault(_rs(r) + (r["bundle"],), {}).setdefault(r["field"], r)
        self.commands = {}
        for r in payload["commands"]:
            self.commands.setdefault(_rs(r), {}).setdefault(r["command"], r)
        self.sections = {}
        for r in payload["sections"]:
            self.sections.setdefault(_rs(r) + (r["bundle"],), r)
        self.writers = {}
        for r in payload["section_writers"]:
            self.writers.setdefault(_rs(r) + (r["bundle"],), []).append(r)
        self.conditions = {}
        for r in payload["conditions"]:
            self.conditions.setdefault(_rs(r) + (r["table"], r["column"]), r)
        self.edges = {}
        for r in payload["edges"]:
            self.edges.setdefault(r["edge_id"], r)
        self.steps = {}
        for r in payload["edge_steps"]:
            self.steps.setdefault((r["edge_id"], r["pipeline"]), {}).setdefault(r["step"], r)
        self.maps = {}
        for r in payload["edge_maps"]:
            self.maps.setdefault((r["edge_id"], r["pipeline"]), []).append(r)
        self.arch_tables = {}
        for r in reference["tables"]:
            self.arch_tables.setdefault(r["architecture_id"], r)
        self.arch_cols = {}
        for r in reference["columns"]:
            self.arch_cols.setdefault(r["architecture_id"], {}).setdefault(r["column"], r)
        self.arch_fks, self.arch_conds, self.arch_rels = {}, {}, {}
        for r in reference["foreign_keys"]:
            self.arch_fks.setdefault(r["architecture_id"], []).append(r)
        for r in reference["conditions"]:
            self.arch_conds.setdefault(r["architecture_id"], []).append(r)
        for r in reference["relations"]:
            self.arch_rels.setdefault(r["architecture_id"], []).append(r)
        self.arch_cmds = {}
        for r in reference["commands"]:
            self.arch_cmds.setdefault((r["component"], r["command"]), r)
        self.arch_fields = {}
        for r in reference["bundle_fields"]:
            self.arch_fields.setdefault((r["component"], r["bundle"]), {}).setdefault(r["field"], r)
        self.arch_ops = {(r["component"], r["operation_id"]) for r in reference["operations"]}
        self.arch_cmd_ops = {}
        for r in reference["operations"]:
            self.arch_cmd_ops.setdefault((r["component"], r["command"]), set()).add(r["operation_id"])
        self.scope = {(r["component"], r["command"]): r for r in reference["scope"]}
        self.arch_field_conds = {}
        for r in reference["field_conditions"]:
            self.arch_field_conds.setdefault((r["component"], r["bundle"]), []).append(r)

    def resolve(self, ruleset_id):
        """(ruleset_id, version) if the document has exactly one version of it, else None."""
        vers = self.versions.get(ruleset_id, set())
        return (ruleset_id, next(iter(vers))) if len(vers) == 1 else None

    def component(self, rs):
        comps = {c["component"] for c in self.commands.get(rs, {}).values()}
        return next(iter(comps)) if len(comps) == 1 else None

    def column(self, rs, ref):
        """Resolve 'Table.column' within rule set rs: (table, column row) or (None, None)."""
        if not isinstance(ref, str) or ref.count(".") != 1:
            return None, None
        table, column = ref.split(".")
        return table, self.cols.get(rs + (table,), {}).get(column)

    def table_fields(self, bundle_key):
        """{table: field row} of the table fields of a bundle."""
        return {f.get("table"): f for f in self.bundles.get(bundle_key, {}).values()
                if f.get("field_kind") == "table" and "table" in f}

    def scalar_fields(self, bundle_key):
        return {name: f for name, f in self.bundles.get(bundle_key, {}).items()
                if f.get("field_kind") == "scalar"}

    def command_for(self, rs, bundle, side):
        """The command of rule set rs whose request (side='request') or result bundle is bundle."""
        found = [c for c in self.commands.get(rs, {}).values() if c.get(side + "_bundle") == bundle]
        return found


# ------------------------------------------------------------------ S.K1
def check_k1(m, f):
    for name, field, _ in RULE_TABLES + REFERENCE_TABLES:
        source = m.ref if any(name == n for n, _, _ in REFERENCE_TABLES) else m.p
        seen = set()
        for row in source[field]:
            key = tuple(_text(row.get(c)) for c in PRIMARY_KEYS[name])
            if key in seen:
                f.add("K1", "duplicate-key", name, row, reason="this primary key occurs more than once")
            seen.add(key)
    rule_ids = set()
    positions = set()
    for col in m.p["columns"]:
        if col["rule_id"] in rule_ids:
            f.add("K1", "duplicate-rule-id", "ColumnRule", col, "rule_id", actual=col["rule_id"],
                  reason="rule_id is used by another column")
        rule_ids.add(col["rule_id"])
        pos = _rs(col) + (col["table"], col["position"])
        if pos in positions:
            f.add("K1", "duplicate-position", "ColumnRule", col, "position", actual=col["position"],
                  reason="two columns of the table share a position")
        positions.add(pos)
    for name, field, _ in RULE_TABLES:
        if name in ("RuleSet", "Edge", "EdgeStep", "EdgeMap"):
            continue
        for row in m.p[field]:
            if _rs(row) not in m.rulesets:
                f.add("K1", "orphan-ruleset", name, row, "ruleset_id", reason="no RuleSet row for this rule set")
    for field, name in (("columns", "ColumnRule"), ("foreign_keys", "ForeignKeyRule"),
                        ("conditions", "ConditionRule"), ("relations", "RelationRule")):
        for row in m.p[field]:
            if _rs(row) in m.rulesets and _rs(row) + (row["table"],) not in m.tables:
                f.add("K1", "orphan-table", name, row, "table", actual=row["table"],
                      reason="no TableRule for this table")
    for row in m.p["section_writers"]:
        if _rs(row) in m.rulesets and _rs(row) + (row["bundle"],) not in m.sections:
            f.add("K1", "orphan-section", "SectionWriter", row, "bundle", actual=row["bundle"],
                  reason="no SectionRule for this bundle")
    for field, name in (("edge_steps", "EdgeStep"), ("edge_maps", "EdgeMap")):
        for row in m.p[field]:
            if row["edge_id"] not in m.edges:
                f.add("K1", "orphan-edge", name, row, "edge_id", actual=row["edge_id"],
                      reason="no Edge row for this edge")
    for rs in m.rulesets:
        tables = {t for (r, v, t) in m.tables if (r, v) == rs}
        bundles = {b for (r, v, b) in m.bundles if (r, v) == rs}
        for name in sorted(tables & bundles):
            f.add("K1", "name-collision", "RuleSet", m.rulesets[rs], "table", actual=name,
                  reason="a table and a bundle share a name (one type namespace in the generated registry)")
    for rs_id, vers in m.versions.items():
        if len(vers) > 1:
            f.add("K1", "ambiguous-ruleset", "RuleSet", m.rulesets[(rs_id, min(vers))], "version",
                  actual=sorted(vers), reason="one document holds several versions of a rule set")


# ------------------------------------------------------------------ S.K2
def check_k2(m, f):
    for name, field, _ in RULE_TABLES:
        for row in m.p[field]:
            for column in ID_COLUMNS:
                value = row.get(column)
                items = value if isinstance(value, list) else [value] if value is not None else []
                for item in items:
                    if not _ID.fullmatch(item):
                        f.add("K2", "bad-id", name, row, column, "an ID", item,
                              "IDs are [A-Za-z0-9][A-Za-z0-9_.-]*, at most 64 characters")
            for column in NAT_COLUMNS:
                if column in row and row[column] < 0:
                    f.add("K2", "bad-number", name, row, column, ">= 0", row[column], "a NAT column")
            for column in ("version", "schema_version"):
                if column in row and not _SEMVER.fullmatch(row[column]):
                    f.add("K2", "bad-version", name, row, column, "X.Y.Z", row[column], "")
    for rs in m.p["rulesets"]:
        if not _SCHEMA.fullmatch(rs["schema"]):
            f.add("K2", "bad-name", "RuleSet", rs, "schema", "[a-z][a-z0-9_.-]*", rs["schema"],
                  "the generated registry's schema name")
    names = [("TableRule", r, "table", r["table"], "type") for r in m.p["tables"]]
    names += [("BundleRule", r, "bundle", r["bundle"], "type") for r in m.p["bundles"]]
    names += [("ColumnRule", r, "column", r["column"], "field") for r in m.p["columns"]]
    names += [("BundleRule", r, "field", r["field"], "bundle-field") for r in m.p["bundles"]]
    for table, row, column, value, kind in names:
        if kind == "type":
            ok = bool(_TYPE_NAME.fullmatch(value)) and value not in RESERVED_TYPE_NAMES
            expected = "[A-Z][A-Za-z0-9]*, not reserved"
        else:
            ok = bool(_FIELD_NAME.fullmatch(value)) and value != "type"
            expected = "[a-z][a-z0-9_]*, not 'type'"
            if kind == "bundle-field" and value in RESERVED_BUNDLE_FIELDS:
                ok, expected = False, "not the reserved field 'sources'"
        if not ok:
            f.add("K2", "bad-name", table, row, column, expected, value,
                  "the name becomes an INFRA-01 type or field name")
    for col in m.p["columns"]:
        ctype, item = col["column_type"], col.get("list_item_type")
        if ctype not in TYPES:
            f.add("K2", "bad-type", "ColumnRule", col, "column_type", TYPES, ctype,
                  "OFFSET is expressed by a RelationRule" if ctype == "OFFSET" else "not a §G.1.2 type")
        if (ctype == "LIST") != (item is not None):
            f.add("K2", "list-item-mismatch", "ColumnRule", col, "list_item_type",
                  "present iff type = LIST", item, "")
        elif item is not None and item not in SCALAR_TYPES:
            f.add("K2", "bad-list-item-type", "ColumnRule", col, "list_item_type", SCALAR_TYPES, item,
                  "lists hold scalars only")
        if not _valid_unit(col["unit"]):
            f.add("K2", "bad-unit", "ColumnRule", col, "unit", "a §G.1.3 unit", col["unit"], "")
        if col["presence"] not in PRESENCE:
            f.add("K2", "bad-presence", "ColumnRule", col, "presence", PRESENCE, col["presence"], "")
        is_enum = ctype == "ENUM" or (ctype == "LIST" and item == "ENUM")
        values = col.get("enum_values")
        if is_enum != (values is not None):
            f.add("K2", "enum-values-mismatch", "ColumnRule", col, "enum_values",
                  "present iff the type (or list item type) is ENUM", values, "")
        elif values is not None and (not values or len(set(values)) != len(values)):
            f.add("K2", "bad-enum-values", "ColumnRule", col, "enum_values", "non-empty, unique", values, "")
        for con in col["constraints"]:
            if con not in NUMERIC_CONSTRAINTS + LIST_CONSTRAINTS:
                f.add("K2", "unknown-constraint", "ColumnRule", col, "constraints", "the S.C catalogue", con, "")
            elif con in NUMERIC_CONSTRAINTS and ctype not in NUMERIC_TYPES:
                f.add("K2", "constraint-unsuitable", "ColumnRule", col, "constraints",
                      "a numeric type", ctype, f"{con} needs a numeric column")
            elif con in LIST_CONSTRAINTS and ctype != "LIST":
                f.add("K2", "constraint-unsuitable", "ColumnRule", col, "constraints",
                      "LIST", ctype, f"{con} needs a list column")
            elif con == "S.C.strictly-increasing" and item not in NUMERIC_TYPES:
                f.add("K2", "constraint-unsuitable", "ColumnRule", col, "constraints",
                      "a numeric list item type", item, "strictly increasing needs ordered items")


# ------------------------------------------------------------------ S.K3
def check_k3(m, f):
    for key, table in m.tables.items():
        cols = m.cols.get(key, {})
        keys = table["key_columns"]
        if not keys:
            f.add("K3", "empty-key", "TableRule", table, "key_columns", "non-empty", keys, "")
        if len(set(keys)) != len(keys):
            f.add("K3", "duplicate-key-column", "TableRule", table, "key_columns", "unique", keys, "")
        for name in dict.fromkeys(keys):
            col = cols.get(name)
            if col is None:
                f.add("K3", "missing-key-column", "TableRule", table, "key_columns",
                      "a ColumnRule", name, "the key column does not exist")
                continue
            if col["presence"] != "required":
                f.add("K3", "key-not-required", "ColumnRule", col, "presence", "required",
                      col["presence"], "key columns are required")
            if col["column_type"] == "LIST":
                f.add("K3", "key-is-list", "ColumnRule", col, "column_type", "not LIST", col["column_type"], "")
            elif col["column_type"] not in KEY_COLUMN_TYPES:
                f.add("K3", "key-type", "ColumnRule", col, "column_type", KEY_COLUMN_TYPES, col["column_type"],
                      "a key column must be carried by a KeyPart (int, rat or text); KEY columns may be non-key")
        for name, col in sorted(cols.items()):
            if col["is_key"] != (name in keys):
                f.add("K3", "is-key-mismatch", "ColumnRule", col, "is_key", name in keys,
                      col["is_key"], "is_key must agree with key_columns")


# ------------------------------------------------------------------ S.K4
def check_k4(m, f):
    for fk in m.p["foreign_keys"]:
        rs = _rs(fk)
        if rs + (fk["table"],) not in m.tables:
            continue                                   # S.K1 orphan-table
        if fk["presence"] not in FIELD_PRESENCE:
            f.add("K4", "bad-enum", "ForeignKeyRule", fk, "presence", FIELD_PRESENCE, fk["presence"], "")
        if fk["scope"] not in FK_SCOPES:
            f.add("K4", "bad-enum", "ForeignKeyRule", fk, "scope", FK_SCOPES, fk["scope"], "")
        cols = m.cols.get(rs + (fk["table"],), {})
        columns = fk["columns"]
        if not columns or len(set(columns)) != len(columns):
            f.add("K4", "bad-columns", "ForeignKeyRule", fk, "columns", "non-empty, unique", columns, "")
            continue
        missing = [c for c in columns if c not in cols]
        if missing:
            f.add("K4", "unknown-column", "ForeignKeyRule", fk, "columns", "columns of " + fk["table"],
                  missing, "")
            continue
        target = m.tables.get(rs + (fk["target_table"],))
        if target is None:
            f.add("K4", "unknown-target", "ForeignKeyRule", fk, "target_table", "a table of the rule set",
                  fk["target_table"], "")
            continue
        if fk["target_columns"] != target["key_columns"]:
            f.add("K4", "target-not-key", "ForeignKeyRule", fk, "target_columns", target["key_columns"],
                  fk["target_columns"], "the target columns must be the target's key, in order")
            continue
        if len(columns) != len(fk["target_columns"]):
            f.add("K4", "arity-mismatch", "ForeignKeyRule", fk, "columns", len(fk["target_columns"]),
                  len(columns), "one referencing column per target key column")
            continue
        tcols = m.cols.get(rs + (fk["target_table"],), {})
        for here, there in zip(columns, fk["target_columns"]):
            if there in tcols and _sig(cols[here]) != _sig(tcols[there]):
                f.add("K4", "type-mismatch", "ForeignKeyRule", fk, "columns", _sig(tcols[there]),
                      _sig(cols[here]), f"{here} and {fk['target_table']}.{there} differ in type or unit")


# ------------------------------------------------------------------ S.K5
def check_k5(m, f):
    graph = {}
    for cond in m.p["conditions"]:
        key = _rs(cond) + (cond["table"],)
        if key not in m.tables:
            continue                                   # S.K1 orphan-table
        cols = m.cols.get(key, {})
        col, when = cols.get(cond["column"]), cols.get(cond["when_column"])
        if col is None:
            f.add("K5", "unknown-column", "ConditionRule", cond, "column", "a column of the table",
                  cond["column"], "")
            continue
        if col["presence"] != "conditional":
            f.add("K5", "not-conditional", "ConditionRule", cond, "column", "presence conditional",
                  col["presence"], "")
        if when is None:
            f.add("K5", "unknown-when-column", "ConditionRule", cond, "when_column",
                  "a column of the same table", cond["when_column"], "")
            continue
        graph.setdefault(key + (cond["column"],), []).append(key + (cond["when_column"],))
        if when["column_type"] == "ENUM":
            allowed = when.get("enum_values") or []
        elif when["column_type"] == "BOOL":
            allowed = ["true", "false"]
        else:
            f.add("K5", "bad-when-type", "ConditionRule", cond, "when_column", "ENUM or BOOL",
                  when["column_type"], "")
            continue
        bad = [v for v in cond["when_values"] if v not in allowed]
        if bad or not cond["when_values"]:
            f.add("K5", "bad-when-value", "ConditionRule", cond, "when_values", allowed,
                  cond["when_values"], "values must be typed members of the when_column's values")
    for key, cols in m.cols.items():
        if key not in m.tables:
            continue
        for name, col in sorted(cols.items()):
            if col["presence"] == "conditional" and key + (name,) not in m.conditions:
                f.add("K5", "missing-condition", "ColumnRule", col, "presence", "a ConditionRule",
                      "none", "a conditional column needs its condition")
    if _has_cycle(graph):
        any_rs = next(iter(sorted(graph)))
        f.add("K5", "cycle", "ConditionRule", {"ruleset_id": any_rs[0]}, "when_column",
              "an acyclic dependency graph", "a cycle", "conditions depend on each other in a cycle")


# ------------------------------------------------------------------ S.K6
def check_k6(m, f):
    for bkey, fields in m.bundles.items():
        rs = bkey[:2]
        if rs not in m.rulesets:
            continue                                   # S.K1 orphan-ruleset
        tables_seen = {}
        for name, row in sorted(fields.items()):
            kind = row["field_kind"]
            if kind not in FIELD_KINDS:
                f.add("K6", "bad-field-kind", "BundleRule", row, "field_kind", FIELD_KINDS, kind, "")
                continue
            if row["presence"] not in BUNDLE_PRESENCE:
                f.add("K6", "bad-presence", "BundleRule", row, "presence", BUNDLE_PRESENCE, row["presence"], "")
            scalar_cols = [c for c in ("scalar_type", "scalar_list_item_type", "scalar_enum_values",
                                       "scalar_unit") if c in row]
            table_cols = [c for c in ("table", "min_rows", "max_rows") if c in row]
            if kind == "table":
                if scalar_cols:
                    f.add("K6", "field-kind-columns", "BundleRule", row, scalar_cols[0], "absent",
                          scalar_cols, "a table field has no scalar columns")
                if "table" not in row or "min_rows" not in row:
                    f.add("K6", "table-field-incomplete", "BundleRule", row, "table",
                          "table and min_rows", table_cols, "")
                    continue
                if rs + (row["table"],) not in m.tables:
                    f.add("K6", "unknown-table", "BundleRule", row, "table", "a table of the rule set",
                          row["table"], "")
                if row["table"] in tables_seen:
                    f.add("K6", "table-in-two-fields", "BundleRule", row, "table",
                          "at most one field per table", [tables_seen[row["table"]], name], "")
                tables_seen.setdefault(row["table"], name)
                if "max_rows" in row and row["min_rows"] > row["max_rows"]:
                    f.add("K6", "min-gt-max", "BundleRule", row, "max_rows", f">= {row['min_rows']}",
                          row["max_rows"], "")
            else:
                if table_cols:
                    f.add("K6", "field-kind-columns", "BundleRule", row, table_cols[0], "absent",
                          table_cols, "a scalar field has no table columns")
                if "scalar_type" not in row or "scalar_unit" not in row:
                    f.add("K6", "scalar-field-incomplete", "BundleRule", row, "scalar_type",
                          "scalar_type and scalar_unit", scalar_cols, "")
                    continue
                stype, item = row["scalar_type"], row.get("scalar_list_item_type")
                if stype not in SCALAR_TYPES + ("LIST",):
                    f.add("K6", "bad-scalar-type", "BundleRule", row, "scalar_type",
                          SCALAR_TYPES + ("LIST",), stype, "")
                if not _valid_unit(row["scalar_unit"]):
                    f.add("K6", "bad-scalar-unit", "BundleRule", row, "scalar_unit", "a §G.1.3 unit",
                          row["scalar_unit"], "")
                if (stype == "LIST") != (item is not None) or (item is not None and item not in SCALAR_TYPES):
                    f.add("K6", "scalar-list-mismatch", "BundleRule", row, "scalar_list_item_type",
                          "a scalar item type iff scalar_type = LIST", item, "")
                is_enum = stype == "ENUM" or item == "ENUM"
                values = row.get("scalar_enum_values")
                if is_enum != bool(values) or (values and len(set(values)) != len(values)):
                    f.add("K6", "scalar-enum-mismatch", "BundleRule", row, "scalar_enum_values",
                          "non-empty unique values iff ENUM", values, "")


def _controller(m, bkey, fc):
    """(controller field row, its value rule: (type, enum values)) or a finding code."""
    fields = m.bundles.get(bkey, {})
    controller = fields.get(fc["when_field"])
    if controller is None:
        return "unknown-controller", None
    if controller.get("field_kind") == "scalar":
        if "when_column" in fc:
            return "unknown-controller", None
        return controller, (controller.get("scalar_type"), controller.get("scalar_enum_values") or [])
    if "when_column" not in fc:
        return "unknown-controller", None
    col = m.cols.get(bkey[:2] + (controller.get("table"),), {}).get(fc["when_column"])
    if col is None:
        return "unknown-controller", None
    return controller, (col["column_type"], col.get("enum_values") or [])


def check_field_conditions(m, f):
    """CR-07: every conditional bundle field has exactly one valid condition; the conditions are acyclic."""
    graph = {}
    for fc in m.p["field_conditions"]:
        bkey = _rs(fc) + (fc["bundle"],)
        if _rs(fc) not in m.rulesets:
            continue                                   # S.K1 orphan-ruleset
        field = m.bundles.get(bkey, {}).get(fc["field"])
        if field is None or field.get("presence") != "conditional":
            f.add("K6", "not-conditional-field", "FieldConditionRule", fc, "field", "a conditional field of the bundle",
                  fc["field"], "a field condition needs a field of presence conditional")
            continue
        controller, rule = _controller(m, bkey, fc)
        if rule is None:
            f.add("K6", "unknown-controller", "FieldConditionRule", fc, "when_field",
                  "a scalar field, or a table field and one of its columns (when_column)",
                  [fc["when_field"], fc.get("when_column")], "")
            continue
        graph.setdefault(bkey + (fc["field"],), []).append(bkey + (fc["when_field"],))
        if controller.get("field_kind") == "table" and controller.get("max_rows") != 1:
            f.add("K6", "controller-not-singleton", "FieldConditionRule", fc, "when_field", "max_rows = 1",
                  controller.get("max_rows"), "a controlling table field has at most one row")
        ctype, values = rule
        if ctype == "BOOL":
            allowed = ["true", "false"]
        elif ctype == "ENUM":
            allowed = values
        else:
            f.add("K6", "bad-controller-type", "FieldConditionRule", fc, "when_field", "ENUM or BOOL", ctype, "")
            continue
        bad = [v for v in fc["when_values"] if v not in allowed]
        if bad or not fc["when_values"]:
            f.add("K6", "bad-controller-value", "FieldConditionRule", fc, "when_values", allowed, fc["when_values"],
                  "values must be typed members of the controller's values")
    have = {_rs(fc) + (fc["bundle"], fc["field"]) for fc in m.p["field_conditions"]}
    for bkey, fields in sorted(m.bundles.items(), key=lambda kv: repr(kv[0])):
        for name, row in sorted(fields.items()):
            if row.get("presence") == "conditional" and bkey + (name,) not in have:
                f.add("K6", "missing-field-condition", "BundleRule", row, "presence", "a FieldConditionRule", "none",
                      "a conditional field needs its condition")
    if _has_cycle(graph):
        f.add("K6", "field-condition-cycle", "FieldConditionRule", {}, "when_field", "an acyclic dependency graph",
              "a cycle", "field conditions depend on each other in a cycle")


# ------------------------------------------------------------------ S.K7
def check_k7(m, f):
    for rel in m.p["relations"]:
        key = _rs(rel) + (rel["table"],)
        if key not in m.tables:
            continue                                   # S.K1 orphan-table
        if rel["op"] not in RELATION_OPS:
            f.add("K7", "bad-op", "RelationRule", rel, "op", RELATION_OPS, rel["op"], "")
        if rel["left"] == rel["right"]:
            f.add("K7", "same-column", "RelationRule", rel, "right", "a different column", rel["right"], "")
        cols = m.cols.get(key, {})
        left, right = cols.get(rel["left"]), cols.get(rel["right"])
        if left is None or right is None:
            f.add("K7", "unknown-column", "RelationRule", rel, "left" if left is None else "right",
                  "a column of the table", rel["left"] if left is None else rel["right"], "")
            continue
        if left["column_type"] not in RATIONAL_TYPES or right["column_type"] not in RATIONAL_TYPES:
            f.add("K7", "not-rational", "RelationRule", rel, "left", RATIONAL_TYPES,
                  [left["column_type"], right["column_type"]], "relations compare rational columns")
        if left["unit"] != right["unit"]:
            f.add("K7", "unit-mismatch", "RelationRule", rel, "right", left["unit"], right["unit"], "")


# ------------------------------------------------------------------ S.K8
def _literal_kind(lit):
    present = [k for k in ("int", "rat", "text", "bool") if k in lit]
    return present[0] if len(present) == 1 else None


def _literal_fits(lit, col):
    kind = _literal_kind(lit)
    ctype = col["column_type"]
    if ctype in INTEGER_TYPES:
        return kind == "int"
    if ctype in RATIONAL_TYPES:
        return kind == "rat"
    if ctype == "BOOL":
        return kind == "bool"
    if ctype == "ENUM":
        return kind == "text" and lit["text"] in (col.get("enum_values") or [])
    if ctype in TEXT_TYPES:
        return kind == "text"
    return False                                       # LIST and KEY columns are never filtered


def _literal_key(lit):
    kind = _literal_kind(lit)
    return (kind, str(lit[kind])) if kind else None


def _check_literals(f, step, column, literals, col):
    ok = True
    for lit in literals:
        if _literal_kind(lit) is None:
            f.add("K8", "bad-literal", "EdgeStep", step, column, "exactly one of int, rat, text, bool",
                  lit, "")
            ok = False
        elif col is not None and not _literal_fits(lit, col):
            f.add("K8", "literal-type", "EdgeStep", step, column, _sig(col), lit,
                  "the literal does not fit the column's type or values")
            ok = False
    return ok


def _check_pipeline(m, f, edge, src, steps):
    """Check the ordered steps of one pipeline; return (tables in its tuples, last expect cardinality)."""
    src_tables = m.table_fields(src)
    tuples = []                                        # tables in the tuples, in order
    last_card, structural_since_expect = None, False
    for number in sorted(steps):
        step = steps[number]
        op = step["op"]
        if op not in STEP_OPS:
            f.add("K8", "bad-op", "EdgeStep", step, "op", STEP_OPS, op, "")
            continue
        wrong = [c for c in OPTIONAL_STEP_COLUMNS if (c in step) != (c in STEP_COLUMNS[op])]
        if wrong:
            f.add("K8", "step-columns", "EdgeStep", step, wrong[0], STEP_COLUMNS[op],
                  [c for c in OPTIONAL_STEP_COLUMNS if c in step], f"the columns of a '{op}' step")
            continue
        if not tuples and op != "start":
            f.add("K8", "first-not-start", "EdgeStep", step, "op", "start", op, "a pipeline begins with start")
            continue
        if tuples and op == "start":
            f.add("K8", "second-start", "EdgeStep", step, "op", "join", op, "one start per pipeline")
            continue
        if op in ("start", "join"):
            table = step["table"]
            if table not in src_tables:
                f.add("K8", "table-not-in-bundle", "EdgeStep", step, "table",
                      "a table field of " + edge["from_bundle"], table, "")
                continue
            if table in tuples:
                f.add("K8", "table-twice", "EdgeStep", step, "table", "a new table", table, "")
                continue
            if op == "join":
                left, right = step["on_left"], step["on_right"]
                if not left or len(left) != len(right):
                    f.add("K8", "join-arity", "EdgeStep", step, "on_right", len(left), len(right),
                          "pairwise join columns, at least one")
                    continue
                bad = False
                for l_ref, r_ref in zip(left, right):
                    l_tab, l_col = m.column(src[:2], l_ref)
                    r_tab, r_col = m.column(src[:2], r_ref)
                    if l_col is None or l_tab not in tuples:
                        f.add("K8", "unknown-reference", "EdgeStep", step, "on_left",
                              "a column of " + _text(tuples), l_ref, "")
                        bad = True
                    elif r_col is None or r_tab != table:
                        f.add("K8", "unknown-reference", "EdgeStep", step, "on_right",
                              "a column of " + table, r_ref, "")
                        bad = True
                    elif _sig(l_col) != _sig(r_col):
                        f.add("K8", "join-type", "EdgeStep", step, "on_right", _sig(l_col), _sig(r_col),
                              f"{l_ref} and {r_ref} differ in type or unit")
                        bad = True
                if bad:
                    continue
            tuples.append(table)
            structural_since_expect = True
            continue
        if op == "expect":
            if step["cardinality"] not in CARDINALITIES:
                f.add("K8", "bad-cardinality", "EdgeStep", step, "cardinality", CARDINALITIES,
                      step["cardinality"], "")
                continue
            last_card, structural_since_expect = step["cardinality"], False
            continue
        c_tab, col = m.column(src[:2], step["column"])
        if col is None or c_tab not in tuples:
            f.add("K8", "unknown-reference", "EdgeStep", step, "column", "a column of " + _text(tuples),
                  step["column"], "")
            continue
        if op == "filter":
            if not step["values"]:
                f.add("K8", "bad-literal", "EdgeStep", step, "values", "at least one value", [], "")
            _check_literals(f, step, "values", step["values"], col)
            continue
        # status
        if step["scope"] != "each":
            f.add("K8", "bad-scope", "EdgeStep", step, "scope", "each", step["scope"], "")
        if not step["ok_values"]:
            f.add("K8", "bad-literal", "EdgeStep", step, "ok_values", "at least one value", [], "")
        good = _check_literals(f, step, "ok_values", step["ok_values"], col)
        good = _check_literals(f, step, "blocked_values", step["blocked_values"], col) and good
        if good:
            overlap = ({_literal_key(x) for x in step["ok_values"]}
                       & {_literal_key(x) for x in step["blocked_values"]})
            if overlap:
                f.add("K8", "status-overlap", "EdgeStep", step, "blocked_values", "disjoint from ok_values",
                      sorted(v for _, v in overlap), "")
    return tuples, (None if structural_since_expect else last_card)


def _check_map(m, f, mp, src, dst, tuples, card):
    if mp["to_kind"] not in TO_KINDS:
        f.add("K8", "bad-to-kind", "EdgeMap", mp, "to_kind", TO_KINDS, mp["to_kind"], "")
        return
    s_tab, s_col = m.column(src[:2], mp["from"])
    if s_col is None or s_tab not in tuples:
        f.add("K8", "unknown-reference", "EdgeMap", mp, "from", "a column of " + _text(tuples), mp["from"], "")
        return
    if card is None:
        f.add("K8", "map-not-expected", "EdgeMap", mp, "from", "an expect after the last start or join",
              "none", "the map's source cardinality is not established")
        return
    if mp["to_kind"] == "scalar":
        extra = [c for c in ("to_table", "to_column", "to_key", "key_columns") if c in mp]
        if extra or "to_field" not in mp:
            f.add("K8", "map-columns", "EdgeMap", mp, "to_field", "to_field only", extra, "")
            return
        if card not in SCALAR_CARDINALITIES:
            f.add("K8", "map-cardinality", "EdgeMap", mp, "from", SCALAR_CARDINALITIES, card,
                  "a scalar field takes at most one value")
        field = m.scalar_fields(dst).get(mp["to_field"])
        if field is None:
            f.add("K8", "map-bad-destination", "EdgeMap", mp, "to_field",
                  "a scalar field of " + dst[2], mp["to_field"], "")
            return
        if _sig(s_col) != _scalar_sig(field):
            f.add("K8", "map-type", "EdgeMap", mp, "to_field", _scalar_sig(field), _sig(s_col), "")
        return
    if "to_field" in mp or "to_table" not in mp or "to_column" not in mp or "to_key" not in mp \
            or ("key_columns" in mp) != (mp["to_key"] == "from-columns"):
        f.add("K8", "map-columns", "EdgeMap", mp, "to_table",
              "to_table, to_column, to_key; key_columns iff from-columns",
              [c for c in ("to_table", "to_column", "to_field", "to_key", "key_columns") if c in mp], "")
        return
    if mp["to_table"] not in m.table_fields(dst):
        f.add("K8", "map-bad-destination", "EdgeMap", mp, "to_table", "a table field of " + dst[2],
              mp["to_table"], "")
        return
    d_table = m.tables.get(dst[:2] + (mp["to_table"],))
    d_cols = m.cols.get(dst[:2] + (mp["to_table"],), {})
    d_col = d_cols.get(mp["to_column"])
    if d_table is None or d_col is None:
        f.add("K8", "map-bad-destination", "EdgeMap", mp, "to_column", "a column of " + mp["to_table"],
              mp["to_column"], "")
        return
    if d_col["is_key"]:
        f.add("K8", "map-to-key", "EdgeMap", mp, "to_column", "a non-key column", mp["to_column"],
              "key columns come from the destination key, never from cells")
        return
    if _sig(s_col) != _sig(d_col):
        f.add("K8", "map-type", "EdgeMap", mp, "to_column", _sig(d_col), _sig(s_col), "")
    if mp["to_key"] not in TO_KEYS:
        f.add("K8", "bad-to-key", "EdgeMap", mp, "to_key", TO_KEYS, mp["to_key"], "")
        return
    d_key = [_sig(d_cols[c]) for c in d_table["key_columns"] if c in d_cols]
    s_table = m.tables.get(src[:2] + (s_tab,))
    if s_table is None:
        return                                         # S.K6 unknown-table already reports it
    s_cols = m.cols.get(src[:2] + (s_tab,), {})
    s_key = [_sig(s_cols[c]) for c in s_table["key_columns"] if c in s_cols]
    if mp["to_key"] == "same-key":
        built = s_key
    elif mp["to_key"] == "fixture-qualified":
        built = [("ID", None, "—")] + s_key
    else:
        built = []
        for ref in mp["key_columns"]:
            k_tab, k_col = m.column(src[:2], ref)
            if k_col is None or k_tab not in tuples:
                f.add("K8", "unknown-reference", "EdgeMap", mp, "key_columns", "a column of " + _text(tuples),
                      ref, "")
                return
            built.append(_sig(k_col))
    if built != d_key:
        f.add("K8", "key-mismatch", "EdgeMap", mp, "to_key", d_key, built,
              f"the {mp['to_key']} key does not match {mp['to_table']}'s key in types and units")


def check_k8(m, f):
    graph = {}
    targets = {}                                       # destination bundle key -> edges
    for edge_id, edge in sorted(m.edges.items()):
        src_rs, dst_rs = m.resolve(edge["from_ruleset"]), m.resolve(edge["to_ruleset"])
        bad = False
        for side, rs, bundle in (("from", src_rs, edge["from_bundle"]), ("to", dst_rs, edge["to_bundle"])):
            if rs is None:
                f.add("K8", "unknown-ruleset", "Edge", edge, side + "_ruleset", "one rule set of the document",
                      edge[side + "_ruleset"], "")
                bad = True
            elif rs + (bundle,) not in m.bundles:
                f.add("K8", "unknown-bundle", "Edge", edge, side + "_bundle", "a bundle of the rule set",
                      bundle, "")
                bad = True
        if bad:
            continue
        src, dst = src_rs + (edge["from_bundle"],), dst_rs + (edge["to_bundle"],)
        producers = m.command_for(src_rs, edge["from_bundle"], "result")
        consumers = m.command_for(dst_rs, edge["to_bundle"], "request")
        if not producers:
            f.add("K8", "from-not-result", "Edge", edge, "from_bundle", "a command's result bundle",
                  edge["from_bundle"], "edges read published results only")
        if not consumers:
            f.add("K8", "to-not-request", "Edge", edge, "to_bundle", "a command's request bundle",
                  edge["to_bundle"], "edges feed requests only")
        for p in producers:
            for c in consumers:
                graph.setdefault(src_rs + (p["command"],), []).append(dst_rs + (c["command"],))
        targets.setdefault(dst, []).append(edge_id)
        pipelines = sorted(p for (e, p) in m.steps if e == edge_id)
        for pipeline in pipelines:
            tuples, card = _check_pipeline(m, f, edge, src, m.steps[(edge_id, pipeline)])
            for mp in sorted(m.maps.get((edge_id, pipeline), []), key=lambda r: r["item"]):
                _check_map(m, f, mp, src, dst, tuples, card)
        for (e, pipeline), maps in sorted(m.maps.items()):
            if e == edge_id and pipeline not in pipelines:
                for mp in maps:
                    f.add("K8", "unknown-pipeline", "EdgeMap", mp, "pipeline", pipelines, pipeline,
                          "the map's pipeline has no steps")
    covered = {}                                       # destination bundle key -> fields mapped
    covered_cols = {}                                  # destination bundle key -> {table: cell columns mapped}
    for (edge_id, _), maps in m.maps.items():
        edge = m.edges.get(edge_id)
        dst_rs = m.resolve(edge["to_ruleset"]) if edge else None
        if dst_rs is None:
            continue
        dst = dst_rs + (edge["to_bundle"],)
        fields = m.table_fields(dst)
        for mp in maps:
            if mp.get("to_table") in fields:
                covered.setdefault(dst, set()).add(fields[mp["to_table"]]["field"])
                if mp.get("to_kind") == "cell" and "to_column" in mp:
                    covered_cols.setdefault(dst, {}).setdefault(mp["to_table"], set()).add(mp["to_column"])
            if "to_field" in mp:
                covered.setdefault(dst, set()).add(mp["to_field"])
    for rs, cmds in sorted(m.commands.items()):
        for cmd in sorted(cmds.values(), key=lambda c: c["command"]):
            bkey = rs + (cmd["request_bundle"],)
            writers = m.writers.get(bkey, [])
            if not targets.get(bkey) or any(w["kind"] == "fixture" for w in writers):
                continue                               # fixture-fed, or not routed at all
            for name, field in sorted(m.bundles.get(bkey, {}).items()):
                if field["presence"] == "required" and name not in covered.get(bkey, set()):
                    f.add("K8", "uncovered-field", "BundleRule", field, "field", "an edge map or a fixture",
                          "none", "a required field of a routed request has no contributor")
            # Every routed table must be fillable: its required non-key columns each need a cell map
            # (keys come from the key rule; optional and conditional columns may stay absent).
            for table, mapped in sorted(covered_cols.get(bkey, {}).items()):
                for name, column in sorted(m.cols.get(rs + (table,), {}).items()):
                    if column["presence"] == "required" and not column["is_key"] and name not in mapped:
                        f.add("K8", "uncovered-column", "ColumnRule", column, name, "a cell map from an edge",
                              "none", f"routed rows of {table} could never have their required {name}")
    if _has_cycle(graph):
        f.add("K8", "cycle", "Edge", {}, "edge_id", "an acyclic command graph", "a cycle",
              "the edges form a cycle between commands")


# ------------------------------------------------------------------ S.K9
def _column_contract(c):
    """Everything about a column that the approved architecture fixes."""
    return (c.get("column_type"), c.get("list_item_type"), c.get("unit"), c.get("presence"),
            tuple(sorted(c.get("enum_values") or ())), tuple(sorted(c.get("constraints") or ())))


def _diff(have, want, what):
    """(expected, actual, reason) for each element that is in only one of two sets."""
    out = [(item, "absent", f"the approved {what} is missing") for item in sorted(want - have, key=repr)]
    return out + [("absent", item, f"this {what} is not in the approved architecture")
                  for item in sorted(have - want, key=repr)]


def check_k9(m, f):
    """Table conformity: each table's key, columns, foreign keys, conditions and relations
    equal the approved architecture contract; every table a scoped command needs is present."""
    seen = {}
    for key, table in sorted(m.tables.items()):
        rs, aid = key[:2], table["architecture_id"]
        if (rs, aid) in seen:
            f.add("K9", "duplicate-architecture-id", "TableRule", table, "architecture_id",
                  "one table per architecture ID", [seen[(rs, aid)], key[2]], "")
            continue
        seen[(rs, aid)] = key[2]
        if aid not in m.arch_tables:
            f.add("K9", "unknown-architecture-id", "TableRule", table, "architecture_id",
                  "an ID of the approved architecture", aid, "")
            continue
        if table["key_columns"] != m.arch_tables[aid]["key_columns"]:
            f.add("K9", "key-mismatch", "TableRule", table, "key_columns", m.arch_tables[aid]["key_columns"],
                  table["key_columns"], "the primary key differs from the approved architecture")
        have = {name: _column_contract(c) for name, c in m.cols.get(key, {}).items()}
        want = {name: _column_contract(c) for name, c in m.arch_cols.get(aid, {}).items()}
        for name in sorted(set(have) | set(want)):
            if have.get(name) != want.get(name):
                f.add("K9", "column-mismatch", "TableRule", table, name, want.get(name, "absent"),
                      have.get(name, "absent"), "the column differs from the approved architecture")

        def target_aid(name):
            return m.tables.get(rs + (name,), {}).get("architecture_id", "unknown table " + name)

        have_fk = {(tuple(r["columns"]), target_aid(r["target_table"]), tuple(r["target_columns"]),
                    r["presence"], r["scope"])
                   for r in m.p["foreign_keys"] if _rs(r) == rs and r["table"] == key[2]}
        want_fk = {(tuple(r["columns"]), r["target_architecture_id"], tuple(r["target_columns"]),
                    r["presence"], r["scope"]) for r in m.arch_fks.get(aid, [])}
        for expected, actual, reason in _diff(have_fk, want_fk, "foreign key"):
            f.add("K9", "fk-mismatch", "TableRule", table, "", expected, actual, reason)
        have_c = {(r["column"], r["when_column"], tuple(sorted(r["when_values"])))
                  for r in m.p["conditions"] if _rs(r) == rs and r["table"] == key[2]}
        want_c = {(r["column"], r["when_column"], tuple(sorted(r["when_values"]))) for r in m.arch_conds.get(aid, [])}
        for expected, actual, reason in _diff(have_c, want_c, "condition"):
            f.add("K9", "condition-mismatch", "TableRule", table, "", expected, actual, reason)
        have_r = {(r["left"], r["op"], r["right"]) for r in m.p["relations"] if _rs(r) == rs and r["table"] == key[2]}
        want_r = {(r["left"], r["op"], r["right"]) for r in m.arch_rels.get(aid, [])}
        for expected, actual, reason in _diff(have_r, want_r, "relation"):
            f.add("K9", "relation-mismatch", "TableRule", table, "", expected, actual, reason)
    for (comp, command), sc in sorted(m.scope.items()):
        rs = m.resolve(sc["ruleset_id"])
        contract = m.arch_cmds.get((comp, command))
        if rs is None or contract is None:
            continue                                   # S.K10 missing-ruleset / reference incomplete
        needed = {fr["architecture_id"] for side in ("request_bundle", "result_bundle")
                  for fr in m.arch_fields.get((comp, contract[side]), {}).values() if fr["field_kind"] == "table"}
        present = {aid for (r, v, _), t in m.tables.items() if (r, v) == rs for aid in [t["architecture_id"]]}
        for aid in sorted(needed - present):
            f.add("K9", "missing-table", "RuleSet", m.rulesets[rs], "table", aid, "absent",
                  f"command {command} needs this approved table")


# ------------------------------------------------------------------ S.K10
def check_k10(m, f):
    seen = {}
    for rs, ruleset in sorted(m.rulesets.items()):
        cmds = m.commands.get(rs, {})
        if not cmds:
            f.add("K10", "no-commands", "RuleSet", ruleset, "", "at least one Command", "none", "")
            continue
        comps = sorted({c["component"] for c in cmds.values()})
        if len(comps) > 1:
            f.add("K10", "mixed-components", "RuleSet", ruleset, "", "one component", comps,
                  "a rule set belongs to one executable")
            continue
        for name, cmd in sorted(cmds.items()):
            pair = (cmd["component"], name)
            if pair not in m.arch_cmds:
                f.add("K10", "unknown-command", "Command", cmd, "command", "a §G.2 command", pair, "")
            if pair in seen:
                f.add("K10", "duplicate-command", "Command", cmd, "command", "one rule set", [seen[pair], rs[0]],
                      "the command is defined in two rule sets")
            seen.setdefault(pair, rs[0])
            for side in ("request_bundle", "result_bundle"):
                if rs + (cmd[side],) not in m.bundles:
                    f.add("K10", "unknown-bundle", "Command", cmd, side, "a bundle of the rule set", cmd[side], "")
            if cmd["request_bundle"] == cmd["result_bundle"]:
                f.add("K10", "same-bundle", "Command", cmd, "result_bundle", "a bundle other than the request",
                      cmd["result_bundle"], "")
            sc = m.scope.get(pair)
            if sc is None or sc["ruleset_id"] != rs[0]:
                f.add("K10", "unscoped-command", "Command", cmd, "command", "a command in the approved scope",
                      pair, "the document defines a command the reference does not expect here")
    # Scope: every expected command is present, with exactly its approved request and result contract.
    for (comp, command), sc in sorted(m.scope.items()):
        row = {"component": comp, "command": command}
        rs = m.resolve(sc["ruleset_id"])
        if rs is None:
            f.add("K10", "missing-ruleset", "ArchScope", row, "ruleset_id", "one rule set in the document",
                  sc["ruleset_id"], f"the approved scope expects {comp} {command} in this rule set")
            continue
        cmd = m.commands.get(rs, {}).get(command)
        if cmd is None or cmd["component"] != comp:
            f.add("K10", "missing-command", "ArchScope", row, "command", "a Command row", "none",
                  f"{comp} {command} has no request and result bundles")
            continue
        contract = m.arch_cmds.get((comp, command))
        if contract is None:
            continue                                   # unknown-command, reported above
        for side in ("request_bundle", "result_bundle"):
            if cmd[side] != contract[side]:
                f.add("K10", "bundle-mismatch", "Command", cmd, side, contract[side], cmd[side], "")
            bundle = contract[side]
            have = m.bundles.get(rs + (bundle,), {})
            want = m.arch_fields.get((comp, bundle), {})
            for name in sorted(set(want) - set(have)):
                f.add("K10", "field-missing", "BundleRule", dict(want[name], ruleset_id=rs[0], version=rs[1]),
                      "field", name, "absent", f"the approved field of {bundle} is missing")
            for name in sorted(set(have) - set(want)):
                f.add("K10", "field-extra", "BundleRule", have[name], "field", "absent", name,
                      f"this field of {bundle} is not in the approved architecture")
            def conditions(rows):
                return {(r["field"], r["when_field"], r.get("when_column"), tuple(sorted(r["when_values"])))
                        for r in rows}
            have_c = conditions(r for r in m.p["field_conditions"] if _rs(r) == rs and r["bundle"] == bundle)
            want_c = conditions(m.arch_field_conds.get((comp, bundle), []))
            for expected_c, actual_c, reason_c in _diff(have_c, want_c, "field condition"):
                f.add("K10", "field-condition-mismatch", "BundleRule", {"ruleset_id": rs[0], "version": rs[1],
                                                                        "bundle": bundle}, "field", expected_c,
                      actual_c, reason_c)
            for name in sorted(set(have) & set(want)):
                actual = _field_contract(have[name], m.tables.get(rs + (have[name].get("table"),), {}))
                expected = _field_contract(want[name], want[name])
                if actual != expected:
                    f.add("K10", "field-mismatch", "BundleRule", have[name], "field", expected, actual,
                          "the field differs from the approved architecture")


def _field_contract(field, table_row):
    """A bundle field as the architecture fixes it; a table field names its table by architecture ID."""
    return (field.get("field_kind"), table_row.get("architecture_id") if field.get("field_kind") == "table" else None,
            field.get("scalar_type"), field.get("scalar_list_item_type"),
            tuple(sorted(field.get("scalar_enum_values") or ())), field.get("scalar_unit"), field.get("presence"),
            field.get("min_rows"), field.get("max_rows"))


# ------------------------------------------------------------------ S.K11
def check_k11(m, f):
    for bkey in sorted(m.bundles, key=repr):
        if bkey[:2] in m.rulesets and bkey not in m.sections:
            field = next(iter(m.bundles[bkey].values()))
            f.add("K11", "missing-section", "BundleRule", field, "bundle", "a SectionRule", "none", "")
    edges_to = {}
    for edge_id, edge in m.edges.items():
        rs = m.resolve(edge["to_ruleset"])
        if rs is not None:
            edges_to.setdefault(rs + (edge["to_bundle"],), set()).add(edge_id)
    for rs, cmds in m.commands.items():
        uses = {}
        for cmd in cmds.values():
            for side in ("request_bundle", "result_bundle"):
                uses.setdefault(cmd[side], set()).add(cmd["command"])
        for bundle, users in sorted(uses.items()):
            if len(users) > 1:                         # one command using a bundle twice is S.K10 same-bundle
                users = sorted(users)
                f.add("K11", "shared-section", "Command", cmds[users[1]], "command", "one command per section",
                      users, f"bundle {bundle} is used by several commands")
    for skey, sec in sorted(m.sections.items(), key=lambda kv: repr(kv[0])):
        rs = skey[:2]
        if skey not in m.bundles:
            f.add("K11", "unknown-bundle", "SectionRule", sec, "bundle", "a bundle of the rule set",
                  sec["bundle"], "")
            continue
        cmd = m.commands.get(rs, {}).get(sec["command"])
        if cmd is None:
            f.add("K11", "unknown-command", "SectionRule", sec, "command", "a command of the rule set",
                  sec["command"], "")
            continue
        if sec["role"] not in ROLES:
            f.add("K11", "bad-role", "SectionRule", sec, "role", ROLES, sec["role"], "")
            continue
        expected_bundle = cmd["request_bundle"] if sec["role"] == "input" else cmd["result_bundle"]
        if sec["bundle"] != expected_bundle:
            f.add("K11", "role-mismatch", "SectionRule", sec, "role", expected_bundle, sec["bundle"],
                  f"the {sec['role']} bundle of command {sec['command']}")
        owner = m.component(rs)
        if sec["owner"] != owner:
            f.add("K11", "bad-owner", "SectionRule", sec, "owner", owner, sec["owner"],
                  "the owner is the rule set's executable")
        if not sec["operations"]:
            f.add("K11", "no-operations", "SectionRule", sec, "operations", "at least one", [], "")
        approved = m.arch_cmd_ops.get((sec["owner"], sec["command"]))
        if approved is not None and set(sec["operations"]) != approved:
            f.add("K11", "operation-mismatch", "SectionRule", sec, "operations", sorted(approved),
                  sec["operations"], f"the approved operations of command {sec['command']}")
        for op in sec["operations"]:
            if (sec["owner"], op) not in m.arch_ops:
                f.add("K11", "unknown-operation", "SectionRule", sec, "operations",
                      "an operation of " + sec["owner"], op, "")
        vt = sec.get("verification_tables")
        if vt is not None:
            tfields = {fr["field"] for fr in m.table_fields(skey).values()}
            bad = [v for v in vt if v not in tfields]
            if sec["role"] != "output" or bad:
                f.add("K11", "bad-verification-table", "SectionRule", sec, "verification_tables",
                      "table fields of an output section", bad or vt, "")
        writers = sorted(m.writers.get(skey, []), key=lambda w: w["writer_id"])
        checked = []
        for w in writers:
            kind = w["kind"]
            if kind not in WRITER_KINDS:
                f.add("K11", "bad-writer-kind", "SectionWriter", w, "kind", WRITER_KINDS, kind, "")
                continue
            need = {"job": ("component", "command"), "fixture": (), "edge": ("edge_id",)}[kind]
            have = tuple(c for c in ("component", "command", "edge_id") if c in w)
            if have != need:
                f.add("K11", "writer-columns", "SectionWriter", w, "kind", need, have,
                      f"the columns of a '{kind}' writer")
                continue
            checked.append(w)
        if sec["role"] == "output":
            jobs = [w for w in checked if w["kind"] == "job"]
            if len(writers) != 1 or len(jobs) != 1:
                f.add("K11", "output-writer", "SectionRule", sec, "", "exactly one writer, of kind job",
                      [w["kind"] for w in writers], "an output section has exactly one job writer")
            for w in jobs:
                if (w["component"], w["command"]) != (sec["owner"], sec["command"]):
                    f.add("K11", "output-writer-mismatch", "SectionWriter", w, "command",
                          (sec["owner"], sec["command"]), (w["component"], w["command"]),
                          "the writer is the owner's job for this command")
        else:
            if not writers:
                f.add("K11", "no-writer", "SectionRule", sec, "", "a fixture or edge writer", "none", "")
            listed = set()
            for w in checked:
                if w["kind"] == "job":
                    f.add("K11", "input-writer-kind", "SectionWriter", w, "kind", ("fixture", "edge"), "job",
                          "input sections are written by fixtures or edges")
                elif w["kind"] == "edge":
                    listed.add(w["edge_id"])
                    if w["edge_id"] not in edges_to.get(skey, set()):
                        f.add("K11", "edge-writer-target", "SectionWriter", w, "edge_id",
                              "an edge whose to_bundle is this bundle", w["edge_id"], "")
            for edge_id in sorted(edges_to.get(skey, set()) - listed):
                f.add("K11", "unlisted-edge", "SectionRule", sec, "", "a SectionWriter for the edge", edge_id,
                      "an edge into this section is not one of its writers")


CHECKS = (
    ("K1", check_k1),
    ("K2", check_k2),
    ("K3", check_k3),
    ("K4", check_k4),
    ("K5", check_k5),
    ("K6", check_k6),
    ("K6", check_field_conditions),
    ("K7", check_k7),
    ("K8", check_k8),
    ("K9", check_k9),
    ("K10", check_k10),
    ("K11", check_k11),
)


def check_rules(payload, reference):
    """S.OP.CHECK over a RuleDocument payload and an ArchitectureReference payload."""
    m = _Model(payload, reference)
    f = _Findings()
    for _, check in CHECKS:
        check(m, f)
    findings = tuple(sorted(set(f.rows), key=lambda r: (int(r.check[1:]), r.code, r.ruleset,
                                                        r.rule_table, r.key, r.column, r.actual)))
    counts = {cid: 0 for cid in CHECK_DESCRIPTIONS}
    for row in findings:
        counts[row.check] += 1
    checks = tuple((cid, CHECK_DESCRIPTIONS[cid], counts[cid], "fail" if counts[cid] else "pass")
                   for cid in CHECK_DESCRIPTIONS)
    return CheckReport(findings, checks)


def _cell(value):
    text = safe_text(str(value))
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def _csv(header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    for row in rows:
        w.writerow([_cell(v) for v in row])
    return buf.getvalue().encode("utf-8")


def findings_csv(report):
    """UTF-8 CSV, one row per finding (formula-leading cells get an apostrophe)."""
    return _csv(FINDINGS_HEADER, ([getattr(r, c) for c in FINDINGS_HEADER] for r in report.findings))


def checks_csv(report):
    """UTF-8 CSV, one row per check S.K1-S.K11 with its number of findings and pass/fail."""
    return _csv(CHECKS_HEADER, report.checks)
