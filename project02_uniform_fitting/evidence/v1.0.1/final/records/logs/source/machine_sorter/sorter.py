"""INFRA-03 stage S-4: approval of rule sets and S.OP.SORT (README §G.4.4.5, §G.4.4.8, §G.4.4.12).

``approve_rules`` is the only way to obtain rules that SORT will use: the rule
document and the architecture reference must be byte-for-byte the trusted,
approved ones (SHA-256), and the rule document must pass S.OP.CHECK against
that reference. Schemas are then generated (S-3) from the rows.

``sort(approved, tagged_bytes, writer)`` follows the fixed procedure:
1. rule-set approval (the document names an approved rule set and its digest);
2. INFRA-01 strict decoding (its errors are raised unchanged: the exit-2 path);
3a. writer: the trusted WriterContext, never the records, must be a permitted
    writer of the section, and a permitted producer of every table it supplies;
    for an input section, the section's owner must be a permitted consumer;
3-6. per record: tag, key, value, unit (a record failing 3-4 forms no row);
7. grouping: the same cell or scalar twice is ``duplicate`` (equal) or ``conflict``;
8. rows: required, conditional, relations (a rejected cell counts as present);
9. foreign keys (whole tuples);
10. fields and cardinality;
11. only if nothing was rejected: SourceRefs attached, the payload encoded
    canonically through the generated registry, and Placements recorded.
All rejections are collected; no partial bundle is ever produced.
"""

import csv
import io
from dataclasses import dataclass

from machine_exchange import safe_text, sha256_hex

from .bootstrap import read_reference, read_rules
from .checker import check_rules
from .generator import SOURCEREF, SOURCES, SOURCE_ORIGINS, generate
from .tagged import RECORD_KINDS, VALUE_FIELDS, read_tagged
from .values import ValueRule, check_keypart, check_scalar, check_value, kind_of

REJECTION_HEADER = ("rejection_id", "check", "record_id", "table", "key", "column", "rule_id", "expected",
                    "actual", "reason")
WRITER_KINDS = ("invocation", "fixture", "edge", "assembled")


class NotApproved(Exception):
    """The rules offered are not the trusted approved rules, or they do not pass S.OP.CHECK."""


@dataclass(frozen=True)
class ApprovedRules:
    """The approved rules, held ONLY as the trusted bytes and their digests (finding L-2).

    Nothing generated is kept: every use calls ``fresh()``, which checks the bytes against
    the approved digest and regenerates the payload and schemas from them. So no object that
    a caller obtains and changes can alter a later SORT or TAG. (This protects against
    ordinary accidental changes inside the application, not against deliberate tampering
    with Python's internals.)"""
    digest: str                 # SHA-256 of the canonical rule document
    reference_digest: str       # SHA-256 of the canonical architecture reference
    rule_bytes: bytes
    reference_bytes: bytes

    def verify(self):
        """The bytes are exactly the trusted ones (at approval and at every later use)."""
        if sha256_hex(self.rule_bytes) != self.digest or sha256_hex(self.reference_bytes) != self.reference_digest:
            raise NotApproved("the rule document or the reference is not the approved one (SHA-256 differs)")

    def fresh(self):
        """A newly generated view of exactly the approved rules."""
        self.verify()
        payload = read_rules(self.rule_bytes, require_canonical=True).payload
        schemas = {rs["ruleset_id"]: generate(payload, rs["ruleset_id"]) for rs in payload["rulesets"]}
        return RulesView(self.digest, payload, schemas)

    @property
    def payload(self):
        return self.fresh().payload

    @property
    def schemas(self):
        return self.fresh().schemas


@dataclass(frozen=True)
class RulesView:
    """One use's regenerated view of the approved rules (discarded after that use)."""
    digest: str
    payload: dict
    schemas: dict

    def component_of_ruleset(self, ruleset_id):
        schema = self.schemas.get(ruleset_id)
        return schema.component if schema else None


