"""INFRA-03 stage S-5: S.OP.TAG and normalize (README §G.4.4.5, S.V2).

TAG turns a bundle payload (already valid under the generated schema) into a
tagged document:
- a **cell** record for every present non-key cell;
- a **row** record for every row of an all-key table, and for any row with no
  present non-key cell;
- a **scalar** record for every present scalar field;
- an **empty-table** record for every present table field with zero rows;
- nothing for an absent optional field.

Each SourceRef row is carried in ``sources`` and attached (``source_refs``) to the
first record of the row it describes. Records are emitted in canonical order and
numbered r00001, r00002, …, so TAG is deterministic.

``normalize(p)`` = p with every table's rows in canonical key order (S.V3), the
SourceRef rows ordered by ref_id, and an empty ``sources`` list removed (an empty
list and an absent field both mean "no SourceRef rows"). Everything else (scalars,
empty tables, absent optional fields, list contents, index columns) is unchanged.

S.V2: SORT(TAG(p)) = normalize(p).
"""

import copy

from .generator import SOURCES
from .tagged import encode_tagged
from .values import kind_of


def _keyparts(spec, key):
    out = []
    for name, value in zip(spec.key, key):
        out.append({"type": "KeyPart", "column": name, kind_of(spec.columns[name].rule.column_type): value})
    return out


def _value_fields(rule, value):
    kind = kind_of(rule.column_type)
    if kind == "list":
        item = kind_of(rule.list_item_type)
        return {"list": [{"type": "Value", item: v} for v in value]}
    if kind == "key_value":                            # a KEY value: never the record's own key (L-3)
        return {"key_value": [dict(part) for part in value]}
    return {kind: value}


def normalize(schema, payload):
    """The canonical form of a bundle payload (see the module text)."""
    bundle = schema.bundles[payload["type"]]
    out = copy.deepcopy(payload)
    for f in bundle.fields.values():
        if f.kind == "table" and f.name in out:
            spec = schema.tables[f.table]
            out[f.name] = sorted(out[f.name], key=lambda row: tuple(row[k] for k in spec.key))
    if SOURCES in out:
        if out[SOURCES]:
            out[SOURCES] = sorted(out[SOURCES], key=lambda r: r["ref_id"])
        else:
            del out[SOURCES]
    return out


def tag(approved, ruleset_id, payload):
    """S.OP.TAG: a bundle payload of an approved rule set -> a TaggedDocument payload."""
    approved = approved.fresh()                            # exactly the approved rules (L-2)
    schema = approved.schemas[ruleset_id]
    schema.encode(payload)                                 # the payload must be valid under the generated schema
    p = normalize(schema, payload)
    bundle = schema.bundles[p["type"]]
    records = []

    def add(kind, tag_, key=None, rule=None, value=None):
        rec = {"type": "TaggedRecord", "record_id": f"r{len(records) + 1:05d}", "kind": kind, "tag": tag_}
        if key is not None:
            rec["key"] = key
        if rule is not None:
            rec.update(_value_fields(rule, value))
            if rule.unit != "—":
                rec["unit"] = rule.unit
        records.append(rec)
        return rec

    first_record = {}                                      # (table, key) -> record
    for f in sorted(bundle.fields.values(), key=lambda f: f.name):
        if f.name not in p:
            continue
        if f.kind == "scalar":
            add("scalar", f"{bundle.name}.{f.name}", rule=f.rule, value=p[f.name])
            continue
        spec = schema.tables[f.table]
        if not p[f.name]:
            add("empty-table", f.table)
            continue
        for row in p[f.name]:
            key = tuple(row[k] for k in spec.key)
            parts = _keyparts(spec, key)
            present = [c for c in spec.columns.values() if not c.is_key and c.name in row]
            if not present:
                first_record[(f.table, key)] = add("row", f.table, key=parts)
            for col in present:
                rec = add("cell", f"{f.table}.{col.name}", key=parts, rule=col.rule, value=row[col.name])
                first_record.setdefault((f.table, key), rec)
    for ref in p.get(SOURCES, ()):
        spec = schema.tables.get(ref["derived_table"])
        if spec is None:
            continue
        parts = ref["derived_key"]
        key = tuple(next(part[k] for k in ("int", "rat", "text") if k in part) for part in parts)
        rec = first_record.get((ref["derived_table"], key))
        if rec is not None:
            rec.setdefault("source_refs", []).append(ref["ref_id"])
    return {"type": "TaggedDocument", "ruleset_id": ruleset_id, "ruleset_version": schema.version,
            "ruleset_sha256": approved.digest, "bundle": bundle.name, "records": records,
            "sources": list(p.get(SOURCES, ()))}


def tag_bytes(approved, ruleset_id, payload):
    """TAG, encoded canonically as a ``machine-sorter.tagged`` document."""
    return encode_tagged(tag(approved, ruleset_id, payload))
