"""INFRA-03 S-3: the schema generator (README §G.4.4.5 S.OP.GENERATE, S.V8).

The expected kinds are written here independently (TYPE_KIND), from README §G.1.2,
not taken from the generator. The property test (S.V8) generates random valid
payloads from the rule rows, then breaks one field at a time.
"""

import random
import unittest
from fractions import Fraction as F

from machine_exchange import BOOLEAN, INTEGER, RATIONAL, STRING, ListOf, Obj, SchemaError
from machine_sorter.generator import GenerationError, generate
from machine_sorter.tests import fixtures as fx
from machine_sorter.tests import sort_fixtures as sf

# README §G.1.2: the wire form of each type
TYPE_KIND = {"ID": "STRING", "RUN": "STRING", "SHA": "STRING", "VER": "STRING", "ENUM": "STRING", "TEXT": "STRING",
             "NAT": "INTEGER", "POS": "INTEGER", "INT": "INTEGER", "RAT": "RATIONAL", "TIME": "RATIONAL",
             "WIDTH": "RATIONAL", "HEIGHT": "RATIONAL", "BOOL": "BOOLEAN"}
NAMES = {id(INTEGER): "INTEGER", id(RATIONAL): "RATIONAL", id(STRING): "STRING", id(BOOLEAN): "BOOLEAN"}


def describe(kind):
    if isinstance(kind, ListOf):
        return f"ListOf({describe(kind.item)})"
    if isinstance(kind, Obj):
        return "Obj(" + ",".join(sorted(kind.type_names)) + ")"
    return NAMES[id(kind)]


def expected_kind(column_type, item=None):
    if column_type == "KEY":                           # §G.1.2: KEY = LIST⟨KeyPart⟩
        return "ListOf(Obj(KeyPart))"
    return f"ListOf({TYPE_KIND[item]})" if column_type == "LIST" else TYPE_KIND[column_type]


RULE_SETS = [(fx.p01_rules()[0], "project01.io")] + [(sf.example_rules()[0], r) for r in
                                                     ("test.fitting", "test.merge", "test.journey", "test.terminal",
                                                      "test.keys", "test.optional", "test.links")]


