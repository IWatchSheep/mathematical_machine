"""INFRA-03 stages S-6a/S-6b: S.OP.ROUTE and S.OP.ASSEMBLE (README §G.4.4.4, §G.4.4.5, §G.4.4.12).

ROUTE evaluates ONE edge over ONE producer output section, which ROUTE itself LOADs and
verifies by its address (so the source document's SHA-256 and run are those of a published,
INFRA-02-checked, ledger-recorded output: X.V1). No section object is accepted. Each pipeline
is evaluated in step order:
- ``start``  the tuples are the rows of a table;
- ``join``   each tuple is paired with the rows whose on_right values equal its on_left values;
- ``filter`` keeps the tuples whose column value is one of the literals (structural selection);
- ``expect`` checks the number of tuples (exactly-one, zero-or-one, one-or-more, zero-or-more);
- ``status`` inspects a mathematical status column of each tuple: blocked, or an unknown value.
Each map then copies one column of every final tuple into the consumer's request, with the
destination key by same-key, from-columns or fixture-qualified. Every destination row gets
SourceRef rows (origin upstream: the producer document's SHA-256, its run, the source table
and typed key, the map's role). Outcome: routed, blocked or routing-error.

**A rule that is structurally valid can still select the wrong mathematical object** (J-1).
Routing is therefore accepted per edge only against independently stated expected results
(the acceptance examples), never because its rules pass S.OP.CHECK.

ASSEMBLE combines all contributions for one planned consumer stage, from its AssemblyPlan:
it BUILDS every contribution itself (ROUTE from verified sections; fixtures from bytes that
hash to their trusted digest), so no altered contribution can enter (N-2). Then:
1. every contribution is authorized on its own: its WriterContext must be a writer of the
   consumer's input section, and a permitted producer of every table it supplies (checked by
   the contribution-level SORT); one authorized edge never authorizes another source;
2. the planned contributions must all be present (otherwise the stage waits) and routed
   (a required blocked contribution blocks the stage; a routing-error makes it not-run);
3. the same cell or row from two contributions is ``contribution-conflict``, always;
4. the union is sorted at request level. **Fixture permission alone never shows that a value
   was supplied** (J-2): every required field and column must actually be present.
The result carries the ``assembled`` WriterContext listing every contributor, for STORE.
"""

import copy
from dataclasses import dataclass, field

from machine_exchange import sha256_hex

from .sorter import WriterContext, _input_writer_ok, sort
from .tagged import encode_tagged, read_tagged
from .tagger import _value_fields
from .values import kind_of

ROUTED, BLOCKED, ROUTING_ERROR = "routed", "blocked", "routing-error"
FIXTURE_ORIGIN = "fixture"


@dataclass(frozen=True)
class Contribution:
    """S.T.Contribution: one edge's (or one fixture's) records for one planned consumer stage."""
    to_stage: str
    source: str                     # "edge" or "fixture"
    writer: WriterContext           # the trusted context of this contribution
    outcome: str                    # routed, blocked, routing-error
    ruleset_id: str                 # the consumer rule set
    bundle: str                     # the consumer request bundle
    records: tuple = ()
    sources: tuple = ()
    reason: str = ""
    rejections: tuple = ()          # contribution-level SORT rejections (when the outcome is routing-error)
    edge_id: str = None

    @property
    def label(self):
        """'fixture', or 'edge:run' (one edge may contribute once per producing run)."""
        return f"{self.edge_id}:{self.writer.from_run}" if self.edge_id else "fixture"

    def matches(self, planned):
        """A planned entry names the fixture, an edge (any run), or an edge and its run."""
        return planned in (self.label, self.edge_id or "fixture")


def _ref(ref):
    table, _, column = ref.partition(".")
    return table, column


def _literal(lit):
    kind = next(k for k in ("int", "rat", "text", "bool") if k in lit)
    return lit[kind]


def _same(a, b):
    return type(a) is type(b) and a == b


def _keyparts(spec, values):
    return [{"type": "KeyPart", "column": name, kind_of(spec.columns[name].rule.column_type): v}
            for name, v in zip(spec.key, values)]


