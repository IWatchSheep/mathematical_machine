"""The PROJECT-09 architecture reference, as literal rows transcribed from README §G.5.9.

Written separately from rules_source.py and never derived from it. The readings R-1 through R-7 are
recorded in rules_source.py; this file states their outcome as rows.
"""

U, N = "u", "—"
COMPONENT, RULESET = "P09", "project09.io"
READINGS = ["row1-columns", "arithmetic", "story-steps", "boundary-union"]
UNITS = ["cols1", "unit(n)", "step"]
PHASES = ["A", "B"]
CARRIED = [
    "w1", "durations", "sound-attributes", "heights", "offsets", "fit-mode",
    "states", "graph", "goal", "valence",
]
PROPERTIES = ["n", "block-order", "block-lengths", "equality", "cuts", *CARRIED]
NAMES = [
    "cuts-compositions", "equal-divisors", "affine-divisors", "coprime-subsets", "factor-square",
]
SHAPES = ["affine", "convex", "concave", "mixed"]
ROLES = ["terminal-count", "cycle-count", "row-units", "other"]
CLASSES = ["unit", "prime", "composite"]
JOURNEY = ["main-journey", "not-first-arrival", "not-arrived"]
EPISODE = ["produced", "journey-not-main", "not-arrived", "terminal-not-valid", "no-terminal-supplied"]
ARRIVED = ["main-journey", "not-first-arrival"]
EVALUATION = ["evaluated", "not-evaluated"]
OUTCOME = ["incomplete", "success", "disappointment"]
LOSS = ["preserved", "forgotten"]

TABLES = [
    ("P09.T.FixtureReading", ["fixture_id"]),
    ("P07.T.Episode", ["episode_id"]),
    ("P01.T.Chain", ["chain_id"]),
    ("P07.T.Phase", ["fixture_id", "step"]),
    ("P03.T.Union", ["union_id"]),
    ("P09.T.FullProperty", ["fixture_id", "property"]),
    ("P09.T.Projection", ["fixture_id", "reading"]),
    ("P09.T.Witness", ["witness_id"]),
    ("P01.T.CountResult", ["n"]),
    ("P05.T.CensusRow", ["n", "class"]),
    ("P06.T.Integer", ["integer_id"]),
    ("P06.T.Class", ["integer_id"]),
    ("P06.T.CoprimePair", ["integer_id", "a"]),
    ("P06.T.FactorPair", ["integer_id", "a"]),
    ("P06.T.SquareFactor", ["integer_id", "d", "u"]),
    ("P09.T.Correspondence", ["name", "n"]),
    ("P02.T.Sound", ["fixture_id", "row_id", "group_index", "sound_index"]),
    ("P04.T.Row1", ["fixture_id", "row1_id"]),
    ("P07.T.Journey", ["fixture_id", "journey_id"]),
    ("P07.T.State", ["fixture_id", "state"]),
    ("P07.T.Edge", ["fixture_id", "from_state", "to_state"]),
    ("P07.T.Goal", ["fixture_id", "state"]),
    ("P08.T.Outcome", ["fixture_id", "evaluation"]),
    ("P09.T.Loss", ["fixture_pair", "property"]),
]

