"""Positive fixtures for the rule checker (INFRA-03 S-2).

1. ``p01_rules()``: the PROJECT-01 rule set ``project01.io`` 1.0.0, transcribed
   by hand from README §G.5.1 (commands, tables A-C, bundles), with sections
   and writers per §G.4.4.12. Interpretations are listed in COMPLETION_RECORD.md.
2. ``routing_rules()``: two small test rule sets connected by edge ``I-T1``,
   whose pipeline has the shape of I-01 (§G.4.4.4): start, filter, expect,
   join, filter, expect, status, join, expect, then three maps.
3. Each builder returns ``(rules payload, reference payload)``. The reference is
   the approved architecture contract for the same components. It is **written
   separately**, as literal rows transcribed from README §G.5.1 (``P01_*`` tables
   below), and never derived from the rule builder, so that a passing check
   compares two independent transcriptions.

Every call returns fresh dictionaries, so a test may change them freely.
"""

U, N = "—", "unit(n)"
RULE_FIELDS = ("rulesets", "commands", "tables", "columns", "foreign_keys", "conditions", "relations",
               "field_conditions",
               "bundles", "sections", "section_writers", "edges", "edge_steps", "edge_maps")


def empty_rules():
    return {"type": "RuleDocument", **{k: [] for k in RULE_FIELDS}}


REFERENCE_FIELDS = ("scope", "tables", "columns", "foreign_keys", "conditions", "relations", "field_conditions",
                    "commands",
                    "bundle_fields", "operations")


def empty_reference():
    return {"type": "ArchitectureReference", **{k: [] for k in REFERENCE_FIELDS}}


class Builder:
    """Writes the rule rows of one rule set (one executable) into a shared payload."""

    def __init__(self, rules, ref, ruleset, component, prefix):
        self.p, self.ref, self.rs, self.comp, self.prefix = rules, ref, ruleset, component, prefix
        self.p["rulesets"].append({"type": "RuleSet", "ruleset_id": ruleset, "version": "1.0.0",
                                   "schema": ruleset, "schema_version": "1.0.0"})

    def _row(self, type_name, **cols):
        return {"type": type_name, "ruleset_id": self.rs, "version": "1.0.0", **cols}

    def table(self, name, arch, statement, key, columns):
        """columns: (name, column_type, unit, options); options: presence, item, enum, constraints."""
        self.p["tables"].append(self._row("TableRule", table=name, architecture_id=arch,
                                          row_statement=statement, key_columns=list(key),
                                          producers=["fixture", self.comp], consumers=[self.comp]))
        for pos, (col, ctype, unit, *rest) in enumerate(columns):
            opts = rest[0] if rest else {}
            row = self._row("ColumnRule", table=name, column=col, rule_id=f"{self.prefix}.R.{name}.{col}",
                            position=pos, column_type=ctype, unit=unit,
                            presence=opts.get("presence", "required"), is_key=col in key,
                            constraints=list(opts.get("constraints", ())))
            if "item" in opts:
                row["list_item_type"] = opts["item"]
            if "enum" in opts:
                row["enum_values"] = list(opts["enum"])
            self.p["columns"].append(row)

    def fk(self, fk_id, table, columns, target, target_columns, presence="required", scope="same-bundle"):
        self.p["foreign_keys"].append(self._row(
            "ForeignKeyRule", fk_id=fk_id, table=table, columns=list(columns), target_table=target,
            target_columns=list(target_columns), presence=presence, scope=scope))

    def condition(self, table, column, when_column, when_values):
        self.p["conditions"].append(self._row("ConditionRule", table=table, column=column,
                                              when_column=when_column, when_values=list(when_values)))

    def relation(self, table, relation_id, left, op, right):
        self.p["relations"].append(self._row("RelationRule", table=table, relation_id=relation_id,
                                             left=left, op=op, right=right))

    def table_field(self, bundle, field, table, presence="required", min_rows=1):
        self.p["bundles"].append(self._row("BundleRule", bundle=bundle, field=field, field_kind="table",
                                           table=table, presence=presence, min_rows=min_rows))

    def scalar_field(self, bundle, field, stype, unit, presence="required"):
        self.p["bundles"].append(self._row("BundleRule", bundle=bundle, field=field, field_kind="scalar",
                                           scalar_type=stype, scalar_unit=unit, presence=presence))

    def command(self, command, request, result, operations, input_writers=("fixture",)):
        self.p["commands"].append(self._row("Command", command=command, component=self.comp,
                                            request_bundle=request, result_bundle=result))
        for bundle, role in ((request, "input"), (result, "output")):
            self.p["sections"].append(self._row("SectionRule", bundle=bundle, owner=self.comp,
                                                operations=list(operations), role=role, command=command))
        for writer in input_writers:
            if writer == "fixture":
                self.p["section_writers"].append(self._row("SectionWriter", bundle=request,
                                                           writer_id="fixture", kind="fixture"))
            else:
                self.p["section_writers"].append(self._row("SectionWriter", bundle=request, writer_id=writer,
                                                           kind="edge", edge_id=writer))
        self.p["section_writers"].append(self._row("SectionWriter", bundle=result,
                                                   writer_id=f"{self.comp}.{command}", kind="job",
                                                   component=self.comp, command=command))


