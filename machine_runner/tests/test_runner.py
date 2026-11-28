"""Tests for INFRA-02 machine_runner, one class per development stage.

Every test builds its own artifacts with small controlled programs in a
temporary directory (tests/fixtures.py); no real executable is involved.
"""

import csv
import io
import os
import pathlib
import tempfile
import unittest

from machine_exchange import decode_document, sha256_hex

import machine_runner as mr
from machine_runner.tests.fixtures import ECHO, echo_input, make_artifact, make_call


class _TempCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def fresh(self):
        """Start again in a new, empty temporary directory."""
        self._tmp.cleanup()
        self._tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._tmp.name)

    def runner(self, *approved, timeout=30):
        return mr.Runner(make_call(self.root, approved), self.root, self.root / "runs", timeout)

    @staticmethod
    def prepared(runner, component="echo", value="3/2"):
        """prepare() + execute(); returns (invocation, result). Keep the invocation to publish."""
        data = echo_input(value)
        invocation = runner.prepare(component, data)
        return invocation, runner.execute(invocation, data, input_registry=ECHO, output_registry=ECHO)

    def run_echo(self, behaviour="ok", value="3/2", timeout=30, approved=None):
        approved = approved or make_artifact(self.root, behaviour)
        result = self.runner(approved, timeout=timeout).run(
            "echo", echo_input(value), input_registry=ECHO, output_registry=ECHO)
        return result, approved


# ----------------------------------------------------------------- stage 1

class Stage1Manifests(_TempCase):
    def test_safe_relative_paths(self):
        for good in ("a", "a/b.txt", "_internal/python315.dll", "x-1.2/y_z"):
            self.assertEqual(mr.check_relative_path(good), good)
        for bad in ("", "/abs", "a/../b", "..", "./a", "a//b", "a\\b", "C:/x", "c:x", "a/b/",
                    "a\x00b", "a\nb", "con", "dir/NUL.txt", " a", "a ", "a.", "a/*", 'a"b', 5):
            with self.subTest(path=bad):
                self.assertRaises(mr.ManifestError, mr.check_relative_path, bad)

    def test_artifact_manifest_lists_every_file_and_round_trips(self):
        a = make_artifact(self.root)
        data = (self.root / a.manifest_path).read_bytes()
        m = mr.parse_artifact_manifest(data)
        self.assertEqual([f["path"] for f in m["files"]], ["helper.py", "prog.py"])
        prog = self.root / a.artifact_path / "prog.py"
        self.assertEqual(m["files"][1]["sha256"], sha256_hex(prog.read_bytes()))
        self.assertEqual(m["files"][1]["size"], prog.stat().st_size)
        self.assertEqual((m["entry"], m["launcher"]), ("prog.py", "python"))
        self.assertEqual(m["bundled"], [{"type": "BundledComponent", "component": "helper", "version": "test"}])

    def test_manifest_is_not_inside_its_artifact(self):
        a = make_artifact(self.root)
        self.assertNotIn("manifest.json", mr.list_artifact_files(self.root / a.artifact_path))

    def test_call_manifest_needs_the_trusted_digest(self):
        a = make_artifact(self.root)
        data = mr.build_call_manifest("tests", "1.0.0", [a])
        path = self.root / "call.json"
        path.write_bytes(data)
        call = mr.load_call_manifest(path, sha256_hex(data))
        self.assertEqual(call.approved("echo"), a)
        self.assertEqual(call.fingerprint, sha256_hex(data))
        self.assertRaises(mr.ManifestError, mr.load_call_manifest, path, "0" * 64)
        self.assertRaises(mr.ManifestError, mr.load_call_manifest, path, "not-a-digest")
        self.assertRaises(mr.ManifestError, call.approved, "other")
        path.write_bytes(data.replace(b'"1.0.0"', b'"1.0.1"', 1))  # tampered copy
        self.assertRaises(mr.ManifestError, mr.load_call_manifest, path, sha256_hex(data))

    def test_call_manifest_rules(self):
        a = make_artifact(self.root)
        bad = [
            mr.ApprovedArtifact("echo", "1.0.0", "1.0", a.manifest_path, a.artifact_path, a.manifest_sha256),
            mr.ApprovedArtifact("echo", "1.0.0", "1.0.0", "../x", a.artifact_path, a.manifest_sha256),
            mr.ApprovedArtifact("echo", "1.0.0", "1.0.0", a.manifest_path, "/abs", a.manifest_sha256),
            mr.ApprovedArtifact("echo", "1.0.0", "1.0.0", a.manifest_path, a.artifact_path, "abc"),
        ]
        for item in bad:
            with self.subTest(item=item):
                self.assertRaises(mr.ManifestError, mr.build_call_manifest, "t", "1.0.0", [item])
        self.assertRaises(mr.ManifestError, mr.build_call_manifest, "t", "1.0.0", [a, a])  # twice

    def test_artifact_manifest_rules(self):
        a = make_artifact(self.root)
        data = (self.root / a.manifest_path).read_bytes()
        for old, new in [(b'"entry":"prog.py"', b'"entry":"missing.py"'),
                         (b'"launcher":"python"', b'"launcher":"shell"'),
                         (b'"path":"helper.py"', b'"path":"../helper.py"'),
                         (b'"path":"helper.py"', b'"path":"PROG.PY"')]:
            with self.subTest(change=new):
                self.assertRaises(mr.ManifestError, mr.parse_artifact_manifest, data.replace(old, new))
        self.assertRaises(mr.ManifestError, mr.parse_artifact_manifest, data + b" ")  # not canonical


