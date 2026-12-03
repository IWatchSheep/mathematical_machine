"""PROJECT-05 stage 2: the container and the trajectory, refine and census commands."""

import ast
import hashlib
import pathlib
import tempfile
import unittest
from fractions import Fraction as F

from machine_exchange import ProvenanceError, dumps_canonical, sha256_hex
from machine_sorter import check_rules, read_reference, read_rules

from project05_trajectories import adapter, cli
from project05_trajectories.container import make_container

ROOT = pathlib.Path(__file__).resolve().parents[2]
AP = cli.approved_container()
SCHEMA = AP.schemas[cli.RULESET]
HEAD = (b'{"type":"Document","format":"machine-exchange","format_version":"1.0.0","schema":"project05.io",'
        b'"schema_version":"0.2.0","payload":')


def wire(payload):
    return HEAD + dumps_canonical(SCHEMA.registry.to_wire(payload, set(SCHEMA.bundles))) + b"}"


def curve(curve_id, n1, parts):
    return {"type": "Curve", "curve_id": curve_id, "n1": n1, "composition": list(parts)}


def trajectory(*curves):
    return {"type": "TrajectoryRequest", "curves": list(curves)}


def refine(curve_id, n1, parts, factor):
    return {"type": "RefineRequest", "curve": [curve(curve_id, n1, parts)], "factor": factor}


def census(n):
    return {"type": "CensusRequest", "n": n}


def _part(column, value, kind="text"):
    return {"type": "KeyPart", "column": column, kind: value}


def _source(ref_id, curve_id, role="terminal_span", source_id="span", origin="upstream", source_run="cd" * 16):
    ref = {
        "type": "SourceRef",
        "ref_id": ref_id,
        "derived_table": "Curve",
        "derived_key": [_part("curve_id", curve_id)],
        "role": role,
        "origin": origin,
        "source_document_sha256": "ab" * 32,
        "source_table": "TerminalSpan",
        "source_key": [_part("terminal_id", source_id)],
    }
    if origin == "upstream":
        ref["source_run"] = source_run
    return ref


def _heights(rows, curve_id, representation):
    return [row["height"] for row in rows
            if row["curve_id"] == curve_id and row["representation"] == representation]


def _class(rows, curve_id, representation):
    return next(row["class"] for row in rows
                if row["curve_id"] == curve_id and row["representation"] == representation)


class Workspace(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="p05cli-")
        self.dir = pathlib.Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def run_cli(self, command, payload, name="case"):
        inp, out = self.dir / f"{name}.in.json", self.dir / f"{name}.out.json"
        inp.write_bytes(wire(payload))
        code = cli.main([command, "--input", str(inp), "--output", str(out)])
        return code, (out.read_bytes() if out.exists() else None)

    def result(self, command, payload, name="case"):
        code, out = self.run_cli(command, payload, name)
        self.assertEqual(code, 0, out)
        return SCHEMA.decode(out, require_canonical=True).payload

    def refused(self, command, payload, name="case"):
        code, out = self.run_cli(command, payload, name)
        self.assertEqual(code, 2, out)
        self.assertNotIn(b"InternalError", out)
        report = (self.dir / f"{name}.out.json.problems.csv").read_text(encoding="utf-8")
        self.assertIn("rejection", report)
        return out, report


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
        tree = ast.parse((ROOT / "project05_trajectories/container/reference_source.py").read_text(encoding="utf-8"))
        imported = {a.name for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
        imported |= {n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        self.assertFalse(any("rules" in name for name in imported), imported)

    def test_the_accepted_core_file_is_unchanged(self):
        data = (ROOT / "project05_trajectories/core.py").read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), cli.CORE_SHA256)
        self.assertEqual(cli.CORE_SHA256, "e3b1006e9f8a1a6666992b64d1d59a605af4beffdf634f0e5e5ec451454bb2d7")
        self.assertEqual(len(data), 9086)
        self.assertNotIn(b"\r", data)