def p01_rules(count_table="Count"):
    """PROJECT-01 (README §G.5.1). The table P01.T.CountResult is named `Count` in the rule set,
    because the bundle of command `count` is also called CountResult (finding F-2)."""
    rules, ref = empty_rules(), empty_reference()
    b = Builder(rules, ref, "project01.io", "P01", "P01")
    b.table("Chain", "P01.T.Chain", "one row = one segmented chain", ["chain_id"], [
        ("chain_id", "ID", U), ("n", "POS", N),
        ("cuts", "LIST", N, {"item": "NAT", "constraints": ["S.C.strictly-increasing"]})])
    b.table("Composition", "P01.T.Composition", "one row = one composition (request only)", ["chain_id"], [
        ("chain_id", "ID", U), ("parts", "LIST", N, {"item": "POS", "constraints": ["S.C.nonempty-list"]})])
    b.table("Block", "P01.T.Block", "one row = one block of one chain", ["chain_id", "block_index"], [
        ("chain_id", "ID", U), ("block_index", "NAT", U), ("start", "NAT", N), ("length", "POS", N)])
    b.table("ChainProperties", "P01.T.ChainProperties", "one row = the properties of one chain", ["chain_id"], [
        ("chain_id", "ID", U), ("block_count", "POS", U), ("is_equal", "BOOL", U),
        ("block_length", "POS", N, {"presence": "conditional"}),
        ("composition", "LIST", N, {"item": "POS"})])
    b.table(count_table, "P01.T.CountResult", "one row = the counts for one n", ["n"], [
        ("n", "POS", N), ("partitions", "POS", U), ("equal_partitions", "POS", U)])
    b.table("ChainPair", "P01.T.ChainPair", "one row = one pair of chains (request)", ["pair_id"], [
        ("pair_id", "ID", U), ("a_chain_id", "ID", U), ("b_chain_id", "ID", U)])
    b.table("Refinement", "P01.T.Refinement", "one row = the refinement relation of one pair", ["pair_id"], [
        ("pair_id", "ID", U), ("a_refines_b", "BOOL", U), ("b_refines_a", "BOOL", U)])
    b.table("JoinMeet", "P01.T.JoinMeet", "one row = the join and meet of one pair", ["pair_id"], [
        ("pair_id", "ID", U), ("join_id", "ID", U), ("meet_id", "ID", U)])
    b.fk("P01.F.Block.chain", "Block", ["chain_id"], "Chain", ["chain_id"])
    b.fk("P01.F.ChainProperties.chain", "ChainProperties", ["chain_id"], "Chain", ["chain_id"])
    b.fk("P01.F.ChainPair.a", "ChainPair", ["a_chain_id"], "Chain", ["chain_id"])
    b.fk("P01.F.ChainPair.b", "ChainPair", ["b_chain_id"], "Chain", ["chain_id"])
    b.fk("P01.F.JoinMeet.join", "JoinMeet", ["join_id"], "Chain", ["chain_id"])
    b.fk("P01.F.JoinMeet.meet", "JoinMeet", ["meet_id"], "Chain", ["chain_id"])
    b.condition("ChainProperties", "block_length", "is_equal", ["true"])
    b.table_field("DescribeRequest", "chains", "Chain", presence="optional")
    b.table_field("DescribeRequest", "compositions", "Composition", presence="optional")
    for bundle in ("DescribeResult", "EqualPartitionsResult"):
        b.table_field(bundle, "chains", "Chain")
        b.table_field(bundle, "blocks", "Block")
        b.table_field(bundle, "properties", "ChainProperties")
    b.scalar_field("EqualPartitionsRequest", "n", "POS", N)
    b.scalar_field("EqualPartitionsRequest", "d", "POS", N, presence="optional")
    for bundle in ("RefineRequest", "JoinMeetRequest"):
        b.table_field(bundle, "chains", "Chain")
        b.table_field(bundle, "pairs", "ChainPair")
    b.table_field("RefineResult", "refinements", "Refinement")
    b.table_field("JoinMeetResult", "chains", "Chain")
    b.table_field("JoinMeetResult", "joinmeet", "JoinMeet")
    b.scalar_field("CountRequest", "n", "POS", N)
    b.table_field("CountResult", "counts", count_table)
    b.command("describe", "DescribeRequest", "DescribeResult", ["P01.OP.DESCRIBE"])
    b.command("equal-partitions", "EqualPartitionsRequest", "EqualPartitionsResult", ["P01.OP.EQUAL"])
    b.command("refine", "RefineRequest", "RefineResult", ["P01.OP.REFINE"])
    b.command("join-meet", "JoinMeetRequest", "JoinMeetResult", ["P01.OP.JOINMEET"])
    b.command("count", "CountRequest", "CountResult", ["P01.OP.COUNT"])
    return rules, p01_reference()


