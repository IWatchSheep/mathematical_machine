"""INFRA-03 S-4/S-5 corrections L-1 ... L-5 (ChatGPT, review of S-3 ... S-5).

Each ChatGPT reproduction is repeated here exactly as described, with the expected
result written from the requirement it demonstrates:
- L-1 uniqueness: no mathematical object silently disappears;
- L-2 approved rules: rules cannot accidentally change after approval;
- L-3 addressing: a value never replaces its own destination address;
- L-4 relationships: complete typed identities;
- L-5 identification: every record has a valid identity.
"""

import copy
import dataclasses
import unittest
from fractions import Fraction as F

from machine_exchange import SchemaError
from machine_sorter.sorter import NotApproved, sort
from machine_sorter.tagger import normalize, tag, tag_bytes
from machine_sorter.tests import sort_fixtures as sf
from machine_sorter.tests.sort_fixtures import Doc, kp
from machine_sorter.tests.test_sorter import (AP, FIT, KEYS, MERGE, fit_doc, journey_doc, keys_doc, merge_doc,
                                              source_ref)
from machine_sorter.tests.test_tagger import example_payloads, writer_for
from machine_sorter.values import ValueRule

JOURNEY = sf.fixture_writer(AP, "journey")
LINK_IN, LINK_OUT = sf.fixture_writer(AP, "link"), sf.job_writer(AP, "TL", "link")


def checks(result):
    return result.checks()


def tag_then_sort(rs, payload, approved=AP):
    schema = approved.schemas[rs]
    return sort(approved, tag_bytes(approved, rs, payload), writer_for(approved, schema, payload["type"]))


# ================================================================ L-1
class Uniqueness(unittest.TestCase):
    def test_repeated_row_record_is_a_duplicate(self):
        """ChatGPT's reproduction: journey_doc() plus another State A row record."""
        d = journey_doc()
        d.row("State", [("state", "A")])
        result = sort(AP, d.bytes(), JOURNEY)
        self.assertEqual(checks(result), {"duplicate"})
        self.assertIsNone(result.payload)

    def test_duplicate_key_only_row_through_tag_and_sort(self):
        payload = copy.deepcopy(example_payloads()[4][2])                   # JourneyRequest
        payload["states"].append({"type": "State", "state": "A"})
        self.assertEqual(checks(tag_then_sort("test.journey", payload)), {"duplicate"})

    def test_duplicate_rows_with_cells_through_tag_and_sort(self):
        payload = copy.deepcopy(example_payloads()[0][2])                   # FitRowsRequest
        payload["rows"].append(dict(payload["rows"][0]))
        self.assertEqual(checks(tag_then_sort("test.fitting", payload)), {"duplicate"})
        payload["rows"][-1]["phase"] = "B"
        self.assertEqual(checks(tag_then_sort("test.fitting", payload)), {"conflict"})

    def test_several_cells_of_one_row_are_one_row(self):
        d = fit_doc(n=1)
        d.row("Row", [("row_id", "row2")])                                   # a row record AND a cell: one row
        result = sort(AP, d.bytes(), FIT)
        self.assertTrue(result.accepted, result.rejections)
        self.assertEqual(len(result.payload["rows"]), 1)


