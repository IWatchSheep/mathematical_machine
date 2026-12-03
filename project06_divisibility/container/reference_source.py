"""The PROJECT-06 architecture reference, as literal rows transcribed from README §G.5.6.

Written separately from rules_source.py and never derived from it. The readings R-1 through R-5 are
recorded in rules_source.py; this file states their outcome as rows.
"""

N = "—"
COMPONENT, RULESET = "P06", "project06.io"
ROLES = ["terminal-count", "cycle-count", "row-units", "other"]
CLASSES = ["unit", "prime", "composite"]

TABLES = [
    ("P06.T.Integer", ["integer_id"]),
    ("P06.T.RowPair", ["pair_id"]),
    ("P06.T.Divisor", ["integer_id", "d"]),
    ("P06.T.PrimePower", ["integer_id", "p"]),
    ("P06.T.Class", ["integer_id"]),
    ("P06.T.FactorPair", ["integer_id", "a"]),
    ("P06.T.CoprimePair", ["integer_id", "a"]),
    ("P06.T.SquareFactor", ["integer_id", "d", "u"]),
    ("P06.T.AffineStructure", ["integer_id", "j"]),
    ("P06.T.PairCheck", ["pair_id"]),
]

COLUMNS = [
    ("P06.T.Integer", "integer_id", "ID", N, "required", None),
    ("P06.T.Integer", "value", "POS", N, "required", None),
    ("P06.T.Integer", "role", "ENUM", N, "required", ROLES),
    ("P06.T.RowPair", "pair_id", "ID", N, "required", None),
    ("P06.T.RowPair", "m_id", "ID", N, "required", None),
    ("P06.T.RowPair", "n_id", "ID", N, "required", None),
    ("P06.T.Divisor", "integer_id", "ID", N, "required", None),
    ("P06.T.Divisor", "d", "POS", N, "required", None),
    ("P06.T.PrimePower", "integer_id", "ID", N, "required", None),
    ("P06.T.PrimePower", "p", "POS", N, "required", None),
    ("P06.T.PrimePower", "exponent", "POS", N, "required", None),
    ("P06.T.Class", "integer_id", "ID", N, "required", None),
    ("P06.T.Class", "class", "ENUM", N, "required", CLASSES),
    ("P06.T.Class", "tau", "POS", N, "required", None),
    ("P06.T.Class", "omega", "NAT", N, "required", None),
    ("P06.T.Class", "b", "POS", N, "required", None),
    ("P06.T.Class", "squarefree", "BOOL", N, "required", None),
    ("P06.T.FactorPair", "integer_id", "ID", N, "required", None),
    ("P06.T.FactorPair", "a", "POS", N, "required", None),
    ("P06.T.FactorPair", "b", "POS", N, "required", None),
    ("P06.T.CoprimePair", "integer_id", "ID", N, "required", None),
    ("P06.T.CoprimePair", "a", "POS", N, "required", None),
    ("P06.T.CoprimePair", "b", "POS", N, "required", None),
    ("P06.T.SquareFactor", "integer_id", "ID", N, "required", None),
    ("P06.T.SquareFactor", "d", "POS", N, "required", None),
    ("P06.T.SquareFactor", "u", "POS", N, "required", None),
    ("P06.T.SquareFactor", "v", "POS", N, "required", None),
    ("P06.T.AffineStructure", "integer_id", "ID", N, "required", None),
    ("P06.T.AffineStructure", "j", "POS", N, "required", None),
    ("P06.T.AffineStructure", "c", "POS", N, "required", None),
    ("P06.T.PairCheck", "pair_id", "ID", N, "required", None),
    ("P06.T.PairCheck", "m_id", "ID", N, "required", None),
    ("P06.T.PairCheck", "n_id", "ID", N, "required", None),
    ("P06.T.PairCheck", "coprime", "BOOL", N, "required", None),
    ("P06.T.PairCheck", "product", "POS", N, "required", None),
    ("P06.T.PairCheck", "cycle_count_supplied", "BOOL", N, "required", None),
    ("P06.T.PairCheck", "product_integer_id", "ID", N, "conditional", None),
    ("P06.T.PairCheck", "is_coprime_pair_of_product", "BOOL", N, "conditional", None),
]

