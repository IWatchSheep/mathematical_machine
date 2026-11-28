"""Test-only rule sets for the SORT acceptance examples E-S1 ... E-S11 (README §G.4.4.9).

The examples name tables of PROJECT-02, -03, -04 and -07, which have no approved
rule sets yet (PROJECT-02 is not authorized). So the examples run on small
**test rule sets** whose tables copy the README's columns for exactly those
tables (§G.5.2 Row, Sound, BoundarySet; §G.5.3 Lattice and MergeRequest; §G.5.4
TerminalSpan, reduced; §G.5.7 State, Edge, PathStep), plus the two test shapes
the examples describe (E-S9 composite key, E-S11 optional table field), and a
KEY-valued column (finding L-3).

**These are not project rule sets and are never approved for real use.** Their
architecture reference is derived from the rules themselves (``reference_from_rules``),
because they are test material, not architecture contracts. The real PROJECT-01
rule set keeps its separately transcribed, reviewed reference (fixtures.py).
"""

from machine_exchange import sha256_hex

from machine_sorter import encode_reference, encode_rules
from machine_sorter.sorter import WriterContext, approve_rules
from machine_sorter.tests import fixtures as fx

U = fx.U
RUN1 = "1" * 32


def _scalar(b, bundle, field, stype, unit, presence="required", item=None, enum=None):
    row = b._row("BundleRule", bundle=bundle, field=field, field_kind="scalar", scalar_type=stype,
                 scalar_unit=unit, presence=presence)
    if item:
        row["scalar_list_item_type"] = item
    if enum:
        row["scalar_enum_values"] = list(enum)
    b.p["bundles"].append(row)


