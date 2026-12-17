"""Focused tests for the checkpoint A runner. They do not discover the real suites."""

import contextlib
import io
import json
import os
import pathlib
import re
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


def _header(test_id):
    method = test_id.rsplit(".", 1)[-1]
    return f"{method} ({test_id})"


def _genuine(test_id, status="ok"):
    """One verbose unittest result: ``method (identifier) ... status``."""
    if status == "skipped":
        return f"{_header(test_id)} ... skipped 'held'"
    return f"{_header(test_id)} ... {status}"


SKELETON_ID = "project02_uniform_fitting.tests.test_core.MasterExample.test_m_a4_skeletons"
SKELETON = _genuine(SKELETON_ID)


def _output(command, methods=True, native=False):
    suite = command[command.index("-s") + 1]
    lines = []
    if suite == "project02_uniform_fitting/tests" and methods:
        lines.extend(_genuine(test_id) for test_id in run_all_checks.CHECKPOINT_TESTS["A"])
        if native:
            lines.extend(_genuine(test_id) for test_id in run_all_checks.NATIVE_REQUIRED["A"][1]["tests"])
        else:
            lines.append("skipped 'P02_CANDIDATE_EXE is not set: the candidate executable is not built'")
        lines.append("skipped 'P02_EXE_ARTIFACT is not set: no built executable to test'")
    if suite == "project01_ordered_units/tests":
        if native:
            lines.extend(_genuine(test_id) for test_id in run_all_checks.NATIVE_REQUIRED["A"][0]["tests"])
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


CE31 = "project02_uniform_fitting.tests.test_core.HandExamples.test_ce31_g_and_s_differ"
CE31_CAPTURE = (
    "test_ce31_g_and_s_differ "
    "(project02_uniform_fitting.tests.test_core.HandExamples.test_ce31_g_and_s_differ)\n"
    "02 CE 3.1: spans [0, 4], [4, 8], one sound [0, 3/2]: g^G = 4, g^S = 1/2. ... ok\n"
)
P01_QUESTION = (
    "project01_ordered_units.tests.test_runner_store.NativeOnedir."
    "test_the_answer_of_another_question_is_refused"
)
P01_QUESTION_CAPTURE = (
    "test_the_answer_of_another_question_is_refused "
    "(project01_ordered_units.tests.test_runner_store.NativeOnedir."
    "test_the_answer_of_another_question_is_refused)\n"
    "X-CNT's result with X-CNT-1's invocation: same program and command, another question. ... ok\n"
)
P01_LIBRARY = (
    "project01_ordered_units.tests.test_runner_store.NativeOnedirTampering."
    "test_modified_library_with_the_exe_unchanged"
)
P01_LIBRARY_CAPTURE = (
    "test_modified_library_with_the_exe_unchanged "
    "(project01_ordered_units.tests.test_runner_store.NativeOnedirTampering."
    "test_modified_library_with_the_exe_unchanged)\n"
    "E-E.2: in a folder build a bundled library can change while the .exe stays the same. ... ok\n"
)


def _original_outcome_for(output, test_id):
    """The matcher published in commit 56ad7727, kept here so the defect stays visible."""
    rows = []
    for raw in output.splitlines():
        line = raw.strip()
        match = re.search(r" \.\.\. (ok|FAIL|ERROR|skipped)\b", line)
        if match:
            rows.append((line, match.group(1)))
    outcomes = [outcome for line, outcome in rows if test_id in line]
    if "ok" in outcomes and "skipped" not in outcomes:
        return "ok"
    if "skipped" in outcomes:
        return "skipped"
    if outcomes:
        return outcomes[-1]
    return "absent"


def _multiline(test_id, docstring, status):
    method = test_id.rsplit(".", 1)[-1]
    return f"{method} ({test_id})\n{docstring} ... {status}\n"


