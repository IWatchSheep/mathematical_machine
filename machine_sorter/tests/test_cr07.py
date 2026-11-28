"""CR-07: conditional bundle fields, in SORT, TAG, ROUTE and ASSEMBLE (ChatGPT's ten cases).

Each case states, written by hand before running, the exact expected outcome from the rule
"a conditional field is present iff its controller's value is listed, and absent otherwise; a
present empty table is present; a missing or ambiguous controller is refused, except that a
field controlled by a correctly absent conditional field must be absent too".
(The checker cases, including invalid controller types and cycles, are in test_checker.)
"""

import shutil
import tempfile
import unittest
from fractions import Fraction as F

from machine_exchange import sha256_hex
from machine_sorter.router import ROUTED, AssemblyPlan, EdgeSource, FixtureSource, assemble, route
from machine_sorter.sorter import sort
from machine_sorter.tagger import normalize, tag_bytes
from machine_sorter.tests import cond_fixtures as cfx
from machine_sorter.tests import route_fixtures as rf
from machine_sorter.tests import sort_fixtures as sf
from machine_sorter.tests.sort_fixtures import Doc
from machine_sorter.store import SectionStore

AP = sf.approve(*cfx.cond_rules())
IN = sf.fixture_writer(AP, "cond")
OUT = sf.job_writer(AP, "TC", "cond")


def result(status="produced", episode=True, detailed=None, steps=None, outcome_rows=1):
    p = {"type": "CondResult", "outcome": [{"type": "Outcome", "outcome_id": f"o{i}", "episode_status": status}
                                           for i in range(outcome_rows)]}
    if episode:
        p["episode"] = [{"type": "Episode", "episode_id": "e1", "n1": 4}]
    if detailed is not None:
        p["detailed"] = detailed
    if steps is not None:
        p["steps"] = [{"type": "Step", "level": i, "knot": i} for i in range(steps)]
    return p


def checks(payload, writer=OUT):
    r = sort(AP, tag_bytes(AP, "test.cond", payload), writer)
    return r.checks(), r


class Cases(unittest.TestCase):
    def accepted(self, payload, writer=OUT):
        found, r = checks(payload, writer)
        self.assertEqual(found, set(), [(x.check, x.column, x.reason) for x in r.rejections])
        self.assertEqual(r.payload, normalize(AP.schemas["test.cond"], payload))          # case 9: round trip

    def refused(self, payload, writer=OUT):
        found, r = checks(payload, writer)
        self.assertEqual(found, {"condition"}, [(x.check, x.column, x.reason) for x in r.rejections])
        self.assertIsNone(r.payload)

    def test_1_required_table_present(self):
        self.accepted(result("produced", episode=True, detailed=False))

    def test_2_required_table_missing(self):
        self.refused(result("produced", episode=False, detailed=False))

    def test_3_forbidden_table_absent(self):
        self.accepted(result("not-main", episode=False))

    def test_4_forbidden_table_present(self):
        self.refused(result("not-main", episode=True))

    def test_5_missing_or_ambiguous_controller(self):
        """The controlling singleton table absent (its field is required: cardinality) or with two rows."""
        d = Doc(AP, "test.cond", "CondResult")                       # tagged directly: TAG would refuse it
        d.cell("Episode.n1", [("episode_id", "e1")], int=4)
        self.assertEqual(sort(AP, d.bytes(), OUT).checks(), {"cardinality", "condition"})
        d = Doc(AP, "test.cond", "CondResult")
        for o in ("o1", "o2"):
            d.cell("Outcome.episode_status", [("outcome_id", o)], text="produced")
        found = sort(AP, d.bytes(), OUT).checks()
        self.assertEqual(found, {"cardinality", "condition"})              # max_rows 1, and an ambiguous controller
        d = Doc(AP, "test.cond", "CondRequest")
        d.cell("Item.v", [("item_id", "i1")], "u", rat=F(1))
        self.assertEqual(sort(AP, d.bytes(), IN).checks(), {"cardinality", "condition"})  # mode missing

    def test_6_present_empty_versus_absent(self):
        self.accepted(result("produced", detailed=True, steps=0))                     # present, empty
        self.refused(result("produced", detailed=True))                                # absent though required
        self.refused(result("produced", detailed=False, steps=0))                      # present, empty, forbidden

    def test_chained_condition(self):
        """`steps` is controlled by `detailed`, itself conditional: when `detailed` is correctly absent,
        `steps` must be absent; when present, it must follow its own condition."""
        self.accepted(result("not-main", episode=False))                               # both absent
        self.refused(result("not-main", episode=False, steps=1))                       # steps without its controller
        self.accepted(result("produced", detailed=True, steps=2))
        self.refused(result("produced", detailed=False, steps=2))

    def test_scalar_controller_and_scalar_field(self):
        self.accepted({"type": "CondRequest", "mode": "with", "items": []}, IN)
        self.accepted({"type": "CondRequest", "mode": "without"}, IN)
        self.refused({"type": "CondRequest", "mode": "with"}, IN)
        self.refused({"type": "CondRequest", "mode": "without", "items": []}, IN)
        self.refused(result("not-main", episode=False, detailed=True))                 # a forbidden scalar

    def test_a_rejected_controller_value_does_not_cascade(self):
        d = Doc(AP, "test.cond", "CondResult")
        d.cell("Outcome.episode_status", [("outcome_id", "o1")], text="unknown-status")
        d.cell("Episode.n1", [("episode_id", "e1")], int=4)
        self.assertEqual(sort(AP, d.bytes(), OUT).checks(), {"bad-enum"})

    def test_contribution_level_does_not_judge_conditions(self):
        """A contribution may lack the controller that another contribution supplies."""
        d = Doc(AP, "test.cond", "CondRequest")
        d.cell("Item.v", [("item_id", "i1")], "u", rat=F(1))
        self.assertEqual(sort(AP, d.bytes(), IN, level="contribution").checks(), set())

    def test_the_generated_schema_lets_conditional_fields_be_absent(self):
        schema = AP.schemas["test.cond"]
        self.assertFalse(schema.registry._schemas["CondResult"].fields["episode"].required)
        self.assertEqual(schema.bundles["CondResult"].fields["steps"].condition, ("detailed", None, ("true",)))