class Trajectory(Workspace):
    def test_master_two_two_two(self):
        result = self.result("trajectory", trajectory(curve("M", 6, (2, 2, 2))), "master")
        self.assertEqual(_heights(result["samples"], "M", "polygon"),
                         [0, F(1, 6), F(1, 3), F(1, 2), F(2, 3), F(5, 6), 1])
        self.assertEqual(_heights(result["samples"], "M", "staircase"),
                         [0, 0, F(1, 3), F(1, 3), F(2, 3), F(2, 3), 1])
        self.assertEqual(_class(result["shapes"], "M", "polygon"), "affine")
        self.assertEqual(_class(result["shapes"], "M", "staircase"), "mixed")
        knots = [row for row in result["knots"] if row["curve_id"] == "M"]
        self.assertEqual([(row["j"], row["column"], row["height"]) for row in knots],
                         [(0, 0, 0), (1, 2, F(1, 3)), (2, 4, F(2, 3)), (3, 6, 1)])
        polygon = [row["value"] for row in result["second_differences"]
                   if row["curve_id"] == "M" and row["representation"] == "polygon"]
        self.assertEqual(polygon, [0, 0, 0, 0, 0])

    def test_the_named_examples_keep_their_classes(self):
        payload = trajectory(
            curve("ones", 6, (1, 1, 1, 1, 1, 1)),
            curve("down", 6, (3, 2, 1)),
            curve("up", 6, (1, 2, 3)),
            curve("mixed", 6, (2, 1, 3)),
            curve("only", 4, (1, 2, 1)),
        )
        result = self.result("trajectory", payload, "examples")
        expect = {
            "ones": ("affine", "affine"),
            "down": ("convex", "mixed"),
            "up": ("concave", "mixed"),
            "mixed": ("mixed", "mixed"),
            "only": ("mixed", "mixed"),
        }
        for curve_id, (polygon, staircase) in expect.items():
            self.assertEqual((_class(result["shapes"], curve_id, "polygon"),
                              _class(result["shapes"], curve_id, "staircase")), (polygon, staircase), curve_id)
        self.assertEqual(_heights(result["samples"], "ones", "polygon"),
                         [0, F(1, 6), F(1, 3), F(1, 2), F(2, 3), F(5, 6), 1])

    def test_one_column_has_no_second_difference_and_is_affine(self):
        result = self.result("trajectory", trajectory(curve("one", 1, (1,))), "one")
        self.assertEqual(result["second_differences"], [])
        self.assertEqual(_class(result["shapes"], "one", "polygon"), "affine")
        self.assertEqual(_class(result["shapes"], "one", "staircase"), "affine")
        self.assertEqual(_heights(result["samples"], "one", "polygon"), [0, 1])

    def test_a_sum_that_is_not_n1_is_an_input_error(self):
        out, report = self.refused("trajectory", trajectory(curve("M", 5, (2, 2))), "sum")
        self.assertIn(b"P05.E1", out)
        self.assertIn("P05.E1", report)
        self.assertNotIn(b"POS needs an integer", out)

    def test_an_empty_composition_and_a_nonpositive_part_name_p05_e1(self):
        out, report = self.refused("trajectory", trajectory(curve("M", 1, ())), "empty")
        self.assertIn(b"S.C.nonempty-list: the list must not be empty", out)
        self.assertIn(b"P05.E1", out)
        self.assertIn("S.C.nonempty-list: the list must not be empty", report)
        self.assertIn("P05.E1", report)
        for name, parts in (("zero", (0,)), ("negative", (-2,))):
            out, report = self.refused("trajectory", trajectory(curve("M", 1, parts)), name)
            self.assertIn(b"wrong-type: POS needs an integer >= 1", out)
            self.assertIn(b"P05.E1", out)
            self.assertIn("wrong-type: POS needs an integer >= 1", report)
            self.assertIn("P05.E1", report)

    def test_a_nonpositive_column_count_is_not_labeled_p05_e1(self):
        for name, n1 in (("zero-n1", 0), ("negative-n1", -1)):
            out, report = self.refused("trajectory", trajectory(curve("M", n1, (1,))), name)
            self.assertIn(b"wrong-type: POS needs an integer >= 1", out)
            self.assertNotIn(b"P05.E1", out)
            self.assertNotIn("P05.E1", report)

    def test_a_bool_and_a_float_are_input_errors_with_a_problems_csv(self):
        raw = wire(trajectory(curve("M", 6, (2, 2, 2))))
        for name, bad in (("bool", raw.replace(b"[2,2,2]", b"[2,true,2]", 1)),
                          ("float", raw.replace(b"[2,2,2]", b"[2,2.5,2]", 1))):
            inp, out = self.dir / f"{name}.in.json", self.dir / f"{name}.out.json"
            inp.write_bytes(bad)
            code = cli.main(["trajectory", "--input", str(inp), "--output", str(out)])
            self.assertEqual(code, 2, out.read_bytes() if out.exists() else None)
            document = out.read_bytes()
            self.assertNotIn(b"InternalError", document)
            self.assertNotIn(b"P05.E1", document)
            report = (self.dir / f"{name}.out.json.problems.csv").read_text(encoding="utf-8")
            self.assertIn("rejection", report)
            self.assertNotIn("P05.E1", report)

    def test_a_repeated_curve_id_is_refused(self):
        out, report = self.refused("trajectory", trajectory(curve("M", 2, (1, 1)), curve("M", 2, (1, 1))), "dup")
        self.assertIn(b"duplicate", out)
        self.assertIn("duplicate", report)
        self.assertNotIn(b"P05.E1", out)
        self.assertNotIn("P05.E1", report)
        out, report = self.refused("trajectory", trajectory(curve("M", 2, (1, 1)), curve("M", 2, (2,))), "clash")
        self.assertIn(b"conflict", out)
        self.assertIn(b"nothing is overwritten", out)
        self.assertIn("conflict", report)
        self.assertNotIn(b"P05.E1", out)
        self.assertNotIn("P05.E1", report)

    def test_terminal_span_is_copied_and_not_rewritten(self):
        payload = trajectory(curve("M", 6, (2, 2, 2)))
        payload["sources"] = [_source("term", "M")]
        result = self.result("trajectory", payload, "span")
        request_sha = hashlib.sha256((self.dir / "span.in.json").read_bytes()).hexdigest()
        refs = result["sources"]
        covered = len(result["curves"]) + len(result["knots"]) + len(result["samples"])
        covered += len(result["second_differences"]) + len(result["shapes"])
        self.assertEqual(len(refs), covered)
        self.assertTrue(all(ref["role"] == "terminal_span" for ref in refs))
        self.assertTrue(all(ref["source_document_sha256"] == "ab" * 32 for ref in refs))
        self.assertTrue(all(ref["source_document_sha256"] != request_sha for ref in refs))
        self.assertTrue(all(ref["origin"] == "upstream" and ref["source_run"] == "cd" * 16 for ref in refs))
        self.assertTrue(all(ref["source_table"] == "TerminalSpan" for ref in refs))
        tables = {ref["derived_table"] for ref in refs}
        self.assertEqual(tables, {"Curve", "Knot", "Sample", "SecondDifference", "Shape"})

    def test_a_repeated_source_link_is_refused_and_two_roles_are_kept(self):
        payload = trajectory(curve("M", 2, (1, 1)))
        payload["sources"] = [_source("a", "M"), _source("b", "M")]
        out, report = self.refused("trajectory", payload, "twice")
        self.assertIn(b"same source link", out)
        self.assertIn("duplicate", report)
        payload["sources"] = [_source("a", "M", role="terminal_span"), _source("b", "M", role="reading")]
        result = self.result("trajectory", payload, "roles")
        roles = {ref["role"] for ref in result["sources"]}
        self.assertEqual(roles, {"terminal_span", "reading"})

    def test_conflicting_forwarded_metadata_is_a_provenance_error(self):
        payload = {"sources": [_source("a", "M"), _source("b", "M", source_run="ef" * 16)]}
        source = ("Curve", cli._key_identity([{"type": "KeyPart", "column": "curve_id", "text": "M"}]))
        bindings = [(*source, "Curve", [{"type": "KeyPart", "column": "curve_id", "text": "M"}])]
        with self.assertRaises(ProvenanceError) as caught:
            cli._carry(payload, {"curves": [curve("M", 2, (1, 1))]}, bindings)
        self.assertIn("source_run", str(caught.exception))
        payload["sources"][1] = _source("b", "M", origin="fixture")
        with self.assertRaises(ProvenanceError) as caught:
            cli._carry(payload, {"curves": [curve("M", 2, (1, 1))]}, bindings)
        self.assertIn("origin", str(caught.exception))

    def test_a_source_for_a_missing_curve_is_refused(self):
        payload = trajectory(curve("M", 2, (1, 1)))
        payload["sources"] = [_source("term", "other")]
        out, report = self.refused("trajectory", payload, "missing")
        self.assertIn(b"source", out.lower() + report.encode())


