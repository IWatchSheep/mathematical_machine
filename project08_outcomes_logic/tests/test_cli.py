"""PROJECT-08 stage 2: the container and the outcome and catalogue commands."""

import ast
import hashlib
import pathlib
import tempfile
import unittest

from machine_exchange import dumps_canonical, sha256_hex
from machine_sorter import check_rules, read_reference, read_rules
from project05_trajectories import Representation, trajectory

from project08_outcomes_logic import adapter, cli
from project08_outcomes_logic.container import make_container

ROOT = pathlib.Path(__file__).resolve().parents[2]
AP = cli.approved_container()
SCHEMA = AP.schemas[cli.RULESET]
HEAD = (b'{"type":"Document","format":"machine-exchange","format_version":"1.0.0","schema":"project08.io",'
        b'"schema_version":"0.2.0","payload":')
UPSTREAM = "ab" * 32
RUN = "cd" * 16


def wire(payload):
    return HEAD + dumps_canonical(SCHEMA.registry.to_wire(payload, set(SCHEMA.bundles))) + b"}"


def _part(column, value, kind="text"):
    return {"type": "KeyPart", "column": column, kind: value}


def _source(ref_id, table, key, role, source_table, source_key, origin="upstream", source_run=RUN,
            document=UPSTREAM):
    ref = {
        "type": "SourceRef", "ref_id": ref_id, "derived_table": table, "derived_key": key, "role": role,
        "origin": origin, "source_document_sha256": document, "source_table": source_table,
        "source_key": source_key,
    }
    if origin == "upstream":
        ref["source_run"] = source_run
    return ref


def _polygon(composition, n1):
    return trajectory(list(composition), n1=n1).shape(Representation.POLYGON).classification.value


def _curve_key(curve_id="upstream-curve"):
    return [_part("curve_id", curve_id)]


def _shape_key(curve_id="upstream-curve"):
    return [_part("curve_id", curve_id), _part("representation", "polygon")]


def produced(composition=(2, 2, 2), n1=None, valence="success", reference_c=2, journey_id="M",
             episode_id="episode", curve_id="terminal", shape_class=None, upstream="upstream-curve",
             episode_upstream=None, shape_upstream=None):
    """One produced journey whose curve, shape and episode name the same upstream curve."""

    count = sum(composition) if n1 is None else n1
    polygon = _polygon(composition, count)
    episode_name = upstream if episode_upstream is None else episode_upstream
    shape_name = upstream if shape_upstream is None else shape_upstream
    curve_local = [_part("curve_id", curve_id)]
    shape_local = [_part("curve_id", curve_id), _part("representation", "polygon")]
    episode_local = [_part("episode_id", episode_id)]
    journey_local = [_part("journey_id", journey_id)]
    valuation = {"type": "Valuation", "episode_ref": episode_id}
    if valence is not None:
        valuation["valence"] = valence
    if reference_c is not None:
        valuation["reference_c"] = reference_c
    return {
        "type": "OutcomeRequest",
        "journey": [{
            "type": "Journey", "journey_id": journey_id, "status": "main-journey",
            "first_arrival_index": 6, "last_index": 6, "episode_status": "produced",
        }],
        "episode": [{
            "type": "Episode", "episode_id": episode_id, "journey_id": journey_id,
            "n2": 8, "n3": 12, "n1": count, "skeleton_chain_id": "skeleton",
        }],
        "curve": [{"type": "Curve", "curve_id": curve_id, "n1": count, "composition": list(composition)}],
        "shape": [{
            "type": "Shape", "curve_id": curve_id, "representation": "polygon",
            "class": polygon if shape_class is None else shape_class,
        }],
        "valuation": [valuation],
        "sources": [
            _source("j", "Journey", journey_local, "journey", "Journey", journey_local),
            _source("e", "Episode", episode_local, "episode", "Episode", episode_local),
            _source("c", "Curve", curve_local, "terminal_curve", "Curve", _curve_key(upstream)),
            _source("et", "Episode", episode_local, "terminal_curve", "Curve", _curve_key(episode_name)),
            _source("s", "Shape", shape_local, "terminal_shape", "Shape", _shape_key(shape_name)),
        ],
    }


