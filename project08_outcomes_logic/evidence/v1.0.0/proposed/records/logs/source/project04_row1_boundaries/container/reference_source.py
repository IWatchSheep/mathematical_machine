"""The PROJECT-04 architecture reference, as literal rows transcribed from README §G.5.4.

Written separately from rules_source.py and never derived from it. The readings R-1 through R-7 are
recorded in rules_source.py; this file states their outcome as rows.
"""

U, N = "u", "—"
COMPONENT, RULESET = "P04", "project04.io"
TERMINAL = ["valid", "absent", "not-at-finish", "off-grid", "invalid-span", "outside-piece"]
NOT_ABSENT = ["valid", "not-at-finish", "off-grid", "invalid-span", "outside-piece"]
NOT_VALID = ["absent", "not-at-finish", "off-grid", "invalid-span", "outside-piece"]

TABLES = [
    ("P02.T.Lattice", ["lattice_id"]),
    ("P02.T.Row", ["row_id"]),
    ("P02.T.Sound", ["row_id", "group_index", "sound_index"]),
    ("P02.T.Group", ["row_id", "group_index"]),
    ("P04.T.Piece", ["piece_id"]),
    ("P04.T.Row1", ["row1_id"]),
    ("P04.T.Column", ["piece_index"]),
    ("P04.T.Alignment", ["row_id", "kind", "boundary_index"]),
    ("P04.T.GroupSpan", ["row_id", "group_index"]),
    ("P04.T.TerminalSpan", ["terminal_id"]),
]

