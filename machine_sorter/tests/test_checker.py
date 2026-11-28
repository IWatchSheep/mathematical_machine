"""INFRA-03 S-2: rule checker tests (README §G.4.4.7, S.K1-S.K11).

Each negative case changes one thing in a positive fixture and states, written
by hand before running, the exact set of (check, code) findings it must give.
Every changed document is first written and read back through S.OP.READ, so
each case is a structurally valid rule document that only the checker refuses.

Two responsibilities (ChatGPT, S-2 review):
- ``CASES`` (the original 132) test internal consistency. Their **structure**
  findings must equal the expected set exactly; a **conformity** finding counts
  only when the case names it (a change that breaks a rule usually also departs
  from the approved architecture, and that is tested by the conformity cases).
- ``CONFORMITY_CASES`` (test_conformity.py) test conformity to the approved
  reference. **All** their findings must equal the expected set exactly, and the
  approved reference stays unchanged unless the case says otherwise.
"""

import copy
import pathlib
import re
import unittest

from machine_sorter import (check_rules, checks_csv, encode_reference, encode_rules, findings_csv,
                            read_reference, read_rules)
from machine_sorter.checker import CHECK_DESCRIPTIONS, CONFORMITY_CODES, FINDINGS_HEADER
from machine_sorter.tests import fixtures as fx

from machine_sorter.tests import cond_fixtures as cfx  # noqa: E402

BASES = {"p01": fx.p01_rules, "routing": fx.routing_rules, "cond": cfx.cond_rules}
CASES = []


def case(name, base, *expected):
    def register(fn):
        CASES.append((name, base, fn, frozenset(tuple(e.split()) for e in expected)))
        return fn
    return register


def run(rules, ref):
    """READ both documents (so each case is valid at stage S-1), then CHECK."""
    doc, rdoc = read_rules(encode_rules(rules)), read_reference(encode_reference(ref))
    return check_rules(doc.payload, rdoc.payload)


# ---------------------------------------------------------------- helpers
def col(r, table, column, rs=None):
    m = {"table": table, "column": column}  # rs: needed where two rule sets share a table name
    if rs:
        m["ruleset_id"] = rs
    return fx.one(r, "columns", **m)


def arch(ref, aid, column):
    return fx.one(ref, "columns", architecture_id=aid, column=column)


def set_col(r, ref, table, column, aid, rs=None, **changes):
    """Change a column in the rules and in the dictionary alike (so S.K9 still agrees)."""
    col(r, table, column, rs).update(changes)
    a = arch(ref, aid, column)
    for k in ("column_type", "unit", "presence"):
        if k in changes:
            a[k] = changes[k]


def rename_table(r, old, new):
    for field in ("tables", "columns", "foreign_keys", "conditions", "relations", "bundles"):
        for row in r[field]:
            for k in ("table", "target_table"):
                if row.get(k) == old:
                    row[k] = new


def step(r, n, edge="I-T1"):
    return fx.one(r, "edge_steps", edge_id=edge, step=n)


def emap(r, item):
    return fx.one(r, "edge_maps", edge_id="I-T1", item=item)


def lit(**v):
    return {"type": "Literal", **v}


def bundle(r, b, field):
    return fx.one(r, "bundles", bundle=b, field=field)


def section(r, b):
    return fx.one(r, "sections", bundle=b)


def writer(r, b):
    return fx.one(r, "section_writers", bundle=b)


def p01_row(type_name, /, **cols):
    return {"type": type_name, "ruleset_id": "project01.io", "version": "1.0.0", **cols}


def add_tag_table(r, ref):
    """A fourth producer table (Tag) in MakeResult, used by the join cases: added to the rules
    and to the approved architecture alike."""
    b = fx.Builder.__new__(fx.Builder)
    b.p, b.ref, b.rs, b.comp, b.prefix = r, ref, "test.producer", "T1", "T1"
    b.table("Tag", "T1.T.Tag", "one row = one tag of a row", ["tag_id"],
            [("tag_id", "ID", fx.U), ("row_id", "ID", fx.U)])
    b.table_field("MakeResult", "tags", "Tag")
    fx._ref_rows(ref, "T1", "test.producer", tables=[("T1.T.Tag", ["tag_id"])],
                 columns=[("T1.T.Tag", "tag_id", "ID", None, fx.U, "required", None, []),
                          ("T1.T.Tag", "row_id", "ID", None, fx.U, "required", None, [])],
                 table_fields=[("MakeResult", "tags", "T1.T.Tag", "required", 1)])


def join_tag(r, ref, on_left, on_right):
    add_tag_table(r, ref)
    r["edge_steps"].append({"type": "EdgeStep", "edge_id": "I-T1", "pipeline": "p", "step": 10, "op": "join",
                            "table": "Tag", "on_left": on_left, "on_right": on_right})
    r["edge_steps"].append({"type": "EdgeStep", "edge_id": "I-T1", "pipeline": "p", "step": 11,
                            "op": "expect", "cardinality": "exactly-one"})


