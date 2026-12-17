"""Checkpoint regression runner. README §F.2, E-11, §F.6 and §F.8 item 5.

Importing this module does not run a suite. With no ``--execute`` it prints the
plan and returns 0. ``--execute`` runs the authorized prefix in one process.

Checkpoints stay in README order. ``AUTHORIZED`` currently contains A only.
Extend it by appending the next letter, and supply that checkpoint's required
tests in the same edit. An authorized checkpoint with an empty test list is
refused, so an empty loop cannot pass.

Source mode runs the suites and reports executable skips as expected. It does
not claim native verification. A mandatory mathematical test counts only when
its verbose result is ``ok``. A skipped mandatory test is a failure, and a
suite that runs no tests is a failure. Native mode requires the mandatory
native test identifiers to have ``ok`` results. A set environment variable is
not that evidence. Historical ``P02_EXE_ARTIFACT`` is the accepted 1.0.0 gate
and is reported separately from the 1.0.1 candidate.
"""

import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

ORDER = ("A", "B", "C", "D", "E", "F")
# Extend only by appending the next letter of ORDER.
AUTHORIZED = ("A",)

SUITE_ADDED = {
    "A": (
        "machine_exchange/tests",
        "machine_runner/tests",
        "machine_sorter/tests",
        "project01_ordered_units/tests",
        "project02_uniform_fitting/tests",
    ),
    "B": (
        "project03_subdivisions_cycles/tests",
        "project04_row1_boundaries/tests",
    ),
    "C": (
        "project05_trajectories/tests",
        "project06_divisibility/tests",
    ),
    "D": (
        "project07_main_terminal_journeys/tests",
        "project08_outcomes_logic/tests",
    ),
    "E": (
        "project09_common_representations/tests",
    ),
    "F": (
        "project10_integrated_coordinator/tests",
    ),
}

# Applicable checkpoint A tests already in PROJECT-02. master_example/ is not present.
CHECKPOINT_TESTS = {
    "A": (
        "project02_uniform_fitting.tests.test_core.MasterExample.test_m_a1_to_m_a3_and_g72",
        "project02_uniform_fitting.tests.test_core.MasterExample.test_m_a3_ratios",
        "project02_uniform_fitting.tests.test_core.MasterExample.test_m_a4_skeletons",
        "project02_uniform_fitting.tests.test_core.HandExamples.test_ce31_g_and_s_differ",
        "project02_uniform_fitting.tests.test_core.NonExistence.test_n2_p02_n1_empty_and_singleton",
        "project02_uniform_fitting.tests.test_core.Errors.test_p02_e3_floats_and_other_inexact_types",
    ),
    "B": (),
    "C": (),
    "D": (),
    "E": (),
    "F": (),
}

def _ids(prefix, methods):
    return tuple(f"{prefix}.{method}" for method in methods)


_P01_NATIVE = _ids(
    "project01_ordered_units.tests.test_runner_store.NativeOnedir",
    ("test_every_example_runs_ok_with_the_expected_result",
     "test_request_invocation_and_provenance_agree",
     "test_store_then_load_the_real_results",
     "test_a_result_is_stored_once",
     "test_the_answer_of_another_question_is_refused",
     "test_a_request_sent_to_the_wrong_command_is_rejected",
     "test_a_mathematically_invalid_request_is_rejected_by_the_program",
     "test_a_malformed_request_is_never_executed"))
_P01_NATIVE_FAULTS = _ids(
    "project01_ordered_units.tests.test_runner_store.NativeOnedirTampering",
    ("test_intact_artifact_runs", "test_modified_file",
     "test_modified_library_with_the_exe_unchanged", "test_missing_file",
     "test_unexpected_file", "test_altered_manifest"))
_P02_NATIVE = _ids(
    "tools.candidate_executable_tests.P02Behavior",
    ("test_master_requests_match_the_stored_payloads",
     "test_two_fixture_documents_on_one_row_are_refused"))