def routing_rules():
    """Producer T1 (command make) → edge I-T1 → consumer T2 (command use), shaped like I-01."""
    rules, ref = empty_rules(), empty_reference()
    t1 = Builder(rules, ref, "test.producer", "T1", "T1")
    t1.table("Row", "T1.T.Row", "one row = one row", ["row_id"], [
        ("row_id", "ID", U), ("phase", "ENUM", U, {"enum": ["A", "B"]})])
    t1.table("Fit", "T1.T.Fit", "one row = one fit of one row", ["fit_id"], [
        ("fit_id", "ID", U), ("row_id", "ID", U), ("mode", "ENUM", U, {"enum": ["G", "S"]}),
        ("status", "ENUM", U, {"enum": ["fitted", "unconstrained"]}), ("lattice_id", "ID", U)])
    t1.table("Lattice", "T1.T.Lattice", "one row = one lattice", ["lattice_id"], [
        ("lattice_id", "ID", U), ("width", "WIDTH", "u"), ("offset", "RAT", "u", {"constraints": ["S.C.nonneg"]})])
    t1.fk("T1.F.Fit.row", "Fit", ["row_id"], "Row", ["row_id"])
    t1.fk("T1.F.Fit.lattice", "Fit", ["lattice_id"], "Lattice", ["lattice_id"])
    t1.relation("Lattice", "T1.REL.offset", "offset", "lt", "width")
    t1.table_field("MakeRequest", "rows", "Row")
    t1.table_field("MakeResult", "rows", "Row")
    t1.table_field("MakeResult", "fits", "Fit")
    t1.table_field("MakeResult", "lattices", "Lattice")
    t1.command("make", "MakeRequest", "MakeResult", ["T1.OP.MAKE"])

    t2 = Builder(rules, ref, "test.consumer", "T2", "T2")
    t2.table("Lattice", "T2.T.Lattice", "one row = one lattice", ["lattice_id"], [
        ("lattice_id", "ID", U), ("width", "WIDTH", "u"), ("offset", "RAT", "u")])
    t2.table("Out", "T2.T.Out", "one row = one output", ["out_id"], [
        ("out_id", "ID", U), ("status", "ENUM", U, {"enum": ["ok", "none"]}),
        ("value", "RAT", "u", {"presence": "conditional"})])
    t2.condition("Out", "value", "status", ["ok"])
    t2.scalar_field("UseRequest", "lattice_a", "ID", U)
    t2.table_field("UseRequest", "lattices", "Lattice")
    t2.table_field("UseResult", "outs", "Out")
    t2.command("use", "UseRequest", "UseResult", ["T2.OP.USE"], input_writers=("I-T1",))

    rules["edges"].append({"type": "Edge", "edge_id": "I-T1", "from_ruleset": "test.producer",
                           "from_bundle": "MakeResult", "to_ruleset": "test.consumer", "to_bundle": "UseRequest"})

    def step(n, op, **cols):
        rules["edge_steps"].append({"type": "EdgeStep", "edge_id": "I-T1", "pipeline": "p", "step": n,
                                    "op": op, **cols})

    def text(v):
        return {"type": "Literal", "text": v}

    step(1, "start", table="Row")
    step(2, "filter", column="Row.phase", values=[text("A")])
    step(3, "expect", cardinality="exactly-one")
    step(4, "join", table="Fit", on_left=["Row.row_id"], on_right=["Fit.row_id"])
    step(5, "filter", column="Fit.mode", values=[text("G")])
    step(6, "expect", cardinality="exactly-one")
    step(7, "status", column="Fit.status", ok_values=[text("fitted")], blocked_values=[text("unconstrained")],
         scope="each")
    step(8, "join", table="Lattice", on_left=["Fit.lattice_id"], on_right=["Lattice.lattice_id"])
    step(9, "expect", cardinality="exactly-one")

    def emap(item, src, **cols):
        rules["edge_maps"].append({"type": "EdgeMap", "edge_id": "I-T1", "pipeline": "p", "item": item,
                                   "from": src, "role": "lattice_a", **cols})

    emap(1, "Lattice.lattice_id", to_kind="scalar", to_field="lattice_a")
    emap(2, "Lattice.width", to_kind="cell", to_table="Lattice", to_column="width", to_key="same-key")
    emap(3, "Lattice.offset", to_kind="cell", to_table="Lattice", to_column="offset", to_key="same-key")
    return rules, routing_reference()


