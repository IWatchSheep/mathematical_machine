"""Standalone demonstration of INFRA-02 machine_runner.

Run from the repository root:  python -m machine_runner.demo
Everything happens in a temporary folder that is deleted afterwards.
"""

import pathlib
import tempfile

import machine_runner as mr
from machine_exchange import sha256_hex
from machine_runner.tests.fixtures import ECHO, echo_input, make_artifact, make_call


def show(title, result):
    extra = f", findings: {[(f.kind, f.path) for f in result.findings]}" if result.findings else ""
    reason = f"\n      reason: {result.failures[0]}" if result.failures else ""
    print(f"  {title:42} status={result.status:16} exit={result.exit_code}{extra}{reason}")


def main():
    print("INFRA-02 demonstration: verified, isolated runs of approved programs\n")
    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d)
        good = make_artifact(root, "ok")
        crash = make_artifact(root, "crash", component="crasher")
        slow = make_artifact(root, "sleep", component="sleeper")
        bad = make_artifact(root, "float", component="faulty")
        call = make_call(root, [good, crash, slow, bad])
        print(f"call manifest approves {len(call.artifacts)} artifacts; its trusted digest is {call.fingerprint[:16]}...")
        runner = mr.Runner(call, root, root / "runs", timeout_seconds=3)
        def run(c, v="13/2"):
            invocation = runner.prepare(c, echo_input(v))  # the question, sealed before running
            return invocation, runner.execute(invocation, echo_input(v), input_registry=ECHO,
                                              output_registry=ECHO)

        inv_ok, ok = run("echo")
        show("approved program, valid input", ok)
        print(f"      output value {ok.output.payload['value']}, provenance {ok.output.provenance['producer']['component']} "
              f"{ok.output.provenance['producer']['artifact_version']}, own fresh folder {ok.workdir.name}")
        destination = root / "accepted_result.json"
        digest = runner.publish(ok, destination, expected=inv_ok)
        print(f"      published to accepted_result.json (sha256 {digest[:16]}...), run {inv_ok.run_id[:8]}...")

        inv_other, other = run("echo", "1/9")
        import dataclasses
        swapped = dataclasses.replace(ok, verified=other.verified, output=other.output)
        try:
            runner.publish(swapped, destination, expected=inv_ok)
        except mr.PublicationRefused as exc:
            import csv as _csv, io as _io
            rows = list(_csv.DictReader(_io.StringIO(exc.report_path.read_text(encoding="utf-8"))))
            print("  a correct answer attached to the wrong question  -> publication refused")
            print("      columns that do not match:", [r["field"] for r in rows if r["match"] == "no"])

        show("a program that crashes", run("crasher")[1])
        show("a program that hangs (3 s timeout)", run("sleeper")[1])
        inv_faulty, faulty = run("faulty")
        show("a program that writes a decimal", faulty)
        print("      CSV problem report from the runner:")
        for line in faulty.problems_csv.decode("utf-8").splitlines():
            print("        " + line)
        try:
            runner.publish(faulty, destination, expected=inv_faulty)
        except mr.RunnerError as exc:
            print(f"      publish refused: {exc}")
        print(f"      accepted result unchanged: {sha256_hex(destination.read_bytes()) == digest}")

        helper = root / good.artifact_path / "helper.py"
        helper.write_text(helper.read_text() + "# changed\n")
        show("the approved program after tampering", run("echo")[1])
        print("\n  every run left run_record.json and run_findings.csv in its own folder:")
        print("   ", sorted(p.name for p in ok.workdir.iterdir()))


if __name__ == "__main__":
    main()
