"""INFRA-03 S-6: ROUTE (6a), ASSEMBLE (6b), STORE (6c), LOAD (6d), with the N-1 ... N-5 corrections.

Every result is checked against an expected value written here by hand, from the README
requirement and the planned producer outputs (test-only rule sets: route_fixtures). All
producer outputs come from real runs through the accepted INFRA-02 runner.

The verification chain (ChatGPT, review of S-6): verified section -> exact routed contribution
-> exact assembled request -> exact stored section -> verified ledger and contributor records.
No step accepts an object from the previous one: each re-derives what it uses from verified
bytes (ROUTE loads by address, ASSEMBLE builds its contributions, STORE assembles its request).
"""

import copy
import dataclasses
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from fractions import Fraction as F

from machine_exchange import encode_document, sha256_hex
from machine_sorter.router import (BLOCKED, ROUTED, ROUTING_ERROR, AssemblyPlan, EdgeSource, FixtureSource, assemble,
                                   route, verify_sources)
from machine_sorter.store import (ANCHORED, BOUNDARIES, LEDGER_REGISTRY, UNANCHORED, SectionStore, StoreRefused,
                                  _Crash)
from machine_sorter.tagger import tag_bytes
from machine_sorter.tests import route_fixtures as rf
from machine_sorter.tests import sort_fixtures as sf
from machine_sorter.tests.sort_fixtures import Doc

ROOT = pathlib.Path(__file__).resolve().parents[2]
FIX_M, FIX_TWIN = "a" * 64, "b" * 64
AP = sf.approve(*rf.route_rules())
RA, RB, RC, RD = (AP.schemas[r] for r in ("test.ra", "test.rb", "test.rc", "test.rd"))
OTHER = sf.approve(*sf.example_rules()).schemas["test.optional"]                  # not in AP
LAB = RUNS = TMP = None


def setUpModule():
    global LAB, RUNS, TMP
    TMP = tempfile.mkdtemp(prefix="s6-")
    LAB = rf.Lab(TMP, AP)
    plans = {
        "M": ("RA", RA, rf.make_request(), RA, rf.make_result(fixture_sha=FIX_M)),
        "twin": ("RA", RA, rf.make_request(tag="t"), RA, rf.make_result(fixture_sha=FIX_TWIN)),
        "S-only": ("RA", RA, rf.make_request(tag="s"), RA, rf.make_result(fits=("row2.S", "row3.S"))),
        "unconstrained": ("RA", RA, rf.make_request(tag="u"), RA, rf.make_result(unconstrained=("row2.G",))),
        "no-lattices": ("RA", RA, rf.make_request(tag="n"), RA,
                        rf.make_result(fits=("row2.G",), unconstrained=("row2.G",))),
        "negative": ("RA", RA, rf.make_request(tag="o"), RA, rf.make_result(offset=F(-1))),
        "duplicate-rows": ("RA", RA, rf.make_request(tag="d"), RA, dict(
            rf.make_result(), rows=[{"type": "Row", "row_id": "row2", "phase": "A"}] * 2)),
        "count": ("RD", RD, {"type": "CountRequest", "n": 6}, RD,
                  {"type": "CountResult", "counts": [{"type": "Count", "n": 6, "total": 32}]}),
        "foreign": ("RD", RD, {"type": "CountRequest", "n": 7}, RA, rf.make_result()),     # RD answers in RA's schema
        "unknown-schema": ("RD", RD, {"type": "CountRequest", "n": 8}, OTHER,
                           {"type": "OptResult", "notes": []}),                    # a schema of other rules
        "use": ("RB", RB, {"type": "UseRequest", "lattice_a": "a", "lattices": [
            {"type": "Lattice", "lattice_id": "a", "width": F(2), "offset": F(0)}]}, RB,
            {"type": "UseResult", "lattices": [{"type": "Lattice", "lattice_id": "a", "width": F(2), "offset": F(0)}]}),
    }
    requests = {k: LAB.plan(comp, rs, req, ans_s, ans) for k, (comp, rs, req, ans_s, ans) in plans.items()}
    LAB.start()
    RUNS = {}
    for key, (comp, rs, _, ans_s, _) in plans.items():
        command = {"RA": "make", "RD": "count", "RB": "use"}[comp]
        RUNS[key] = LAB.run(comp, command, requests[key], rs, ans_s)
    RUNS["M-again"] = LAB.run("RA", "make", requests["M"], RA, RA)                    # same request, a new run
    RUNS["use-as-collect"] = LAB.run("RB", "collect", requests["use"], RB, RB)        # same program, another job
    RUNS["fails"] = LAB.run("RA", "make", RA.encode(rf.make_request(tag="z")), RA, RA)  # unplanned: the program fails


def tearDownModule():
    shutil.rmtree(TMP, ignore_errors=True)


def new_store(name, **kw):
    return SectionStore(pathlib.Path(TMP) / "stores" / name, **kw)


def snapshot(store):
    root = store.root
    return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*") if p.is_file()} if root.exists() else {}


def stored(store, key, approved=AP):
    result, invocation = RUNS[key]
    s = store.store_output(approved, LAB.runner, result, invocation)
    return s, store.load(s.ruleset_id, s.bundle, s.instance_id, approved=approved)


def fixture_source(ruleset_id, payload, approved=AP):
    data = tag_bytes(approved, ruleset_id, payload)
    return FixtureSource(data, sha256_hex(data))


def pair_fixture(label=True, lattice_cell=False):
    d = Doc(AP, "test.rc", "PairRequest")
    if label:
        d.scalar("PairRequest.label", text="L1")
    if lattice_cell:
        d.cell("Lattice.width", [("lattice_id", "row2.G")], "u", rat=F(2))
    data = d.bytes()
    return FixtureSource(data, sha256_hex(data))


def write_chain(store, entries):
    """Rewrite the ledger from entry payloads, as valid canonical entries with a correct chain (an
    UNANCHORED rewrite: exactly the stated difference is what LOAD must find)."""
    folder = store.root / "ledger"
    for p in folder.glob("*.json"):
        p.unlink()
    previous = None
    for i, e in enumerate(entries, 1):
        e = {k: v for k, v in e.items() if k != "previous_entry_sha256"}
        if previous is not None:
            e["previous_entry_sha256"] = previous
        data = encode_document(e, LEDGER_REGISTRY, allowed={"SectionRecord"})
        (folder / f"{i:06d}.json").write_bytes(data)
        previous = sha256_hex(data)


def link_dir(target, link):
    try:
        if sys.platform == "win32":
            import _winapi
            _winapi.CreateJunction(str(target), str(link))
        else:
            os.symlink(target, link, target_is_directory=True)
    except OSError as exc:
        raise unittest.SkipTest(f"cannot create a link here: {exc}")


def variant(change):
    """An approved variant of the route rules (each a valid rule set) changed by change(rules)."""
    rules, ref = rf.route_rules()
    change(rules)
    return sf.approve(rules, ref)


class StoreCase(unittest.TestCase):
    def setUp(self):
        self.store = new_store(self.id())
        self.instances = {}

    def inst(self, key, approved=AP):
        """Each run is stored once per store (a second STORE is correctly refused: section-exists)."""
        if key not in self.instances:
            self.instances[key] = stored(self.store, key, approved)[0].instance_id
        return self.instances[key]

    def code(self, fn, *args, **kw):
        with self.assertRaises(StoreRefused) as ctx:
            fn(*args, **kw)
        return ctx.exception.code

    def refused(self, code, fn, *args, **kw):
        before = snapshot(self.store)
        self.assertEqual(self.code(fn, *args, **kw), code)
        self.assertEqual(snapshot(self.store), before, "a refusal leaves everything unchanged")


