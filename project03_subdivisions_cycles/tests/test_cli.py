"""PROJECT-03 stage 2: the container, the fitted-result adapter, and the merge command."""

import ast
import hashlib
import pathlib
import tempfile
import unittest
from fractions import Fraction as F

from machine_exchange import dumps_canonical, sha256_hex
from machine_sorter import check_rules, read_reference, read_rules
from project02_uniform_fitting import FitMode, Fitted, Lattice, Unconstrained

from project03_subdivisions_cycles import cli
from project03_subdivisions_cycles.adapter import lattices_from_fitted
from project03_subdivisions_cycles.container import make_container

ROOT = pathlib.Path(__file__).resolve().parents[2]
AP = cli.approved_container()
SCHEMA = AP.schemas[cli.RULESET]
HEAD = (b'{"type":"Document","format":"machine-exchange","format_version":"1.0.0","schema":"project03.io",'
        b'"schema_version":"0.2.0","payload":')


def wire(payload):
    return HEAD + dumps_canonical(SCHEMA.registry.to_wire(payload, set(SCHEMA.bundles))) + b"}"


def _source(ref_id, lattice_id, role, source_id, origin="upstream"):
    ref = {
        "type": "SourceRef",
        "ref_id": ref_id,
        "derived_table": "Lattice",
        "derived_key": [{"type": "KeyPart", "column": "lattice_id", "text": lattice_id}],
        "role": role,
        "origin": origin,
        "source_document_sha256": "ab" * 32,
        "source_table": "Lattice",
        "source_key": [{"type": "KeyPart", "column": "lattice_id", "text": source_id}],
    }
    if origin == "upstream":
        ref["source_run"] = "cd" * 16
    return ref


def request(width_a, offset_a, width_b, offset_b, start=None, name_a="a", name_b="b"):
    payload = {
        "type": "MergeRequest",
        "lattices": [
            {"type": "Lattice", "lattice_id": name_a, "width": width_a, "offset": offset_a},
            {"type": "Lattice", "lattice_id": name_b, "width": width_b, "offset": offset_b},
        ],
        "lattice_a": name_a,
        "lattice_b": name_b,
    }
    if start is not None:
        payload["cycle_start"] = start
    return payload


class Workspace(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="p03cli-")
        self.dir = pathlib.Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def run_cli(self, payload, name="case"):
        inp, out = self.dir / f"{name}.in.json", self.dir / f"{name}.out.json"
        inp.write_bytes(wire(payload))
        code = cli.main(["merge", "--input", str(inp), "--output", str(out)])
        return code, (out.read_bytes() if out.exists() else None)

    def result(self, payload, name="case"):
        code, out = self.run_cli(payload, name)
        self.assertEqual(code, 0, out)
        return SCHEMA.decode(out, require_canonical=True).payload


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
        tree = ast.parse((ROOT / "project03_subdivisions_cycles/container/reference_source.py").read_text(encoding="utf-8"))
        imported = {a.name for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
        imported |= {n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        self.assertFalse(any("rules" in name for name in imported), imported)

    def test_the_accepted_core_file_is_unchanged(self):
        data = (ROOT / "project03_subdivisions_cycles/core.py").read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), cli.CORE_SHA256)


class Adapter(unittest.TestCase):
    def test_two_fits_of_one_mode_yield_their_lattices(self):
        left = Fitted("row2.G", FitMode.G, Lattice(0, 2), "row2")
        right = Fitted("row3.G", FitMode.G, Lattice(1, F(3, 2)), "row3")
        self.assertEqual(lattices_from_fitted(left, right), (left.lattice, right.lattice))

    def test_mixed_modes_are_refused(self):
        left = Fitted("row2.G", FitMode.G, Lattice(0, 2), "row2")
        right = Fitted("row3.S", FitMode.S, Lattice(0, F(1, 2)), "row3")
        with self.assertRaises(ValueError):
            lattices_from_fitted(left, right)

    def test_an_unconstrained_fit_has_no_lattice(self):
        other = Fitted("row3.G", FitMode.G, Lattice(1, F(3, 2)), "row3")
        with self.assertRaises(ValueError):
            lattices_from_fitted(Unconstrained("row2.G", FitMode.G), other)


