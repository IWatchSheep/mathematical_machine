"""INFRA-03 S-7: the meta rule set (S.V10), the sorter describing its own rules.

S.V10: the meta rule set, sorted by the sorter, reproduces the bootstrap-decoded rule tables.
For every rule document used anywhere in these tests (including the meta rule set itself):
    from_meta(SORT(TAG(to_meta(rules)))) = rules     (each rule table in canonical key order)
The meta rule set is generated from the bootstrap schema, and its foreign keys make a missing
parent row an ordinary SORT finding, which agrees with the checker's S.K1 orphan findings.
"""

import copy
import unittest

from machine_sorter import check_rules, encode_reference, encode_rules, read_reference, read_rules
from machine_sorter.bootstrap import PRIMARY_KEYS, RULE_TABLES
from machine_sorter.meta import META_RULESET, REQUEST, from_meta, meta_rules, to_meta
from machine_sorter.sorter import sort
from machine_sorter.tagger import tag_bytes
from machine_sorter.tests import cond_fixtures as cfx
from machine_sorter.tests import container_fixtures as cf
from machine_sorter.tests import fixtures as fx
from machine_sorter.tests import route_fixtures as rf
from machine_sorter.tests import sort_fixtures as sf

META = sf.approve(meta_rules(), sf.reference_from_rules(meta_rules()))
WRITER = sf.fixture_writer(META, "describe-rules")


def canonical(rules):
    """Each rule table's rows in primary-key order (what SORT's canonical order gives back)."""
    out = copy.deepcopy(rules)
    for name, field, _ in RULE_TABLES:
        out[field] = sorted(out[field], key=lambda r: tuple(r[k] for k in PRIMARY_KEYS[name]))
    return out


def documents():
    docs = [("PROJECT-01", fx.p01_rules()[0]), ("routing", fx.routing_rules()[0]), ("combined", fx.combined()[0]),
            ("examples", sf.example_rules()[0]), ("route", rf.route_rules()[0]), ("cond", cfx.cond_rules()[0]),
            ("review", cfx.review_rules()[0]), ("meta itself", meta_rules())]
    docs += [(name, build()[0]) for name, _, build, _ in cf.CONTAINERS]
    return docs


def meta_sort(rules):
    return sort(META, tag_bytes(META, META_RULESET, to_meta(rules)), WRITER)


class SelfDescription(unittest.TestCase):
    def test_the_meta_rule_set_is_an_ordinary_approved_rule_set(self):
        rules = meta_rules()
        self.assertTrue(check_rules(rules, sf.reference_from_rules(rules)).passed)
        tables = {t["table"] for t in rules["tables"]}
        self.assertEqual(tables, {name for name, _, _ in RULE_TABLES} | {"StepLiteral"})

    def test_s_v10_every_rule_document_round_trips_through_the_sorter(self):
        for name, rules in documents():
            with self.subTest(name):
                bootstrap = read_rules(encode_rules(rules)).payload           # the trusted path
                result = meta_sort(bootstrap)
                self.assertTrue(result.accepted, [(r.check, r.table, r.reason) for r in result.rejections])
                self.assertEqual(from_meta(result.payload), canonical(bootstrap))

    def test_the_meta_rule_set_describes_itself(self):
        result = meta_sort(meta_rules())
        self.assertEqual(from_meta(result.payload), canonical(meta_rules()))

    def test_literal_lists_including_empty_ones(self):
        rules = rf.route_rules()[0]
        status = next(s for s in rules["edge_steps"] if s["edge_id"] == "E-USE" and s["op"] == "status")
        status["blocked_values"] = []
        result = meta_sort(rules)
        back = from_meta(result.payload)
        step = next(s for s in back["edge_steps"] if s["edge_id"] == "E-USE" and s["op"] == "status")
        self.assertEqual((step["ok_values"], step["blocked_values"]), (status["ok_values"], []))


class AgreesWithTheChecker(unittest.TestCase):
    """Faults of the rule tables' own structure: the meta SORT finds them as ordinary rejections, and
    S.OP.CHECK finds the corresponding S.K1 findings (expected sets written by hand)."""

    def both(self, change, base=fx.p01_rules):
        rules, ref = base()
        change(rules)
        return meta_sort(rules).checks(), check_rules(rules, ref).codes()

    def test_a_repeated_rule_row(self):
        meta, checker = self.both(lambda r: r["columns"].append(copy.deepcopy(r["columns"][0])))
        self.assertEqual(meta, {"duplicate"})
        self.assertIn(("K1", "duplicate-key"), checker)

    def test_a_column_of_a_table_that_does_not_exist(self):
        meta, checker = self.both(lambda r: r["columns"].append(dict(r["columns"][0], table="Ghost", rule_id="x.y")))
        self.assertEqual(meta, {"missing-reference"})
        self.assertIn(("K1", "orphan-table"), checker)

    def test_a_writer_of_a_section_that_does_not_exist(self):
        meta, checker = self.both(lambda r: r["section_writers"].append(dict(r["section_writers"][0], bundle="Ghost")))
        self.assertEqual(meta, {"missing-reference"})
        self.assertIn(("K1", "orphan-section"), checker)

    def test_a_map_of_an_edge_that_does_not_exist(self):
        meta, checker = self.both(lambda r: r["edge_maps"].append(dict(r["edge_maps"][0], edge_id="I-X")),
                                  fx.routing_rules)
        self.assertEqual(meta, {"missing-reference"})
        self.assertIn(("K1", "orphan-edge"), checker)


class NotTheTrustedPath(unittest.TestCase):
    def test_meta_documents_are_not_rule_documents(self):
        """A meta request is never read as rules: rule documents are read only by the bootstrap."""
        from machine_exchange import SchemaError
        data = META.schemas[META_RULESET].encode(to_meta(fx.p01_rules()[0]))
        with self.assertRaises(SchemaError):
            read_rules(data)
        self.assertEqual(read_reference(encode_reference(fx.p01_rules()[1])).payload["type"], "ArchitectureReference")
        self.assertEqual(REQUEST, "RulesRequest")


if __name__ == "__main__":
    unittest.main()