def add_edge(r, edge_id, frm, from_bundle, to, to_bundle):
    r["edges"].append({"type": "Edge", "edge_id": edge_id, "from_ruleset": frm, "from_bundle": from_bundle,
                       "to_ruleset": to, "to_bundle": to_bundle})


# ================================================================ S.K1
@case("K1 duplicate RuleSet row", "p01", "K1 duplicate-key")
def _(r, ref):
    r["rulesets"].append(copy.deepcopy(r["rulesets"][0]))


@case("K1 duplicate rule_id", "p01", "K1 duplicate-rule-id")
def _(r, ref):
    col(r, "Chain", "n")["rule_id"] = col(r, "Chain", "cuts")["rule_id"]


@case("K1 duplicate position", "p01", "K1 duplicate-position")
def _(r, ref):
    col(r, "Chain", "cuts")["position"] = 1


@case("K1 row of an unknown rule set version", "routing", "K1 orphan-ruleset")
def _(r, ref):
    r["relations"][0]["version"] = "2.0.0"


@case("K1 relation on an unknown table", "routing", "K1 orphan-table")
def _(r, ref):
    r["relations"][0]["table"] = "Missing"


@case("K1 writer of an unknown section", "p01", "K1 orphan-section")
def _(r, ref):
    r["section_writers"].append(p01_row("SectionWriter", bundle="Nope", writer_id="fixture", kind="fixture"))


@case("K1 map of an unknown edge", "routing", "K1 orphan-edge")
def _(r, ref):
    r["edge_maps"].append(dict(emap(r, 2), edge_id="I-X"))


@case("K1 table and bundle named alike (literal P01 transcription)", "p01", "K1 name-collision")
def _(r, ref):
    r.clear()
    r.update(fx.p01_rules(count_table="CountResult")[0])


@case("K1 two versions of one rule set", "p01", "K1 ambiguous-ruleset", "K10 no-commands")
def _(r, ref):
    r["rulesets"].append(dict(r["rulesets"][0], version="2.0.0", schema_version="2.0.0"))


# ================================================================ S.K2
@case("K2 bad ID", "p01", "K2 bad-id")
def _(r, ref):
    col(r, "Chain", "n")["rule_id"] = "P01 R bad"


@case("K2 negative position", "p01", "K2 bad-number")
def _(r, ref):
    col(r, "Chain", "n")["position"] = -1


@case("K2 bad schema version", "p01", "K2 bad-version")
def _(r, ref):
    r["rulesets"][0]["schema_version"] = "1.0"


@case("K2 bad schema name", "p01", "K2 bad-name")
def _(r, ref):
    r["rulesets"][0]["schema"] = "Project01"


@case("K2 table name not a type name", "p01", "K2 bad-name")
def _(r, ref):
    rename_table(r, "JoinMeet", "joinMeet")


@case("K2 bundle field name not a field name", "p01", "K2 bad-name")
def _(r, ref):
    bundle(r, "JoinMeetResult", "joinmeet")["field"] = "joinMeet"


@case("K2 OFFSET type", "p01", "K2 bad-type")
def _(r, ref):
    set_col(r, ref, "Chain", "n", "P01.T.Chain", column_type="OFFSET")


@case("K2 list item type on a non-list", "p01", "K2 list-item-mismatch")
def _(r, ref):
    col(r, "Chain", "n")["list_item_type"] = "NAT"


@case("K2 list of KEY", "p01", "K2 bad-list-item-type")
def _(r, ref):
    col(r, "Composition", "parts")["list_item_type"] = "KEY"


@case("K2 unknown unit", "p01", "K2 bad-unit")
def _(r, ref):
    set_col(r, ref, "Chain", "n", "P01.T.Chain", unit="seconds")


@case("K2 unknown presence", "p01", "K2 bad-presence")
def _(r, ref):
    col(r, "Chain", "n")["presence"] = "sometimes"


@case("K2 enum values on a POS column", "p01", "K2 enum-values-mismatch")
def _(r, ref):
    col(r, "Chain", "n")["enum_values"] = ["a"]


@case("K2 repeated enum values", "routing", "K2 bad-enum-values")
def _(r, ref):
    col(r, "Row", "phase")["enum_values"] = ["A", "A"]


@case("K2 unknown constraint", "p01", "K2 unknown-constraint")
def _(r, ref):
    col(r, "Chain", "n")["constraints"] = ["S.C.prime"]


@case("K2 numeric constraint on an ID", "p01", "K2 constraint-unsuitable")
def _(r, ref):
    col(r, "Chain", "chain_id")["constraints"] = ["S.C.nonneg"]


