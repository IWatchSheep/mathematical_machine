"""Containers for the plug-in demonstration (the Author's proposal): one permanent sorter, many containers.

A container is a rule document plus its approved architecture reference. All containers here
except PROJECT-01 are TEST-ONLY. Two have nothing to do with the mathematical machine at all:
- ``demo.library``: books, members and loans (a three-part key, two foreign keys, a BOOL
  condition, a relation between two times, an S.C constraint);
- ``demo.measure``: series and readings with a four-part key that includes a rational time and an
  ENUM channel (a composite key of three kinds).
Plus the approved PROJECT-01 container expanded (an extra table, field and foreign key) and
reduced (only `count`).
"""

from fractions import Fraction as F

from machine_sorter.tests import fixtures as fx
from machine_sorter.tests import sort_fixtures as sf

U = fx.U


def library():
    rules, ref = fx.empty_rules(), fx.empty_reference()
    b = fx.Builder(rules, ref, "demo.library", "LB", "LB")
    b.table("Book", "LB.T.Book", "one row = one book", ["isbn"], [
        ("isbn", "ID", U), ("title", "TEXT", U), ("pages", "POS", U), ("has_subtitle", "BOOL", U),
        ("subtitle", "TEXT", U, {"presence": "conditional"}), ("price", "RAT", U, {"constraints": ["S.C.nonneg"]})])
    b.table("Member", "LB.T.Member", "one row = one member", ["member_id"], [("member_id", "ID", U)])
    b.table("Loan", "LB.T.Loan", "one row = one loan", ["isbn", "member_id", "day"], [
        ("isbn", "ID", U), ("member_id", "ID", U), ("day", "NAT", U), ("out_time", "TIME", "u"),
        ("due_time", "TIME", "u")])
    b.fk("LB.F.Loan.book", "Loan", ["isbn"], "Book", ["isbn"])
    b.fk("LB.F.Loan.member", "Loan", ["member_id"], "Member", ["member_id"])
    b.condition("Book", "subtitle", "has_subtitle", ["true"])
    b.relation("Loan", "LB.REL.due", "out_time", "lt", "due_time")
    b.table_field("LendRequest", "books", "Book")
    b.table_field("LendRequest", "members", "Member")
    b.table_field("LendRequest", "loans", "Loan")
    b.table_field("LendResult", "loans", "Loan")
    b.command("lend", "LendRequest", "LendResult", ["LB.OP.LEND"])
    return rules, sf.reference_from_rules(rules)


def measure():
    rules, ref = fx.empty_rules(), fx.empty_reference()
    b = fx.Builder(rules, ref, "demo.measure", "MS", "MS")
    b.table("Series", "MS.T.Series", "one row = one series", ["series"], [("series", "ID", U), ("label", "TEXT", U)])
    b.table("Reading", "MS.T.Reading", "one row = one reading", ["series", "t", "k", "channel"], [
        ("series", "ID", U), ("t", "TIME", "u"), ("k", "NAT", U), ("channel", "ENUM", U, {"enum": ["a", "b"]}),
        ("value", "RAT", "u")])
    b.fk("MS.F.Reading.series", "Reading", ["series"], "Series", ["series"])
    b.table_field("RecordRequest", "series", "Series")
    b.table_field("RecordRequest", "readings", "Reading", presence="optional", min_rows=0)
    b.table_field("RecordResult", "readings", "Reading", min_rows=0)
    b.command("record", "RecordRequest", "RecordResult", ["MS.OP.RECORD"])
    return rules, sf.reference_from_rules(rules)


def p01_expanded():
    """The approved PROJECT-01 container with one more table (Label), field and foreign key."""
    rules, ref = fx.p01_rules()
    b = fx.Builder.__new__(fx.Builder)
    b.p, b.ref, b.rs, b.comp, b.prefix = rules, ref, "project01.io", "P01", "P01"
    b.table("Label", "P01.T.Label", "one row = one label of a chain", ["chain_id"], [
        ("chain_id", "ID", U), ("text", "TEXT", U)])
    b.fk("P01.F.Label.chain", "Label", ["chain_id"], "Chain", ["chain_id"])
    b.table_field("DescribeRequest", "labels", "Label", presence="optional", min_rows=0)
    fx._ref_rows(ref, "P01", "project01.io", tables=[("P01.T.Label", ["chain_id"])],
                 columns=[("P01.T.Label", "chain_id", "ID", None, U, "required", None, []),
                          ("P01.T.Label", "text", "TEXT", None, U, "required", None, [])],
                 fks=[("P01.AF.Label.chain", "P01.T.Label", ["chain_id"], "P01.T.Chain", ["chain_id"])],
                 table_fields=[("DescribeRequest", "labels", "P01.T.Label", "optional", 0)])
    return rules, ref


def chain_payload(**extra):
    return {"type": "DescribeRequest", "chains": [{"type": "Chain", "chain_id": "c1", "n": 6, "cuts": [2, 4]}], **extra}


