"""The approved PROJECT-03 architecture reference, as literal rows transcribed from README §G.5.3.

Written separately from rules_source.py and never derived from it. The readings R-1 through R-6 are
recorded in rules_source.py; this file states their outcome as rows.
"""

U, N = "u", "—"
COMPONENT, RULESET = "P03", "project03.io"

TABLES = [
    ("P02.T.Lattice", ["lattice_id"]),
    ("P03.T.M1", ["lattice_id"]),
    ("P03.T.Period", ["period_id"]),
    ("P03.T.M2", ["m2_id"]),
    ("P03.T.RowUnits", ["lattice"]),
    ("P03.T.Identity", ["identity"]),
    ("P03.T.CycleCheck", ["check_id"]),
    ("P03.T.Union", ["union_id"]),
    ("P01.T.Chain", ["chain_id"]),
]

COLUMNS = [
    ("P02.T.Lattice", "lattice_id", "ID", None, N, "required", None, []),
    ("P02.T.Lattice", "width", "WIDTH", None, U, "required", None, []),
    ("P02.T.Lattice", "offset", "RAT", None, U, "required", None, ["S.C.nonneg"]),
    ("P03.T.M1", "lattice_id", "ID", None, N, "required", None, []),
    ("P03.T.M1", "width", "WIDTH", None, U, "required", None, []),
    ("P03.T.M1", "offset", "RAT", None, U, "required", None, ["S.C.nonneg"]),
    ("P03.T.Period", "period_id", "ID", None, N, "required", None, []),
    ("P03.T.Period", "lcm", "WIDTH", None, U, "required", None, []),
    ("P03.T.M2", "m2_id", "ID", None, N, "required", None, []),
    ("P03.T.M2", "status", "ENUM", None, N, "required", ["exists", "no-common-cycle"], []),
    ("P03.T.M2", "base", "TIME", None, U, "conditional", None, []),
    ("P03.T.M2", "period", "WIDTH", None, U, "conditional", None, []),
    ("P03.T.M2", "cycle_units", "POS", None, "cols1", "conditional", None, []),
    ("P03.T.M2", "reason", "TEXT", None, N, "conditional", None, []),
    ("P03.T.RowUnits", "lattice", "ENUM", None, N, "required", ["a", "b"], []),
    ("P03.T.RowUnits", "units", "POS", None, "cols1", "required", None, []),
    ("P03.T.Identity", "identity", "ENUM", None, N, "required",
     ["width-product", "m1-product", "coprime-units", "cycle-units"], []),
    ("P03.T.Identity", "applicable", "BOOL", None, N, "required", None, []),
    ("P03.T.Identity", "holds", "BOOL", None, N, "conditional", None, []),
    ("P03.T.CycleCheck", "check_id", "ID", None, N, "required", None, []),
    ("P03.T.CycleCheck", "cycle_start", "TIME", None, U, "required", None, []),
    ("P03.T.CycleCheck", "on_a", "BOOL", None, N, "required", None, []),
    ("P03.T.CycleCheck", "on_b", "BOOL", None, N, "required", None, []),
    ("P03.T.CycleCheck", "status", "ENUM", None, N, "required", ["shared", "not-shared"], []),
    ("P03.T.Union", "union_id", "ID", None, N, "required", None, []),
    ("P03.T.Union", "start", "TIME", None, U, "required", None, []),
    ("P03.T.Union", "chain_id", "ID", None, N, "required", None, []),
    ("P03.T.Union", "uniform", "BOOL", None, N, "required", None, []),
    ("P01.T.Chain", "chain_id", "ID", None, N, "required", None, []),
    ("P01.T.Chain", "n", "POS", None, "unit(n)", "required", None, []),
    ("P01.T.Chain", "cuts", "LIST", "NAT", "unit(n)", "required", None, ["S.C.strictly-increasing"]),
]

FOREIGN_KEYS = [
    ("P03.AF.Union.chain", "P03.T.Union", ["chain_id"], "P01.T.Chain", ["chain_id"], "required"),
]

CONDITIONS = [
    ("P03.T.M2", "base", "status", ["exists"]),
    ("P03.T.M2", "period", "status", ["exists"]),
    ("P03.T.M2", "cycle_units", "status", ["exists"]),
    ("P03.T.M2", "reason", "status", ["no-common-cycle"]),
    ("P03.T.Identity", "holds", "applicable", ["true"]),
]

RELATIONS = [
    ("P02.T.Lattice", "P03.AR.Lattice.offset", "offset", "lt", "width"),
    ("P03.T.M1", "P03.AR.M1.offset", "offset", "lt", "width"),
]

COMMANDS = [
    ("merge", "MergeRequest", "MergeResult",
     ["P03.OP.M1", "P03.OP.PERIOD", "P03.OP.M2", "P03.OP.CYCLE", "P03.OP.UNION"]),
]

TABLE_FIELDS = [
    ("MergeRequest", "lattices", "P02.T.Lattice", "required", 2, 2),
    ("MergeResult", "m1", "P03.T.M1", "required", 1, 1),
    ("MergeResult", "period", "P03.T.Period", "required", 1, 1),
    ("MergeResult", "m2", "P03.T.M2", "required", 1, 1),
    ("MergeResult", "row_units", "P03.T.RowUnits", "required", 2, 2),
    ("MergeResult", "identities", "P03.T.Identity", "required", 4, 4),
    ("MergeResult", "union", "P03.T.Union", "optional", 0, 1),
    ("MergeResult", "chains", "P01.T.Chain", "optional", 0, 1),
    ("MergeResult", "cycle_check", "P03.T.CycleCheck", "optional", 0, 1),
]

SCALAR_FIELDS = [
    ("MergeRequest", "lattice_a", "ID", N, "required"),
    ("MergeRequest", "lattice_b", "ID", N, "required"),
    ("MergeRequest", "cycle_start", "TIME", U, "optional"),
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
        ref["bundle_fields"].append({"type": "ArchBundleField", "component": COMPONENT, "bundle": bundle,
                                     "field": field, "field_kind": "table", "architecture_id": aid,
                                     "presence": presence, "min_rows": min_rows, "max_rows": max_rows})
    for bundle, field, stype, unit, presence in SCALAR_FIELDS:
        ref["bundle_fields"].append({"type": "ArchBundleField", "component": COMPONENT, "bundle": bundle,
                                     "field": field, "field_kind": "scalar", "scalar_type": stype,
                                     "scalar_unit": unit, "presence": presence})
    return ref
