"""A TEST-ONLY container with conditional bundle fields (CR-07).

``test.cond`` (component TC), command ``cond``:
- request ``CondRequest``: scalar ``mode`` ENUM(with, without); table field ``items`` present iff
  mode = with (a scalar controller);
- result ``CondResult``: a singleton table field ``outcome`` (Outcome, max_rows 1) whose column
  ``episode_status`` ENUM(produced, not-main) controls two fields: the table field ``episode``
  and the scalar ``detailed`` BOOL. The table field ``steps`` is present iff ``detailed`` = true:
  a CHAINED condition (its controller is itself conditional).
The shape follows README §G.5.7 (episode "C: episode produced"); it is test material, not P07.
"""

from machine_sorter.tests import fixtures as fx
from machine_sorter.tests import sort_fixtures as sf

U = fx.U


def _cond(b, bundle, field, when_field, values, when_column=None):
    row = b._row("FieldConditionRule", bundle=bundle, field=field, when_field=when_field, when_values=list(values))
    if when_column:
        row["when_column"] = when_column
    b.p["field_conditions"].append(row)


def cond_rules():
    rules, ref = fx.empty_rules(), fx.empty_reference()
    b = fx.Builder(rules, ref, "test.cond", "TC", "TC")
    b.table("Item", "TC.T.Item", "one row = one item", ["item_id"], [("item_id", "ID", U), ("v", "RAT", "u")])
    b.table("Outcome", "TC.T.Outcome", "one row = the outcome", ["outcome_id"], [
        ("outcome_id", "ID", U), ("episode_status", "ENUM", U, {"enum": ["produced", "not-main"]})])
    b.table("Episode", "TC.T.Episode", "one row = one episode", ["episode_id"], [
        ("episode_id", "ID", U), ("n1", "POS", U)])
    b.table("Step", "TC.T.Step", "one row = one step", ["level"], [("level", "NAT", U), ("knot", "NAT", U)])
    sf._scalar(b, "CondRequest", "mode", "ENUM", U, enum=["with", "without"])
    b.table_field("CondRequest", "items", "Item", presence="conditional", min_rows=0)
    b.table_field("CondResult", "outcome", "Outcome")
    rules["bundles"][-1]["max_rows"] = 1
    b.table_field("CondResult", "episode", "Episode", presence="conditional")
    sf._scalar(b, "CondResult", "detailed", "BOOL", U, presence="conditional")
    b.table_field("CondResult", "steps", "Step", presence="conditional", min_rows=0)
    _cond(b, "CondRequest", "items", "mode", ["with"])
    _cond(b, "CondResult", "episode", "outcome", ["produced"], when_column="episode_status")
    _cond(b, "CondResult", "detailed", "outcome", ["produced"], when_column="episode_status")
    _cond(b, "CondResult", "steps", "detailed", ["true"])
    b.command("cond", "CondRequest", "CondResult", ["TC.OP.COND"])
    return rules, sf.reference_from_rules(rules)


def review_rules():
    """The S-6 route rules plus a TEST-ONLY consumer ``test.rf`` (component RF), command ``review``:
    ``ReviewRequest`` has a scalar ``mode`` (from a fixture) and a table field ``lattices``, present
    iff mode = with, routed from RA by edge E-REV (CR-07, case 10)."""
    from machine_sorter.tests import route_fixtures as rf
    rules, _ = rf.route_rules()
    ref = fx.empty_reference()
    b = fx.Builder(rules, ref, "test.rf", "RF", "RF")
    b.table("Lattice", "RF.T.Lattice", "one row = one routed lattice", ["lattice_id"], [
        ("lattice_id", "ID", U), ("width", "WIDTH", "u"), ("offset", "RAT", "u")])
    fx.one(rules, "tables", ruleset_id="test.rf", table="Lattice")["producers"] = ["RA", "RF"]
    sf._scalar(b, "ReviewRequest", "mode", "ENUM", U, enum=["with", "without"])
    b.table_field("ReviewRequest", "lattices", "Lattice", presence="conditional", min_rows=0)
    b.table_field("ReviewResult", "lattices", "Lattice", presence="optional", min_rows=0)
    _cond(b, "ReviewRequest", "lattices", "mode", ["with"])
    b.command("review", "ReviewRequest", "ReviewResult", ["RF.OP.REVIEW"], input_writers=("fixture", "E-REV"))
    rules["edges"].append({"type": "Edge", "edge_id": "E-REV", "from_ruleset": "test.ra", "from_bundle": "MakeResult",
                           "to_ruleset": "test.rf", "to_bundle": "ReviewRequest"})
    for n, (op, cols) in enumerate((("start", {"table": "Lattice"}), ("expect", {"cardinality": "zero-or-more"})), 1):
        rules["edge_steps"].append({"type": "EdgeStep", "edge_id": "E-REV", "pipeline": "p", "step": n, "op": op,
                                    **cols})
    for i, column in enumerate(("width", "offset"), 1):
        rules["edge_maps"].append({"type": "EdgeMap", "edge_id": "E-REV", "pipeline": "p", "item": i, "role": "review",
                                   "from": f"Lattice.{column}", "to_kind": "cell", "to_table": "Lattice",
                                   "to_column": column, "to_key": "same-key"})
    return rules, sf.reference_from_rules(rules)
