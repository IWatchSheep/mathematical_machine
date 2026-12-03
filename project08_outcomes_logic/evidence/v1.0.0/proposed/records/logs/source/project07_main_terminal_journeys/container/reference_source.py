"""The PROJECT-07 architecture reference, as literal rows transcribed from README §G.5.7.

Written separately from rules_source.py and never derived from it. The readings R-1 through R-6 are
recorded in rules_source.py; this file states their outcome as rows.
"""

U, N = "u", "—"
COMPONENT, RULESET = "P07", "project07.io"
JOURNEY = ["main-journey", "not-first-arrival", "not-arrived"]
EPISODE = ["produced", "journey-not-main", "not-arrived", "terminal-not-valid", "no-terminal-supplied"]
ARRIVED = ["main-journey", "not-first-arrival"]
TERMINAL = ["valid", "absent", "not-at-finish", "off-grid", "invalid-span", "outside-piece"]
NOT_ABSENT = ["valid", "not-at-finish", "off-grid", "invalid-span", "outside-piece"]
NOT_VALID = ["absent", "not-at-finish", "off-grid", "invalid-span", "outside-piece"]

TABLES = [
    ("P07.T.State", ["state"]),
    ("P07.T.Edge", ["from_state", "to_state"]),
    ("P07.T.Goal", ["state"]),
    ("P07.T.PathStep", ["step_index"]),
    ("P07.T.StepGroup", ["step"]),
    ("P07.T.Phase", ["step"]),
    ("P07.T.Journey", ["journey_id"]),
    ("P07.T.Prefix", ["step_index"]),
    ("P07.T.TerminalStep", ["level"]),
    ("P07.T.Episode", ["episode_id"]),
    ("P04.T.GroupSpan", ["row_id", "group_index"]),
    ("P04.T.TerminalSpan", ["terminal_id"]),
    ("P05.T.Curve", ["curve_id"]),
    ("P05.T.Knot", ["curve_id", "j"]),
    ("P01.T.Chain", ["chain_id"]),
]

COLUMNS = [
    ("P07.T.State", "state", "ID", None, N, "required", None, []),
    ("P07.T.Edge", "from_state", "ID", None, N, "required", None, []),
    ("P07.T.Edge", "to_state", "ID", None, N, "required", None, []),
    ("P07.T.Goal", "state", "ID", None, N, "required", None, []),
    ("P07.T.PathStep", "step_index", "NAT", None, N, "required", None, []),
    ("P07.T.PathStep", "state", "ID", None, N, "required", None, []),
    ("P07.T.StepGroup", "step", "POS", None, N, "required", None, []),
    ("P07.T.StepGroup", "row_id", "ID", None, N, "required", None, []),
    ("P07.T.StepGroup", "group_index", "NAT", None, N, "required", None, []),
    ("P07.T.Phase", "step", "POS", None, N, "required", None, []),
    ("P07.T.Phase", "phase", "ENUM", None, N, "required", ["A", "B"], []),
    ("P07.T.Phase", "start_abs", "INT", None, "abs1", "required", None, []),
    ("P07.T.Phase", "end_abs", "INT", None, "abs1", "required", None, []),
    ("P07.T.Journey", "journey_id", "ID", None, N, "required", None, []),
    ("P07.T.Journey", "status", "ENUM", None, N, "required", JOURNEY, []),
    ("P07.T.Journey", "first_arrival_index", "NAT", None, N, "conditional", None, []),
    ("P07.T.Journey", "last_index", "NAT", None, N, "required", None, []),
    ("P07.T.Journey", "episode_status", "ENUM", None, N, "required", EPISODE, []),
    ("P07.T.Prefix", "step_index", "NAT", None, N, "required", None, []),
    ("P07.T.Prefix", "state", "ID", None, N, "required", None, []),
    ("P07.T.TerminalStep", "level", "NAT", None, "level", "required", None, []),
    ("P07.T.TerminalStep", "knot_term", "NAT", None, "term", "required", None, []),
    ("P07.T.TerminalStep", "knot_abs", "INT", None, "abs1", "required", None, []),
    ("P07.T.Episode", "episode_id", "ID", None, N, "required", None, []),
    ("P07.T.Episode", "journey_id", "ID", None, N, "required", None, []),
    ("P07.T.Episode", "n2", "POS", None, "cols1", "required", None, []),
    ("P07.T.Episode", "n3", "POS", None, "cols1", "required", None, []),
    ("P07.T.Episode", "n1", "POS", None, "cols1", "required", None, []),
    ("P07.T.Episode", "skeleton_chain_id", "ID", None, N, "required", None, []),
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
    ("P05.T.Curve", "curve_id", "ID", None, N, "required", None, []),
    ("P05.T.Curve", "n1", "POS", None, "cols1", "required", None, []),
    ("P05.T.Curve", "composition", "LIST", "POS", "cols1", "required", None, ["S.C.nonempty-list"]),
    ("P05.T.Knot", "curve_id", "ID", None, N, "required", None, []),
    ("P05.T.Knot", "j", "NAT", None, "level", "required", None, []),
    ("P05.T.Knot", "column", "NAT", None, "term", "required", None, []),
    ("P05.T.Knot", "height", "HEIGHT", None, N, "required", None, []),
    ("P01.T.Chain", "chain_id", "ID", None, N, "required", None, []),
    ("P01.T.Chain", "n", "POS", None, "unit(n)", "required", None, []),
    ("P01.T.Chain", "cuts", "LIST", "NAT", "unit(n)", "required", None, ["S.C.strictly-increasing"]),
]