def _evaluate(src_schema, payload, steps):
    """(tuples, outcome, reason) of one pipeline: tuples are dicts {table: row}."""
    by_table = {}
    for f in src_schema.bundles[payload["type"]].fields.values():
        if f.kind == "table":
            by_table[f.table] = payload.get(f.name, [])
    tuples, last_card = [], None
    unknown, blocked = [], []
    for number in sorted(steps):
        step = steps[number]
        op = step["op"]
        if op == "start":
            tuples = [{step["table"]: row} for row in by_table.get(step["table"], [])]
        elif op == "join":
            out = []
            for t in tuples:
                left = [t[_ref(r)[0]].get(_ref(r)[1]) for r in step["on_left"]]
                for row in by_table.get(step["table"], []):
                    right = [row.get(_ref(r)[1]) for r in step["on_right"]]
                    if all(_same(a, b) for a, b in zip(left, right)):
                        out.append({**t, step["table"]: row})
            tuples = out
        elif op == "filter":
            table, column = _ref(step["column"])
            wanted = [_literal(v) for v in step["values"]]
            tuples = [t for t in tuples if any(_same(t[table].get(column), w) for w in wanted)]
        elif op == "expect":
            card, n = step["cardinality"], len(tuples)
            ok = {"exactly-one": n == 1, "zero-or-one": n <= 1, "one-or-more": n >= 1, "zero-or-more": True}[card]
            if not ok:
                return tuples, ROUTING_ERROR, f"step {number}: expected {card}, found {n} tuples"
            last_card = card
        elif op == "status":
            table, column = _ref(step["column"])
            ok_values = [_literal(v) for v in step["ok_values"]]
            blocked_values = [_literal(v) for v in step["blocked_values"]]
            for t in tuples:
                value = t[table].get(column)
                if any(_same(value, b) for b in blocked_values):
                    blocked.append(value)
                elif not any(_same(value, o) for o in ok_values):
                    unknown.append(value)
            if unknown:
                return tuples, ROUTING_ERROR, f"step {number}: status value(s) {unknown} are neither ok nor blocked"
            if blocked:
                return tuples, BLOCKED, f"step {number}: blocked by status {blocked}"
    return tuples, ROUTED, last_card


@dataclass(frozen=True)
class EdgeSource:
    """A planned edge contribution: the edge and the ADDRESS of its producer's output section.
    ROUTE loads and verifies the section itself; no section object is ever accepted (N-1)."""
    edge_id: str
    instance_id: str                # the producer section's instance (its run_id)
    source_fixture: tuple = None    # (fixture_id, fixture_document_sha256), for fixture-qualified maps


@dataclass(frozen=True)
class FixtureSource:
    """A planned fixture contribution: the fixture's tagged document and its TRUSTED SHA-256
    (from trusted configuration). The bytes must hash to it (N-2: a digest proves only its bytes)."""
    tagged_bytes: bytes
    trusted_sha256: str


@dataclass(frozen=True)
class AssemblyPlan:
    """One planned consumer stage: what ASSEMBLE builds, and STORE stores, from verified sources only."""
    ruleset_id: str
    bundle: str
    to_stage: str
    sources: tuple                  # EdgeSource and FixtureSource rows
    required: tuple                 # planned labels: "fixture", an edge ID, or "edge:run"
    optional: tuple = ()