def example_rules():
    rules, ref = fx.empty_rules(), fx.empty_reference()

    tf = fx.Builder(rules, ref, "test.fitting", "TF", "TF")         # shaped after §G.5.2
    tf.table("Row", "TF.T.Row", "one row = one row", ["row_id"], [
        ("row_id", "ID", U), ("phase", "ENUM", U, {"enum": ["A", "B"]})])
    tf.table("Sound", "TF.T.Sound", "one row = one sound", ["row_id", "group_index", "sound_index"], [
        ("row_id", "ID", U), ("group_index", "NAT", U), ("sound_index", "NAT", U), ("start", "TIME", "u"),
        ("end", "TIME", "u"), ("attribute", "TEXT", U, {"presence": "optional"})])
    tf.table("BoundarySet", "TF.T.BoundarySet", "one row = one boundary set", ["set_id"], [
        ("set_id", "ID", U), ("mode", "ENUM", U, {"enum": ["G", "S", "given"]}),
        ("points", "LIST", "u", {"item": "TIME", "constraints": ["S.C.strictly-increasing"]})])
    tf.fk("TF.F.Sound.row", "Sound", ["row_id"], "Row", ["row_id"])
    tf.relation("Sound", "TF.REL.start-end", "start", "lt", "end")
    tf.table_field("FitRowsRequest", "rows", "Row")
    tf.table_field("FitRowsRequest", "sounds", "Sound")
    _scalar(tf, "FitRowsRequest", "modes", "LIST", U, item="ENUM", enum=["G", "S"])
    tf.table_field("FitRowsResult", "rows", "Row")
    tf.table_field("FitRowsResult", "sounds", "Sound")
    tf.table_field("FitSetRequest", "sets", "BoundarySet")
    tf.table_field("FitSetResult", "sets", "BoundarySet")
    tf.command("fit-rows", "FitRowsRequest", "FitRowsResult", ["TF.OP.FIT"])
    tf.command("fit-set", "FitSetRequest", "FitSetResult", ["TF.OP.FIT"])

    tm = fx.Builder(rules, ref, "test.merge", "TM", "TM")            # shaped after §G.5.3
    tm.table("Lattice", "TM.T.Lattice", "one row = one lattice", ["lattice_id"], [
        ("lattice_id", "ID", U), ("width", "WIDTH", "u"), ("offset", "RAT", "u", {"constraints": ["S.C.nonneg"]})])
    tm.relation("Lattice", "TM.REL.offset", "offset", "lt", "width")
    tm.table_field("MergeRequest", "lattices", "Lattice", min_rows=2)
    rules["bundles"][-1]["max_rows"] = 2
    _scalar(tm, "MergeRequest", "lattice_a", "ID", U)
    _scalar(tm, "MergeRequest", "lattice_b", "ID", U)
    _scalar(tm, "MergeRequest", "cycle_start", "TIME", "u", presence="optional")
    tm.table_field("MergeResult", "lattices", "Lattice")
    tm.command("merge", "MergeRequest", "MergeResult", ["TM.OP.MERGE"])

    tj = fx.Builder(rules, ref, "test.journey", "TJ", "TJ")          # shaped after §G.5.7
    tj.table("State", "TJ.T.State", "one row = one state", ["state"], [("state", "ID", U)])
    tj.table("Edge", "TJ.T.Edge", "one row = one edge", ["from_state", "to_state"], [
        ("from_state", "ID", U), ("to_state", "ID", U)])
    tj.table("PathStep", "TJ.T.PathStep", "one row = one step of the path", ["step_index"], [
        ("step_index", "NAT", U), ("state", "ID", U)])
    tj.fk("TJ.F.Edge.from", "Edge", ["from_state"], "State", ["state"])
    tj.fk("TJ.F.Edge.to", "Edge", ["to_state"], "State", ["state"])
    tj.fk("TJ.F.PathStep.state", "PathStep", ["state"], "State", ["state"])
    tj.table_field("JourneyRequest", "states", "State")
    tj.table_field("JourneyRequest", "edges", "Edge")
    tj.table_field("JourneyRequest", "path", "PathStep")
    tj.table_field("JourneyResult", "states", "State")
    tj.command("journey", "JourneyRequest", "JourneyResult", ["TJ.OP.JOURNEY"])

    tt = fx.Builder(rules, ref, "test.terminal", "TT", "TT")         # §G.5.4 TerminalSpan, reduced
    tt.table("TerminalSpan", "TT.T.TerminalSpan", "one row = the terminal span", ["terminal_id"], [
        ("terminal_id", "ID", U), ("status", "ENUM", U, {"enum": ["valid", "absent", "off-grid"]}),
        ("n1", "POS", "cols1", {"presence": "conditional"})])
    tt.condition("TerminalSpan", "n1", "status", ["valid"])
    _scalar(tt, "Row1Request", "piece", "ID", U)
    tt.table_field("Row1Result", "terminal", "TerminalSpan")
    tt.command("row1", "Row1Request", "Row1Result", ["TT.OP.ROW1"])

    tk = fx.Builder(rules, ref, "test.keys", "TK", "TK")             # E-S9: a composite foreign key
    tk.table("Group", "TK.T.Group", "one row = one group", ["row_id", "group_index"], [
        ("row_id", "ID", U), ("group_index", "NAT", U)])
    tk.table("Sound", "TK.T.Sound", "one row = one sound", ["row_id", "group_index", "sound_index"], [
        ("row_id", "ID", U), ("group_index", "NAT", U), ("sound_index", "NAT", U)])
    tk.fk("TK.F.Sound.group", "Sound", ["row_id", "group_index"], "Group", ["row_id", "group_index"])
    tk.table("Ref", "TK.T.Ref", "one row = one optional reference to a group", ["ref_id"], [
        ("ref_id", "ID", U), ("g_row", "ID", U, {"presence": "optional"}),
        ("g_index", "NAT", U, {"presence": "optional"})])
    tk.fk("TK.F.Ref.group", "Ref", ["g_row", "g_index"], "Group", ["row_id", "group_index"], presence="optional",
          scope="either")
    tk.table_field("KeysRequest", "groups", "Group")
    tk.table_field("KeysRequest", "sounds", "Sound")
    tk.table_field("KeysRequest", "refs", "Ref", presence="optional", min_rows=0)
    tk.table_field("KeysResult", "sounds", "Sound")
    tk.command("keys", "KeysRequest", "KeysResult", ["TK.OP.KEYS"])

    to = fx.Builder(rules, ref, "test.optional", "TO", "TO")         # E-S11: an optional table field
    to.table("Note", "TO.T.Note", "one row = one note", ["note_id"], [("note_id", "ID", U), ("text", "TEXT", U)])
    to.table_field("OptRequest", "notes", "Note", presence="optional", min_rows=0)
    _scalar(to, "OptRequest", "label", "ID", U)
    to.table_field("OptResult", "notes", "Note", presence="optional", min_rows=0)
    to.command("opt", "OptRequest", "OptResult", ["TO.OP.OPT"])

    tl = fx.Builder(rules, ref, "test.links", "TL", "TL")            # L-3: a KEY-valued non-key column
    tl.table("Link", "TL.T.Link", "one row = one link to another row", ["id"], [("id", "ID", U), ("target", "KEY", U)])
    tl.table_field("LinkRequest", "links", "Link")
    tl.table_field("LinkResult", "links", "Link")
    tl.command("link", "LinkRequest", "LinkResult", ["TL.OP.LINK"])
    return rules, reference_from_rules(rules)