COLUMNS = [
    ("P02.T.Lattice", "lattice_id", "ID", None, N, "required", None, []),
    ("P02.T.Lattice", "width", "WIDTH", None, U, "required", None, []),
    ("P02.T.Lattice", "offset", "RAT", None, U, "required", None, ["S.C.nonneg"]),
    ("P02.T.Row", "row_id", "ID", None, N, "required", None, []),
    ("P02.T.Row", "phase", "ENUM", None, N, "required", ["A", "B"], []),
    ("P02.T.Sound", "row_id", "ID", None, N, "required", None, []),
    ("P02.T.Sound", "group_index", "NAT", None, N, "required", None, []),
    ("P02.T.Sound", "sound_index", "NAT", None, N, "required", None, []),
    ("P02.T.Sound", "start", "TIME", None, U, "required", None, []),
    ("P02.T.Sound", "end", "TIME", None, U, "required", None, []),
    ("P02.T.Group", "row_id", "ID", None, N, "required", None, []),
    ("P02.T.Group", "group_index", "NAT", None, N, "required", None, []),
    ("P02.T.Group", "span_start", "TIME", None, U, "required", None, []),
    ("P02.T.Group", "span_end", "TIME", None, U, "required", None, []),
    ("P04.T.Piece", "piece_id", "ID", None, N, "required", None, []),
    ("P04.T.Piece", "span_start", "TIME", None, U, "required", None, []),
    ("P04.T.Piece", "span_end", "TIME", None, U, "required", None, []),
    ("P04.T.Piece", "finish", "TIME", None, U, "optional", None, []),
    ("P04.T.Piece", "terminal_start", "TIME", None, U, "optional", None, []),
    ("P04.T.Piece", "terminal_end", "TIME", None, U, "optional", None, []),
    ("P04.T.Row1", "row1_id", "ID", None, N, "required", None, []),
    ("P04.T.Row1", "fit_mode", "ENUM", None, N, "required", ["G", "S"], []),
    ("P04.T.Row1", "start_abs", "INT", None, "abs1", "required", None, []),
    ("P04.T.Row1", "column_count", "POS", None, "cols1", "required", None, []),
    ("P04.T.Column", "piece_index", "NAT", None, "piece", "required", None, []),
    ("P04.T.Column", "abs_index", "INT", None, "abs1", "required", None, []),
    ("P04.T.Column", "start", "TIME", None, U, "required", None, []),
    ("P04.T.Column", "end", "TIME", None, U, "required", None, []),
    ("P04.T.Alignment", "row_id", "ID", None, N, "required", None, []),
    ("P04.T.Alignment", "kind", "ENUM", None, N, "required", ["group", "sound"], []),
    ("P04.T.Alignment", "boundary_index", "NAT", None, N, "required", None, []),
    ("P04.T.Alignment", "t", "TIME", None, U, "required", None, []),
    ("P04.T.Alignment", "required", "BOOL", None, N, "required", None, []),
    ("P04.T.Alignment", "status", "ENUM", None, N, "required", ["aligned", "non-aligned"], []),
    ("P04.T.Alignment", "abs_index", "INT", None, "abs1", "conditional", None, []),
    ("P04.T.Alignment", "piece_index", "INT", None, "piece", "conditional", None, []),
    ("P04.T.GroupSpan", "row_id", "ID", None, N, "required", None, []),
    ("P04.T.GroupSpan", "group_index", "NAT", None, N, "required", None, []),
    ("P04.T.GroupSpan", "phase", "ENUM", None, N, "required", ["A", "B"], []),
    ("P04.T.GroupSpan", "span_start", "TIME", None, U, "required", None, []),
    ("P04.T.GroupSpan", "span_end", "TIME", None, U, "required", None, []),
    ("P04.T.GroupSpan", "start_abs", "INT", None, "abs1", "required", None, []),
    ("P04.T.GroupSpan", "end_abs", "INT", None, "abs1", "required", None, []),
    ("P04.T.GroupSpan", "start_piece", "INT", None, "piece", "required", None, []),
    ("P04.T.GroupSpan", "end_piece", "INT", None, "piece", "required", None, []),
    ("P04.T.TerminalSpan", "terminal_id", "ID", None, N, "required", None, []),
    ("P04.T.TerminalSpan", "status", "ENUM", None, N, "required", TERMINAL, []),
    ("P04.T.TerminalSpan", "finish", "TIME", None, U, "required", None, []),
    ("P04.T.TerminalSpan", "finish_abs", "INT", None, "abs1", "required", None, []),
    ("P04.T.TerminalSpan", "terminal_start", "TIME", None, U, "conditional", None, []),
    ("P04.T.TerminalSpan", "terminal_end", "TIME", None, U, "conditional", None, []),
    ("P04.T.TerminalSpan", "start_abs", "INT", None, "abs1", "conditional", None, []),
    ("P04.T.TerminalSpan", "end_abs", "INT", None, "abs1", "conditional", None, []),
    ("P04.T.TerminalSpan", "start_piece", "INT", None, "piece", "conditional", None, []),
    ("P04.T.TerminalSpan", "end_piece", "INT", None, "piece", "conditional", None, []),
    ("P04.T.TerminalSpan", "n1", "POS", None, "cols1", "conditional", None, []),
    ("P04.T.TerminalSpan", "reason", "TEXT", None, N, "conditional", None, []),
]

FOREIGN_KEYS = [
    ("P04.AF.Sound.row", "P02.T.Sound", ["row_id"], "P02.T.Row", ["row_id"], "required"),
    ("P04.AF.Group.row", "P02.T.Group", ["row_id"], "P02.T.Row", ["row_id"], "required"),
]

CONDITIONS = [
    ("P04.T.Alignment", "abs_index", "status", ["aligned"]),
    ("P04.T.Alignment", "piece_index", "status", ["aligned"]),
    ("P04.T.TerminalSpan", "terminal_start", "status", NOT_ABSENT),
    ("P04.T.TerminalSpan", "terminal_end", "status", NOT_ABSENT),
    ("P04.T.TerminalSpan", "start_abs", "status", ["valid", "invalid-span"]),
    ("P04.T.TerminalSpan", "end_abs", "status", ["valid", "invalid-span"]),
    ("P04.T.TerminalSpan", "start_piece", "status", ["valid"]),
    ("P04.T.TerminalSpan", "end_piece", "status", ["valid"]),
    ("P04.T.TerminalSpan", "n1", "status", ["valid"]),
    ("P04.T.TerminalSpan", "reason", "status", NOT_VALID),
]