def route(approved, edge_id, store, instance_id, *, to_stage, source_fixture=None, trusted_head=None):
    """S.OP.ROUTE: one edge over one producer output section, LOADed and verified here -> a Contribution.

    The section is addressed by its instance; ROUTE loads it from the store with the approved
    rules (chain, entry, SHA-256 and size, rule digest, canonical decode, and the trusted head if
    given), so the bytes it routes are exactly the recorded, published output (X.V1, N-1).
    source_fixture: (fixture_id, fixture_document_sha256) from trusted context, needed only by
    fixture-qualified maps; it must agree with the producer rows' own fixture SourceRefs."""
    from .store import StoreRefused
    view = approved.fresh()
    edge = next((e for e in view.payload["edges"] if e["edge_id"] == edge_id), None)
    if edge is None:
        raise ValueError(f"{edge_id!r} is not an approved edge")
    dst_schema = view.schemas[edge["to_ruleset"]]
    dst_bundle = dst_schema.bundles[edge["to_bundle"]]
    writer = WriterContext("edge", view.digest, edge_id=edge_id, from_run=instance_id, to_command=dst_bundle.command)

    def result(outcome, reason, records=(), sources=(), rejections=()):
        return Contribution(to_stage, "edge", writer, outcome, edge["to_ruleset"], edge["to_bundle"], tuple(records),
                            tuple(sources), reason, tuple(rejections), edge_id)

    try:
        source = store.load(edge["from_ruleset"], edge["from_bundle"], instance_id, approved=approved,
                            trusted_head=trusted_head)
    except StoreRefused as exc:                # includes a section whose writer kind does not fit its role
        return result(ROUTING_ERROR, f"the producer section cannot be used: {exc.code}: {exc.reason}")
    src_schema = view.schemas[edge["from_ruleset"]]
    payload = src_schema.decode(source.data, require_canonical=True).payload
    steps = {}
    for s in view.payload["edge_steps"]:
        if s["edge_id"] == edge_id:
            steps.setdefault(s["pipeline"], {})[s["step"]] = s
    maps = {}
    for m in view.payload["edge_maps"]:
        if m["edge_id"] == edge_id:
            maps.setdefault(m["pipeline"], []).append(m)

    records, sources, cells, attached = [], {}, {}, {}
    outcomes = []
    for pipeline in sorted(steps):
        tuples, outcome, detail = _evaluate(src_schema, payload, steps[pipeline])
        if outcome != ROUTED:
            outcomes.append((outcome, f"pipeline {pipeline}: {detail}"))
            continue
        pipeline_maps = sorted(maps.get(pipeline, []), key=lambda m: m["item"])
        if not tuples:
            for table in sorted({m["to_table"] for m in pipeline_maps if m["to_kind"] == "cell"}):
                records.append({"type": "TaggedRecord", "record_id": f"{edge_id}.{pipeline}.e.{table}",
                                "kind": "empty-table", "tag": table})
        for m in pipeline_maps:
            s_table, s_column = _ref(m["from"])
            s_spec = src_schema.tables[s_table]
            for t in tuples:
                src_row = t[s_table]
                value = src_row.get(s_column)
                if value is None:
                    continue                                       # an absent optional source value is not copied
                s_key = tuple(src_row[k] for k in s_spec.key)
                if m["to_kind"] == "scalar":
                    rule = dst_bundle.fields[m["to_field"]].rule
                    slot = ("scalar", m["to_field"])
                    rec = {"kind": "scalar", "tag": f"{dst_bundle.name}.{m['to_field']}"}
                    dest = None
                else:
                    d_spec = dst_schema.tables[m["to_table"]]
                    rule = d_spec.columns[m["to_column"]].rule
                    if m["to_key"] == "same-key":
                        d_key = s_key
                    elif m["to_key"] == "from-columns":
                        d_key = tuple(t[_ref(r)[0]][_ref(r)[1]] for r in m["key_columns"])
                    else:                                          # fixture-qualified (F-16 of revision 9)
                        if source_fixture is None:
                            return result(ROUTING_ERROR, "a fixture-qualified map needs the source fixture identity")
                        fixture_id, fixture_sha = source_fixture
                        if not _row_from_fixture(payload, s_table, s_key, fixture_sha, s_spec):
                            return result(ROUTING_ERROR, f"the source row {s_key} of {s_table} has no SourceRef to the "
                                                         "stated source fixture: qualification disagrees (X.V1)")
                        d_key = (fixture_id,) + s_key
                    dest = (m["to_table"], d_key)
                    slot = ("cell", m["to_table"], d_key, m["to_column"])
                    rec = {"kind": "cell", "tag": f"{m['to_table']}.{m['to_column']}", "key": _keyparts(d_spec, d_key)}
                if slot in cells:
                    return result(ROUTING_ERROR, f"map-collision: two tuples map to {slot}")
                cells[slot] = True
                rec = {"type": "TaggedRecord", "record_id": f"{edge_id}.{pipeline}.{len(records) + 1}", **rec,
                       **_value_fields(rule, value)}
                if rule.unit != "—":
                    rec["unit"] = rule.unit
                if dest is not None:
                    ref_key = (dest, m["role"], s_table, s_key)
                    if ref_key not in sources:
                        ref_id = f"{edge_id}.r{len(sources) + 1}"
                        sources[ref_key] = {
                            "type": "SourceRef", "ref_id": ref_id, "derived_table": dest[0],
                            "derived_key": _keyparts(dst_schema.tables[dest[0]], dest[1]), "role": m["role"],
                            "origin": "upstream", "source_document_sha256": source.sha256, "source_run": source.run_id,
                            "source_table": s_table, "source_key": _keyparts(s_spec, s_key)}
                        if dest not in attached:
                            attached[dest] = rec
                            rec["source_refs"] = []
                        attached[dest]["source_refs"].append(ref_id)
                records.append(rec)
    errors = [r for o, r in outcomes if o == ROUTING_ERROR]
    if errors:
        return result(ROUTING_ERROR, "; ".join(errors))
    if outcomes:
        return result(BLOCKED, "; ".join(r for _, r in outcomes))
    contribution = result(ROUTED, "", records, sources.values())
    problems = _contribution_rejections(approved, contribution)
    if problems:
        return result(ROUTING_ERROR, "the routed records fail the consumer's record-level rules", records,
                      sources.values(), problems)
    return contribution


