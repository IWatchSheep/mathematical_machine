"""INFRA-03 S-1: bootstrap schema and S.OP.READ (README §G.4.4.2, §G.4.4.11).

Accepted when valid rule documents are read and invalid ones are refused with
INFRA-01 errors that carry the JSON path. The expected paths follow INFRA-01's
documented rules: a wrong value is located at its field; a missing or unknown
field at the object that should (not) contain it.
"""

import ast
import json
import pathlib
import unittest

from machine_exchange import (DuplicateKey, NonCanonicalDocument, NonCanonicalFraction, SchemaError,
                              SchemaVersionError, UnsupportedNumber, problems_to_csv)
from machine_sorter import (REGISTRY, SCHEMA_NAME, SCHEMA_VERSION, encode_reference, encode_rules, explain,
                            read_reference, read_rules)
from machine_sorter.bootstrap import PRIMARY_KEYS, REFERENCE_TABLES, RULE_TABLES
from machine_sorter.tests import fixtures as fx


def wire(payload):
    """The document as a JSON object (to be changed, then dumped)."""
    return json.loads(encode_rules(payload))


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


class Bootstrap(unittest.TestCase):
    def test_schema_identity(self):
        self.assertEqual((SCHEMA_NAME, SCHEMA_VERSION), ("machine-sorter.rules", "1.0.0"))
        self.assertEqual((REGISTRY.name, REGISTRY.version), (SCHEMA_NAME, SCHEMA_VERSION))
        names = {n for n, _, _ in RULE_TABLES} | {n for n, _, _ in REFERENCE_TABLES}
        self.assertEqual(REGISTRY.type_names, names | {"Literal", "RuleDocument", "ArchitectureReference"})
        self.assertEqual(set(PRIMARY_KEYS), names)

    def test_primary_key_columns_are_required_columns(self):
        for name, _, columns in RULE_TABLES + REFERENCE_TABLES:
            schema = REGISTRY._schemas[name]
            for key in PRIMARY_KEYS[name]:
                with self.subTest(table=name, key=key):
                    self.assertIn(key, columns)
                    self.assertTrue(schema.fields[key].required)

    def test_bootstrap_depends_only_on_infra01(self):
        source = pathlib.Path(__file__).parents[1].joinpath("bootstrap.py").read_text(encoding="utf-8")
        imported = set()
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Import):
                imported |= {a.name.split(".")[0] for a in node.names}
            elif isinstance(node, ast.ImportFrom):
                imported.add("." * node.level + (node.module or ""))
        self.assertEqual(imported, {"machine_exchange"})


class ReadValid(unittest.TestCase):
    def test_read_fixtures_round_trip(self):
        for build in (fx.p01_rules, fx.routing_rules, fx.combined):
            rules, ref = build()
            with self.subTest(build.__name__):
                doc = read_rules(encode_rules(rules), require_canonical=True)
                self.assertEqual(doc.payload, rules)
                self.assertEqual(read_reference(encode_reference(ref)).payload, ref)

    def test_literal_rational_decodes_exactly(self):
        from fractions import Fraction
        rules, _ = fx.routing_rules()
        fx.one(rules, "edge_steps", step=2)["values"] = [{"type": "Literal", "rat": Fraction(3, 2)}]
        doc = read_rules(encode_rules(rules))
        self.assertIn(b'"rat":"3/2"', encode_rules(rules))
        self.assertEqual(fx.one(doc.payload, "edge_steps", step=2)["values"][0]["rat"], Fraction(3, 2))

    def test_non_canonical_bytes_accepted_unless_canonical_required(self):
        rules, _ = fx.p01_rules()
        pretty = json.dumps(wire(rules), indent=2, ensure_ascii=False).encode("utf-8")
        canonical = encode_rules(rules)
        self.assertEqual(read_rules(pretty).fingerprint, read_rules(canonical).fingerprint)
        with self.assertRaises(NonCanonicalDocument):
            read_rules(pretty, require_canonical=True)

    def test_empty_document_is_read(self):
        """READ is structural: an empty rule document is read (the checker decides about content)."""
        self.assertEqual(read_rules(encode_rules(fx.empty_rules())).payload, fx.empty_rules())