# ----------------------------------------------------------------- stage 2

class Stage2Integrity(_TempCase):
    def kinds(self, approved):
        findings, _ = mr.verify_artifact(approved, self.root)
        return [(f.kind, f.path) for f in findings]

    def test_intact(self):
        self.assertEqual(self.kinds(make_artifact(self.root)), [])

    def test_modified_same_size_and_different_size(self):
        a = make_artifact(self.root)
        helper = self.root / a.artifact_path / "helper.py"
        text = helper.read_bytes()
        helper.write_bytes(text.replace(b"value", b"VALUE"))  # same size
        self.assertEqual(self.kinds(a), [(mr.MODIFIED_FILE, "helper.py")])
        helper.write_bytes(text + b"#")
        self.assertEqual(self.kinds(a), [(mr.MODIFIED_FILE, "helper.py")])

    def test_missing_dependency_and_unexpected_files(self):
        a = make_artifact(self.root)
        folder = self.root / a.artifact_path
        (folder / "helper.py").unlink()
        (folder / "sub").mkdir()
        (folder / "sub" / "extra.dll").write_bytes(b"x")
        self.assertEqual(self.kinds(a), [(mr.MISSING_FILE, "helper.py"), (mr.UNEXPECTED_FILE, "sub/extra.dll")])

    def test_manifest_digest_identity_and_folder(self):
        a = make_artifact(self.root)
        manifest = self.root / a.manifest_path
        manifest.write_bytes(manifest.read_bytes().replace(b'"size":', b'"size": ', 1))
        self.assertEqual(self.kinds(a)[0][0], mr.MANIFEST_DIGEST_MISMATCH)
        b = make_artifact(self.root, component="other", version="2.0.0", manifest_version="2.0.1")
        self.assertEqual(self.kinds(b), [(mr.IDENTITY_MISMATCH, b.manifest_path)])
        c = make_artifact(self.root, component="third")
        import shutil
        shutil.rmtree(self.root / c.artifact_path)
        self.assertEqual(self.kinds(c), [(mr.FOLDER_MISSING, c.artifact_path)])
        (self.root / c.manifest_path).unlink()
        self.assertEqual(self.kinds(c)[0][0], mr.MANIFEST_MISSING)

    def test_digest_matching_but_invalid_manifest(self):
        a = make_artifact(self.root)
        manifest = self.root / a.manifest_path
        broken = manifest.read_bytes().replace(b'"launcher":"python"', b'"launcher":"shell"')
        manifest.write_bytes(broken)
        fake = mr.ApprovedArtifact(a.component, a.interface_version, a.artifact_version,
                                   a.manifest_path, a.artifact_path, sha256_hex(broken))
        self.assertEqual(self.kinds(fake)[0][0], mr.MANIFEST_INVALID)

    def test_links_are_refused(self):
        a = make_artifact(self.root)
        link = self.root / a.artifact_path / "link.py"
        try:
            os.symlink(self.root / a.artifact_path / "prog.py", link)
        except (OSError, NotImplementedError):
            self.skipTest("this account cannot create symbolic links")
        self.assertEqual(self.kinds(a)[0][0], mr.UNSAFE_ENTRY)


