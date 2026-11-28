"""Reproduce ChatGPT's review-8 findings R1-R3 on Windows, before any change.

R1 uses a Windows junction (no special privilege needed) instead of a
symbolic link. Run from the repository root:
    python machine_runner/evidence/reproduce_review8.py
"""

import pathlib
import shutil
import sys
import tempfile

sys.path.insert(0, ".")
import machine_runner as mr  # noqa: E402
from machine_runner.tests.fixtures import ECHO, echo_input, make_artifact, make_call  # noqa: E402

try:
    import _winapi
except ImportError:
    _winapi = None


def r1_junction_artifact_folder():
    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d)
        a = make_artifact(root)
        real = root / a.artifact_path
        moved = root / "elsewhere_copy"
        shutil.copytree(real, moved)
        shutil.rmtree(real)
        _winapi.CreateJunction(str(moved), str(real))
        findings, _ = mr.verify_artifact(a, root)
        print(f"R1 artifact folder replaced by a junction -> findings {[(f.kind, f.path) for f in findings]}")


def r2_mutable_result():
    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d)
        a = make_artifact(root)
        runner = mr.Runner(make_call(root, [a]), root, root / "runs")
        inv = runner.prepare("echo", echo_input())
        result = runner.execute(inv, echo_input(), input_registry=ECHO, output_registry=ECHO)
        dest = root / "accepted.json"
        runner.publish(result, dest, expected=inv)
        try:
            result.output_bytes = b"not json at all"
        except Exception as exc:
            print(f"R2 changing output_bytes after success -> refused at assignment: {type(exc).__name__}")
            return
        try:
            runner.publish(result, dest, expected=inv)
            print(f"R2 changed output_bytes after success -> published: {dest.read_bytes()!r}")
        except Exception as exc:
            print(f"R2 changed output_bytes after success -> refused: {exc}")


def r3_predictable_temporary_name():
    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d)
        a = make_artifact(root)
        runner = mr.Runner(make_call(root, [a]), root, root / "runs")
        inv = runner.prepare("echo", echo_input())
        result = runner.execute(inv, echo_input(), input_registry=ECHO, output_registry=ECHO)
        dest = root / "accepted.json"
        bystander = root / "accepted.json.tmp"  # an unrelated file that happens to have that name
        bystander.write_bytes(b"UNRELATED FILE")
        runner.publish(result, dest, expected=inv)
        print(f"R3 unrelated 'accepted.json.tmp' after publishing -> "
              f"{'still present' if bystander.exists() else 'GONE (consumed by the publish)'}")


if __name__ == "__main__":
    if _winapi is not None:
        r1_junction_artifact_folder()
    else:
        print("R1 (junction) not reproducible here: not Windows")
    r2_mutable_result()
    r3_predictable_temporary_name()
