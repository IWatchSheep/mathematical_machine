"""INFRA-03 S-4: approval and S.OP.SORT (README §G.4.4.5, §G.4.4.8, §G.4.4.9, §G.4.4.12).

Every negative case states, written by hand before running, the exact set of
rejection checks it must give. For every rejected input there must be no payload
and no document (S.V6).
"""

import copy
import random
import unittest
from fractions import Fraction as F

from machine_exchange import MalformedJSON, SchemaError, UnsupportedNumber, sha256_hex
from machine_sorter import encode_reference, encode_rules
from machine_sorter.sorter import NotApproved, WriterContext, approve_rules, rejections_csv, sort
from machine_sorter.tests import fixtures as fx
from machine_sorter.tests import sort_fixtures as sf
from machine_sorter.tests.sort_fixtures import Doc, kp

AP = sf.approve(*sf.example_rules())
AP01 = sf.approve(*fx.p01_rules())


def V(**v):
    return {"type": "Value", **v}


def sound_key(row, g, s):
    return [("row_id", row), ("group_index", g), ("sound_index", s)]


def fit_doc(n=2, bundle="FitRowsRequest"):
    """A valid FitRowsRequest: row2 (phase A) and n sounds [i, i + 1/2]."""
    d = Doc(AP, "test.fitting", bundle)
    d.cell("Row.phase", [("row_id", "row2")], text="A")
    for i in range(n):
        d.cell("Sound.start", sound_key("row2", 0, i), "u", rat=F(i))
        d.cell("Sound.end", sound_key("row2", 0, i), "u", rat=F(2 * i + 1, 2))
    if bundle == "FitRowsRequest":
        d.scalar("FitRowsRequest.modes", list=[V(text="G"), V(text="S")])
    return d


FIT = sf.fixture_writer(AP, "fit-rows")


def merge_doc(lattices=((("a", F(2), F(0))), ("b", F(3), F(1))), sourced=False):
    d = Doc(AP, "test.merge", "MergeRequest")
    for lid, width, offset in lattices:
        d.cell("Lattice.width", [("lattice_id", lid)], "u", rat=width)
        d.cell("Lattice.offset", [("lattice_id", lid)], "u", rat=offset)
    d.scalar("MergeRequest.lattice_a", text="a")
    d.scalar("MergeRequest.lattice_b", text="b")
    if sourced:
        for lid, _, _ in lattices:
            d.p["sources"].append(source_ref(f"s-{lid}", "Lattice", [kp("lattice_id", lid)]))
    return d


def source_ref(ref_id, table, key, origin="upstream"):
    ref = {"type": "SourceRef", "ref_id": ref_id, "derived_table": table, "derived_key": key, "role": "lattice_a",
           "origin": origin, "source_document_sha256": "b" * 64, "source_table": "Lattice",
           "source_key": [kp("lattice_id", "row2.G")]}
    if origin == "upstream":
        ref["source_run"] = "c" * 32
    return ref


MERGE = sf.fixture_writer(AP, "merge")


def journey_doc():
    d = Doc(AP, "test.journey", "JourneyRequest")
    for s in ("A", "A1", "B"):
        d.row("State", [("state", s)])
    for a, b in (("A", "A1"), ("A1", "B")):
        d.row("Edge", [("from_state", a), ("to_state", b)])
    for i, s in enumerate(("A", "A1", "B")):
        d.cell("PathStep.state", [("step_index", i)], text=s)
    return d


def terminal_doc(status, n1=None):
    d = Doc(AP, "test.terminal", "Row1Result")
    d.cell("TerminalSpan.status", [("terminal_id", "t")], text=status)
    if n1 is not None:
        d.cell("TerminalSpan.n1", [("terminal_id", "t")], "cols1", int=n1)
    return d


TERM = sf.job_writer(AP, "TT", "row1")


def keys_doc(sound_group=("R2", 0)):
    d = Doc(AP, "test.keys", "KeysRequest")
    d.row("Group", [("row_id", "R2"), ("group_index", 0)])
    d.row("Group", [("row_id", "R3"), ("group_index", 1)])
    d.row("Sound", [("row_id", sound_group[0]), ("group_index", sound_group[1]), ("sound_index", 0)])
    return d


KEYS = sf.fixture_writer(AP, "keys")


def opt_doc():
    d = Doc(AP, "test.optional", "OptRequest")
    d.scalar("OptRequest.label", text="L")
    return d