COLUMNS = [
    ("P09.T.FixtureReading", "fixture_id", "ID", None, N, "required", None, []),
    ("P09.T.FixtureReading", "episode_id", "ID", None, N, "required", None, []),
    ("P09.T.FixtureReading", "skeleton_chain_id", "ID", None, N, "required", None, []),
    ("P09.T.FixtureReading", "union_id", "ID", None, N, "optional", None, []),
    ("P07.T.Episode", "episode_id", "ID", None, N, "required", None, []),
    ("P07.T.Episode", "journey_id", "ID", None, N, "required", None, []),
    ("P07.T.Episode", "n2", "POS", None, "cols1", "required", None, []),
    ("P07.T.Episode", "n3", "POS", None, "cols1", "required", None, []),
    ("P07.T.Episode", "n1", "POS", None, "cols1", "required", None, []),
    ("P07.T.Episode", "skeleton_chain_id", "ID", None, N, "required", None, []),
    ("P01.T.Chain", "chain_id", "ID", None, N, "required", None, []),
    ("P01.T.Chain", "n", "POS", None, "unit(n)", "required", None, []),
    ("P01.T.Chain", "cuts", "LIST", "NAT", "unit(n)", "required", None, ["S.C.strictly-increasing"]),
    ("P07.T.Phase", "fixture_id", "ID", None, N, "required", None, []),
    ("P07.T.Phase", "step", "POS", None, N, "required", None, []),
    ("P07.T.Phase", "phase", "ENUM", None, N, "required", PHASES, []),
    ("P03.T.Union", "union_id", "ID", None, N, "required", None, []),
    ("P03.T.Union", "start", "TIME", None, U, "required", None, []),
    ("P03.T.Union", "chain_id", "ID", None, N, "required", None, []),
    ("P03.T.Union", "uniform", "BOOL", None, N, "required", None, []),
    ("P09.T.FullProperty", "fixture_id", "ID", None, N, "required", None, []),
    ("P09.T.FullProperty", "property", "ENUM", None, N, "required", CARRIED, []),
    ("P09.T.FullProperty", "text", "TEXT", None, N, "required", None, []),
    ("P09.T.Projection", "fixture_id", "ID", None, N, "required", None, []),
    ("P09.T.Projection", "reading", "ENUM", None, N, "required", READINGS, []),
    ("P09.T.Projection", "chain_id", "ID", None, N, "required", None, []),
    ("P09.T.Projection", "unit", "ENUM", None, N, "required", UNITS, []),
    ("P09.T.Witness", "witness_id", "ID", None, N, "required", None, []),
    ("P09.T.Witness", "fixture_a", "ID", None, N, "required", None, []),
    ("P09.T.Witness", "fixture_b", "ID", None, N, "required", None, []),
    ("P09.T.Witness", "same_skeleton", "BOOL", None, N, "required", None, []),
    ("P09.T.Witness", "differs_in", "LIST", "ID", N, "required", None, []),
    ("P01.T.CountResult", "n", "POS", None, N, "required", None, []),
    ("P01.T.CountResult", "partitions", "NAT", None, N, "required", None, []),
    ("P01.T.CountResult", "equal_partitions", "NAT", None, N, "required", None, []),
    ("P05.T.CensusRow", "n", "POS", None, "cols1", "required", None, []),
    ("P05.T.CensusRow", "class", "ENUM", None, N, "required", SHAPES, []),
    ("P05.T.CensusRow", "count", "NAT", None, N, "required", None, []),
    ("P06.T.Integer", "integer_id", "ID", None, N, "required", None, []),
    ("P06.T.Integer", "value", "POS", None, N, "required", None, []),
    ("P06.T.Integer", "role", "ENUM", None, N, "required", ROLES, []),
    ("P06.T.Class", "integer_id", "ID", None, N, "required", None, []),
    ("P06.T.Class", "class", "ENUM", None, N, "required", CLASSES, []),
    ("P06.T.Class", "tau", "POS", None, N, "required", None, []),
    ("P06.T.Class", "omega", "NAT", None, N, "required", None, []),
    ("P06.T.Class", "b", "POS", None, N, "required", None, []),
    ("P06.T.Class", "squarefree", "BOOL", None, N, "required", None, []),
    ("P06.T.CoprimePair", "integer_id", "ID", None, N, "required", None, []),
    ("P06.T.CoprimePair", "a", "POS", None, N, "required", None, []),
    ("P06.T.CoprimePair", "b", "POS", None, N, "required", None, []),
    ("P06.T.FactorPair", "integer_id", "ID", None, N, "required", None, []),
    ("P06.T.FactorPair", "a", "POS", None, N, "required", None, []),
    ("P06.T.FactorPair", "b", "POS", None, N, "required", None, []),
    ("P06.T.SquareFactor", "integer_id", "ID", None, N, "required", None, []),
    ("P06.T.SquareFactor", "d", "POS", None, N, "required", None, []),
    ("P06.T.SquareFactor", "u", "POS", None, N, "required", None, []),
    ("P06.T.SquareFactor", "v", "POS", None, N, "required", None, []),
    ("P09.T.Correspondence", "name", "ENUM", None, N, "required", NAMES, []),
    ("P09.T.Correspondence", "n", "POS", None, N, "required", None, []),
    ("P09.T.Correspondence", "left_count", "NAT", None, N, "required", None, []),
    ("P09.T.Correspondence", "right_count", "NAT", None, N, "required", None, []),
    ("P09.T.Correspondence", "method", "TEXT", None, N, "required", None, []),
    ("P09.T.Correspondence", "holds", "BOOL", None, N, "required", None, []),
    ("P02.T.Sound", "fixture_id", "ID", None, N, "required", None, []),
    ("P02.T.Sound", "row_id", "ID", None, N, "required", None, []),
    ("P02.T.Sound", "group_index", "NAT", None, N, "required", None, []),
    ("P02.T.Sound", "sound_index", "NAT", None, N, "required", None, []),
    ("P02.T.Sound", "start", "TIME", None, U, "required", None, []),
    ("P02.T.Sound", "end", "TIME", None, U, "required", None, []),
    ("P02.T.Sound", "attribute", "TEXT", None, N, "optional", None, []),
    ("P04.T.Row1", "fixture_id", "ID", None, N, "required", None, []),
    ("P04.T.Row1", "row1_id", "ID", None, N, "required", None, []),
    ("P04.T.Row1", "fit_mode", "ENUM", None, N, "required", ["G", "S"], []),
    ("P04.T.Row1", "start_abs", "INT", None, "abs1", "required", None, []),
    ("P04.T.Row1", "column_count", "POS", None, "cols1", "required", None, []),
    ("P07.T.Journey", "fixture_id", "ID", None, N, "required", None, []),
    ("P07.T.Journey", "journey_id", "ID", None, N, "required", None, []),
    ("P07.T.Journey", "status", "ENUM", None, N, "required", JOURNEY, []),
    ("P07.T.Journey", "first_arrival_index", "NAT", None, N, "conditional", None, []),
    ("P07.T.Journey", "last_index", "NAT", None, N, "required", None, []),
    ("P07.T.Journey", "episode_status", "ENUM", None, N, "required", EPISODE, []),
    ("P07.T.State", "fixture_id", "ID", None, N, "required", None, []),
    ("P07.T.State", "state", "ID", None, N, "required", None, []),
    ("P07.T.Edge", "fixture_id", "ID", None, N, "required", None, []),
    ("P07.T.Edge", "from_state", "ID", None, N, "required", None, []),
    ("P07.T.Edge", "to_state", "ID", None, N, "required", None, []),
    ("P07.T.Goal", "fixture_id", "ID", None, N, "required", None, []),
    ("P07.T.Goal", "state", "ID", None, N, "required", None, []),
    ("P08.T.Outcome", "fixture_id", "ID", None, N, "required", None, []),
    ("P08.T.Outcome", "evaluation", "ENUM", None, N, "required", EVALUATION, []),
    ("P08.T.Outcome", "outcome", "ENUM", None, N, "conditional", OUTCOME, []),
    ("P08.T.Outcome", "shape", "ENUM", None, N, "optional", SHAPES, []),
    ("P08.T.Outcome", "training_match", "BOOL", None, N, "optional", None, []),
    ("P08.T.Outcome", "reason", "TEXT", None, N, "conditional", None, []),
    ("P09.T.Loss", "fixture_pair", "ID", None, N, "required", None, []),
    ("P09.T.Loss", "property", "ENUM", None, N, "required", PROPERTIES, []),
    ("P09.T.Loss", "status", "ENUM", None, N, "required", LOSS, []),
]