def _row_from_fixture(payload, table, key, fixture_sha, spec):
    """The source row has a SourceRef (origin fixture) to exactly that fixture document."""
    for ref in payload.get("sources", ()):
        derived = tuple(next(p[k] for k in ("int", "rat", "text") if k in p) for p in ref["derived_key"])
        if (ref["derived_table"], derived) == (table, key) and ref["origin"] == FIXTURE_ORIGIN \
                and ref["source_document_sha256"] == fixture_sha:
            return True
    return False


def _tagged(approved, ruleset_id, bundle, records, sources):
    view = approved.fresh()
    return encode_tagged({"type": "TaggedDocument", "ruleset_id": ruleset_id,
                          "ruleset_version": view.schemas[ruleset_id].version, "ruleset_sha256": view.digest,
                          "bundle": bundle, "records": list(records), "sources": list(sources)})


def _contribution_rejections(approved, c):
    """Contribution-level SORT (§G.4.4.4): writer, tags, keys, values, units, duplicates, producers."""
    data = _tagged(approved, c.ruleset_id, c.bundle, c.records, c.sources)
    return sort(approved, data, c.writer, level="contribution").rejections


def _fixture_contribution(approved, source, to_stage):
    """A fixture's contribution, from bytes that hash to the trusted digest."""
    doc = read_tagged(source.tagged_bytes).payload
    view = approved.fresh()
    bundle = view.schemas[doc["ruleset_id"]].bundles[doc["bundle"]]
    writer = WriterContext("fixture", view.digest, fixture_document_sha256=source.trusted_sha256,
                           to_command=bundle.command)
    c = Contribution(to_stage, "fixture", writer, ROUTED, doc["ruleset_id"], doc["bundle"], tuple(doc["records"]),
                     tuple(doc["sources"]))
    problems = _contribution_rejections(approved, c)
    if problems:
        return Contribution(to_stage, "fixture", writer, ROUTING_ERROR, doc["ruleset_id"], doc["bundle"],
                            c.records, c.sources, "the fixture fails the consumer's record-level rules", problems)
    return c


# ------------------------------------------------------------------ ASSEMBLE
@dataclass(frozen=True)
class Assembly:
    status: str                         # sorted, rejected, waiting, blocked, not-run, refused
    reason: str = ""
    sort_result: object = None          # the request-level SortResult (sorted or rejected)
    writer: WriterContext = None        # the context of the assembled request, for STORE
    problems: tuple = field(default_factory=tuple)   # (contribution label, code, reason)
    contributions: tuple = ()           # what ASSEMBLE itself built (for inspection only)

    @property
    def document(self):
        return self.sort_result.document if self.sort_result is not None else None


def _prefixed(records, sources, prefix):
    """Record and SourceRef ids made unique per contribution (the content is unchanged)."""
    rename = {}
    new_sources = []
    for ref in sources:
        new = copy.deepcopy(ref)
        rename[ref["ref_id"]] = new["ref_id"] = f"{prefix}.{ref['ref_id']}"
        new_sources.append(new)
    new_records = []
    for rec in records:
        new = copy.deepcopy(rec)
        new["record_id"] = f"{prefix}.{rec['record_id']}"
        if "source_refs" in new:
            new["source_refs"] = [rename.get(r, r) for r in new["source_refs"]]
        new_records.append(new)
    return new_records, new_sources