# ================================================================ L-2
class ApprovedRulesCannotDrift(unittest.TestCase):
    def phase_c(self, approved):
        d = fit_doc(n=1)
        d.p["records"][0]["text"] = "C"
        d.p["ruleset_sha256"] = approved.digest
        return sort(approved, d.bytes(), sf.fixture_writer(approved, "fit-rows"))

    def test_changing_a_generated_rule_changes_nothing(self):
        """ChatGPT's reproduction: replace the generated phase rule by one that also allows C."""
        approved = sf.approve(*sf.example_rules())
        columns = approved.schemas["test.fitting"].tables["Row"].columns
        phase = columns["phase"]
        columns["phase"] = dataclasses.replace(phase, rule=ValueRule("ENUM", enum_values=("A", "B", "C")))
        self.assertEqual(checks(self.phase_c(approved)), {"bad-enum"})

    def test_changing_the_rule_payload_changes_nothing(self):
        approved = sf.approve(*sf.example_rules())
        payload = approved.payload
        next(c for c in payload["columns"] if c["column"] == "phase")["enum_values"].append("C")
        self.assertEqual(checks(self.phase_c(approved)), {"bad-enum"})

    def test_tag_uses_the_approved_rules(self):
        approved = sf.approve(*sf.example_rules())
        approved.schemas["test.terminal"].tables["TerminalSpan"].columns.clear()
        doc = tag(approved, "test.terminal", example_payloads()[5][2])
        self.assertEqual({r["tag"] for r in doc["records"]}, {"TerminalSpan.status", "TerminalSpan.n1"})

    def test_attributes_cannot_be_reassigned(self):
        approved = sf.approve(*sf.example_rules())
        with self.assertRaises(dataclasses.FrozenInstanceError):
            approved.digest = "0" * 64
        with self.assertRaises(dataclasses.FrozenInstanceError):
            approved.rule_bytes = b"{}"

    def test_bytes_are_checked_against_the_digest_at_every_use(self):
        approved = sf.approve(*sf.example_rules())
        object.__setattr__(approved, "rule_bytes", approved.rule_bytes.replace(b'"B"', b'"C"', 1))
        with self.assertRaises(NotApproved):
            self.phase_c(approved)


# ================================================================ L-3
def link_payload(target=None):
    return {"type": "LinkRequest", "links": [{"type": "Link", "id": "x",
                                              "target": target or [{"type": "KeyPart", "column": "id", "text": "y"}]}]}


class KeyValuedColumns(unittest.TestCase):
    def test_round_trip_keeps_both_keys(self):
        """ChatGPT's reproduction: Link.id = x, Link.target = [id = y]."""
        doc = tag(AP, "test.links", link_payload())
        cell = next(r for r in doc["records"] if r["tag"] == "Link.target")
        self.assertEqual(cell["key"], [{"type": "KeyPart", "column": "id", "text": "x"}])          # the address
        self.assertEqual(cell["key_value"], [{"type": "KeyPart", "column": "id", "text": "y"}])    # the value
        result = tag_then_sort("test.links", link_payload())
        self.assertTrue(result.accepted, result.rejections)
        self.assertEqual(result.payload, normalize(AP.schemas["test.links"], link_payload()))

    def test_composite_and_rational_key_values(self):
        target = [{"type": "KeyPart", "column": "row_id", "text": "R2"}, {"type": "KeyPart", "column": "t", "rat": F(3, 2)},
                  {"type": "KeyPart", "column": "i", "int": 0}]
        result = tag_then_sort("test.links", link_payload(target))
        self.assertTrue(result.accepted, result.rejections)
        self.assertEqual(result.payload["links"][0]["target"], target)

    def link_doc(self, value, field="key_value"):
        d = Doc(AP, "test.links", "LinkRequest")
        d.cell("Link.target", [("id", "x")], **{field: value})
        return d

    def test_invalid_key_values_are_rejected(self):
        bad = {"two values": [{"type": "KeyPart", "column": "id", "text": "y", "int": 1}],
               "no value": [{"type": "KeyPart", "column": "id"}],
               "column not an ID": [{"type": "KeyPart", "column": "has space", "text": "y"}]}
        for name, value in bad.items():
            with self.subTest(name):
                self.assertEqual(checks(sort(AP, self.link_doc(value).bytes(), LINK_IN)), {"wrong-type"})
        self.assertTrue(sort(AP, self.link_doc([kp("id", "y")]).bytes(), LINK_IN).accepted)

    def test_key_value_never_in_the_address_field(self):
        """The README's earlier form (the value in `key`) is refused: the record has no value."""
        d = Doc(AP, "test.links", "LinkRequest")
        d.cell("Link.target", [("id", "y")])
        self.assertEqual(checks(sort(AP, d.bytes(), LINK_IN)), {"wrong-type"})

    def test_generated_schema_refuses_invalid_key_values(self):
        schema = AP.schemas["test.links"]
        with self.assertRaises(SchemaError):
            schema.encode(link_payload([{"type": "KeyPart", "column": "id", "text": "y", "rat": F(1)}]))