# (name, approved project container?, build, [(ruleset, valid payload, broken payload, expected rejection checks)]).
# A broken payload is valid field by field (TAG accepts it) but wrong as a table, so SORT must refuse it.
CONTAINERS = [
    ("PROJECT-01 (approved)", True, fx.p01_rules, [
        ("project01.io", chain_payload(),
         {"type": "DescribeRequest", "chains": [{"type": "Chain", "chain_id": "c1", "n": 6, "cuts": [2, 4]}] * 2},
         {"duplicate"})]),
    ("PROJECT-01 expanded (test-only)", False, p01_expanded, [
        ("project01.io", chain_payload(labels=[{"type": "Label", "chain_id": "c1", "text": "six"}]),
         chain_payload(labels=[{"type": "Label", "chain_id": "c9", "text": "none"}]), {"missing-reference"})]),
    ("PROJECT-01 reduced to count (test-only scope)", True, fx.p01_count_only, [
        ("project01.io", {"type": "CountResult", "counts": [
            {"type": "Count", "n": 6, "partitions": 32, "equal_partitions": 4}]},
         {"type": "CountResult", "counts": []}, {"cardinality"})]),
    ("fitting, rational values (test-only)", False, sf.example_rules, [
        ("test.fitting", {"type": "FitRowsRequest", "modes": ["G"], "rows": [{"type": "Row", "row_id": "r", "phase": "A"}],
                          "sounds": [{"type": "Sound", "row_id": "r", "group_index": 0, "sound_index": 0,
                                      "start": F(1, 3), "end": F(1, 2)}]},
         {"type": "FitRowsRequest", "modes": ["G"], "rows": [{"type": "Row", "row_id": "r", "phase": "A"}],
          "sounds": [{"type": "Sound", "row_id": "r", "group_index": 0, "sound_index": 0,
                      "start": F(1, 2), "end": F(1, 3)}]}, {"relation"})]),
    ("journey, all-key tables (test-only)", False, sf.example_rules, [
        ("test.journey", {"type": "JourneyRequest", "states": [{"type": "State", "state": "A"}],
                          "edges": [{"type": "Edge", "from_state": "A", "to_state": "A"}],
                          "path": [{"type": "PathStep", "step_index": 0, "state": "A"}]},
         {"type": "JourneyRequest", "states": [{"type": "State", "state": "A"}],
          "edges": [{"type": "Edge", "from_state": "A", "to_state": "B"}],
          "path": [{"type": "PathStep", "step_index": 0, "state": "A"}]}, {"missing-reference"})]),
    ("library, unrelated to the machine (test-only)", False, library, [
        ("demo.library", {"type": "LendRequest",
                          "books": [{"type": "Book", "isbn": "b1", "title": "T", "pages": 100, "has_subtitle": True,
                                     "subtitle": "S", "price": F(25, 2)}],
                          "members": [{"type": "Member", "member_id": "m1"}],
                          "loans": [{"type": "Loan", "isbn": "b1", "member_id": "m1", "day": 3, "out_time": F(1),
                                     "due_time": F(15)}]},
         {"type": "LendRequest",
          "books": [{"type": "Book", "isbn": "b1", "title": "T", "pages": 100, "has_subtitle": False,
                     "subtitle": "S", "price": F(25, 2)}],
          "members": [{"type": "Member", "member_id": "m1"}],
          "loans": [{"type": "Loan", "isbn": "b1", "member_id": "m1", "day": 3, "out_time": F(1), "due_time": F(15)}]},
         {"condition"})]),
    ("measurements, a four-part key with a rational part (test-only)", False, measure, [
        ("demo.measure", {"type": "RecordRequest", "series": [{"type": "Series", "series": "s", "label": "L"}],
                          "readings": [{"type": "Reading", "series": "s", "t": F(1, 3), "k": 0, "channel": "a",
                                        "value": F(-2)},
                                       {"type": "Reading", "series": "s", "t": F(1, 3), "k": 0, "channel": "b",
                                        "value": F(5)}]},
         {"type": "RecordRequest", "series": [{"type": "Series", "series": "s", "label": "L"}],
          "readings": [{"type": "Reading", "series": "s", "t": F(1, 3), "k": 0, "channel": "a", "value": F(1)}] * 2},
         {"duplicate"})]),
    ("routing and ownership (test-only)", False, None, []),       # filled below: the S-6 route rules
]


def _route_rules():
    from machine_sorter.tests import route_fixtures as rf
    return rf.route_rules()


CONTAINERS[-1] = ("routing and ownership (test-only)", False, _route_rules, [
    ("test.rc", {"type": "PairRequest", "label": "L", "total": 3, "lattices": [
        {"type": "Lattice", "lattice_id": "x", "width": F(2), "offset": F(0)}]},
     {"type": "PairRequest", "label": "L", "total": 3, "lattices": [
         {"type": "Lattice", "lattice_id": "x", "width": F(2), "offset": F(0)},
         {"type": "Lattice", "lattice_id": "x", "width": F(3), "offset": F(0)}]}, {"conflict", "duplicate"})])


def invalid_containers():
    """(name, rules, reference): containers the sorter must refuse (NotApproved)."""
    out = []

    def changed(name, change, build=fx.p01_rules):
        rules, ref = build()
        change(rules, ref)
        out.append((name, rules, ref))

    changed("a BOOL key column", lambda r, f: (fx.one(r, "columns", table="Refinement", column="pair_id").update(
        column_type="BOOL"), fx.one(f, "columns", architecture_id="P01.T.Refinement", column="pair_id").update(
        column_type="BOOL")))
    changed("a table and a bundle with one name", lambda r, f: None, lambda: fx.p01_rules(count_table="CountResult"))
    changed("the reserved field 'sources'",
            lambda r, f: fx.one(r, "bundles", bundle="JoinMeetResult", field="joinmeet").update(field="sources"))
    changed("an unknown column type", lambda r, f: fx.one(r, "columns", table="Chain", column="n").update(
        column_type="COMPLEX"))
    changed("a bundle field of a table that does not exist",
            lambda r, f: fx.one(r, "bundles", bundle="CountResult", field="counts").update(table="Nothing"))
    changed("rules that do not match their approved reference",
            lambda r, f: fx.one(r, "columns", table="Chain", column="cuts").update(list_item_type="POS"))
    changed("an empty container for a non-empty scope", lambda r, f: r.update(fx.empty_rules()))
    return out