class Command(Workspace):
    def test_master_example(self):
        result = self.result(request(2, 0, F(3, 2), 1))
        self.assertEqual(result["m1"], [{"type": "M1", "lattice_id": "m1", "width": F(1, 2), "offset": 0}])
        self.assertEqual(result["period"][0]["lcm"], 6)
        self.assertEqual(result["m2"][0]["status"], "exists")
        self.assertEqual(result["m2"][0]["base"], 4)
        self.assertEqual(result["m2"][0]["cycle_units"], 12)
        self.assertEqual(result["chains"][0]["cuts"], [3, 4, 6, 8, 9])
        self.assertFalse(result["union"][0]["uniform"])
        self.assertNotIn("cycle_check", result)

    def test_common_origin_and_the_uniform_case(self):
        origin = self.result(request(4, 0, 3, 0), "m0")
        self.assertEqual(origin["chains"][0]["cuts"], [3, 4, 6, 8, 9])
        uniform = self.result(request(F(1, 2), 0, F(3, 2), 0), "n12")
        self.assertEqual(uniform["row_units"], [
            {"type": "RowUnits", "lattice": "a", "units": 1},
            {"type": "RowUnits", "lattice": "b", "units": 3},
        ])
        self.assertTrue(uniform["union"][0]["uniform"])
        self.assertEqual(uniform["chains"][0]["cuts"], [1, 2])

    def test_no_common_cycle_omits_the_union(self):
        result = self.result(request(2, 0, F(3, 2), F(5, 4)))
        self.assertEqual(result["m2"][0]["status"], "no-common-cycle")
        self.assertNotIn("union", result)
        self.assertNotIn("chains", result)
        found = {row["identity"]: row for row in result["identities"]}
        self.assertTrue(found["width-product"]["holds"])
        self.assertNotIn("holds", found["m1-product"])
        self.assertFalse(found["m1-product"]["applicable"])

    def test_a_start_that_is_not_shared_keeps_the_cycle(self):
        result = self.result(request(2, 0, F(3, 2), 1, start=0))
        self.assertEqual(result["m2"][0]["status"], "exists")
        self.assertEqual(result["cycle_check"][0]["status"], "not-shared")
        self.assertNotIn("union", result)

    def test_a_shared_start_is_the_union_origin(self):
        result = self.result(request(2, 0, F(3, 2), F(1, 2), start=8))
        self.assertEqual(result["m2"][0]["base"], 2)
        self.assertEqual(result["union"][0]["start"], 8)
        self.assertEqual(result["cycle_check"][0]["status"], "shared")

    def test_the_adapter_feeds_the_command(self):
        left, right = lattices_from_fitted(
            Fitted("row2.G", FitMode.G, Lattice(0, 2), "row2"),
            Fitted("row3.G", FitMode.G, Lattice(1, F(3, 2)), "row3"))
        result = self.result(request(left.width, left.offset, right.width, right.offset), "adapted")
        self.assertEqual(result["m1"][0]["width"], F(1, 2))

    def test_equal_names_are_a_schema_error(self):
        payload = request(2, 0, 3, 0)
        payload["lattice_b"] = "a"
        code, out = self.run_cli(payload, "same")
        self.assertEqual(code, 2, out)
        self.assertIn(b"P03.E1", out)
        report = (self.dir / "same.out.json.problems.csv").read_text(encoding="utf-8")
        self.assertIn("rejection", report)
        self.assertIn("P03.E1", report)
        self.assertIn("$.payload.lattice_a", report)

    def test_upstream_sources_are_carried_to_the_derived_rows(self):
        payload = request(2, 0, F(3, 2), 1, name_a="g2", name_b="g3")
        payload["sources"] = [
            _source("src-a", "g2", "lattice_a", "row2.G"),
            _source("src-b", "g3", "lattice_b", "row3.G"),
        ]
        result = self.result(payload, "sourced")
        refs = result["sources"]
        self.assertTrue(refs)
        request_sha = hashlib.sha256((self.dir / "sourced.in.json").read_bytes()).hexdigest()
        for ref in refs:
            self.assertEqual(ref["origin"], "upstream")
            self.assertEqual(ref["source_document_sha256"], "ab" * 32)
            self.assertNotEqual(ref["source_document_sha256"], request_sha)
            self.assertEqual(ref["source_run"], "cd" * 16)
            self.assertEqual(ref["source_table"], "Lattice")
            self.assertIn(ref["derived_table"], {"M1", "Period", "M2", "RowUnits", "Identity", "Union", "Chain"})
        by_role = {}
        for ref in refs:
            if ref["derived_table"] == "M1":
                by_role.setdefault(ref["role"], []).append(ref["source_key"][0]["text"])
        self.assertEqual(by_role, {"lattice_a": ["row2.G"], "lattice_b": ["row3.G"]})
        units = [ref for ref in refs if ref["derived_table"] == "RowUnits" and ref["derived_key"][0]["text"] == "a"]
        self.assertEqual([ref["role"] for ref in units], ["lattice_a"])
        self.assertNotIn("sources", self.result(request(4, 0, 3, 0), "plain"))

    def test_a_fixture_source_keeps_its_origin(self):
        payload = request(4, 0, 3, 0)
        payload["sources"] = [_source("fix-a", "a", "lattice_a", "given-a", origin="fixture"),
                              _source("fix-b", "b", "lattice_b", "given-b", origin="fixture")]
        refs = self.result(payload, "fixture")["sources"]
        self.assertTrue(all(ref["origin"] == "fixture" and "source_run" not in ref for ref in refs))
        self.assertEqual({ref["source_key"][0]["text"] for ref in refs}, {"given-a", "given-b"})

    def test_a_shared_original_source_is_one_relationship(self):
        payload = request(2, 0, 3, 0)
        payload["sources"] = [_source("x", "a", "same", "same"), _source("y", "b", "same", "same")]
        refs = self.result(payload, "shared-source")["sources"]
        tuples = [(ref["derived_table"], tuple(part["text"] for part in ref["derived_key"]), ref["role"],
                   ref["source_document_sha256"], ref["source_table"],
                   tuple(part["text"] for part in ref["source_key"])) for ref in refs]
        self.assertEqual(len(tuples), len(set(tuples)))
        self.assertEqual(len(refs), 11)
        shared = [ref for ref in refs if ref["derived_table"] == "M1"]
        self.assertEqual(len(shared), 1)
        self.assertEqual(shared[0]["role"], "same")
        self.assertEqual(shared[0]["source_key"][0]["text"], "same")
        self.assertEqual(shared[0]["origin"], "upstream")
        self.assertEqual(shared[0]["source_run"], "cd" * 16)
        units = {ref["derived_key"][0]["text"] for ref in refs if ref["derived_table"] == "RowUnits"}
        self.assertEqual(units, {"a", "b"})

    def test_conflicting_source_metadata_is_reported(self):
        payload = request(2, 0, 3, 0)
        other = _source("y", "b", "same", "same")
        other["source_run"] = "ef" * 16
        payload["sources"] = [_source("x", "a", "same", "same"), other]
        code, out = self.run_cli(payload, "conflict")
        self.assertEqual(code, 2, out)
        self.assertIn(b"source_run", out)
        self.assertNotIn(b"InternalError", out)
        report = (self.dir / "conflict.out.json.problems.csv").read_text(encoding="utf-8")
        self.assertIn("provenance", report)
        self.assertIn("source_run", report)
        other_origin = _source("y", "b", "same", "same", origin="fixture")
        payload["sources"] = [_source("x", "a", "same", "same"), other_origin]
        code, out = self.run_cli(payload, "origin")
        self.assertEqual(code, 2, out)
        self.assertIn(b"origin", out)
        distinct = request(2, 0, 3, 0)
        distinct["sources"] = [_source("x", "a", "same", "left"), _source("y", "b", "same", "right")]
        m1 = [ref for ref in self.result(distinct, "distinct")["sources"] if ref["derived_table"] == "M1"]
        self.assertEqual({ref["source_key"][0]["text"] for ref in m1}, {"left", "right"})

    def test_three_lattices_are_refused(self):
        payload = request(2, 0, 3, 0)
        payload["lattices"].append({"type": "Lattice", "lattice_id": "c", "width": 5, "offset": 0})
        code, out = self.run_cli(payload, "three")
        self.assertEqual(code, 2, out)


if __name__ == "__main__":
    unittest.main()