def reference_from_rules(rules):
    """TEST ONLY: an architecture reference that restates the rules (for test rule sets, which are
    not architecture contracts). Never used for a real project rule set."""
    ref = fx.empty_reference()
    comp = {}
    for c in rules["commands"]:
        comp[c["ruleset_id"]] = c["component"]
        ref["scope"].append({"type": "ArchScope", "component": c["component"], "command": c["command"],
                             "ruleset_id": c["ruleset_id"]})
        ref["commands"].append({"type": "ArchCommand", "component": c["component"], "command": c["command"],
                                "request_bundle": c["request_bundle"], "result_bundle": c["result_bundle"]})
    aid = {(t["ruleset_id"], t["table"]): t["architecture_id"] for t in rules["tables"]}
    for t in rules["tables"]:
        ref["tables"].append({"type": "ArchTable", "architecture_id": t["architecture_id"],
                              "key_columns": list(t["key_columns"])})
    for c in rules["columns"]:
        row = {"type": "ArchColumn", "architecture_id": aid[(c["ruleset_id"], c["table"])], "column": c["column"]}
        row.update({k: c[k] for k in ("column_type", "list_item_type", "unit", "presence", "enum_values",
                                       "constraints") if k in c})
        ref["columns"].append(row)
    for f in rules["foreign_keys"]:
        ref["foreign_keys"].append({"type": "ArchForeignKey", "fk_id": "A." + f["fk_id"],
                                    "architecture_id": aid[(f["ruleset_id"], f["table"])], "columns": list(f["columns"]),
                                    "target_architecture_id": aid[(f["ruleset_id"], f["target_table"])],
                                    "target_columns": list(f["target_columns"]), "presence": f["presence"],
                                    "scope": f["scope"]})
    for c in rules["conditions"]:
        ref["conditions"].append({"type": "ArchCondition", "architecture_id": aid[(c["ruleset_id"], c["table"])],
                                  "column": c["column"], "when_column": c["when_column"],
                                  "when_values": list(c["when_values"])})
    for r in rules["relations"]:
        ref["relations"].append({"type": "ArchRelation", "architecture_id": aid[(r["ruleset_id"], r["table"])],
                                 "relation_id": r["relation_id"], "left": r["left"], "op": r["op"], "right": r["right"]})
    for b in rules["bundles"]:
        row = {"type": "ArchBundleField", "component": comp[b["ruleset_id"]], "bundle": b["bundle"],
               "field": b["field"], "field_kind": b["field_kind"], "presence": b["presence"]}
        if b["field_kind"] == "table":
            row["architecture_id"] = aid[(b["ruleset_id"], b["table"])]
        row.update({k: b[k] for k in ("scalar_type", "scalar_list_item_type", "scalar_enum_values", "scalar_unit",
                                       "min_rows", "max_rows") if k in b})
        ref["bundle_fields"].append(row)
    for c in rules["field_conditions"]:
        row = {"type": "ArchFieldCondition", "component": comp[c["ruleset_id"]], "bundle": c["bundle"],
               "field": c["field"], "when_field": c["when_field"], "when_values": list(c["when_values"])}
        if "when_column" in c:
            row["when_column"] = c["when_column"]
        ref["field_conditions"].append(row)
    for s in rules["sections"]:
        for op in s["operations"]:
            row = {"type": "ArchOperation", "component": s["owner"], "command": s["command"], "operation_id": op}
            if row not in ref["operations"]:
                ref["operations"].append(row)
    return ref


def approve(rules, ref):
    """Approve with digests taken as trusted (the test is the trusted configuration)."""
    rb, fb = encode_rules(rules), encode_reference(ref)
    return approve_rules(rb, fb, trusted_digest=sha256_hex(rb), trusted_reference_digest=sha256_hex(fb))


def fixture_writer(approved, command, sha="a" * 64):
    return WriterContext("fixture", approved.digest, fixture_document_sha256=sha, to_command=command)


def job_writer(approved, component, command, run_id=RUN1):
    return WriterContext("invocation", approved.digest, component=component, command=command, run_id=run_id)


# ---------------------------------------------------------------- tagged-document builders
def kp(column, value):
    from fractions import Fraction
    kind = "text" if isinstance(value, str) else "rat" if isinstance(value, Fraction) else "int"
    return {"type": "KeyPart", "column": column, kind: value}


class Doc:
    """A tagged document under construction (record ids d001, d002, …)."""

    def __init__(self, approved, ruleset_id, bundle):
        self.p = {"type": "TaggedDocument", "ruleset_id": ruleset_id, "ruleset_version": "1.0.0",
                  "ruleset_sha256": approved.digest, "bundle": bundle, "records": [], "sources": []}
        self.count = 0                  # a counter, not len(records): tests remove records

    def _add(self, kind, tag, key=None, unit=None, **value):
        self.count += 1
        rec = {"type": "TaggedRecord", "record_id": f"d{self.count:03d}", "kind": kind, "tag": tag}
        if key is not None:
            rec["key"] = [kp(c, v) for c, v in key]
        if unit:
            rec["unit"] = unit
        rec.update(value)
        self.p["records"].append(rec)
        return rec

    def cell(self, tag, key, unit=None, **value):
        return self._add("cell", tag, key, unit, **value)

    def row(self, tag, key):
        return self._add("row", tag, key)

    def scalar(self, tag, unit=None, **value):
        return self._add("scalar", tag, None, unit, **value)

    def empty(self, tag):
        return self._add("empty-table", tag)

    def bytes(self):
        from machine_sorter.tagged import encode_tagged
        return encode_tagged(self.p)