class Preservation(unittest.TestCase):
    def test_identity_and_types(self):
        for rules, rs in RULE_SETS:
            with self.subTest(rs):
                schema = generate(rules, rs)
                row = fx.one(rules, "rulesets", ruleset_id=rs)
                self.assertEqual(schema.schema, (row["schema"], row["schema_version"]))
                tables = {t["table"] for t in rules["tables"] if t["ruleset_id"] == rs}
                bundles = {b["bundle"] for b in rules["bundles"] if b["ruleset_id"] == rs}
                self.assertEqual(schema.registry.type_names, tables | bundles | {"KeyPart", "SourceRef"})

    def test_every_column_is_a_field_with_its_kind_and_presence(self):
        for rules, rs in RULE_SETS:
            schema = generate(rules, rs)
            for c in (c for c in rules["columns"] if c["ruleset_id"] == rs):
                with self.subTest(rs=rs, column=f"{c['table']}.{c['column']}"):
                    field = schema.registry._schemas[c["table"]].fields[c["column"]]
                    self.assertEqual(describe(field.kind), expected_kind(c["column_type"], c.get("list_item_type")))
                    self.assertEqual(field.required, c["presence"] == "required")
                    spec = schema.tables[c["table"]].columns[c["column"]]
                    self.assertEqual(list(spec.rule.enum_values), c.get("enum_values", []))
                    self.assertEqual(list(spec.rule.constraints), c["constraints"])
                    self.assertEqual(spec.rule.unit, c["unit"])
            for t in (t for t in rules["tables"] if t["ruleset_id"] == rs):
                fields = set(schema.registry._schemas[t["table"]].fields)
                self.assertEqual(fields, {c["column"] for c in rules["columns"]
                                          if c["ruleset_id"] == rs and c["table"] == t["table"]})

    def test_every_bundle_field_and_only_those(self):
        for rules, rs in RULE_SETS:
            schema = generate(rules, rs)
            for bundle in {b["bundle"] for b in rules["bundles"] if b["ruleset_id"] == rs}:
                with self.subTest(rs=rs, bundle=bundle):
                    rows = [b for b in rules["bundles"] if b["ruleset_id"] == rs and b["bundle"] == bundle]
                    fields = schema.registry._schemas[bundle].fields
                    self.assertEqual(set(fields), {b["field"] for b in rows} | {"sources"})
                    self.assertFalse(fields["sources"].required)
                    self.assertEqual(describe(fields["sources"].kind), "ListOf(Obj(SourceRef))")
                    for b in rows:
                        f = fields[b["field"]]
                        self.assertEqual(f.required, b["presence"] == "required")
                        if b["field_kind"] == "table":
                            self.assertEqual(describe(f.kind), f"ListOf(Obj({b['table']}))")
                        else:
                            self.assertEqual(describe(f.kind),
                                             expected_kind(b["scalar_type"], b.get("scalar_list_item_type")))

    def test_schemas_follow_the_rows_and_nothing_else(self):
        rules, _ = fx.p01_rules()
        col = fx.one(rules, "columns", table="Count", column="partitions")
        col["column"] = "total"
        schema = generate(rules, "project01.io")
        self.assertIn("total", schema.registry._schemas["Count"].fields)
        self.assertNotIn("partitions", schema.registry._schemas["Count"].fields)

    def test_generation_errors(self):
        for change in ("table", "field", "bool-key"):
            rules, _ = fx.p01_rules()
            if change == "table":
                for row in rules["tables"] + rules["columns"] + rules["bundles"]:
                    if row.get("table") == "Count":
                        row["table"] = "SourceRef"
            elif change == "field":
                fx.one(rules, "bundles", bundle="CountResult", field="counts")["field"] = "sources"
            else:
                fx.one(rules, "columns", table="Refinement", column="pair_id")["column_type"] = "BOOL"
            with self.subTest(change), self.assertRaises(GenerationError):
                generate(rules, "project01.io")
        with self.assertRaises(GenerationError):
            generate(fx.p01_rules()[0], "project02.io")


# ================================================================ S.V8 property test
def random_value(rule, rnd, column_type=None):
    t = column_type or rule.column_type
    if t == "LIST":
        n = rnd.randint(1 if "S.C.nonempty-list" in rule.constraints else 0, 4)
        items = [random_value(rule, rnd, rule.list_item_type) for _ in range(n)]
        if "S.C.strictly-increasing" in rule.constraints:
            items = sorted(set(items))
        return items
    if t == "KEY":
        return [{"type": "KeyPart", "column": "id", "text": rnd.choice(["x", "y"])},
                {"type": "KeyPart", "column": "n", "int": rnd.randint(0, 5)}][:rnd.randint(1, 2)]
    if t == "ENUM":
        return rnd.choice(rule.enum_values)
    if t == "ID":
        return rnd.choice(["a", "b1", "x.y", "Z-9", "row2"]) + str(rnd.randint(0, 9))
    if t == "TEXT":
        return rnd.choice(["", "text", "é", "=x"])
    if t == "RUN":
        return "%032x" % rnd.getrandbits(128)
    if t == "SHA":
        return "%064x" % rnd.getrandbits(256)
    if t == "VER":
        return f"{rnd.randint(0, 3)}.{rnd.randint(0, 3)}.{rnd.randint(0, 3)}"
    if t == "BOOL":
        return rnd.random() < 0.5
    if t in ("NAT", "POS", "INT"):
        low = {"NAT": 0, "POS": 1, "INT": -9}[t]
        return rnd.randint(low, 20)
    low = 0 if "S.C.nonneg" in rule.constraints or t in ("HEIGHT",) else -5
    value = F(rnd.randint(low * 4, 20), rnd.randint(1, 4))
    if t == "WIDTH":
        return abs(value) + F(1, 3)
    if t == "HEIGHT":
        return min(value, F(1))
    return value


