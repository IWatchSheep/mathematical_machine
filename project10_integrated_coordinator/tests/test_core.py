"""Scheduling checks for PROJECT-10 Stage 1.

These tests do not run the nine executables and are not §F.8 acceptance.
"""

import hashlib
import subprocess
import unittest
from pathlib import Path

from machine_exchange.codec import dumps_canonical, sha256_hex
from machine_runner.runner import OK, PublicationRefused

from project10_integrated_coordinator.core import (
    ASSUMPTIONS,
    DATA_EDGES,
    LIMITATIONS,
    OPERATIONS,
    EdgeCheck,
    EdgeVerdict,
    MachineReport,
    MachineStatus,
    PlannedStage,
    RecordingRun,
    StageRecord,
    StageRequirement,
    apply_verification,
    coordinate,
    nine_component_plan,
    run_machine,
    topological_order,
)


ROOT = Path(__file__).resolve().parents[2]
FROZEN = (
    "project01_ordered_units/core.py",
    "project02_uniform_fitting/core.py",
    "project03_subdivisions_cycles/core.py",
    "project04_row1_boundaries/core.py",
    "project05_trajectories/core.py",
    "project06_divisibility/core.py",
    "project07_main_terminal_journeys/core.py",
    "project08_outcomes_logic/core.py",
    "project09_common_representations/core.py",
    "machine_sorter/sorter.py",
    "machine_sorter/router.py",
    "machine_runner/runner.py",
    "machine_exchange/codec.py",
)

# SHA-256 of the accepted LF bytes. Line endings are normalized before comparison.
TRUSTED = {
    "project01_ordered_units/core.py": "f58f86befc0fe9a6214f9bae311d798048c5b72be384846c1d5c644990ce9c85",
    "project02_uniform_fitting/core.py": "a190935af608b0c629fc532f1c3e1ee17ee2d6eb15702d556dee1f1835669490",
    "project03_subdivisions_cycles/core.py": "2aa598d0a50d98f7e2a2f6ef61b0ff37590472e842b4499fced850a2412ddc1e",
    "project04_row1_boundaries/core.py": "05738407ab86570d3d279baaa6e1c2b6ab37b46f5c0a9e576183b2d272180392",
    "project05_trajectories/core.py": "e3b1006e9f8a1a6666992b64d1d59a605af4beffdf634f0e5e5ec451454bb2d7",
    "project06_divisibility/core.py": "aebf0d1d4e95f0ff8ad26303334bfef8c95e9acef16c967bd1ebf0d15e84fa2e",
    "project07_main_terminal_journeys/core.py": "71ba9968f25cd06393fd7ecc6d21d758e7eb822bc87bdacaec2d99a9c46cf392",
    "project08_outcomes_logic/core.py": "7ec78e148ba5376374fc0260609d3f8a7b728ae56a038a233df9cc83a46c6a77",
    "project09_common_representations/core.py": "15475a8c08dc0762bb2720a03c82ddd6ad94a8755b6d0000ba6fdc5f4e78072d",
    "machine_sorter/sorter.py": "ab0baecd90cd003d26abed97ea0302c47f6b0928b8988be842fe4e8d1218e044",
    "machine_sorter/router.py": "067e3def5ec122d069d15f9f0e3a733dcbf9b312c8147970e82ed31589d69f2a",
    "machine_runner/runner.py": "b727a2b46c30a24a25e999245a8c12b16a7c17d16b0b00be37ec142a50ef65ff",
    "machine_exchange/codec.py": "1c31d35702b13632cb346fba0e812c057af40e45e8b9c894de9779677f510ed3",
}


class ScriptedEdges:
    def __init__(self, outcomes=None):
        self.outcomes = dict(outcomes or {})
        self.calls = []

    def __call__(self, fixture_id, edge_id, to_stage, from_run):
        self.calls.append((fixture_id, edge_id, to_stage, from_run))
        return self.outcomes.get((edge_id, to_stage), EdgeVerdict("routed"))


def _chain(mode="required"):
    stages = (
        PlannedStage("M", "a", "P02", "fit-rows"),
        PlannedStage("M", "b", "P03", "merge"),
    )
    requirements = (StageRequirement("M", "b", "a", "I-01", mode),)
    return stages, requirements


def _by_id(report):
    return {stage.stage_id: stage for stage in report.stages}


def _prepared(run):
    return [call[1] for call in run.calls if call[0] == "prepare"]


def _content_sha256(data):
    normalized = data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(normalized).hexdigest()