# ----------------------------------------------------------------- stages 3-5

class Stage3to5Processes(_TempCase):
    def test_ok_run_in_separate_process(self):
        result, _ = self.run_echo("ok")
        self.assertEqual(result.status, mr.OK, list(result.failures) + [result.stderr_tail])
        self.assertEqual(result.exit_code, 0)
        self.assertEqual(str(result.output.payload["value"]), "3/2")
        self.assertNotEqual(result.workdir.resolve(), pathlib.Path.cwd().resolve())

    def test_fresh_working_directory_every_run(self):
        a = make_artifact(self.root)
        runner = self.runner(a)
        r1 = runner.run("echo", echo_input("1/3"), input_registry=ECHO, output_registry=ECHO)
        r2 = runner.run("echo", echo_input("2/3"), input_registry=ECHO, output_registry=ECHO)
        self.assertNotEqual(r1.workdir, r2.workdir)
        self.assertEqual([str(r.output.payload["value"]) for r in (r1, r2)], ["1/3", "2/3"])
        self.assertTrue(str(r1.workdir.resolve()).startswith(str((self.root / "runs").resolve())))

    def test_stale_output_is_never_read(self):
        a = make_artifact(self.root, "ok")
        b = make_artifact(self.root, "no_output", component="lazy")
        runner = self.runner(a, b)
        good = runner.run("echo", echo_input(), input_registry=ECHO, output_registry=ECHO)
        self.assertTrue(good.ok)
        # a later program writes nothing; the earlier output must not be picked up
        lazy = runner.run("lazy", echo_input(), input_registry=ECHO, output_registry=ECHO)
        self.assertEqual(lazy.status, mr.INVALID_OUTPUT)
        self.assertIsNone(lazy.output)
        self.assertIn("no output file", lazy.failures[0])

    def test_stale_output_file_present_is_refused(self):
        # Force a stale output.json into the "fresh" directory (README E-F.2 fault test).
        a = make_artifact(self.root, "crash")  # would crash if it were run
        runner = self.runner(a)
        stale_dir = self.root / "runs" / "stale"
        stale_dir.mkdir(parents=True)
        stale = b"stale output from an earlier run"
        (stale_dir / "output.json").write_bytes(stale)
        import machine_runner.runner as runner_module
        original = runner_module.tempfile.mkdtemp
        runner_module.tempfile.mkdtemp = lambda **kw: str(stale_dir)
        try:
            result = runner.run("echo", echo_input(), input_registry=ECHO, output_registry=ECHO)
        finally:
            runner_module.tempfile.mkdtemp = original
        self.assertEqual((result.status, result.exit_code), (mr.REFUSED, None))  # never executed
        self.assertIsNone(result.output_bytes)                                 # never read
        self.assertIn("not empty before the run (output.json)", result.failures[0])
        self.assertEqual((stale_dir / "output.json").read_bytes(), stale)      # left untouched

    def test_crash_and_abnormal_exit(self):
        crash, _ = self.run_echo("crash")
        self.assertEqual((crash.status, crash.exit_code), (mr.CRASH, 7))
        self.fresh()
        exit3, _ = self.run_echo("exit3")
        self.assertEqual(exit3.status, mr.CRASH)
        self.assertIsNone(exit3.output)  # a valid-looking output after exit 3 is not trusted
        self.assertIn("was not read", exit3.failures[0])

    def test_timeout_kills_the_process(self):
        result, _ = self.run_echo("sleep", timeout=2)
        self.assertEqual(result.status, mr.TIMEOUT)
        self.assertIsNone(result.exit_code)
        self.assertLess(result.milliseconds, 30_000)

    def test_missing_entry_program(self):
        a = make_artifact(self.root)
        (self.root / a.artifact_path / "prog.py").unlink()
        result, _ = self.run_echo(approved=a)
        self.assertEqual(result.status, mr.REFUSED)
        self.assertEqual([f.kind for f in result.findings], [mr.MISSING_FILE])
        self.assertEqual(result.exit_code, None)

    def test_program_that_modifies_its_artifact(self):
        result, _ = self.run_echo("modify_self")
        self.assertEqual(result.status, mr.ARTIFACT_CHANGED)
        self.assertEqual([(f.kind, f.path) for f in result.findings], [(mr.UNEXPECTED_FILE, "added.txt")])
        self.assertIsNone(result.output)

    def test_no_bytecode_written_into_the_artifact(self):
        result, a = self.run_echo("ok")
        self.assertTrue(result.ok)
        self.assertEqual(mr.list_artifact_files(self.root / a.artifact_path), ["helper.py", "prog.py"])


