"""The PROJECT-08 architecture reference, as literal rows transcribed from README §G.5.8.

Written separately from rules_source.py and never derived from it. The readings R-1 through R-6 are
recorded in rules_source.py; this file states their outcome as rows.
"""

U, N = "u", "—"
COMPONENT, RULESET = "P08", "project08.io"
JOURNEY = ["main-journey", "not-first-arrival", "not-arrived"]
EPISODE = ["produced", "journey-not-main", "not-arrived", "terminal-not-valid", "no-terminal-supplied"]
ARRIVED = ["main-journey", "not-first-arrival"]
EVALUATION = ["evaluated", "not-evaluated"]
OUTCOME = ["incomplete", "success", "disappointment"]
VALENCE = ["success", "disappointment"]
SHAPES = ["affine", "convex", "concave", "mixed"]
REPRESENTATIONS = ["polygon", "staircase"]

TABLES = [
    ("P07.T.Journey", ["journey_id"]),
    ("P07.T.Episode", ["episode_id"]),
    ("P05.T.Curve", ["curve_id"]),
    ("P05.T.Shape", ["curve_id", "representation"]),
    ("P08.T.Valuation", ["episode_ref"]),
    ("P08.T.Outcome", ["evaluation"]),
    ("P08.T.CatalogueItem", ["item_id", "attribute"]),
    ("P08.T.Complement", ["attribute", "complement"]),
    ("P08.T.ImplicationRequest", ["implication_id"]),
    ("P08.T.Shared", ["attribute"]),
    ("P08.T.Implication", ["implication_id"]),
]

COLUMNS = [
    ("P07.T.Journey", "journey_id", "ID", None, N, "required", None, []),
    ("P07.T.Journey", "status", "ENUM", None, N, "required", JOURNEY, []),
    ("P07.T.Journey", "first_arrival_index", "NAT", None, N, "conditional", None, []),
    ("P07.T.Journey", "last_index", "NAT", None, N, "required", None, []),
    ("P07.T.Journey", "episode_status", "ENUM", None, N, "required", EPISODE, []),
    ("P07.T.Episode", "episode_id", "ID", None, N, "required", None, []),
    ("P07.T.Episode", "journey_id", "ID", None, N, "required", None, []),
    ("P07.T.Episode", "n2", "POS", None, "cols1", "required", None, []),
    ("P07.T.Episode", "n3", "POS", None, "cols1", "required", None, []),
    ("P07.T.Episode", "n1", "POS", None, "cols1", "required", None, []),
    ("P07.T.Episode", "skeleton_chain_id", "ID", None, N, "required", None, []),
    ("P05.T.Curve", "curve_id", "ID", None, N, "required", None, []),
    ("P05.T.Curve", "n1", "POS", None, "cols1", "required", None, []),
    ("P05.T.Curve", "composition", "LIST", "POS", "cols1", "required", None, ["S.C.nonempty-list"]),
    ("P05.T.Shape", "curve_id", "ID", None, N, "required", None, []),
    ("P05.T.Shape", "representation", "ENUM", None, N, "required", REPRESENTATIONS, []),
    ("P05.T.Shape", "class", "ENUM", None, N, "required", SHAPES, []),
    ("P08.T.Valuation", "episode_ref", "ID", None, N, "required", None, []),
    ("P08.T.Valuation", "valence", "ENUM", None, N, "optional", VALENCE, []),
    ("P08.T.Valuation", "reference_c", "POS", None, "cols1", "optional", None, []),
    ("P08.T.Outcome", "evaluation", "ENUM", None, N, "required", EVALUATION, []),
    ("P08.T.Outcome", "outcome", "ENUM", None, N, "conditional", OUTCOME, []),
    ("P08.T.Outcome", "shape", "ENUM", None, N, "optional", SHAPES, []),
    ("P08.T.Outcome", "training_match", "BOOL", None, N, "optional", None, []),
    ("P08.T.Outcome", "reason", "TEXT", None, N, "conditional", None, []),
    ("P08.T.CatalogueItem", "item_id", "ID", None, N, "required", None, []),
    ("P08.T.CatalogueItem", "attribute", "ID", None, N, "required", None, []),
    ("P08.T.Complement", "attribute", "ID", None, N, "required", None, []),
    ("P08.T.Complement", "complement", "ID", None, N, "required", None, []),
    ("P08.T.ImplicationRequest", "implication_id", "ID", None, N, "required", None, []),
    ("P08.T.ImplicationRequest", "premise", "LIST", "ID", N, "required", None, []),
    ("P08.T.ImplicationRequest", "conclusion", "LIST", "ID", N, "required", None, []),
    ("P08.T.Shared", "attribute", "ID", None, N, "required", None, []),
    ("P08.T.Implication", "implication_id", "ID", None, N, "required", None, []),
    ("P08.T.Implication", "valid", "BOOL", None, N, "required", None, []),
    ("P08.T.Implication", "vacuous", "BOOL", None, N, "required", None, []),
    ("P08.T.Implication", "counterexample", "ID", None, N, "conditional", None, []),
]

FOREIGN_KEYS = [
    ("P08.F.Episode.journey", "P07.T.Episode", ["journey_id"], "P07.T.Journey", ["journey_id"], "required"),
    ("P08.F.Shape.curve", "P05.T.Shape", ["curve_id"], "P05.T.Curve", ["curve_id"], "required"),
]

CONDITIONS = [
    ("P07.T.Journey", "first_arrival_index", "status", ARRIVED),
    ("P08.T.Outcome", "outcome", "evaluation", ["evaluated"]),
    ("P08.T.Outcome", "reason", "evaluation", ["not-evaluated"]),
    ("P08.T.Implication", "counterexample", "valid", ["false"]),
]

FIELD_CONDITIONS = [
    ("OutcomeRequest", "episode", "journey", "episode_status", ["produced"]),
    ("OutcomeRequest", "curve", "journey", "episode_status", ["produced"]),
    ("OutcomeRequest", "shape", "journey", "episode_status", ["produced"]),
]

COMMANDS = [
    ("outcome", "OutcomeRequest", "OutcomeResult", ["P08.OP.OUTCOME"]),
    ("catalogue", "CatalogueRequest", "CatalogueResult", ["P08.OP.CATALOGUE"]),
]

TABLE_FIELDS = [
    ("OutcomeRequest", "journey", "P07.T.Journey", "required", 1, 1),
    ("OutcomeRequest", "episode", "P07.T.Episode", "conditional", 1, 1),
    ("OutcomeRequest", "curve", "P05.T.Curve", "conditional", 1, 1),
    ("OutcomeRequest", "shape", "P05.T.Shape", "conditional", 1, 1),
    ("OutcomeRequest", "valuation", "P08.T.Valuation", "required", 1, 1),
    ("OutcomeResult", "outcome", "P08.T.Outcome", "required", 1, 1),
    ("CatalogueRequest", "items", "P08.T.CatalogueItem", "required", 1, None),
    ("CatalogueRequest", "complements", "P08.T.Complement", "required", 0, None),
    ("CatalogueRequest", "implications", "P08.T.ImplicationRequest", "required", 0, None),
    ("CatalogueResult", "shared", "P08.T.Shared", "required", 0, None),
    ("CatalogueResult", "implications", "P08.T.Implication", "required", 0, None),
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
    for bundle, field, when_field, when_column, values in FIELD_CONDITIONS:
        ref["field_conditions"].append({
            "type": "ArchFieldCondition", "component": COMPONENT, "bundle": bundle, "field": field,
            "when_field": when_field, "when_column": when_column, "when_values": list(values),
        })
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
