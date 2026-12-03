"""The PROJECT-08 production rule document `project08.io` 0.2.0, transcribed from README §G.5.8.

Written as rule rows. The architecture reference is transcribed separately, as literal rows, in
reference_source.py, so S.OP.CHECK compares two independent transcriptions.

Readings, where §G.5.8 does not name a rule-language detail:
- R-1  Journey, Episode, Curve and Shape keep the columns of PROJECT-07 and PROJECT-05.
      The request does not carry knots. Knot columns are not the curve's identity.
- R-2  `episode`, `curve` and `shape` are present exactly when `episode_status` is
      `produced`. Each of those fields has one row. `valuation` is always present.
- R-3  `outcome` is present exactly when the evaluation is `evaluated`. `reason` is
      present exactly when the evaluation is `not-evaluated`. `counterexample` is
      present exactly when an implication is not valid.
- R-4  `shape` and `training_match` are optional columns. Completion is the existence
      of the episode, which is not a column of Outcome, and c* is a column of the
      request. The command omits `shape` unless an episode was produced and omits
      `training_match` unless c* was supplied. It does not fill either in.
- R-5  A SourceRef is copied onto the result row derived from its request row.
      The source document, table, key and role are not rewritten. The same
      relationship is kept once. A conflicting origin or source run is refused.
- R-6  The command accepts a produced episode only when the curve's `terminal_curve`
      source is the episode's `terminal_curve` source, the shape's `terminal_shape`
      source names that same curve, and the supplied polygon class is the class of
      that curve. A disagreement is an input error. The command does not replace
      the shape or the curve.
"""

