"""The PROJECT-05 architecture reference, as literal rows transcribed from README §G.5.5.

Written separately from rules_source.py and never derived from it. The readings R-1 through R-7 are
recorded in rules_source.py; this file states their outcome as rows.
"""

N = "—"
COMPONENT, RULESET = "P05", "project05.io"
SHAPES = ["affine", "convex", "concave", "mixed"]
REPRESENTATIONS = ["polygon", "staircase"]

TABLES = [
    ("P05.T.Curve", ["curve_id"]),
    ("P05.T.Knot", ["curve_id", "j"]),
    ("P05.T.Sample", ["curve_id", "representation", "k"]),
    ("P05.T.SecondDifference", ["curve_id", "representation", "k"]),
    ("P05.T.Shape", ["curve_id", "representation"]),
    ("P05.T.Refined", ["curve_id", "factor"]),
    ("P05.T.CensusRow", ["n", "class"]),
]

COLUMNS = [
    ("P05.T.Curve", "curve_id", "ID", None, N, "required", None, []),
    ("P05.T.Curve", "n1", "POS", None, "cols1", "required", None, []),
    ("P05.T.Curve", "composition", "LIST", "POS", "cols1", "required", None, ["S.C.nonempty-list"]),
    ("P05.T.Knot", "curve_id", "ID", None, N, "required", None, []),
    ("P05.T.Knot", "j", "NAT", None, "level", "required", None, []),
    ("P05.T.Knot", "column", "NAT", None, "term", "required", None, []),
    ("P05.T.Knot", "height", "HEIGHT", None, N, "required", None, []),
    ("P05.T.Sample", "curve_id", "ID", None, N, "required", None, []),
    ("P05.T.Sample", "representation", "ENUM", None, N, "required", REPRESENTATIONS, []),
    ("P05.T.Sample", "k", "NAT", None, "term", "required", None, []),
    ("P05.T.Sample", "height", "HEIGHT", None, N, "required", None, []),
    ("P05.T.SecondDifference", "curve_id", "ID", None, N, "required", None, []),
    ("P05.T.SecondDifference", "representation", "ENUM", None, N, "required", REPRESENTATIONS, []),
    ("P05.T.SecondDifference", "k", "POS", None, "term", "required", None, []),
    ("P05.T.SecondDifference", "value", "RAT", None, N, "required", None, []),
    ("P05.T.Shape", "curve_id", "ID", None, N, "required", None, []),
    ("P05.T.Shape", "representation", "ENUM", None, N, "required", REPRESENTATIONS, []),
    ("P05.T.Shape", "class", "ENUM", None, N, "required", SHAPES, []),
    ("P05.T.Refined", "curve_id", "ID", None, N, "required", None, []),
    ("P05.T.Refined", "factor", "POS", None, N, "required", None, []),
    ("P05.T.Refined", "refined_curve_id", "ID", None, N, "required", None, []),
    ("P05.T.Refined", "polygon_class_same", "BOOL", None, N, "required", None, []),
    ("P05.T.Refined", "staircase_class_same", "BOOL", None, N, "required", None, []),
    ("P05.T.CensusRow", "n", "POS", None, "cols1", "required", None, []),
    ("P05.T.CensusRow", "class", "ENUM", None, N, "required", SHAPES, []),
    ("P05.T.CensusRow", "count", "NAT", None, N, "required", None, []),
]

FOREIGN_KEYS = [
    ("P05.AF.Knot.curve", "P05.T.Knot", ["curve_id"], "P05.T.Curve", ["curve_id"], "required"),
    ("P05.AF.Sample.curve", "P05.T.Sample", ["curve_id"], "P05.T.Curve", ["curve_id"], "required"),
    ("P05.AF.SecondDifference.curve", "P05.T.SecondDifference", ["curve_id"], "P05.T.Curve", ["curve_id"], "required"),
    ("P05.AF.Shape.curve", "P05.T.Shape", ["curve_id"], "P05.T.Curve", ["curve_id"], "required"),
    ("P05.AF.Refined.curve", "P05.T.Refined", ["curve_id"], "P05.T.Curve", ["curve_id"], "required"),
    ("P05.AF.Refined.refined", "P05.T.Refined", ["refined_curve_id"], "P05.T.Curve", ["curve_id"], "required"),
]

COMMANDS = [
    ("trajectory", "TrajectoryRequest", "TrajectoryResult",
     ["P05.OP.POLYGON", "P05.OP.STAIRCASE", "P05.OP.CLASSIFY"]),
    ("refine", "RefineRequest", "RefineResult", ["P05.OP.REFINE"]),
    ("census", "CensusRequest", "CensusResult", ["P05.OP.CENSUS"]),
]

TABLE_FIELDS = [
    ("TrajectoryRequest", "curves", "P05.T.Curve", "required", 1, None),
    ("TrajectoryResult", "curves", "P05.T.Curve", "required", 1, None),
    ("TrajectoryResult", "knots", "P05.T.Knot", "required", 2, None),
    ("TrajectoryResult", "samples", "P05.T.Sample", "required", 2, None),
    ("TrajectoryResult", "second_differences", "P05.T.SecondDifference", "required", 0, None),
    ("TrajectoryResult", "shapes", "P05.T.Shape", "required", 2, None),
    ("RefineRequest", "curve", "P05.T.Curve", "required", 1, 1),
    ("RefineResult", "curves", "P05.T.Curve", "required", 2, 2),
    ("RefineResult", "knots", "P05.T.Knot", "required", 2, None),
    ("RefineResult", "samples", "P05.T.Sample", "required", 2, None),
    ("RefineResult", "shapes", "P05.T.Shape", "required", 2, None),
    ("RefineResult", "refined", "P05.T.Refined", "required", 1, 1),
    ("CensusResult", "census", "P05.T.CensusRow", "required", 4, 4),
]

SCALARS = [
    ("RefineRequest", "factor", "POS", N),
    ("CensusRequest", "n", "POS", "cols1"),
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
    for bundle, field, ctype, unit in SCALARS:
        ref["bundle_fields"].append({
            "type": "ArchBundleField", "component": COMPONENT, "bundle": bundle, "field": field,
            "field_kind": "scalar", "scalar_type": ctype, "scalar_unit": unit, "presence": "required"})
    return ref
