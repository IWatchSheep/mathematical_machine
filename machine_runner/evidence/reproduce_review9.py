"""Reproduce ChatGPT's review-9 finding before any change: two successful runs
of the SAME component with different inputs; Run A's result object given Run
B's verified output and document is accepted for publication.

Run from the repository root:  python machine_runner/evidence/reproduce_review9.py
"""

import dataclasses
import pathlib
import sys
import tempfile

sys.path.insert(0, ".")
import machine_runner as mr  # noqa: E402
from machine_runner.tests.fixtures import ECHO, echo_input, make_artifact, make_call  # noqa: E402

with tempfile.TemporaryDirectory() as d:
    root = pathlib.Path(d)
    a = make_artifact(root)
    runner = mr.Runner(make_call(root, [a]), root, root / "runs")
    if hasattr(mr, "publish_result"):  # the API at the time of review 9
        run_a = runner.run("echo", echo_input("5/7"), input_registry=ECHO, output_registry=ECHO)
        run_b = runner.run("echo", echo_input("1/9"), input_registry=ECHO, output_registry=ECHO)
        dest = root / "answer_for_A.json"
        mr.publish_result(run_a, dest)
        before = dest.read_bytes()
        hybrid = dataclasses.replace(run_a, verified=run_b.verified, output=run_b.output)
        print("hybrid (A's record, B's verified output) reports ok:", hybrid.ok)
        try:
            mr.publish_result(hybrid, dest)
            print("publication ACCEPTED; destination now holds B's answer:",
                  dest.read_bytes() != before and b'"1/9"' in dest.read_bytes())
        except mr.RunnerError as exc:
            print("publication refused:", exc)
    else:  # after the row-and-column correction
        inv_a = runner.prepare("echo", echo_input("5/7"))
        run_a = runner.execute(inv_a, echo_input("5/7"), input_registry=ECHO, output_registry=ECHO)
        inv_b = runner.prepare("echo", echo_input("1/9"))
        run_b = runner.execute(inv_b, echo_input("1/9"), input_registry=ECHO, output_registry=ECHO)
        dest = root / "answer_for_A.json"
        runner.publish(run_a, dest, expected=inv_a)
        before = dest.read_bytes()
        hybrid = dataclasses.replace(run_a, verified=run_b.verified, output=run_b.output)
        try:
            runner.publish(hybrid, dest, expected=inv_a)
            print("publication ACCEPTED (defect still present)")
        except mr.PublicationRefused as exc:
            import csv, io
            rows = list(csv.DictReader(io.StringIO(exc.report_path.read_text(encoding="utf-8"))))
            print("publication REFUSED; mismatched columns:", [r["field"] for r in rows if r["match"] == "no"])
            print("destination still holds A's answer:", dest.read_bytes() == before)
