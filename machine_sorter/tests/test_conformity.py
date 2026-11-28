"""INFRA-03 S-2 correction: conformity of rule documents to the approved architecture.

ChatGPT's independent negative cases H-1 ... H-9 (S-2 review, section 6) are
reproduced exactly: the rule document is changed, the approved reference is NOT,
both pass READ, and the checker must refuse. Every case states, written by hand
before running, the exact set of findings, structure and conformity alike.
"""

import unittest

from machine_sorter.checker import CONFORMITY_CODES
from machine_sorter.tests import fixtures as fx
from machine_sorter.tests.test_checker import (BASES, bundle, col, emap, run, section)

CONFORMITY_CASES = []


def case(name, base, *expected, changes_ref=False):
    def register(fn):
        CONFORMITY_CASES.append((name, base, fn, frozenset(tuple(e.split()) for e in expected), changes_ref))
        return fn
    return register


def clear(r):
    for k in fx.RULE_FIELDS:
        r[k] = []


def replace_ref(ref, new):
    ref.clear()
    ref.update(new)


# ================================================================ H-1 ... H-9 (ChatGPT, exactly as specified)
@case("H-1 empty rule document", "p01", "K10 missing-ruleset")
def _(r, ref):
    clear(r)


@case("H-2 Chain keyed by n, foreign keys removed", "p01", "K9 key-mismatch", "K9 fk-mismatch")
def _(r, ref):
    fx.one(r, "tables", table="Chain")["key_columns"] = ["n"]
    col(r, "Chain", "chain_id")["is_key"] = False
    col(r, "Chain", "n")["is_key"] = True
    r["foreign_keys"] = []


@case("H-3 cuts as a list of POS", "p01", "K9 column-mismatch")
def _(r, ref):
    col(r, "Chain", "cuts")["list_item_type"] = "POS"


@case("H-4 CountRequest.n as a dimensionless ID", "p01", "K10 field-mismatch")
def _(r, ref):
    bundle(r, "CountRequest", "n").update(scalar_type="ID", scalar_unit="—")


@case("H-5 CountResult field renamed", "p01", "K10 field-missing", "K10 field-extra")
def _(r, ref):
    bundle(r, "CountResult", "counts")["field"] = "wrong"


@case("H-6 block_length condition reversed", "p01", "K9 condition-mismatch")
def _(r, ref):
    fx.one(r, "conditions", column="block_length")["when_values"] = ["false"]


@case("H-7 count's result section with describe's operation", "p01", "K11 operation-mismatch")
def _(r, ref):
    section(r, "CountResult")["operations"] = ["P01.OP.DESCRIBE"]


@case("H-8 the first foreign key removed", "p01", "K9 fk-mismatch")
def _(r, ref):
    del r["foreign_keys"][0]


@case("H-9 no map for the required routed column width", "routing", "K8 uncovered-column")
def _(r, ref):
    r["edge_maps"].remove(fx.one(r, "edge_maps", to_column="width"))


# ================================================================ one case for every other new finding site
@case("two tables with one architecture ID", "p01",
      "K9 duplicate-architecture-id", "K9 missing-table", "K10 field-mismatch")
def _(r, ref):
    fx.one(r, "tables", table="Composition")["architecture_id"] = "P01.T.Chain"


@case("an architecture ID the reference does not know", "p01",
      "K9 unknown-architecture-id", "K9 fk-mismatch", "K9 missing-table", "K10 field-mismatch")
def _(r, ref):
    fx.one(r, "tables", table="Chain")["architecture_id"] = "P01.T.Chains"


@case("a relation with another operator", "routing", "K9 relation-mismatch")
def _(r, ref):
    r["relations"][0]["op"] = "le"


@case("a relation added", "routing", "K9 relation-mismatch")
def _(r, ref):
    r["relations"].append(dict(r["relations"][0], table="Lattice", relation_id="T1.REL.extra", op="le"))


@case("a foreign key with another scope", "p01", "K9 fk-mismatch")
def _(r, ref):
    fx.one(r, "foreign_keys", fk_id="P01.F.Block.chain")["scope"] = "either"


@case("a constraint removed", "p01", "K9 column-mismatch")
def _(r, ref):
    col(r, "Chain", "cuts")["constraints"] = []


@case("a required column made optional", "p01", "K9 column-mismatch")
def _(r, ref):
    col(r, "Block", "start")["presence"] = "optional"