OPT = sf.fixture_writer(AP, "opt")


def run(doc, writer, approved=AP):
    return sort(approved, doc.bytes(), writer)


# ================================================================ acceptance examples (§G.4.4.9)
class Acceptance(unittest.TestCase):
    def accepted(self, result):
        self.assertTrue(result.accepted, [(r.check, r.record_id, r.reason) for r in result.rejections])
        return result.payload

    def test_e_s1_fit_rows_request(self):
        p = self.accepted(run(fit_doc(), FIT))
        self.assertEqual([(s["row_id"], s["group_index"], s["sound_index"], s["start"], s["end"]) for s in p["sounds"]],
                         [("row2", 0, 0, F(0), F(1, 2)), ("row2", 0, 1, F(1), F(3, 2))])
        self.assertEqual(p["modes"], ["G", "S"])
        self.assertEqual(p["rows"], [{"type": "Row", "row_id": "row2", "phase": "A"}])

    def test_e_s2_describe_request(self):
        d = Doc(AP01, "project01.io", "DescribeRequest")
        d.cell("Chain.n", [("chain_id", "c1")], "unit(n)", int=6)
        d.cell("Chain.cuts", [("chain_id", "c1")], "unit(n)", list=[V(int=2), V(int=4)])
        p = self.accepted(run(d, sf.fixture_writer(AP01, "describe"), AP01))
        self.assertEqual(p["chains"], [{"type": "Chain", "chain_id": "c1", "n": 6, "cuts": [2, 4]}])
        self.assertNotIn("compositions", p)

    def test_e_s3_merge_request(self):
        p = self.accepted(run(merge_doc(sourced=True), MERGE))
        self.assertEqual(len(p["lattices"]), 2)
        self.assertEqual([r["ref_id"] for r in p["sources"]], ["s-a", "s-b"])
        third = run(merge_doc(((("a", F(2), F(0))), ("b", F(3), F(1)), ("c", F(5), F(0)))), MERGE)
        self.assertEqual(third.checks(), {"cardinality"})
        same = run(merge_doc(((("a", F(2), F(2))), ("b", F(3), F(1)))), MERGE)
        self.assertEqual(same.checks(), {"relation"})

    def test_e_s4_all_key_tables(self):
        p = self.accepted(run(journey_doc(), sf.fixture_writer(AP, "journey")))
        self.assertEqual(p["edges"], [{"type": "Edge", "from_state": "A", "to_state": "A1"},
                                      {"type": "Edge", "from_state": "A1", "to_state": "B"}])
        self.assertEqual([s["state"] for s in p["states"]], ["A", "A1", "B"])

    def test_e_s5_condition(self):
        self.assertEqual(run(terminal_doc("off-grid", 3), TERM).checks(), {"condition"})
        self.assertEqual(run(terminal_doc("valid"), TERM).checks(), {"condition"})
        self.accepted(run(terminal_doc("valid", 3), TERM))
        self.accepted(run(terminal_doc("off-grid"), TERM))

    def test_e_s6_eight_faults_eight_rejections(self):
        d = fit_doc(n=8)
        d.cell("Sound.colour", sound_key("row2", 0, 0), text="red")                       # 1 unknown tag
        d.cell("Sound.row_id", sound_key("row2", 0, 1), text="row2")                      # 2 key-tagged
        d.cell("Sound.start", [("group_index", 0), ("row_id", "row2"), ("sound_index", 2)], "u", rat=F(2))  # 3
        bad = next(r for r in d.p["records"] if r["tag"] == "Sound.start" and r["key"][2].get("int") == 3)
        del bad["rat"]
        bad["text"] = "x"                                                                 # 4 wrong type
        unit = next(r for r in d.p["records"] if r["tag"] == "Sound.start" and r["key"][2].get("int") == 4)
        unit["unit"] = "abs1"                                                             # 5 wrong unit
        d.cell("Sound.end", sound_key("row2", 0, 5), "u", rat=F(99))                      # 6 conflict
        d.p["records"].remove(next(r for r in d.p["records"]
                                   if r["tag"] == "Sound.end" and r["key"][2].get("int") == 6))  # 7 missing end
        d.cell("Sound.start", sound_key("row9", 0, 0), "u", rat=F(0))                     # 8 no Row row9
        d.cell("Sound.end", sound_key("row9", 0, 0), "u", rat=F(1))
        result = run(d, FIT)
        self.assertEqual(sorted(r.check for r in result.rejections),
                         sorted(["unknown-tag", "key-tagged", "bad-key", "wrong-type", "wrong-unit", "conflict",
                                 "missing-required", "missing-reference"]))
        self.assertEqual(len(result.rejections), 8)
        self.assertIsNone(result.payload)
        self.assertIsNone(result.document)

    def test_e_s8_scalar_only(self):
        d = Doc(AP01, "project01.io", "CountRequest")
        d.scalar("CountRequest.n", "unit(n)", int=6)
        p = self.accepted(run(d, sf.fixture_writer(AP01, "count"), AP01))
        self.assertEqual(p, {"type": "CountRequest", "n": 6})

    def test_e_s9_whole_tuple(self):
        self.assertEqual(run(keys_doc(("R2", 1)), KEYS).checks(), {"missing-reference"})
        self.accepted(run(keys_doc(("R3", 1)), KEYS))

    def test_e_s10_empty_list_is_a_value(self):
        d = Doc(AP, "test.fitting", "FitSetRequest")
        d.cell("BoundarySet.mode", [("set_id", "s0")], text="given")
        d.cell("BoundarySet.points", [("set_id", "s0")], "u", list=[])
        p = self.accepted(run(d, sf.fixture_writer(AP, "fit-set")))
        self.assertEqual(p["sets"], [{"type": "BoundarySet", "set_id": "s0", "mode": "given", "points": []}])

    def test_e_s11_absent_empty_and_mixed(self):
        a = self.accepted(run(opt_doc(), OPT))
        self.assertNotIn("notes", a)
        d = opt_doc()
        d.empty("Note")
        b = self.accepted(run(d, OPT))
        self.assertEqual(b["notes"], [])
        d.cell("Note.text", [("note_id", "n1")], text="hello")
        self.assertEqual(run(d, OPT).checks(), {"cardinality"})