FOREIGN_KEYS = [
    ("P06.AF.RowPair.m", "P06.T.RowPair", ["m_id"], "P06.T.Integer", ["integer_id"], "required"),
    ("P06.AF.RowPair.n", "P06.T.RowPair", ["n_id"], "P06.T.Integer", ["integer_id"], "required"),
    ("P06.AF.Divisor.integer", "P06.T.Divisor", ["integer_id"], "P06.T.Integer", ["integer_id"], "required"),
    ("P06.AF.PrimePower.integer", "P06.T.PrimePower", ["integer_id"], "P06.T.Integer", ["integer_id"], "required"),
    ("P06.AF.Class.integer", "P06.T.Class", ["integer_id"], "P06.T.Integer", ["integer_id"], "required"),
    ("P06.AF.FactorPair.integer", "P06.T.FactorPair", ["integer_id"], "P06.T.Integer", ["integer_id"], "required"),
    ("P06.AF.CoprimePair.integer", "P06.T.CoprimePair", ["integer_id"], "P06.T.Integer", ["integer_id"], "required"),
    ("P06.AF.SquareFactor.integer", "P06.T.SquareFactor", ["integer_id"], "P06.T.Integer", ["integer_id"], "required"),
    ("P06.AF.AffineStructure.integer", "P06.T.AffineStructure", ["integer_id"], "P06.T.Integer", ["integer_id"], "required"),
    ("P06.AF.PairCheck.m", "P06.T.PairCheck", ["m_id"], "P06.T.Integer", ["integer_id"], "required"),
    ("P06.AF.PairCheck.n", "P06.T.PairCheck", ["n_id"], "P06.T.Integer", ["integer_id"], "required"),
    ("P06.AF.PairCheck.product", "P06.T.PairCheck", ["product_integer_id"], "P06.T.Integer", ["integer_id"], "optional"),
]

CONDITIONS = [
    ("P06.T.PairCheck", "product_integer_id", "cycle_count_supplied", ["true"]),
    ("P06.T.PairCheck", "is_coprime_pair_of_product", "cycle_count_supplied", ["true"]),
]

COMMANDS = [
    ("arithmetic", "ArithmeticRequest", "ArithmeticResult", ["P06.OP.ARITHMETIC"]),
]

TABLE_FIELDS = [
    ("ArithmeticRequest", "integers", "P06.T.Integer", "required", 1, None),
    ("ArithmeticRequest", "pairs", "P06.T.RowPair", "optional", 0, None),
    ("ArithmeticResult", "integers", "P06.T.Integer", "required", 1, None),
    ("ArithmeticResult", "divisors", "P06.T.Divisor", "required", 1, None),
    ("ArithmeticResult", "prime_powers", "P06.T.PrimePower", "required", 0, None),
    ("ArithmeticResult", "classes", "P06.T.Class", "required", 1, None),
    ("ArithmeticResult", "factor_pairs", "P06.T.FactorPair", "required", 1, None),
    ("ArithmeticResult", "coprime_pairs", "P06.T.CoprimePair", "required", 1, None),
    ("ArithmeticResult", "square_factors", "P06.T.SquareFactor", "required", 1, None),
    ("ArithmeticResult", "affine_structures", "P06.T.AffineStructure", "required", 1, None),
    ("ArithmeticResult", "pair_checks", "P06.T.PairCheck", "required", 0, None),
]


def build():
    ref = {"type": "ArchitectureReference", "scope": [], "tables": [], "columns": [], "foreign_keys": [],
           "conditions": [], "relations": [], "field_conditions": [], "commands": [], "bundle_fields": [],
           "operations": []}
    for aid, key in TABLES:
        ref["tables"].append({"type": "ArchTable", "architecture_id": aid, "key_columns": list(key)})
    for aid, col, ctype, unit, presence, enum in COLUMNS:
        row = {"type": "ArchColumn", "architecture_id": aid, "column": col, "column_type": ctype, "unit": unit,
               "presence": presence, "constraints": []}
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
    return ref