class ReadRefused(unittest.TestCase):
    def refused(self, obj_or_bytes, error, location):
        data = obj_or_bytes if isinstance(obj_or_bytes, bytes) else dump(obj_or_bytes)
        with self.assertRaises(error) as ctx:
            read_rules(data)
        self.assertEqual(ctx.exception.location, location)
        rows = explain(data)
        self.assertEqual(rows[0].role, "rejection")
        self.assertEqual(rows[0].path, location)
        self.assertTrue(problems_to_csv(rows).startswith(b"role,kind,line,column,path,text,message\n"))
        return ctx.exception

    def setUp(self):
        self.doc = wire(fx.routing_rules()[0])
        self.cols = self.doc["payload"]["columns"]

    def test_wrong_schema_name(self):
        self.doc["schema"] = "machine-sorter.rule"
        self.refused(self.doc, SchemaVersionError, "$.schema")

    def test_wrong_schema_version(self):
        self.doc["schema_version"] = "1.0.1"
        self.refused(self.doc, SchemaVersionError, "$.schema_version")

    def test_reference_is_not_a_rule_document(self):
        _, ref = fx.p01_rules()
        self.refused(encode_reference(ref), SchemaError, "$.payload")
        with self.assertRaises(SchemaError):
            read_reference(encode_rules(fx.p01_rules()[0]))

    def test_missing_rule_table(self):
        del self.doc["payload"]["edges"]
        self.refused(self.doc, SchemaError, "$.payload")

    def test_missing_required_column(self):
        del self.cols[3]["unit"]
        self.refused(self.doc, SchemaError, "$.payload.columns[3]")

    def test_unknown_column(self):
        self.cols[3]["colour"] = "red"
        self.refused(self.doc, SchemaError, "$.payload.columns[3]")

    def test_readme_column_name_type_is_refused(self):
        """The README's ColumnRule column `type` is written `column_type` (finding F-3)."""
        self.cols[0]["type_"] = self.cols[0].pop("column_type")
        self.refused(self.doc, SchemaError, "$.payload.columns[0]")

    def test_string_for_integer(self):
        self.cols[0]["position"] = "0"
        self.refused(self.doc, SchemaError, "$.payload.columns[0].position")

    def test_integer_for_boolean(self):
        self.cols[0]["is_key"] = 1
        self.refused(self.doc, SchemaError, "$.payload.columns[0].is_key")

    def test_null_is_never_a_value(self):
        self.cols[0]["list_item_type"] = None
        self.refused(self.doc, SchemaError, "$.payload.columns[0].list_item_type")

    def test_list_of_non_strings(self):
        self.doc["payload"]["tables"][0]["key_columns"] = ["row_id", 7]
        self.refused(self.doc, SchemaError, "$.payload.tables[0].key_columns[1]")

    def test_wrong_object_type_in_a_list(self):
        self.doc["payload"]["tables"][0]["type"] = "ColumnRule"
        self.refused(self.doc, SchemaError, "$.payload.tables[0]")

    def test_float(self):
        text = dump(self.doc).replace(b'"position":0', b'"position":0.5', 1)
        self.assertIn(b"0.5", text)
        self.refused(text, UnsupportedNumber, "$.payload.columns[0].position")

    def test_duplicate_json_key(self):
        text = dump(self.doc).replace(b'"position":0,', b'"position":0,"position":1,', 1)
        self.refused(text, DuplicateKey, "$.payload.columns[0].position")

    def test_non_canonical_rational_literal(self):
        steps = self.doc["payload"]["edge_steps"]
        index = next(i for i, s in enumerate(steps) if s["step"] == 2)
        steps[index]["values"] = [{"type": "Literal", "rat": "6/4"}]
        self.refused(self.doc, NonCanonicalFraction, f"$.payload.edge_steps[{index}].values[0].rat")

    def test_unknown_literal_field(self):
        steps = self.doc["payload"]["edge_steps"]
        index = next(i for i, s in enumerate(steps) if s["step"] == 2)
        steps[index]["values"] = [{"type": "Literal", "float": "1"}]
        self.refused(self.doc, SchemaError, f"$.payload.edge_steps[{index}].values[0]")

    def test_not_bytes(self):
        with self.assertRaises(TypeError):
            read_rules(dump(self.doc).decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