class OutcomeMatcher(unittest.TestCase):
    def test_single_line_success_is_unchanged(self):
        text = SKELETON + "\n"
        self.assertEqual(_original_outcome_for(text, SKELETON_ID), "ok")
        self.assertEqual(run_all_checks._outcome_for(text, SKELETON_ID), "ok")

    def test_captured_docstring_lines_were_invisible_to_the_original_matcher(self):
        captured = ((CE31, CE31_CAPTURE), (P01_QUESTION, P01_QUESTION_CAPTURE), (P01_LIBRARY, P01_LIBRARY_CAPTURE))
        for test_id, text in captured:
            with self.subTest(test_id=test_id):
                self.assertEqual(_original_outcome_for(text, test_id), "absent")
                self.assertEqual(run_all_checks._outcome_for(text, test_id), "ok")

    def test_multiline_failure_and_error_are_not_passes(self):
        for status in ("FAIL", "ERROR"):
            text = _multiline(CE31, "02 CE 3.1: spans [0, 4], [4, 8], one sound [0, 3/2]: g^G = 4, g^S = 1/2.", status)
            self.assertEqual(_original_outcome_for(text, CE31), "absent")
            self.assertEqual(run_all_checks._outcome_for(text, CE31), status)

    def test_multiline_skip_stays_a_skip(self):
        text = _multiline(CE31, "02 CE 3.1: spans [0, 4], [4, 8], one sound [0, 3/2]: g^G = 4, g^S = 1/2.",
                          "skipped 'held'")
        self.assertEqual(_original_outcome_for(text, CE31), "absent")
        self.assertEqual(run_all_checks._outcome_for(text, CE31), "skipped")

    def test_a_missing_identifier_stays_absent(self):
        self.assertEqual(_original_outcome_for(CE31_CAPTURE, SKELETON_ID), "absent")
        self.assertEqual(run_all_checks._outcome_for(CE31_CAPTURE, SKELETON_ID), "absent")

    def test_truncated_output_is_not_a_pass(self):
        text = CE31_CAPTURE.splitlines()[0] + "\n"
        self.assertEqual(_original_outcome_for(text, CE31), "absent")
        self.assertEqual(run_all_checks._outcome_for(text, CE31), "absent")

    def test_a_later_success_does_not_complete_a_truncated_result(self):
        text = CE31_CAPTURE.splitlines()[0] + "\n" + SKELETON + "\n"
        skeleton = SKELETON_ID
        self.assertEqual(run_all_checks._outcome_for(text, CE31), "absent")
        self.assertEqual(run_all_checks._outcome_for(text, skeleton), "ok")

    def test_conflicting_statuses_are_not_a_pass(self):
        text = SKELETON + "\n" + SKELETON.replace(" ... ok", " ... FAIL") + "\n"
        test_id = SKELETON_ID
        self.assertEqual(_original_outcome_for(text, test_id), "ok")
        self.assertEqual(run_all_checks._outcome_for(text, test_id), "conflict")

    def test_a_longer_identifier_is_not_this_identifier(self):
        test_id = SKELETON_ID
        text = test_id + "_extra ... ok\n"
        self.assertEqual(_original_outcome_for(text, test_id), "ok")
        self.assertEqual(run_all_checks._outcome_for(text, test_id), "absent")
        text = "prefix_" + test_id + " ... ok\n"
        self.assertEqual(_original_outcome_for(text, test_id), "ok")
        self.assertEqual(run_all_checks._outcome_for(text, test_id), "absent")

    def test_multiline_results_still_enforce_mathematical_and_native_outcomes(self):
        def run_command(command):
            suite = command[command.index("-s") + 1]
            lines = []
            if suite == "project02_uniform_fitting/tests":
                for test_id in run_all_checks.CHECKPOINT_TESTS["A"]:
                    if test_id == CE31:
                        lines.append(CE31_CAPTURE.rstrip("\n"))
                    else:
                        lines.append(_genuine(test_id))
                lines.append("skipped 'P02_EXE_ARTIFACT is not set: no built executable to test'")
            if suite == "project01_ordered_units/tests":
                for test_id in run_all_checks.NATIVE_REQUIRED["A"][0]["tests"]:
                    if test_id == P01_QUESTION:
                        lines.append(P01_QUESTION_CAPTURE.rstrip("\n"))
                    elif test_id == P01_LIBRARY:
                        lines.append(P01_LIBRARY_CAPTURE.rstrip("\n"))
                    else:
                        lines.append(_genuine(test_id))
            if suite == "tools/tests":
                pass
            native = [item for item in run_all_checks.NATIVE_REQUIRED["A"] if item["env"] == "P02_CANDIDATE_EXE"][0]
            if suite == "project02_uniform_fitting/tests":
                lines.extend(_genuine(test_id) for test_id in native["tests"])
            lines.extend(("Ran 3 tests in 0.001s", "OK"))
            return SimpleNamespace(returncode=0, stdout="\n".join(lines) + "\n", stderr="")

        report = run_all_checks.execute("A", "native", run_command, root=_root_with_suites())
        self.assertTrue(report["ok"], (report["failures"], report["required_executable_skips"]))
        self.assertEqual(report["source_verification"], "passed")
        self.assertEqual(report["native_verification"], "passed")
        failed = _multiline(
            P01_QUESTION,
            "X-CNT's result with X-CNT-1's invocation: same program and command, another question.",
            "FAIL")

        def fail_native(command):
            completed = run_command(command)
            if command[command.index("-s") + 1] == "project01_ordered_units/tests":
                completed.stdout = completed.stdout.replace(P01_QUESTION_CAPTURE, failed)
            return completed

        rejected = run_all_checks.execute("A", "native", fail_native, root=_root_with_suites())
        self.assertFalse(rejected["ok"])
        self.assertEqual(rejected["native_verification"], "failed")
        self.assertTrue(any(item["test"] == P01_QUESTION and item["outcome"] == "FAIL"
                            for item in rejected["required_executable_skips"]))