def random_payload(schema, bundle, rnd):
    spec = schema.bundles[bundle]
    p = {"type": bundle}
    for f in spec.fields.values():
        if f.presence == "optional" and rnd.random() < 0.3:
            continue
        if f.kind == "scalar":
            p[f.name] = random_value(f.rule, rnd)
            continue
        table = schema.tables[f.table]
        rows = []
        for _ in range(rnd.randint(0, 3)):
            row = {"type": table.name}
            for c in table.columns.values():
                if c.presence != "required" and rnd.random() < 0.5:
                    continue
                row[c.name] = random_value(c.rule, rnd)
            rows.append(row)
        p[f.name] = rows
    return p


BREAKS = ["wrong-kind", "missing-required", "unknown-field", "null", "bad-enum", "bad-format", "constraint"]


def break_one(schema, p, how, rnd):
    """Break one field of payload p; returns True if this payload allows that kind of break."""
    spec = schema.bundles[p["type"]]
    targets = []                                              # (container, field name, ValueRule, required)
    for f in spec.fields.values():
        if f.name not in p:
            continue
        if f.kind == "scalar":
            targets.append((p, f.name, f.rule, f.presence == "required"))
        else:
            for row in p[f.name]:
                for c in schema.tables[f.table].columns.values():
                    if c.name in row:
                        targets.append((row, c.name, c.rule, c.presence == "required"))
    rnd.shuffle(targets)
    for container, name, rule, required in targets:
        t = rule.column_type
        if how == "wrong-kind":
            container[name] = "not a list" if t in ("LIST", "KEY") else []
            return True
        if how == "missing-required" and required:
            del container[name]
            return True
        if how == "unknown-field":
            container["zz_unknown"] = 1
            return True
        if how == "null":
            container[name] = None
            return True
        if how == "bad-enum" and t == "ENUM":
            container[name] = "not-a-member"
            return True
        if how == "bad-format" and t in ("ID", "SHA", "RUN", "VER", "NAT", "POS", "WIDTH"):
            container[name] = {"ID": "has space", "SHA": "ABC", "RUN": "x", "VER": "1.0",
                               "NAT": -1, "POS": 0, "WIDTH": F(0)}[t]
            return True
        if how == "constraint" and rule.constraints:
            con = rule.constraints[0]
            container[name] = {"S.C.nonneg": F(-1), "S.C.strictly-increasing": [F(2), F(1)] if t == "LIST" else None,
                               "S.C.nonempty-list": []}.get(con)
            if rule.list_item_type in ("NAT", "POS", "INT") and con == "S.C.strictly-increasing":
                container[name] = [2, 1]
            return container[name] is not None
    return False