FOREIGN_KEYS = [
    ("P09.F.Fixture.episode", "P09.T.FixtureReading", ["episode_id"], "P07.T.Episode", ["episode_id"], "required"),
    ("P09.F.Fixture.skeleton", "P09.T.FixtureReading", ["skeleton_chain_id"], "P01.T.Chain", ["chain_id"], "required"),
    ("P09.F.Fixture.union", "P09.T.FixtureReading", ["union_id"], "P03.T.Union", ["union_id"], "optional"),
    ("P09.F.Union.chain", "P03.T.Union", ["chain_id"], "P01.T.Chain", ["chain_id"], "required"),
    ("P09.F.Phase.fixture", "P07.T.Phase", ["fixture_id"], "P09.T.FixtureReading", ["fixture_id"], "required"),
    ("P09.F.Full.fixture", "P09.T.FullProperty", ["fixture_id"], "P09.T.FixtureReading", ["fixture_id"], "required"),
    ("P09.F.Projection.chain", "P09.T.Projection", ["chain_id"], "P01.T.Chain", ["chain_id"], "required"),
    ("P09.F.Class.integer", "P06.T.Class", ["integer_id"], "P06.T.Integer", ["integer_id"], "required"),
    ("P09.F.Coprime.integer", "P06.T.CoprimePair", ["integer_id"], "P06.T.Integer", ["integer_id"], "required"),
    ("P09.F.Factor.integer", "P06.T.FactorPair", ["integer_id"], "P06.T.Integer", ["integer_id"], "required"),
    ("P09.F.Square.integer", "P06.T.SquareFactor", ["integer_id"], "P06.T.Integer", ["integer_id"], "required"),
    ("P09.F.Sound.fixture", "P02.T.Sound", ["fixture_id"], "P09.T.FixtureReading", ["fixture_id"], "required"),
    ("P09.F.Row1.fixture", "P04.T.Row1", ["fixture_id"], "P09.T.FixtureReading", ["fixture_id"], "required"),
    ("P09.F.Journey.fixture", "P07.T.Journey", ["fixture_id"], "P09.T.FixtureReading", ["fixture_id"], "required"),
    ("P09.F.State.fixture", "P07.T.State", ["fixture_id"], "P09.T.FixtureReading", ["fixture_id"], "required"),
    ("P09.F.Edge.fixture", "P07.T.Edge", ["fixture_id"], "P09.T.FixtureReading", ["fixture_id"], "required"),
    ("P09.F.Edge.from", "P07.T.Edge", ["fixture_id", "from_state"], "P07.T.State", ["fixture_id", "state"], "required"),
    ("P09.F.Edge.to", "P07.T.Edge", ["fixture_id", "to_state"], "P07.T.State", ["fixture_id", "state"], "required"),
    ("P09.F.Goal.fixture", "P07.T.Goal", ["fixture_id"], "P09.T.FixtureReading", ["fixture_id"], "required"),
    ("P09.F.Goal.state", "P07.T.Goal", ["fixture_id", "state"], "P07.T.State", ["fixture_id", "state"], "required"),
    ("P09.F.Outcome.fixture", "P08.T.Outcome", ["fixture_id"], "P09.T.FixtureReading", ["fixture_id"], "required"),
]