def combined():
    """Both fixtures in one rule document: three rule sets, one reference."""
    rules, ref = p01_rules()
    r2, f2 = routing_rules()
    for k in RULE_FIELDS:
        rules[k] += r2[k]
    for k in REFERENCE_FIELDS:
        ref[k] += f2[k]
    return rules, ref


def rows(payload, field, /, **match):
    """All rows of a rule table matching the given column values."""
    return [r for r in payload[field] if all(r.get(k) == v for k, v in match.items())]


def one(payload, field, /, **match):
    found = rows(payload, field, **match)
    assert len(found) == 1, (field, match, len(found))
    return found[0]


# ====================================================================== approved references (literal rows)
# Transcribed from README §G.5.1 (PROJECT-01) independently of p01_rules(); the transcription was
# reviewed by ChatGPT (S-2 review, section 5). The column order of each tuple is given above it.

# (architecture_id, key_columns)
P01_TABLES = [
    ("P01.T.Chain", ["chain_id"]), ("P01.T.Composition", ["chain_id"]),
    ("P01.T.Block", ["chain_id", "block_index"]), ("P01.T.ChainProperties", ["chain_id"]),
    ("P01.T.CountResult", ["n"]), ("P01.T.ChainPair", ["pair_id"]), ("P01.T.Refinement", ["pair_id"]),
    ("P01.T.JoinMeet", ["pair_id"]),
]
# (architecture_id, column, column_type, list_item_type, unit, presence, enum_values, constraints)
P01_COLUMNS = [
    ("P01.T.Chain", "chain_id", "ID", None, U, "required", None, []),
    ("P01.T.Chain", "n", "POS", None, N, "required", None, []),
    ("P01.T.Chain", "cuts", "LIST", "NAT", N, "required", None, ["S.C.strictly-increasing"]),
    ("P01.T.Composition", "chain_id", "ID", None, U, "required", None, []),
    ("P01.T.Composition", "parts", "LIST", "POS", N, "required", None, ["S.C.nonempty-list"]),
    ("P01.T.Block", "chain_id", "ID", None, U, "required", None, []),
    ("P01.T.Block", "block_index", "NAT", None, U, "required", None, []),
    ("P01.T.Block", "start", "NAT", None, N, "required", None, []),
    ("P01.T.Block", "length", "POS", None, N, "required", None, []),
    ("P01.T.ChainProperties", "chain_id", "ID", None, U, "required", None, []),
    ("P01.T.ChainProperties", "block_count", "POS", None, U, "required", None, []),
    ("P01.T.ChainProperties", "is_equal", "BOOL", None, U, "required", None, []),
    ("P01.T.ChainProperties", "block_length", "POS", None, N, "conditional", None, []),
    ("P01.T.ChainProperties", "composition", "LIST", "POS", N, "required", None, []),
    ("P01.T.CountResult", "n", "POS", None, N, "required", None, []),
    ("P01.T.CountResult", "partitions", "POS", None, U, "required", None, []),
    ("P01.T.CountResult", "equal_partitions", "POS", None, U, "required", None, []),
    ("P01.T.ChainPair", "pair_id", "ID", None, U, "required", None, []),
    ("P01.T.ChainPair", "a_chain_id", "ID", None, U, "required", None, []),
    ("P01.T.ChainPair", "b_chain_id", "ID", None, U, "required", None, []),
    ("P01.T.Refinement", "pair_id", "ID", None, U, "required", None, []),
    ("P01.T.Refinement", "a_refines_b", "BOOL", None, U, "required", None, []),
    ("P01.T.Refinement", "b_refines_a", "BOOL", None, U, "required", None, []),
    ("P01.T.JoinMeet", "pair_id", "ID", None, U, "required", None, []),
    ("P01.T.JoinMeet", "join_id", "ID", None, U, "required", None, []),
    ("P01.T.JoinMeet", "meet_id", "ID", None, U, "required", None, []),
]
# (fk_id, architecture_id, columns, target_architecture_id, target_columns); all required, same-bundle
P01_FKS = [
    ("P01.AF.Block.chain", "P01.T.Block", ["chain_id"], "P01.T.Chain", ["chain_id"]),
    ("P01.AF.ChainProperties.chain", "P01.T.ChainProperties", ["chain_id"], "P01.T.Chain", ["chain_id"]),
    ("P01.AF.ChainPair.a", "P01.T.ChainPair", ["a_chain_id"], "P01.T.Chain", ["chain_id"]),
    ("P01.AF.ChainPair.b", "P01.T.ChainPair", ["b_chain_id"], "P01.T.Chain", ["chain_id"]),
    ("P01.AF.JoinMeet.join", "P01.T.JoinMeet", ["join_id"], "P01.T.Chain", ["chain_id"]),
    ("P01.AF.JoinMeet.meet", "P01.T.JoinMeet", ["meet_id"], "P01.T.Chain", ["chain_id"]),
]
# (architecture_id, column, when_column, when_values)
P01_CONDITIONS = [("P01.T.ChainProperties", "block_length", "is_equal", ["true"])]
# (command, request_bundle, result_bundle, operations)
P01_COMMANDS = [
    ("describe", "DescribeRequest", "DescribeResult", ["P01.OP.DESCRIBE"]),
    ("equal-partitions", "EqualPartitionsRequest", "EqualPartitionsResult", ["P01.OP.EQUAL"]),
    ("refine", "RefineRequest", "RefineResult", ["P01.OP.REFINE"]),
    ("join-meet", "JoinMeetRequest", "JoinMeetResult", ["P01.OP.JOINMEET"]),
    ("count", "CountRequest", "CountResult", ["P01.OP.COUNT"]),
]
# table fields: (bundle, field, architecture_id, presence, min_rows)
P01_TABLE_FIELDS = [
    ("DescribeRequest", "chains", "P01.T.Chain", "optional", 1),
    ("DescribeRequest", "compositions", "P01.T.Composition", "optional", 1),
    ("DescribeResult", "chains", "P01.T.Chain", "required", 1),
    ("DescribeResult", "blocks", "P01.T.Block", "required", 1),
    ("DescribeResult", "properties", "P01.T.ChainProperties", "required", 1),
    ("EqualPartitionsResult", "chains", "P01.T.Chain", "required", 1),
    ("EqualPartitionsResult", "blocks", "P01.T.Block", "required", 1),
    ("EqualPartitionsResult", "properties", "P01.T.ChainProperties", "required", 1),
    ("RefineRequest", "chains", "P01.T.Chain", "required", 1),
    ("RefineRequest", "pairs", "P01.T.ChainPair", "required", 1),
    ("RefineResult", "refinements", "P01.T.Refinement", "required", 1),
    ("JoinMeetRequest", "chains", "P01.T.Chain", "required", 1),
    ("JoinMeetRequest", "pairs", "P01.T.ChainPair", "required", 1),
    ("JoinMeetResult", "chains", "P01.T.Chain", "required", 1),
    ("JoinMeetResult", "joinmeet", "P01.T.JoinMeet", "required", 1),
    ("CountResult", "counts", "P01.T.CountResult", "required", 1),
]
# scalar fields: (bundle, field, scalar_type, scalar_unit, presence)
P01_SCALAR_FIELDS = [
    ("EqualPartitionsRequest", "n", "POS", N, "required"),
    ("EqualPartitionsRequest", "d", "POS", N, "optional"),
    ("CountRequest", "n", "POS", N, "required"),
]