@case("K2 list constraint on a POS", "p01", "K2 constraint-unsuitable")
def _(r, ref):
    col(r, "Chain", "n")["constraints"] = ["S.C.unique-elements"]


@case("K2 strictly increasing list of IDs", "p01", "K2 constraint-unsuitable")
def _(r, ref):
    col(r, "Chain", "cuts")["list_item_type"] = "ID"


# ================================================================ S.K3
@case("K3 empty key", "p01", "K3 empty-key", "K3 is-key-mismatch")
def _(r, ref):
    fx.one(r, "tables", table="Refinement")["key_columns"] = []


@case("K3 repeated key column", "p01", "K3 duplicate-key-column")
def _(r, ref):
    fx.one(r, "tables", table="Refinement")["key_columns"] = ["pair_id", "pair_id"]


@case("K3 key column without a ColumnRule", "p01", "K3 missing-key-column")
def _(r, ref):
    fx.one(r, "tables", table="Refinement")["key_columns"] = ["pair_id", "extra"]


@case("K3 optional key column", "p01", "K3 key-not-required")
def _(r, ref):
    col(r, "Refinement", "pair_id")["presence"] = "optional"


@case("K3 LIST key column", "p01", "K3 key-is-list")
def _(r, ref):
    fx.one(r, "tables", table="Composition")["key_columns"] = ["parts"]
    col(r, "Composition", "parts")["is_key"] = True
    col(r, "Composition", "chain_id")["is_key"] = False


@case("K3 is_key disagrees with key_columns", "p01", "K3 is-key-mismatch")
def _(r, ref):
    col(r, "Refinement", "a_refines_b")["is_key"] = True


@case("K3 BOOL key column (F-13)", "p01", "K3 key-type")
def _(r, ref):
    set_col(r, ref, "Refinement", "pair_id", "P01.T.Refinement", column_type="BOOL")


@case("K3 KEY key column (F-13)", "p01", "K3 key-type")
def _(r, ref):
    set_col(r, ref, "Refinement", "pair_id", "P01.T.Refinement", column_type="KEY")


@case("K2 table named SourceRef (F-14)", "p01", "K2 bad-name")
def _(r, ref):
    rename_table(r, "JoinMeet", "SourceRef")


@case("K2 bundle field named sources (F-14)", "p01", "K2 bad-name")
def _(r, ref):
    bundle(r, "JoinMeetResult", "joinmeet")["field"] = "sources"


# ================================================================ S.K4
def fk(r, fk_id="P01.F.Block.chain"):
    return fx.one(r, "foreign_keys", fk_id=fk_id)


@case("K4 unknown FK presence", "p01", "K4 bad-enum")
def _(r, ref):
    fk(r)["presence"] = "maybe"


@case("K4 unknown FK scope", "p01", "K4 bad-enum")
def _(r, ref):
    fk(r)["scope"] = "nowhere"


@case("K4 FK without columns", "p01", "K4 bad-columns")
def _(r, ref):
    fk(r)["columns"] = []


@case("K4 FK column does not exist", "p01", "K4 unknown-column")
def _(r, ref):
    fk(r)["columns"] = ["chainid"]


@case("K4 FK target table does not exist", "p01", "K4 unknown-target")
def _(r, ref):
    fk(r)["target_table"] = "Chains"


@case("K4 FK target columns are not the target key", "p01", "K4 target-not-key")
def _(r, ref):
    fk(r)["target_columns"] = ["n"]


@case("K4 FK with more columns than the target key", "p01", "K4 arity-mismatch")
def _(r, ref):
    fk(r)["columns"] = ["chain_id", "block_index"]


@case("K4 FK column of another type", "p01", "K4 type-mismatch")
def _(r, ref):
    fk(r)["columns"] = ["block_index"]


# ================================================================ S.K5
def cond(r):
    return fx.one(r, "conditions", column="block_length")


@case("K5 condition on an unknown column", "p01", "K5 unknown-column", "K5 missing-condition")
def _(r, ref):
    cond(r)["column"] = "blocklength"


@case("K5 condition on a required column", "p01", "K5 not-conditional")
def _(r, ref):
    r["conditions"].append(dict(cond(r), column="block_count"))


@case("K5 unknown when_column", "p01", "K5 unknown-when-column")
def _(r, ref):
    cond(r)["when_column"] = "isequal"


@case("K5 when_column neither ENUM nor BOOL", "p01", "K5 bad-when-type")
def _(r, ref):
    cond(r)["when_column"] = "block_count"


@case("K5 when value not a BOOL value", "p01", "K5 bad-when-value")
def _(r, ref):
    cond(r)["when_values"] = ["yes"]


@case("K5 conditional column without a condition", "p01", "K5 missing-condition")
def _(r, ref):
    r["conditions"].remove(cond(r))