class StructuralResults(unittest.TestCase):
    """A status counts only on a unittest result for that exact identifier."""

    def test_a_diagnostic_followed_by_unrelated_success_is_absent(self):
        text = f"diagnostic: examined {CE31}\nunrelated recorder finished ... ok\n"
        self.assertEqual(run_all_checks._outcome_for(text, CE31), "absent")

    def test_a_diagnostic_with_success_on_the_same_line_is_absent(self):
        text = f"diagnostic: examined {CE31} ... ok\n"
        self.assertEqual(run_all_checks._outcome_for(text, CE31), "absent")

    def test_success_with_trailing_text_is_absent(self):
        cases = {
            "unrelated trailing text": f"diagnostic: examined {CE31}\nunrelated recorder finished ... ok and then more\n",
            "header trailing text": _genuine(CE31) + " extra\n",
            "docstring trailing text": _header(CE31) + "\n02 CE 3.1: g and s differ. ... ok extra\n",
        }
        for name, text in cases.items():
            with self.subTest(name=name):
                self.assertEqual(run_all_checks._outcome_for(text, CE31), "absent")

    def test_invalid_failure_and_skipped_results_are_absent(self):
        cases = {
            "diagnostic then failure": f"diagnostic: examined {CE31}\nunrelated recorder finished ... FAIL\n",
            "diagnostic then skipped": f"diagnostic: examined {CE31}\nunrelated recorder finished ... skipped 'held'\n",
            "same line failure": f"diagnostic: examined {CE31} ... FAIL\n",
            "same line skipped": f"diagnostic: examined {CE31} ... skipped 'held'\n",
            "failure with trailing text": _genuine(CE31, "FAIL") + " extra\n",
            "skipped with trailing text": _genuine(CE31, "skipped") + " extra\n",
        }
        for name, text in cases.items():
            with self.subTest(name=name):
                self.assertEqual(run_all_checks._outcome_for(text, CE31), "absent")
        self.assertEqual(run_all_checks._outcome_for(_genuine(CE31, "skipped") + "\n", CE31), "skipped")

    def test_a_genuine_single_line_result_is_ok(self):
        self.assertEqual(run_all_checks._outcome_for(_genuine(CE31) + "\n", CE31), "ok")
        self.assertEqual(run_all_checks._outcome_for(_genuine(CE31, "FAIL") + "\n", CE31), "FAIL")
        self.assertEqual(run_all_checks._outcome_for(_genuine(CE31, "ERROR") + "\n", CE31), "ERROR")

    def test_a_genuine_docstring_result_is_ok(self):
        self.assertEqual(run_all_checks._outcome_for(CE31_CAPTURE, CE31), "ok")
        failed = _multiline(CE31, "02 CE 3.1: spans [0, 4], [4, 8], one sound [0, 3/2]: g^G = 4, g^S = 1/2.", "FAIL")
        self.assertEqual(run_all_checks._outcome_for(failed, CE31), "FAIL")

    def test_a_different_result_header_is_not_borrowed(self):
        other = "project02_uniform_fitting.tests.test_core.MasterExample.test_m_a4_skeletons"
        text = _header(CE31) + "\n" + _genuine(other) + "\n"
        self.assertEqual(run_all_checks._outcome_for(text, CE31), "absent")
        self.assertEqual(run_all_checks._outcome_for(text, other), "ok")
        text = f"diagnostic: examined {CE31}\n" + _genuine(other) + "\n"
        self.assertEqual(run_all_checks._outcome_for(text, CE31), "absent")
        self.assertEqual(run_all_checks._outcome_for(text, other), "ok")

    def test_conflicting_genuine_results_are_not_a_pass(self):
        text = _genuine(CE31) + "\n" + _genuine(CE31, "FAIL") + "\n"
        self.assertEqual(run_all_checks._outcome_for(text, CE31), "conflict")
        repeated = _genuine(CE31) + "\n" + _genuine(CE31) + "\n"
        self.assertEqual(run_all_checks._outcome_for(repeated, CE31), "ok")

    def test_similar_identifiers_are_absent(self):
        for text in (CE31 + "_extra ... ok\n", "prefix_" + CE31 + " ... ok\n", _genuine(CE31 + "_extra") + "\n"):
            with self.subTest(text=text):
                self.assertEqual(run_all_checks._outcome_for(text, CE31), "absent")

    def test_execute_rejects_a_simulated_diagnostic_pass(self):
        def run_command(command):
            suite = command[command.index("-s") + 1]
            lines = ["Ran 3 tests in 0.001s", "OK"]
            if suite == "project02_uniform_fitting/tests":
                lines = [f"diagnostic: examined {CE31}", "unrelated recorder finished ... ok"]
                for test_id in run_all_checks.CHECKPOINT_TESTS["A"]:
                    if test_id != CE31:
                        lines.append(_genuine(test_id))
                lines.extend(("Ran 6 tests in 0.001s", "OK"))
            return SimpleNamespace(returncode=0, stdout="\n".join(lines) + "\n", stderr="")

        report = run_all_checks.execute("A", "source", run_command, root=_root_with_suites())
        outcome = [item["outcome"] for item in report["mandatory_outcomes"] if item["test"] == CE31]
        self.assertEqual(outcome, ["absent"])
        others = [item for item in report["mandatory_outcomes"] if item["test"] != CE31]
        self.assertTrue(others)
        self.assertTrue(all(item["outcome"] == "ok" for item in others))
        self.assertFalse(report["ok"])
        self.assertEqual(report["source_verification"], "failed")
        self.assertTrue(any(item["kind"] == "required-test-not-passed" and item["test"] == CE31
                            for item in report["failures"]))


if __name__ == "__main__":
    unittest.main()