class GeneratedSchemaProperty(unittest.TestCase):
    """S.V8: the generated schema accepts exactly the payloads whose per-field structure and values fit."""

    def test_random_valid_payloads_are_accepted_and_each_break_is_refused(self):
        rnd = random.Random(20261128)
        accepted = refused = 0
        for rules, rs in RULE_SETS:
            schema = generate(rules, rs)
            for bundle in sorted(schema.bundles):
                for _ in range(30):
                    p = random_payload(schema, bundle, rnd)
                    doc = schema.decode(schema.encode(p), require_canonical=True)
                    self.assertEqual(doc.payload, p)
                    accepted += 1
                    for how in BREAKS:
                        broken = random_payload(schema, bundle, random.Random(rnd.random()))
                        if not break_one(schema, broken, how, rnd):
                            continue
                        with self.subTest(rs=rs, bundle=bundle, how=how):
                            with self.assertRaises(SchemaError):        # a clean refusal, never a crash
                                schema.encode(broken)
                        refused += 1
        self.assertGreater(accepted, 500)
        self.assertGreater(refused, 500)

    def test_table_wide_rules_are_not_schema_properties(self):
        """A duplicate key, a missing FK target, a wrong condition and a broken relation are all
        accepted by the generated schema; SORT refuses them (test_sorter)."""
        schema = generate(sf.example_rules()[0], "test.fitting")
        p = {"type": "FitRowsRequest", "modes": ["G"],
             "rows": [{"type": "Row", "row_id": "r", "phase": "A"}, {"type": "Row", "row_id": "r", "phase": "B"}],
             "sounds": [{"type": "Sound", "row_id": "nowhere", "group_index": 0, "sound_index": 0,
                         "start": F(2), "end": F(1)}]}
        self.assertEqual(schema.decode(schema.encode(p)).payload, p)
        terminal = generate(sf.example_rules()[0], "test.terminal")
        q = {"type": "Row1Result", "terminal": [{"type": "TerminalSpan", "terminal_id": "t", "status": "off-grid",
                                                 "n1": 3}]}
        self.assertEqual(terminal.decode(terminal.encode(q)).payload, q)

    def test_value_errors_carry_the_path(self):
        schema = generate(fx.p01_rules()[0], "project01.io")
        p = {"type": "CountResult", "counts": [{"type": "Count", "n": 0, "partitions": 1, "equal_partitions": 1}]}
        with self.assertRaises(SchemaError) as ctx:
            schema.encode(p)
        self.assertEqual(ctx.exception.location, "$.payload.counts[0].n")

    def test_unknown_bundle_is_refused(self):
        schema = generate(fx.p01_rules()[0], "project01.io")
        with self.assertRaises(SchemaError):
            schema.encode({"type": "Nope"})

    def test_source_ref_values_are_checked(self):
        schema = generate(sf.example_rules()[0], "test.merge")
        ref = {"type": "SourceRef", "ref_id": "s1", "derived_table": "Lattice",
               "derived_key": [{"type": "KeyPart", "column": "lattice_id", "text": "a"}], "role": "lattice_a",
               "origin": "upstream", "source_document_sha256": "b" * 64, "source_run": "c" * 32,
               "source_table": "Lattice", "source_key": [{"type": "KeyPart", "column": "lattice_id", "text": "x"}]}
        base = {"type": "MergeRequest", "lattice_a": "a", "lattice_b": "b", "sources": [ref], "lattices": [
            {"type": "Lattice", "lattice_id": "a", "width": F(2), "offset": F(0)},
            {"type": "Lattice", "lattice_id": "b", "width": F(3), "offset": F(1)}]}
        schema.encode(base)
        for change, path in ((("source_document_sha256", "XYZ"), "$.payload.sources[0].source_document_sha256"),
                             (("origin", "elsewhere"), "$.payload.sources[0].origin"),
                             (("source_key", [{"type": "KeyPart", "column": "c", "int": 1, "text": "x"}]),
                              "$.payload.sources[0].source_key[0]")):
            broken = {**base, "sources": [{**ref, change[0]: change[1]}]}
            with self.subTest(change[0]), self.assertRaises(SchemaError) as ctx:
                schema.encode(broken)
            self.assertEqual(ctx.exception.location, path)

    def test_decode_checks_values_too(self):
        """Bytes that are valid INFRA-01 structure but break a value rule are refused when decoded."""
        from machine_exchange import encode_document
        schema = generate(sf.example_rules()[0], "test.fitting")
        p = {"type": "FitSetRequest", "sets": [{"type": "BoundarySet", "set_id": "s", "mode": "no-such-mode",
                                                "points": []}]}
        data = encode_document(p, schema.registry, allowed={"FitSetRequest"})   # INFRA-01 only, no value checks
        with self.assertRaises(SchemaError) as ctx:
            schema.decode(data)
        self.assertEqual(ctx.exception.location, "$.payload.sets[0].mode")

    def test_rule_set_of_two_components_is_refused(self):
        rules, _ = fx.p01_rules()
        fx.one(rules, "commands", command="count")["component"] = "P02"
        with self.assertRaises(GenerationError):
            generate(rules, "project01.io")

    def test_field_rows(self):
        rows = generate(fx.p01_rules()[0], "project01.io").field_rows()
        self.assertIn(("Chain", "cuts", "ListOf(INTEGER)", True, "NAT", [], ["S.C.strictly-increasing"]), rows)
        self.assertIn(("CountRequest", "n", "INTEGER", True, "", [], []), rows)
        self.assertIn(("CountRequest", "sources", "ListOf(SourceRef)", False, "", [], []), rows)


if __name__ == "__main__":
    unittest.main()