@case("K5 condition depending on itself", "p01", "K5 cycle")
def _(r, ref):
    col(r, "ChainProperties", "is_equal")["presence"] = "conditional"
    r["conditions"].append(dict(cond(r), column="is_equal"))


# ================================================================ S.K6
@case("K6 unknown field kind", "p01", "K6 bad-field-kind")
def _(r, ref):
    bundle(r, "CountRequest", "n")["field_kind"] = "number"


@case("K6 unknown field presence", "p01", "K6 bad-presence")
def _(r, ref):
    bundle(r, "CountRequest", "n")["presence"] = "maybe"


@case("K6 table field with a scalar column", "p01", "K6 field-kind-columns")
def _(r, ref):
    bundle(r, "CountResult", "counts")["scalar_unit"] = "—"


@case("K6 table field without min_rows", "p01", "K6 table-field-incomplete")
def _(r, ref):
    del bundle(r, "CountResult", "counts")["min_rows"]


@case("K6 table field of an unknown table", "p01", "K6 unknown-table")
def _(r, ref):
    bundle(r, "CountResult", "counts")["table"] = "Counts"


@case("K6 one table in two fields", "p01", "K6 table-in-two-fields")
def _(r, ref):
    r["bundles"].append(dict(bundle(r, "DescribeResult", "chains"), field="chains2"))


@case("K6 min_rows above max_rows", "p01", "K6 min-gt-max")
def _(r, ref):
    bundle(r, "CountResult", "counts")["max_rows"] = 0


@case("K6 scalar field with a table column", "p01", "K6 field-kind-columns")
def _(r, ref):
    bundle(r, "CountRequest", "n")["min_rows"] = 0


@case("K6 scalar field without a unit", "p01", "K6 scalar-field-incomplete")
def _(r, ref):
    del bundle(r, "CountRequest", "n")["scalar_unit"]


@case("K6 KEY scalar", "p01", "K6 bad-scalar-type")
def _(r, ref):
    bundle(r, "CountRequest", "n")["scalar_type"] = "KEY"


@case("K6 unknown scalar unit", "p01", "K6 bad-scalar-unit")
def _(r, ref):
    bundle(r, "CountRequest", "n")["scalar_unit"] = "sec"


@case("K6 LIST scalar without an item type", "p01", "K6 scalar-list-mismatch")
def _(r, ref):
    bundle(r, "CountRequest", "n")["scalar_type"] = "LIST"


@case("K6 ENUM scalar without values", "p01", "K6 scalar-enum-mismatch")
def _(r, ref):
    bundle(r, "CountRequest", "n")["scalar_type"] = "ENUM"


# ================================================================ S.K6, conditional fields (CR-07)
def fcond(r, field):
    return fx.one(r, "field_conditions", field=field)


@case("K6 conditional field without its condition", "cond", "K6 missing-field-condition")
def _(r, ref):
    r["field_conditions"].remove(fcond(r, "episode"))


@case("K6 condition on a required field", "cond", "K6 not-conditional-field")
def _(r, ref):
    r["field_conditions"].append(dict(fcond(r, "episode"), field="outcome"))


@case("K6 condition on a field the bundle does not have", "cond", "K6 not-conditional-field")
def _(r, ref):
    r["field_conditions"].append(dict(fcond(r, "episode"), field="nothing"))


@case("K6 controller that is not a field", "cond", "K6 unknown-controller")
def _(r, ref):
    fcond(r, "items")["when_field"] = "nope"


@case("K6 scalar controller with a column", "cond", "K6 unknown-controller")
def _(r, ref):
    fcond(r, "items")["when_column"] = "mode"


@case("K6 table controller without its column", "cond", "K6 unknown-controller")
def _(r, ref):
    del fcond(r, "episode")["when_column"]


@case("K6 table controller of an unknown column", "cond", "K6 unknown-controller")
def _(r, ref):
    fcond(r, "episode")["when_column"] = "status"


@case("K6 table controller that may have several rows", "cond", "K6 controller-not-singleton")
def _(r, ref):
    del fx.one(r, "bundles", bundle="CondResult", field="outcome")["max_rows"]


@case("K6 controller neither ENUM nor BOOL", "cond", "K6 bad-controller-type")
def _(r, ref):
    fcond(r, "episode")["when_column"] = "outcome_id"


@case("K6 controller value not of its values", "cond", "K6 bad-controller-value")
def _(r, ref):
    fcond(r, "episode")["when_values"] = ["maybe"]


@case("K6 controller value list empty", "cond", "K6 bad-controller-value")
def _(r, ref):
    fcond(r, "steps")["when_values"] = []


@case("K6 field conditions in a cycle", "cond", "K6 field-condition-cycle")
def _(r, ref):
    fcond(r, "detailed").update(when_field="detailed", when_values=["true"])     # BOOL, controlling itself
    del fcond(r, "detailed")["when_column"]


