"""INFRA-03 S-5: S.OP.TAG and the round trip S.V2 (README §G.4.4.5, §G.4.4.6).

S.V2: SORT(TAG(p)) = normalize(p). It is checked on:
- real PROJECT-01 payloads, computed with PROJECT-01's own accepted functions
  (project01_ordered_units.core): every request and result bundle, many inputs;
- the acceptance-example payloads of the test rule sets (all record kinds,
  all-key tables, empty tables, absent optional fields, empty lists, scalars,
  index columns, SourceRef rows).
The master-example payloads (fixture M, PROJECT-02 onwards) follow with those
projects' approved rule sets.
"""

import itertools
import random
import unittest
from fractions import Fraction as F

from machine_exchange import SchemaError
from machine_sorter.sorter import sort
from machine_sorter.tagged import read_tagged
from machine_sorter.tagger import normalize, tag, tag_bytes
from machine_sorter.tests import sort_fixtures as sf
from machine_sorter.tests.test_sorter import AP, AP01
from project01_ordered_units import core

COMMAND_OF = {"Describe": "describe", "EqualPartitions": "equal-partitions", "Refine": "refine",
              "JoinMeet": "join-meet", "Count": "count"}


def writer_for(approved, schema, bundle):
    spec = schema.bundles[bundle]
    if spec.role == "output":
        return sf.job_writer(approved, spec.owner, spec.command)
    return sf.fixture_writer(approved, spec.command)


def chain_rows(cid, chain):
    blocks, start = [], 0
    for i, length in enumerate(chain.composition):
        blocks.append({"type": "Block", "chain_id": cid, "block_index": i, "start": start, "length": length})
        start += length
    props = {"type": "ChainProperties", "chain_id": cid, "block_count": chain.block_count,
             "is_equal": chain.is_equal(), "composition": list(chain.composition)}
    if chain.is_equal():
        props["block_length"] = chain.block_length()
    return {"type": "Chain", "chain_id": cid, "n": chain.n, "cuts": list(chain.cuts)}, blocks, props


def described(bundle, chains):
    p = {"type": bundle, "chains": [], "blocks": [], "properties": []}
    for cid, chain in chains:
        c, blocks, props = chain_rows(cid, chain)
        p["chains"].append(c)
        p["blocks"] += blocks
        p["properties"].append(props)
    return p