# ================================================================ approval and writers
class Approval(unittest.TestCase):
    def setUp(self):
        rules, ref = fx.p01_rules()
        self.rb, self.fb = encode_rules(rules), encode_reference(ref)

    def test_approved(self):
        ap = approve_rules(self.rb, self.fb, trusted_digest=sha256_hex(self.rb),
                           trusted_reference_digest=sha256_hex(self.fb))
        self.assertEqual(ap.digest, sha256_hex(self.rb))

    def test_wrong_rule_digest(self):
        with self.assertRaises(NotApproved):
            approve_rules(self.rb, self.fb, trusted_digest="0" * 64, trusted_reference_digest=sha256_hex(self.fb))

    def test_wrong_reference_digest(self):
        with self.assertRaises(NotApproved):
            approve_rules(self.rb, self.fb, trusted_digest=sha256_hex(self.rb), trusted_reference_digest="0" * 64)

    def test_trusted_but_failing_rules_are_not_approved(self):
        rules, ref = fx.p01_rules(count_table="CountResult")
        rb = encode_rules(rules)
        with self.assertRaises(NotApproved):
            approve_rules(rb, self.fb, trusted_digest=sha256_hex(rb), trusted_reference_digest=sha256_hex(self.fb))

    def test_bytes_are_verified_before_they_are_read(self):
        """Bytes that are not the approved ones are never parsed: a wrong digest is NotApproved,
        even for a document that could not be read at all."""
        for data in (b"not json at all", b'{"type": "Document"}', self.rb + b" "):
            with self.subTest(data=data[:20]), self.assertRaises(NotApproved):
                approve_rules(data, self.fb, trusted_digest=sha256_hex(self.rb),
                              trusted_reference_digest=sha256_hex(self.fb))

    def test_non_canonical_rules_are_refused(self):
        import json
        pretty = json.dumps(json.loads(self.rb), indent=1, ensure_ascii=False).encode("utf-8")
        from machine_exchange import NonCanonicalDocument
        with self.assertRaises(NonCanonicalDocument):
            approve_rules(pretty, self.fb, trusted_digest=sha256_hex(pretty), trusted_reference_digest=sha256_hex(self.fb))


def routing_approved(t1_producer=True):
    rules, ref = fx.routing_rules()
    if t1_producer:                                   # T2's Lattice rows are produced by T1 (routed by I-T1)
        fx.one(rules, "tables", ruleset_id="test.consumer", table="Lattice")["producers"] = ["T1"]
    return sf.approve(rules, ref)