def approve_rules(rule_bytes, reference_bytes, *, trusted_digest, trusted_reference_digest):
    """The approved rules, or NotApproved. Both digests come from trusted configuration."""
    approved = ApprovedRules(trusted_digest, trusted_reference_digest, bytes(rule_bytes), bytes(reference_bytes))
    approved.verify()                                  # the same check every later use makes
    rules = read_rules(rule_bytes, require_canonical=True)
    reference = read_reference(reference_bytes, require_canonical=True)
    report = check_rules(rules.payload, reference.payload)
    if not report.passed:
        raise NotApproved(f"the rule document does not pass S.OP.CHECK ({len(report.findings)} findings)")
    approved.fresh()                                   # the schemas can be generated (GenerationError otherwise)
    return approved


@dataclass(frozen=True)
class WriterContext:
    """Who is writing this document: given by the trusted caller (INFRA-02 runner or the coordinator),
    never read from the records (§G.4.4.12)."""
    kind: str                                   # invocation, fixture, edge, assembled
    ruleset_sha256: str
    component: str = None                       # invocation
    command: str = None                         # invocation
    run_id: str = None                          # invocation
    fixture_document_sha256: str = None         # fixture
    edge_id: str = None                         # edge
    from_run: str = None                        # edge
    to_command: str = None                      # fixture, edge: the command of the planned consumer stage
    contributors: tuple = ()                    # assembled: fixture and edge contexts


@dataclass(frozen=True)
class Rejection:
    rejection_id: str
    check: str
    record_id: str
    table: str
    key: str
    column: str
    rule_id: str
    expected: str
    actual: str
    reason: str


@dataclass(frozen=True)
class Placement:
    record_id: str
    field: str
    key: str
    column: str


@dataclass(frozen=True)
class SortResult:
    rejections: tuple
    payload: dict = None        # only when accepted
    document: bytes = None      # canonical bytes through the generated registry; only when accepted
    placements: tuple = ()

    @property
    def accepted(self):
        return not self.rejections

    def checks(self):
        return {r.check for r in self.rejections}


def _text(value):
    if isinstance(value, list):
        return "[" + ", ".join(_text(v) for v in value) + "]"
    if isinstance(value, tuple):
        return ", ".join(_text(v) for v in value)
    return "" if value is None else str(value)


def key_text(names, values):
    return ", ".join(f"{n}={v}" for n, v in zip(names, values))


class _Rejections:
    def __init__(self):
        self.rows = []

    def add(self, check, record="", table="", key="", column="", rule_id="", expected="", actual="", reason=""):
        self.rows.append((check, record, table, key, column, rule_id, _text(expected), _text(actual), reason))

    def result(self):
        rows = sorted(set(self.rows), key=lambda r: tuple(str(x) for x in r))
        return tuple(Rejection(f"j{i:04d}", *r) for i, r in enumerate(rows, 1))


# ------------------------------------------------------------------ step 3a: the writer
def _identity(approved, ctx):
    """The producer identities of a writer: a component, 'fixture', or for an edge the producing component."""
    if ctx.kind == "invocation":
        return {ctx.component}
    if ctx.kind == "fixture":
        return {"fixture"}
    if ctx.kind == "edge":
        edge = next((e for e in approved.payload["edges"] if e["edge_id"] == ctx.edge_id), None)
        return {approved.component_of_ruleset(edge["from_ruleset"])} if edge else set()
    return set().union(*(_identity(approved, c) for c in ctx.contributors)) if ctx.contributors else set()


def _input_writer_ok(approved, bundle, ctx):
    if ctx.ruleset_sha256 != approved.digest or ctx.to_command != bundle.command:
        return False
    if ctx.kind == "fixture":
        return (any(w["kind"] == "fixture" for w in bundle.writers)
                and check_scalar("SHA", (), ctx.fixture_document_sha256) is None)
    if ctx.kind == "edge":
        return (any(w["kind"] == "edge" and w["edge_id"] == ctx.edge_id for w in bundle.writers)
                and check_scalar("RUN", (), ctx.from_run) is None)
    if ctx.kind == "assembled":
        return bool(ctx.contributors) and all(c.kind in ("fixture", "edge") and _input_writer_ok(approved, bundle, c)
                                              for c in ctx.contributors)
    return False


