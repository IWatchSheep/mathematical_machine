"""The PROJECT-07 production rule document `project07.io` 0.2.0, transcribed from README §G.5.7.

Written as rule rows. The architecture reference is transcribed separately, as literal rows, in
reference_source.py, so S.OP.CHECK compares two independent transcriptions.

Readings, where §G.5.7 does not name a rule-language detail:
- R-1  State, Edge and Goal have only key columns. The command copies those request rows.
- R-2  `first_arrival_index` is present unless the status is not-arrived. Prefix, terminal
      steps, the episode and the chain are optional tables, present only for the status
      that produces them.
- R-3  GroupSpan and TerminalSpan keep the PROJECT-04 columns and the terminal conditions.
      Curve and Knot keep the PROJECT-05 columns. Chain keeps the PROJECT-01 columns.
- R-4  `terminal`, `curve`, `knots`, `prefix`, `terminal_steps`, `episode` and `chains`
      may be omitted. An omitted list is absent, not an empty substitute.
- R-5  A SourceRef on a PROJECT-04 or PROJECT-05 row is copied onto the rows derived from
      it. The source document, table, key and role are not rewritten.
- R-6  The command checks supplied knots against the curve before it calls the core. It
      does not replace a knot that disagrees.
"""

RULESET, COMPONENT, VERSION = "project07.io", "P07", "0.2.0"
U, NONE = "u", "—"
JOURNEY = ["main-journey", "not-first-arrival", "not-arrived"]
EPISODE = ["produced", "journey-not-main", "not-arrived", "terminal-not-valid", "no-terminal-supplied"]
ARRIVED = ["main-journey", "not-first-arrival"]
TERMINAL = ["valid", "absent", "not-at-finish", "off-grid", "invalid-span", "outside-piece"]
NOT_ABSENT = ["valid", "not-at-finish", "off-grid", "invalid-span", "outside-piece"]
NOT_VALID = ["absent", "not-at-finish", "off-grid", "invalid-span", "outside-piece"]
OPS = ["P07.OP.PHASES", "P07.OP.JOURNEY", "P07.OP.EPISODE"]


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
            row = _base("ColumnRule", table=name, column=col, rule_id=f"P07.R.{name}.{col}", position=pos,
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

    def command(name, request, result, operations):
        p["commands"].append(_base("Command", command=name, component=COMPONENT, request_bundle=request,
                                   result_bundle=result))
        for bundle, role in ((request, "input"), (result, "output")):
            p["sections"].append(_base("SectionRule", bundle=bundle, owner=COMPONENT, operations=list(operations),
                                       role=role, command=name))
        p["section_writers"].append(_base("SectionWriter", bundle=request, writer_id="fixture", kind="fixture"))
        p["section_writers"].append(_base("SectionWriter", bundle=result, writer_id=f"{COMPONENT}.{name}",
                                          kind="job", component=COMPONENT, command=name))

    table("State", "P07.T.State", "one row = one state of the supplied graph", ["state"], [
        ("state", "ID", NONE)])
    table("Edge", "P07.T.Edge", "one row = one directed edge", ["from_state", "to_state"], [
        ("from_state", "ID", NONE), ("to_state", "ID", NONE)])
    table("Goal", "P07.T.Goal", "one row = one goal state", ["state"], [
        ("state", "ID", NONE)])
    table("PathStep", "P07.T.PathStep", "one row = one state of the supplied path", ["step_index"], [
        ("step_index", "NAT", NONE), ("state", "ID", NONE)])
    table("StepGroup", "P07.T.StepGroup", "one row = the supplied group of one step; the phase is not in this row",
          ["step"], [
              ("step", "POS", NONE), ("row_id", "ID", NONE), ("group_index", "NAT", NONE)])
    table("Phase", "P07.T.Phase", "one row = the phase copied from the named group span", ["step"], [
        ("step", "POS", NONE), ("phase", "ENUM", NONE, {"enum": ["A", "B"]}),
        ("start_abs", "INT", "abs1"), ("end_abs", "INT", "abs1")])
    table("Journey", "P07.T.Journey", "one row = the first-arrival classification of the supplied path",
          ["journey_id"], [
              ("journey_id", "ID", NONE),
              ("status", "ENUM", NONE, {"enum": JOURNEY}),
              ("first_arrival_index", "NAT", NONE, {"presence": "conditional"}),
              ("last_index", "NAT", NONE),
              ("episode_status", "ENUM", NONE, {"enum": EPISODE})])
    table("Prefix", "P07.T.Prefix", "one row = one state of the main journey inside a longer path", ["step_index"], [
        ("step_index", "NAT", NONE), ("state", "ID", NONE)])
    table("TerminalStep", "P07.T.TerminalStep", "one row = one terminal knot placed at the finish", ["level"], [
        ("level", "NAT", "level"), ("knot_term", "NAT", "term"), ("knot_abs", "INT", "abs1")])
    table("Episode", "P07.T.Episode", "one row = the episode of a main journey", ["episode_id"], [
        ("episode_id", "ID", NONE), ("journey_id", "ID", NONE),
        ("n2", "POS", "cols1"), ("n3", "POS", "cols1"), ("n1", "POS", "cols1"),
        ("skeleton_chain_id", "ID", NONE)])
    table("GroupSpan", "P04.T.GroupSpan", "one row = one PROJECT-04 group seen on Row 1", ["row_id", "group_index"], [
        ("row_id", "ID", NONE), ("group_index", "NAT", NONE),
        ("phase", "ENUM", NONE, {"enum": ["A", "B"]}),
        ("span_start", "TIME", U), ("span_end", "TIME", U),
        ("start_abs", "INT", "abs1"), ("end_abs", "INT", "abs1"),
        ("start_piece", "INT", "piece"), ("end_piece", "INT", "piece")])
    table("TerminalSpan", "P04.T.TerminalSpan", "one row = the PROJECT-04 terminal classification", ["terminal_id"], [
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
    table("Curve", "P05.T.Curve", "one row = one PROJECT-05 composition of a terminal column count", ["curve_id"], [
        ("curve_id", "ID", NONE), ("n1", "POS", "cols1"),
        ("composition", "LIST", "cols1", {"item": "POS", "constraints": ["S.C.nonempty-list"]})])
    table("Knot", "P05.T.Knot", "one row = one supplied PROJECT-05 knot", ["curve_id", "j"], [
        ("curve_id", "ID", NONE), ("j", "NAT", "level"), ("column", "NAT", "term"), ("height", "HEIGHT", NONE)])
    table("Chain", "P01.T.Chain", "one row = the PROJECT-01 skeleton of a produced episode", ["chain_id"], [
        ("chain_id", "ID", NONE), ("n", "POS", "unit(n)"),
        ("cuts", "LIST", "unit(n)", {"item": "NAT", "constraints": ["S.C.strictly-increasing"]})])

    fk("P07.F.Edge.from", "Edge", ["from_state"], "State", ["state"])
    fk("P07.F.Edge.to", "Edge", ["to_state"], "State", ["state"])
    fk("P07.F.Goal.state", "Goal", ["state"], "State", ["state"])
    fk("P07.F.PathStep.state", "PathStep", ["state"], "State", ["state"])
    fk("P07.F.Prefix.state", "Prefix", ["state"], "State", ["state"])
    fk("P07.F.StepGroup.span", "StepGroup", ["row_id", "group_index"], "GroupSpan", ["row_id", "group_index"])
    fk("P07.F.Knot.curve", "Knot", ["curve_id"], "Curve", ["curve_id"])
    fk("P07.F.Episode.journey", "Episode", ["journey_id"], "Journey", ["journey_id"])
    fk("P07.F.Episode.chain", "Episode", ["skeleton_chain_id"], "Chain", ["chain_id"])
    condition("Journey", "first_arrival_index", "status", ARRIVED)
    condition("TerminalSpan", "terminal_start", "status", NOT_ABSENT)
    condition("TerminalSpan", "terminal_end", "status", NOT_ABSENT)
    condition("TerminalSpan", "start_abs", "status", ["valid", "invalid-span"])
    condition("TerminalSpan", "end_abs", "status", ["valid", "invalid-span"])
    condition("TerminalSpan", "start_piece", "status", ["valid"])
    condition("TerminalSpan", "end_piece", "status", ["valid"])
    condition("TerminalSpan", "n1", "status", ["valid"])
    condition("TerminalSpan", "reason", "status", NOT_VALID)

    tfield("JourneyRequest", "states", "State")
    tfield("JourneyRequest", "edges", "Edge", min_rows=0)
    tfield("JourneyRequest", "goals", "Goal", min_rows=0)
    tfield("JourneyRequest", "path", "PathStep")
    tfield("JourneyRequest", "step_groups", "StepGroup", min_rows=0)
    tfield("JourneyRequest", "group_spans", "GroupSpan")
    tfield("JourneyRequest", "terminal", "TerminalSpan", min_rows=0, max_rows=1, presence="optional")
    tfield("JourneyRequest", "curve", "Curve", min_rows=0, max_rows=1, presence="optional")
    tfield("JourneyRequest", "knots", "Knot", min_rows=0, presence="optional")
    tfield("JourneyResult", "journey", "Journey", max_rows=1)
    tfield("JourneyResult", "prefix", "Prefix", min_rows=0, presence="optional")
    tfield("JourneyResult", "phases", "Phase", min_rows=0)
    tfield("JourneyResult", "terminal_steps", "TerminalStep", min_rows=0, presence="optional")
    tfield("JourneyResult", "episode", "Episode", min_rows=0, max_rows=1, presence="optional")
    tfield("JourneyResult", "chains", "Chain", min_rows=0, max_rows=1, presence="optional")
    tfield("JourneyResult", "states", "State")
    tfield("JourneyResult", "edges", "Edge", min_rows=0)
    tfield("JourneyResult", "goals", "Goal", min_rows=0)
    command("journey", "JourneyRequest", "JourneyResult", OPS)
    return p