def use_doc(ap):
    d = Doc(ap, "test.consumer", "UseRequest")
    d.scalar("UseRequest.lattice_a", text="row2.G")
    d.cell("Lattice.width", [("lattice_id", "row2.G")], "u", rat=F(2))
    d.cell("Lattice.offset", [("lattice_id", "row2.G")], "u", rat=F(0))
    return d


def edge_writer(ap, edge_id="I-T1", from_run="d" * 32, command="use"):
    return WriterContext("edge", ap.digest, edge_id=edge_id, from_run=from_run, to_command=command)


class Writers(unittest.TestCase):
    def refused(self, doc, writer, approved=AP):
        result = run(doc, writer, approved)
        self.assertEqual(result.checks(), {"unauthorized-writer"})
        self.assertIsNone(result.payload)

    def test_output_needs_the_owners_job(self):
        out = terminal_doc("valid", 3)
        self.refused(out, sf.fixture_writer(AP, "row1"))                                  # a fixture
        self.refused(out, sf.job_writer(AP, "TF", "row1"))                                # another program
        self.refused(out, WriterContext("invocation", "0" * 64, component="TT", command="row1", run_id="1" * 32))
        self.refused(out, sf.job_writer(AP, "TT", "row1", run_id="not-a-run"))
        self.refused(out, {"kind": "invocation", "component": "TT"})                     # not a WriterContext

    def test_same_program_other_job(self):
        d = fit_doc(bundle="FitRowsResult")
        self.refused(d, sf.job_writer(AP, "TF", "fit-set"))
        self.assertTrue(run(d, sf.job_writer(AP, "TF", "fit-rows")).accepted)

    def test_input_writers(self):
        self.refused(fit_doc(), sf.job_writer(AP, "TF", "fit-rows"))                     # a job into an input
        self.refused(fit_doc(), sf.fixture_writer(AP, "fit-set"))                         # another stage's command
        self.refused(fit_doc(), sf.fixture_writer(AP, "fit-rows", sha="not-a-sha"))
        self.refused(fit_doc(), WriterContext("fixture", "0" * 64, fixture_document_sha256="a" * 64,
                                              to_command="fit-rows"))

    def test_edge_writers(self):
        ap = routing_approved()
        self.assertTrue(run(use_doc(ap), edge_writer(ap), ap).accepted)
        self.refused(use_doc(ap), edge_writer(ap, "I-T9"), ap)
        self.refused(use_doc(ap), edge_writer(ap, from_run="xyz"), ap)
        self.refused(use_doc(ap), sf.fixture_writer(ap, "use"), ap)                       # no fixture writer here

    def test_assembled_writers(self):
        ap = routing_approved()
        good = WriterContext("assembled", ap.digest, to_command="use", contributors=(edge_writer(ap),))
        self.assertTrue(run(use_doc(ap), good, ap).accepted)
        bad = WriterContext("assembled", ap.digest, to_command="use",
                            contributors=(edge_writer(ap), edge_writer(ap, "I-T9")))
        self.refused(use_doc(ap), bad, ap)
        self.refused(use_doc(ap), WriterContext("assembled", ap.digest, to_command="use"), ap)

    def test_forged_source_refs_grant_nothing(self):
        out = terminal_doc("valid", 3)
        out.p["sources"].append(source_ref("x", "TerminalSpan", [kp("terminal_id", "t")], origin="fixture"))
        self.refused(out, sf.job_writer(AP, "TF", "row1"))

    def test_producers_are_enforced(self):
        """J-3: the writer must be a permitted producer of every table it supplies."""
        ap = routing_approved(t1_producer=False)                                          # T2 Lattice: fixture, T2
        result = run(use_doc(ap), edge_writer(ap), ap)
        self.assertEqual(result.checks(), {"unauthorized-writer"})
        self.assertEqual({r.table for r in result.rejections}, {"Lattice"})


# ================================================================ one case for every rejection site
def _d(fn):
    return fn


CASES = []


def case(name, *expected):
    def register(fn):
        CASES.append((name, fn, frozenset(expected)))
        return fn
    return register


@case("step 1: wrong digest", "ruleset-not-approved")
def _():
    d = fit_doc()
    d.p["ruleset_sha256"] = "0" * 64
    return d, FIT, AP