# ================================================================ 6a ROUTE
class Route(StoreCase):
    def routed(self, key, edge="E-USE", approved=AP, **kw):
        return route(approved, edge, self.store, self.inst(key, approved), to_stage="s1", **kw)

    def test_e_s7a_singleton_selects_exactly_row2_g(self):
        """J-1: the expected object, written independently: the G lattice of the phase-A row, width 2, offset 0."""
        c = self.routed("M")
        self.assertEqual(c.outcome, ROUTED, c.reason)
        values = {r["tag"]: r.get("text", r.get("rat")) for r in c.records}
        self.assertEqual(values, {"UseRequest.lattice_a": "row2.G", "Lattice.width": F(2), "Lattice.offset": F(0)})
        loaded = self.store.load("test.ra", "MakeResult", self.inst("M"))
        (ref,) = c.sources
        self.assertEqual((ref["origin"], ref["role"], ref["source_table"], ref["source_run"], ref["source_document_sha256"]),
                         ("upstream", "lattice_a", "Lattice", loaded.run_id, loaded.sha256))
        self.assertEqual(ref["source_key"], [{"type": "KeyPart", "column": "lattice_id", "text": "row2.G"}])

    def test_j1_a_structurally_valid_rule_can_select_the_wrong_object(self):
        """The phase filter changed from A to B passes S.OP.CHECK, and selects row3.G: only the
        independent expected result (row2.G) reveals it. Each edge is accepted on such examples."""
        def b_not_a(rules):
            next(s for s in rules["edge_steps"] if s["edge_id"] == "E-USE" and s.get("column") == "Row.phase")[
                "values"] = [{"type": "Literal", "text": "B"}]
        wrong = variant(b_not_a)
        c = self.routed("M", approved=wrong)
        self.assertEqual(c.outcome, ROUTED)
        chosen = next(r["text"] for r in c.records if r["tag"] == "UseRequest.lattice_a")
        self.assertEqual(chosen, "row3.G")
        self.assertNotEqual(chosen, "row2.G")

    def test_e_s7b_missing_fit_is_a_routing_error(self):
        c = self.routed("S-only")
        self.assertEqual((c.outcome, c.records), (ROUTING_ERROR, ()))
        self.assertIn("step 6: expected exactly-one, found 0", c.reason)

    def test_e_s7c_unconstrained_is_blocked(self):
        c = self.routed("unconstrained")
        self.assertEqual(c.outcome, BLOCKED)
        self.assertIn("unconstrained", c.reason)

    def test_status_value_neither_ok_nor_blocked(self):
        strict = variant(lambda r: next(s for s in r["edge_steps"] if s["edge_id"] == "E-USE" and s["op"] == "status")
                         .update(blocked_values=[]))
        c = self.routed("unconstrained", approved=strict)
        self.assertEqual(c.outcome, ROUTING_ERROR)
        self.assertIn("neither ok nor blocked", c.reason)

    def test_e_s7d_collections(self):
        c = self.routed("M", "E-ALL")
        self.assertEqual(c.outcome, ROUTED)
        self.assertEqual(sorted({tuple(p["text"] for p in r["key"]) for r in c.records}),
                         [("row2.G",), ("row2.S",), ("row3.G",), ("row3.S",)])
        self.assertEqual(len(c.records), 8)
        c = self.routed("no-lattices", "E-ALL")
        self.assertEqual(c.outcome, ROUTING_ERROR)
        self.assertIn("expected one-or-more, found 0", c.reason)

    def test_zero_tuples_give_an_explicit_empty_table(self):
        c = self.routed("no-lattices", "E-ANY")
        self.assertEqual(c.outcome, ROUTED)
        self.assertEqual([(r["kind"], r["tag"]) for r in c.records], [("empty-table", "Lattice")])
        a = assemble(AP, self.store, AssemblyPlan("test.rb", "GatherRequest", "s1",
                                                  (EdgeSource("E-ANY", self.inst("no-lattices")),), ("E-ANY",)))
        self.assertEqual(a.status, "sorted")
        self.assertEqual(a.sort_result.payload["lattices"], [])

    def test_map_collision(self):
        """Fits joined to their lattices, mapped onto rows keyed by a Fit column: keyed by row_id,
        row2's two fits both map to row2 (ambiguous); keyed by lattice_id, unambiguous."""
        def keyed_by(column):
            def change(rules):
                rules["edge_steps"] = [s for s in rules["edge_steps"] if s["edge_id"] != "E-ALL"] + [
                    {"type": "EdgeStep", "edge_id": "E-ALL", "pipeline": "p", "step": 1, "op": "start", "table": "Fit"},
                    {"type": "EdgeStep", "edge_id": "E-ALL", "pipeline": "p", "step": 2, "op": "join",
                     "table": "Lattice", "on_left": ["Fit.lattice_id"], "on_right": ["Lattice.lattice_id"]},
                    {"type": "EdgeStep", "edge_id": "E-ALL", "pipeline": "p", "step": 3, "op": "expect",
                     "cardinality": "one-or-more"}]
                for m in rules["edge_maps"]:
                    if m["edge_id"] == "E-ALL":
                        m.update(to_key="from-columns", key_columns=[column])
            return variant(change)
        fine, ambiguous = keyed_by("Fit.lattice_id"), keyed_by("Fit.row_id")
        store = new_store(self.id() + "-variants")
        self.assertEqual(route(fine, "E-ALL", store, stored(store, "M", fine)[0].instance_id, to_stage="s1").outcome,
                         ROUTED)
        c = route(ambiguous, "E-ALL", store, stored(store, "M-again", ambiguous)[0].instance_id, to_stage="s1")
        self.assertEqual(c.outcome, ROUTING_ERROR)
        self.assertIn("map-collision", c.reason)

    def test_routed_values_must_fit_the_consumer(self):
        """A negative offset is valid for RA but breaks RB's S.C.nonneg: a routing-error with the rejection."""
        c = self.routed("negative", "E-ALL")
        self.assertEqual(c.outcome, ROUTING_ERROR)
        self.assertEqual({r.check for r in c.rejections}, {"constraint"})

    def test_only_published_output_sections_of_the_producer_are_routed(self):
        inp = self.store.store_request(AP, AssemblyPlan("test.ra", "MakeRequest", "s0",
                                                        (fixture_source("test.ra", rf.make_request()),), ("fixture",)),
                                       machine_run="m1")
        self.assertEqual(route(AP, "E-USE", self.store, inp.instance_id, to_stage="s1").outcome, ROUTING_ERROR)
        self.assertEqual(route(AP, "E-USE", self.store, self.inst("count"), to_stage="s1").outcome, ROUTING_ERROR)

    def test_fixture_qualified_keys_come_from_the_source_fixture(self):
        plan = AssemblyPlan("test.rb", "QualifyRequest", "s1",
                            (EdgeSource("E-Q", self.inst("M"), ("M", FIX_M)),
                             EdgeSource("E-Q", self.inst("twin"), ("Twin", FIX_TWIN))), ("E-Q",))
        a = assemble(AP, self.store, plan)
        self.assertEqual(a.status, "sorted", a.problems)
        keys = [(q["fixture_id"], q["lattice_id"]) for q in a.sort_result.payload["qlattices"]]
        self.assertIn(("M", "row2.G"), keys)
        self.assertIn(("Twin", "row2.G"), keys)
        self.assertEqual(len(keys), 8)
        wrong = self.routed("M", "E-Q", source_fixture=("Twin", FIX_TWIN))               # disagrees with SourceRefs
        self.assertEqual(wrong.outcome, ROUTING_ERROR)
        self.assertIn("qualification disagrees", wrong.reason)
        self.assertEqual(self.routed("M", "E-Q").outcome, ROUTING_ERROR)