# ================================================================ S.K7
def rel(r):
    return r["relations"][0]


@case("K7 unknown relation operator", "routing", "K7 bad-op")
def _(r, ref):
    rel(r)["op"] = "gt"


@case("K7 relation of a column with itself", "routing", "K7 same-column")
def _(r, ref):
    rel(r)["right"] = "offset"


@case("K7 relation on an unknown column", "routing", "K7 unknown-column")
def _(r, ref):
    rel(r)["right"] = "widthh"


@case("K7 relation between ENUM columns", "routing", "K7 not-rational")
def _(r, ref):
    r["relations"].append(dict(rel(r), table="Fit", relation_id="T1.REL.x", left="mode", right="status"))


@case("K7 relation between different units", "routing", "K7 unit-mismatch", "K8 map-type")
def _(r, ref):
    set_col(r, ref, "Lattice", "offset", "T1.T.Lattice", rs="test.producer", unit="abs1")


# ================================================================ S.K8
def edge(r, edge_id="I-T1"):
    return fx.one(r, "edges", edge_id=edge_id)


@case("K8 edge from an unknown rule set", "routing", "K8 unknown-ruleset")
def _(r, ref):
    edge(r)["from_ruleset"] = "test.nope"


@case("K8 edge from an unknown bundle", "routing", "K8 unknown-bundle")
def _(r, ref):
    edge(r)["from_bundle"] = "MakeResults"


@case("K8 edge from a request bundle", "routing", "K8 from-not-result", "K11 unlisted-edge")
def _(r, ref):
    add_edge(r, "I-T2", "test.producer", "MakeRequest", "test.consumer", "UseRequest")


@case("K8 edge into a result bundle", "routing", "K8 to-not-request")
def _(r, ref):
    add_edge(r, "I-T2", "test.producer", "MakeResult", "test.consumer", "UseResult")


@case("K8 unknown step operation", "routing", "K8 bad-op")
def _(r, ref):
    step(r, 3)["op"] = "count"


@case("K8 step with a column of another operation", "routing", "K8 step-columns")
def _(r, ref):
    step(r, 3)["table"] = "Row"


@case("K8 pipeline not beginning with start", "routing", "K8 first-not-start")
def _(r, ref):
    r["edge_steps"].append(dict(step(r, 3), step=0))


@case("K8 second start", "routing", "K8 second-start")
def _(r, ref):
    r["edge_steps"].append(dict(step(r, 1), step=10))


@case("K8 join of a table outside the producer bundle", "routing", "K8 table-not-in-bundle")
def _(r, ref):
    r["edge_steps"].append(dict(step(r, 8), step=10, table="Nope"))


@case("K8 the same table twice in a pipeline", "routing", "K8 table-twice")
def _(r, ref):
    r["edge_steps"].append(dict(step(r, 4), step=10, table="Row", on_left=["Fit.row_id"], on_right=["Row.row_id"]))


@case("K8 join without right columns", "routing", "K8 join-arity")
def _(r, ref):
    join_tag(r, ref, ["Row.row_id"], [])


@case("K8 join left column not in the tuples", "routing", "K8 unknown-reference")
def _(r, ref):
    join_tag(r, ref, ["Nope.row_id"], ["Tag.row_id"])


@case("K8 join right column not of the joined table", "routing", "K8 unknown-reference")
def _(r, ref):
    join_tag(r, ref, ["Row.row_id"], ["Fit.row_id"])


@case("K8 join columns of different types", "routing", "K8 join-type")
def _(r, ref):
    join_tag(r, ref, ["Lattice.width"], ["Tag.row_id"])


@case("K8 unknown cardinality", "routing", "K8 bad-cardinality")
def _(r, ref):
    step(r, 3)["cardinality"] = "many"


@case("K8 filter on a table not yet in the tuples", "routing", "K8 unknown-reference")
def _(r, ref):
    step(r, 2)["column"] = "Fit.mode"


@case("K8 filter without values", "routing", "K8 bad-literal")
def _(r, ref):
    step(r, 2)["values"] = []


@case("K8 literal with two values", "routing", "K8 bad-literal")
def _(r, ref):
    step(r, 2)["values"] = [lit(text="A", int=1)]


@case("K8 literal not of the column's values", "routing", "K8 literal-type")
def _(r, ref):
    step(r, 2)["values"] = [lit(text="C")]


@case("K8 status scope not 'each'", "routing", "K8 bad-scope")
def _(r, ref):
    step(r, 7)["scope"] = "all"


@case("K8 status without ok values", "routing", "K8 bad-literal")
def _(r, ref):
    step(r, 7)["ok_values"] = []


@case("K8 status value both ok and blocked", "routing", "K8 status-overlap")
def _(r, ref):
    step(r, 7)["blocked_values"] = [lit(text="fitted")]


