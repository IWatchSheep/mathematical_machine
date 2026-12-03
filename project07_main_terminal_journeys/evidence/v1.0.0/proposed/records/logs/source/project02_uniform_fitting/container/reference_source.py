"""The approved PROJECT-02 architecture reference, as LITERAL rows transcribed from README §G.5.2.

Written separately from rules_source.py and never derived from it, so a passing S.OP.CHECK compares two
independent transcriptions. The readings R-1 ... R-10 are those documented in rules_source.py and the
completion record; this file states their outcome as rows, column by column, from the §G.5.2 text.
"""

U, N = "u", "—"
COMPONENT, RULESET = "P02", "project02.io"

# (architecture_id, key_columns)
TABLES = [
    ("P02.T.Row", ["row_id"]),
    ("P02.T.Sound", ["row_id", "group_index", "sound_index"]),
    ("P02.T.BoundarySet", ["set_id"]),
    ("P02.T.Group", ["row_id", "group_index"]),
    ("P02.T.Boundary", ["set_id", "boundary_index"]),
    ("P02.T.Fit", ["set_id"]),
    ("P02.T.Lattice", ["lattice_id"]),
    ("P02.T.Membership", ["set_id", "boundary_index"]),
    ("P02.T.Gap", ["set_id", "gap_index"]),
    ("P02.T.GroupSkeleton", ["row_id"]),
    ("P02.T.SkeletonBlock", ["row_id", "block_index"]),
    ("P01.T.Chain", ["chain_id"]),
]

# (architecture_id, column, column_type, list_item_type, unit, presence, enum_values, constraints)
COLUMNS = [
    ("P02.T.Row", "row_id", "ID", None, N, "required", None, []),
    ("P02.T.Row", "phase", "ENUM", None, N, "required", ["A", "B"], []),
    ("P02.T.Sound", "row_id", "ID", None, N, "required", None, []),
    ("P02.T.Sound", "group_index", "NAT", None, N, "required", None, []),
    ("P02.T.Sound", "sound_index", "NAT", None, N, "required", None, []),
    ("P02.T.Sound", "start", "TIME", None, U, "required", None, []),
    ("P02.T.Sound", "end", "TIME", None, U, "required", None, []),
    ("P02.T.Sound", "attribute", "TEXT", None, N, "optional", None, []),
    ("P02.T.BoundarySet", "set_id", "ID", None, N, "required", None, []),
    ("P02.T.BoundarySet", "mode", "ENUM", None, N, "required", ["G", "S", "given"], []),
    ("P02.T.BoundarySet", "points", "LIST", "TIME", U, "required", None, ["S.C.strictly-increasing"]),
    ("P02.T.Group", "row_id", "ID", None, N, "required", None, []),
    ("P02.T.Group", "group_index", "NAT", None, N, "required", None, []),
    ("P02.T.Group", "span_start", "TIME", None, U, "required", None, []),
    ("P02.T.Group", "span_end", "TIME", None, U, "required", None, []),
    ("P02.T.Boundary", "set_id", "ID", None, N, "required", None, []),
    ("P02.T.Boundary", "boundary_index", "NAT", None, N, "required", None, []),
    ("P02.T.Boundary", "t", "TIME", None, U, "required", None, []),
    ("P02.T.Fit", "set_id", "ID", None, N, "required", None, []),
    ("P02.T.Fit", "row_id", "ID", None, N, "optional", None, []),
    ("P02.T.Fit", "mode", "ENUM", None, N, "required", ["G", "S", "given"], []),
    ("P02.T.Fit", "status", "ENUM", None, N, "required", ["fitted", "unconstrained"], []),
    ("P02.T.Fit", "lattice_id", "ID", None, N, "conditional", None, []),
    ("P02.T.Fit", "reason", "TEXT", None, N, "conditional", None, []),
    ("P02.T.Lattice", "lattice_id", "ID", None, N, "required", None, []),
    ("P02.T.Lattice", "width", "WIDTH", None, U, "required", None, []),
    ("P02.T.Lattice", "offset", "RAT", None, U, "required", None, ["S.C.nonneg"]),
    ("P02.T.Membership", "set_id", "ID", None, N, "required", None, []),
    ("P02.T.Membership", "boundary_index", "NAT", None, N, "required", None, []),
    ("P02.T.Membership", "native_index", "INT", None, "nat(L)", "required", None, []),
    ("P02.T.Gap", "set_id", "ID", None, N, "required", None, []),
    ("P02.T.Gap", "gap_index", "NAT", None, N, "required", None, []),
    ("P02.T.Gap", "gap", "RAT", None, U, "required", None, ["S.C.nonneg", "S.C.nonzero"]),
    ("P02.T.Gap", "multiple", "POS", None, "cols(L)", "required", None, []),
    ("P02.T.GroupSkeleton", "row_id", "ID", None, N, "required", None, []),
    ("P02.T.GroupSkeleton", "chain_id", "ID", None, N, "required", None, []),
    ("P02.T.SkeletonBlock", "row_id", "ID", None, N, "required", None, []),
    ("P02.T.SkeletonBlock", "block_index", "NAT", None, N, "required", None, []),
    ("P02.T.SkeletonBlock", "kind", "ENUM", None, N, "required", ["group", "gap"], []),
    ("P02.T.SkeletonBlock", "group_index", "NAT", None, N, "conditional", None, []),
    ("P02.T.SkeletonBlock", "length", "POS", None, "cols(L)", "required", None, []),
    ("P01.T.Chain", "chain_id", "ID", None, N, "required", None, []),
    ("P01.T.Chain", "n", "POS", None, "unit(n)", "required", None, []),
    ("P01.T.Chain", "cuts", "LIST", "NAT", "unit(n)", "required", None, ["S.C.strictly-increasing"]),
]

