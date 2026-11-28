"""Test-only rule sets and a small laboratory for INFRA-03 S-6 (ROUTE, ASSEMBLE, STORE, LOAD).

**These rule sets are test material, not project rule sets** (as in sort_fixtures.py):
- RA ``test.ra``, command ``make``: Row, Fit, Lattice (the I-01 producer shape of §G.4.4.4);
- RB ``test.rb``: ``use`` (a singleton edge E-USE, shaped like I-01), ``collect`` (collection
  edge E-ALL, one-or-more, like I-04), ``gather`` (E-ANY, zero-or-more), ``qualify`` (E-Q,
  fixture-qualified keys);
- RC ``test.rc``, command ``pair``: a request assembled from a fixture, an RA edge (E-PA) and
  an RD edge (E-PD), like P09 ``correspond`` (E-S7e);
- RD ``test.rd``, command ``count``.

``Lab`` builds one controlled program per component: it answers each planned input with a
planned output document (with INFRA-01 provenance), runs it through the accepted INFRA-02
runner, and stores and loads sections with the section store. The programs do not import
machine_exchange: they write their canonical documents themselves, as an independent
producer would (as in machine_runner's own test fixtures).
"""

import json
import pathlib
from fractions import Fraction as F

from machine_exchange import sha256_hex
from machine_runner import ApprovedArtifact, Runner, build_artifact_manifest, build_call_manifest, load_call_manifest
from machine_sorter.store import SectionStore
from machine_sorter.tests import fixtures as fx
from machine_sorter.tests import sort_fixtures as sf

U = fx.U


def _producers(rules, ruleset, table, producers):
    fx.one(rules, "tables", ruleset_id=ruleset, table=table)["producers"] = list(producers)


