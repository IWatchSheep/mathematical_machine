"""INFRA-03 stage S-3: the schema generator S.OP.GENERATE (README §G.4.4.5).

From the rows of one approved rule set, it builds:
- an INFRA-01 ``Registry`` named by the rule set's ``schema`` and ``schema_version``
  (tables -> ObjectSchema, columns -> kinds, bundles -> ObjectSchema with ListOf
  table fields and scalar fields), plus the shared ``KeyPart`` and ``SourceRef``
  types of §G.1.4, and an optional ``sources`` field on every bundle;
- the column, table and bundle specifications that SORT and TAG use.

**What a generated schema checks (S.V8): per-field structure and value.**
Field names, value kinds, required and optional fields, list item types, ENUM
values, type ranges and formats, and the S.C constraints, one value at a time.

**What it does NOT check (by design):** primary-key uniqueness, foreign keys,
conditional presence (a conditional column is optional in the schema),
relations, cardinality and permitted writers. Those are SORT steps 3a and 7-10.
Mathematical invariants are the executables' category E.

No schema is hand-written: everything comes from the rule rows.
"""

from dataclasses import dataclass, field

from machine_exchange import (BOOLEAN, INTEGER, RATIONAL, STRING, Field, ListOf, Obj, ObjectSchema, Registry,
                              SchemaError, decode_document, encode_document)

from .values import INTEGER_TYPES, RATIONAL_TYPES, TEXT_TYPES, ValueRule, check_keypart, check_value

KEYPART, SOURCEREF, SOURCES = "KeyPart", "SourceRef", "sources"
SOURCE_ORIGINS = ("fixture", "upstream")


class GenerationError(ValueError):
    """The rule set cannot be turned into a schema (it should not have passed review)."""


@dataclass(frozen=True)
class ColumnSpec:
    name: str
    rule_id: str
    position: int
    rule: ValueRule
    presence: str
    is_key: bool


@dataclass(frozen=True)
class TableSpec:
    name: str
    architecture_id: str
    key: tuple                      # key column names, in key order
    columns: dict                   # name -> ColumnSpec, in position order
    foreign_keys: tuple             # ForeignKeyRule rows
    conditions: dict                # column -> (when_column, when_values)
    relations: tuple                # (relation_id, left, op, right)
    producers: tuple
    consumers: tuple

    @property
    def all_key(self):
        return all(c.is_key for c in self.columns.values())


@dataclass(frozen=True)
class FieldSpec:
    name: str
    kind: str                       # "table" or "scalar"
    presence: str
    table: str = None
    min_rows: int = None
    max_rows: int = None
    rule: ValueRule = None          # scalar fields
    condition: tuple = None         # CR-07, presence conditional: (when_field, when_column or None, when_values)


@dataclass(frozen=True)
class BundleSpec:
    name: str
    fields: dict                    # name -> FieldSpec
    role: str
    owner: str
    command: str
    writers: tuple                  # SectionWriter rows

    def table_field(self, table):
        return next((f for f in self.fields.values() if f.kind == "table" and f.table == table), None)


@dataclass(frozen=True)
class GeneratedSchema:
    ruleset_id: str
    version: str
    component: str
    registry: Registry
    tables: dict = field(default_factory=dict)      # name -> TableSpec
    bundles: dict = field(default_factory=dict)     # name -> BundleSpec

    @property
    def schema(self):
        return (self.registry.name, self.registry.version)

    def encode(self, payload):
        """Canonical document bytes of a bundle payload, after the per-field value checks."""
        check_payload(self, payload)
        return encode_document(payload, self.registry, allowed=set(self.bundles))

    def decode(self, data, *, require_canonical=False):
        """INFRA-01 strict decoding plus the per-field value checks; returns a Document."""
        doc = decode_document(data, self.registry, allowed=set(self.bundles), require_canonical=require_canonical)
        check_payload(self, doc.payload)
        return doc

    def field_rows(self):
        """The generated fields as rows (type, field, kind, required, item kind, ENUM values, constraints)."""
        rows = []
        for t in sorted(self.tables.values(), key=lambda t: t.name):
            for c in t.columns.values():
                rows.append((t.name, c.name, _kind_name(c.rule), c.presence == "required",
                             c.rule.list_item_type or "", list(c.rule.enum_values), list(c.rule.constraints)))
        for b in sorted(self.bundles.values(), key=lambda b: b.name):
            for f in b.fields.values():
                kind = f"ListOf({f.table})" if f.kind == "table" else _kind_name(f.rule)
                item = (f.rule.list_item_type or "") if f.rule else ""
                values = list(f.rule.enum_values) if f.rule else []
                rows.append((b.name, f.name, kind, f.presence == "required", item, values, []))
            rows.append((b.name, SOURCES, f"ListOf({SOURCEREF})", False, "", [], []))
        return rows