def _matches_fingerprint(rel, expected, blob):
    """True when the file bytes match the trusted fingerprint.

    blob is the Git object when metadata is available, and None when it is not.
    A missing Git object does not skip the file check.
    """
    if _content_sha256((ROOT / rel).read_bytes()) != expected:
        return False
    if blob is None:
        return True
    return _content_sha256(blob) == expected


def _git_blob(rel):
    try:
        result = subprocess.run(
            ["git", "cat-file", "blob", f"HEAD:{rel}"],
            cwd=ROOT, capture_output=True)
    except OSError:
        return None
    if result.returncode != 0:
        return None
    return result.stdout


class RefusingPublish(RecordingRun):
    """OP.RUN stand-in that raises INFRA-02 PublicationRefused from publish."""

    def publish(self, run_id):
        self.calls.append(("publish", run_id))
        raise PublicationRefused("publication refused", "report.csv")


class PlanTests(unittest.TestCase):
    def test_order_is_deterministic_when_nothing_is_required(self):
        stages = (
            PlannedStage("M", "b", "P02", "fit-rows"),
            PlannedStage("M", "a", "P01", "count"),
        )
        self.assertEqual(topological_order(stages, ()), (("M", "a"), ("M", "b")))

    def test_a_cycle_is_a_broken_plan(self):
        stages = (
            PlannedStage("M", "a", "P02", "fit-rows"),
            PlannedStage("M", "b", "P03", "merge"),
        )
        requirements = (
            StageRequirement("M", "a", "b", "I-01", "required"),
            StageRequirement("M", "b", "a", "I-02", "required"),
        )
        report = run_machine(stages, requirements, RecordingRun())
        self.assertEqual(report.exit_code, 1)
        self.assertFalse(report.stages)
        self.assertIn("dependency cycle", report.limitations[-1])

    def test_invalid_requirements_are_rejected(self):
        stage = PlannedStage("M", "a", "P01", "count")
        cases = (
            ((), (), "empty"),
            ((stage, stage), (), "duplicate"),
            ((stage,), (StageRequirement("M", "a", "a", "I-01", "required"),), "itself"),
            ((stage,), (StageRequirement("M", "a", "missing", "I-01", "required"),), "unknown"),
            ((stage,), (StageRequirement("M", "a", "a", "I-01", "sometimes"),), "mode"),
        )
        for stages, requirements, name in cases:
            with self.subTest(name=name):
                report = run_machine(stages, requirements, RecordingRun())
                self.assertEqual(report.exit_code, 1)
                self.assertFalse(report.stages)

    def test_an_ambiguous_edge_is_rejected_before_invocation(self):
        stages = (
            PlannedStage("M", "a", "P02", "fit-rows"),
            PlannedStage("M", "b", "P04", "row1"),
            PlannedStage("M", "c", "P05", "trajectory"),
        )
        requirements = (
            StageRequirement("M", "c", "a", "I-05", "required"),
            StageRequirement("M", "c", "b", "I-05", "required"),
        )
        run = RecordingRun()
        report = run_machine(stages, requirements, run)
        self.assertEqual(report.exit_code, 1)
        self.assertFalse(report.stages)
        self.assertFalse(report.edges)
        self.assertFalse(run.calls)
        self.assertIn("ambiguous edge I-05 assigned to M/c", report.limitations[-1])