def route_rules():
    rules, ref = fx.empty_rules(), fx.empty_reference()

    ra = fx.Builder(rules, ref, "test.ra", "RA", "RA")
    ra.table("Row", "RA.T.Row", "one row = one row", ["row_id"], [
        ("row_id", "ID", U), ("phase", "ENUM", U, {"enum": ["A", "B"]})])
    ra.table("Fit", "RA.T.Fit", "one row = one fit", ["fit_id"], [
        ("fit_id", "ID", U), ("row_id", "ID", U), ("mode", "ENUM", U, {"enum": ["G", "S"]}),
        ("status", "ENUM", U, {"enum": ["fitted", "unconstrained"]}),
        ("lattice_id", "ID", U, {"presence": "conditional"})])
    ra.table("Lattice", "RA.T.Lattice", "one row = one lattice", ["lattice_id"], [
        ("lattice_id", "ID", U), ("width", "WIDTH", "u"), ("offset", "RAT", "u")])
    ra.fk("RA.F.Fit.row", "Fit", ["row_id"], "Row", ["row_id"])
    ra.fk("RA.F.Fit.lattice", "Fit", ["lattice_id"], "Lattice", ["lattice_id"], presence="optional")
    ra.condition("Fit", "lattice_id", "status", ["fitted"])
    ra.table_field("MakeRequest", "rows", "Row")
    ra.table_field("MakeResult", "rows", "Row")
    ra.table_field("MakeResult", "fits", "Fit")
    ra.table_field("MakeResult", "lattices", "Lattice", presence="optional", min_rows=0)
    ra.command("make", "MakeRequest", "MakeResult", ["RA.OP.MAKE"])
    for t in ("Row", "Fit", "Lattice"):
        _producers(rules, "test.ra", t, ["fixture", "RA"])
        fx.one(rules, "tables", ruleset_id="test.ra", table=t)["consumers"] = ["RA", "RB", "RC"]

    rb = fx.Builder(rules, ref, "test.rb", "RB", "RB")
    rb.table("Lattice", "RB.T.Lattice", "one row = one routed lattice", ["lattice_id"], [
        ("lattice_id", "ID", U), ("width", "WIDTH", "u"), ("offset", "RAT", "u", {"constraints": ["S.C.nonneg"]})])
    rb.table("QLattice", "RB.T.QLattice", "one row = one lattice of one source fixture", ["fixture_id", "lattice_id"], [
        ("fixture_id", "ID", U), ("lattice_id", "ID", U), ("width", "WIDTH", "u"), ("offset", "RAT", "u")])
    sf._scalar(rb, "UseRequest", "lattice_a", "ID", U)
    rb.table_field("UseRequest", "lattices", "Lattice")
    rules["bundles"][-1]["max_rows"] = 1
    for cmd, bundle, edge in (("collect", "Collect", "E-ALL"), ("gather", "Gather", "E-ANY")):
        rb.table_field(f"{bundle}Request", "lattices", "Lattice", min_rows=0 if cmd == "gather" else 1)
        rb.table_field(f"{bundle}Result", "lattices", "Lattice", min_rows=0)
    rb.table_field("UseResult", "lattices", "Lattice")
    rb.table_field("QualifyRequest", "qlattices", "QLattice")
    rb.table_field("QualifyResult", "qlattices", "QLattice")
    rb.command("use", "UseRequest", "UseResult", ["RB.OP.USE"], input_writers=("E-USE",))
    rb.command("collect", "CollectRequest", "CollectResult", ["RB.OP.COLLECT"], input_writers=("E-ALL",))
    rb.command("gather", "GatherRequest", "GatherResult", ["RB.OP.GATHER"], input_writers=("E-ANY",))
    rb.command("qualify", "QualifyRequest", "QualifyResult", ["RB.OP.QUALIFY"], input_writers=("E-Q",))
    _producers(rules, "test.rb", "Lattice", ["RA", "RB"])
    _producers(rules, "test.rb", "QLattice", ["RA", "RB"])

    rd = fx.Builder(rules, ref, "test.rd", "RD", "RD")
    rd.table("Count", "RD.T.Count", "one row = the count for one n", ["n"], [("n", "POS", U), ("total", "POS", U)])
    sf._scalar(rd, "CountRequest", "n", "POS", U)
    rd.table_field("CountResult", "counts", "Count")
    rd.command("count", "CountRequest", "CountResult", ["RD.OP.COUNT"])
    fx.one(rules, "tables", ruleset_id="test.rd", table="Count")["consumers"] = ["RD", "RC"]

    rc = fx.Builder(rules, ref, "test.rc", "RC", "RC")
    rc.table("Lattice", "RC.T.Lattice", "one row = one routed lattice", ["lattice_id"], [
        ("lattice_id", "ID", U), ("width", "WIDTH", "u"), ("offset", "RAT", "u")])
    sf._scalar(rc, "PairRequest", "label", "ID", U)
    sf._scalar(rc, "PairRequest", "total", "POS", U)
    rc.table_field("PairRequest", "lattices", "Lattice")
    rc.table_field("PairResult", "lattices", "Lattice")
    rc.command("pair", "PairRequest", "PairResult", ["RC.OP.PAIR"], input_writers=("fixture", "E-PA", "E-PD"))
    _producers(rules, "test.rc", "Lattice", ["fixture", "RA", "RC"])

    def edge(edge_id, frm, from_bundle, to, to_bundle, steps, maps):
        rules["edges"].append({"type": "Edge", "edge_id": edge_id, "from_ruleset": frm, "from_bundle": from_bundle,
                               "to_ruleset": to, "to_bundle": to_bundle})
        for n, (op, cols) in enumerate(steps, 1):
            rules["edge_steps"].append({"type": "EdgeStep", "edge_id": edge_id, "pipeline": "p", "step": n, "op": op,
                                        **cols})
        for i, cols in enumerate(maps, 1):
            rules["edge_maps"].append({"type": "EdgeMap", "edge_id": edge_id, "pipeline": "p", "item": i,
                                       "role": "lattice_a", **cols})

    def text(v):
        return {"type": "Literal", "text": v}

    def cell(src, table, column, to_key="same-key"):
        return {"from": src, "to_kind": "cell", "to_table": table, "to_column": column, "to_key": to_key}

    edge("E-USE", "test.ra", "MakeResult", "test.rb", "UseRequest", [
        ("start", {"table": "Row"}), ("filter", {"column": "Row.phase", "values": [text("A")]}),
        ("expect", {"cardinality": "exactly-one"}),
        ("join", {"table": "Fit", "on_left": ["Row.row_id"], "on_right": ["Fit.row_id"]}),
        ("filter", {"column": "Fit.mode", "values": [text("G")]}), ("expect", {"cardinality": "exactly-one"}),
        ("status", {"column": "Fit.status", "ok_values": [text("fitted")], "blocked_values": [text("unconstrained")],
                    "scope": "each"}),
        ("join", {"table": "Lattice", "on_left": ["Fit.lattice_id"], "on_right": ["Lattice.lattice_id"]}),
        ("expect", {"cardinality": "exactly-one"})],
        [{"from": "Lattice.lattice_id", "to_kind": "scalar", "to_field": "lattice_a"},
         cell("Lattice.width", "Lattice", "width"), cell("Lattice.offset", "Lattice", "offset")])
    for edge_id, bundle, card in (("E-ALL", "CollectRequest", "one-or-more"), ("E-ANY", "GatherRequest", "zero-or-more")):
        edge(edge_id, "test.ra", "MakeResult", "test.rb", bundle,
             [("start", {"table": "Lattice"}), ("expect", {"cardinality": card})],
             [cell("Lattice.width", "Lattice", "width"), cell("Lattice.offset", "Lattice", "offset")])
    edge("E-Q", "test.ra", "MakeResult", "test.rb", "QualifyRequest",
         [("start", {"table": "Lattice"}), ("expect", {"cardinality": "one-or-more"})],
         [cell("Lattice.width", "QLattice", "width", "fixture-qualified"),
          cell("Lattice.offset", "QLattice", "offset", "fixture-qualified")])
    edge("E-PA", "test.ra", "MakeResult", "test.rc", "PairRequest",
         [("start", {"table": "Lattice"}), ("filter", {"column": "Lattice.lattice_id", "values": [text("row2.G")]}),
          ("expect", {"cardinality": "exactly-one"})],
         [cell("Lattice.width", "Lattice", "width"), cell("Lattice.offset", "Lattice", "offset")])
    edge("E-PD", "test.rd", "CountResult", "test.rc", "PairRequest",
         [("start", {"table": "Count"}), ("expect", {"cardinality": "exactly-one"})],
         [{"from": "Count.total", "to_kind": "scalar", "to_field": "total"}])
    return rules, sf.reference_from_rules(rules)