def _kind_name(rule):
    t = rule.column_type
    if t == "LIST":
        return f"ListOf({_scalar_kind_name(rule.list_item_type)})"
    if t == "KEY":
        return f"ListOf({KEYPART})"
    return _scalar_kind_name(t)


def _scalar_kind_name(t):
    if t in INTEGER_TYPES:
        return "INTEGER"
    if t in RATIONAL_TYPES:
        return "RATIONAL"
    if t == "BOOL":
        return "BOOLEAN"
    return "STRING"


_KINDS = {"INTEGER": INTEGER, "RATIONAL": RATIONAL, "BOOLEAN": BOOLEAN, "STRING": STRING}


def _kind(rule):
    t = rule.column_type
    if t == "LIST":
        return ListOf(_KINDS[_scalar_kind_name(rule.list_item_type)])
    if t == "KEY":
        return ListOf(Obj(KEYPART))
    return _KINDS[_scalar_kind_name(t)]


def _opt(kind):
    return Field(kind, required=False)


SHARED_SCHEMAS = (
    ObjectSchema(KEYPART, {"column": STRING, "int": _opt(INTEGER), "rat": _opt(RATIONAL), "text": _opt(STRING)}),
    ObjectSchema(SOURCEREF, {
        "ref_id": STRING, "derived_table": STRING, "derived_key": ListOf(Obj(KEYPART)), "role": STRING,
        "origin": STRING, "source_document_sha256": STRING, "source_run": _opt(STRING),
        "source_table": STRING, "source_key": ListOf(Obj(KEYPART))}),
)

SOURCEREF_RULES = {
    "ref_id": ValueRule("ID"), "derived_table": ValueRule("ID"), "role": ValueRule("ID"),
    "origin": ValueRule("ENUM", enum_values=SOURCE_ORIGINS), "source_document_sha256": ValueRule("SHA"),
    "source_run": ValueRule("RUN"), "source_table": ValueRule("ID"),
}