class ScheduleTests(unittest.TestCase):
    def test_nine_components_complete_when_every_edge_routes(self):
        stages, requirements = nine_component_plan()
        run = RecordingRun()
        report = coordinate(stages, requirements, run, ScriptedEdges())
        self.assertEqual(report.exit_code, 0)
        self.assertEqual(report.status.status, "complete")
        self.assertEqual(report.status.completed, 9)
        self.assertEqual(_prepared(run), ["p01", "p02", "p03", "p04", "p05", "p06", "p07", "p08", "p09"])
        self.assertTrue(all(item[1] for item in report.verification))
        self.assertEqual(report.assumptions, ASSUMPTIONS)

    def test_required_nonexistence_blocks_without_an_invocation(self):
        stages, requirements = _chain()
        edges = ScriptedEdges({("I-01", "b"): EdgeVerdict("blocked", "TerminalSpan off-grid")})
        run = RecordingRun()
        report = coordinate(stages, requirements, run, edges)
        rows = _by_id(report)
        self.assertEqual(rows["a"].schedule, "completed")
        self.assertEqual(rows["b"].schedule, "blocked")
        self.assertEqual(rows["b"].blocked_by, "a")
        self.assertNotIn("b", _prepared(run))
        self.assertFalse(rows["b"].run_id)
        self.assertEqual(report.status.status, "complete-with-nonexistence")
        self.assertIn("mathematical non-existence", rows["b"].reason)
        self.assertEqual(report.edges[0].outcome, "blocked")
        self.assertFalse(report.edges[0].to_run)

    def test_optional_nonexistence_is_absent_and_the_consumer_runs(self):
        stages, requirements = _chain("optional")
        edges = ScriptedEdges({("I-01", "b"): EdgeVerdict("blocked", "off-grid")})
        run = RecordingRun()
        report = coordinate(stages, requirements, run, edges)
        rows = _by_id(report)
        self.assertEqual(rows["b"].schedule, "completed")
        self.assertIn("b", _prepared(run))
        self.assertEqual(rows["b"].notes, ("optional input absent: blocked by a",))
        self.assertEqual(report.inputs[-1].omitted, ("I-01",))
        self.assertEqual(report.status.status, "complete-with-nonexistence")

    def test_optional_producer_that_never_ran_is_absent(self):
        stages, requirements = nine_component_plan()
        edges = ScriptedEdges({
            ("I-05", "p05"): EdgeVerdict("blocked", "TerminalSpan off-grid"),
            ("I-09", "p06"): EdgeVerdict("blocked", "TerminalSpan off-grid"),
        })
        run = RecordingRun()
        report = coordinate(stages, requirements, run, edges)
        rows = _by_id(report)
        self.assertEqual(rows["p05"].schedule, "blocked")
        self.assertEqual(rows["p05"].blocked_by, "p04")
        self.assertNotIn("p05", _prepared(run))
        self.assertFalse(rows["p05"].run_id)
        self.assertIn("p07", _prepared(run))
        prepared = {call[1]: call[2] for call in run.calls if call[0] == "prepare"}
        self.assertNotIn("I-07", prepared["p07"])
        self.assertNotIn("I-09", prepared["p06"])
        self.assertNotIn("I-10", prepared["p08"])
        self.assertIn("optional input absent: blocked by p05", rows["p07"].notes)
        self.assertEqual(report.status.status, "complete-with-nonexistence")
        self.assertEqual(report.status.blocked, 1)
        self.assertEqual(report.status.failed, 0)
        self.assertTrue(all(item[1] for item in report.verification))

    def test_a_required_routing_error_is_not_nonexistence_and_is_not_invoked(self):
        stages, requirements = _chain()
        edges = ScriptedEdges({("I-01", "b"): EdgeVerdict("routing-error", "copied value differs", ("X.V3",))})
        run = RecordingRun()
        report = coordinate(stages, requirements, run, edges)
        rows = _by_id(report)
        self.assertEqual(rows["b"].schedule, "routing-error")
        self.assertFalse(rows["b"].run_id)
        self.assertNotIn("b", _prepared(run))
        self.assertEqual(report.edges[0].to_run, "")
        self.assertFalse(report.edges[0].checks[2].passed)
        self.assertEqual(report.status.status, "incomplete")

    def test_an_optional_routing_error_stops_the_consumer(self):
        stages, requirements = _chain("optional")
        edges = ScriptedEdges({("I-01", "b"): EdgeVerdict("routing-error", "copied value differs", ("X.V3",))})
        run = RecordingRun()
        report = coordinate(stages, requirements, run, edges)
        self.assertEqual(_by_id(report)["b"].schedule, "not-run")
        self.assertNotIn("b", _prepared(run))
        self.assertEqual(report.status.status, "incomplete")

    def test_an_execution_failure_has_a_run_and_stops_the_consumer(self):
        stages, requirements = _chain()
        run = RecordingRun({"a": ("crash", "accepted", True, False, "b" * 64)})
        report = coordinate(stages, requirements, run)
        rows = _by_id(report)
        self.assertEqual(rows["a"].schedule, "failed")
        self.assertEqual(rows["a"].run_id, "run-a")
        self.assertEqual(rows["a"].execution, "crash")
        self.assertFalse(rows["a"].publication)
        self.assertEqual([call[0] for call in run.calls if call[1] == "run-a" or call[1] == "a"], ["prepare", "execute"])
        self.assertEqual(rows["b"].schedule, "not-run")
        self.assertEqual(rows["b"].blocked_by, "a")
        self.assertNotIn("b", _prepared(run))
        self.assertEqual(report.status.failed, 1)
        self.assertEqual(report.status.not_run, 1)

    def test_a_refused_publication_is_distinct_from_an_execution_failure(self):
        stages, requirements = _chain()
        run = RecordingRun({"a": (OK, "refused", True, False, "c" * 64)})
        report = coordinate(stages, requirements, run)
        rows = _by_id(report)
        self.assertEqual(rows["a"].schedule, "failed")
        self.assertEqual(rows["a"].execution, OK)
        self.assertEqual(rows["a"].publication, "refused")
        self.assertEqual(rows["a"].reason, "publication refused")
        self.assertEqual(rows["b"].schedule, "not-run")
        self.assertIn("publish", [call[0] for call in run.calls])

    def test_a_nonhexadecimal_digest_is_not_completed_or_routed(self):
        for digest in ("g" * 64, "A" * 64):
            with self.subTest(digest=digest):
                stages, requirements = _chain()
                run = RecordingRun({"a": (OK, "accepted", True, False, digest)})
                edges = ScriptedEdges()
                report = run_machine(stages, requirements, run, edges)
                rows = _by_id(report)
                self.assertEqual(rows["a"].schedule, "failed")
                self.assertEqual(rows["a"].run_id, "run-a")
                self.assertEqual(rows["a"].reason, "published identity is not a SHA-256 digest")
                self.assertEqual(rows["b"].schedule, "not-run")
                self.assertNotIn("b", _prepared(run))
                self.assertFalse(edges.calls)
                self.assertEqual(report.status.status, "incomplete")
                self.assertEqual(report.exit_code, 0)
                self.assertTrue(all(passed for _name, passed, _detail in report.verification))

    def test_a_short_digest_is_not_completed_or_routed(self):
        stages, requirements = _chain()
        run = RecordingRun({"a": (OK, "accepted", True, False, "bad")})
        edges = ScriptedEdges()
        report = run_machine(stages, requirements, run, edges)
        rows = _by_id(report)
        self.assertEqual(rows["a"].schedule, "failed")
        self.assertEqual(rows["a"].reason, "published identity is not a SHA-256 digest")
        self.assertEqual(rows["b"].schedule, "not-run")
        self.assertNotIn("b", _prepared(run))
        self.assertFalse(edges.calls)
        self.assertEqual(report.status.status, "incomplete")
        self.assertEqual(report.exit_code, 0)
        self.assertTrue(all(passed for _name, passed, _detail in report.verification))

    def test_a_publication_exception_fails_the_stage_and_stops_dependants(self):
        stages, requirements = _chain()
        run = RefusingPublish()
        report = run_machine(stages, requirements, run)
        rows = _by_id(report)
        self.assertEqual(rows["a"].schedule, "failed")
        self.assertEqual(rows["a"].run_id, "run-a")
        self.assertEqual(rows["a"].execution, OK)
        self.assertEqual(rows["a"].publication, "refused")
        self.assertEqual(rows["a"].reason, "publication refused")
        self.assertEqual(rows["b"].schedule, "not-run")
        self.assertNotIn("b", _prepared(run))
        self.assertEqual(report.exit_code, 0)
        self.assertEqual(report.status.status, "incomplete")
        self.assertTrue(all(passed for _name, passed, _detail in report.verification))

    def test_internal_verification_failure_is_not_a_complete_report(self):
        def sealed(stage, edges=()):
            report = MachineReport(
                (stage,), edges, MachineStatus("complete", 1, 0, 0, 0, 0),
                ASSUMPTIONS, LIMITATIONS, 0, (), ())
            return apply_verification(report, ())

        nonhex = StageRecord(
            "M", "a", "completed", run_id="run-a", execution=OK, publication="accepted",
            invoked=True, output_sha256="g" * 64, intact=True)
        uppercase = StageRecord(
            "M", "a", "completed", run_id="run-a", execution=OK, publication="accepted",
            invoked=True, output_sha256="A" * 64, intact=True)
        short = StageRecord(
            "M", "a", "completed", run_id="run-a", execution=OK, publication="accepted",
            invoked=True, output_sha256="bad", intact=True)
        for stage in (nonhex, uppercase, short):
            result = sealed(stage)
            self.assertEqual(result.exit_code, 1)
            self.assertEqual(result.status.status, "incomplete")
            self.assertIn("internal verification failed", result.limitations)
            failed = [name for name, passed, _detail in result.verification if not passed]
            self.assertIn("P10.V1", failed)
        duplicate = sealed(
            StageRecord(
                "M", "c", "completed", run_id="run-c", execution=OK, publication="accepted",
                invoked=True, output_sha256="a" * 64, intact=True),
            (
                EdgeCheck("M", "I-01", "c", "run-a", "routed", "run-c"),
                EdgeCheck("M", "I-01", "c", "run-b", "routed", "run-c"),
            ),
        )
        self.assertEqual(duplicate.exit_code, 1)
        self.assertEqual(duplicate.status.status, "incomplete")
        self.assertTrue(any(
            name == "P10.V2" and not passed and "duplicate EdgeCheck M/I-01/c" in detail
            for name, passed, detail in duplicate.verification))

    def test_a_request_sort_failure_happens_before_any_invocation(self):
        stages, requirements = _chain()
        edges = ScriptedEdges()
        run = RecordingRun()
        report = coordinate(
            stages, requirements, run, edges,
            request_sort=lambda stage: "request sort failed" if stage.stage_id == "b" else "")
        rows = _by_id(report)
        self.assertEqual(rows["b"].schedule, "routing-error")
        self.assertEqual(rows["b"].reason, "request sort failed")
        self.assertFalse(rows["b"].run_id)
        self.assertNotIn("b", _prepared(run))
        self.assertFalse(edges.calls)

    def test_a_routing_defect_is_not_hidden_by_nonexistence(self):
        stages = (
            PlannedStage("M", "a", "P04", "row1"),
            PlannedStage("M", "b", "P05", "trajectory"),
            PlannedStage("M", "c", "P07", "journey"),
        )
        requirements = (
            StageRequirement("M", "c", "a", "I-05", "required"),
            StageRequirement("M", "c", "b", "I-07", "required"),
        )
        edges = ScriptedEdges({
            ("I-05", "c"): EdgeVerdict("blocked", "off-grid"),
            ("I-07", "c"): EdgeVerdict("routing-error", "copied value differs", ("X.V3",)),
        })
        report = coordinate(stages, requirements, RecordingRun(), edges)
        self.assertEqual(_by_id(report)["c"].schedule, "routing-error")

    def test_built_input_copies_the_published_identity(self):
        stages, requirements = _chain()
        report = coordinate(stages, requirements, RecordingRun())
        ref = report.inputs[-1].included[0]
        raw = dumps_canonical({
            "edge_id": "I-01",
            "from_run": "run-a",
            "output_sha256": "a" * 64,
        })
        self.assertEqual(ref.origin, "upstream")
        self.assertEqual(ref.source_run, "run-a")
        self.assertEqual(ref.source_document_sha256, sha256_hex(raw))
        self.assertEqual(report.edges[0].to_run, "run-b")
        self.assertEqual(report.edges[0].from_run, "run-a")

    def test_blocked_not_run_and_routing_error_never_receive_to_run(self):
        stages, requirements = nine_component_plan()
        edges = ScriptedEdges({("I-05", "p05"): EdgeVerdict("blocked", "off-grid")})
        report = coordinate(stages, requirements, RecordingRun(), edges)
        for edge in report.edges:
            if edge.outcome != "routed":
                self.assertFalse(edge.to_run)
        for stage in report.stages:
            if stage.schedule in ("blocked", "not-run", "routing-error"):
                self.assertFalse(stage.run_id)
                self.assertFalse(stage.invoked)


