"""The PROJECT-05 production rule document `project05.io` 0.2.0, transcribed from README §G.5.5.

Written as rule rows. The architecture reference is transcribed separately, as literal rows, in
reference_source.py, so S.OP.CHECK compares two independent transcriptions.

Readings, where §G.5.5 does not name a rule-language detail:
- R-1  `composition` is a LIST of POS with S.C.nonempty-list. A part below 1 is refused by POS.
      The parts summing to `n1` is P05.E1. The rule language has no sum relation.
- R-2  A one-column curve has no second difference, so that result field allows zero rows.
- R-3  Heights are HEIGHT, a rational in [0, 1]. A second difference is RAT: it may be negative.
- R-4  The shape column is named `class`. Affine, convex, concave and mixed are exclusive because
      the command applies them in that order. The enum does not repeat affine inside convex.
- R-5  A SourceRef on a request curve is copied onto the rows derived from that curve. Its source
      identity is not rewritten. Role `terminal_span` is the PROJECT-04 terminal when `n1` comes from it.
- R-6  The refined curve id is the original id, `.f`, and the factor. An id that is not a legal
      identifier is P05.E1.
- R-7  `census` of n above 20 is an engineering size limit. It is UnsupportedInput, not a
      mathematical absence. The count itself remains defined.
"""

RULESET, COMPONENT, VERSION = "project05.io", "P05", "0.2.0"
U, NONE = "u", "—"
SHAPES = ["affine", "convex", "concave", "mixed"]
REPRESENTATIONS = ["polygon", "staircase"]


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
            row = _base("ColumnRule", table=name, column=col, rule_id=f"P05.R.{name}.{col}", position=pos,
                        column_type=ctype, unit=unit, presence=opts.get("presence", "required"), is_key=col in key,
                        constraints=list(opts.get("constraints", ())))
            if "item" in opts:
                row["list_item_type"] = opts["item"]
            if "enum" in opts:
                row["enum_values"] = list(opts["enum"])
            p["columns"].append(row)

    def fk(fk_id, tab, cols, target, tcols):
        p["foreign_keys"].append(_base("ForeignKeyRule", fk_id=fk_id, table=tab, columns=list(cols),
                                       target_table=target, target_columns=list(tcols), presence="required",
                                       scope="same-bundle"))

    def tfield(bundle, field, tab, min_rows=1, max_rows=None):
        row = _base("BundleRule", bundle=bundle, field=field, field_kind="table", table=tab,
                    presence="required", min_rows=min_rows)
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

    table("Curve", "P05.T.Curve", "one row = one composition of a terminal column count", ["curve_id"], [
        ("curve_id", "ID", NONE), ("n1", "POS", "cols1"),
        ("composition", "LIST", "cols1", {"item": "POS", "constraints": ["S.C.nonempty-list"]})])
    table("Knot", "P05.T.Knot", "one row = one knot (C_j, j/J)", ["curve_id", "j"], [
        ("curve_id", "ID", NONE), ("j", "NAT", "level"), ("column", "NAT", "term"), ("height", "HEIGHT", NONE)])
    table("Sample", "P05.T.Sample", "one row = one polygon or staircase sample",
          ["curve_id", "representation", "k"], [
              ("curve_id", "ID", NONE),
              ("representation", "ENUM", NONE, {"enum": REPRESENTATIONS}),
              ("k", "NAT", "term"), ("height", "HEIGHT", NONE)])
    table("SecondDifference", "P05.T.SecondDifference", "one row = one second difference",
          ["curve_id", "representation", "k"], [
              ("curve_id", "ID", NONE),
              ("representation", "ENUM", NONE, {"enum": REPRESENTATIONS}),
              ("k", "POS", "term"), ("value", "RAT", NONE)])
    table("Shape", "P05.T.Shape", "one row = the class of one representation", ["curve_id", "representation"], [
        ("curve_id", "ID", NONE),
        ("representation", "ENUM", NONE, {"enum": REPRESENTATIONS}),
        ("class", "ENUM", NONE, {"enum": SHAPES})])
    table("Refined", "P05.T.Refined", "one row = one refinement and the two class comparisons",
          ["curve_id", "factor"], [
              ("curve_id", "ID", NONE), ("factor", "POS", NONE), ("refined_curve_id", "ID", NONE),
              ("polygon_class_same", "BOOL", NONE), ("staircase_class_same", "BOOL", NONE)])
    table("CensusRow", "P05.T.CensusRow", "one row = the polygon count of one class", ["n", "class"], [
        ("n", "POS", "cols1"), ("class", "ENUM", NONE, {"enum": SHAPES}), ("count", "NAT", NONE)])

    fk("P05.F.Knot.curve", "Knot", ["curve_id"], "Curve", ["curve_id"])
    fk("P05.F.Sample.curve", "Sample", ["curve_id"], "Curve", ["curve_id"])
    fk("P05.F.SecondDifference.curve", "SecondDifference", ["curve_id"], "Curve", ["curve_id"])
    fk("P05.F.Shape.curve", "Shape", ["curve_id"], "Curve", ["curve_id"])
    fk("P05.F.Refined.curve", "Refined", ["curve_id"], "Curve", ["curve_id"])
    fk("P05.F.Refined.refined", "Refined", ["refined_curve_id"], "Curve", ["curve_id"])

    tfield("TrajectoryRequest", "curves", "Curve")
    tfield("TrajectoryResult", "curves", "Curve")
    tfield("TrajectoryResult", "knots", "Knot", min_rows=2)
    tfield("TrajectoryResult", "samples", "Sample", min_rows=2)
    tfield("TrajectoryResult", "second_differences", "SecondDifference", min_rows=0)
    tfield("TrajectoryResult", "shapes", "Shape", min_rows=2)
    command("trajectory", "TrajectoryRequest", "TrajectoryResult",
            ["P05.OP.POLYGON", "P05.OP.STAIRCASE", "P05.OP.CLASSIFY"])

    tfield("RefineRequest", "curve", "Curve", max_rows=1)
    scalar("RefineRequest", "factor", "POS", NONE)
    tfield("RefineResult", "curves", "Curve", min_rows=2, max_rows=2)
    tfield("RefineResult", "knots", "Knot", min_rows=2)
    tfield("RefineResult", "samples", "Sample", min_rows=2)
    tfield("RefineResult", "shapes", "Shape", min_rows=2)
    tfield("RefineResult", "refined", "Refined", max_rows=1)
    command("refine", "RefineRequest", "RefineResult", ["P05.OP.REFINE"])

    scalar("CensusRequest", "n", "POS", "cols1")
    tfield("CensusResult", "census", "CensusRow", min_rows=4, max_rows=4)
    command("census", "CensusRequest", "CensusResult", ["P05.OP.CENSUS"])
    return p
