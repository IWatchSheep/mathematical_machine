"""Regression tests for ChatGPT's review-8 findings (INFRA-02).

R1 links in the original artifact/manifest paths; R2 verified-output
identity; R3 safe temporary files; plus the targeted reliability checks.
Junction tests run on Windows; symbolic-link tests run where the account
may create links (skipped otherwise, with the reason).
"""

import dataclasses
import os
import pathlib
import shutil
import sys
import unittest
from unittest import mock

from machine_exchange import sha256_hex

import machine_runner as mr
import machine_runner.runner as runner_module
from machine_runner.tests.fixtures import ECHO, echo_input, make_artifact, make_call
from machine_runner.tests.test_runner import _TempCase

try:
    import _winapi
except ImportError:
    _winapi = None


def junction(target, link):
    if _winapi is None:
        raise unittest.SkipTest("junctions are a Windows feature")
    _winapi.CreateJunction(str(target), str(link))


def symlink(target, link, is_dir=False):
    try:
        os.symlink(target, link, target_is_directory=is_dir)
    except (OSError, NotImplementedError):
        raise unittest.SkipTest("this account cannot create symbolic links")


def move_away(path, new):
    shutil.copytree(path, new) if path.is_dir() else shutil.copy2(path, new)
    shutil.rmtree(path) if path.is_dir() else path.unlink()


# ----------------------------------------------------------------- R1

class R1LinkedPaths(_TempCase):
    def findings(self, approved):
        return [(f.kind, f.path) for f in mr.verify_artifact(approved, self.root)[0]]

    def test_artifact_folder_replaced_by_a_junction(self):
        a = make_artifact(self.root)
        folder = self.root / a.artifact_path
        move_away(folder, self.root / "copy")
        junction(self.root / "copy", folder)
        self.assertEqual(self.findings(a), [(mr.LINKED_PATH, a.artifact_path)])
        result, _ = self.run_echo(approved=a)
        self.assertEqual((result.status, result.exit_code), (mr.REFUSED, None))

    def test_intermediate_folder_is_a_junction(self):
        a = make_artifact(self.root)
        parent = self.root / "dist" / "echo"
        move_away(parent, self.root / "elsewhere")
        junction(self.root / "elsewhere", parent)
        kinds = self.findings(a)
        self.assertEqual(kinds, [(mr.LINKED_PATH, "dist/echo")])  # the manifest path is checked first

    def test_junction_inside_the_artifact(self):
        a = make_artifact(self.root)
        (self.root / "outside").mkdir()
        junction(self.root / "outside", self.root / a.artifact_path / "sub")
        self.assertEqual(self.findings(a)[0][0], mr.UNSAFE_ENTRY)

    def test_artifact_folder_replaced_by_a_symbolic_link(self):  # ChatGPT's case
        a = make_artifact(self.root)
        folder = self.root / a.artifact_path
        move_away(folder, self.root / "copy")
        symlink(self.root / "copy", folder, is_dir=True)
        self.assertEqual(self.findings(a), [(mr.LINKED_PATH, a.artifact_path)])

    def test_artifact_manifest_replaced_by_a_symbolic_link(self):  # ChatGPT's case
        a = make_artifact(self.root)
        manifest = self.root / a.manifest_path
        move_away(manifest, self.root / "manifest_copy.json")
        symlink(self.root / "manifest_copy.json", manifest)
        self.assertEqual(self.findings(a), [(mr.LINKED_PATH, a.manifest_path)])

    def test_find_link_on_plain_paths(self):
        a = make_artifact(self.root)
        self.assertIsNone(mr.find_link(self.root, a.artifact_path))
        self.assertIsNone(mr.find_link(self.root, "does/not/exist"))
        self.assertFalse(mr.is_link_like(self.root / a.manifest_path))


# ----------------------------------------------------------------- R2