_P02_NATIVE_FAULTS = _ids(
    "tools.candidate_executable_tests.P02Faults",
    ("test_a_modified_file_is_refused_before_execution",
     "test_a_missing_executable_is_refused_before_execution",
     "test_an_unexpected_file_is_refused_before_execution",
     "test_an_altered_manifest_is_refused_before_execution",
     "test_an_incompatible_schema_version_is_not_executed",
     "test_a_stale_output_file_is_not_read",
     "test_malformed_output_is_not_trusted",
     "test_a_timeout_trusts_no_output",
     "test_abnormal_termination_trusts_no_output"))
NATIVE_REQUIRED = {
    "A": (
        {"env": "P01_EXE_ARTIFACT", "role": "accepted PROJECT-01 onedir",
         "tests": _P01_NATIVE + _P01_NATIVE_FAULTS},
        {"env": "P02_CANDIDATE_EXE", "role": "PROJECT-02 1.0.1 candidate",
         "tests": _P02_NATIVE + _P02_NATIVE_FAULTS},
    ),
}
# Accepted 1.0.0. A skip here is reported and is not a 1.0.1 native pass or failure.
HISTORICAL_NATIVE = {"A": ("P02_EXE_ARTIFACT",)}


def authorized_prefix(through, authorized=None, tests=None):
    """Checkpoints A..through, once each earlier checkpoint is authorized and has tests."""
    if through not in ORDER:
        raise SystemExit(f"unknown checkpoint {through}")
    allowed = AUTHORIZED if authorized is None else authorized
    required = CHECKPOINT_TESTS if tests is None else tests
    prefix = ORDER[:ORDER.index(through) + 1]
    refused = [name for name in prefix if name not in allowed]
    if refused:
        raise SystemExit("refused: checkpoints " + ", ".join(refused)
                         + " are not authorized; extend AUTHORIZED in README order")
    for name in prefix:
        if not required[name]:
            raise SystemExit(f"refused: checkpoint {name} has no required tests; "
                             "an empty list is not a pass")
    return prefix


def suites_for(prefix):
    rows = []
    for name in prefix:
        rows.extend(SUITE_ADDED[name])
    return tuple(rows)


def command_for(suite, root=ROOT):
    return [sys.executable, "-B", "-m", "unittest", "discover", "-s", suite, "-t", str(root), "-v"]


def plan(through="A", mode="source"):
    prefix = authorized_prefix(through)
    return {
        "through": through,
        "mode": mode,
        "execute": False,
        "checkpoints": list(prefix),
        "suites": list(suites_for(prefix)),
        "required_tests": [test for name in prefix for test in CHECKPOINT_TESTS[name]],
        "native_required": [item["env"] for name in prefix for item in NATIVE_REQUIRED.get(name, ())],
        "historical_native_reported": [env for name in prefix for env in HISTORICAL_NATIVE.get(name, ())],
        "source_verification": "planned",
        "native_verification": "not-run",
        "coverage": "source-only" if mode == "source" else "native",
    }


def environment_material():
    """Implementation, Python version, system and machine. The interpreter path is excluded."""
    implementation = hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    return "\n".join((implementation, platform.python_version(), platform.system(), platform.machine()))


def environment_fingerprint():
    return hashlib.sha256(environment_material().encode("utf-8")).hexdigest()


def report_fingerprint(report):
    body = {key: value for key, value in report.items() if key != "result_fingerprint"}
    payload = json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _counts(output):
    ran = re.search(r"(?m)^Ran (\d+) test", output)
    skipped = re.search(r"skipped=(\d+)", output)
    failures = re.search(r"failures=(\d+)", output)
    errors = re.search(r"errors=(\d+)", output)
    return {
        "tests": int(ran.group(1)) if ran else None,
        "skipped": int(skipped.group(1)) if skipped else 0,
        "failures": int(failures.group(1)) if failures else 0,
        "errors": int(errors.group(1)) if errors else 0,
    }


