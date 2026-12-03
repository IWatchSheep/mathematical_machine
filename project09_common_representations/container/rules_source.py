"""The PROJECT-09 production rule document `project09.io` 0.2.0, transcribed from README §G.5.9.

Written as rule rows. The architecture reference is transcribed separately, as literal rows, in
reference_source.py, so S.OP.CHECK compares two independent transcriptions.

Readings, where §G.5.9 does not name a rule-language detail:
- R-1  One request holds every fixture of the call. Phase, Sound, Row1, Journey, State,
      Edge, Goal, Outcome and FullProperty are qualified by fixture_id, because the
      upstream key is unique only inside one fixture. Episode, Chain and Union keep
      their upstream keys. The caller uses a distinct id for each of those rows.
- R-2  Chain keeps the PROJECT-01 columns and unit. The projection names the reading's
      unit. `boundary-union` stays that reading. It is not a Row 1 chain.
- R-3  Story-steps counts the Phase rows of phase A and of phase B, in that order.
      Both counts are required. They are not forced to equal the column composition.
- R-4  `correspond` stores the supplied counts. A disagreement stays stored. The
      cut-set side is this component's enumeration, inside the accepted core.
- R-5  `losses` uses the accepted classification. The five structural properties come
      from the skeleton. Durations, sound attributes, fit mode, states, graph, goal
      and valence come from the contributed rows. `w1`, heights and offsets are the
      supplied full texts.
- R-6  A SourceRef keeps its source document, table and key. The key has exactly the
      upstream columns. The episode, its skeleton chain and its phases share one
      source document. A union and its chain share one source document. The
      arithmetic rows share one source document. The same relationship is kept once.
      A conflicting origin or source run is refused.
- R-7  A missing phase, a different arithmetic chain, a missing correspondence row
      and an unknown reading are P09.E1. The supplied rows are not rewritten.
"""