class R2VerifiedIdentity(_TempCase):
    def setUp(self):
        super().setUp()
        self.approved = make_artifact(self.root)
        self.runner_obj = self.runner(self.approved)
        self.inv, self.ok = self.prepared(self.runner_obj, "echo", "5/7")
        self.dest = self.root / "accepted.json"
        self.runner_obj.publish(self.ok, self.dest, expected=self.inv)
        self.accepted = self.dest.read_bytes()

    def assertRefusedAndUnchanged(self, result, expected=None):
        self.assertRaises(mr.RunnerError, self.runner_obj.publish, result, self.dest,
                          expected=self.inv if expected is None else expected)
        self.assertEqual(self.dest.read_bytes(), self.accepted)
        self.assertEqual([p.name for p in self.root.iterdir() if p.name.endswith(".tmp")], [])

    def test_results_cannot_be_assigned(self):
        for name, value in (("output_bytes", b"x"), ("status", mr.OK), ("verified", None),
                            ("output", None), ("raw_output", b"x"), ("run_id", "x")):
            with self.subTest(field=name):
                with self.assertRaises((dataclasses.FrozenInstanceError, AttributeError)):
                    setattr(self.ok, name, value)

    def test_forged_verified_output(self):
        bad = b"not json at all"
        row = dataclasses.replace(self.ok.verified.row, output_sha256=sha256_hex(bad))  # seal now wrong
        forged = mr.VerifiedOutput(bad, row)
        self.assertFalse(forged.intact())
        self.assertRefusedAndUnchanged(dataclasses.replace(self.ok, verified=forged))

    def test_bytes_forced_into_a_verified_output(self):
        v = dataclasses.replace(self.ok.verified)
        object.__setattr__(v, "data", b"tampered")  # deliberately bypassing frozen
        tampered = dataclasses.replace(self.ok, verified=v)
        self.assertFalse(tampered.ok)
        self.assertRefusedAndUnchanged(tampered)

    def test_status_relabelled_as_ok(self):
        relabelled = mr.RunResult(mr.OK, "echo", "1.0.0", "1.0.0", self.root)  # "ok" with no verified output
        self.assertFalse(relabelled.ok)
        self.assertRefusedAndUnchanged(relabelled)

    def test_status_layer_alone(self):
        # Valid verified bytes but a non-ok status: only the status check refuses this.
        for status in (mr.CRASH, mr.RECORD_FAILED, mr.ARTIFACT_CHANGED):
            with self.subTest(status=status):
                self.assertRefusedAndUnchanged(dataclasses.replace(self.ok, status=status))

    def test_mismatched_producer_or_document(self):
        self.assertRefusedAndUnchanged(dataclasses.replace(self.ok, component="other"))
        self.assertRefusedAndUnchanged(dataclasses.replace(self.ok, artifact_version="9.9.9"))
        self.assertRefusedAndUnchanged(dataclasses.replace(self.ok, output=None))

    def test_verified_output_of_another_runner_is_refused(self):
        other_root = self.root / "second"
        other_root.mkdir()
        b = make_artifact(other_root, "ok", component="second")
        from machine_runner.tests.fixtures import make_call
        other = mr.Runner(make_call(other_root, [b]), other_root, other_root / "runs")
        inv_b, r = self.prepared(other, "second", "1/9")
        self.assertTrue(r.ok)
        self.assertRefusedAndUnchanged(dataclasses.replace(self.ok, verified=r.verified))
        self.assertRefusedAndUnchanged(r, expected=inv_b)  # sealed by a different runner's ledger

    def test_a_failed_run_carries_no_verified_output(self):
        self.fresh()
        failed, _ = self.run_echo("float")
        self.assertIsNone(failed.verified)
        self.assertIsNone(failed.output_bytes)
        self.assertIsNotNone(failed.raw_output)  # kept as evidence, clearly unverified


# ----------------------------------------------------------------- R3

class R3TemporaryFiles(_TempCase):
    def setUp(self):
        super().setUp()
        self.runner_obj = self.runner(make_artifact(self.root))
        self.inv, self.ok = self.prepared(self.runner_obj)
        self.dest = self.root / "accepted.json"
        self.dest.write_bytes(b"PREVIOUS ACCEPTED RESULT")

    def publish(self, destination=None):
        return self.runner_obj.publish(self.ok, destination or self.dest, expected=self.inv)

    def leftovers(self):
        return sorted(p.name for p in self.root.iterdir() if p.name.endswith(".tmp"))

    def test_predictable_temporary_name_is_not_used(self):
        bystander = self.root / "accepted.json.tmp"
        bystander.write_bytes(b"UNRELATED")
        self.publish()
        self.assertEqual(bystander.read_bytes(), b"UNRELATED")
        self.assertEqual(self.dest.read_bytes(), self.ok.output_bytes)

    def test_symbolic_link_at_the_old_temporary_name(self):  # ChatGPT's case
        unrelated = self.root / "unrelated.txt"
        unrelated.write_bytes(b"UNRELATED")
        symlink(unrelated, self.root / "accepted.json.tmp")
        self.publish()
        self.assertEqual(unrelated.read_bytes(), b"UNRELATED")
        self.assertFalse(mr.is_link_like(self.dest))
        self.assertEqual(self.dest.read_bytes(), self.ok.output_bytes)

    def test_failure_before_replacement_keeps_the_destination(self):
        real_replace = os.replace

        def replace_failing_for_destination(src, dst):
            if pathlib.Path(dst) == self.dest:
                raise OSError("injected replace failure")
            return real_replace(src, dst)

        def fsync_failing(fd):
            raise OSError("injected fsync failure")

        for name, patch in (("os.replace", replace_failing_for_destination), ("os.fsync", fsync_failing)):
            with self.subTest(failing=name):
                with mock.patch(f"machine_runner.runner.{name}", patch):
                    self.assertRaises(OSError, self.publish)
                self.assertEqual(self.dest.read_bytes(), b"PREVIOUS ACCEPTED RESULT")
                self.assertEqual(self.leftovers(), [])

    def test_destination_that_is_a_folder(self):
        folder = self.root / "folder_dest"
        folder.mkdir()
        self.assertRaises(OSError, self.publish, folder)
        self.assertTrue(folder.is_dir())
        self.assertEqual(self.leftovers(), [])