@case("step 1: unknown rule set", "ruleset-not-approved")
def _():
    d = fit_doc()
    d.p["ruleset_id"] = "test.nope"
    return d, FIT, AP


@case("unknown bundle", "unknown-tag")
def _():
    d = fit_doc()
    d.p["bundle"] = "Nope"
    return d, FIT, AP


@case("record_id used twice", "duplicate")
def _():
    d = fit_doc()
    d.p["records"][1]["record_id"] = d.p["records"][0]["record_id"]
    d.cell("Sound.start", sound_key("row2", 0, 0), "u", rat=F(0))["record_id"] = "x1"
    return d, FIT, AP


@case("unknown record kind", "unknown-tag")
def _():
    d = fit_doc()
    d._add("blob", "Row")
    return d, FIT, AP


@case("cell of an unknown column", "unknown-tag")
def _():
    d = fit_doc()
    d.cell("Sound.colour", sound_key("row2", 0, 0), text="red")
    return d, FIT, AP


@case("cell of a table outside the bundle", "unknown-tag")
def _():
    d = fit_doc()
    d.cell("BoundarySet.mode", [("set_id", "s")], text="G")
    return d, FIT, AP


@case("key column sent as a cell", "key-tagged")
def _():
    d = fit_doc()
    d.cell("Sound.row_id", sound_key("row2", 0, 0), text="row2")
    return d, FIT, AP


@case("row record of an unknown table", "unknown-tag")
def _():
    d = fit_doc()
    d.row("Nope", [("x", "y")])
    return d, FIT, AP


@case("scalar of another bundle", "unknown-tag")
def _():
    d = fit_doc()
    d.scalar("FitSetRequest.modes", list=[V(text="G")])
    return d, FIT, AP


@case("key parts in the wrong order", "bad-key")
def _():
    d = fit_doc()
    d.cell("Sound.start", [("group_index", 0), ("row_id", "row2"), ("sound_index", 0)], "u", rat=F(0))
    return d, FIT, AP


@case("key part of the wrong kind", "bad-key")
def _():
    d = fit_doc()
    d.cell("Sound.start", [("row_id", "row2"), ("group_index", "0"), ("sound_index", 0)], "u", rat=F(0))
    return d, FIT, AP


@case("scalar record with a key", "bad-key")
def _():
    d = fit_doc()
    d.scalar("FitRowsRequest.modes", list=[V(text="G")])["key"] = [kp("row_id", "row2")]
    return d, FIT, AP


@case("row record with a value", "wrong-type")
def _():
    d = fit_doc()
    d.row("Row", [("row_id", "row2")])["text"] = "A"
    return d, FIT, AP


@case("two empty-table records", "duplicate")
def _():
    d = opt_doc()
    d.empty("Note")
    d.empty("Note")
    return d, OPT, AP


@case("value of the wrong kind", "wrong-type")
def _():
    d = fit_doc()
    rec = d.p["records"][1]
    del rec["rat"]
    rec["text"] = "0"
    return d, FIT, AP


@case("list item of the wrong kind", "wrong-type")
def _():
    d = fit_doc()
    d.p["records"][-1]["list"] = [V(int=1)]
    return d, FIT, AP


@case("ENUM value outside its values", "bad-enum")
def _():
    d = fit_doc()
    d.p["records"][0]["text"] = "C"
    return d, FIT, AP


@case("S.C constraint broken", "constraint")
def _():
    return merge_doc(((("a", F(2), F(-1))), ("b", F(3), F(1)))), MERGE, AP


@case("POS value 0", "wrong-type")
def _():
    return terminal_doc("valid", 0), TERM, AP


@case("wrong unit", "wrong-unit")
def _():
    d = fit_doc()
    d.p["records"][1]["unit"] = "abs1"
    return d, FIT, AP


@case("missing unit", "wrong-unit")
def _():
    d = fit_doc()
    del d.p["records"][1]["unit"]
    return d, FIT, AP


@case("the same cell twice", "duplicate")
def _():
    d = fit_doc()
    d.cell("Row.phase", [("row_id", "row2")], text="A")
    return d, FIT, AP


@case("two values for one cell", "conflict")
def _():
    d = fit_doc()
    d.cell("Row.phase", [("row_id", "row2")], text="B")
    return d, FIT, AP


@case("two values for one scalar", "conflict")
def _():
    d = fit_doc()
    d.scalar("FitRowsRequest.modes", list=[V(text="G")])
    return d, FIT, AP