def bare(status, episode_status, episode_ref="episode", valence=None, reference_c=None, last_index=6,
         first=None):
    valuation = {"type": "Valuation", "episode_ref": episode_ref}
    if valence is not None:
        valuation["valence"] = valence
    if reference_c is not None:
        valuation["reference_c"] = reference_c
    journey = {
        "type": "Journey", "journey_id": "M", "status": status, "last_index": last_index,
        "episode_status": episode_status,
    }
    if first is not None:
        journey["first_arrival_index"] = first
    return {"type": "OutcomeRequest", "journey": [journey], "valuation": [valuation]}


def catalogue():
    rows = []
    for item_id, valence, shape in (
        ("E1", "success", "affine"),
        ("E2", "success", "non-affine"),
        ("E3", "disappointment", "affine"),
        ("E4", "disappointment", "non-affine"),
    ):
        rows.extend((
            {"type": "CatalogueItem", "item_id": item_id, "attribute": "completed"},
            {"type": "CatalogueItem", "item_id": item_id, "attribute": valence},
            {"type": "CatalogueItem", "item_id": item_id, "attribute": shape},
        ))
    return {
        "type": "CatalogueRequest",
        "items": rows,
        "complements": [
            {"type": "Complement", "attribute": "completed", "complement": "incomplete"},
            {"type": "Complement", "attribute": "success", "complement": "disappointment"},
            {"type": "Complement", "attribute": "affine", "complement": "non-affine"},
        ],
        "implications": [
            {"type": "ImplicationRequest", "implication_id": "success-implies-affine",
             "premise": ["success"], "conclusion": ["affine"]},
            {"type": "ImplicationRequest", "implication_id": "affine-implies-success",
             "premise": ["affine"], "conclusion": ["success"]},
            {"type": "ImplicationRequest", "implication_id": "incomplete-implies-success",
             "premise": ["incomplete"], "conclusion": ["success"]},
            {"type": "ImplicationRequest", "implication_id": "success-implies-completed",
             "premise": ["success"], "conclusion": ["completed"]},
        ],
    }


class Workspace(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="p08cli-")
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
        tree = ast.parse((ROOT / "project08_outcomes_logic/container/reference_source.py").read_text(encoding="utf-8"))
        imported = {a.name for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
        imported |= {n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        self.assertFalse(any("rules" in name for name in imported), imported)

    def test_the_accepted_core_file_is_unchanged(self):
        data = (ROOT / "project08_outcomes_logic/core.py").read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), cli.CORE_SHA256)
        self.assertEqual(len(data), 10814)
        self.assertNotIn(b"\r", data)


