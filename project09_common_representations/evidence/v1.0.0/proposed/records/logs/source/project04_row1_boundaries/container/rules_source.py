"""The PROJECT-04 production rule document `project04.io` 0.2.0, transcribed from README §G.5.4.

Written as rule rows. The architecture reference is transcribed separately, as literal rows, in
reference_source.py, so S.OP.CHECK compares two independent transcriptions.

Readings, where §G.5.4 does not name a rule-language detail:
- R-1  TerminalSpan is one row and the text gives it no primary key, so it gets terminal_id.
- R-2  Piece.finish, terminal_start and terminal_end are optional. The terminal result columns are
       conditional on status, in the sets §G.5.4 names.
- R-3  OFFSET is not a rule-language type. Lattice.offset is RAT, unit u, S.C.nonneg, with
       offset < width. This is the same reading as PROJECT-02.
- R-4  One lattice and one piece are min_rows 1 and max_rows 1. Exactly one phase-A row and one
       phase-B row cannot be said by the rule language. The command checks it, and that is P04.E1.
- R-5  "M1 or an M4 refinement" is not a relation the rule language can state. The adapter checks it.
- R-6  The request groups are copied PROJECT-02 spans. The command checks that each equals the span
       of its sounds. A disagreement is an input error, not a silent replacement.
- R-7  Alignment.abs_index and piece_index are present only when status is aligned.
"""

RULESET, COMPONENT, VERSION = "project04.io", "P04", "0.2.0"
U, NONE = "u", "—"
OPS = ["P04.OP.ROW1", "P04.OP.TERMINAL"]
TERMINAL = ["valid", "absent", "not-at-finish", "off-grid", "invalid-span", "outside-piece"]
NOT_ABSENT = ["valid", "not-at-finish", "off-grid", "invalid-span", "outside-piece"]
NOT_VALID = ["absent", "not-at-finish", "off-grid", "invalid-span", "outside-piece"]


def _base(type_name, **cols):
    return {"type": type_name, "ruleset_id": RULESET, "version": VERSION, **cols}