# ----------------------------------------------------------------- stage 6

class Stage6OutputValidation(_TempCase):
    def test_invalid_outputs(self):
        cases = {
            "float": "output document is invalid",
            "noncanonical": "not in canonical form",
            "no_provenance": "provenance is required",
            "wrong_version": "artifact_version is '9.9.9'",
            "wrong_input_hash": "does not list the SHA-256 of the input",
        }
        for behaviour, expected in cases.items():
            with self.subTest(behaviour=behaviour):
                self.fresh()
                result, _ = self.run_echo(behaviour)
                self.assertEqual(result.status, mr.INVALID_OUTPUT)
                self.assertIsNone(result.output)
                self.assertIn(expected, " ".join(result.failures))

    def test_float_output_gets_a_problem_report(self):
        result, _ = self.run_echo("float")
        rows = list(csv.reader(io.StringIO(result.problems_csv.decode("utf-8"))))
        self.assertEqual(rows[1][:2], ["rejection", "float"])
        self.assertEqual(rows[1][4], "$.payload.value")
        self.assertTrue((result.workdir / "runner.problems.csv").is_file())

    def test_exit_2_and_exit_1(self):
        rej, _ = self.run_echo("reject")
        self.assertEqual(rej.status, mr.INPUT_REJECTED)
        self.assertEqual((rej.error["category"], rej.error["kind"]), ("InputError", "rational"))
        self.assertTrue(rej.child_problems_csv.startswith(b"role,kind"))  # the program's own CSV
        self.assertIsNone(rej.problems_csv)  # not presented as a runner-validated report
        self.fresh()
        internal, _ = self.run_echo("internal")
        self.assertEqual((internal.status, internal.error["category"]), (mr.INTERNAL_FAILURE, "InternalError"))
        self.fresh()
        nodoc, _ = self.run_echo("internal_no_doc")
        self.assertEqual(nodoc.status, mr.INTERNAL_FAILURE)
        self.assertIn("no error document", nodoc.failures[0])
        self.fresh()
        bad, _ = self.run_echo("bad_error_doc")
        self.assertEqual(bad.status, mr.INPUT_REJECTED)
        self.assertIsNone(bad.error)
        self.assertIn("error document is invalid", bad.failures[0])

    def test_invalid_input_is_not_sent(self):
        a = make_artifact(self.root, "crash")  # would crash if it ran
        runner = self.runner(a)
        bad = echo_input().replace(b'"3/2"', b'"6/4"')
        result = runner.run("echo", bad, input_registry=ECHO, output_registry=ECHO)
        self.assertEqual((result.status, result.exit_code), (mr.REFUSED, None))
        self.assertIn("input document is invalid", result.failures[0])
        self.assertIn(b"rejection,rational", result.problems_csv)
        self.assertFalse((result.workdir / "input.json").exists())


