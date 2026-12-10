"""Focused tests for the checkpoint A runner. They do not discover the real suites."""

import contextlib
import io
import json
import os
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace

ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import run_all_checks  # noqa: E402


def _root_with_suites():
    directory = pathlib.Path(tempfile.mkdtemp(prefix="checks-"))
    for suite in run_all_checks.suites_for(("A",)):
        (directory / suite).mkdir(parents=True)
    return directory


SKELETON = "project02_uniform_fitting.tests.test_core.MasterExample.test_m_a4_skeletons ... ok"


def _output(command, methods=True, native=False):
    suite = command[command.index("-s") + 1]
    lines = []
    if suite == "project02_uniform_fitting/tests" and methods:
        lines.extend(f"{test_id} ... ok" for test_id in run_all_checks.CHECKPOINT_TESTS["A"])
        if native:
            lines.extend(f"{test_id} ... ok" for test_id in run_all_checks.NATIVE_REQUIRED["A"][1]["tests"])
        else:
            lines.append("skipped 'P02_CANDIDATE_EXE is not set: the candidate executable is not built'")
        lines.append("skipped 'P02_EXE_ARTIFACT is not set: no built executable to test'")
    if suite == "project01_ordered_units/tests":
        if native:
            lines.extend(f"{test_id} ... ok" for test_id in run_all_checks.NATIVE_REQUIRED["A"][0]["tests"])
        else:
            lines.append("skipped 'P01_EXE_ARTIFACT is not set: no built executable to test'")
    lines.extend(("Ran 3 tests in 0.001s", "OK (skipped=1)"))
    return "\n".join(lines) + "\n"


def _runner(drop=None, native=False):
    def run_command(command):
        text = _output(command, methods=True, native=native)
        if drop is not None:
            text = text.replace(drop + "\n", "")
        return SimpleNamespace(returncode=0, stdout=text, stderr="")
    return run_command


class Plan(unittest.TestCase):
    def test_the_default_prints_a_plan_and_does_not_execute(self):
        def boom(*_args, **_kwargs):
            raise AssertionError("execute was called")
        original = run_all_checks.execute
        run_all_checks.execute = boom
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = run_all_checks.main([])
        finally:
            run_all_checks.execute = original
        self.assertEqual(code, 0)
        document = json.loads(buf.getvalue())
        self.assertFalse(document["execute"])
        self.assertEqual(document["checkpoints"], ["A"])
        self.assertEqual(document["coverage"], "source-only")
        self.assertEqual(document["native_verification"], "not-run")
        self.assertEqual(len(document["required_tests"]), 6)
        self.assertIn("P02_CANDIDATE_EXE", document["native_required"])
        self.assertIn("P02_EXE_ARTIFACT", document["historical_native_reported"])

    def test_through_b_is_refused_until_authorization_is_extended_in_order(self):
        with self.assertRaises(SystemExit) as caught:
            run_all_checks.main(["--through", "B"])
        self.assertIn("not authorized", str(caught.exception))

    def test_an_authorized_checkpoint_without_required_tests_is_refused(self):
        with self.assertRaises(SystemExit) as caught:
            run_all_checks.authorized_prefix("B", authorized=("A", "B"))
        self.assertIn("no required tests", str(caught.exception))

    def test_environment_fingerprint_excludes_the_interpreter_path(self):
        material = run_all_checks.environment_material()
        self.assertNotIn(sys.executable, material)
        self.assertEqual(run_all_checks.environment_fingerprint(),
                         run_all_checks.environment_fingerprint())
        self.assertEqual(len(run_all_checks.environment_fingerprint()), 64)