class Refine(Workspace):
    def test_one_one_by_two_changes_the_staircase_class(self):
        result = self.result("refine", refine("M", 2, (1, 1), 2), "split")
        refined = result["refined"][0]
        self.assertEqual(refined["refined_curve_id"], "M.f2")
        self.assertTrue(refined["polygon_class_same"])
        self.assertFalse(refined["staircase_class_same"])
        self.assertEqual(_class(result["shapes"], "M", "staircase"), "affine")
        self.assertEqual(_class(result["shapes"], "M.f2", "staircase"), "mixed")
        ids = {row["curve_id"]: row["composition"] for row in result["curves"]}
        self.assertEqual(ids, {"M": [1, 1], "M.f2": [2, 2]})
        self.assertEqual(result["curves"][1]["n1"], 4)

    def test_two_two_two_by_two_keeps_the_polygon_class_and_the_sample(self):
        result = self.result("refine", refine("M", 6, (2, 2, 2), 2), "double")
        refined = result["refined"][0]
        self.assertTrue(refined["polygon_class_same"])
        self.assertEqual(next(row["composition"] for row in result["curves"] if row["curve_id"] == "M.f2"),
                         [4, 4, 4])
        original = _heights(result["samples"], "M", "polygon")
        scaled = _heights(result["samples"], "M.f2", "polygon")
        self.assertEqual(scaled[2], original[1])
        self.assertNotIn("second_differences", result)

    def test_terminal_span_is_carried_onto_both_curves(self):
        payload = refine("M", 2, (1, 1), 2)
        payload["sources"] = [_source("term", "M")]
        result = self.result("refine", payload, "both")
        refs = result["sources"]
        request_sha = hashlib.sha256((self.dir / "both.in.json").read_bytes()).hexdigest()
        self.assertTrue(all(ref["source_document_sha256"] == "ab" * 32 for ref in refs))
        self.assertTrue(all(ref["source_document_sha256"] != request_sha for ref in refs))
        curves = {tuple(part.get("text") for part in ref["derived_key"])
                  for ref in refs if ref["derived_table"] == "Curve"}
        self.assertEqual(curves, {("M",), ("M.f2",)})
        refined = [ref for ref in refs if ref["derived_table"] == "Refined"]
        self.assertEqual(len(refined), 1)
        self.assertEqual(refined[0]["role"], "terminal_span")
        self.assertEqual(refined[0]["source_run"], "cd" * 16)

    def test_a_nonpositive_factor_names_p05_e1(self):
        for name, factor in (("zero-factor", 0), ("negative-factor", -3)):
            out, report = self.refused("refine", refine("M", 2, (1, 1), factor), name)
            self.assertIn(b"wrong-type: POS needs an integer >= 1", out)
            self.assertIn(b"P05.E1", out)
            self.assertIn("wrong-type: POS needs an integer >= 1", report)
            self.assertIn("P05.E1", report)

    def test_a_generated_id_longer_than_64_characters_is_an_input_error(self):
        curve_id = "C" + "a" * 61
        self.assertEqual(len(curve_id), 62)
        out, report = self.refused("refine", refine(curve_id, 2, (1, 1), 2), "long")
        self.assertIn(b"P05.E1", out)
        self.assertIn("P05.E1", report)
        self.assertNotIn(b"InternalError", out)