def build():
    p = {"type": "RuleDocument", "rulesets": [], "commands": [], "tables": [], "columns": [], "foreign_keys": [],
         "conditions": [], "relations": [], "field_conditions": [], "bundles": [], "sections": [],
         "section_writers": [], "edges": [], "edge_steps": [], "edge_maps": []}
    p["rulesets"].append({"type": "RuleSet", "ruleset_id": RULESET, "version": VERSION, "schema": RULESET,
                          "schema_version": VERSION})

    def table(name, arch, statement, key, columns):
        p["tables"].append(_base("TableRule", table=name, architecture_id=arch, row_statement=statement,
                                 key_columns=list(key), producers=["fixture", COMPONENT], consumers=[COMPONENT]))
        for pos, (col, ctype, unit, *rest) in enumerate(columns):
            opts = rest[0] if rest else {}
            row = _base("ColumnRule", table=name, column=col, rule_id=f"P04.R.{name}.{col}", position=pos,
                        column_type=ctype, unit=unit, presence=opts.get("presence", "required"), is_key=col in key,
                        constraints=list(opts.get("constraints", ())))
            if "item" in opts:
                row["list_item_type"] = opts["item"]
            if "enum" in opts:
                row["enum_values"] = list(opts["enum"])
            p["columns"].append(row)

    def fk(fk_id, tab, cols, target, tcols):
        p["foreign_keys"].append(_base("ForeignKeyRule", fk_id=fk_id, table=tab, columns=list(cols),
                                       target_table=target, target_columns=list(tcols), presence="required",
                                       scope="same-bundle"))

    def condition(tab, col, when, values):
        p["conditions"].append(_base("ConditionRule", table=tab, column=col, when_column=when,
                                     when_values=list(values)))

    def relation(tab, rid, left, op, right):
        p["relations"].append(_base("RelationRule", table=tab, relation_id=rid, left=left, op=op, right=right))

    def tfield(bundle, field, tab, min_rows=1, max_rows=None):
        row = _base("BundleRule", bundle=bundle, field=field, field_kind="table", table=tab,
                    presence="required", min_rows=min_rows)
        if max_rows is not None:
            row["max_rows"] = max_rows
        p["bundles"].append(row)

    def command(name, request, result):
        p["commands"].append(_base("Command", command=name, component=COMPONENT, request_bundle=request,
                                   result_bundle=result))
        for bundle, role in ((request, "input"), (result, "output")):
            p["sections"].append(_base("SectionRule", bundle=bundle, owner=COMPONENT, operations=list(OPS),
                                       role=role, command=name))
        p["section_writers"].append(_base("SectionWriter", bundle=request, writer_id="fixture", kind="fixture"))
        p["section_writers"].append(_base("SectionWriter", bundle=result, writer_id=f"{COMPONENT}.{name}",
                                          kind="job", component=COMPONENT, command=name))

    table("Lattice", "P02.T.Lattice", "one row = the supplied Row 1 lattice", ["lattice_id"], [
        ("lattice_id", "ID", NONE), ("width", "WIDTH", U),
        ("offset", "RAT", U, {"constraints": ["S.C.nonneg"]})])
    table("Row", "P02.T.Row", "one row = one temporary row, copied from PROJECT-02", ["row_id"], [
        ("row_id", "ID", NONE), ("phase", "ENUM", NONE, {"enum": ["A", "B"]})])
    table("Sound", "P02.T.Sound", "one row = one sound, copied from PROJECT-02",
          ["row_id", "group_index", "sound_index"], [
              ("row_id", "ID", NONE), ("group_index", "NAT", NONE), ("sound_index", "NAT", NONE),
              ("start", "TIME", U), ("end", "TIME", U)])
    table("Group", "P02.T.Group", "one row = one copied group span", ["row_id", "group_index"], [
        ("row_id", "ID", NONE), ("group_index", "NAT", NONE), ("span_start", "TIME", U), ("span_end", "TIME", U)])
    table("Piece", "P04.T.Piece", "one row = the piece and its optional terminal", ["piece_id"], [
        ("piece_id", "ID", NONE), ("span_start", "TIME", U), ("span_end", "TIME", U),
        ("finish", "TIME", U, {"presence": "optional"}),
        ("terminal_start", "TIME", U, {"presence": "optional"}),
        ("terminal_end", "TIME", U, {"presence": "optional"})])
    table("Row1", "P04.T.Row1", "one row = the lattice placed over the piece", ["row1_id"], [
        ("row1_id", "ID", NONE), ("fit_mode", "ENUM", NONE, {"enum": ["G", "S"]}),
        ("start_abs", "INT", "abs1"), ("column_count", "POS", "cols1")])
    table("Column", "P04.T.Column", "one row = one Row 1 column", ["piece_index"], [
        ("piece_index", "NAT", "piece"), ("abs_index", "INT", "abs1"),
        ("start", "TIME", U), ("end", "TIME", U)])
    table("Alignment", "P04.T.Alignment", "one row = one source boundary against the lattice",
          ["row_id", "kind", "boundary_index"], [
              ("row_id", "ID", NONE), ("kind", "ENUM", NONE, {"enum": ["group", "sound"]}),
              ("boundary_index", "NAT", NONE), ("t", "TIME", U), ("required", "BOOL", NONE),
              ("status", "ENUM", NONE, {"enum": ["aligned", "non-aligned"]}),
              ("abs_index", "INT", "abs1", {"presence": "conditional"}),
              ("piece_index", "INT", "piece", {"presence": "conditional"})])
    table("GroupSpan", "P04.T.GroupSpan", "one row = one group seen on Row 1", ["row_id", "group_index"], [
        ("row_id", "ID", NONE), ("group_index", "NAT", NONE), ("phase", "ENUM", NONE, {"enum": ["A", "B"]}),
        ("span_start", "TIME", U), ("span_end", "TIME", U),
        ("start_abs", "INT", "abs1"), ("end_abs", "INT", "abs1"),
        ("start_piece", "INT", "piece"), ("end_piece", "INT", "piece")])
    table("TerminalSpan", "P04.T.TerminalSpan", "one row = the terminal classification", ["terminal_id"], [
        ("terminal_id", "ID", NONE), ("status", "ENUM", NONE, {"enum": TERMINAL}),
        ("finish", "TIME", U), ("finish_abs", "INT", "abs1"),
        ("terminal_start", "TIME", U, {"presence": "conditional"}),
        ("terminal_end", "TIME", U, {"presence": "conditional"}),
        ("start_abs", "INT", "abs1", {"presence": "conditional"}),
        ("end_abs", "INT", "abs1", {"presence": "conditional"}),
        ("start_piece", "INT", "piece", {"presence": "conditional"}),
        ("end_piece", "INT", "piece", {"presence": "conditional"}),
        ("n1", "POS", "cols1", {"presence": "conditional"}),
        ("reason", "TEXT", NONE, {"presence": "conditional"})])

    fk("P04.F.Sound.row", "Sound", ["row_id"], "Row", ["row_id"])
    fk("P04.F.Group.row", "Group", ["row_id"], "Row", ["row_id"])
    condition("Alignment", "abs_index", "status", ["aligned"])
    condition("Alignment", "piece_index", "status", ["aligned"])
    condition("TerminalSpan", "terminal_start", "status", NOT_ABSENT)
    condition("TerminalSpan", "terminal_end", "status", NOT_ABSENT)
    condition("TerminalSpan", "start_abs", "status", ["valid", "invalid-span"])
    condition("TerminalSpan", "end_abs", "status", ["valid", "invalid-span"])
    condition("TerminalSpan", "start_piece", "status", ["valid"])
    condition("TerminalSpan", "end_piece", "status", ["valid"])
    condition("TerminalSpan", "n1", "status", ["valid"])
    condition("TerminalSpan", "reason", "status", NOT_VALID)
    relation("Lattice", "P04.RL.Lattice.offset", "offset", "lt", "width")
    relation("Sound", "P04.RL.Sound.order", "start", "lt", "end")
    relation("Group", "P04.RL.Group.order", "span_start", "lt", "span_end")
    relation("Piece", "P04.RL.Piece.order", "span_start", "lt", "span_end")

    tfield("Row1Request", "lattice", "Lattice", max_rows=1)
    p["bundles"].append(_base("BundleRule", bundle="Row1Request", field="fit_mode", field_kind="scalar",
                              scalar_type="ENUM", scalar_enum_values=["G", "S"], scalar_unit=NONE,
                              presence="required"))
    tfield("Row1Request", "rows", "Row", min_rows=2, max_rows=2)
    tfield("Row1Request", "sounds", "Sound")
    tfield("Row1Request", "groups", "Group")
    tfield("Row1Request", "piece", "Piece", max_rows=1)
    tfield("Row1Result", "row1", "Row1", max_rows=1)
    tfield("Row1Result", "columns", "Column")
    tfield("Row1Result", "alignments", "Alignment")
    tfield("Row1Result", "group_spans", "GroupSpan")
    tfield("Row1Result", "terminal", "TerminalSpan", max_rows=1)
    command("row1", "Row1Request", "Row1Result")
    return p