class RouteBinding(StoreCase):
    """N-1: ROUTE uses only bytes it LOADs and verifies itself."""

    def test_route_takes_an_address_not_a_section_object(self):
        loaded = self.store.load("test.ra", "MakeResult", self.inst("M"))
        with self.assertRaises(TypeError):
            route(AP, "E-USE", loaded, to_stage="s1")                                   # the old form is gone

    def test_changed_stored_bytes_are_never_routed(self):
        """ChatGPT's N-1 change (width 2 -> 99), made where it could actually happen: in the stored file."""
        inst = self.inst("M")
        path = self.store.root / f"sections/test.ra/MakeResult/{inst}.json"
        payload = RA.decode(path.read_bytes()).payload
        next(lat for lat in payload["lattices"] if lat["lattice_id"] == "row2.G")["width"] = F(99)
        path.write_bytes(RA.encode(payload))
        c = route(AP, "E-USE", self.store, inst, to_stage="s1")
        self.assertEqual(c.outcome, ROUTING_ERROR)
        self.assertIn("section-modified", c.reason)
        self.assertEqual(c.records, ())

    def test_a_rewritten_ledger_is_caught_by_the_anchor(self):
        inst = self.inst("M")
        head = self.store.head()[1]
        path = self.store.root / f"sections/test.ra/MakeResult/{inst}.json"
        payload = RA.decode(path.read_bytes()).payload
        next(lat for lat in payload["lattices"] if lat["lattice_id"] == "row2.G")["width"] = F(99)
        data = RA.encode(payload)
        path.write_bytes(data)
        entries = [e for e, _ in self.store.entries()]
        entries[0] = dict(entries[0], sha256=sha256_hex(data), size=len(data))
        write_chain(self.store, entries)                                                # consistent, unanchored
        self.assertEqual(route(AP, "E-USE", self.store, inst, to_stage="s1").outcome, ROUTED)   # the stated limit
        c = route(AP, "E-USE", self.store, inst, to_stage="s1", trusted_head=head)
        self.assertEqual(c.outcome, ROUTING_ERROR)
        self.assertIn("ledger-mismatch", c.reason)

    def test_sections_of_other_rules_are_not_routed(self):
        other = variant(lambda r: r["rulesets"][0].update(description="other rules"))
        c = route(other, "E-USE", self.store, self.inst("M"), to_stage="s1")
        self.assertEqual(c.outcome, ROUTING_ERROR)
        self.assertIn("ruleset-not-approved", c.reason)


# ================================================================ 6b ASSEMBLE
class Assemble(StoreCase):
    def pair_plan(self, fixture=None, required=("fixture", "E-PA", "E-PD"), extra=(), drop=()):
        sources = [fixture or pair_fixture(), EdgeSource("E-PA", self.inst("M")), EdgeSource("E-PD", self.inst("count"))]
        sources = [s for s in sources if getattr(s, "edge_id", "fixture") not in drop] + list(extra)
        return AssemblyPlan("test.rc", "PairRequest", "pair1", tuple(sources), tuple(required))

    def test_e_s7e_waits_then_sorts(self):
        self.assertEqual(assemble(AP, self.store, self.pair_plan(drop=("E-PD",))).status, "waiting")
        a = assemble(AP, self.store, self.pair_plan())
        self.assertEqual(a.status, "sorted", a.problems)
        p = a.sort_result.payload
        self.assertEqual((p["label"], p["total"], [x["lattice_id"] for x in p["lattices"]]), ("L1", 32, ["row2.G"]))
        self.assertEqual(sorted(c.kind for c in a.writer.contributors), ["edge", "edge", "fixture"])

    def test_two_contributions_claiming_one_cell(self):
        a = assemble(AP, self.store, self.pair_plan(fixture=pair_fixture(lattice_cell=True)))
        self.assertEqual(a.status, "refused")
        self.assertEqual({code for _, code, _ in a.problems}, {"contribution-conflict"})

    def test_unplanned_duplicate_and_foreign_sources(self):
        unplanned = assemble(AP, self.store, self.pair_plan(required=("fixture", "E-PD")))
        self.assertEqual({(label.split(":")[0], code) for label, code, _ in unplanned.problems},
                         {("E-PA", "unauthorized-writer")})
        twice = assemble(AP, self.store, self.pair_plan(extra=(EdgeSource("E-PA", self.inst("M")),)))
        self.assertEqual((twice.status, {code for _, code, _ in twice.problems}), ("refused", {"contribution-conflict"}))
        into_other = assemble(AP, self.store, self.pair_plan(required=("fixture", "E-PA", "E-PD", "E-ALL"),
                                                             extra=(EdgeSource("E-ALL", self.inst("M")),)))
        self.assertIn("for another section", " ".join(why for *_, why in into_other.problems))

    def test_a_fixture_into_a_section_without_a_fixture_writer(self):
        plan = AssemblyPlan("test.rb", "UseRequest", "u1", (fixture_source("test.rb", {
            "type": "UseRequest", "lattice_a": "a", "lattices": [
                {"type": "Lattice", "lattice_id": "a", "width": F(2), "offset": F(0)}]}),), ("fixture",))
        a = assemble(AP, self.store, plan)
        self.assertEqual(a.status, "refused")
        self.assertIn("its writer is not a writer of this section", " ".join(why for *_, why in a.problems))

    def test_blocked_and_failed_contributions(self):
        def use(key):
            return AssemblyPlan("test.rb", "UseRequest", "u1", (EdgeSource("E-USE", self.inst(key)),), ("E-USE",))
        self.assertEqual(assemble(AP, self.store, use("unconstrained")).status, "blocked")
        self.assertEqual(assemble(AP, self.store, use("S-only")).status, "not-run")

    def test_j2_fixture_permission_is_not_a_supplied_value(self):
        """The section has a fixture writer, but the fixture does not supply `label`: refused."""
        a = assemble(AP, self.store, self.pair_plan(fixture=pair_fixture(label=False)))
        self.assertEqual(a.status, "rejected")
        self.assertEqual(a.sort_result.checks(), {"cardinality"})
        self.assertIsNone(a.document)


class AssembleBinding(StoreCase):
    """N-2: ASSEMBLE builds its contributions itself, from verified sources; scalars included."""

    def plan(self, fixture=None):
        return AssemblyPlan("test.rc", "PairRequest", "pair1", (
            fixture or pair_fixture(), EdgeSource("E-PA", self.inst("M")), EdgeSource("E-PD", self.inst("count"))),
            ("fixture", "E-PA", "E-PD"))

    def test_changing_a_returned_contribution_changes_nothing(self):
        """ChatGPT's N-2 change (total 32 -> 999) made to the contribution ASSEMBLE returned: the next
        ASSEMBLE rebuilds every contribution from the stored, verified sections."""
        first = assemble(AP, self.store, self.plan())
        pd = next(c for c in first.contributions if c.edge_id == "E-PD")
        next(r for r in pd.records if r["tag"] == "PairRequest.total")["int"] = 999
        again = assemble(AP, self.store, self.plan())
        self.assertEqual(again.sort_result.payload["total"], 32)

    def test_changed_producer_bytes_are_not_assembled(self):
        inst = self.inst("count")
        path = self.store.root / f"sections/test.rd/CountResult/{inst}.json"
        payload = RD.decode(path.read_bytes()).payload
        payload["counts"][0]["total"] = 999
        path.write_bytes(RD.encode(payload))
        a = assemble(AP, self.store, self.plan())
        self.assertEqual(a.status, "not-run")
        self.assertIn("section-modified", a.reason)

    def test_fixture_bytes_must_hash_to_their_trusted_digest(self):
        genuine = pair_fixture()
        changed = FixtureSource(genuine.tagged_bytes.replace(b'"L1"', b'"L9"'), genuine.trusted_sha256)
        a = assemble(AP, self.store, self.plan(fixture=changed))
        self.assertEqual((a.status, {code for _, code, _ in a.problems}), ("refused", {"fixture-mismatch"}))
        self.assertEqual(assemble(AP, self.store, self.plan(fixture=genuine)).status, "sorted")