class Census(Workspace):
    def test_six_is_four_seven_seven_fourteen(self):
        rows = self.result("census", census(6), "six")["census"]
        self.assertEqual([(row["class"], row["count"]) for row in rows],
                         [("affine", 4), ("concave", 7), ("convex", 7), ("mixed", 14)])
        self.assertTrue(all(row["n"] == 6 for row in rows))

    def test_one_and_four_include_the_zero_counts(self):
        one = self.result("census", census(1), "one")["census"]
        self.assertEqual([(row["class"], row["count"]) for row in one],
                         [("affine", 1), ("concave", 0), ("convex", 0), ("mixed", 0)])
        four = {row["class"]: row["count"] for row in self.result("census", census(4), "four")["census"]}
        self.assertEqual(four, {"affine": 3, "convex": 2, "concave": 2, "mixed": 1})

    def test_above_the_size_limit_is_unsupported(self):
        out, report = self.refused("census", census(21), "large")
        self.assertIn(b"supported size", out)
        self.assertIn("rejection", report)
        self.assertNotIn(b"InternalError", out)

    def test_a_nonpositive_census_n_is_not_labeled_p05_e1(self):
        for name, n in (("zero", 0), ("negative", -4)):
            out, report = self.refused("census", census(n), name)
            self.assertIn(b"wrong-type: POS needs an integer >= 1", out)
            self.assertNotIn(b"P05.E1", out)
            self.assertNotIn("P05.E1", report)