def _slot(rec):
    key = tuple(next(p[k] for k in ("int", "rat", "text") if k in p) for p in rec.get("key", ()))
    if rec["kind"] == "cell":
        return ("cell", rec["tag"], key)
    if rec["kind"] == "row":
        return ("row", rec["tag"], key)
    return (rec["kind"], rec["tag"])


def assemble(approved, store, plan, *, trusted_head=None):
    """S.OP.ASSEMBLE for one planned consumer stage, from its plan.

    ASSEMBLE builds every contribution itself, from verified sources only (N-2): each edge
    source is ROUTEd here from its LOADed producer section, and each fixture's bytes must hash
    to their trusted digest. No contribution object is ever accepted from outside.
    Then: authorization and plan checks; routing-error -> not-run; a missing required source ->
    waiting; a blocked required one -> blocked (a blocked optional one is dropped); the same cell
    or row from two contributions -> contribution-conflict; the request-level SORT."""
    view = approved.fresh()
    spec = view.schemas[plan.ruleset_id].bundles[plan.bundle]
    problems, built = [], []
    for s in plan.sources:
        if isinstance(s, EdgeSource):
            built.append(route(approved, s.edge_id, store, s.instance_id, to_stage=plan.to_stage,
                               source_fixture=s.source_fixture, trusted_head=trusted_head))
        elif isinstance(s, FixtureSource) and sha256_hex(s.tagged_bytes) == s.trusted_sha256:
            built.append(_fixture_contribution(approved, s, plan.to_stage))
        else:
            problems.append(("fixture", "fixture-mismatch", "the fixture bytes do not hash to their trusted digest"))
    planned = list(plan.required) + list(plan.optional)
    present = {}
    for c in built:
        if not any(c.matches(p) for p in planned):
            problems.append((c.label, "unauthorized-writer", "not a planned contribution of this stage"))
            continue
        if c.label in present:
            problems.append((c.label, "contribution-conflict", "the same contribution twice"))
            continue
        present[c.label] = c
        if (c.ruleset_id, c.bundle) != (plan.ruleset_id, plan.bundle):
            problems.append((c.label, "unauthorized-writer", "the contribution is for another section"))
        elif not _input_writer_ok(view, spec, c.writer):
            problems.append((c.label, "unauthorized-writer", "its writer is not a writer of this section"))
    if problems:
        return Assembly("refused", "a contribution is not authorized", problems=tuple(problems),
                        contributions=tuple(built))
    for c in sorted(present.values(), key=lambda c: c.label):
        if c.outcome == ROUTING_ERROR:
            return Assembly("not-run", f"{c.label}: {c.reason}", problems=((c.label, ROUTING_ERROR, c.reason),),
                            contributions=tuple(built))
    missing = [p for p in plan.required if not any(c.matches(p) for c in present.values())]
    if missing:
        return Assembly("waiting", f"waiting for {missing}", contributions=tuple(built))
    for c in sorted(present.values(), key=lambda c: c.label):
        if c.outcome == BLOCKED and any(c.matches(p) for p in plan.required):
            return Assembly("blocked", f"{c.label}: {c.reason}", contributions=tuple(built))
    used = [present[label] for label in sorted(present) if present[label].outcome == ROUTED]
    seen = {}
    records, sources = [], []
    for i, c in enumerate(used, 1):
        recs, refs = _prefixed(c.records, c.sources, f"c{i}")
        for rec in recs:
            slot = _slot(rec)
            if slot in seen and slot[0] != "empty-table":
                problems.append((c.label, "contribution-conflict", f"{slot} is also supplied by {seen[slot]}"))
            seen.setdefault(slot, c.label)
        records += recs
        sources += refs
    if problems:
        return Assembly("refused", "contributions conflict", problems=tuple(problems), contributions=tuple(built))
    writers = tuple(c.writer for c in used)
    writer = writers[0] if len(writers) == 1 else WriterContext("assembled", view.digest, to_command=spec.command,
                                                                contributors=writers)
    result = sort(approved, _tagged(approved, plan.ruleset_id, plan.bundle, records, sources), writer)
    return Assembly("sorted" if result.accepted else "rejected", "" if result.accepted else "request-level SORT failed",
                    result, writer, contributions=tuple(built))


