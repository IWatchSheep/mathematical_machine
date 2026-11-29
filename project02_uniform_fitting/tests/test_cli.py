"""PROJECT-02 stage 2: the production container and the CLI (cli.py).

Expected results are the README's (tests/expected_cli.py). The verification conditions P02.V1 ... V8 are
checked through the CLI on every row of the stage-1 enumeration, against the oracles of test_core (which
do not use core.py).
"""

import ast
import csv
import io
import itertools
import pathlib
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F
from unittest import mock

from machine_exchange import ERROR_REGISTRY, decode_document, dumps_canonical, sha256_hex
from machine_sorter import NotApproved, check_rules, read_reference, read_rules

from project02_uniform_fitting import cli
from project02_uniform_fitting.container import make_container, reference_source, rules_source
from project02_uniform_fitting.tests import expected_cli as X
from project02_uniform_fitting.tests.test_core import Exhaustive, oracle_width

ROOT = pathlib.Path(__file__).resolve().parents[2]
AP = cli.approved_container()
SCHEMA = AP.schemas[cli.RULESET]


def wire(payload):
    """A request document; values are converted by INFRA-01 but NOT checked by the generated schema, so a
    request the program must refuse can be built."""
    return X.raw(dumps_canonical(SCHEMA.registry.to_wire(payload, set(SCHEMA.bundles))))


class Workspace(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="p02cli-")
        self.dir = pathlib.Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def run_cli(self, command, data, name="case"):
        inp, out = self.dir / f"{name}.in.json", self.dir / f"{name}.out.json"
        inp.write_bytes(data)
        code = cli.main([command, "--input", str(inp), "--output", str(out)])
        problems = pathlib.Path(f"{out}.problems.csv")
        return code, (out.read_bytes() if out.exists() else None), (problems.read_bytes() if problems.exists() else None)

    def result(self, command, payload, name="case"):
        code, out, _ = self.run_cli(command, wire(payload), name)
        self.assertEqual(code, 0, out)
        return SCHEMA.decode(out, require_canonical=True).payload