RELATIONS = [
    ("P02.T.Lattice", "P04.AR.Lattice.offset", "offset", "lt", "width"),
    ("P02.T.Sound", "P04.AR.Sound.order", "start", "lt", "end"),
    ("P02.T.Group", "P04.AR.Group.order", "span_start", "lt", "span_end"),
    ("P04.T.Piece", "P04.AR.Piece.order", "span_start", "lt", "span_end"),
]

COMMANDS = [("row1", "Row1Request", "Row1Result", ["P04.OP.ROW1", "P04.OP.TERMINAL"])]

TABLE_FIELDS = [
    ("Row1Request", "lattice", "P02.T.Lattice", "required", 1, 1),
    ("Row1Request", "rows", "P02.T.Row", "required", 2, 2),
    ("Row1Request", "sounds", "P02.T.Sound", "required", 1, None),
    ("Row1Request", "groups", "P02.T.Group", "required", 1, None),
    ("Row1Request", "piece", "P04.T.Piece", "required", 1, 1),
    ("Row1Result", "row1", "P04.T.Row1", "required", 1, 1),
    ("Row1Result", "columns", "P04.T.Column", "required", 1, None),
    ("Row1Result", "alignments", "P04.T.Alignment", "required", 1, None),
    ("Row1Result", "group_spans", "P04.T.GroupSpan", "required", 1, None),
    ("Row1Result", "terminal", "P04.T.TerminalSpan", "required", 1, 1),
]


def build():
    ref = {"type": "ArchitectureReference", "scope": [], "tables": [], "columns": [], "foreign_keys": [],
           "conditions": [], "relations": [], "field_conditions": [], "commands": [], "bundle_fields": [],
           "operations": []}
    for aid, key in TABLES:
        ref["tables"].append({"type": "ArchTable", "architecture_id": aid, "key_columns": list(key)})
    for aid, col, ctype, item, unit, presence, enum, constraints in COLUMNS:
        row = {"type": "ArchColumn", "architecture_id": aid, "column": col, "column_type": ctype, "unit": unit,
               "presence": presence, "constraints": list(constraints)}
        if item:
            row["list_item_type"] = item
        if enum:
            row["enum_values"] = list(enum)
        ref["columns"].append(row)
    for fk_id, aid, cols, target, tcols, presence in FOREIGN_KEYS:
        ref["foreign_keys"].append({"type": "ArchForeignKey", "fk_id": fk_id, "architecture_id": aid,
                                    "columns": list(cols), "target_architecture_id": target,
                                    "target_columns": list(tcols), "presence": presence, "scope": "same-bundle"})
    for aid, col, when, values in CONDITIONS:
        ref["conditions"].append({"type": "ArchCondition", "architecture_id": aid, "column": col,
                                  "when_column": when, "when_values": list(values)})
    for aid, rid, left, op, right in RELATIONS:
        ref["relations"].append({"type": "ArchRelation", "architecture_id": aid, "relation_id": rid, "left": left,
                                 "op": op, "right": right})
    for command, request, result, operations in COMMANDS:
        ref["scope"].append({"type": "ArchScope", "component": COMPONENT, "command": command, "ruleset_id": RULESET})
        ref["commands"].append({"type": "ArchCommand", "component": COMPONENT, "command": command,
                                "request_bundle": request, "result_bundle": result})
        for op in operations:
            ref["operations"].append({"type": "ArchOperation", "component": COMPONENT, "command": command,
                                      "operation_id": op})
    for bundle, field, aid, presence, min_rows, max_rows in TABLE_FIELDS:
        row = {"type": "ArchBundleField", "component": COMPONENT, "bundle": bundle, "field": field,
               "field_kind": "table", "architecture_id": aid, "presence": presence, "min_rows": min_rows}
        if max_rows is not None:
            row["max_rows"] = max_rows
        ref["bundle_fields"].append(row)
    ref["bundle_fields"].append({
        "type": "ArchBundleField", "component": COMPONENT, "bundle": "Row1Request", "field": "fit_mode",
        "field_kind": "scalar", "scalar_type": "ENUM", "scalar_enum_values": ["G", "S"], "scalar_unit": N,
        "presence": "required"})
    return ref