# (fk_id, architecture_id, columns, target_architecture_id, target_columns, presence); all same-bundle
FOREIGN_KEYS = [
    ("P02.AF.Sound.row", "P02.T.Sound", ["row_id"], "P02.T.Row", ["row_id"], "required"),
    ("P02.AF.Group.row", "P02.T.Group", ["row_id"], "P02.T.Row", ["row_id"], "required"),
    ("P02.AF.Boundary.fit", "P02.T.Boundary", ["set_id"], "P02.T.Fit", ["set_id"], "required"),
    ("P02.AF.Fit.row", "P02.T.Fit", ["row_id"], "P02.T.Row", ["row_id"], "optional"),
    ("P02.AF.Fit.lattice", "P02.T.Fit", ["lattice_id"], "P02.T.Lattice", ["lattice_id"], "optional"),
    ("P02.AF.Membership.boundary", "P02.T.Membership", ["set_id", "boundary_index"], "P02.T.Boundary",
     ["set_id", "boundary_index"], "required"),
    ("P02.AF.Gap.fit", "P02.T.Gap", ["set_id"], "P02.T.Fit", ["set_id"], "required"),
    ("P02.AF.GroupSkeleton.chain", "P02.T.GroupSkeleton", ["chain_id"], "P01.T.Chain", ["chain_id"], "required"),
    ("P02.AF.SkeletonBlock.skeleton", "P02.T.SkeletonBlock", ["row_id"], "P02.T.GroupSkeleton", ["row_id"],
     "required"),
]

# (architecture_id, column, when_column, when_values)
CONDITIONS = [
    ("P02.T.Fit", "lattice_id", "status", ["fitted"]),
    ("P02.T.Fit", "reason", "status", ["unconstrained"]),
    ("P02.T.SkeletonBlock", "group_index", "kind", ["group"]),
]

# (architecture_id, relation_id, left, op, right)
RELATIONS = [
    ("P02.T.Sound", "P02.AR.Sound.end", "start", "lt", "end"),
    ("P02.T.Group", "P02.AR.Group.span", "span_start", "lt", "span_end"),
    ("P02.T.Lattice", "P02.AR.Lattice.offset", "offset", "lt", "width"),
]

# (command, request_bundle, result_bundle, operations)
COMMANDS = [
    ("fit-rows", "FitRowsRequest", "FitRowsResult", ["P02.OP.BOUNDARIES", "P02.OP.FIT"]),
    ("fit-set", "FitSetRequest", "FitSetResult", ["P02.OP.FIT"]),
    ("skeleton", "SkeletonRequest", "SkeletonResult", ["P02.OP.BOUNDARIES", "P02.OP.FIT", "P02.OP.SKELETON"]),
]

# table fields: (bundle, field, architecture_id, min_rows); all required
TABLE_FIELDS = [
    ("FitRowsRequest", "rows", "P02.T.Row", 1),
    ("FitRowsRequest", "sounds", "P02.T.Sound", 1),
    ("FitRowsResult", "rows", "P02.T.Row", 1),
    ("FitRowsResult", "sounds", "P02.T.Sound", 1),
    ("FitRowsResult", "groups", "P02.T.Group", 1),
    ("FitRowsResult", "boundaries", "P02.T.Boundary", 1),
    ("FitRowsResult", "fits", "P02.T.Fit", 1),
    ("FitRowsResult", "lattices", "P02.T.Lattice", 1),
    ("FitRowsResult", "memberships", "P02.T.Membership", 1),
    ("FitRowsResult", "gaps", "P02.T.Gap", 1),
    ("FitSetRequest", "sets", "P02.T.BoundarySet", 1),
    ("FitSetResult", "fits", "P02.T.Fit", 1),
    ("FitSetResult", "boundaries", "P02.T.Boundary", 0),
    ("FitSetResult", "lattices", "P02.T.Lattice", 0),
    ("FitSetResult", "memberships", "P02.T.Membership", 0),
    ("FitSetResult", "gaps", "P02.T.Gap", 0),
    ("SkeletonRequest", "rows", "P02.T.Row", 1),
    ("SkeletonRequest", "sounds", "P02.T.Sound", 1),
    ("SkeletonResult", "skeletons", "P02.T.GroupSkeleton", 1),
    ("SkeletonResult", "chains", "P01.T.Chain", 1),
    ("SkeletonResult", "blocks", "P02.T.SkeletonBlock", 1),
]

# scalar fields: (bundle, field, scalar_type, list_item_type, enum_values, unit, presence)
SCALAR_FIELDS = [
    ("FitRowsRequest", "modes", "LIST", "ENUM", ["G", "S"], N, "required"),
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
    for bundle, field, aid, min_rows in TABLE_FIELDS:
        ref["bundle_fields"].append({"type": "ArchBundleField", "component": COMPONENT, "bundle": bundle,
                                     "field": field, "field_kind": "table", "architecture_id": aid,
                                     "presence": "required", "min_rows": min_rows})
    for bundle, field, stype, item, enum, unit, presence in SCALAR_FIELDS:
        ref["bundle_fields"].append({"type": "ArchBundleField", "component": COMPONENT, "bundle": bundle,
                                     "field": field, "field_kind": "scalar", "scalar_type": stype,
                                     "scalar_list_item_type": item, "scalar_enum_values": list(enum),
                                     "scalar_unit": unit, "presence": presence})
    return ref