# ================================================================ X.V1 ... X.V4
class SourceRules(StoreCase):
    def assembled(self):
        a = assemble(AP, self.store, AssemblyPlan("test.rc", "PairRequest", "pair1", (
            pair_fixture(), EdgeSource("E-PA", self.inst("M")), EdgeSource("E-PD", self.inst("count"))),
            ("fixture", "E-PA", "E-PD")))
        self.assertEqual(a.status, "sorted")
        return copy.deepcopy(a.sort_result.payload)

    def problems(self, payload, **kw):
        return {rule for rule, _, _ in verify_sources(AP, self.store, "test.rc", payload, **kw).problems}

    def test_genuine_request(self):
        self.assertEqual(self.problems(self.assembled()), set())

    def test_x_v3_copied_values(self):
        p = self.assembled()
        p["lattices"][0]["width"] = F(99)
        self.assertEqual(self.problems(p), {"X.V3"})

    def test_x_v1_document_and_run(self):
        p = self.assembled()
        p["sources"][0]["source_document_sha256"] = "c" * 64
        self.assertEqual(self.problems(p), {"X.V1"})
        p = self.assembled()
        p["sources"][0]["source_run"] = "d" * 32
        self.assertEqual(self.problems(p), {"X.V1"})
        p = self.assembled()
        p["sources"][0].update(origin="fixture")
        del p["sources"][0]["source_run"]
        self.assertEqual(self.problems(p), {"X.V1"})                                      # not a trusted fixture

    def test_x_v2_table_and_row(self):
        p = self.assembled()
        p["sources"][0]["source_table"] = "Nope"
        self.assertEqual(self.problems(p), {"X.V2"})
        p = self.assembled()
        p["sources"][0]["source_key"] = [{"type": "KeyPart", "column": "lattice_id", "text": "row9.G"}]
        self.assertEqual(self.problems(p), {"X.V2"})

    def test_x_v1_a_source_section_changed_after_assembly(self):
        p = self.assembled()
        path = self.store.root / f"sections/test.ra/MakeResult/{self.inst('M')}.json"
        path.write_bytes(path.read_bytes().replace(b'"row2.G"', b'"row2.g"', 1))
        self.assertEqual(self.problems(p), {"X.V1"})

    def test_x_v4_key_parts(self):
        p = self.assembled()
        p["sources"][0]["source_key"] = [{"type": "KeyPart", "column": "wrong_name", "text": "row2.G"}]
        self.assertEqual(self.problems(p), {"X.V4"})