# The routing test architecture (components T1 and T2), in the same form.
T1_TABLES = [("T1.T.Row", ["row_id"]), ("T1.T.Fit", ["fit_id"]), ("T1.T.Lattice", ["lattice_id"])]
T2_TABLES = [("T2.T.Lattice", ["lattice_id"]), ("T2.T.Out", ["out_id"])]
T1_COLUMNS = [
    ("T1.T.Row", "row_id", "ID", None, U, "required", None, []),
    ("T1.T.Row", "phase", "ENUM", None, U, "required", ["A", "B"], []),
    ("T1.T.Fit", "fit_id", "ID", None, U, "required", None, []),
    ("T1.T.Fit", "row_id", "ID", None, U, "required", None, []),
    ("T1.T.Fit", "mode", "ENUM", None, U, "required", ["G", "S"], []),
    ("T1.T.Fit", "status", "ENUM", None, U, "required", ["fitted", "unconstrained"], []),
    ("T1.T.Fit", "lattice_id", "ID", None, U, "required", None, []),
    ("T1.T.Lattice", "lattice_id", "ID", None, U, "required", None, []),
    ("T1.T.Lattice", "width", "WIDTH", None, "u", "required", None, []),
    ("T1.T.Lattice", "offset", "RAT", None, "u", "required", None, ["S.C.nonneg"]),
]
T2_COLUMNS = [
    ("T2.T.Lattice", "lattice_id", "ID", None, U, "required", None, []),
    ("T2.T.Lattice", "width", "WIDTH", None, "u", "required", None, []),
    ("T2.T.Lattice", "offset", "RAT", None, "u", "required", None, []),
    ("T2.T.Out", "out_id", "ID", None, U, "required", None, []),
    ("T2.T.Out", "status", "ENUM", None, U, "required", ["ok", "none"], []),
    ("T2.T.Out", "value", "RAT", None, "u", "conditional", None, []),
]