# ----------------------------------------------------------------- stage 7

class Stage7Reporting(_TempCase):
    def test_run_record_and_findings_csv(self):
        a = make_artifact(self.root)
        (self.root / a.artifact_path / "helper.py").write_text("tampered")
        result, _ = self.run_echo(approved=a)
        record = decode_document((result.workdir / "run_record.json").read_bytes(), mr.RUN_REGISTRY,
                                 require_canonical=True).payload
        self.assertEqual(record["status"], mr.REFUSED)
        self.assertEqual(record["findings"][0]["kind"], mr.MODIFIED_FILE)
        self.assertEqual(record["artifact_manifest_sha256"], a.manifest_sha256)
        self.assertEqual(record["input_sha256"], sha256_hex(echo_input()))
        rows = list(csv.reader(io.StringIO((result.workdir / "run_findings.csv").read_text(encoding="utf-8"))))
        self.assertEqual(rows[0], ["source", "kind", "path", "detail"])
        self.assertEqual(rows[1][:3], ["artifact", mr.MODIFIED_FILE, "helper.py"])
        self.assertFalse(any(p.name.endswith(".tmp") for p in result.workdir.iterdir()))

    def test_ok_record_has_output_hash(self):
        result, _ = self.run_echo("ok")
        record = decode_document((result.workdir / "run_record.json").read_bytes(), mr.RUN_REGISTRY).payload
        self.assertEqual(record["output_sha256"], sha256_hex(result.output_bytes))
        self.assertEqual(record["exit_code"], 0)
        self.assertEqual(record["output_sha256"], result.output.fingerprint)


# ----------------------------------------------------------------- stage 8

class Stage8Acceptance(_TempCase):
    def test_failed_run_never_overwrites_an_accepted_result(self):
        good = make_artifact(self.root, "ok")
        bad = make_artifact(self.root, "float", component="faulty")
        runner = self.runner(good, bad)
        destination = self.root / "accepted" / "result.json"
        destination.parent.mkdir()
        inv_ok, ok = self.prepared(runner, "echo", "5/7")
        digest = runner.publish(ok, destination, expected=inv_ok)
        self.assertEqual(sha256_hex(destination.read_bytes()), digest)
        inv_bad, failed = self.prepared(runner, "faulty", "1/2")
        self.assertEqual(failed.status, mr.INVALID_OUTPUT)
        self.assertRaises(mr.RunnerError, runner.publish, failed, destination, expected=inv_bad)
        self.assertEqual(sha256_hex(destination.read_bytes()), digest)  # untouched
        self.assertEqual([p.name for p in destination.parent.iterdir()], ["result.json"])  # no temp files

    def test_tampered_call_manifest_stops_everything(self):
        a = make_artifact(self.root)
        call_path = self.root / "call_manifest.json"
        make_call(self.root, [a])
        trusted = sha256_hex(call_path.read_bytes())
        call_path.write_bytes(call_path.read_bytes().replace(a.manifest_sha256.encode(), b"f" * 64))
        self.assertRaises(mr.ManifestError, mr.load_call_manifest, call_path, trusted)

    def test_chained_runs_two_components(self):
        first = make_artifact(self.root, "ok", component="first")
        second = make_artifact(self.root, "ok", component="second")
        runner = self.runner(first, second)
        r1 = runner.run("first", echo_input("13/2"), input_registry=ECHO, output_registry=ECHO)
        self.assertTrue(r1.ok)
        # pass the validated payload forward as a new canonical input document
        from machine_exchange import encode_document
        forward = encode_document(r1.output.payload, ECHO)
        r2 = runner.run("second", forward, input_registry=ECHO, output_registry=ECHO)
        self.assertTrue(r2.ok, r2.failures)
        self.assertEqual(str(r2.output.payload["value"]), "13/2")
        self.assertEqual(r2.output.provenance["inputs"][0]["sha256"], sha256_hex(forward))


if __name__ == "__main__":
    unittest.main()