@case("required column absent", "missing-required")
def _():
    d = fit_doc()
    d.p["records"].remove(d.p["records"][2])
    return d, FIT, AP


@case("relation broken", "relation")
def _():
    d = fit_doc()
    d.p["records"][2]["rat"] = F(-1)
    return d, FIT, AP


@case("SourceRef with a bad digest", "wrong-type")
def _():
    d = merge_doc(sourced=True)
    d.p["sources"][0]["source_document_sha256"] = "XYZ"
    return d, MERGE, AP


@case("SourceRef with an unknown origin", "bad-enum")
def _():
    d = merge_doc(sourced=True)
    d.p["sources"][0]["origin"] = "elsewhere"
    return d, MERGE, AP


@case("upstream SourceRef without its run", "condition")
def _():
    d = merge_doc(sourced=True)
    del d.p["sources"][0]["source_run"]
    return d, MERGE, AP


@case("SourceRef with a bad run", "wrong-type")
def _():
    d = merge_doc(sourced=True)
    d.p["sources"][0]["source_run"] = "xyz"
    return d, MERGE, AP


@case("ref_id used twice", "duplicate")
def _():
    d = merge_doc(sourced=True)
    d.p["sources"][1]["ref_id"] = "s-a"
    return d, MERGE, AP


@case("the same source link twice", "duplicate")
def _():
    d = merge_doc(sourced=True)
    d.p["sources"].append(dict(d.p["sources"][0], ref_id="s-copy"))
    return d, MERGE, AP


@case("SourceRef of a row that does not exist", "missing-reference")
def _():
    d = merge_doc(sourced=True)
    d.p["sources"].append(source_ref("s-z", "Lattice", [kp("lattice_id", "z")]))
    return d, MERGE, AP


@case("record naming an unknown SourceRef", "missing-reference")
def _():
    d = merge_doc(sourced=True)
    d.p["records"][0]["source_refs"] = ["s-nope"]
    return d, MERGE, AP


@case("record naming another row's SourceRef", "bad-reference")
def _():
    d = merge_doc(sourced=True)
    d.p["records"][0]["source_refs"] = ["s-b"]
    return d, MERGE, AP


@case("foreign key partly present", "bad-reference")
def _():
    d = keys_doc(("R3", 1))
    d.cell("Ref.g_row", [("ref_id", "x")], text="R2")
    return d, KEYS, AP


@case("foreign key without its target row", "missing-reference")
def _():
    return keys_doc(("R2", 1)), KEYS, AP


@case("required scalar absent", "cardinality")
def _():
    d = fit_doc()
    d.p["records"].pop()
    return d, FIT, AP


@case("empty-table record together with rows", "cardinality")
def _():
    d = opt_doc()
    d.empty("Note")
    d.cell("Note.text", [("note_id", "n1")], text="hello")
    return d, OPT, AP


@case("required table field absent", "cardinality")
def _():
    d = fit_doc(n=0)
    return d, FIT, AP


@case("too many rows", "cardinality")
def _():
    return merge_doc(((("a", F(2), F(0))), ("b", F(3), F(1)), ("c", F(5), F(0)))), MERGE, AP


@case("writer not a producer of a table", "unauthorized-writer")
def _():
    rules, ref = fx.p01_rules()
    fx.one(rules, "tables", table="Chain")["producers"] = ["P02"]
    ap = sf.approve(rules, ref)
    d = Doc(ap, "project01.io", "DescribeRequest")
    d.cell("Chain.n", [("chain_id", "c1")], "unit(n)", int=6)
    d.cell("Chain.cuts", [("chain_id", "c1")], "unit(n)", list=[V(int=3)])
    return d, sf.fixture_writer(ap, "describe"), ap


@case("owner not a consumer of an input table", "unauthorized-reader")
def _():
    rules, ref = fx.p01_rules()
    fx.one(rules, "tables", table="Chain")["consumers"] = ["P09"]
    ap = sf.approve(rules, ref)
    d = Doc(ap, "project01.io", "DescribeRequest")
    d.cell("Chain.n", [("chain_id", "c1")], "unit(n)", int=6)
    d.cell("Chain.cuts", [("chain_id", "c1")], "unit(n)", list=[V(int=3)])
    return d, sf.fixture_writer(ap, "describe"), ap