FOREIGN_KEYS = [
    ("P07.F.Edge.from", "P07.T.Edge", ["from_state"], "P07.T.State", ["state"], "required"),
    ("P07.F.Edge.to", "P07.T.Edge", ["to_state"], "P07.T.State", ["state"], "required"),
    ("P07.F.Goal.state", "P07.T.Goal", ["state"], "P07.T.State", ["state"], "required"),
    ("P07.F.PathStep.state", "P07.T.PathStep", ["state"], "P07.T.State", ["state"], "required"),
    ("P07.F.Prefix.state", "P07.T.Prefix", ["state"], "P07.T.State", ["state"], "required"),
    ("P07.F.StepGroup.span", "P07.T.StepGroup", ["row_id", "group_index"], "P04.T.GroupSpan",
     ["row_id", "group_index"], "required"),
    ("P07.F.Knot.curve", "P05.T.Knot", ["curve_id"], "P05.T.Curve", ["curve_id"], "required"),
    ("P07.F.Episode.journey", "P07.T.Episode", ["journey_id"], "P07.T.Journey", ["journey_id"], "required"),
    ("P07.F.Episode.chain", "P07.T.Episode", ["skeleton_chain_id"], "P01.T.Chain", ["chain_id"], "required"),
]

CONDITIONS = [
    ("P07.T.Journey", "first_arrival_index", "status", ARRIVED),
    ("P04.T.TerminalSpan", "terminal_start", "status", NOT_ABSENT),
    ("P04.T.TerminalSpan", "terminal_end", "status", NOT_ABSENT),
    ("P04.T.TerminalSpan", "start_abs", "status", ["valid", "invalid-span"]),
    ("P04.T.TerminalSpan", "end_abs", "status", ["valid", "invalid-span"]),
    ("P04.T.TerminalSpan", "start_piece", "status", ["valid"]),
    ("P04.T.TerminalSpan", "end_piece", "status", ["valid"]),
    ("P04.T.TerminalSpan", "n1", "status", ["valid"]),
    ("P04.T.TerminalSpan", "reason", "status", NOT_VALID),
]

COMMANDS = [("journey", "JourneyRequest", "JourneyResult",
             ["P07.OP.PHASES", "P07.OP.JOURNEY", "P07.OP.EPISODE"])]

TABLE_FIELDS = [
    ("JourneyRequest", "states", "P07.T.State", "required", 1, None),
    ("JourneyRequest", "edges", "P07.T.Edge", "required", 0, None),
    ("JourneyRequest", "goals", "P07.T.Goal", "required", 0, None),
    ("JourneyRequest", "path", "P07.T.PathStep", "required", 1, None),
    ("JourneyRequest", "step_groups", "P07.T.StepGroup", "required", 0, None),
    ("JourneyRequest", "group_spans", "P04.T.GroupSpan", "required", 1, None),
    ("JourneyRequest", "terminal", "P04.T.TerminalSpan", "optional", 0, 1),
    ("JourneyRequest", "curve", "P05.T.Curve", "optional", 0, 1),
    ("JourneyRequest", "knots", "P05.T.Knot", "optional", 0, None),
    ("JourneyResult", "journey", "P07.T.Journey", "required", 1, 1),
    ("JourneyResult", "prefix", "P07.T.Prefix", "optional", 0, None),
    ("JourneyResult", "phases", "P07.T.Phase", "required", 0, None),
    ("JourneyResult", "terminal_steps", "P07.T.TerminalStep", "optional", 0, None),
    ("JourneyResult", "episode", "P07.T.Episode", "optional", 0, 1),
    ("JourneyResult", "chains", "P01.T.Chain", "optional", 0, 1),
    ("JourneyResult", "states", "P07.T.State", "required", 1, None),
    ("JourneyResult", "edges", "P07.T.Edge", "required", 0, None),
    ("JourneyResult", "goals", "P07.T.Goal", "required", 0, None),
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
    return ref