@case("an ENUM value added", "routing", "K9 column-mismatch")
def _(r, ref):
    col(r, "Row", "phase")["enum_values"] = ["A", "B", "C"]


@case("an approved command removed", "p01", "K10 missing-command", "K11 unknown-command")
def _(r, ref):
    r["commands"].remove(fx.one(r, "commands", command="describe"))


@case("a request bundle renamed everywhere", "p01", "K10 bundle-mismatch", "K10 field-missing")
def _(r, ref):
    for field in ("bundles", "sections", "section_writers"):
        for row in r[field]:
            if row["bundle"] == "CountRequest":
                row["bundle"] = "CountInput"
    fx.one(r, "commands", command="count")["request_bundle"] = "CountInput"


@case("a field's minimum row count changed", "p01", "K10 field-mismatch")
def _(r, ref):
    bundle(r, "RefineRequest", "pairs")["min_rows"] = 2


@case("a rule set beyond a narrowed scope", "p01", "K10 unscoped-command", changes_ref=True)
def _(r, ref):
    replace_ref(ref, fx.p01_count_only()[1])


@case("a document of other executables than the reference describes", "routing",
      "K10 unscoped-command", "K10 unknown-command", "K9 unknown-architecture-id", "K11 unknown-operation",
      changes_ref=True)
def _(r, ref):
    replace_ref(ref, fx.p01_reference())
    ref["scope"] = []


@case("count-only build without its table", "p01", "K9 missing-table", "K6 unknown-table", "K10 field-mismatch",
      changes_ref=True)
def _(r, ref):
    rules, narrowed = fx.p01_count_only()
    r.clear()
    r.update(rules)
    r["tables"], r["columns"] = [], []
    replace_ref(ref, narrowed)


@case("routing to a second required column left unmapped", "routing", "K8 uncovered-column")
def _(r, ref):
    r["edge_maps"].remove(emap(r, 3))


@case("a field condition other than the approved one", "cond", "K10 field-condition-mismatch")
def _(r, ref):
    fx.one(r, "field_conditions", field="steps")["when_values"] = ["false"]


@case("a conditional field the architecture has as optional", "cond", "K10 field-mismatch",
      "K6 not-conditional-field")
def _(r, ref):
    fx.one(r, "bundles", bundle="CondResult", field="episode")["presence"] = "optional"


# ================================================================ positive: correctly scoped partial development
POSITIVE_SCOPE = [
    ("only PROJECT-01 count built, scope narrowed to it", fx.p01_count_only),
    ("PROJECT-01 complete; the reference also knows T1 and T2, which are not in scope",
     lambda: _p01_with_unscoped_knowledge()),
    ("all of P01, T1 and T2 in scope and present", fx.combined),
]


def _p01_with_unscoped_knowledge():
    rules, ref = fx.p01_rules()
    extra = fx.routing_reference()
    for k in fx.REFERENCE_FIELDS:
        if k != "scope":
            ref[k] += extra[k]
    return rules, ref


class Conformity(unittest.TestCase):
    def test_each_case_gives_exactly_its_findings(self):
        for name, base, fn, expected, changes_ref in CONFORMITY_CASES:
            with self.subTest(name):
                rules, ref = BASES[base]()
                fn(rules, ref)
                if not changes_ref:
                    self.assertEqual(ref, BASES[base]()[1], "the approved reference must stay unchanged")
                report = run(rules, ref)
                self.assertEqual(report.codes(), expected,
                                 [(f.check, f.code, f.key, f.column, f.expected, f.actual) for f in report.findings])
                for finding in report.findings:
                    gate = "conformity" if (finding.check, finding.code) in CONFORMITY_CODES else "structure"
                    self.assertEqual(finding.gate, gate)

    def test_h_cases_are_refused(self):
        names = [c[0] for c in CONFORMITY_CASES if c[0].startswith("H-")]
        self.assertEqual([n.split()[0] for n in names], [f"H-{i}" for i in range(1, 10)])

    def test_scoped_partial_development_passes(self):
        for name, build in POSITIVE_SCOPE:
            with self.subTest(name):
                report = run(*build())
                self.assertTrue(report.passed, report.findings)

    def test_internally_consistent_is_not_approved(self):
        """H-2 is consistent in itself (no structure finding) but not the approved architecture."""
        rules, ref = fx.p01_rules()
        CONFORMITY_CASES[1][2](rules, ref)
        report = run(rules, ref)
        self.assertEqual(report.by_gate("structure"), ())
        self.assertFalse(report.passed)


if __name__ == "__main__":
    unittest.main()