def p01_payloads():
    """(bundle, payload) pairs computed with the accepted PROJECT-01 core."""
    out = []
    for n in range(1, 6):
        chains = [(f"c{i}", core.SegmentedChain(n, cuts)) for i, cuts in enumerate(core.all_cut_sets(n))]
        out.append(("DescribeResult", described("DescribeResult", chains)))
        out.append(("DescribeRequest", {"type": "DescribeRequest", "chains": [
            {"type": "Chain", "chain_id": cid, "n": ch.n, "cuts": list(ch.cuts)} for cid, ch in chains]}))
        out.append(("DescribeRequest", {"type": "DescribeRequest", "compositions": [
            {"type": "Composition", "chain_id": cid, "parts": list(ch.composition)} for cid, ch in chains]}))
    for n in range(1, 9):
        out.append(("EqualPartitionsRequest", {"type": "EqualPartitionsRequest", "n": n}))
        out.append(("EqualPartitionsRequest", {"type": "EqualPartitionsRequest", "n": n, "d": core.divisors(n)[-1]}))
        out.append(("EqualPartitionsResult", described("EqualPartitionsResult", [
            (f"d{ch.block_length()}", ch) for ch in core.equal_partitions(n)])))
        out.append(("CountRequest", {"type": "CountRequest", "n": n}))
        out.append(("CountResult", {"type": "CountResult", "counts": [
            {"type": "Count", "n": n, "partitions": core.count_partitions(n),
             "equal_partitions": core.count_equal_partitions(n)}]}))
    n = 4
    chains = [(f"c{i}", core.SegmentedChain(n, cuts)) for i, cuts in enumerate(core.all_cut_sets(n))]
    pairs = list(itertools.combinations(range(len(chains)), 2))[:12]
    chain_table = [{"type": "Chain", "chain_id": cid, "n": ch.n, "cuts": list(ch.cuts)} for cid, ch in chains]
    pair_table = [{"type": "ChainPair", "pair_id": f"p{a}-{b}", "a_chain_id": f"c{a}", "b_chain_id": f"c{b}"}
                  for a, b in pairs]
    for bundle in ("RefineRequest", "JoinMeetRequest"):
        out.append((bundle, {"type": bundle, "chains": chain_table, "pairs": pair_table}))
    out.append(("RefineResult", {"type": "RefineResult", "refinements": [
        {"type": "Refinement", "pair_id": f"p{a}-{b}", "a_refines_b": chains[a][1].refines(chains[b][1]),
         "b_refines_a": chains[b][1].refines(chains[a][1])} for a, b in pairs]}))
    jm_chains, jm_rows = list(chain_table), []
    for a, b in pairs:
        j, m = chains[a][1].join(chains[b][1]), chains[a][1].meet(chains[b][1])
        jm_chains += [{"type": "Chain", "chain_id": f"p{a}-{b}.join", "n": n, "cuts": list(j.cuts)},
                      {"type": "Chain", "chain_id": f"p{a}-{b}.meet", "n": n, "cuts": list(m.cuts)}]
        jm_rows.append({"type": "JoinMeet", "pair_id": f"p{a}-{b}", "join_id": f"p{a}-{b}.join",
                        "meet_id": f"p{a}-{b}.meet"})
    out.append(("JoinMeetResult", {"type": "JoinMeetResult", "chains": jm_chains, "joinmeet": jm_rows}))
    return out


def example_payloads():
    """(ruleset, bundle, payload) of the test rule sets: every record kind and edge case."""
    ref = {"type": "SourceRef", "ref_id": "s1", "derived_table": "Lattice",
           "derived_key": [sf.kp("lattice_id", "a")], "role": "lattice_a", "origin": "upstream",
           "source_document_sha256": "b" * 64, "source_run": "c" * 32, "source_table": "Lattice",
           "source_key": [sf.kp("lattice_id", "row2.G")]}
    lattices = [{"type": "Lattice", "lattice_id": "b", "width": F(3), "offset": F(1)},
                {"type": "Lattice", "lattice_id": "a", "width": F(2), "offset": F(0)}]
    return [
        ("test.fitting", "FitRowsRequest", {
            "type": "FitRowsRequest", "modes": ["G", "S"], "rows": [{"type": "Row", "row_id": "row2", "phase": "A"}],
            "sounds": [{"type": "Sound", "row_id": "row2", "group_index": g, "sound_index": s, "start": F(4 * g + s),
                        "end": F(4 * g + s + 1), **({"attribute": "x"} if s else {})}
                       for g in (1, 0) for s in (2, 0, 1)]}),
        ("test.fitting", "FitSetRequest", {"type": "FitSetRequest", "sets": [
            {"type": "BoundarySet", "set_id": "s0", "mode": "given", "points": []},
            {"type": "BoundarySet", "set_id": "s1", "mode": "G", "points": [F(1, 3)]}]}),
        ("test.merge", "MergeRequest", {"type": "MergeRequest", "lattices": lattices, "lattice_a": "a",
                                        "lattice_b": "b", "cycle_start": F(-7, 2), "sources": [ref]}),
        ("test.merge", "MergeRequest", {"type": "MergeRequest", "lattices": lattices, "lattice_a": "a",
                                        "lattice_b": "b", "sources": []}),
        ("test.journey", "JourneyRequest", {"type": "JourneyRequest",
                                            "states": [{"type": "State", "state": s} for s in ("B", "A", "A1")],
                                            "edges": [{"type": "Edge", "from_state": "A1", "to_state": "B"},
                                                      {"type": "Edge", "from_state": "A", "to_state": "A1"}],
                                            "path": [{"type": "PathStep", "step_index": i, "state": s}
                                                     for i, s in enumerate(("A", "A1", "B"))]}),
        ("test.terminal", "Row1Result", {"type": "Row1Result", "terminal": [
            {"type": "TerminalSpan", "terminal_id": "t", "status": "valid", "n1": 4}]}),
        ("test.terminal", "Row1Result", {"type": "Row1Result", "terminal": [
            {"type": "TerminalSpan", "terminal_id": "t", "status": "off-grid"}]}),
        ("test.keys", "KeysRequest", {"type": "KeysRequest",
                                      "groups": [{"type": "Group", "row_id": "R2", "group_index": 0}],
                                      "sounds": [{"type": "Sound", "row_id": "R2", "group_index": 0, "sound_index": 0}],
                                      "refs": [{"type": "Ref", "ref_id": "x"},
                                               {"type": "Ref", "ref_id": "y", "g_row": "R2", "g_index": 0}]}),
        ("test.optional", "OptRequest", {"type": "OptRequest", "label": "L"}),
        ("test.optional", "OptRequest", {"type": "OptRequest", "label": "L", "notes": []}),
        ("test.optional", "OptResult", {"type": "OptResult", "notes": [{"type": "Note", "note_id": "n", "text": ""}]}),
    ]