@case("output section written by a fixture", "unauthorized-writer")
def _():
    return terminal_doc("valid", 3), sf.fixture_writer(AP, "row1"), AP


POSITIVE = []


def positive(name):
    def register(fn):
        POSITIVE.append((name, fn))
        return fn
    return register


@positive("either-scope foreign key proved by a SourceRef to an upstream row")
def _():
    d = keys_doc(("R3", 1))
    d.cell("Ref.g_row", [("ref_id", "x")], text="R9")
    d.cell("Ref.g_index", [("ref_id", "x")], int=4)
    ref = source_ref("u1", "Ref", [kp("ref_id", "x")])
    ref.update(source_table="Group", source_key=[kp("row_id", "R9"), kp("group_index", 4)])
    d.p["sources"].append(ref)
    return d, KEYS, AP


@positive("optional foreign key with both columns absent")
def _():
    d = keys_doc(("R3", 1))
    d.row("Ref", [("ref_id", "x")])
    return d, KEYS, AP


@positive("records naming their own row's SourceRef")
def _():
    d = merge_doc(sourced=True)
    d.p["records"][0]["source_refs"] = ["s-a"]
    return d, MERGE, AP


class RejectionSites(unittest.TestCase):
    def test_each_case_gives_exactly_its_rejections(self):
        for name, build, expected in CASES:
            with self.subTest(name):
                doc, writer, approved = build()
                result = sort(approved, doc.bytes(), writer)
                self.assertEqual(result.checks(), expected, [(r.check, r.record_id, r.reason) for r in result.rejections])
                self.assertIsNone(result.payload)                                       # S.V6
                self.assertIsNone(result.document)

    def test_positive_variants_are_accepted(self):
        for name, build in POSITIVE:
            with self.subTest(name):
                doc, writer, approved = build()
                result = sort(approved, doc.bytes(), writer)
                self.assertTrue(result.accepted, [(r.check, r.reason) for r in result.rejections])

    def test_infra01_errors_are_raised_unchanged(self):
        data = fit_doc().bytes()
        with self.assertRaises(MalformedJSON):
            sort(AP, data[:-1], FIT)
        with self.assertRaises(UnsupportedNumber):
            sort(AP, data.replace(b'"int":0', b'"int":0.5', 1), FIT)
        broken = fit_doc()
        broken.p["records"][0]["colour"] = "red"
        with self.assertRaises(SchemaError):
            sort(AP, broken.bytes(), FIT)


# ================================================================ S.V3, placements, CSV
class Properties(unittest.TestCase):
    def test_shuffled_records_give_the_same_payload_and_bytes(self):
        base = run(fit_doc(n=5), FIT)
        rnd = random.Random(20261128)
        for _ in range(20):
            d = fit_doc(n=5)
            rnd.shuffle(d.p["records"])
            again = run(d, FIT)
            self.assertEqual(again.payload, base.payload)
            self.assertEqual(again.document, base.document)

    def test_document_is_canonical_and_decodes(self):
        result = run(merge_doc(sourced=True), MERGE)
        doc = AP.schemas["test.merge"].decode(result.document, require_canonical=True)
        self.assertEqual(doc.payload, result.payload)

    def test_placements(self):
        d = fit_doc(n=1)
        result = run(d, FIT)
        self.assertEqual({p.record_id for p in result.placements}, {r["record_id"] for r in d.p["records"]})
        cells = {(p.field, p.key, p.column) for p in result.placements if p.column}
        self.assertEqual(cells, {("rows", "row_id=row2", "phase"), ("sounds", "row_id=row2, group_index=0, sound_index=0",
                                                                    "start"),
                                 ("sounds", "row_id=row2, group_index=0, sound_index=0", "end")})

    def test_rejections_csv(self):
        d = fit_doc()
        d.p["records"][0]["text"] = "=cmd()"
        lines = rejections_csv(run(d, FIT)).decode("utf-8").splitlines()
        self.assertEqual(lines[0], "rejection_id,check,record_id,table,key,column,rule_id,expected,actual,reason")
        self.assertEqual(len(lines), 2)
        self.assertIn("'=cmd()", lines[1])

    def test_sort_does_not_change_its_inputs(self):
        before = copy.deepcopy(AP.payload)
        run(fit_doc(), FIT)
        self.assertEqual(AP.payload, before)


if __name__ == "__main__":
    unittest.main()