@case("K8 unknown map kind", "routing", "K8 bad-to-kind", "K8 uncovered-column")
def _(r, ref):
    emap(r, 2)["to_kind"] = "row"


@case("K8 map from an unknown column", "routing", "K8 unknown-reference")
def _(r, ref):
    emap(r, 2)["from"] = "Lattice.depth"


@case("K8 maps without a final expect", "routing", "K8 map-not-expected")
def _(r, ref):
    r["edge_steps"].remove(step(r, 9))


@case("K8 scalar map with a key rule", "routing", "K8 map-columns")
def _(r, ref):
    emap(r, 1)["to_key"] = "same-key"


@case("K8 scalar map from a collection", "routing", "K8 map-cardinality")
def _(r, ref):
    step(r, 9)["cardinality"] = "one-or-more"


@case("K8 scalar map to an unknown field", "routing", "K8 map-bad-destination", "K8 uncovered-field")
def _(r, ref):
    emap(r, 1)["to_field"] = "lattice_b"


@case("K8 scalar map of another type", "routing", "K8 map-type")
def _(r, ref):
    bundle(r, "UseRequest", "lattice_a")["scalar_type"] = "TEXT"


@case("K8 cell map without a key rule", "routing", "K8 map-columns")
def _(r, ref):
    del emap(r, 2)["to_key"]


@case("K8 cell map to a table outside the request", "routing", "K8 map-bad-destination",
      "K8 uncovered-column")
def _(r, ref):
    emap(r, 2)["to_table"] = "Out"


@case("K8 cell map to an unknown column", "routing", "K8 map-bad-destination", "K8 uncovered-column")
def _(r, ref):
    emap(r, 2)["to_column"] = "depth"


@case("K8 cell map into a key column", "routing", "K8 map-to-key", "K8 uncovered-column")
def _(r, ref):
    emap(r, 2)["to_column"] = "lattice_id"


@case("K8 cell map of another type", "routing", "K8 map-type")
def _(r, ref):
    emap(r, 2)["from"] = "Lattice.offset"


@case("K8 unknown key rule", "routing", "K8 bad-to-key")
def _(r, ref):
    emap(r, 2)["to_key"] = "keep"


@case("K8 fixture-qualified key into an unqualified table", "routing", "K8 key-mismatch")
def _(r, ref):
    emap(r, 2)["to_key"] = "fixture-qualified"


@case("K8 key columns from an unknown column", "routing", "K8 unknown-reference")
def _(r, ref):
    emap(r, 2).update(to_key="from-columns", key_columns=["Nope.x"])


@case("K8 map of a pipeline without steps", "routing", "K8 unknown-pipeline")
def _(r, ref):
    r["edge_maps"].append(dict(emap(r, 2), pipeline="q"))


@case("K8 required routed field without a contributor", "routing", "K8 uncovered-field")
def _(r, ref):
    r["edge_maps"].remove(emap(r, 1))


@case("K8 cycle between commands", "routing", "K8 cycle")
def _(r, ref):
    add_edge(r, "I-T3", "test.consumer", "UseResult", "test.producer", "MakeRequest")
    r["section_writers"].append({"type": "SectionWriter", "ruleset_id": "test.producer", "version": "1.0.0",
                                 "bundle": "MakeRequest", "writer_id": "I-T3", "kind": "edge", "edge_id": "I-T3"})


# ================================================================ S.K9
@case("K9 unknown architecture ID", "p01", "K9 unknown-architecture-id")
def _(r, ref):
    fx.one(r, "tables", table="Chain")["architecture_id"] = "P01.T.Chains"


@case("K9 column differs from the dictionary", "p01", "K9 column-mismatch")
def _(r, ref):
    arch(ref, "P01.T.Chain", "n")["unit"] = "—"


# ================================================================ S.K10
@case("K10 rule set without commands", "p01", "K10 no-commands")
def _(r, ref):
    r["rulesets"].append({"type": "RuleSet", "ruleset_id": "project99.io", "version": "1.0.0",
                          "schema": "project99.io", "schema_version": "1.0.0"})


@case("K10 rule set with two components", "p01", "K10 mixed-components", "K10 missing-command", "K11 bad-owner")
def _(r, ref):
    fx.one(r, "commands", command="count")["component"] = "P02"


@case("K10 command not in the dictionary", "p01", "K10 unknown-command")
def _(r, ref):
    ref["commands"].remove(fx.one(ref, "commands", command="count"))


@case("K10 command in two rule sets", "routing", "K10 duplicate-command", "K10 unknown-bundle")
def _(r, ref):
    r["rulesets"].append({"type": "RuleSet", "ruleset_id": "test.copy", "version": "1.0.0",
                          "schema": "test.copy", "schema_version": "1.0.0"})
    r["commands"].append(dict(fx.one(r, "commands", command="use"), ruleset_id="test.copy"))