def round_trip(approved, rs, payload):
    schema = approved.schemas[rs]
    data = tag_bytes(approved, rs, payload)
    result = sort(approved, data, writer_for(approved, schema, payload["type"]))
    return data, result


class RoundTrip(unittest.TestCase):
    def check(self, approved, rs, payload):
        data, result = round_trip(approved, rs, payload)
        self.assertTrue(result.accepted, [(r.check, r.reason) for r in result.rejections])
        self.assertEqual(result.payload, normalize(approved.schemas[rs], payload))
        return data, result

    def test_s_v2_on_project01_payloads(self):
        payloads = p01_payloads()
        self.assertGreater(len(payloads), 50)
        for bundle, payload in payloads:
            with self.subTest(bundle=bundle, rows=sum(len(v) for v in payload.values() if isinstance(v, list))):
                self.check(AP01, "project01.io", payload)

    def test_s_v2_on_example_payloads(self):
        for rs, bundle, payload in example_payloads():
            with self.subTest(rs=rs, bundle=bundle):
                self.check(AP, rs, payload)

    def test_canonical_payloads_round_trip_byte_for_byte(self):
        """For a payload already in canonical order, the document is byte-for-byte that of the payload."""
        for bundle, payload in p01_payloads()[:20]:
            schema = AP01.schemas["project01.io"]
            canon = normalize(schema, payload)
            _, result = self.check(AP01, "project01.io", canon)
            self.assertEqual(result.document, schema.encode(canon))

    def test_shuffled_rows_tag_identically(self):
        rnd = random.Random(7)
        for rs, bundle, payload in example_payloads():
            shuffled = {k: (rnd.sample(v, len(v)) if isinstance(v, list) and k != "modes" else v)
                        for k, v in payload.items()}
            self.assertEqual(tag_bytes(AP, rs, shuffled), tag_bytes(AP, rs, payload))