def _writer_ok(approved, bundle, ctx):
    if not isinstance(ctx, WriterContext) or ctx.kind not in WRITER_KINDS:
        return False
    if bundle.role == "output":
        return (ctx.kind == "invocation" and ctx.ruleset_sha256 == approved.digest and ctx.component == bundle.owner
                and ctx.command == bundle.command and check_scalar("RUN", (), ctx.run_id) is None)
    return _input_writer_ok(approved, bundle, ctx)


# ------------------------------------------------------------------ helpers for values on records
def _value_of(record, rule):
    """(value, None) or (None, reason): exactly one value field, of the rule's kind."""
    present = [k for k in VALUE_FIELDS if k in record]
    expected = kind_of(rule.column_type)
    if present != [expected]:
        return None, f"needs exactly the value field {expected!r}, has {present}"
    if expected != "list":
        return record[expected], None
    items = []
    item_kind = kind_of(rule.list_item_type)
    for item in record["list"]:
        kinds = [k for k in ("int", "rat", "text", "bool") if k in item]
        if kinds != [item_kind]:
            return None, f"each list item needs exactly the value field {item_kind!r}"
        items.append(item[item_kind])
    return items, None


def _key_values(record, spec):
    """(tuple of key values, None) or (None, reason)."""
    parts = record.get("key")
    if parts is None:
        return None, "a cell or row record needs a key"
    names = [p["column"] for p in parts]
    if names != list(spec.key):
        return None, f"key columns {names} are not {list(spec.key)}"
    values = []
    for part, name in zip(parts, spec.key):
        rule = spec.columns[name].rule
        kind = kind_of(rule.column_type)
        present = [k for k in ("int", "rat", "text") if k in part]
        if present != [kind]:
            return None, f"key part {name} needs exactly the value field {kind!r}"
        problem = check_value(rule, part[kind])
        if problem:
            return None, f"key part {name}: {problem[1]}"
        values.append(part[kind])
    return tuple(values), None


def _key_of_parts(parts, spec):
    """Key values of a KeyPart list that must address a row of spec, or None."""
    fake = {"key": parts}
    values, problem = _key_values(fake, spec)
    return None if problem else values


def _compare(left, op, right):
    return left < right if op == "lt" else left <= right