class OutcomeCommand(Workspace):
    def test_m_g1_reports_the_supplied_success_and_keeps_the_curve_source(self):
        found = self.result("outcome", produced(), "m-g1")
        row = found["outcome"][0]
        self.assertEqual(row["evaluation"], "evaluated")
        self.assertEqual(row["outcome"], "success")
        self.assertEqual(row["shape"], "affine")
        self.assertIs(row["training_match"], True)
        self.assertNotIn("reason", row)
        roles = {ref["role"] for ref in found["sources"]}
        self.assertEqual(roles, {"journey", "episode", "terminal_curve", "terminal_shape"})
        curve = next(ref for ref in found["sources"] if ref["role"] == "terminal_curve")
        self.assertEqual(curve["source_table"], "Curve")
        self.assertEqual(curve["source_document_sha256"], UPSTREAM)
        self.assertEqual(curve["derived_table"], "Outcome")
        self.assertEqual(curve["source_key"][0]["text"], "upstream-curve")

    def test_four_completed_combinations_stay_distinct(self):
        variants = (
            ((2, 2, 2), "success", True),
            ((3, 2, 1), "success", False),
            ((2, 2, 2), "disappointment", True),
            ((3, 2, 1), "disappointment", False),
        )
        for composition, valence, matched in variants:
            found = self.result("outcome", produced(composition, valence=valence), valence + str(composition[0]))
            row = found["outcome"][0]
            self.assertEqual(row["outcome"], valence)
            self.assertEqual(row["shape"], _polygon(composition, 6))
            self.assertEqual(row["shape"] == "affine", matched)
            self.assertIs(row["training_match"], matched)
            self.assertNotEqual(row["outcome"], row["shape"])

    def test_m_g3_is_incomplete_without_a_shape(self):
        found = self.result("outcome", bare("not-arrived", "not-arrived", episode_ref="E5", last_index=3), "e5")
        row = found["outcome"][0]
        self.assertEqual(row["outcome"], "incomplete")
        self.assertNotIn("shape", row)
        self.assertNotIn("training_match", row)
        self.assertNotIn("reason", row)
        self.assertNotIn("sources", found)

    def test_m_g4_and_n9_are_affine_without_a_training_match(self):
        six = self.result("outcome", produced((1, 1, 1, 1, 1, 1), reference_c=2), "m-g4")
        nine = self.result("outcome", produced((3, 3, 3), n1=9, valence="disappointment", reference_c=2), "n9")
        self.assertEqual(six["outcome"][0]["shape"], "affine")
        self.assertIs(six["outcome"][0]["training_match"], False)
        self.assertEqual(nine["outcome"][0]["outcome"], "disappointment")
        self.assertEqual(nine["outcome"][0]["shape"], "affine")
        self.assertIs(nine["outcome"][0]["training_match"], False)

    def test_a_main_journey_without_an_episode_keeps_the_valence_and_has_no_shape(self):
        found = self.result(
            "outcome",
            bare("main-journey", "no-terminal-supplied", valence="disappointment", first=6),
            "no-episode",
        )
        row = found["outcome"][0]
        self.assertEqual(row["outcome"], "disappointment")
        self.assertNotIn("shape", row)
        self.assertNotIn("training_match", row)

    def test_n10_refuses_a_missing_valence_and_a_valence_on_an_incomplete_journey(self):
        missing, _report = self.refused("outcome", produced(valence=None), "missing-valence")
        self.assertIn(b"P08.E1", missing)
        self.assertNotIn(b"OutcomeResult", missing)
        supplied, _report = self.refused(
            "outcome", bare("not-arrived", "not-arrived", valence="success", last_index=3), "valence-e5")
        self.assertIn(b"P08.E1", supplied)
        self.assertNotIn(b"OutcomeResult", supplied)

    def test_not_first_arrival_is_not_evaluated(self):
        found = self.result(
            "outcome",
            bare("not-first-arrival", "journey-not-main", first=6, last_index=8),
            "not-first",
        )
        row = found["outcome"][0]
        self.assertEqual(row["evaluation"], "not-evaluated")
        self.assertEqual(row["reason"], "the journey is not-first-arrival")
        self.assertNotIn("outcome", row)
        self.assertNotIn("shape", row)

    def test_a_training_match_without_a_curve_is_refused(self):
        out, _report = self.refused(
            "outcome", bare("not-arrived", "not-arrived", reference_c=2, last_index=3), "no-curve")
        self.assertIn(b"without a terminal curve", out)
        self.assertIn(b"P08.E1", out)

    def test_a_disagreeing_shape_is_refused_and_not_replaced(self):
        out, _report = self.refused("outcome", produced(shape_class="convex"), "wrong-shape")
        self.assertIn(b"supplied polygon class", out)
        self.assertIn(b"P08.E1", out)
        self.assertNotIn(b"OutcomeResult", out)
        self.assertNotIn(b"\"affine\"", out)

    def test_matching_parts_do_not_establish_the_upstream_curve(self):
        out, _report = self.refused("outcome", produced(episode_upstream="other-curve"), "other-source")
        self.assertIn(b"not the episode's terminal curve", out)
        self.assertNotIn(b"OutcomeResult", out)
        shape, _report = self.refused("outcome", produced(shape_upstream="other-curve"), "other-shape")
        self.assertIn(b"not the terminal curve's polygon", shape)
        self.assertNotIn(b"OutcomeResult", shape)

    def test_the_shape_source_must_use_the_curve_document(self):
        payload = produced()
        shape = next(ref for ref in payload["sources"] if ref["role"] == "terminal_shape")
        shape["source_document_sha256"] = "12" * 32
        out, report = self.refused("outcome", payload, "other-document")
        self.assertIn(b"not the terminal curve's polygon", out)
        self.assertIn(b"P08.E1", out)
        self.assertIn("(P08.E1)", report)
        self.assertNotIn(b"OutcomeResult", out)

    def test_an_unrelated_shape_key_field_is_refused(self):
        payload = produced()
        shape = next(ref for ref in payload["sources"] if ref["role"] == "terminal_shape")
        shape["source_key"].append(_part("note", "extra"))
        out, report = self.refused("outcome", payload, "extra-key")
        self.assertIn(b"not the terminal curve's polygon", out)
        self.assertIn(b"P08.E1", out)
        self.assertIn("(P08.E1)", report)
        self.assertNotIn(b"OutcomeResult", out)

    def test_a_second_upstream_curve_is_refused(self):
        payload = produced()
        local_curve = [_part("curve_id", "terminal")]
        local_episode = [_part("episode_id", "episode")]
        second = _curve_key("second-curve")
        payload["sources"].extend((
            _source("c2", "Curve", local_curve, "terminal_curve", "Curve", second),
            _source("et2", "Episode", local_episode, "terminal_curve", "Curve", second),
        ))
        out, report = self.refused("outcome", payload, "two-curves")
        self.assertIn(b"one upstream identity", out)
        self.assertIn(b"P08.E1", out)
        self.assertIn("(P08.E1)", report)
        self.assertNotIn(b"OutcomeResult", out)

    def test_a_staircase_is_not_accepted_as_the_polygon(self):
        payload = produced()
        payload["shape"][0]["representation"] = "staircase"
        payload["sources"][4]["derived_key"][1]["text"] = "staircase"
        out, _report = self.refused("outcome", payload, "staircase")
        self.assertIn(b"polygon", out)
        self.assertNotIn(b"OutcomeResult", out)

    def test_the_valuation_must_name_the_episode(self):
        payload = produced()
        payload["valuation"][0]["episode_ref"] = "other"
        payload["sources"].append(_source(
            "v", "Valuation", [_part("episode_ref", "other")], "valuation", "Valuation",
            [_part("episode_ref", "other")]))
        out, _report = self.refused("outcome", payload, "valuation")
        self.assertIn(b"does not name the episode", out)

    def test_a_missing_journey_and_a_duplicate_item_are_sorter_errors(self):
        payload = produced()
        payload["episode"][0]["journey_id"] = "other"
        out, report = self.refused("outcome", payload, "missing-journey")
        self.assertIn(b"missing-reference", out)
        self.assertIn("(P08.E1)", report)
        request = catalogue()
        request["items"].append({"type": "CatalogueItem", "item_id": "E1", "attribute": "completed"})
        out, report = self.refused("catalogue", request, "duplicate-item")
        self.assertIn(b"duplicate", out)
        self.assertIn("(P08.E1)", report)
        self.assertIn("CatalogueItem", report)

    def test_sources_are_kept_once_and_a_conflict_is_refused(self):
        payload = produced()
        incoming = [ref for ref in payload["sources"] if ref["role"] == "terminal_curve"]
        self.assertEqual(len(incoming), 2)
        found = self.result("outcome", payload, "once")
        copied = [ref for ref in found["sources"] if ref["role"] == "terminal_curve"]
        self.assertEqual(len(copied), 1)
        self.assertEqual(copied[0]["source_run"], RUN)
        episode = next(ref for ref in payload["sources"] if ref["ref_id"] == "et")
        episode["source_run"] = "ef" * 16
        out, report = self.refused("outcome", payload, "conflict")
        self.assertIn(b"source_run", out)
        self.assertIn("source_run", report)
        self.assertNotIn(b"OutcomeResult", out)