class RouteAndAssemble(unittest.TestCase):
    """Case 10: a conditional field routed by an edge, its controller supplied by a fixture."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="cr07-")
        cls.ap = sf.approve(*cfx.review_rules())
        ra = cls.ap.schemas["test.ra"]
        lab = rf.Lab(cls.tmp, cls.ap)
        request = lab.plan("RA", ra, rf.make_request(), ra, rf.make_result())
        lab.start()
        result_, invocation = lab.run("RA", "make", request, ra, ra)
        cls.store = SectionStore(f"{cls.tmp}/store")
        cls.instance = cls.store.store_output(cls.ap, lab.runner, result_, invocation).instance_id

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def fixture(self, mode):
        data = tag_bytes(self.ap, "test.rf", {"type": "ReviewRequest", "mode": mode})
        return FixtureSource(data, sha256_hex(data))

    def plan(self, mode, with_edge=True):
        sources = (self.fixture(mode),) + ((EdgeSource("E-REV", self.instance),) if with_edge else ())
        return AssemblyPlan("test.rf", "ReviewRequest", "r1", sources, ("fixture",), ("E-REV",))

    def test_the_edge_alone_is_a_valid_contribution(self):
        c = route(self.ap, "E-REV", self.store, self.instance, to_stage="r1")
        self.assertEqual(c.outcome, ROUTED)                  # no controller in it, and that is not judged here

    def test_mode_with_and_the_lattices_routed(self):
        a = assemble(self.ap, self.store, self.plan("with"))
        self.assertEqual(a.status, "sorted", a.problems)
        self.assertEqual(len(a.sort_result.payload["lattices"]), 4)

    def test_mode_without_but_lattices_routed(self):
        a = assemble(self.ap, self.store, self.plan("without"))
        self.assertEqual((a.status, a.sort_result.checks()), ("rejected", {"condition"}))

    def test_mode_with_but_the_optional_edge_absent(self):
        a = assemble(self.ap, self.store, self.plan("with", with_edge=False))
        self.assertEqual((a.status, a.sort_result.checks()), ("rejected", {"condition"}))

    def test_mode_without_and_no_edge(self):
        self.assertEqual(assemble(self.ap, self.store, self.plan("without", with_edge=False)).status, "sorted")

    def test_stored_through_its_plan(self):
        s = self.store.store_request(self.ap, self.plan("with"), machine_run="m1")
        loaded = self.store.load(s.ruleset_id, s.bundle, s.instance_id, approved=self.ap)
        self.assertEqual(len(self.ap.schemas["test.rf"].decode(loaded.data).payload["lattices"]), 4)


if __name__ == "__main__":
    unittest.main()