class Placement(unittest.TestCase):
    """S.V4: placement correspondence between records and the payload."""

    def test_s_v4(self):
        cases = [(AP01, "project01.io", p) for _, p in p01_payloads()] + [(AP, rs, p) for rs, _, p in example_payloads()]
        for approved, rs, payload in cases:
            schema = approved.schemas[rs]
            norm = normalize(schema, payload)
            doc = tag(approved, rs, payload)
            bundle = schema.bundles[payload["type"]]
            cells, rows_with_records, scalars, empties = set(), set(), set(), set()
            for rec in doc["records"]:
                key = tuple(next(v for k, v in part.items() if k in ("int", "rat", "text")) for part in rec.get("key", ()))
                if rec["kind"] == "cell":
                    table, _, column = rec["tag"].partition(".")
                    self.assertNotIn((table, key, column), cells)
                    cells.add((table, key, column))
                    rows_with_records.add((table, key))
                elif rec["kind"] == "row":
                    rows_with_records.add((rec["tag"], key))
                elif rec["kind"] == "scalar":
                    scalars.add(rec["tag"].partition(".")[2])
                else:
                    empties.add(rec["tag"])
            want_cells, want_rows, want_empty = set(), set(), set()
            for f in bundle.fields.values():
                if f.kind != "table" or f.name not in norm:
                    continue
                spec = schema.tables[f.table]
                if not norm[f.name]:
                    want_empty.add(f.table)
                for row in norm[f.name]:
                    key = tuple(row[k] for k in spec.key)
                    want_rows.add((f.table, key))
                    want_cells |= {(f.table, key, c) for c in row if c != "type" and c not in spec.key}
            with self.subTest(rs=rs, bundle=payload["type"]):
                self.assertEqual(cells, want_cells)                              # cell records <-> non-key cells
                self.assertEqual(rows_with_records, want_rows)                   # every row from a record
                self.assertEqual(scalars, {f.name for f in bundle.fields.values() if f.kind == "scalar" and f.name in norm})
                self.assertEqual(empties, want_empty)
                result = sort(approved, tag_bytes(approved, rs, payload), writer_for(approved, schema, payload["type"]))
                self.assertEqual({p.record_id for p in result.placements}, {r["record_id"] for r in doc["records"]})


class Tagging(unittest.TestCase):
    def test_record_kinds(self):
        doc = tag(AP, "test.journey", example_payloads()[4][2])
        kinds = [(r["kind"], r["tag"]) for r in doc["records"]]
        self.assertEqual(kinds.count(("row", "State")), 3)
        self.assertEqual(kinds.count(("row", "Edge")), 2)
        self.assertEqual(kinds.count(("cell", "PathStep.state")), 3)
        opt = tag(AP, "test.optional", example_payloads()[9][2])
        self.assertIn(("empty-table", "Note"), [(r["kind"], r["tag"]) for r in opt["records"]])
        self.assertNotIn("Note", [r["tag"] for r in tag(AP, "test.optional", example_payloads()[8][2])["records"]])

    def test_units_and_source_refs(self):
        doc = tag(AP, "test.merge", example_payloads()[2][2])
        width = next(r for r in doc["records"] if r["tag"] == "Lattice.width")
        self.assertEqual(width["unit"], "u")
        ident = next(r for r in doc["records"] if r["tag"] == "MergeRequest.lattice_a")
        self.assertNotIn("unit", ident)
        attached = [r for r in doc["records"] if "source_refs" in r]
        self.assertEqual([(r["tag"], r["source_refs"]) for r in attached], [("Lattice.width", ["s1"])])   # first record of row a: columns in position order

    def test_tag_is_deterministic_and_valid(self):
        for rs, bundle, payload in example_payloads():
            data = tag_bytes(AP, rs, payload)
            self.assertEqual(data, tag_bytes(AP, rs, payload))
            self.assertEqual(read_tagged(data).payload["bundle"], bundle)

    def test_tag_refuses_an_invalid_payload(self):
        with self.assertRaises(SchemaError):
            tag(AP, "test.terminal", {"type": "Row1Result", "terminal": [
                {"type": "TerminalSpan", "terminal_id": "t", "status": "unknown-status"}]})

    def test_normalize_keeps_order_inside_values(self):
        schema = AP.schemas["test.fitting"]
        p = example_payloads()[0][2]
        norm = normalize(schema, p)
        self.assertEqual(norm["modes"], ["G", "S"])
        self.assertEqual([(s["group_index"], s["sound_index"]) for s in norm["sounds"]],
                         [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)])
        self.assertEqual(p["sounds"][0]["group_index"], 1)                       # the input is not changed


if __name__ == "__main__":
    unittest.main()