@case("K10 command with an unknown bundle", "p01", "K10 unknown-bundle", "K11 role-mismatch")
def _(r, ref):
    fx.one(r, "commands", command="count")["request_bundle"] = "CountReq"


@case("K10 command with one bundle for both", "p01", "K10 same-bundle", "K11 role-mismatch")
def _(r, ref):
    fx.one(r, "commands", command="count")["result_bundle"] = "CountRequest"


@case("K10 dictionary command without a Command row", "p01", "K10 missing-command", "K11 unknown-command")
def _(r, ref):
    r["commands"].remove(fx.one(r, "commands", command="count"))


# ================================================================ S.K11
@case("K11 bundle without a section", "p01", "K11 missing-section")
def _(r, ref):
    r["sections"].remove(section(r, "CountResult"))
    r["section_writers"].remove(writer(r, "CountResult"))


@case("K11 section of an unknown bundle", "p01", "K11 unknown-bundle")
def _(r, ref):
    r["sections"].append(dict(section(r, "CountResult"), bundle="Ghost"))


@case("K11 two commands share a bundle", "p01", "K11 shared-section", "K11 role-mismatch")
def _(r, ref):
    fx.one(r, "commands", command="refine")["result_bundle"] = "JoinMeetResult"


@case("K11 section of an unknown command", "p01", "K11 unknown-command")
def _(r, ref):
    section(r, "CountResult")["command"] = "counts"


@case("K11 unknown role", "p01", "K11 bad-role")
def _(r, ref):
    section(r, "CountResult")["role"] = "middle"


@case("K11 request section marked output", "p01", "K11 role-mismatch", "K11 output-writer")
def _(r, ref):
    section(r, "CountRequest")["role"] = "output"


@case("K11 section owned by another executable", "p01", "K11 bad-owner", "K11 unknown-operation")
def _(r, ref):
    section(r, "CountRequest")["owner"] = "P02"


@case("K11 section without operations", "p01", "K11 no-operations")
def _(r, ref):
    section(r, "CountRequest")["operations"] = []


@case("K11 unknown operation", "p01", "K11 unknown-operation")
def _(r, ref):
    section(r, "CountRequest")["operations"] = ["P01.OP.SUM"]


@case("K11 verification table not a table field", "p01", "K11 bad-verification-table")
def _(r, ref):
    section(r, "CountResult")["verification_tables"] = ["countz"]


@case("K11 unknown writer kind", "p01", "K11 bad-writer-kind")
def _(r, ref):
    writer(r, "CountRequest")["kind"] = "person"


@case("K11 fixture writer with an edge column", "p01", "K11 writer-columns")
def _(r, ref):
    writer(r, "CountRequest")["edge_id"] = "I-01"


@case("K11 output section with two writers", "p01", "K11 output-writer")
def _(r, ref):
    r["section_writers"].append(dict(writer(r, "CountRequest"), bundle="CountResult"))


@case("K11 output writer of another job", "p01", "K11 output-writer-mismatch")
def _(r, ref):
    writer(r, "CountResult")["command"] = "describe"


@case("K11 input section without writers", "p01", "K11 no-writer")
def _(r, ref):
    r["section_writers"].remove(writer(r, "CountRequest"))


@case("K11 input section written by a job", "p01", "K11 input-writer-kind")
def _(r, ref):
    writer(r, "CountRequest").update(kind="job", component="P01", command="count")


@case("K11 edge writer of an edge into another bundle", "p01", "K11 edge-writer-target")
def _(r, ref):
    r["section_writers"].append(p01_row("SectionWriter", bundle="CountRequest", writer_id="I-99",
                                        kind="edge", edge_id="I-99"))


@case("K11 edge into a section that does not list it", "routing", "K11 unlisted-edge", "K11 no-writer")
def _(r, ref):
    r["section_writers"].remove(writer(r, "UseRequest"))


# ================================================================ positive variants (must pass)
POSITIVE = []


def positive(name, base):
    def register(fn):
        POSITIVE.append((name, base, fn))
        return fn
    return register


@positive("LIST of ENUM scalar with values (like FitRowsRequest.modes)", "p01")
def _(r, ref):
    r["bundles"].append(p01_row("BundleRule", bundle="CountRequest", field="modes", field_kind="scalar",
                                scalar_type="LIST", scalar_list_item_type="ENUM", scalar_enum_values=["G", "S"],
                                scalar_unit="—", presence="optional"))
    ref["bundle_fields"].append({"type": "ArchBundleField", "component": "P01", "bundle": "CountRequest",
                                 "field": "modes", "field_kind": "scalar", "scalar_type": "LIST",
                                 "scalar_list_item_type": "ENUM", "scalar_enum_values": ["S", "G"],
                                 "scalar_unit": "—", "presence": "optional"})