class Execution(unittest.TestCase):
    def test_a_missing_suite_fails_and_starts_no_command(self):
        calls = []
        report = run_all_checks.execute(
            "A", "source", lambda command: calls.append(command), root=pathlib.Path(tempfile.mkdtemp()))
        self.assertEqual(calls, [])
        self.assertFalse(report["ok"])
        self.assertTrue(any(item["kind"] == "missing" for item in report["failures"]))

    def test_a_failed_suite_fails_the_run(self):
        def run_command(command):
            return SimpleNamespace(returncode=1, stdout=_output(command), stderr="")
        report = run_all_checks.execute("A", "source", run_command, root=_root_with_suites())
        self.assertFalse(report["ok"])
        self.assertTrue(any(item["kind"] == "failed" for item in report["failures"]))
        self.assertIn("-m", report["commands"][0])
        self.assertIn("discover", report["commands"][0])
        self.assertNotIn("PyInstaller", " ".join(report["commands"][0]))

    def test_a_suite_that_omits_a_checkpoint_test_fails(self):
        report = run_all_checks.execute("A", "source", _runner(SKELETON), root=_root_with_suites())
        self.assertFalse(report["ok"])
        self.assertTrue(any(item["kind"] == "required-test-not-passed" and
                            item["test"].endswith("test_m_a4_skeletons") for item in report["failures"]))

    def test_a_mentioned_name_is_not_a_successful_outcome(self):
        def run_command(command):
            text = _output(command).replace(SKELETON, "see test_m_a4_skeletons in a note")
            return SimpleNamespace(returncode=0, stdout=text, stderr="")
        report = run_all_checks.execute("A", "source", run_command, root=_root_with_suites())
        self.assertFalse(report["ok"])
        self.assertTrue(any(item["kind"] == "required-test-not-passed" for item in report["failures"]))

    def test_a_skipped_mandatory_test_is_rejected(self):
        def run_command(command):
            text = _output(command).replace(SKELETON, SKELETON.replace(" ... ok", " ... skipped 'held'"))
            return SimpleNamespace(returncode=0, stdout=text, stderr="")
        report = run_all_checks.execute("A", "source", run_command, root=_root_with_suites())
        self.assertFalse(report["ok"])
        self.assertTrue(any(item["kind"] == "required-test-skipped" and
                            item["test"].endswith("test_m_a4_skeletons") for item in report["failures"]))

    def test_an_empty_suite_is_rejected(self):
        def run_command(command):
            suite = command[command.index("-s") + 1]
            if suite == "machine_exchange/tests":
                return SimpleNamespace(returncode=0, stdout="Ran 0 tests in 0.001s\nOK\n", stderr="")
            return SimpleNamespace(returncode=0, stdout=_output(command), stderr="")
        report = run_all_checks.execute("A", "source", run_command, root=_root_with_suites())
        self.assertFalse(report["ok"])
        self.assertTrue(any(item["kind"] == "empty" and item["suite"] == "machine_exchange/tests"
                            for item in report["failures"]))

    def test_a_set_environment_is_not_native_success(self):
        saved = {name: os.environ.get(name) for name in ("P01_EXE_ARTIFACT", "P02_CANDIDATE_EXE")}
        os.environ["P01_EXE_ARTIFACT"] = "set-but-not-evidence"
        os.environ["P02_CANDIDATE_EXE"] = "set-but-not-evidence"
        try:
            report = run_all_checks.execute("A", "native", _runner(), root=_root_with_suites())
        finally:
            for name, value in saved.items():
                if value is None:
                    os.environ.pop(name, None)
                else:
                    os.environ[name] = value
        self.assertFalse(report["ok"])
        self.assertEqual(report["native_verification"], "failed")
        self.assertTrue(report["required_executable_skips"])
        self.assertTrue(all(item["outcome"] != "ok" for item in report["required_executable_skips"]))

    def test_native_mode_requires_successful_outcomes(self):
        report = run_all_checks.execute("A", "native", _runner(native=True), root=_root_with_suites())
        self.assertTrue(report["ok"], report["failures"])
        self.assertEqual(report["native_verification"], "passed")
        self.assertEqual(report["required_executable_skips"], [])
        native = [item for item in report["mandatory_outcomes"] if "env" in item]
        self.assertTrue(native)
        self.assertTrue(all(item["outcome"] == "ok" for item in native))

    def test_source_mode_records_executable_skips_without_calling_them_native_passes(self):
        report = run_all_checks.execute("A", "source", _runner(), root=_root_with_suites())
        self.assertTrue(report["ok"], report["failures"])
        self.assertEqual(report["coverage"], "source-only")
        self.assertEqual(report["native_verification"], "not-run")
        self.assertEqual(report["source_verification"], "passed")
        self.assertEqual(report["required_executable_skips"], [])
        text = json.dumps(report["expected_skips"])
        self.assertIn("P02_CANDIDATE_EXE", text)
        self.assertIn("P01_EXE_ARTIFACT", text)
        self.assertIn("P02_EXE_ARTIFACT", text)
        self.assertEqual(report["tests"], 15)
        self.assertEqual(report["result_fingerprint"], run_all_checks.report_fingerprint(report))
        self.assertNotIn(sys.executable, run_all_checks.environment_material())
        self.assertIn(sys.executable, report["interpreter"]["executable"])

    def test_native_mode_fails_when_a_required_executable_verification_is_skipped(self):
        report = run_all_checks.execute("A", "native", _runner(), root=_root_with_suites())
        self.assertFalse(report["ok"])
        self.assertEqual(report["native_verification"], "failed")
        envs = {item["env"] for item in report["required_executable_skips"]}
        self.assertEqual(envs, {"P01_EXE_ARTIFACT", "P02_CANDIDATE_EXE"})
        self.assertNotIn("P02_EXE_ARTIFACT", envs)
        historical = json.dumps(report["expected_skips"])
        self.assertIn("P02_EXE_ARTIFACT", historical)

    def test_execute_flag_returns_nonzero_when_the_report_fails(self):
        original = run_all_checks.execute
        run_all_checks.execute = lambda *_args, **_kwargs: {"ok": False}
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                code = run_all_checks.main(["--execute", "--mode", "source"])
        finally:
            run_all_checks.execute = original
        self.assertEqual(code, 1)


class CheckpointNames(unittest.TestCase):
    def test_checkpoint_a_names_load_without_running(self):
        # Snapshot assemblies leave imported packages bound to directories that no longer exist.
        for name in list(sys.modules):
            if name == "project02_uniform_fitting" or name.startswith("project02_uniform_fitting."):
                del sys.modules[name]
        sys.path[:] = [entry for entry in sys.path if not entry or pathlib.Path(entry).exists()]
        if str(ROOT) in sys.path:
            sys.path.remove(str(ROOT))
        sys.path.insert(0, str(ROOT))
        loader = unittest.defaultTestLoader
        self.assertEqual(len(run_all_checks.CHECKPOINT_TESTS["A"]), 6)
        for name in ("B", "C", "D", "E", "F"):
            self.assertEqual(run_all_checks.CHECKPOINT_TESTS[name], ())
        for name in run_all_checks.CHECKPOINT_TESTS["A"]:
            suite = loader.loadTestsFromName(name)
            self.assertEqual(suite.countTestCases(), 1, name)
        for item in run_all_checks.NATIVE_REQUIRED["A"]:
            self.assertTrue(item["tests"])
            for name in item["tests"]:
                suite = loader.loadTestsFromName(name)
                self.assertEqual(suite.countTestCases(), 1, name)


if __name__ == "__main__":
    unittest.main()