RULESET, COMPONENT, VERSION = "project09.io", "P09", "0.2.0"
U, NONE = "u", "—"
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
            row = _base("ColumnRule", table=name, column=col, rule_id=f"P09.R.{name}.{col}", position=pos,
                        column_type=ctype, unit=unit, presence=opts.get("presence", "required"), is_key=col in key,
                        constraints=list(opts.get("constraints", ())))
            if "item" in opts:
                row["list_item_type"] = opts["item"]
            if "enum" in opts:
                row["enum_values"] = list(opts["enum"])
            p["columns"].append(row)

    def fk(fk_id, tab, cols, target, tcols, presence="required"):
        p["foreign_keys"].append(_base("ForeignKeyRule", fk_id=fk_id, table=tab, columns=list(cols),
                                       target_table=target, target_columns=list(tcols), presence=presence,
                                       scope="same-bundle"))

    def condition(tab, col, when, values):
        p["conditions"].append(_base("ConditionRule", table=tab, column=col, when_column=when,
                                     when_values=list(values)))

    def tfield(bundle, field, tab, min_rows=1, max_rows=None, presence="required"):
        row = _base("BundleRule", bundle=bundle, field=field, field_kind="table", table=tab,
                    presence=presence, min_rows=min_rows)
        if max_rows is not None:
            row["max_rows"] = max_rows
        p["bundles"].append(row)

    def scalar(bundle, field, ctype, unit):
        p["bundles"].append(_base("BundleRule", bundle=bundle, field=field, field_kind="scalar",
                                  scalar_type=ctype, scalar_unit=unit, presence="required"))

    def command(name, request, result, operations):
        p["commands"].append(_base("Command", command=name, component=COMPONENT, request_bundle=request,
                                   result_bundle=result))
        for bundle, role in ((request, "input"), (result, "output")):
            p["sections"].append(_base("SectionRule", bundle=bundle, owner=COMPONENT, operations=list(operations),
                                       role=role, command=name))
        p["section_writers"].append(_base("SectionWriter", bundle=request, writer_id="fixture", kind="fixture"))
        p["section_writers"].append(_base("SectionWriter", bundle=result, writer_id=f"{COMPONENT}.{name}",
                                          kind="job", component=COMPONENT, command=name))

    table("FixtureReading", "P09.T.FixtureReading", "one row = one fixture and the episode and chains it cites",
          ["fixture_id"], [
              ("fixture_id", "ID", NONE), ("episode_id", "ID", NONE), ("skeleton_chain_id", "ID", NONE),
              ("union_id", "ID", NONE, {"presence": "optional"})])
    table("Episode", "P07.T.Episode", "one row = the PROJECT-07 episode cited by a fixture", ["episode_id"], [
        ("episode_id", "ID", NONE), ("journey_id", "ID", NONE),
        ("n2", "POS", "cols1"), ("n3", "POS", "cols1"), ("n1", "POS", "cols1"),
        ("skeleton_chain_id", "ID", NONE)])
    table("Chain", "P01.T.Chain", "one row = one PROJECT-01 chain supplied for a reading", ["chain_id"], [
        ("chain_id", "ID", NONE), ("n", "POS", "unit(n)"),
        ("cuts", "LIST", "unit(n)", {"item": "NAT", "constraints": ["S.C.strictly-increasing"]})])
    table("Phase", "P07.T.Phase", "one row = one PROJECT-07 phase step of one fixture", ["fixture_id", "step"], [
        ("fixture_id", "ID", NONE), ("step", "POS", NONE),
        ("phase", "ENUM", NONE, {"enum": PHASES})])
    table("Union", "P03.T.Union", "one row = the PROJECT-03 boundary union of one fixture", ["union_id"], [
        ("union_id", "ID", NONE), ("start", "TIME", U), ("chain_id", "ID", NONE), ("uniform", "BOOL", NONE)])
    table("FullProperty", "P09.T.FullProperty", "one row = one supplied full-object value of one fixture",
          ["fixture_id", "property"], [
              ("fixture_id", "ID", NONE),
              ("property", "ENUM", NONE, {"enum": CARRIED}),
              ("text", "TEXT", NONE)])
    table("Projection", "P09.T.Projection", "one row = one reading of one fixture", ["fixture_id", "reading"], [
        ("fixture_id", "ID", NONE),
        ("reading", "ENUM", NONE, {"enum": READINGS}),
        ("chain_id", "ID", NONE),
        ("unit", "ENUM", NONE, {"enum": UNITS})])
    table("Witness", "P09.T.Witness", "one row = one comparison of two fixtures", ["witness_id"], [
        ("witness_id", "ID", NONE), ("fixture_a", "ID", NONE), ("fixture_b", "ID", NONE),
        ("same_skeleton", "BOOL", NONE),
        ("differs_in", "LIST", NONE, {"item": "ID"})])
    table("Count", "P01.T.CountResult", "one row = the PROJECT-01 partition counts of n", ["n"], [
        ("n", "POS", NONE), ("partitions", "NAT", NONE), ("equal_partitions", "NAT", NONE)])
    table("CensusRow", "P05.T.CensusRow", "one row = one PROJECT-05 polygon count", ["n", "class"], [
        ("n", "POS", "cols1"), ("class", "ENUM", NONE, {"enum": SHAPES}), ("count", "NAT", NONE)])
    table("Integer", "P06.T.Integer", "one row = the PROJECT-06 integer whose value is n", ["integer_id"], [
        ("integer_id", "ID", NONE), ("value", "POS", NONE),
        ("role", "ENUM", NONE, {"enum": ROLES})])
    table("Class", "P06.T.Class", "one row = the PROJECT-06 class of that integer", ["integer_id"], [
        ("integer_id", "ID", NONE), ("class", "ENUM", NONE, {"enum": CLASSES}),
        ("tau", "POS", NONE), ("omega", "NAT", NONE), ("b", "POS", NONE), ("squarefree", "BOOL", NONE)])
    table("CoprimePair", "P06.T.CoprimePair", "one row = one supplied PROJECT-06 coprime pair", ["integer_id", "a"], [
        ("integer_id", "ID", NONE), ("a", "POS", NONE), ("b", "POS", NONE)])
    table("FactorPair", "P06.T.FactorPair", "one row = one supplied PROJECT-06 factor pair", ["integer_id", "a"], [
        ("integer_id", "ID", NONE), ("a", "POS", NONE), ("b", "POS", NONE)])
    table("SquareFactor", "P06.T.SquareFactor", "one row = one supplied PROJECT-06 square factor",
          ["integer_id", "d", "u"], [
              ("integer_id", "ID", NONE), ("d", "POS", NONE), ("u", "POS", NONE), ("v", "POS", NONE)])
    table("Correspondence", "P09.T.Correspondence", "one row = one comparison of two supplied counts", ["name", "n"], [
        ("name", "ENUM", NONE, {"enum": NAMES}), ("n", "POS", NONE),
        ("left_count", "NAT", NONE), ("right_count", "NAT", NONE),
        ("method", "TEXT", NONE), ("holds", "BOOL", NONE)])
    table("Sound", "P02.T.Sound", "one row = one PROJECT-02 sound of one fixture",
          ["fixture_id", "row_id", "group_index", "sound_index"], [
              ("fixture_id", "ID", NONE), ("row_id", "ID", NONE),
              ("group_index", "NAT", NONE), ("sound_index", "NAT", NONE),
              ("start", "TIME", U), ("end", "TIME", U),
              ("attribute", "TEXT", NONE, {"presence": "optional"})])
    table("Row1", "P04.T.Row1", "one row = the PROJECT-04 Row 1 of one fixture", ["fixture_id", "row1_id"], [
        ("fixture_id", "ID", NONE), ("row1_id", "ID", NONE),
        ("fit_mode", "ENUM", NONE, {"enum": ["G", "S"]}),
        ("start_abs", "INT", "abs1"), ("column_count", "POS", "cols1")])
    table("Journey", "P07.T.Journey", "one row = the PROJECT-07 journey of one fixture",
          ["fixture_id", "journey_id"], [
              ("fixture_id", "ID", NONE), ("journey_id", "ID", NONE),
              ("status", "ENUM", NONE, {"enum": JOURNEY}),
              ("first_arrival_index", "NAT", NONE, {"presence": "conditional"}),
              ("last_index", "NAT", NONE),
              ("episode_status", "ENUM", NONE, {"enum": EPISODE})])
    table("State", "P07.T.State", "one row = one PROJECT-07 state of one fixture", ["fixture_id", "state"], [
        ("fixture_id", "ID", NONE), ("state", "ID", NONE)])
    table("Edge", "P07.T.Edge", "one row = one PROJECT-07 edge of one fixture",
          ["fixture_id", "from_state", "to_state"], [
              ("fixture_id", "ID", NONE), ("from_state", "ID", NONE), ("to_state", "ID", NONE)])
    table("Goal", "P07.T.Goal", "one row = one PROJECT-07 goal of one fixture", ["fixture_id", "state"], [
        ("fixture_id", "ID", NONE), ("state", "ID", NONE)])
    table("Outcome", "P08.T.Outcome", "one row = the PROJECT-08 outcome of one fixture",
          ["fixture_id", "evaluation"], [
              ("fixture_id", "ID", NONE),
              ("evaluation", "ENUM", NONE, {"enum": EVALUATION}),
              ("outcome", "ENUM", NONE, {"enum": OUTCOME, "presence": "conditional"}),
              ("shape", "ENUM", NONE, {"enum": SHAPES, "presence": "optional"}),
              ("training_match", "BOOL", NONE, {"presence": "optional"}),
              ("reason", "TEXT", NONE, {"presence": "conditional"})])
    table("Loss", "P09.T.Loss", "one row = the information-loss status of one property",
          ["fixture_pair", "property"], [
              ("fixture_pair", "ID", NONE),
              ("property", "ENUM", NONE, {"enum": PROPERTIES}),
              ("status", "ENUM", NONE, {"enum": LOSS})])

    fk("P09.F.Fixture.episode", "FixtureReading", ["episode_id"], "Episode", ["episode_id"])
    fk("P09.F.Fixture.skeleton", "FixtureReading", ["skeleton_chain_id"], "Chain", ["chain_id"])
    fk("P09.F.Fixture.union", "FixtureReading", ["union_id"], "Union", ["union_id"], presence="optional")
    fk("P09.F.Union.chain", "Union", ["chain_id"], "Chain", ["chain_id"])
    fk("P09.F.Phase.fixture", "Phase", ["fixture_id"], "FixtureReading", ["fixture_id"])
    fk("P09.F.Full.fixture", "FullProperty", ["fixture_id"], "FixtureReading", ["fixture_id"])
    fk("P09.F.Projection.chain", "Projection", ["chain_id"], "Chain", ["chain_id"])
    fk("P09.F.Class.integer", "Class", ["integer_id"], "Integer", ["integer_id"])
    fk("P09.F.Coprime.integer", "CoprimePair", ["integer_id"], "Integer", ["integer_id"])
    fk("P09.F.Factor.integer", "FactorPair", ["integer_id"], "Integer", ["integer_id"])
    fk("P09.F.Square.integer", "SquareFactor", ["integer_id"], "Integer", ["integer_id"])
    fk("P09.F.Sound.fixture", "Sound", ["fixture_id"], "FixtureReading", ["fixture_id"])
    fk("P09.F.Row1.fixture", "Row1", ["fixture_id"], "FixtureReading", ["fixture_id"])
    fk("P09.F.Journey.fixture", "Journey", ["fixture_id"], "FixtureReading", ["fixture_id"])
    fk("P09.F.State.fixture", "State", ["fixture_id"], "FixtureReading", ["fixture_id"])
    fk("P09.F.Edge.fixture", "Edge", ["fixture_id"], "FixtureReading", ["fixture_id"])
    fk("P09.F.Edge.from", "Edge", ["fixture_id", "from_state"], "State", ["fixture_id", "state"])
    fk("P09.F.Edge.to", "Edge", ["fixture_id", "to_state"], "State", ["fixture_id", "state"])
    fk("P09.F.Goal.fixture", "Goal", ["fixture_id"], "FixtureReading", ["fixture_id"])
    fk("P09.F.Goal.state", "Goal", ["fixture_id", "state"], "State", ["fixture_id", "state"])
    fk("P09.F.Outcome.fixture", "Outcome", ["fixture_id"], "FixtureReading", ["fixture_id"])
    condition("Journey", "first_arrival_index", "status", ARRIVED)
    condition("Outcome", "outcome", "evaluation", ["evaluated"])
    condition("Outcome", "reason", "evaluation", ["not-evaluated"])

    tfield("ProjectRequest", "fixtures", "FixtureReading")
    tfield("ProjectRequest", "episodes", "Episode")
    tfield("ProjectRequest", "chains", "Chain")
    tfield("ProjectRequest", "phases", "Phase", min_rows=2)
    tfield("ProjectRequest", "full", "FullProperty", min_rows=10)
    tfield("ProjectRequest", "unions", "Union", min_rows=0, presence="optional")
    tfield("ProjectResult", "projections", "Projection", min_rows=3)
    tfield("ProjectResult", "chains", "Chain", min_rows=2)
    tfield("ProjectResult", "witnesses", "Witness", min_rows=0)
    command("project", "ProjectRequest", "ProjectResult", ["P09.OP.PROJECT"])

    scalar("CorrespondRequest", "n", "POS", NONE)
    tfield("CorrespondRequest", "counts", "Count", max_rows=1)
    tfield("CorrespondRequest", "census", "CensusRow", max_rows=1)
    tfield("CorrespondRequest", "integer", "Integer", max_rows=1)
    tfield("CorrespondRequest", "classes", "Class", max_rows=1)
    tfield("CorrespondRequest", "coprime_pairs", "CoprimePair", min_rows=0)
    tfield("CorrespondRequest", "factor_pairs", "FactorPair", min_rows=0)
    tfield("CorrespondRequest", "square_factors", "SquareFactor", min_rows=0)
    tfield("CorrespondResult", "correspondences", "Correspondence", min_rows=5, max_rows=5)
    command("correspond", "CorrespondRequest", "CorrespondResult", ["P09.OP.CORRESPOND"])

    tfield("LossesRequest", "fixtures", "FixtureReading", min_rows=2, max_rows=2)
    tfield("LossesRequest", "episodes", "Episode", min_rows=2, max_rows=2)
    tfield("LossesRequest", "chains", "Chain", min_rows=2)
    tfield("LossesRequest", "phases", "Phase", min_rows=4)
    tfield("LossesRequest", "full", "FullProperty", min_rows=6)
    tfield("LossesRequest", "unions", "Union", min_rows=0, presence="optional")
    tfield("LossesRequest", "sounds", "Sound", min_rows=2)
    tfield("LossesRequest", "row1", "Row1", min_rows=2, max_rows=2)
    tfield("LossesRequest", "journeys", "Journey", min_rows=2, max_rows=2)
    tfield("LossesRequest", "states", "State", min_rows=0)
    tfield("LossesRequest", "edges", "Edge", min_rows=0)
    tfield("LossesRequest", "goals", "Goal", min_rows=0)
    tfield("LossesRequest", "outcomes", "Outcome", min_rows=2, max_rows=2)
    tfield("LossesResult", "losses", "Loss", min_rows=15, max_rows=15)
    command("losses", "LossesRequest", "LossesResult", ["P09.OP.LOSSES"])
    return p