@positive("verification table that is a table field of an output", "p01")
def _(r, ref):
    section(r, "CountResult")["verification_tables"] = ["counts"]


@positive("a valid extra join and expect", "routing")
def _(r, ref):
    join_tag(r, ref, ["Row.row_id"], ["Tag.row_id"])


@positive("from-columns key built from the source key column", "routing")
def _(r, ref):
    emap(r, 2).update(to_key="from-columns", key_columns=["Lattice.lattice_id"])


@positive("an optional FK with upstream scope (approved as such)", "p01")
def _(r, ref):
    fk(r).update(presence="optional", scope="upstream")
    fx.one(ref, "foreign_keys", fk_id="P01.AF.Block.chain").update(presence="optional", scope="upstream")


class PositiveFixtures(unittest.TestCase):
    def test_bases_pass(self):
        for name, build in list(BASES.items()) + [("combined", fx.combined)]:
            with self.subTest(name):
                report = run(*build())
                self.assertTrue(report.passed, report.findings)
                self.assertEqual([c[3] for c in report.checks], ["pass"] * 11)

    def test_positive_variants_pass(self):
        for name, base, fn in POSITIVE:
            with self.subTest(name):
                rules, ref = BASES[base]()
                fn(rules, ref)
                report = run(rules, ref)
                self.assertTrue(report.passed, report.findings)


class NegativeCases(unittest.TestCase):
    def test_each_case_gives_exactly_its_findings(self):
        for name, base, fn, expected in CASES:
            with self.subTest(name):
                rules, ref = BASES[base]()
                fn(rules, ref)
                report = run(rules, ref)
                found = {c for c in report.codes() if c not in CONFORMITY_CODES or c in expected}
                self.assertEqual(found, expected,
                                 [(f.check, f.code, f.key, f.column, f.actual) for f in report.findings])

    def test_every_code_has_a_case(self):
        source = pathlib.Path(check_rules.__code__.co_filename).read_text(encoding="utf-8")
        codes = set(re.findall(r'f\.add\("(K\d+)", "([a-z-]+)"', source))
        from machine_sorter.tests.test_conformity import CONFORMITY_CASES
        covered = set().union(*(e for *_, e in CASES), *(c[3] for c in CONFORMITY_CASES))
        self.assertEqual(codes - covered, set())
        self.assertLessEqual(CONFORMITY_CODES, codes)

    def test_every_check_has_a_failing_case(self):
        failing = {c for *_, e in CASES for c, _ in e}
        self.assertEqual(failing, set(CHECK_DESCRIPTIONS))

    def test_checks_do_not_change_the_input(self):
        rules, ref = fx.routing_rules()
        step(rules, 3)["op"] = "count"
        before = (copy.deepcopy(rules), copy.deepcopy(ref))
        check_rules(rules, ref)
        self.assertEqual((rules, ref), before)


class Reports(unittest.TestCase):
    def test_findings_csv(self):
        rules, ref = fx.p01_rules()
        col(rules, "Chain", "n")["unit"] = "=cmd()"
        arch(ref, "P01.T.Chain", "n")["unit"] = "=cmd()"
        report = check_rules(rules, ref)
        lines = findings_csv(report).decode("utf-8").splitlines()
        self.assertEqual(lines[0], ",".join(FINDINGS_HEADER))
        self.assertEqual(len(lines), 2)
        self.assertIn("'=cmd()", lines[1])           # formula-leading cell neutralized
        self.assertTrue(lines[1].startswith(
            "K2,bad-unit,structure,project01.io,ColumnRule,project01.io/1.0.0/Chain/n,unit"))

    def test_checks_csv(self):
        rules, ref = fx.p01_rules()
        set_col(rules, ref, "Chain", "n", "P01.T.Chain", presence="sometimes")
        lines = checks_csv(check_rules(rules, ref)).decode("utf-8").splitlines()
        self.assertEqual(lines[0], "check,description,findings,status")
        self.assertEqual(len(lines), 12)
        self.assertTrue(lines[2].startswith("K2,") and lines[2].endswith(",1,fail"))
        self.assertTrue(all(line.endswith(",0,pass") for i, line in enumerate(lines[1:], 1) if i != 2))

    def test_report_is_deterministic(self):
        rules, ref = fx.routing_rules()
        r2, f2 = copy.deepcopy(rules), copy.deepcopy(ref)
        for p in (r2, f2):
            for k, v in p.items():
                if isinstance(v, list):
                    v.reverse()
        emap(rules, 2)["to_key"] = "keep"
        emap(r2, 2)["to_key"] = "keep"
        self.assertEqual(findings_csv(check_rules(rules, ref)), findings_csv(check_rules(r2, f2)))


if __name__ == "__main__":
    unittest.main()