# ---------------------------------------------------------------- producer payloads (the master-example shape)
def make_result(fits=("row2.G", "row2.S", "row3.G", "row3.S"), unconstrained=(), fixture_sha=None, offset=None):
    """RA's MakeResult for rows row2 (phase A) and row3 (phase B); lattice <fit> per fitted fit."""
    widths = {"row2.G": F(2), "row2.S": F(1, 2), "row3.G": F(3, 2), "row3.S": F(1, 2)}
    p = {"type": "MakeResult", "rows": [{"type": "Row", "row_id": "row2", "phase": "A"},
                                        {"type": "Row", "row_id": "row3", "phase": "B"}], "fits": [], "lattices": []}
    for fit in fits:
        row = {"type": "Fit", "fit_id": fit, "row_id": fit.split(".")[0], "mode": fit.split(".")[1]}
        if fit in unconstrained:
            row["status"] = "unconstrained"
        else:
            row.update(status="fitted", lattice_id=fit)
            p["lattices"].append({"type": "Lattice", "lattice_id": fit, "width": widths[fit],
                                  "offset": F(0) if offset is None else offset})
        p["fits"].append(row)
    if fixture_sha:
        p["sources"] = [{"type": "SourceRef", "ref_id": f"fx-{lat['lattice_id']}", "derived_table": "Lattice",
                         "derived_key": [{"type": "KeyPart", "column": "lattice_id", "text": lat["lattice_id"]}],
                         "role": "fixture", "origin": "fixture", "source_document_sha256": fixture_sha,
                         "source_table": "Row", "source_key": [{"type": "KeyPart", "column": "row_id",
                                                                "text": lat["lattice_id"].split(".")[0]}]}
                        for lat in p["lattices"]]
    return p