# ------------------------------------------------------------------ SORT
def sort(approved, tagged_bytes, writer, *, level="request"):
    """S.OP.SORT: a tagged document -> SortResult (accepted payload, or all rejections).

    level="contribution" (§G.4.4.4, used by ROUTE and ASSEMBLE for one contribution): steps 1-7, the
    SourceRef checks and the producer/consumer check only. Required fields, foreign keys, conditions,
    relations and cardinality are left to the request level, because other contributions may
    supply them. A contribution-level result never has a payload."""
    doc = read_tagged(tagged_bytes).payload                       # step 2 (raises INFRA-01 errors)
    approved = approved.fresh()                                   # exactly the approved rules (L-2)
    rej = _Rejections()
    schema = approved.schemas.get(doc["ruleset_id"])
    # step 1: the approved rule set
    if (schema is None or schema.version != doc["ruleset_version"] or doc["ruleset_sha256"] != approved.digest):
        rej.add("ruleset-not-approved", expected=approved.digest, actual=doc["ruleset_sha256"],
                reason="the document does not name an approved rule set and its digest")
        return SortResult(rej.result())
    bundle = schema.bundles.get(doc["bundle"])
    if bundle is None:
        rej.add("unknown-tag", table=doc["bundle"], expected=sorted(schema.bundles), actual=doc["bundle"],
                reason="the document names no bundle of this rule set")
        return SortResult(rej.result())
    # step 3a: the writer, from trusted context only
    if not _writer_ok(approved, bundle, writer):
        rej.add("unauthorized-writer", table=bundle.name, expected=f"a permitted writer of {bundle.name}",
                actual=getattr(writer, "kind", writer), reason="the WriterContext is not a writer of this section")
        return SortResult(rej.result())
    identity = _identity(approved, writer)

    table_fields = {f.table: f for f in bundle.fields.values() if f.kind == "table"}
    scalar_fields = {f.name: f for f in bundle.fields.values() if f.kind == "scalar"}
    cells = {}          # (table, key) -> {column: (value, record_id, valid)}
    row_records = {}    # (table, key) -> [record_id]
    empty_tables = {}   # table -> record_id
    scalars = {}        # field -> (value, record_id, valid)
    placements = []
    record_rows = {}    # record_id -> (table, key) for SourceRef attachment
    seen_ids = set()

    for rec in doc["records"]:
        rid, kind, tag = rec["record_id"], rec["kind"], rec["tag"]
        if check_scalar("ID", (), rid):
            rej.add("wrong-type", rid, column="record_id", expected="an ID", actual=rid,
                    reason="a record_id is an ID (L-5)")
            continue
        if rid in seen_ids:
            rej.add("duplicate", rid, reason="record_id used twice")
            continue
        seen_ids.add(rid)
        if kind not in RECORD_KINDS:
            rej.add("unknown-tag", rid, expected=RECORD_KINDS, actual=kind, reason="unknown record kind")
            continue
        # step 3: the tag
        if kind == "cell":
            table, _, column = tag.partition(".")
            spec = schema.tables.get(table) if table in table_fields else None
            col = spec.columns.get(column) if spec else None
            if col is None:
                rej.add("unknown-tag", rid, table, actual=tag, reason="no column rule of this bundle has this tag")
                continue
            if col.is_key:
                rej.add("key-tagged", rid, table, column=column, rule_id=col.rule_id, actual=tag,
                        reason="key columns are never sent as cells")
                continue
        elif kind in ("row", "empty-table"):
            table, column = tag, None
            if table not in table_fields:
                rej.add("unknown-tag", rid, table, actual=tag, reason="no table field of this bundle has this tag")
                continue
            spec = schema.tables[table]
        else:
            name = tag.partition(".")[2] if tag.partition(".")[0] == bundle.name else None
            if name not in scalar_fields:
                rej.add("unknown-tag", rid, actual=tag, reason="no scalar field of this bundle has this tag")
                continue
        # step 4: the key
        if kind in ("cell", "row"):
            key, problem = _key_values(rec, spec)
            if problem:
                rej.add("bad-key", rid, table, expected=list(spec.key), reason=problem)
                continue
        elif "key" in rec:
            rej.add("bad-key", rid, actual="a key", reason=f"a {kind} record has no key")
            continue
        if kind in ("row", "empty-table"):
            extra = [k for k in VALUE_FIELDS + ("unit",) if k in rec]
            if extra:
                rej.add("wrong-type", rid, table, actual=extra, reason=f"a {kind} record carries no value or unit")
                continue
        if kind == "row":
            if (table, key) in row_records:
                rej.add("duplicate", rid, table, key_text(spec.key, key), reason=f"the row is already declared by "
                        f"{row_records[(table, key)][0]}; a row exists once (L-1)")
                continue
            row_records.setdefault((table, key), []).append(rid)
            record_rows[rid] = (table, key)
            placements.append(Placement(rid, table_fields[table].name, key_text(spec.key, key), ""))
            continue
        if kind == "empty-table":
            if table in empty_tables:
                rej.add("duplicate", rid, table, reason="a second empty-table record")
            empty_tables.setdefault(table, rid)
            placements.append(Placement(rid, table_fields[table].name, "", ""))
            continue
        # steps 5 and 6: the value and the unit (cells and scalars)
        if kind == "cell":
            rule, rule_id, where = col.rule, col.rule_id, (table, key_text(spec.key, key), column)
        else:
            rule, rule_id, where = scalar_fields[name].rule, "", ("", "", name)
        valid = True
        value, problem = _value_of(rec, rule)
        if problem:
            rej.add("wrong-type", rid, where[0], where[1], where[2], rule_id, rule.column_type, reason=problem)
            valid = False
        else:
            bad = check_value(rule, value)
            if bad:
                rej.add(bad[0], rid, where[0], where[1], where[2], rule_id, actual=value, reason=bad[1])
                valid = False
        unit = rec.get("unit")
        wanted = None if rule.unit == "—" else rule.unit
        if unit != wanted:
            rej.add("wrong-unit", rid, where[0], where[1], where[2], rule_id, wanted or "no unit", unit or "no unit",
                    "the unit must equal the rule's unit; there is no conversion")
            valid = False
        # step 7: grouping (never overwritten)
        if kind == "cell":
            slot = cells.setdefault((table, key), {})
            record_rows[rid] = (table, key)
            target, name_in = slot, column
            placements.append(Placement(rid, table_fields[table].name, key_text(spec.key, key), column))
        else:
            target, name_in = scalars, name
            placements.append(Placement(rid, name, "", ""))
        if name_in in target:
            first = target[name_in]
            same = first[2] and valid and type(first[0]) is type(value) and first[0] == value
            if same:
                rej.add("duplicate", rid, where[0], where[1], where[2], rule_id, reason=f"same value as {first[1]}")
            else:
                rej.add("conflict", rid, where[0], where[1], where[2], rule_id, _text(first[0]), _text(value),
                        f"a different value than {first[1]}; nothing is overwritten")
            continue
        target[name_in] = (value, rid, valid)

    # rows exist by a cell or a row record
    rows = {}
    for (table, key) in list(cells) + list(row_records):
        rows.setdefault(table, {}).setdefault(key, cells.get((table, key), {}))

    request = level == "request"
    if request:
        # step 8: row checks
        for table, keyed in rows.items():
            spec = schema.tables[table]
            for key, slot in keyed.items():
                kt = key_text(spec.key, key)
                values = dict(zip(spec.key, ((k, None, True) for k in key)))
                values.update(slot)
                for name, col in spec.columns.items():
                    if col.is_key:
                        continue
                    if col.presence == "required" and name not in slot:
                        rej.add("missing-required", "", table, kt, name, col.rule_id, reason="a required column is absent")
                    if col.presence == "conditional" and name in spec.conditions:
                        when, allowed = spec.conditions[name]
                        w = values.get(when)
                        if w is not None and not w[2]:
                            continue                                  # the when-value was rejected: no cascade
                        shown = (("true" if w[0] else "false") if isinstance(w[0], bool) else str(w[0])) if w else None
                        should = shown in allowed
                        if should != (name in slot):
                            rej.add("condition", "", table, kt, name, col.rule_id,
                                    f"{'present' if should else 'absent'} when {when} = {shown}",
                                    "present" if name in slot else "absent", "conditional presence")
                for rel_id, left, op, right in spec.relations:
                    a, b = values.get(left), values.get(right)
                    if a and b and a[2] and b[2] and not _compare(a[0], op, b[0]):
                        rej.add("relation", "", table, kt, right, rel_id, f"{left} {op} {right}",
                                f"{_text(a[0])}, {_text(b[0])}", "a relation rule fails")

    # SourceRef rows (§G.1.4) and their attachment
    refs = {}
    tuples = set()
    for ref in doc["sources"]:
        rid = ref["ref_id"]
        for name, rule in (("ref_id", ValueRule("ID")), ("derived_table", ValueRule("ID")), ("role", ValueRule("ID")),
                           ("source_document_sha256", ValueRule("SHA")), ("source_table", ValueRule("ID"))):
            bad = check_value(rule, ref[name])
            if bad:
                rej.add(bad[0], rid, SOURCEREF, rid, name, actual=ref[name], reason=bad[1])
        for name in ("derived_key", "source_key"):
            broken = [check_keypart(part) for part in ref[name] if check_keypart(part)]
            if broken:
                rej.add("bad-key", rid, SOURCEREF, rid, name, reason=broken[0][1] + " (L-4)")
        if ref["origin"] not in SOURCE_ORIGINS:
            rej.add("bad-enum", rid, SOURCEREF, rid, "origin", expected=SOURCE_ORIGINS, actual=ref["origin"])
        elif ("source_run" in ref) != (ref["origin"] == "upstream"):
            rej.add("condition", rid, SOURCEREF, rid, "source_run", "present iff origin = upstream",
                    "present" if "source_run" in ref else "absent")
        elif "source_run" in ref and check_scalar("RUN", (), ref["source_run"]):
            rej.add("wrong-type", rid, SOURCEREF, rid, "source_run", "RUN", ref["source_run"])
        if rid in refs:
            rej.add("duplicate", rid, SOURCEREF, rid, "ref_id", reason="ref_id used twice")
            continue
        whole = repr((ref["derived_table"], ref["derived_key"], ref["role"], ref["source_document_sha256"],
                      ref["source_table"], ref["source_key"]))
        if whole in tuples:
            rej.add("duplicate", rid, SOURCEREF, rid, reason="the same source link twice")
        tuples.add(whole)
        spec = schema.tables.get(ref["derived_table"])
        key = _key_of_parts(ref["derived_key"], spec) if spec else None
        if key is None or key not in rows.get(ref["derived_table"], {}):
            rej.add("missing-reference", rid, SOURCEREF, rid, "derived_key", "a row of this bundle",
                    f"{ref['derived_table']} {ref['derived_key']}", "a SourceRef must describe a row of this bundle")
        refs[rid] = (ref["derived_table"], key)
    for rec in doc["records"]:
        if rec.get("source_refs") and rec["kind"] not in ("cell", "row"):
            rej.add("bad-reference", rec["record_id"], column="source_refs", actual=rec["kind"],
                    reason="a SourceRef describes a row; a scalar or empty-table record has none (L-4)")
            continue
        for ref_id in rec.get("source_refs", ()):
            if ref_id not in refs:
                rej.add("missing-reference", rec["record_id"], column="source_refs", actual=ref_id,
                        reason="no SourceRef row with this ref_id")
            elif rec["record_id"] in record_rows and refs[ref_id] != record_rows[rec["record_id"]]:
                rej.add("bad-reference", rec["record_id"], column="source_refs", actual=ref_id,
                        reason="the SourceRef describes another row")

    if request:
        # step 9: foreign keys (whole tuples)
        for table, keyed in rows.items():
            spec = schema.tables[table]
            for key, slot in keyed.items():
                values = dict(zip(spec.key, ((k, None, True) for k in key)))
                values.update(slot)
                for fk in spec.foreign_keys:
                    got = [values.get(c) for c in fk["columns"]]
                    if any(g is not None and not g[2] for g in got):
                        continue                                      # a rejected cell: no cascade
                    if all(g is None for g in got):
                        continue                                      # absent (missing-required reports required ones)
                    kt = key_text(spec.key, key)
                    if any(g is None for g in got):
                        rej.add("bad-reference", "", table, kt, _text(fk["columns"]), fk["fk_id"],
                                "all or none of the referencing columns", reason="partly present")
                        continue
                    target = tuple(g[0] for g in got)
                    found = target in rows.get(fk["target_table"], {})
                    target_spec = schema.tables.get(fk["target_table"])
                    upstream = any(refs.get(x["ref_id"]) == (table, key) and _ref_points(x, target_spec, target)
                                   for x in doc["sources"])
                    ok = found if fk["scope"] == "same-bundle" else upstream if fk["scope"] == "upstream" else found or upstream
                    if not ok:
                        rej.add("missing-reference", "", table, kt, _text(fk["columns"]), fk["fk_id"],
                                f"a {fk['target_table']} row ({fk['scope']})", _text(target),
                                "the whole tuple must match one target row")

    # step 3a (continued): producers of every table supplied, consumers of an input section
    for table in sorted(set(rows) | set(empty_tables)):
        spec = schema.tables[table]
        if not identity & set(spec.producers):
            rej.add("unauthorized-writer", "", table, expected=list(spec.producers), actual=sorted(identity, key=str),
                    reason=f"the writer is not a permitted producer of {table}")
        if bundle.role == "input" and bundle.owner not in spec.consumers:
            rej.add("unauthorized-reader", "", table, expected=list(spec.consumers), actual=bundle.owner,
                    reason=f"{bundle.owner} is not a permitted consumer of {table}")

    if request:
        # step 10: fields and cardinality
        for f in bundle.fields.values():
            if f.kind == "scalar":
                if f.presence == "required" and f.name not in scalars:
                    rej.add("cardinality", "", "", "", f.name, reason="a required scalar field is absent")
                continue
            count = len(rows.get(f.table, {}))
            empty = f.table in empty_tables
            if empty and count:
                rej.add("cardinality", empty_tables[f.table], f.table, column=f.name, actual=count,
                        reason="an empty-table record together with rows")
                continue
            present = empty or count > 0              # a present empty table is present (CR-07 case 6)
            if f.presence == "required" and not present:
                rej.add("cardinality", "", f.table, column=f.name, reason="a required table field is absent")
            elif present and (count < f.min_rows or (f.max_rows is not None and count > f.max_rows)):
                rej.add("cardinality", "", f.table, column=f.name,
                        expected=f"{f.min_rows} … {f.max_rows if f.max_rows is not None else 'any'} rows", actual=count)

        # step 10 (continued), CR-07: a conditional field is present iff its controller's value is listed
        for f in bundle.fields.values():
            if f.presence != "conditional" or f.condition is None:
                continue
            when_field, when_column, when_values = f.condition
            controller = bundle.fields[when_field]
            present = (f.name in scalars) if f.kind == "scalar" else (f.table in rows or f.table in empty_tables)
            if controller.kind == "scalar":
                found_value = scalars.get(controller.name)
                controller_present = found_value is not None
            else:
                c_rows = rows.get(controller.table, {})
                controller_present = controller.table in rows or controller.table in empty_tables
                if controller_present and len(c_rows) != 1:
                    rej.add("condition", "", "", "", f.name, expected=f"exactly one {controller.table} row",
                            actual=len(c_rows), reason=f"the controller of {f.name} is missing or ambiguous")
                    continue
                if controller_present:
                    (key, cells), = c_rows.items()
                    spec = schema.tables[controller.table]
                    values = dict(zip(spec.key, ((k, None, True) for k in key)))
                    values.update(cells)
                    found_value = values.get(when_column)
                else:
                    found_value = None
            if found_value is None:
                if controller.presence == "conditional" and not controller_present:
                    should = False                            # a chained condition: the controller is absent
                else:
                    rej.add("condition", "", "", "", f.name, expected=f"a value of {when_field}", actual="none",
                            reason=f"the controller of {f.name} is missing")
                    continue
            elif not found_value[2]:
                continue                                      # the controller value was rejected: no cascade
            else:
                value = found_value[0]
                shown = ("true" if value else "false") if isinstance(value, bool) else str(value)
                should = shown in when_values
            if should != present:
                rej.add("condition", "", "", "", f.name, f"{'present' if should else 'absent'} by {when_field}",
                        "present" if present else "absent", "conditional field presence (CR-07)")

    found = rej.result()
    if found or level != "request":
        return SortResult(found)                                  # S.V6: no partial output

    # step 11: the payload, canonical order (S.V3), encoded through the generated registry
    payload = {"type": bundle.name}
    for f in bundle.fields.values():
        if f.kind == "scalar":
            if f.name in scalars:
                payload[f.name] = scalars[f.name][0]
            continue
        if f.table not in rows and f.table not in empty_tables:
            continue
        spec = schema.tables[f.table]
        out = []
        for key in sorted(rows.get(f.table, {})):
            row = {"type": f.table, **dict(zip(spec.key, key))}
            row.update({c: v[0] for c, v in rows[f.table][key].items()})
            out.append(row)
        payload[f.name] = out
    if doc["sources"]:
        payload[SOURCES] = sorted(doc["sources"], key=lambda r: r["ref_id"])
    document = schema.encode(payload)
    return SortResult((), payload, document, tuple(sorted(placements, key=lambda p: p.record_id)))


def _ref_points(ref, target_spec, target):
    """A SourceRef states an upstream target row: its source table is the target table, and its
    source key is that table's key, with the same column names in order, value kinds and values
    (L-4). It is a statement, not proof that the row exists: the source document is verified at S-6."""
    if target_spec is None or ref["source_table"] != target_spec.name:
        return False
    return _key_of_parts(ref["source_key"], target_spec) == target


def _cell(value):
    text = safe_text(str(value))
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def rejections_csv(result):
    """UTF-8 CSV of S.T.Rejection rows (formula-leading cells neutralized)."""
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(REJECTION_HEADER)
    for r in result.rejections:
        w.writerow([_cell(getattr(r, c)) for c in REJECTION_HEADER])
    return buf.getvalue().encode("utf-8")