# ------------------------------------------------------------------ X.V1 ... X.V4
@dataclass(frozen=True)
class SourceVerification:
    """What verify_sources established. ``complete`` only if every SourceRef was fully verified
    (V-2: a permitted fixture digest alone verifies the fixture's identity, not its contents)."""
    problems: tuple             # (rule, ref_id, reason)
    identity_only: tuple        # (ref_id, reason): identity verified, contents not available here

    @property
    def complete(self):
        return not self.problems and not self.identity_only


def _fixture_rejections(approved, doc, data, sha):
    """The contribution-level SORT of a fixture document (V-3): tags, typed keys, values, units, and no
    duplicate or conflicting cell or repeated row; a partial fixture is allowed, as for any contribution.
    Only a fixture that passes is read, so its cells can never be silently collapsed."""
    view = approved.fresh()
    schema = view.schemas.get(doc["ruleset_id"])
    bundle = schema.bundles.get(doc["bundle"]) if schema else None
    if bundle is None:
        return sort(approved, data, None, level="contribution").rejections      # not a document of these rules
    writer = WriterContext("fixture", view.digest, fixture_document_sha256=sha, to_command=bundle.command)
    return sort(approved, data, writer, level="contribution").rejections


def verify_sources(approved, store, ruleset_id, payload, *, fixtures=(), fixture_shas=(), trusted_head=None):
    """The reference rules of §G.1.4 for every SourceRef of a request payload.

    Upstream sources (verified against the store):
    X.V1  the source is the recorded, published output of its run, with that SHA-256, and loadable;
    X.V2  the source table exists and exactly one row has the source key;
    X.V3  an approved edge into this bundle copies with this role from that producer bundle and
          source table into the derived table (V-1: otherwise the claimed copy is unverifiable, a
          problem), and every value it copies equals the source value;
    X.V4  each source KeyPart's kind matches the source table's key column.
    Fixture sources: the digest must be one of the request's trusted fixtures (X.V1). With the
    fixture's bytes (``fixtures``: FixtureSource rows, each hashing to its digest), its table, typed
    key, row and copied values are verified like an upstream source (V-2). Without them, the
    reference is reported as identity-only, never as completely verified."""
    from .sorter import _key_of_parts
    from .store import StoreRefused
    view = approved.fresh()
    schema = view.schemas[ruleset_id]
    bundle = schema.bundles[payload["type"]]
    entries = {e["run_id"]: e for e, _ in store.entries() if e.get("writer_kind") == "invocation"}
    rows_by_table = {f.table: payload.get(f.name, []) for f in bundle.fields.values() if f.kind == "table"}
    edges = {e["edge_id"]: e for e in view.payload["edges"]
             if (e["to_ruleset"], e["to_bundle"]) == (ruleset_id, bundle.name)}
    maps = [m for m in view.payload["edge_maps"] if m["edge_id"] in edges and m["to_kind"] == "cell"]
    fixture_docs = {s.trusted_sha256: s.tagged_bytes for s in fixtures if sha256_hex(s.tagged_bytes) == s.trusted_sha256}
    trusted = set(fixture_shas) | set(fixture_docs)
    problems, identity_only = [], []

    def derived_row(ref):
        d_spec = schema.tables.get(ref["derived_table"])
        d_key = _key_of_parts(ref["derived_key"], d_spec) if d_spec else None
        found = [r for r in rows_by_table.get(ref["derived_table"], []) if d_key is not None
                 and tuple(r[k] for k in d_spec.key) == d_key]
        return found[0] if found else None

    for ref in payload.get("sources", ()):
        rid = ref["ref_id"]
        if ref["origin"] == FIXTURE_ORIGIN:
            sha = ref["source_document_sha256"]
            if sha not in trusted:
                problems.append(("X.V1", rid, "the fixture document is not one of this request's trusted fixtures"))
                continue
            if sha not in fixture_docs:
                identity_only.append((rid, "the fixture's identity is trusted; its contents were not supplied"))
                continue
            doc = read_tagged(fixture_docs[sha]).payload
            invalid = _fixture_rejections(approved, doc, fixture_docs[sha], sha)
            if invalid:                       # V-3: the existing SORT validates the fixture before it is read
                problems.append(("X.V2", rid, "the fixture is not a valid, unambiguous document of its rules: "
                                              + ", ".join(sorted({r.check for r in invalid}))))
                continue
            f_schema = view.schemas.get(doc["ruleset_id"])
            f_spec = f_schema.tables.get(ref["source_table"]) if f_schema else None
            if f_spec is None:
                problems.append(("X.V2", rid, f"{ref['source_table']} is not a table of the fixture"))
                continue
            f_key = _key_of_parts(ref["source_key"], f_spec)
            if f_key is None:
                problems.append(("X.V4", rid, "the source key does not match the fixture table's key (names, kinds)"))
                continue
            cells = {}
            found_row = False
            for rec in doc["records"]:
                if rec["kind"] not in ("cell", "row") or rec["tag"].partition(".")[0] != f_spec.name:
                    continue
                if _key_of_parts(rec.get("key", []), f_spec) == f_key:
                    found_row = True
                    if rec["kind"] == "cell":
                        kind = next(k for k in ("int", "rat", "text", "bool", "list", "key_value") if k in rec)
                        value = rec[kind]
                        if kind == "list":
                            value = [next(v for k, v in item.items() if k != "type") for item in value]
                        cells[rec["tag"].partition(".")[2]] = value
            if not found_row:
                problems.append(("X.V2", rid, "no row of the fixture has that key"))
                continue
            dest = derived_row(ref)
            if ref["derived_table"] != f_spec.name or dest is None:
                identity_only.append((rid, "the fixture row exists; no same-table copy to compare"))
                continue
            for column, original in sorted(cells.items()):
                if column in dest and not _same(dest[column], original):
                    problems.append(("X.V3", rid, f"{f_spec.name}.{column} = {dest[column]} but the fixture has "
                                                  f"{original}"))
            continue
        entry = entries.get(ref.get("source_run"))
        if entry is None:
            problems.append(("X.V1", rid, "no recorded published output of that run"))
            continue
        try:
            source = store.load(entry["ruleset_id"], entry["bundle"], entry["instance_id"], approved=approved,
                                trusted_head=trusted_head)
        except StoreRefused as exc:
            problems.append(("X.V1", rid, f"the source section cannot be used: {exc.code}"))
            continue
        if source.sha256 != ref["source_document_sha256"]:
            problems.append(("X.V1", rid, "the source document's SHA-256 differs"))
            continue
        src_schema = view.schemas[entry["ruleset_id"]]
        s_spec = src_schema.tables.get(ref["source_table"])
        if s_spec is None:
            problems.append(("X.V2", rid, f"{ref['source_table']} is not a table of the source"))
            continue
        s_key = _key_of_parts(ref["source_key"], s_spec)
        if s_key is None:
            problems.append(("X.V4", rid, "the source key does not match the source table's key (names, kinds)"))
            continue
        src_payload = src_schema.decode(source.data, require_canonical=True).payload
        src_field = next(f.name for f in src_schema.bundles[src_payload["type"]].fields.values()
                         if f.kind == "table" and f.table == s_spec.name)
        matches = [r for r in src_payload.get(src_field, []) if tuple(r[k] for k in s_spec.key) == s_key]
        if len(matches) != 1:
            problems.append(("X.V2", rid, f"{len(matches)} source rows have that key"))
            continue
        applicable = [m for m in maps if (m["role"], _ref(m["from"])[0], m["to_table"]) ==
                      (ref["role"], s_spec.name, ref["derived_table"])
                      and (edges[m["edge_id"]]["from_ruleset"], edges[m["edge_id"]]["from_bundle"]) ==
                      (entry["ruleset_id"], entry["bundle"])]
        if not applicable:
            problems.append(("X.V3", rid, f"no approved edge copies with role {ref['role']!r} from "
                                          f"{entry['bundle']}.{s_spec.name} into {ref['derived_table']}: the claimed "
                                          "copy cannot be verified"))
            continue
        dest = derived_row(ref)
        if dest is None:
            problems.append(("X.V3", rid, "the derived row is not in the request"))
            continue
        for m in applicable:
            copied, original = dest.get(m["to_column"]), matches[0].get(_ref(m["from"])[1])
            if not _same(copied, original):
                problems.append(("X.V3", rid, f"{ref['derived_table']}.{m['to_column']} = {copied} but the source "
                                              f"{s_spec.name}.{_ref(m['from'])[1]} = {original}"))
    return SourceVerification(tuple(problems), tuple(identity_only))
