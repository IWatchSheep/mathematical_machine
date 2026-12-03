"""The PROJECT-06 production rule document `project06.io` 0.2.0, transcribed from README §G.5.6.

Written as rule rows. The architecture reference is transcribed separately, as literal rows, in
reference_source.py, so S.OP.CHECK compares two independent transcriptions.

Readings, where §G.5.6 does not name a rule-language detail:
- R-1  The (C:) clause on PairCheck is a fact about other Integer rows. A condition in this
      rule language is a same-row BOOL or ENUM controller. `cycle_count_supplied` records that
      fact. It is true only when exactly one supplied integer has the product and the role
      cycle-count. The two conditional columns are present exactly then. Zero matches and two
      matches are both false, and neither chooses an integer id.
- R-2  `pairs` may be omitted. An omitted list is no pairs. `prime_powers` may be empty:
      the unit has no prime power. `pair_checks` may be empty.
- R-3  A SourceRef on a request integer is copied onto the rows derived from that integer.
      Its source identity is not rewritten. PROJECT-03 and PROJECT-04 roles stay the roles
      that were supplied.
- R-4  `class` is the spec column. unit, prime and composite are exclusive. omega is NAT
      because the unit has omega 0.
- R-5  A field name starts with a lowercase letter. The spec columns `J` and `B` are the fields
      `j` and `b`. `j * c` is the integer, and `b` is 2^omega.
"""

RULESET, COMPONENT, VERSION = "project06.io", "P06", "0.2.0"
U, NONE = "u", "—"
ROLES = ["terminal-count", "cycle-count", "row-units", "other"]
CLASSES = ["unit", "prime", "composite"]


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
            row = _base("ColumnRule", table=name, column=col, rule_id=f"P06.R.{name}.{col}", position=pos,
                        column_type=ctype, unit=unit, presence=opts.get("presence", "required"), is_key=col in key,
                        constraints=list(opts.get("constraints", ())))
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

    table("Integer", "P06.T.Integer", "one row = one positive integer and the role that keeps it distinct",
          ["integer_id"], [
              ("integer_id", "ID", NONE), ("value", "POS", NONE),
              ("role", "ENUM", NONE, {"enum": ROLES})])
    table("RowPair", "P06.T.RowPair", "one row = one requested pair of integer ids", ["pair_id"], [
        ("pair_id", "ID", NONE), ("m_id", "ID", NONE), ("n_id", "ID", NONE)])
    table("Divisor", "P06.T.Divisor", "one row = one positive divisor", ["integer_id", "d"], [
        ("integer_id", "ID", NONE), ("d", "POS", NONE)])
    table("PrimePower", "P06.T.PrimePower", "one row = one prime power; the unit has none",
          ["integer_id", "p"], [
              ("integer_id", "ID", NONE), ("p", "POS", NONE), ("exponent", "POS", NONE)])
    table("Class", "P06.T.Class", "one row = the class, tau, omega, B and the squarefree test", ["integer_id"], [
        ("integer_id", "ID", NONE),
        ("class", "ENUM", NONE, {"enum": CLASSES}),
        ("tau", "POS", NONE), ("omega", "NAT", NONE), ("b", "POS", NONE), ("squarefree", "BOOL", NONE)])
    table("FactorPair", "P06.T.FactorPair", "one row = one ordered factor pair", ["integer_id", "a"], [
        ("integer_id", "ID", NONE), ("a", "POS", NONE), ("b", "POS", NONE)])
    table("CoprimePair", "P06.T.CoprimePair", "one row = one ordered coprime factor pair", ["integer_id", "a"], [
        ("integer_id", "ID", NONE), ("a", "POS", NONE), ("b", "POS", NONE)])
    table("SquareFactor", "P06.T.SquareFactor", "one row = one square-factor triple (d, u, v)",
          ["integer_id", "d", "u"], [
              ("integer_id", "ID", NONE), ("d", "POS", NONE), ("u", "POS", NONE), ("v", "POS", NONE)])
    table("AffineStructure", "P06.T.AffineStructure", "one row = one affine structure (J, c)",
          ["integer_id", "j"], [
              ("integer_id", "ID", NONE), ("j", "POS", NONE), ("c", "POS", NONE)])
    table("PairCheck", "P06.T.PairCheck",
          "one row = one pair check; the cycle-count fields are present only when exactly one cycle-count matches",
          ["pair_id"], [
              ("pair_id", "ID", NONE), ("m_id", "ID", NONE), ("n_id", "ID", NONE),
              ("coprime", "BOOL", NONE), ("product", "POS", NONE),
              ("cycle_count_supplied", "BOOL", NONE),
              ("product_integer_id", "ID", NONE, {"presence": "conditional"}),
              ("is_coprime_pair_of_product", "BOOL", NONE, {"presence": "conditional"})])

    fk("P06.F.RowPair.m", "RowPair", ["m_id"], "Integer", ["integer_id"])
    fk("P06.F.RowPair.n", "RowPair", ["n_id"], "Integer", ["integer_id"])
    fk("P06.F.Divisor.integer", "Divisor", ["integer_id"], "Integer", ["integer_id"])
    fk("P06.F.PrimePower.integer", "PrimePower", ["integer_id"], "Integer", ["integer_id"])
    fk("P06.F.Class.integer", "Class", ["integer_id"], "Integer", ["integer_id"])
    fk("P06.F.FactorPair.integer", "FactorPair", ["integer_id"], "Integer", ["integer_id"])
    fk("P06.F.CoprimePair.integer", "CoprimePair", ["integer_id"], "Integer", ["integer_id"])
    fk("P06.F.SquareFactor.integer", "SquareFactor", ["integer_id"], "Integer", ["integer_id"])
    fk("P06.F.AffineStructure.integer", "AffineStructure", ["integer_id"], "Integer", ["integer_id"])
    fk("P06.F.PairCheck.m", "PairCheck", ["m_id"], "Integer", ["integer_id"])
    fk("P06.F.PairCheck.n", "PairCheck", ["n_id"], "Integer", ["integer_id"])
    fk("P06.F.PairCheck.product", "PairCheck", ["product_integer_id"], "Integer", ["integer_id"],
       presence="optional")
    condition("PairCheck", "product_integer_id", "cycle_count_supplied", ["true"])
    condition("PairCheck", "is_coprime_pair_of_product", "cycle_count_supplied", ["true"])

    tfield("ArithmeticRequest", "integers", "Integer")
    tfield("ArithmeticRequest", "pairs", "RowPair", min_rows=0, presence="optional")
    tfield("ArithmeticResult", "integers", "Integer")
    tfield("ArithmeticResult", "divisors", "Divisor")
    tfield("ArithmeticResult", "prime_powers", "PrimePower", min_rows=0)
    tfield("ArithmeticResult", "classes", "Class")
    tfield("ArithmeticResult", "factor_pairs", "FactorPair")
    tfield("ArithmeticResult", "coprime_pairs", "CoprimePair")
    tfield("ArithmeticResult", "square_factors", "SquareFactor")
    tfield("ArithmeticResult", "affine_structures", "AffineStructure")
    tfield("ArithmeticResult", "pair_checks", "PairCheck", min_rows=0)
    command("arithmetic", "ArithmeticRequest", "ArithmeticResult", ["P06.OP.ARITHMETIC"])
    return p