# ================================================================ 6c STORE (E-S12 ... E-S18, SS-1 ... SS-5, SS-7)
class Store(StoreCase):
    def test_e_s12_owner_job_stores_its_result(self):
        s, loaded = stored(self.store, "M")
        result, inv = RUNS["M"]
        self.assertEqual((s.seq, s.path), (1, f"sections/test.ra/MakeResult/{inv.run_id}.json"))
        self.assertEqual(loaded.data, result.output_bytes)                       # exactly the verified bytes
        e = loaded.entry
        self.assertEqual((e["writer_kind"], e["component"], e["command"], e["run_id"]), ("invocation", "RA", "make",
                                                                                        inv.run_id))
        self.assertEqual(e["ruleset_sha256"], AP.digest)

    def test_e_s13_e_s15_another_program_writes_nothing(self):
        self.refused("unauthorized-writer", self.store.store_output, AP, LAB.runner, *RUNS["foreign"])

    def test_e_s14_same_program_other_job(self):
        self.refused("unauthorized-writer", self.store.store_output, AP, LAB.runner, *RUNS["use-as-collect"])
        self.assertTrue(stored(self.store, "use")[0].seq >= 1)

    def test_e_s16_source_refs_are_kept(self):
        _, loaded = stored(self.store, "M")
        self.assertEqual({r["source_document_sha256"] for r in RA.decode(loaded.data).payload["sources"]}, {FIX_M})

    def test_e_s17_two_runs_two_instances(self):
        first, _ = stored(self.store, "M")
        before = (self.store.root / first.path).read_bytes()
        second, _ = stored(self.store, "M-again")
        self.assertNotEqual(first.instance_id, second.instance_id)
        self.assertEqual((first.seq, second.seq), (1, 2))
        self.assertEqual((self.store.root / first.path).read_bytes(), before)

    def test_e_s18_no_replacement(self):
        stored(self.store, "M")
        self.refused("section-exists", self.store.store_output, AP, LAB.runner, *RUNS["M"])

    def test_normalization_mismatch_stores_nothing(self):
        result, inv = RUNS["duplicate-rows"]
        self.assertTrue(result.ok)                                               # INFRA-02 accepted the document
        self.refused("normalization-mismatch", self.store.store_output, AP, LAB.runner, result, inv)

    def test_publication_refused(self):
        result, _ = RUNS["M"]
        _, other = RUNS["M-again"]                                               # the right job, the wrong question
        self.refused("publication-refused", self.store.store_output, AP, LAB.runner, result, other)

    def test_published_bytes_must_be_the_sealed_output(self):
        class Lying:
            def publish(self, result, destination, *, expected):
                LAB.runner.publish(result, destination, expected=expected)
                pathlib.Path(destination).write_bytes(b"other bytes")
        self.refused("publication-refused", self.store.store_output, AP, Lying(), *RUNS["M"])
        self.assertEqual(self.store.leftovers(), [])

    def test_store_unsupported_fails_closed(self):
        real = os.link

        def no_links(*a, **k):
            raise PermissionError("links are not supported here")
        os.link = no_links
        try:
            self.refused("store-unsupported", self.store.store_output, AP, LAB.runner, *RUNS["M"])
        finally:
            os.link = real
        self.assertFalse((self.store.root / "ledger" / ".lock").exists())

    def test_ss1_existing_lock_refuses(self):
        stored(self.store, "M")
        (self.store.root / "ledger" / ".lock").write_bytes(b"")
        self.refused("ledger-busy", self.store.store_output, AP, LAB.runner, *RUNS["M-again"])

    def test_ss3_interruption_at_every_boundary(self):
        """Each persistence boundary: a simulated process death, then the defined state after restart."""
        expected = {"before-temp": ("absent", 0), "temp-written": ("absent", 1), "final-linked": ("file-created", 1),
                    "temp-removed": ("file-created", 0), "entry-temp-written": ("file-created", 1),
                    "entry-linked": ("accepted", 1)}
        self.assertEqual(set(expected), set(BOUNDARIES))
        for boundary, (state, leftovers) in expected.items():
            with self.subTest(boundary):
                store = new_store(f"{self.id()}-{boundary}", crash_at=boundary)
                earlier = stored(SectionStore(store.root), "M-again")[0]
                before = (store.root / earlier.path).read_bytes()
                result, inv = RUNS["M"]
                with self.assertRaises(_Crash):
                    store.store_output(AP, LAB.runner, result, inv)
                restarted = SectionStore(store.root)                            # a new process
                self.assertEqual(restarted.state("test.ra", "MakeResult", inv.run_id), state)
                self.assertEqual(len(restarted.leftovers()), leftovers)
                with self.assertRaises(StoreRefused) as ctx:                     # the lock was left behind
                    restarted.store_output(AP, LAB.runner, *RUNS["M-again"])
                self.assertIn(ctx.exception.code, ("ledger-busy", "section-exists"))
                if state == "accepted":
                    self.assertEqual(restarted.load("test.ra", "MakeResult", inv.run_id).data, result.output_bytes)
                elif state == "file-created":
                    with self.assertRaises(StoreRefused) as ctx:
                        restarted.load("test.ra", "MakeResult", inv.run_id)
                    self.assertEqual(ctx.exception.code, "section-unrecorded")
                self.assertEqual((store.root / earlier.path).read_bytes(), before)
                self.assertEqual(restarted.load(earlier.ruleset_id, earlier.bundle, earlier.instance_id).data, before)

    def test_ss7_concurrent_stores_to_one_path(self):
        outcomes = []

        def attempt():
            try:
                self.store.store_output(AP, LAB.runner, *RUNS["M"])
                outcomes.append("stored")
            except StoreRefused as exc:
                outcomes.append(exc.code)
        threads = [threading.Thread(target=attempt) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(sorted(outcomes), ["section-exists"] * 3 + ["stored"])
        self.assertEqual(self.store.head()[0], 1)

    def test_ss7_concurrent_writers_of_two_store_objects(self):
        """Two SectionStore objects on one folder (as two processes): never a corrupt ledger."""
        a, b = SectionStore(self.store.root), SectionStore(self.store.root)
        outcomes = []

        def attempt(store, key):
            try:
                store.store_output(AP, LAB.runner, *RUNS[key])
                outcomes.append("stored")
            except StoreRefused as exc:
                outcomes.append(exc.code)
        for _ in range(3):
            threads = [threading.Thread(target=attempt, args=(a, "M")), threading.Thread(target=attempt, args=(b, "twin"))]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
        self.assertTrue(set(outcomes) <= {"stored", "ledger-busy", "section-exists"})
        self.assertEqual(outcomes.count("stored"), self.store.head()[0])
        self.assertLessEqual(outcomes.count("stored"), 2)
        for e, _ in self.store.entries():
            self.store.load(e["ruleset_id"], e["bundle"], e["instance_id"])


class StoreRequest(StoreCase):
    """N-3 / N-5: input sections are stored only from their plans, exactly as assembled."""

    def pair_plan(self, stage="pair1"):
        return AssemblyPlan("test.rc", "PairRequest", stage, (
            pair_fixture(), EdgeSource("E-PA", self.inst("M")), EdgeSource("E-PD", self.inst("count"))),
            ("fixture", "E-PA", "E-PD"))

    def test_the_stored_request_is_exactly_the_assembled_one(self):
        expected = assemble(AP, self.store, self.pair_plan()).document
        s = self.store.store_request(AP, self.pair_plan(), machine_run="m1")
        loaded = self.store.load(s.ruleset_id, s.bundle, s.instance_id, approved=AP, verify_sources=True)
        self.assertEqual(loaded.data, expected)
        self.assertEqual(RC.decode(loaded.data).payload["total"], 32)
        e = loaded.entry
        self.assertEqual((e["writer_kind"], e["to_stage"], e["machine_run"]), ("assembled", "pair1", "m1"))
        self.assertEqual([(c["kind"], c.get("edge_id"), c.get("fixture_document_sha256")) for c in e["contributors"]],
                         [("edge", "E-PA", None), ("edge", "E-PD", None), ("fixture", None, pair_fixture().trusted_sha256)])

    def test_the_stage_is_the_plans(self):
        s = self.store.store_request(AP, self.pair_plan("pair7"), machine_run="m1")
        self.assertEqual(self.store.load(s.ruleset_id, s.bundle, s.instance_id).entry["to_stage"], "pair7")

    def test_there_is_no_way_to_store_arbitrary_input_bytes(self):
        self.assertFalse(hasattr(self.store, "store_input"))

    def test_single_source_inputs_keep_their_own_writer_kind(self):
        fx = self.store.store_request(AP, AssemblyPlan("test.ra", "MakeRequest", "s0",
                                                       (fixture_source("test.ra", rf.make_request()),), ("fixture",)),
                                      machine_run="m1")
        e = self.store.load(fx.ruleset_id, fx.bundle, fx.instance_id, approved=AP).entry
        self.assertEqual((e["writer_kind"], e["fixture_document_sha256"]),
                         ("fixture", fixture_source("test.ra", rf.make_request()).trusted_sha256))
        ed = self.store.store_request(AP, AssemblyPlan("test.rb", "UseRequest", "u1",
                                                       (EdgeSource("E-USE", self.inst("M")),), ("E-USE",)),
                                      machine_run="m1")
        e = self.store.load(ed.ruleset_id, ed.bundle, ed.instance_id, approved=AP, verify_sources=True).entry
        self.assertEqual((e["writer_kind"], e["edge_id"], e["from_run"]), ("edge", "E-USE", self.inst("M")))

    def test_n5_output_bundles_are_never_input_sections(self):
        self.refused("unauthorized-writer", self.store.store_request, AP,
                     AssemblyPlan("test.ra", "MakeResult", "s0", (fixture_source("test.ra", rf.make_result()),),
                                  ("fixture",)), machine_run="m1")

    def test_ss5_input_instances_are_unique(self):
        plan = AssemblyPlan("test.ra", "MakeRequest", "s0", (fixture_source("test.ra", rf.make_request()),), ("fixture",))
        a = self.store.store_request(AP, plan, machine_run="m1")
        b = self.store.store_request(AP, plan, machine_run="m1")
        self.assertNotEqual(a.instance_id, b.instance_id)
        e = self.store.load(a.ruleset_id, a.bundle, a.instance_id).entry
        self.assertEqual((e["ruleset_sha256"], e["to_stage"], e["machine_run"]), (AP.digest, "s0", "m1"))

    def test_refused_plans_store_nothing(self):
        waiting = AssemblyPlan("test.rc", "PairRequest", "pair1", (pair_fixture(),), ("fixture", "E-PA", "E-PD"))
        self.refused("assembly-refused", self.store.store_request, AP, waiting, machine_run="m1")
        for kw in ({"machine_run": ""}, {"machine_run": "bad run"}):
            self.refused("unauthorized-writer", self.store.store_request, AP, self.pair_plan(), **kw)
        self.refused("unauthorized-writer", self.store.store_request, AP, self.pair_plan("bad stage"), machine_run="m1")
        self.refused("unauthorized-writer", self.store.store_request, AP,
                     AssemblyPlan("test.nope", "X", "s0", (), ()), machine_run="m1")


# ================================================================ 6d LOAD (E-S19 ... E-S21, SS-4, SS-6)
class Load(StoreCase):
    def setUp(self):
        super().setUp()
        self.s1, _ = stored(self.store, "M")
        self.s2, _ = stored(self.store, "count")

    def key(self, s):
        return s.ruleset_id, s.bundle, s.instance_id

    def test_load_never_writes(self):
        before = snapshot(self.store)
        for s in (self.s1, self.s2):
            self.store.load(*self.key(s), approved=AP, trusted_head=self.s2.entry_sha256)
        self.assertEqual(snapshot(self.store), before)

    def test_e_s19_one_changed_byte(self):
        path = self.store.root / self.s1.path
        data = bytearray(path.read_bytes())
        data[10] ^= 1
        path.write_bytes(bytes(data))
        self.assertEqual(self.code(self.store.load, *self.key(self.s1)), "section-modified")
        self.assertEqual(self.store.state(*self.key(self.s1)), "modified")

    def test_missing_file_and_unrecorded_file(self):
        (self.store.root / self.s1.path).unlink()
        self.assertEqual(self.code(self.store.load, *self.key(self.s1)), "section-modified")
        stray = self.store.root / "sections/test.ra/MakeResult/0123456789abcdef0123456789abcdef.json"
        stray.write_bytes((self.store.root / self.s2.path).read_bytes())
        self.assertEqual(self.code(self.store.load, "test.ra", "MakeResult", "0123456789abcdef0123456789abcdef"),
                         "section-unrecorded")
        self.assertEqual(self.store.state("test.ra", "MakeResult", "0123456789abcdef0123456789abcdef"), "file-created")

    def test_anchored_and_unanchored(self):
        head = self.store.head()[1]
        self.assertEqual(self.store.load(*self.key(self.s1)).anchor, UNANCHORED)
        self.assertEqual(self.store.load(*self.key(self.s1), trusted_head=head).anchor, ANCHORED)
        self.assertEqual(self.code(self.store.load, *self.key(self.s1), trusted_head="0" * 64), "ledger-mismatch")

    def test_truncation_needs_the_anchor(self):
        head = self.store.head()[1]
        (self.store.root / "ledger" / "000002.json").unlink()                  # the final entry removed
        self.assertEqual(self.store.load(*self.key(self.s1)).anchor, UNANCHORED)   # the chain alone cannot tell
        self.assertEqual(self.code(self.store.load, *self.key(self.s1), trusted_head=head), "ledger-mismatch")

    def test_broken_chain(self):
        for change in ("edit-first", "remove-first"):
            with self.subTest(change):
                store = new_store(f"{self.id()}-{change}")
                s1, _ = stored(store, "M")
                stored(store, "count")
                first = store.root / "ledger" / "000001.json"
                if change == "edit-first":
                    first.write_bytes(first.read_bytes().replace(b'"seq":1', b'"seq":1 ', 1))
                else:
                    first.unlink()
                self.assertEqual(self.code(store.load, *self.key(s1)), "ledger-mismatch")

    def test_rules_must_be_the_approved_ones(self):
        other = variant(lambda r: r["rulesets"][0].update(description="other rules"))
        self.assertEqual(self.code(self.store.load, *self.key(self.s1), approved=other), "ruleset-not-approved")

    def test_e_s20_a_reader_changes_nothing(self):
        before = snapshot(self.store)
        self.assertEqual(route(AP, "E-USE", self.store, self.s1.instance_id, to_stage="s1").outcome, ROUTED)
        self.assertEqual(snapshot(self.store), before)

    def test_e_s21_restart_with_the_trusted_head(self):
        head = self.store.head()[1]
        code = ("import sys; from machine_sorter.store import SectionStore; s = SectionStore(sys.argv[1]);"
                "l = s.load('test.ra', 'MakeResult', sys.argv[2], trusted_head=sys.argv[3]);"
                "print(l.anchor, l.sha256)")
        out = subprocess.run([sys.executable, "-c", code, str(self.store.root), self.s1.instance_id, head],
                             cwd=ROOT, capture_output=True, text=True, timeout=120)
        self.assertEqual(out.stdout.split(), [ANCHORED, self.s1.sha256], out.stderr)
        first = self.store.root / "ledger" / "000001.json"
        first.write_bytes(first.read_bytes() + b" ")
        out = subprocess.run([sys.executable, "-c", code, str(self.store.root), self.s1.instance_id, head],
                             cwd=ROOT, capture_output=True, text=True, timeout=120)
        self.assertIn("ledger-mismatch", out.stderr)


class LedgerMetadata(StoreCase):
    """N-4 / N-5: every entry's metadata must fit its writer kind; the contributor digest is recomputed."""

    def setUp(self):
        super().setUp()
        self.out, _ = stored(self.store, "M")
        self.inp = self.store.store_request(AP, AssemblyPlan("test.rc", "PairRequest", "pair1", (
            pair_fixture(), EdgeSource("E-PA", self.out.instance_id), EdgeSource("E-PD", self.inst("count"))),
            ("fixture", "E-PA", "E-PD")), machine_run="m1")
        self.entries = [e for e, _ in self.store.entries()]

    def refuse_after(self, index, change, section=None, approved=None):
        entries = copy.deepcopy(self.entries)
        change(entries[index])
        write_chain(self.store, entries)
        s = section or (self.out if index == 0 else self.inp)
        return self.code(self.store.load, s.ruleset_id, s.bundle, s.instance_id, approved=approved)

    def assembled_index(self):
        return next(i for i, e in enumerate(self.entries) if e["writer_kind"] == "assembled")

    def test_a_faithful_rewrite_still_loads(self):
        write_chain(self.store, self.entries)
        for s in (self.out, self.inp):
            self.store.load(s.ruleset_id, s.bundle, s.instance_id, approved=AP)

    def test_n4_contributor_digest_recomputed(self):
        """ChatGPT's N-4: contributors_sha256 set to zeros, the rows kept, the chain rewritten (unanchored)."""
        i = self.assembled_index()
        self.assertEqual(self.refuse_after(i, lambda e: e.update(contributors_sha256="0" * 64), self.inp),
                         "ledger-mismatch")

    def test_contributor_rows_must_be_complete_and_consistent(self):
        i = self.assembled_index()
        changes = {
            "an edge contributor without its run": lambda e: e["contributors"][0].pop("from_run"),
            "a contributor of another stage": lambda e: e["contributors"][0].update(to_stage="pair9"),
            "contributors renumbered": lambda e: e["contributors"][0].update(contributor_index=5),
            "a single contributor": lambda e: e.update(contributors=e["contributors"][:1]),
        }
        for name, change in changes.items():
            with self.subTest(name):
                def fix_digest(e, change=change):
                    from machine_sorter.store import contributors_digest
                    change(e)
                    e["contributors_sha256"] = contributors_digest(e["contributors"])   # only the rows are wrong
                self.assertEqual(self.refuse_after(i, fix_digest, self.inp), "ledger-mismatch")

    def test_writer_metadata_must_fit_the_kind(self):
        changes = {
            "an output entry without its run": (0, lambda e: e.pop("run_id")),
            "an output entry with a stage": (0, lambda e: e.update(to_stage="s1")),
            "an output instance that is not the run": (0, lambda e: e.update(run_id="f" * 32)),
            "an unknown writer kind": (0, lambda e: e.update(writer_kind="person")),
        }
        for name, (i, change) in changes.items():
            with self.subTest(name):
                self.assertEqual(self.refuse_after(i, change), "ledger-mismatch")

    def test_input_instances_are_in_random(self):
        i = self.assembled_index()

        def rename(e):
            e["instance_id"] = "x-" + e["instance_id"]
            e["path"] = e["path"].replace("/in-", "/x-in-")
        entries = copy.deepcopy(self.entries)
        rename(entries[i])
        write_chain(self.store, entries)
        old = self.store.root / self.inp.path
        old.rename(old.with_name("x-" + old.name))
        self.assertEqual(self.code(self.store.load, "test.rc", "PairRequest", "x-" + self.inp.instance_id),
                         "ledger-mismatch")

    def test_n5_role_and_writer_kind_must_agree(self):
        """An output section recorded as if written by a fixture (a consistent, unanchored rewrite)."""
        def as_fixture(e):
            for f in ("component", "command", "run_id"):
                e.pop(f)
            e.update(writer_kind="fixture", fixture_document_sha256="a" * 64, to_stage="s0", machine_run="m1",
                     instance_id="in-" + e["instance_id"], path=e["path"].replace("/MakeResult/", "/MakeResult/in-"))
        entries = copy.deepcopy(self.entries)
        as_fixture(entries[0])
        write_chain(self.store, entries)
        old = self.store.root / self.out.path
        old.rename(old.with_name("in-" + old.name))
        self.assertEqual(self.code(self.store.load, "test.ra", "MakeResult", "in-" + self.out.instance_id, approved=AP),
                         "ledger-mismatch")

    def test_verify_sources_on_load(self):
        """A stored request whose copied value was changed, with a consistent unanchored ledger
        rewrite: the hash chain cannot tell, X.V3 can."""
        self.store.load(self.inp.ruleset_id, self.inp.bundle, self.inp.instance_id, approved=AP, verify_sources=True)
        path = self.store.root / self.inp.path
        payload = RC.decode(path.read_bytes()).payload
        payload["lattices"][0]["width"] = F(99)
        data = RC.encode(payload)
        path.write_bytes(data)
        entries = copy.deepcopy(self.entries)
        i = self.assembled_index()
        entries[i].update(sha256=sha256_hex(data), size=len(data))
        write_chain(self.store, entries)
        self.store.load(self.inp.ruleset_id, self.inp.bundle, self.inp.instance_id, approved=AP)   # the stated limit
        self.assertEqual(self.code(self.store.load, self.inp.ruleset_id, self.inp.bundle, self.inp.instance_id,
                                   approved=AP, verify_sources=True), "source-mismatch")


# ================================================================ hardening: one case per remaining safeguard
class Hardening(StoreCase):
    def two(self):
        s1, _ = stored(self.store, "M")
        s2, _ = stored(self.store, "count")
        return s1, s2, [e for e, _ in self.store.entries()]

    def key(self, s):
        return s.ruleset_id, s.bundle, s.instance_id

    def test_a_renamed_entry_breaks_the_sequence(self):
        s1, _, _ = self.two()
        os.rename(self.store.root / "ledger" / "000002.json", self.store.root / "ledger" / "000003.json")
        self.assertEqual(self.code(self.store.load, *self.key(s1)), "ledger-mismatch")

    def test_a_valid_entry_with_the_wrong_previous_hash(self):
        s1, s2, entries = self.two()
        write_chain(self.store, entries)
        self.store.load(*self.key(s2))                                       # a faithful rewrite verifies
        e = dict(entries[1], previous_entry_sha256="0" * 64)
        (self.store.root / "ledger" / "000002.json").write_bytes(
            encode_document(e, LEDGER_REGISTRY, allowed={"SectionRecord"}))
        self.assertEqual(self.code(self.store.load, *self.key(s1)), "ledger-mismatch")

    def test_entry_size_must_match(self):
        s1, _, entries = self.two()
        entries[0] = dict(entries[0], size=entries[0]["size"] + 1)            # the SHA-256 is still right
        write_chain(self.store, entries)
        self.assertEqual(self.code(self.store.load, *self.key(s1)), "section-modified")

    def test_entry_must_name_its_own_path(self):
        s1, _, entries = self.two()
        entries[0] = dict(entries[0], path=entries[1]["path"])
        write_chain(self.store, entries)
        self.assertEqual(self.code(self.store.load, *self.key(s1)), "ledger-mismatch")

    def test_read_back_failures_fail_closed(self):
        import machine_sorter.store as store_module
        real = store_module._read
        for which in ("temp", "final", "entry"):
            with self.subTest(which):
                store = new_store(f"{self.id()}-{which}")

                def bad_read(path, which=which):
                    data = real(path)
                    name = pathlib.Path(path).name
                    hit = {"temp": name.endswith(".tmp") and not name.startswith(".entry-"),
                           "final": pathlib.Path(path).parent.name == "MakeResult" and not name.endswith(".tmp"),
                           "entry": name.startswith(".entry-")}[which]
                    return data + b"!" if hit else data
                store_module._read = bad_read
                try:
                    if which == "temp":           # an output's temp is first read for its sealed SHA-256 check
                        self.assertEqual(self.code(store.store_output, AP, LAB.runner, *RUNS["M"]),
                                         "publication-refused")
                        plan = AssemblyPlan("test.ra", "MakeRequest", "s0",
                                            (fixture_source("test.ra", rf.make_request()),), ("fixture",))
                        self.assertEqual(self.code(store.store_request, AP, plan, machine_run="m1"),
                                         "store-unsupported")
                    else:
                        self.assertEqual(self.code(store.store_output, AP, LAB.runner, *RUNS["M"]),
                                         "store-unsupported")
                finally:
                    store_module._read = real
                self.assertFalse((store.root / "ledger" / ".lock").exists())
                self.assertEqual(store.head(), (0, None))

    def test_a_link_in_the_section_path(self):
        outside = pathlib.Path(TMP) / "outside" / self.id()
        outside.mkdir(parents=True)
        (self.store.root / "sections").mkdir(parents=True)
        link_dir(outside, self.store.root / "sections" / "test.ra")
        self.assertEqual(self.code(self.store.store_output, AP, LAB.runner, *RUNS["M"]), "store-unsupported")
        self.assertEqual(list(outside.iterdir()), [])

    def test_an_output_in_a_schema_of_no_approved_rule_set(self):
        result, inv = RUNS["unknown-schema"]
        self.assertTrue(result.ok)
        self.assertEqual(self.code(self.store.store_output, AP, LAB.runner, result, inv), "unauthorized-writer")

    def test_a_run_without_verified_output(self):
        result, inv = RUNS["fails"]
        self.assertNotEqual(result.status, "ok")
        self.assertEqual(self.code(self.store.store_output, AP, LAB.runner, result, inv), "publication-refused")


# ================================================================ V-1 / V-2 (ChatGPT, review of S-6 round 2)
def fixture_doc_with_lattice(width=F(2)):
    """F0: a fixture document holding the lattice row2.G (the original the request's row came from)."""
    d = Doc(AP, "test.rc", "PairRequest")
    d.cell("Lattice.width", [("lattice_id", "row2.G")], "u", rat=width)
    d.cell("Lattice.offset", [("lattice_id", "row2.G")], "u", rat=F(0))
    data = d.bytes()
    return FixtureSource(data, sha256_hex(data))


def fixture_with_sourced_lattice(f0):
    """The plan's fixture: label, and the lattice row2.G with a SourceRef (origin fixture) to F0."""
    d = Doc(AP, "test.rc", "PairRequest")
    d.scalar("PairRequest.label", text="L1")
    d.cell("Lattice.width", [("lattice_id", "row2.G")], "u", rat=F(2))["source_refs"] = ["fx1"]
    d.cell("Lattice.offset", [("lattice_id", "row2.G")], "u", rat=F(0))
    d.p["sources"].append({"type": "SourceRef", "ref_id": "fx1", "derived_table": "Lattice",
                           "derived_key": [{"type": "KeyPart", "column": "lattice_id", "text": "row2.G"}],
                           "role": "given", "origin": "fixture", "source_document_sha256": f0.trusted_sha256,
                           "source_table": "Lattice",
                           "source_key": [{"type": "KeyPart", "column": "lattice_id", "text": "row2.G"}]})
    data = d.bytes()
    return FixtureSource(data, sha256_hex(data))


class SourceRulesV(SourceRules):
    def test_v1_an_unrecognized_role_is_not_a_verified_copy(self):
        """ChatGPT's V-1: width changed to 99 AND the role changed to one no approved edge uses."""
        p = self.assembled()
        p["lattices"][0]["width"] = F(99)
        p["sources"][0]["role"] = "unknown-role"
        self.assertEqual(self.problems(p), {"X.V3"})
        report = verify_sources(AP, self.store, "test.rc", p)
        self.assertIn("no approved edge copies with role 'unknown-role'", report.problems[0][2])
        self.assertFalse(report.complete)

    def test_v1_the_copy_must_come_from_the_edges_producer(self):
        p = self.assembled()
        p["sources"][0]["source_table"] = "Fit"                             # a real RA table, but no edge copies it
        p["sources"][0]["source_key"] = [{"type": "KeyPart", "column": "fit_id", "text": "row2.G"}]
        self.assertEqual(self.problems(p), {"X.V3"})

    def test_v1_the_copy_must_come_from_that_edges_producer_bundle(self):
        """The same request, under rules in which E-PA copies from RB's UseResult instead of RA's MakeResult:
        a SourceRef claiming RA's lattice is then not a copy by any approved edge."""
        def from_rb(rules):
            fx_edge = next(e for e in rules["edges"] if e["edge_id"] == "E-PA")
            fx_edge.update(from_ruleset="test.rb", from_bundle="UseResult")
            for s in rules["edge_steps"]:
                if s["edge_id"] == "E-PA" and s["op"] == "filter":
                    s["values"] = [{"type": "Literal", "text": "row2.G"}]
        other = variant(from_rb)
        store = new_store(self.id() + "-variant")
        ra = stored(store, "M", other)[0]
        payload = {"type": "PairRequest", "label": "L1", "total": 32, "lattices": [
            {"type": "Lattice", "lattice_id": "row2.G", "width": F(2), "offset": F(0)}], "sources": [{
                "type": "SourceRef", "ref_id": "r1", "derived_table": "Lattice",
                "derived_key": [{"type": "KeyPart", "column": "lattice_id", "text": "row2.G"}], "role": "lattice_a",
                "origin": "upstream", "source_document_sha256": ra.sha256, "source_run": ra.instance_id,
                "source_table": "Lattice", "source_key": [{"type": "KeyPart", "column": "lattice_id", "text": "row2.G"}]}]}
        self.assertEqual({r for r, _, _ in verify_sources(other, store, "test.rc", payload).problems}, {"X.V3"})
        genuine = new_store(self.id() + "-genuine")
        ra2 = stored(genuine, "M")[0]
        payload["sources"][0].update(source_document_sha256=ra2.sha256, source_run=ra2.instance_id)
        self.assertTrue(verify_sources(AP, genuine, "test.rc", payload).complete)

    def test_the_derived_row_must_be_in_the_request(self):
        p = self.assembled()
        p["sources"][0]["derived_key"] = [{"type": "KeyPart", "column": "lattice_id", "text": "row9.G"}]
        self.assertEqual(self.problems(p), {"X.V3"})

    def test_v2_a_permitted_digest_is_identity_only(self):
        """ChatGPT's V-2: origin fixture, digest a*64, table Nope, the digest permitted."""
        p = self.assembled()
        ref = p["sources"][0]
        ref.update(origin="fixture", source_document_sha256="a" * 64, source_table="Nope")
        del ref["source_run"]
        report = verify_sources(AP, self.store, "test.rc", p, fixture_shas=("a" * 64,))
        self.assertEqual(report.problems, ())
        self.assertEqual([i for i, _ in report.identity_only], [ref["ref_id"]])
        self.assertFalse(report.complete)                                   # never a complete verification

    def fixture_plan(self, fixture):
        return AssemblyPlan("test.rc", "PairRequest", "pair1", (fixture, EdgeSource("E-PD", self.inst("count"))),
                            ("fixture", "E-PD"))

    def fixture_request(self):
        f0 = fixture_doc_with_lattice()
        a = assemble(AP, self.store, self.fixture_plan(fixture_with_sourced_lattice(f0)))
        self.assertEqual(a.status, "sorted", a.problems)
        return f0, copy.deepcopy(a.sort_result.payload)

    def test_v2_fixture_rows_verified_against_the_fixture_bytes(self):
        f0, p = self.fixture_request()
        report = verify_sources(AP, self.store, "test.rc", p, fixtures=(f0,))
        self.assertEqual((report.problems, report.identity_only, report.complete), ((), (), True))
        changed = copy.deepcopy(p)
        changed["lattices"][0]["width"] = F(7)
        self.assertEqual({r for r, _, _ in verify_sources(AP, self.store, "test.rc", changed, fixtures=(f0,)).problems},
                         {"X.V3"})

    def test_v2_fixture_table_key_and_row(self):
        f0, p = self.fixture_request()
        cases = {"X.V2": lambda r: r.update(source_table="Nope"),
                 "X.V4": lambda r: r.update(source_key=[{"type": "KeyPart", "column": "wrong", "text": "row2.G"}])}
        for rule, change in cases.items():
            q = copy.deepcopy(p)
            change(q["sources"][0])
            with self.subTest(rule):
                self.assertEqual(self.problems(q, fixtures=(f0,)), {rule})
        q = copy.deepcopy(p)
        q["sources"][0]["source_key"] = [{"type": "KeyPart", "column": "lattice_id", "text": "row9.G"}]
        self.assertEqual(self.problems(q, fixtures=(f0,)), {"X.V2"})

    def test_v2_fixture_bytes_must_hash_to_their_digest(self):
        f0, p = self.fixture_request()
        forged = FixtureSource(fixture_doc_with_lattice(width=F(2)).tagged_bytes + b" ", f0.trusted_sha256)
        self.assertEqual(self.problems(p, fixtures=(forged,)), {"X.V1"})       # not trusted without true bytes

    def altered_fixture(self, order, value=F(99)):
        """F0 with a second Lattice.width record for row2.G, inserted before or after the original."""
        from machine_sorter.tagged import encode_tagged, read_tagged
        doc = read_tagged(fixture_doc_with_lattice().tagged_bytes).payload
        width = next(r for r in doc["records"] if r["tag"] == "Lattice.width")
        extra = dict(width, record_id="d999", rat=value)
        i = doc["records"].index(width)
        doc["records"].insert(i if order == "before" else i + 1, extra)
        data = encode_tagged(doc)
        return FixtureSource(data, sha256_hex(data))

    def verify_with(self, fixture):
        _, p = self.fixture_request()
        p["sources"][0]["source_document_sha256"] = fixture.trusted_sha256
        return verify_sources(AP, self.store, "test.rc", p, fixtures=(fixture,))

    def test_v3_a_conflicting_cell_before_the_original(self):
        """ChatGPT's V-3, exactly: width 99 inserted BEFORE width 2; the destination row still has 2."""
        report = self.verify_with(self.altered_fixture("before"))
        self.assertEqual({r for r, _, _ in report.problems}, {"X.V2"})
        self.assertIn("conflict", report.problems[0][2])
        self.assertFalse(report.complete)

    def test_v3_a_conflicting_cell_after_the_original(self):
        report = self.verify_with(self.altered_fixture("after"))
        self.assertEqual(({r for r, _, _ in report.problems}, report.complete), ({"X.V2"}, False))

    def test_v3_an_identical_repeated_cell(self):
        report = self.verify_with(self.altered_fixture("after", value=F(2)))
        self.assertEqual({r for r, _, _ in report.problems}, {"X.V2"})
        self.assertIn("duplicate", report.problems[0][2])

    def test_v3_a_repeated_row_declaration(self):
        from machine_sorter.tagged import encode_tagged, read_tagged
        doc = read_tagged(fixture_doc_with_lattice().tagged_bytes).payload
        for rid in ("d901", "d902"):
            doc["records"].append({"type": "TaggedRecord", "record_id": rid, "kind": "row", "tag": "Lattice",
                                   "key": [{"type": "KeyPart", "column": "lattice_id", "text": "row2.G"}]})
        data = encode_tagged(doc)
        report = self.verify_with(FixtureSource(data, sha256_hex(data)))
        self.assertEqual({r for r, _, _ in report.problems}, {"X.V2"})

    def test_v3_genuine_and_partial_fixtures_still_verify(self):
        self.assertTrue(self.verify_with(fixture_doc_with_lattice()).complete)
        d = Doc(AP, "test.rc", "PairRequest")                                    # only the width: a partial fixture
        d.cell("Lattice.width", [("lattice_id", "row2.G")], "u", rat=F(2))
        data = d.bytes()
        self.assertTrue(self.verify_with(FixtureSource(data, sha256_hex(data))).complete)

    def test_v2_on_load(self):
        f0, _ = self.fixture_request()
        s = self.store.store_request(AP, self.fixture_plan(fixture_with_sourced_lattice(f0)), machine_run="m1")
        with self.assertRaises(StoreRefused) as ctx:                      # F0 is not one of the plan's fixtures
            self.store.load(s.ruleset_id, s.bundle, s.instance_id, approved=AP, verify_sources=True)
        self.assertEqual(ctx.exception.code, "source-mismatch")
        loaded = self.store.load(s.ruleset_id, s.bundle, s.instance_id, approved=AP, verify_sources=True,
                                 fixtures=(f0,))
        self.assertEqual(loaded.sources, "complete")
        self.assertIsNone(self.store.load(s.ruleset_id, s.bundle, s.instance_id).sources)   # not verified, not claimed


if __name__ == "__main__":
    unittest.main()