def generate(rules, ruleset_id):
    """Generate the schema of one rule set from a CHECKED RuleDocument payload."""
    versions = [r for r in rules["rulesets"] if r["ruleset_id"] == ruleset_id]
    if len(versions) != 1:
        raise GenerationError(f"expected exactly one rule set {ruleset_id!r}, found {len(versions)}")
    rs = versions[0]
    key = (rs["ruleset_id"], rs["version"])

    def mine(name):
        return [r for r in rules[name] if (r.get("ruleset_id"), r.get("version")) == key]

    comps = {c["component"] for c in mine("commands")}
    if len(comps) != 1:
        raise GenerationError(f"rule set {ruleset_id!r} must belong to exactly one component, found {sorted(comps)}")
    tables = {}
    for t in sorted(mine("tables"), key=lambda r: r["table"]):
        name = t["table"]
        if name in (KEYPART, SOURCEREF):
            raise GenerationError(f"table name {name!r} is reserved (§G.1.4)")
        cols = sorted((c for c in mine("columns") if c["table"] == name), key=lambda c: c["position"])
        columns = {}
        for c in cols:
            rule = ValueRule(c["column_type"], c.get("list_item_type"), tuple(c.get("enum_values") or ()),
                             tuple(c["constraints"]), c["unit"])
            if c["is_key"] and c["column_type"] not in INTEGER_TYPES + RATIONAL_TYPES + TEXT_TYPES:
                raise GenerationError(f"key column {name}.{c['column']} ({c['column_type']}) cannot be a KeyPart")
            columns[c["column"]] = ColumnSpec(c["column"], c["rule_id"], c["position"], rule, c["presence"],
                                              c["is_key"])
        conditions = {c["column"]: (c["when_column"], tuple(c["when_values"]))
                      for c in mine("conditions") if c["table"] == name}
        relations = tuple(sorted((r["relation_id"], r["left"], r["op"], r["right"])
                                 for r in mine("relations") if r["table"] == name))
        fks = tuple(sorted((r for r in mine("foreign_keys") if r["table"] == name), key=lambda r: r["fk_id"]))
        tables[name] = TableSpec(name, t["architecture_id"], tuple(t["key_columns"]), columns, fks, conditions,
                                 relations, tuple(t["producers"]), tuple(t["consumers"]))
    sections = {s["bundle"]: s for s in mine("sections")}
    conditions_of = {(c["bundle"], c["field"]): (c["when_field"], c.get("when_column"), tuple(c["when_values"]))
                     for c in mine("field_conditions")}
    bundles = {}
    for name in sorted({b["bundle"] for b in mine("bundles")}):
        fields = {}
        for b in sorted((b for b in mine("bundles") if b["bundle"] == name), key=lambda b: b["field"]):
            if b["field"] == SOURCES:
                raise GenerationError(f"field name {SOURCES!r} is reserved for SourceRef rows (§G.1.4)")
            condition = conditions_of.get((name, b["field"]))
            if b["field_kind"] == "table":
                fields[b["field"]] = FieldSpec(b["field"], "table", b["presence"], table=b["table"],
                                               min_rows=b["min_rows"], max_rows=b.get("max_rows"), condition=condition)
            else:
                rule = ValueRule(b["scalar_type"], b.get("scalar_list_item_type"),
                                 tuple(b.get("scalar_enum_values") or ()), (), b["scalar_unit"])
                fields[b["field"]] = FieldSpec(b["field"], "scalar", b["presence"], rule=rule, condition=condition)
        sec = sections[name]
        writers = tuple(sorted((w for w in mine("section_writers") if w["bundle"] == name),
                               key=lambda w: w["writer_id"]))
        bundles[name] = BundleSpec(name, fields, sec["role"], sec["owner"], sec["command"], writers)
    schemas = list(SHARED_SCHEMAS)
    for t in tables.values():
        schemas.append(ObjectSchema(t.name, {c.name: Field(_kind(c.rule), required=c.presence == "required")
                                             for c in t.columns.values()}))
    for b in bundles.values():
        spec = {}
        for f in b.fields.values():
            kind = ListOf(Obj(f.table)) if f.kind == "table" else _kind(f.rule)
            spec[f.name] = Field(kind, required=f.presence == "required")
        spec[SOURCES] = _opt(ListOf(Obj(SOURCEREF)))
        schemas.append(ObjectSchema(b.name, spec))
    registry = Registry(rs["schema"], rs["schema_version"], schemas)
    return GeneratedSchema(ruleset_id, rs["version"], comps.pop(), registry, tables, bundles)


def check_payload(schema, payload):
    """The per-field value checks of a generated schema (raises INFRA-01 SchemaError with the path)."""
    bundle = schema.bundles.get(payload.get("type"))
    if bundle is None:
        raise SchemaError(f"unknown bundle {payload.get('type')!r}", "$.payload")
    base = "$.payload"
    for f in bundle.fields.values():
        if f.name not in payload:
            continue
        if f.kind == "scalar":
            problem = check_value(f.rule, payload[f.name])
            if problem:
                raise SchemaError(f"{problem[0]}: {problem[1]}", f"{base}.{f.name}")
            continue
        table = schema.tables[f.table]
        for i, row in enumerate(payload[f.name]):
            for name, col in table.columns.items():
                if name in row:
                    problem = check_value(col.rule, row[name])
                    if problem:
                        raise SchemaError(f"{problem[0]}: {problem[1]}", f"{base}.{f.name}[{i}].{name}")
    for i, ref in enumerate(payload.get(SOURCES, ())):
        for name, rule in SOURCEREF_RULES.items():
            if name in ref:
                problem = check_value(rule, ref[name])
                if problem:
                    raise SchemaError(f"{problem[0]}: {problem[1]}", f"{base}.{SOURCES}[{i}].{name}")
        for name in ("derived_key", "source_key"):
            for j, part in enumerate(ref[name]):
                problem = check_keypart(part)
                if problem:
                    raise SchemaError(f"bad-key: {problem[1]}", f"{base}.{SOURCES}[{i}].{name}[{j}]")