def _ref_rows(ref, component, ruleset, tables=(), columns=(), fks=(), conditions=(), relations=(),
              commands=(), table_fields=(), scalar_fields=()):
    """Append the literal rows of one component's approved contract to a reference payload."""
    for aid, key in tables:
        ref["tables"].append({"type": "ArchTable", "architecture_id": aid, "key_columns": list(key)})
    for aid, col, ctype, item, unit, presence, enum, constraints in columns:
        row = {"type": "ArchColumn", "architecture_id": aid, "column": col, "column_type": ctype, "unit": unit,
               "presence": presence, "constraints": list(constraints)}
        if item:
            row["list_item_type"] = item
        if enum:
            row["enum_values"] = list(enum)
        ref["columns"].append(row)
    for fk_id, aid, cols, target, tcols in fks:
        ref["foreign_keys"].append({"type": "ArchForeignKey", "fk_id": fk_id, "architecture_id": aid,
                                    "columns": list(cols), "target_architecture_id": target,
                                    "target_columns": list(tcols), "presence": "required", "scope": "same-bundle"})
    for aid, col, when, values in conditions:
        ref["conditions"].append({"type": "ArchCondition", "architecture_id": aid, "column": col,
                                  "when_column": when, "when_values": list(values)})
    for aid, rel_id, left, op, right in relations:
        ref["relations"].append({"type": "ArchRelation", "architecture_id": aid, "relation_id": rel_id,
                                 "left": left, "op": op, "right": right})
    for command, request, result, operations in commands:
        ref["scope"].append({"type": "ArchScope", "component": component, "command": command, "ruleset_id": ruleset})
        ref["commands"].append({"type": "ArchCommand", "component": component, "command": command,
                                "request_bundle": request, "result_bundle": result})
        for op in operations:
            ref["operations"].append({"type": "ArchOperation", "component": component, "command": command,
                                      "operation_id": op})
    for bundle, field, aid, presence, min_rows in table_fields:
        ref["bundle_fields"].append({"type": "ArchBundleField", "component": component, "bundle": bundle,
                                     "field": field, "field_kind": "table", "architecture_id": aid,
                                     "presence": presence, "min_rows": min_rows})
    for bundle, field, stype, unit, presence in scalar_fields:
        ref["bundle_fields"].append({"type": "ArchBundleField", "component": component, "bundle": bundle,
                                     "field": field, "field_kind": "scalar", "scalar_type": stype,
                                     "scalar_unit": unit, "presence": presence})