RULESET, COMPONENT, VERSION = "project08.io", "P08", "0.2.0"
U, NONE = "u", "—"
JOURNEY = ["main-journey", "not-first-arrival", "not-arrived"]
EPISODE = ["produced", "journey-not-main", "not-arrived", "terminal-not-valid", "no-terminal-supplied"]
ARRIVED = ["main-journey", "not-first-arrival"]
EVALUATION = ["evaluated", "not-evaluated"]
OUTCOME = ["incomplete", "success", "disappointment"]
VALENCE = ["success", "disappointment"]
SHAPES = ["affine", "convex", "concave", "mixed"]
REPRESENTATIONS = ["polygon", "staircase"]
OPS = ["P08.OP.OUTCOME", "P08.OP.CATALOGUE"]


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
            row = _base("ColumnRule", table=name, column=col, rule_id=f"P08.R.{name}.{col}", position=pos,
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

    def controls(bundle, field, when_field, when_column, values):
        p["field_conditions"].append(_base(
            "FieldConditionRule", bundle=bundle, field=field, when_field=when_field,
            when_column=when_column, when_values=list(values)))

    def command(name, request, result, operations):
        p["commands"].append(_base("Command", command=name, component=COMPONENT, request_bundle=request,
                                   result_bundle=result))
        for bundle, role in ((request, "input"), (result, "output")):
            p["sections"].append(_base("SectionRule", bundle=bundle, owner=COMPONENT, operations=list(operations),
                                       role=role, command=name))
        p["section_writers"].append(_base("SectionWriter", bundle=request, writer_id="fixture", kind="fixture"))
        p["section_writers"].append(_base("SectionWriter", bundle=result, writer_id=f"{COMPONENT}.{name}",
                                          kind="job", component=COMPONENT, command=name))

    table("Journey", "P07.T.Journey", "one row = the PROJECT-07 journey being evaluated", ["journey_id"], [
        ("journey_id", "ID", NONE),
        ("status", "ENUM", NONE, {"enum": JOURNEY}),
        ("first_arrival_index", "NAT", NONE, {"presence": "conditional"}),
        ("last_index", "NAT", NONE),
        ("episode_status", "ENUM", NONE, {"enum": EPISODE})])
    table("Episode", "P07.T.Episode", "one row = the produced episode of that journey", ["episode_id"], [
        ("episode_id", "ID", NONE), ("journey_id", "ID", NONE),
        ("n2", "POS", "cols1"), ("n3", "POS", "cols1"), ("n1", "POS", "cols1"),
        ("skeleton_chain_id", "ID", NONE)])
    table("Curve", "P05.T.Curve", "one row = the terminal curve of the produced episode", ["curve_id"], [
        ("curve_id", "ID", NONE), ("n1", "POS", "cols1"),
        ("composition", "LIST", "cols1", {"item": "POS", "constraints": ["S.C.nonempty-list"]})])
    table("Shape", "P05.T.Shape", "one row = the polygon class supplied for that curve",
          ["curve_id", "representation"], [
              ("curve_id", "ID", NONE),
              ("representation", "ENUM", NONE, {"enum": REPRESENTATIONS}),
              ("class", "ENUM", NONE, {"enum": SHAPES})])
    table("Valuation", "P08.T.Valuation", "one row = the supplied valence and the optional reference length",
          ["episode_ref"], [
              ("episode_ref", "ID", NONE),
              ("valence", "ENUM", NONE, {"enum": VALENCE, "presence": "optional"}),
              ("reference_c", "POS", "cols1", {"presence": "optional"})])
    table("Outcome", "P08.T.Outcome", "one row = the evaluation of the supplied journey", ["evaluation"], [
        ("evaluation", "ENUM", NONE, {"enum": EVALUATION}),
        ("outcome", "ENUM", NONE, {"enum": OUTCOME, "presence": "conditional"}),
        ("shape", "ENUM", NONE, {"enum": SHAPES, "presence": "optional"}),
        ("training_match", "BOOL", NONE, {"presence": "optional"}),
        ("reason", "TEXT", NONE, {"presence": "conditional"})])
    table("CatalogueItem", "P08.T.CatalogueItem", "one row = one attribute of one catalogue item",
          ["item_id", "attribute"], [
              ("item_id", "ID", NONE), ("attribute", "ID", NONE)])
    table("Complement", "P08.T.Complement", "one row = one complementary pair", ["attribute", "complement"], [
        ("attribute", "ID", NONE), ("complement", "ID", NONE)])
    table("ImplicationRequest", "P08.T.ImplicationRequest", "one row = one requested implication",
          ["implication_id"], [
              ("implication_id", "ID", NONE),
              ("premise", "LIST", NONE, {"item": "ID"}),
              ("conclusion", "LIST", NONE, {"item": "ID"})])
    table("Shared", "P08.T.Shared", "one row = one attribute in the intersection", ["attribute"], [
        ("attribute", "ID", NONE)])
    table("Implication", "P08.T.Implication", "one row = the validity of one requested implication",
          ["implication_id"], [
              ("implication_id", "ID", NONE),
              ("valid", "BOOL", NONE),
              ("vacuous", "BOOL", NONE),
              ("counterexample", "ID", NONE, {"presence": "conditional"})])

    fk("P08.F.Episode.journey", "Episode", ["journey_id"], "Journey", ["journey_id"])
    fk("P08.F.Shape.curve", "Shape", ["curve_id"], "Curve", ["curve_id"])
    condition("Journey", "first_arrival_index", "status", ARRIVED)
    condition("Outcome", "outcome", "evaluation", ["evaluated"])
    condition("Outcome", "reason", "evaluation", ["not-evaluated"])
    condition("Implication", "counterexample", "valid", ["false"])

    tfield("OutcomeRequest", "journey", "Journey", max_rows=1)
    tfield("OutcomeRequest", "episode", "Episode", max_rows=1, presence="conditional")
    tfield("OutcomeRequest", "curve", "Curve", max_rows=1, presence="conditional")
    tfield("OutcomeRequest", "shape", "Shape", max_rows=1, presence="conditional")
    tfield("OutcomeRequest", "valuation", "Valuation", max_rows=1)
    for field in ("episode", "curve", "shape"):
        controls("OutcomeRequest", field, "journey", "episode_status", ["produced"])
    tfield("OutcomeResult", "outcome", "Outcome", max_rows=1)
    command("outcome", "OutcomeRequest", "OutcomeResult", ["P08.OP.OUTCOME"])

    tfield("CatalogueRequest", "items", "CatalogueItem")
    tfield("CatalogueRequest", "complements", "Complement", min_rows=0)
    tfield("CatalogueRequest", "implications", "ImplicationRequest", min_rows=0)
    tfield("CatalogueResult", "shared", "Shared", min_rows=0)
    tfield("CatalogueResult", "implications", "Implication", min_rows=0)
    command("catalogue", "CatalogueRequest", "CatalogueResult", ["P08.OP.CATALOGUE"])
    return p