def make_request(rows=("row2", "row3"), tag=""):
    return {"type": "MakeRequest", "rows": [{"type": "Row", "row_id": r + tag, "phase": "A" if r == "row2" else "B"}
                                            for r in rows]}


# ---------------------------------------------------------------- the laboratory
PROGRAM = r'''
import hashlib, json, os, sys
ANSWERS = json.loads(@ANSWERS@)
COMPONENT = "@COMPONENT@"


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


args = sys.argv[1:]
inp, out = args[args.index("--input") + 1], args[args.index("--output") + 1]
data = open(inp, "rb").read()
sha = hashlib.sha256(data).hexdigest()
answer = ANSWERS[sha]
doc = {"type": "Document", "format": "machine-exchange", "format_version": "1.0.0",
       "schema": answer["schema"], "schema_version": answer["schema_version"], "payload": answer["payload"],
       "provenance": {"type": "Provenance",
                      "producer": {"type": "Producer", "component": COMPONENT, "interface_version": "1.0.0",
                                   "artifact_version": "1.0.0"},
                      "inputs": [{"type": "InputFile", "name": "input", "sha256": sha}]}}
tmp = out + ".tmp"
with open(tmp, "wb") as f:
    f.write(canonical(doc))
os.replace(tmp, out)
sys.exit(0)
'''


class Lab:
    """Controlled programs + the accepted INFRA-02 runner + a section store, in one folder."""

    def __init__(self, root, approved):
        self.root = pathlib.Path(root)
        self.approved = approved
        self.answers = {}               # component -> {input sha: answer}
        self.runner = None
        self.store = SectionStore(self.root / "store")

    def plan(self, component, request_schema, request_payload, answer_schema, answer_payload):
        """Plan one run: the request bytes it will receive and the document it will answer."""
        request = request_schema.encode(request_payload)
        wire = answer_schema.registry.to_wire(answer_payload, set(answer_schema.bundles))
        name, version = answer_schema.schema
        self.answers.setdefault(component, {})[sha256_hex(request)] = {
            "schema": name, "schema_version": version, "payload": wire}
        return request

    def start(self):
        approved = []
        for component, answers in sorted(self.answers.items()):
            base = f"dist/{component}/v1.0.0"
            folder = self.root / "artifacts" / base / f"{component}_v1.0.0"
            folder.mkdir(parents=True)
            program = PROGRAM.replace("@ANSWERS@", repr(json.dumps(answers))).replace("@COMPONENT@", component)
            (folder / "prog.py").write_text(program, encoding="utf-8")
            manifest = build_artifact_manifest(
                folder, component=component, interface_version="1.0.0", artifact_version="1.0.0", entry="prog.py",
                launcher="python", build={"source_commit": "test", "recipe": "route_fixtures.Lab",
                                          "python_version": "test", "packaging_tool": "none (source launcher)"})
            (self.root / "artifacts" / base / "manifest.json").write_bytes(manifest)
            approved.append(ApprovedArtifact(component, "1.0.0", "1.0.0", f"{base}/manifest.json",
                                             f"{base}/{component}_v1.0.0", sha256_hex(manifest)))
        data = build_call_manifest("route-tests", "1.0.0", approved)
        (self.root / "call.json").write_bytes(data)
        call = load_call_manifest(self.root / "call.json", sha256_hex(data))
        (self.root / "runs").mkdir()
        self.runner = Runner(call, self.root / "artifacts", self.root / "runs")
        return self

    def run(self, component, command, request, request_schema, answer_schema):
        """(result, invocation): one execution through INFRA-02; the caller keeps the invocation."""
        invocation = self.runner.prepare(component, request, command=command)
        result = self.runner.execute(invocation, request, input_registry=request_schema.registry,
                                     output_registry=answer_schema.registry)
        return result, invocation