class Adapter(unittest.TestCase):
    def test_only_the_three_sorter_cases_are_named(self):
        empty = adapter.annotate("constraint", "Curve", "composition",
                                 "S.C.nonempty-list: the list must not be empty")
        part = adapter.annotate("wrong-type", "Curve", "composition", "POS needs an integer >= 1")
        factor = adapter.annotate("wrong-type", "", "factor", "POS needs an integer >= 1")
        self.assertEqual(empty, "constraint: S.C.nonempty-list: the list must not be empty (P05.E1)")
        self.assertEqual(part, "wrong-type: POS needs an integer >= 1 (P05.E1)")
        self.assertEqual(factor, "wrong-type: POS needs an integer >= 1 (P05.E1)")
        for args in (
            ("wrong-type", "Curve", "n1", "POS needs an integer >= 1"),
            ("wrong-type", "", "n", "POS needs an integer >= 1"),
            ("wrong-type", "Curve", "composition", "POS needs an integer"),
            ("duplicate", "Curve", "curve_id", "the row is already declared"),
            ("constraint", "Curve", "composition", "S.C.unique-elements: items must not repeat"),
        ):
            text = adapter.annotate(*args)
            self.assertNotIn("P05.E1", text)
            self.assertTrue(text.startswith(args[0] + ": "))
        located = adapter.annotate_schema(
            "constraint: S.C.nonempty-list: the list must not be empty", "$.payload.curves[0].composition")
        self.assertIn("(P05.E1)", located)
        self.assertIn("S.C.nonempty-list", located)
        self.assertIn("(P05.E1)", adapter.annotate_schema(
            "wrong-type: POS needs an integer >= 1", "$.payload.factor"))
        for location in ("$.payload.curves[0].n1", "$.payload.n", "$.payload.curves[0].curve_id"):
            self.assertNotIn("P05.E1", adapter.annotate_schema(
                "wrong-type: POS needs an integer >= 1", location))


class Usage(unittest.TestCase):
    def test_an_unknown_command_is_refused_before_any_file(self):
        self.assertEqual(cli.main(["row1", "--input", "a", "--output", "b"]), 2)


if __name__ == "__main__":
    unittest.main()