class CatalogueCommand(Workspace):
    def test_m_g5_keeps_validity_inside_the_catalogue(self):
        found = self.result("catalogue", catalogue(), "c")
        self.assertEqual([row["attribute"] for row in found["shared"]], ["completed"])
        by_id = {row["implication_id"]: row for row in found["implications"]}
        self.assertIs(by_id["success-implies-affine"]["valid"], False)
        self.assertIs(by_id["success-implies-affine"]["vacuous"], False)
        self.assertEqual(by_id["success-implies-affine"]["counterexample"], "E2")
        self.assertEqual(by_id["affine-implies-success"]["counterexample"], "E3")
        self.assertIs(by_id["incomplete-implies-success"]["valid"], True)
        self.assertIs(by_id["incomplete-implies-success"]["vacuous"], True)
        self.assertNotIn("counterexample", by_id["incomplete-implies-success"])
        self.assertIs(by_id["success-implies-completed"]["valid"], True)
        self.assertIs(by_id["success-implies-completed"]["vacuous"], False)

    def test_shared_sources_are_consolidated(self):
        payload = catalogue()
        completed = [_part("attribute", "completed")]
        for index, item_id in enumerate(("E1", "E2", "E3", "E4")):
            payload["sources"] = payload.get("sources", []) + [_source(
                f"s{index}", "CatalogueItem",
                [_part("item_id", item_id), _part("attribute", "completed")],
                "attribute", "CatalogueItem", completed,
            )]
        found = self.result("catalogue", payload, "shared-once")
        shared = [ref for ref in found["sources"] if ref["derived_table"] == "Shared"]
        self.assertEqual(len(shared), 1)
        self.assertEqual(shared[0]["source_key"][0]["text"], "completed")
        self.assertEqual(shared[0]["role"], "attribute")
        payload["sources"][1] = _source(
            "s1", "CatalogueItem", [_part("item_id", "E2"), _part("attribute", "completed")],
            "attribute", "CatalogueItem", completed, source_run="ef" * 16)
        out, report = self.refused("catalogue", payload, "shared-conflict")
        self.assertIn(b"source_run", out)
        self.assertIn("Shared", report)

    def test_a_complement_that_carries_both_sides_is_refused(self):
        payload = catalogue()
        payload["items"].append({"type": "CatalogueItem", "item_id": "E1", "attribute": "disappointment"})
        out, _report = self.refused("catalogue", payload, "both")
        self.assertIn(b"P08.E1", out)
        self.assertNotIn(b"CatalogueResult", out)


class Adapter(unittest.TestCase):
    def test_only_the_named_sorter_cases_are_labeled(self):
        missing_curve = adapter.annotate("missing-reference", "Shape", "curve_id",
                                         "the whole tuple must match one target row")
        missing_journey = adapter.annotate("missing-reference", "Episode", "journey_id",
                                           "the whole tuple must match one target row")
        repeated = adapter.annotate("duplicate", "CatalogueItem", "", "the row is already declared")
        clash = adapter.annotate("conflict", "Complement", "attribute", "nothing is overwritten")
        boolean = adapter.annotate("wrong-type", "Valuation", "reference_c", "a Boolean is not an integer")
        self.assertIn("(P08.E1)", missing_curve)
        self.assertIn("the whole tuple must match one target row", missing_curve)
        self.assertIn("(P08.E1)", missing_journey)
        self.assertIn("(P08.E1)", repeated)
        self.assertIn("(P08.E1)", clash)
        self.assertNotIn("(P08.E1)", boolean)
        self.assertEqual(adapter.annotate_schema("a Boolean is not an integer", "$.payload"),
                         "a Boolean is not an integer")