class CoverageTests(unittest.TestCase):
    def test_every_specified_data_edge_is_named(self):
        expected = {f"I-{number:02d}" for number in range(1, 22)}
        self.assertEqual({edge.edge_id for edge in DATA_EDGES}, expected)

    def test_the_nine_component_plan_uses_only_specified_edges(self):
        _stages, requirements = nine_component_plan()
        known = {edge.edge_id for edge in DATA_EDGES}
        self.assertTrue(all(req.edge_id in known for req in requirements))
        self.assertNotIn("I-16", {req.edge_id for req in requirements})

    def test_operation_contracts_name_the_accepted_libraries(self):
        text = " ".join(binding for _name, binding in OPERATIONS)
        self.assertIn("machine_sorter.route", text)
        self.assertIn("machine_runner.Runner.prepare", text)
        self.assertIn("machine_exchange.dumps_canonical", text)
        self.assertIn("Stage 1 report is a scheduling result", LIMITATIONS[3])

    def test_accepted_components_and_infrastructure_are_unchanged(self):
        self.assertEqual(set(TRUSTED), set(FROZEN))
        for rel, expected in TRUSTED.items():
            blob = _git_blob(rel)
            self.assertTrue(_matches_fingerprint(rel, expected, blob), rel)
            self.assertTrue(_matches_fingerprint(rel, expected, None), rel)
            self.assertFalse(_matches_fingerprint(rel, "0" * 64, None), rel)


if __name__ == "__main__":
    unittest.main()
