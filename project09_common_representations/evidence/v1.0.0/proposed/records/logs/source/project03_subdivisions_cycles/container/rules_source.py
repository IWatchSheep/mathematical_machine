"""The PROJECT-03 production rule document `project03.io` 0.2.0, transcribed from README §G.5.3.

Written as rule rows. The architecture reference is transcribed separately, as literal rows, in
reference_source.py, so S.OP.CHECK compares two independent transcriptions.

Readings, where §G.5.3 does not name a rule-language detail:
- R-1  Period, M2 and CycleCheck have no primary key in the text. Each is one row, so it gets an ID key:
       period_id, m2_id, check_id.
- R-2  Union's key is union_id. chain_id is the foreign key to the PROJECT-01 chain, not the key.
- R-3  OFFSET is not a rule-language type. Lattice.offset and M1.offset are RAT, unit u, S.C.nonneg,
       with the relation offset < width. This is the same reading as PROJECT-02.
- R-4  Exactly two lattices is min_rows 2 and max_rows 2. lattice_a and lattice_b are scalar IDs.
       The rule language has no foreign key from a scalar, and no "the two scalars differ". The CLI
       checks both, and that is P03.E1.
- R-5  Union, its chain, and CycleCheck are optional fields, not field-conditions. Union is present
       only when M2 exists and the supplied start, if any, is shared. That depends on the request's
       cycle_start, which a result-bundle condition cannot see. The command enforces P03.V5 and P03.V7.
- R-6  Identity.holds is present only when applicable is true. M2.base, M2.period and M2.cycle_units
       are present only when status is exists. M2.reason is present only when status is no-common-cycle.
"""