# ---------------------------------------------------------------------------- container
class Container(unittest.TestCase):
    def test_files_are_the_two_transcriptions(self):
        rules, reference = make_container.documents()
        self.assertEqual((cli.CONTAINER / cli.RULES_FILE).read_bytes(), rules)
        self.assertEqual((cli.CONTAINER / cli.REFERENCE_FILE).read_bytes(), reference)
        self.assertEqual((sha256_hex(rules), sha256_hex(reference)), (cli.RULES_SHA256, cli.REFERENCE_SHA256))

    def test_the_rules_pass_check_against_the_reference(self):
        report = check_rules(read_rules((cli.CONTAINER / cli.RULES_FILE).read_bytes(), require_canonical=True).payload,
                             read_reference((cli.CONTAINER / cli.REFERENCE_FILE).read_bytes(),
                                            require_canonical=True).payload)
        self.assertTrue(report.passed, [(f.check, f.code) for f in report.findings])

    def test_the_reference_is_written_independently(self):
        """reference_source.py does not import (or otherwise use) rules_source.py."""
        tree = ast.parse((ROOT / "project02_uniform_fitting/container/reference_source.py").read_text(encoding="utf-8"))
        imported = {a.name for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
        imported |= {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
        self.assertFalse(any("rules" in name for name in imported), imported)

    def test_the_conformity_gate_refuses_a_different_reference(self):
        """A rule set that differs from the approved reference in one place is refused (K9/K10)."""
        cases = {
            "column type": lambda r: next(c for c in r["columns"] if (c["architecture_id"], c["column"]) ==
                                          ("P02.T.Gap", "multiple")).update(column_type="NAT"),
            "unit": lambda r: next(c for c in r["columns"] if (c["architecture_id"], c["column"]) ==
                                   ("P02.T.Lattice", "width")).update(unit="cols1"),
            "relation": lambda r: r["relations"].pop(),
            "condition": lambda r: r["conditions"].pop(0),
            "foreign key": lambda r: r["foreign_keys"].pop(0),
            "bundle field": lambda r: r["bundle_fields"].pop(),
        }
        rules = rules_source.build()
        for name, change in cases.items():
            with self.subTest(name):
                ref = reference_source.build()
                change(ref)
                report = check_rules(rules, ref)
                self.assertFalse(report.passed)
                self.assertTrue(report.by_gate("conformity"))

    def test_only_the_production_rule_set(self):
        rules = AP.payload
        self.assertEqual([r["ruleset_id"] for r in rules["rulesets"]], ["project02.io"])
        self.assertEqual({c["command"]: (c["request_bundle"], c["result_bundle"]) for c in rules["commands"]},
                         {"fit-rows": ("FitRowsRequest", "FitRowsResult"), "fit-set": ("FitSetRequest", "FitSetResult"),
                          "skeleton": ("SkeletonRequest", "SkeletonResult")})
        self.assertEqual({k: v[0] for k, v in cli.COMMANDS.items()},
                         {c["command"]: c["request_bundle"] for c in rules["commands"]})
        self.assertEqual(rules["edges"], [])

    def test_an_altered_container_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            for n in (cli.RULES_FILE, cli.REFERENCE_FILE):
                (folder / n).write_bytes((cli.CONTAINER / n).read_bytes())
            (folder / cli.RULES_FILE).write_bytes((folder / cli.RULES_FILE).read_bytes().replace(b'"POS"', b'"NAT"', 1))
            with self.assertRaises(NotApproved):
                cli.approved_container(folder)
        with tempfile.TemporaryDirectory() as tmp:
            inp, out = pathlib.Path(tmp) / "in.json", pathlib.Path(tmp) / "out.json"
            inp.write_bytes(wire(X.CASES["X-SET"][1]))
            with mock.patch.object(cli, "RULES_SHA256", "0" * 64):
                self.assertEqual(cli.main(["fit-set", "--input", str(inp), "--output", str(out)]), 1)


# ---------------------------------------------------------------------------- expected results
class ExpectedResults(Workspace):
    def test_every_acceptance_example(self):
        for name, (command, request, expected) in X.CASES.items():
            with self.subTest(name):
                self.assertEqual(self.result(command, request, name), expected)

    def test_row_and_sound_data_are_copied_exactly(self):
        request = dict(X.CASES["X-FIT-M"][1], sounds=X.ATTRIBUTE_SOUNDS)
        res = self.result("fit-rows", request)
        self.assertEqual(res["sounds"], X.ATTRIBUTE_SOUNDS)
        self.assertEqual(res["rows"], X.ROWS_M)

    def test_request_order_does_not_matter(self):
        command, request, expected = X.CASES["X-FIT-M"]
        shuffled = dict(request, rows=request["rows"][::-1], sounds=request["sounds"][::-1], modes=["S", "G"])
        self.assertEqual(self.result(command, shuffled), expected)
        command, request, expected = X.CASES["X-SET"]
        self.assertEqual(self.result(command, dict(request, sets=request["sets"][::-1])), expected)

    def test_output_document(self):
        data = wire(X.CASES["X-SET"][1])
        code, out, problems = self.run_cli("fit-set", data)
        self.assertEqual((code, problems), (0, None))
        doc = SCHEMA.decode(out, require_canonical=True)
        self.assertEqual((doc.schema, doc.schema_version), ("project02.io", "1.0.0"))
        p = doc.provenance["producer"]
        self.assertEqual((p["component"], p["interface_version"], p["artifact_version"]), ("P02", "1.0.0", "source"))
        self.assertEqual([i["sha256"] for i in doc.provenance["inputs"]], [sha256_hex(data)])
        self.assertEqual(len({self.run_cli("fit-set", data, f"d{i}")[1] for i in range(3)}), 1)    # deterministic

    def test_every_result_passes_sort_as_an_output_section(self):
        for name, (command, request, expected) in X.CASES.items():
            with self.subTest(name):
                cli.self_check(AP, command, expected)

    def test_fitted_and_unconstrained_fields(self):
        fits = {f["set_id"]: f for f in self.result("fit-set", X.CASES["X-SET"][1])["fits"]}
        for sid, f in fits.items():
            if f["status"] == "fitted":
                self.assertEqual((f["lattice_id"], "reason" in f), (sid, False))
            else:
                self.assertEqual((f["reason"], "lattice_id" in f), ("fewer than 2 boundary points", False))
            self.assertNotIn("row_id", f)


# ---------------------------------------------------------------------------- P02.V1 ... V8 through the CLI
def request_rows(rows, phases=("A", "B")):
    out_rows, sounds = [], []
    for i, r in enumerate(rows):
        rid = f"r{i}"
        out_rows.append({"type": "Row", "row_id": rid, "phase": phases[i % len(phases)]})
        for g, group in enumerate(r.groups):
            for s, snd in enumerate(group):
                sounds.append(X.sound(rid, g, s, snd.start, snd.end))
    return out_rows, sounds


class VerificationConditions(Workspace):
    ROWS = list(Exhaustive.rows(None))

    def test_v1_to_v7_fit_rows(self):
        for start in range(0, len(self.ROWS), 100):
            chunk = self.ROWS[start:start + 100]
            rows, sounds = request_rows(chunk)
            res = self.result("fit-rows", {"type": "FitRowsRequest", "rows": rows, "sounds": sounds,
                                           "modes": ["G", "S"]}, name=f"c{start}")
            self.assertEqual(res["sounds"], sorted(sounds, key=lambda s: (s["row_id"], s["group_index"],
                                                                          s["sound_index"])))
            pts = {}
            for b in res["boundaries"]:
                pts.setdefault(b["set_id"], []).append(b["t"])
            lat = {l["lattice_id"]: l for l in res["lattices"]}
            nat = {}
            for m in res["memberships"]:
                nat.setdefault(m["set_id"], []).append(m["native_index"])
            mult = {}
            for g in res["gaps"]:
                mult.setdefault(g["set_id"], []).append(g["multiple"])
            for i, r in enumerate(chunk):
                rid = f"r{i}"
                g_pts, s_pts = pts[f"{rid}.G"], pts[f"{rid}.S"]
                self.assertTrue(all(s["end"] > s["start"] for s in sounds if s["row_id"] == rid))          # V1
                self.assertTrue(set(g_pts) <= set(s_pts))                                                  # V2
                for sid, p in ((f"{rid}.G", g_pts), (f"{rid}.S", s_pts)):
                    w, o = lat[sid]["width"], lat[sid]["offset"]
                    self.assertEqual(w, oracle_width(p))
                    self.assertEqual(nat[sid], [(t - o) / w for t in p])                                  # V3
                    self.assertEqual(__import__("math").gcd(*mult[sid]), 1)                               # V4
                    self.assertTrue(0 <= o < w)                                                            # V6
                ratio = lat[f"{rid}.G"]["width"] / lat[f"{rid}.S"]["width"]
                self.assertEqual(ratio.denominator, 1)                                                     # V5
                spans = sorted((g["span_start"], g["span_end"]) for g in res["groups"] if g["row_id"] == rid)
                self.assertTrue(all(a[1] <= b[0] for a, b in zip(spans, spans[1:])))                      # V7

    def test_v8_skeleton(self):
        for start in range(0, len(self.ROWS), 2):
            chunk = self.ROWS[start:start + 2]
            rows, sounds = request_rows(chunk)
            res = self.result("skeleton", {"type": "SkeletonRequest", "rows": rows, "sounds": sounds},
                              name=f"s{start}")
            for i, r in enumerate(chunk):
                rid = f"r{i}"
                spans = [(min(s.start for s in g), max(s.end for s in g)) for g in r.groups]
                w = oracle_width(sorted({p for sp in spans for p in sp}))
                expected, t = [], spans[0][0]
                for k, (a, b) in enumerate(spans):
                    if a > t:
                        expected.append(("gap", None, (a - t) / w))
                    expected.append(("group", k, (b - a) / w))
                    t = b
                blocks = [b for b in res["blocks"] if b["row_id"] == rid]
                self.assertEqual([(b["kind"], b.get("group_index"), b["length"]) for b in blocks], expected)
                self.assertEqual([b["block_index"] for b in blocks], list(range(len(blocks))))
                chain = next(c for c in res["chains"] if c["chain_id"] == f"{rid}.skeleton")
                self.assertEqual(chain["n"], (spans[-1][1] - spans[0][0]) / w)
                self.assertEqual(sum(b["length"] for b in blocks), chain["n"])
                self.assertEqual(list(itertools.accumulate(b["length"] for b in blocks))[:-1], chain["cuts"])

    def test_negative_coordinates(self):
        res = self.result("fit-rows", {"type": "FitRowsRequest", "rows": [{"type": "Row", "row_id": "n", "phase": "A"}],
                                       "sounds": [X.sound("n", 0, 0, F(-7, 2), -2), X.sound("n", 1, 0, -2, F(-1, 2))],
                                       "modes": ["G"]})
        # -7/2 = -3 * (3/2) + 1, so the canonical offset is 1 (run 12: the expectation first said 1/2)
        self.assertEqual(res["lattices"], [{"type": "Lattice", "lattice_id": "n.G", "width": F(3, 2), "offset": F(1)}])
        self.assertEqual([m["native_index"] for m in res["memberships"]], [-3, -2, -1])


# ---------------------------------------------------------------------------- errors
def problem_rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8"))))


class Errors(Workspace):
    def check(self, code, out, problems, category, kind, location):
        self.assertEqual(code, 2)
        err = decode_document(out, ERROR_REGISTRY, require_canonical=True).payload
        self.assertEqual((err["category"], err["kind"], err["location"]), (category, kind, location))
        rows = problem_rows(problems)
        self.assertEqual(rows[0]["role"], "rejection")

    def test_refusals(self):
        for name, (command, payload, code, category, kind, location, why) in X.REFUSALS.items():
            with self.subTest(name, why=why):
                self.check(*self.run_cli(command, wire(payload), name), category, kind, location)

    def test_raw_refusals(self):
        for name, (text, category, kind, location) in X.RAW_REFUSALS.items():
            command = "fit-set" if b"FitSetRequest" in text else "fit-rows"
            with self.subTest(name):
                self.check(*self.run_cli(command, X.raw(text), name), category, kind, location)

    def test_the_wire_mode_is_never_defaulted(self):
        """A BoundarySet without its mode is refused; the Python fit_set default is never used (P02-R1)."""
        code, out, _ = self.run_cli("fit-set", X.raw(X.RAW_REFUSALS["mode-missing"][0]))
        self.assertEqual(code, 2)
        self.assertIn("mode", decode_document(out, ERROR_REGISTRY).payload["message"])

    def test_c7_an_answer_too_large_to_exchange(self):
        """lcm(10^2100, 3^4410) has 4205 digits: the native index of 1 exceeds C7 -> UnsupportedInput, exit 2."""
        sets = [{"type": "BoundarySet", "set_id": "big", "mode": "given",
                 "points": [0, F(1, 3 ** 4410), F(1, 10 ** 2100), 1]}]
        code, out, problems = self.run_cli("fit-set", wire({"type": "FitSetRequest", "sets": sets}))
        self.check(code, out, problems, "UnsupportedInput", "schema", "$.payload")

    def test_usage_and_missing_file(self):
        for argv in ([], ["fit-set"], ["fit", "--input", "a", "--output", "b"],
                     ["fit-set", "--input", "a", "--input", "b"]):
            with self.subTest(argv=argv), mock.patch("sys.stderr", io.StringIO()):
                self.assertEqual(cli.main(argv), 2)
        out = self.dir / "out.json"
        self.assertEqual(cli.main(["fit-set", "--input", str(self.dir / "none.json"), "--output", str(out)]), 2)

    def test_internal_failures_are_exit_1(self):
        with mock.patch.dict(cli.COMMANDS, {"fit-set": ("FitSetRequest", mock.Mock(side_effect=RuntimeError("boom")))}):
            code, out, problems = self.run_cli("fit-set", wire(X.CASES["X-SET"][1]))
        self.assertEqual((code, problems), (1, None))
        bad = dict(X.CASES["X-SET"][2], fits=X.CASES["X-SET"][2]["fits"] * 2)          # duplicate keys
        with mock.patch.dict(cli.COMMANDS, {"fit-set": ("FitSetRequest", lambda p, at: bad)}):
            code, out, _ = self.run_cli("fit-set", wire(X.CASES["X-SET"][1]), "bad")
        self.assertEqual(code, 1)
        self.assertEqual(decode_document(out, ERROR_REGISTRY).payload["category"], "InternalError")


class AsProcess(Workspace):
    def test_python_m(self):
        for payload, code in ((X.CASES["X-SET"][1], 0), (X.REFUSALS["E2-points-descending"][1], 2)):
            with self.subTest(code=code):
                inp, out = self.dir / f"{code}.json", self.dir / f"{code}.out.json"
                inp.write_bytes(wire(payload))
                proc = subprocess.run([sys.executable, "-B", "-m", "project02_uniform_fitting.cli", "fit-set",
                                       "--input", str(inp), "--output", str(out)], cwd=ROOT, capture_output=True,
                                      timeout=120)
                self.assertEqual(proc.returncode, code, proc.stderr)


if __name__ == "__main__":
    unittest.main()