# ================================================================ L-4
class SourceRefIdentity(unittest.TestCase):
    def either_case(self, source_key):
        d = keys_doc(("R3", 1))
        d.cell("Ref.g_row", [("ref_id", "x")], text="R9")
        d.cell("Ref.g_index", [("ref_id", "x")], int=4)
        ref = source_ref("u1", "Ref", [kp("ref_id", "x")])
        ref.update(source_table="Group", source_key=source_key)
        d.p["sources"].append(ref)
        return sort(AP, d.bytes(), KEYS)

    def test_a_target_key_needs_its_column_names(self):
        """ChatGPT's experiment A: right values under wrong column names prove nothing."""
        self.assertTrue(self.either_case([kp("row_id", "R9"), kp("group_index", 4)]).accepted)
        self.assertEqual(checks(self.either_case([kp("wrong_name", "R9"), kp("another_wrong_name", 4)])),
                         {"missing-reference"})
        self.assertEqual(checks(self.either_case([kp("group_index", 4), kp("row_id", "R9")])), {"missing-reference"})
        self.assertEqual(checks(self.either_case([kp("row_id", "R9"), kp("group_index", "4")])), {"missing-reference"})

    def test_malformed_keypart_is_a_rejection_not_an_exception(self):
        """ChatGPT's experiment B: a second value field in a source_key part."""
        d = merge_doc(sourced=True)
        d.p["sources"][0]["source_key"][0]["int"] = 7
        result = sort(AP, d.bytes(), MERGE)
        self.assertEqual(checks(result), {"bad-key"})
        d = merge_doc(sourced=True)
        d.p["sources"][0]["derived_key"][0]["column"] = "has space"
        self.assertIn("bad-key", checks(sort(AP, d.bytes(), MERGE)))

    def test_source_refs_only_on_records_of_a_row(self):
        """ChatGPT's experiment C: source_refs on the final standalone scalar record."""
        d = merge_doc(sourced=True)
        d.p["records"][-1]["source_refs"] = ["s-a"]
        self.assertEqual(checks(sort(AP, d.bytes(), MERGE)), {"bad-reference"})


# ================================================================ L-5
class RecordIdentity(unittest.TestCase):
    def test_record_ids_are_ids(self):
        """An extra copy of a record, with an invalid id, is refused on its own. (Giving an existing
        record a bad id also refuses that record, and the findings that follow from its missing
        value are reported too: see test_a_refused_record_forms_no_row.)"""
        for bad in ("", "has space", "-starts-with-dash", "x" * 65):
            with self.subTest(record_id=bad):
                d = fit_doc()
                d.cell("Row.phase", [("row_id", "row2")], text="A")["record_id"] = bad
                result = sort(AP, d.bytes(), FIT)
                self.assertEqual(checks(result), {"wrong-type"})
                self.assertEqual([r.column for r in result.rejections], ["record_id"])
    def test_a_refused_record_forms_no_row(self):
        d = fit_doc()
        d.p["records"][0]["record_id"] = ""                  # the only Row.phase record
        self.assertEqual(checks(sort(AP, d.bytes(), FIT)), {"wrong-type", "missing-reference", "cardinality"})

    def test_valid_record_ids(self):
        for good in ("r00001", "A.b-c_9"):
            d = fit_doc()
            d.p["records"][0]["record_id"] = good
            self.assertTrue(sort(AP, d.bytes(), FIT).accepted)


if __name__ == "__main__":
    unittest.main()