RULESET, COMPONENT, VERSION = "project03.io", "P03", "0.2.0"
U, NONE = "u", "—"
OPS = ["P03.OP.M1", "P03.OP.PERIOD", "P03.OP.M2", "P03.OP.CYCLE", "P03.OP.UNION"]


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
            row = _base("ColumnRule", table=name, column=col, rule_id=f"P03.R.{name}.{col}", position=pos,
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

    def condition(tab, col, when, values):
        p["conditions"].append(_base("ConditionRule", table=tab, column=col, when_column=when,
                                     when_values=list(values)))

    def relation(tab, rid, left, op, right):
        p["relations"].append(_base("RelationRule", table=tab, relation_id=rid, left=left, op=op, right=right))

    def tfield(bundle, field, tab, min_rows=1, max_rows=None, presence="required"):
        row = _base("BundleRule", bundle=bundle, field=field, field_kind="table", table=tab,
                    presence=presence, min_rows=min_rows)
        if max_rows is not None:
            row["max_rows"] = max_rows
        p["bundles"].append(row)

    def scalar(bundle, field, stype, unit, presence="required"):
        p["bundles"].append(_base("BundleRule", bundle=bundle, field=field, field_kind="scalar",
                                  scalar_type=stype, scalar_unit=unit, presence=presence))

    def command(name, request, result):
        p["commands"].append(_base("Command", command=name, component=COMPONENT, request_bundle=request,
                                   result_bundle=result))
        for bundle, role in ((request, "input"), (result, "output")):
            p["sections"].append(_base("SectionRule", bundle=bundle, owner=COMPONENT, operations=list(OPS),
                                       role=role, command=name))
        p["section_writers"].append(_base("SectionWriter", bundle=request, writer_id="fixture", kind="fixture"))
        p["section_writers"].append(_base("SectionWriter", bundle=result, writer_id=f"{COMPONENT}.{name}",
                                          kind="job", component=COMPONENT, command=name))

    table("Lattice", "P02.T.Lattice", "one row = one input lattice, copied or given", ["lattice_id"], [
        ("lattice_id", "ID", NONE), ("width", "WIDTH", U),
        ("offset", "RAT", U, {"constraints": ["S.C.nonneg"]})])
    table("M1", "P03.T.M1", "one row = the coarsest common uniform subdivision", ["lattice_id"], [
        ("lattice_id", "ID", NONE), ("width", "WIDTH", U),
        ("offset", "RAT", U, {"constraints": ["S.C.nonneg"]})])
    table("Period", "P03.T.Period", "one row = the common period of the widths", ["period_id"], [
        ("period_id", "ID", NONE), ("lcm", "WIDTH", U)])
    table("M2", "P03.T.M2", "one row = the shared cycle, or the report that there is none", ["m2_id"], [
        ("m2_id", "ID", NONE),
        ("status", "ENUM", NONE, {"enum": ["exists", "no-common-cycle"]}),
        ("base", "TIME", U, {"presence": "conditional"}),
        ("period", "WIDTH", U, {"presence": "conditional"}),
        ("cycle_units", "POS", "cols1", {"presence": "conditional"}),
        ("reason", "TEXT", NONE, {"presence": "conditional"})])
    table("RowUnits", "P03.T.RowUnits", "one row = one lattice's width in units of w1", ["lattice"], [
        ("lattice", "ENUM", NONE, {"enum": ["a", "b"]}), ("units", "POS", "cols1")])
    table("Identity", "P03.T.Identity", "one row = one named product or counting identity", ["identity"], [
        ("identity", "ENUM", NONE, {"enum": ["width-product", "m1-product", "coprime-units", "cycle-units"]}),
        ("applicable", "BOOL", NONE),
        ("holds", "BOOL", NONE, {"presence": "conditional"})])
    table("CycleCheck", "P03.T.CycleCheck", "one row = whether the supplied start lies on both lattices", ["check_id"], [
        ("check_id", "ID", NONE), ("cycle_start", "TIME", U),
        ("on_a", "BOOL", NONE), ("on_b", "BOOL", NONE),
        ("status", "ENUM", NONE, {"enum": ["shared", "not-shared"]})])
    table("Union", "P03.T.Union", "one row = the boundary union of one cycle", ["union_id"], [
        ("union_id", "ID", NONE), ("start", "TIME", U), ("chain_id", "ID", NONE), ("uniform", "BOOL", NONE)])
    table("Chain", "P01.T.Chain", "one row = the PROJECT-01 chain of the union", ["chain_id"], [
        ("chain_id", "ID", NONE), ("n", "POS", "unit(n)"),
        ("cuts", "LIST", "unit(n)", {"item": "NAT", "constraints": ["S.C.strictly-increasing"]})])

    fk("P03.F.Union.chain", "Union", ["chain_id"], "Chain", ["chain_id"])
    condition("M2", "base", "status", ["exists"])
    condition("M2", "period", "status", ["exists"])
    condition("M2", "cycle_units", "status", ["exists"])
    condition("M2", "reason", "status", ["no-common-cycle"])
    condition("Identity", "holds", "applicable", ["true"])
    relation("Lattice", "P03.RL.Lattice.offset", "offset", "lt", "width")
    relation("M1", "P03.RL.M1.offset", "offset", "lt", "width")

    tfield("MergeRequest", "lattices", "Lattice", min_rows=2, max_rows=2)
    scalar("MergeRequest", "lattice_a", "ID", NONE)
    scalar("MergeRequest", "lattice_b", "ID", NONE)
    scalar("MergeRequest", "cycle_start", "TIME", U, presence="optional")
    tfield("MergeResult", "m1", "M1", max_rows=1)
    tfield("MergeResult", "period", "Period", max_rows=1)
    tfield("MergeResult", "m2", "M2", max_rows=1)
    tfield("MergeResult", "row_units", "RowUnits", min_rows=2, max_rows=2)
    tfield("MergeResult", "identities", "Identity", min_rows=4, max_rows=4)
    tfield("MergeResult", "union", "Union", min_rows=0, max_rows=1, presence="optional")
    tfield("MergeResult", "chains", "Chain", min_rows=0, max_rows=1, presence="optional")
    tfield("MergeResult", "cycle_check", "CycleCheck", min_rows=0, max_rows=1, presence="optional")
    command("merge", "MergeRequest", "MergeResult")
    return p