def _skip_lines(output):
    lines = []
    for line in output.splitlines():
        if "skipped=" in line:
            continue
        if "skipped" in line.lower():
            lines.append(line.strip())
    return lines


_ANSI = re.compile(r"\x1b\[[0-9;]*m")
_RESULT_HEADER = re.compile(r"^(?:test_\w+ \(|[\w.]+\.test_\w+(?: \.\.\. |$))")
_SKIPPED_STATUS = re.compile(r"\.\.\. skipped (['\"]).*\1\Z")


def _normalize_output(output):
    text = _ANSI.sub("", output.replace("\r\n", "\n").replace("\r", "\n"))
    return text


def _result_header(test_id):
    """Unittest's ``method (identifier)`` label. The method is the final component."""
    return f"{test_id.rsplit('.', 1)[-1]} ({test_id})"


def _terminal_status(line):
    """A status unittest prints at the end of a result line, with nothing after it."""
    if line.endswith(" ... ok"):
        return "ok"
    if line.endswith(" ... FAIL"):
        return "FAIL"
    if line.endswith(" ... ERROR"):
        return "ERROR"
    skipped = line.rfind(" ... skipped ")
    if skipped != -1 and _SKIPPED_STATUS.fullmatch(line[skipped + 1:]):
        return "skipped"
    return None


def _immediate_status(rest):
    """Status written immediately after a result header, not later in the line."""
    if rest in ("... ok", "... FAIL", "... ERROR"):
        return rest[4:]
    if _SKIPPED_STATUS.fullmatch(rest):
        return "skipped"
    return None


def _outcome_for(output, test_id):
    """Outcome of one mandatory identifier.

    A status counts only on a unittest result for this exact identifier.
    Without a docstring the result is ``method (identifier) ... status``.
    With a docstring, that header is alone on the first line and the status
    ends the docstring line. A following result header belongs to its own
    test. Text after a status is not a result. Distinct statuses for one
    identifier conflict and are not a pass.
    """
    lines = [line.strip() for line in _normalize_output(output).splitlines()]
    header = _result_header(test_id)
    found = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if line == header:
            if index + 1 < len(lines):
                nxt = lines[index + 1]
                status = None if _RESULT_HEADER.match(nxt) else _terminal_status(nxt)
                if status is not None:
                    found.append(status)
                    index += 2
                    continue
            index += 1
            continue
        if line.startswith(header + " "):
            status = _immediate_status(line[len(header) + 1:])
            if status is not None:
                found.append(status)
        index += 1
    distinct = list(dict.fromkeys(found))
    if not distinct:
        return "absent"
    if len(distinct) > 1:
        return "conflict"
    return distinct[0]


def _tests_for_suite(prefix, suite):
    stem = suite.replace("/", ".")
    names = []
    for checkpoint in prefix:
        for test_id in CHECKPOINT_TESTS[checkpoint]:
            if test_id.startswith(stem + "."):
                names.append(test_id)
    return names


def _subprocess_run(command):
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(command, cwd=ROOT, capture_output=True, text=True, env=env)