CONDITIONS = [
    ("P07.T.Journey", "first_arrival_index", "status", ARRIVED),
    ("P08.T.Outcome", "outcome", "evaluation", ["evaluated"]),
    ("P08.T.Outcome", "reason", "evaluation", ["not-evaluated"]),
]

COMMANDS = [
    ("project", "ProjectRequest", "ProjectResult", ["P09.OP.PROJECT"]),
    ("correspond", "CorrespondRequest", "CorrespondResult", ["P09.OP.CORRESPOND"]),
    ("losses", "LossesRequest", "LossesResult", ["P09.OP.LOSSES"]),
]

TABLE_FIELDS = [
    ("ProjectRequest", "fixtures", "P09.T.FixtureReading", "required", 1, None),
    ("ProjectRequest", "episodes", "P07.T.Episode", "required", 1, None),
    ("ProjectRequest", "chains", "P01.T.Chain", "required", 1, None),
    ("ProjectRequest", "phases", "P07.T.Phase", "required", 2, None),
    ("ProjectRequest", "full", "P09.T.FullProperty", "required", 10, None),
    ("ProjectRequest", "unions", "P03.T.Union", "optional", 0, None),
    ("ProjectResult", "projections", "P09.T.Projection", "required", 3, None),
    ("ProjectResult", "chains", "P01.T.Chain", "required", 2, None),
    ("ProjectResult", "witnesses", "P09.T.Witness", "required", 0, None),
    ("CorrespondRequest", "counts", "P01.T.CountResult", "required", 1, 1),
    ("CorrespondRequest", "census", "P05.T.CensusRow", "required", 1, 1),
    ("CorrespondRequest", "integer", "P06.T.Integer", "required", 1, 1),
    ("CorrespondRequest", "classes", "P06.T.Class", "required", 1, 1),
    ("CorrespondRequest", "coprime_pairs", "P06.T.CoprimePair", "required", 0, None),
    ("CorrespondRequest", "factor_pairs", "P06.T.FactorPair", "required", 0, None),
    ("CorrespondRequest", "square_factors", "P06.T.SquareFactor", "required", 0, None),
    ("CorrespondResult", "correspondences", "P09.T.Correspondence", "required", 5, 5),
    ("LossesRequest", "fixtures", "P09.T.FixtureReading", "required", 2, 2),
    ("LossesRequest", "episodes", "P07.T.Episode", "required", 2, 2),
    ("LossesRequest", "chains", "P01.T.Chain", "required", 2, None),
    ("LossesRequest", "phases", "P07.T.Phase", "required", 4, None),
    ("LossesRequest", "full", "P09.T.FullProperty", "required", 6, None),
    ("LossesRequest", "unions", "P03.T.Union", "optional", 0, None),
    ("LossesRequest", "sounds", "P02.T.Sound", "required", 2, None),
    ("LossesRequest", "row1", "P04.T.Row1", "required", 2, 2),
    ("LossesRequest", "journeys", "P07.T.Journey", "required", 2, 2),
    ("LossesRequest", "states", "P07.T.State", "required", 0, None),
    ("LossesRequest", "edges", "P07.T.Edge", "required", 0, None),
    ("LossesRequest", "goals", "P07.T.Goal", "required", 0, None),
    ("LossesRequest", "outcomes", "P08.T.Outcome", "required", 2, 2),
    ("LossesResult", "losses", "P09.T.Loss", "required", 15, 15),
]

SCALARS = [
    ("CorrespondRequest", "n", "POS", N),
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
    for bundle, field, ctype, unit in SCALARS:
        ref["bundle_fields"].append({
            "type": "ArchBundleField", "component": COMPONENT, "bundle": bundle, "field": field,
            "field_kind": "scalar", "scalar_type": ctype, "scalar_unit": unit, "presence": "required",
        })
    return ref