# ----------------------------------------------------------------- additional checks

class AdditionalReliability(_TempCase):
    def test_unreadable_folder_is_a_finding(self):
        a = make_artifact(self.root)
        real_walk = os.walk

        def failing_walk(top, *args, onerror=None, **kw):
            for item in real_walk(top, *args, **kw):
                yield item
            if onerror:
                onerror(PermissionError(13, "Permission denied", str(pathlib.Path(top) / "locked")))
        with mock.patch("machine_runner.manifest.os.walk", failing_walk):
            findings, _ = mr.verify_artifact(a, self.root)
            result, _ = self.run_echo(approved=a)
        self.assertEqual([f.kind for f in findings], [mr.READ_ERROR])
        self.assertEqual(result.status, mr.REFUSED)

    def test_hash_error_is_a_finding(self):
        a = make_artifact(self.root)
        with mock.patch("machine_runner.integrity.sha256_file", side_effect=PermissionError(13, "Permission denied")):
            findings, _ = mr.verify_artifact(a, self.root)
        self.assertEqual({f.kind for f in findings}, {mr.READ_ERROR})
        self.assertIn("Permission denied", findings[0].detail)

    def test_output_must_be_a_regular_file(self):
        result, _ = self.run_echo("output_dir")
        self.assertEqual(result.status, mr.INVALID_OUTPUT)
        self.assertIn("not a regular file", result.failures[0])

    def test_timeout_values(self):
        a = make_artifact(self.root)
        from machine_runner.tests.fixtures import make_call
        call = make_call(self.root, [a])
        for bad in (0, -1, float("nan"), float("inf"), True, "5", None):
            with self.subTest(timeout=bad):
                self.assertRaises(mr.RunnerError, mr.Runner, call, self.root, self.root / "runs", bad)
        runner = mr.Runner(call, self.root, self.root / "runs", 30)
        for bad in (0, -2.5, float("nan")):
            with self.subTest(per_run=bad):  # an explicit 0 is an error, never "use the default"
                self.assertRaises(mr.RunnerError, runner.run, "echo", echo_input(),
                                  input_registry=ECHO, output_registry=ECHO, timeout_seconds=bad)
        self.assertTrue(runner.run("echo", echo_input(), input_registry=ECHO, output_registry=ECHO,
                                   timeout_seconds=20.5).ok)

    def test_child_csv_is_kept_apart_from_runner_reports(self):
        result, _ = self.run_echo("reject")
        self.assertIsNotNone(result.child_problems_csv)
        self.assertIsNone(result.problems_csv)
        findings_csv = (result.workdir / "run_findings.csv").read_text(encoding="utf-8")
        self.assertIn("NOT validated by the runner", findings_csv)
        self.assertFalse((result.workdir / "runner.problems.csv").exists())
        from machine_exchange import decode_document
        record = decode_document((result.workdir / "run_record.json").read_bytes(), mr.RUN_REGISTRY).payload
        self.assertEqual(record["child_problems_csv_sha256"], sha256_hex(result.child_problems_csv))

    def test_record_failure_is_never_publishable(self):
        real = runner_module._atomic_write

        def failing(path, data):
            if pathlib.Path(path).name == "run_record.json":
                raise OSError(28, "No space left on device (injected)")
            return real(path, data)
        a = make_artifact(self.root)
        with mock.patch("machine_runner.runner._atomic_write", failing):
            result, _ = self.run_echo(approved=a)
        self.assertEqual(result.status, mr.RECORD_FAILED)
        self.assertFalse(result.ok)
        self.assertIsNone(result.verified)
        # publication needs the invocation; with the runner's own invocation it is still refused
        runner = mr.Runner(make_call(self.root, [a], name="call2.json"), self.root, self.root / "runs")
        self.assertRaises(mr.RunnerError, runner.publish, result, self.root / "dest.json",
                          expected=runner.prepare("echo", echo_input()))
        self.assertFalse((self.root / "dest.json").exists())

    def test_ordinary_runner_error_is_recorded_not_raised(self):
        a = make_artifact(self.root)
        with mock.patch("machine_runner.runner.verify_artifact", side_effect=OSError(5, "I/O error (injected)")):
            result, _ = self.run_echo(approved=a)
        self.assertEqual(result.status, mr.RUNNER_ERROR)
        self.assertFalse(result.ok)
        self.assertIn("I/O error", result.failures[0])
        self.assertTrue((result.workdir / "run_record.json").is_file())


if __name__ == "__main__":
    unittest.main()