def p01_reference():
    """The approved PROJECT-01 contract, with all five commands in scope."""
    ref = empty_reference()
    _ref_rows(ref, "P01", "project01.io", P01_TABLES, P01_COLUMNS, P01_FKS, P01_CONDITIONS, (), P01_COMMANDS,
              P01_TABLE_FIELDS, P01_SCALAR_FIELDS)
    return ref


def routing_reference():
    """The approved contract of the routing test architecture (T1 make, T2 use)."""
    ref = empty_reference()
    _ref_rows(ref, "T1", "test.producer", T1_TABLES, T1_COLUMNS,
              fks=[("T1.AF.Fit.row", "T1.T.Fit", ["row_id"], "T1.T.Row", ["row_id"]),
                   ("T1.AF.Fit.lattice", "T1.T.Fit", ["lattice_id"], "T1.T.Lattice", ["lattice_id"])],
              relations=[("T1.T.Lattice", "T1.AR.offset", "offset", "lt", "width")],
              commands=[("make", "MakeRequest", "MakeResult", ["T1.OP.MAKE"])],
              table_fields=[("MakeRequest", "rows", "T1.T.Row", "required", 1),
                            ("MakeResult", "rows", "T1.T.Row", "required", 1),
                            ("MakeResult", "fits", "T1.T.Fit", "required", 1),
                            ("MakeResult", "lattices", "T1.T.Lattice", "required", 1)])
    _ref_rows(ref, "T2", "test.consumer", T2_TABLES, T2_COLUMNS,
              conditions=[("T2.T.Out", "value", "status", ["ok"])],
              commands=[("use", "UseRequest", "UseResult", ["T2.OP.USE"])],
              table_fields=[("UseRequest", "lattices", "T2.T.Lattice", "required", 1),
                            ("UseResult", "outs", "T2.T.Out", "required", 1)],
              scalar_fields=[("UseRequest", "lattice_a", "ID", U, "required")])
    return ref


def p01_count_only():
    """Correctly scoped partial development: only PROJECT-01's `count` is built so far.

    The rules contain only what `count` needs. The reference is the full approved
    P01 contract, with its scope narrowed to (P01, count)."""
    rules, ref = p01_rules()
    keep = {"CountRequest", "CountResult"}
    rules["commands"] = [c for c in rules["commands"] if c["command"] == "count"]
    rules["bundles"] = [b for b in rules["bundles"] if b["bundle"] in keep]
    rules["sections"] = [s for s in rules["sections"] if s["bundle"] in keep]
    rules["section_writers"] = [w for w in rules["section_writers"] if w["bundle"] in keep]
    rules["tables"] = [t for t in rules["tables"] if t["table"] == "Count"]
    rules["columns"] = [c for c in rules["columns"] if c["table"] == "Count"]
    rules["foreign_keys"], rules["conditions"] = [], []
    ref["scope"] = [s for s in ref["scope"] if s["command"] == "count"]
    return rules, ref