def execute(through, mode, run_command, root=None):
    """Run the authorized prefix. ``run_command`` performs each unittest command."""
    if mode not in ("source", "native"):
        raise SystemExit(f"unknown mode {mode}")
    prefix = authorized_prefix(through)
    root = ROOT if root is None else Path(root)
    suites = []
    failures = []
    commands = []
    expected_skips = []
    skip_lines = []
    mandatory_outcomes = []
    combined = []
    for suite in suites_for(prefix):
        directory = root / suite
        if not directory.is_dir():
            failures.append({"suite": suite, "kind": "missing"})
            suites.append({"suite": suite, "status": "missing", "returncode": None,
                           "tests": None, "skipped": 0, "failures": 0, "errors": 0})
            continue
        command = command_for(suite, root)
        commands.append(command)
        completed = run_command(command)
        output = (completed.stdout or "") + (completed.stderr or "")
        combined.append(output)
        counts = _counts(output)
        found = _skip_lines(output)
        skip_lines.extend(found)
        for test_id in _tests_for_suite(prefix, suite):
            outcome = _outcome_for(output, test_id)
            mandatory_outcomes.append({"test": test_id, "outcome": outcome})
            if outcome == "skipped":
                failures.append({"suite": suite, "kind": "required-test-skipped", "test": test_id})
            elif outcome != "ok":
                failures.append({"suite": suite, "kind": "required-test-not-passed", "test": test_id})
        status = "passed"
        if counts["tests"] in (None, 0):
            status = "failed"
            failures.append({"suite": suite, "kind": "empty"})
        if completed.returncode != 0:
            status = "failed"
            failures.append({"suite": suite, "kind": "failed", "returncode": completed.returncode})
        suites.append({"suite": suite, "status": status, "returncode": completed.returncode, **counts})
    text = "\n".join(combined)
    historical = []
    for checkpoint in prefix:
        for env in HISTORICAL_NATIVE.get(checkpoint, ()):
            for line in skip_lines:
                if f"{env} is not set" in line:
                    historical.append({"env": env, "line": line, "historical": True})
    ordinary = []
    for line in skip_lines:
        if any(item["line"] == line for item in historical):
            continue
        ordinary.append({"line": line, "historical": False})
    expected_skips.extend(historical)
    required_executable_skips = []
    if mode == "native":
        for checkpoint in prefix:
            for item in NATIVE_REQUIRED.get(checkpoint, ()):
                for test_id in item["tests"]:
                    outcome = _outcome_for(text, test_id)
                    mandatory_outcomes.append({"test": test_id, "outcome": outcome, "env": item["env"]})
                    if outcome != "ok":
                        required_executable_skips.append({
                            "env": item["env"], "role": item["role"], "test": test_id,
                            "outcome": outcome,
                            "reason": "required native test has no successful outcome"})
    else:
        expected_skips.extend(ordinary)
    blocking = {"missing", "failed", "empty", "required-test-skipped", "required-test-not-passed"}
    source_ok = not any(item["kind"] in blocking for item in failures)
    if mode == "source":
        native_verification = "not-run"
        coverage = "source-only"
        ok = source_ok
    else:
        native_verification = "passed" if source_ok and not required_executable_skips else "failed"
        coverage = "native"
        ok = source_ok and native_verification == "passed"
    counted = [row["tests"] for row in suites if isinstance(row["tests"], int)]
    report = {
        "through": through,
        "mode": mode,
        "coverage": coverage,
        "source_verification": "passed" if source_ok else "failed",
        "native_verification": native_verification,
        "checkpoints": list(prefix),
        "commands": commands,
        "suites": suites,
        "tests": sum(counted) if counted else 0,
        "skipped": sum(row["skipped"] for row in suites),
        "count_note": "unittest discovery totals; a module imported by another test module can be counted twice",
        "failures": failures,
        "mandatory_outcomes": mandatory_outcomes,
        "expected_skips": expected_skips,
        "required_executable_skips": required_executable_skips,
        "interpreter": {"version": sys.version, "executable": sys.executable},
        "environment": {"python": platform.python_version(), "system": platform.system(),
                        "machine": platform.machine()},
        "environment_fingerprint": environment_fingerprint(),
        "ok": ok,
    }
    report["result_fingerprint"] = report_fingerprint(report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--through", default="A")
    parser.add_argument("--mode", choices=("source", "native"), default="source")
    args = parser.parse_args(argv)
    if not args.execute:
        print(json.dumps(plan(args.through, args.mode), indent=1))
        return 0
    report = execute(args.through, args.mode, _subprocess_run)
    print(json.dumps(report, indent=1))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
