"""PROJECT-01 1.1.0 run by INFRA-02 and stored and loaded by INFRA-03 (assignment stages C and E).

The same cases run against three kinds of artifact (artifact_lab.py):
- SourceLauncher: always (the package from this repository, through a one-file entry script);
- NativeOnedir:  the built folder executable, if P01_EXE_ARTIFACT names its dist version folder;
- NativeOnefile: the built single-file executable, if P01_EXE_ONEFILE names its dist version folder.
The executable classes are skipped otherwise, and the skip is reported: ChatGPT's Linux runs verify
the source only, never the Windows executable (README §F.2.6 E-F.3).

Checked for each acceptance example (tests/expected.py): the exact request, the producing invocation,
the returned mathematical result and provenance, STORE of the real result as an output section, and
LOAD of it. Then invalid inputs, wrong identities, altered artifacts and altered sections are refused.
"""

import os
import pathlib
import shutil
import tempfile
import unittest

from machine_exchange import sha256_hex
from machine_runner import verify_artifact
from machine_sorter import SectionStore, StoreRefused

from project01_ordered_units import cli
from project01_ordered_units.tests import expected as X
from project01_ordered_units.tests.artifact_lab import Lab

AP = cli.approved_container()
SCHEMA = AP.schemas[cli.RULESET]
REG = SCHEMA.registry
BUNDLES = {"describe": "DescribeResult", "equal-partitions": "EqualPartitionsResult", "refine": "RefineResult",
           "join-meet": "JoinMeetResult", "count": "CountResult"}


class Cases:
    """Mixed into one TestCase per artifact kind. setUpClass runs every acceptance example once."""
    KIND, ENV = "source", None

    @classmethod
    def setUpClass(cls):
        if cls.ENV and not os.environ.get(cls.ENV):
            raise unittest.SkipTest(f"{cls.ENV} is not set: no built executable to test")
        cls.tmp = tempfile.mkdtemp(prefix=f"p01-{cls.KIND}-")
        cls.lab = Lab(pathlib.Path(cls.tmp) / "lab", cls.KIND, cls.ENV).build()
        cls.store = SectionStore(pathlib.Path(cls.tmp) / "store")
        cls.runs, cls.stored = {}, {}
        for name, (command, request, _) in X.CASES.items():
            data = SCHEMA.encode(request)
            result, invocation = cls.lab.run(command, data, REG)
            cls.runs[name] = (data, result, invocation)
            if result.ok:
                cls.stored[name] = cls.store.store_output(AP, cls.lab.runner, result, invocation)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # ------------------------------------------------------------------ positive
    def test_every_example_runs_ok_with_the_expected_result(self):
        for name, (command, _, expected) in X.CASES.items():
            with self.subTest(name):
                data, result, inv = self.runs[name]
                self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
                self.assertEqual(result.output.payload, expected)

    def test_request_invocation_and_provenance_agree(self):
        for name, (command, _, _) in X.CASES.items():
            with self.subTest(name):
                data, result, inv = self.runs[name]
                row = result.verified.row
                self.assertEqual((inv.component, inv.command, inv.input_sha256), ("P01", command, sha256_hex(data)))
                self.assertEqual((row.run_id, row.command, row.input_sha256, row.output_sha256),
                                 (inv.run_id, command, sha256_hex(data), sha256_hex(result.output_bytes)))
                prov = result.output.provenance
                self.assertEqual((prov["producer"]["component"], prov["producer"]["interface_version"],
                                  prov["producer"]["artifact_version"]), ("P01", "1.1.0", self.lab.version))
                self.assertEqual([i["sha256"] for i in prov["inputs"]], [sha256_hex(data)])

    def test_store_then_load_the_real_results(self):
        self.assertEqual(sorted(self.stored), sorted(X.CASES))
        for name, (command, _, expected) in X.CASES.items():
            with self.subTest(name):
                _, result, inv = self.runs[name]
                s = self.stored[name]
                self.assertEqual((s.ruleset_id, s.bundle, s.instance_id), ("project01.io", BUNDLES[command], inv.run_id))
                loaded = self.store.load(s.ruleset_id, s.bundle, s.instance_id, approved=AP)
                self.assertEqual(loaded.data, result.output_bytes)
                self.assertEqual(SCHEMA.decode(loaded.data, require_canonical=True).payload, expected)
                self.assertEqual((loaded.entry["writer_kind"], loaded.entry["component"], loaded.entry["command"],
                                  loaded.entry["run_id"]), ("invocation", "P01", command, inv.run_id))
        self.assertEqual(len(self.store.entries()), len(X.CASES))

    def test_a_result_is_stored_once(self):
        _, result, inv = self.runs["X-CNT"]
        with self.assertRaises(StoreRefused) as cm:
            self.store.store_output(AP, self.lab.runner, result, inv)
        self.assertEqual(cm.exception.code, "section-exists")

    # ------------------------------------------------------------------ wrong identities
    def test_the_answer_of_another_question_is_refused(self):
        """X-CNT's result with X-CNT-1's invocation: same program and command, another question."""
        _, result, _ = self.runs["X-CNT"]
        _, _, other = self.runs["X-CNT-1"]
        fresh = SectionStore(pathlib.Path(self.tmp) / "store-identity")
        with self.assertRaises(StoreRefused) as cm:
            fresh.store_output(AP, self.lab.runner, result, other)
        self.assertEqual(cm.exception.code, "publication-refused")
        self.assertEqual(fresh.entries(), [])

    def test_a_request_sent_to_the_wrong_command_is_rejected(self):
        data = SCHEMA.encode(X.CASES["X-CNT"][1])
        result, inv = self.lab.run("refine", data, REG)
        self.assertEqual(result.status, "input-rejected")
        self.assertEqual(result.error["location"], "$.payload.type")          # the decoded error payload
        with self.assertRaises(StoreRefused) as cm:
            SectionStore(pathlib.Path(self.tmp) / "store-wrong").store_output(AP, self.lab.runner, result, inv)
        self.assertEqual(cm.exception.code, "publication-refused")

    # ------------------------------------------------------------------ invalid inputs
    def test_a_mathematically_invalid_request_is_rejected_by_the_program(self):
        command, payload, *_ , location, _ = X.REFUSALS["E1-d-not-divisor"]
        data = SCHEMA.encode(payload)                       # valid for the schema: only the program can refuse it
        result, _ = self.lab.run(command, data, REG)
        self.assertEqual((result.status, result.exit_code), ("input-rejected", 2))
        err = result.error
        self.assertEqual((err["category"], err["location"]), ("InputError", location))
        self.assertTrue(result.child_problems_csv.startswith(b"role,kind,line,column,path,text,message\nrejection,"))
        self.assertIsNone(result.output_bytes)

    def test_a_malformed_request_is_never_executed(self):
        data = X.raw(b'{"type":"CountRequest","n":6.0}')
        result, _ = self.lab.run("count", data, REG)
        self.assertEqual(result.status, "refused")
        self.assertIsNone(result.exit_code)

    # ------------------------------------------------------------------ altered stored section
    def test_an_altered_section_is_refused_on_load(self):
        store = SectionStore(pathlib.Path(self.tmp) / "store-alter")
        _, result, inv = self.runs["X-REF"]
        s = store.store_output(AP, self.lab.runner, result, inv)
        path = store.root / s.path
        path.write_bytes(path.read_bytes().replace(b'"a_refines_b":true', b'"a_refines_b":false', 1))
        with self.assertRaises(StoreRefused) as cm:
            store.load(s.ruleset_id, s.bundle, s.instance_id, approved=AP)
        self.assertEqual(cm.exception.code, "section-modified")


class Tampering:
    """Altered artifacts are refused before anything runs (a fresh copy for each case)."""
    KIND, ENV = "source", None

    def setUp(self):
        if self.ENV and not os.environ.get(self.ENV):
            self.skipTest(f"{self.ENV} is not set: no built executable to test")
        self._tmp = tempfile.TemporaryDirectory(prefix=f"p01-tamper-{self.KIND}-")
        self.lab = Lab(pathlib.Path(self._tmp.name) / "lab", self.KIND, self.ENV).build()
        self.data = SCHEMA.encode(X.CASES["X-CNT"][1])

    def tearDown(self):
        self._tmp.cleanup()

    def files(self):
        return sorted(p for p in self.lab.folder.rglob("*") if p.is_file())

    def refused_with(self, kind):
        result, _ = self.lab.run("count", self.data, REG)
        self.assertEqual(result.status, "refused")
        self.assertIsNone(result.exit_code)
        self.assertIn(kind, {f.kind for f in result.findings})

    def test_intact_artifact_runs(self):
        findings, _ = verify_artifact(self.lab.approved, self.lab.artifacts)
        self.assertEqual(list(findings), [])
        self.assertEqual(self.lab.run("count", self.data, REG)[0].status, "ok")

    def test_modified_file(self):
        target = self.files()[-1]
        data = bytearray(target.read_bytes())
        data[len(data) // 2] ^= 0x01
        target.write_bytes(bytes(data))
        self.refused_with("modified-file")

    def test_modified_library_with_the_exe_unchanged(self):
        """E-E.2: in a folder build a bundled library can change while the .exe stays the same."""
        others = [p for p in self.files() if p.suffix.lower() in (".dll", ".pyd")]
        if not others:
            self.skipTest("this artifact has no separate libraries (source launcher or single file)")
        target = others[0]
        data = bytearray(target.read_bytes())
        data[-1] ^= 0x01
        target.write_bytes(bytes(data))
        self.refused_with("modified-file")

    def test_missing_file(self):
        self.files()[0].unlink()
        self.refused_with("missing-file")

    def test_unexpected_file(self):
        (self.lab.folder / "extra.dll").write_bytes(b"not part of the artifact")
        self.refused_with("unexpected-file")

    def test_altered_manifest(self):
        m = self.lab.manifest_path
        m.write_bytes(m.read_bytes().replace(b'"artifact_version":"', b'"artifact_version":"9', 1))
        self.refused_with("manifest-digest-mismatch")


class SourceLauncher(Cases, unittest.TestCase):
    KIND, ENV = "source", None


class SourceLauncherTampering(Tampering, unittest.TestCase):
    KIND, ENV = "source", None


class NativeOnedir(Cases, unittest.TestCase):
    KIND, ENV = "native", "P01_EXE_ARTIFACT"


class NativeOnedirTampering(Tampering, unittest.TestCase):
    KIND, ENV = "native", "P01_EXE_ARTIFACT"


class NativeOnefile(Cases, unittest.TestCase):
    KIND, ENV = "native", "P01_EXE_ONEFILE"


class NativeOnefileTampering(Tampering, unittest.TestCase):
    KIND, ENV = "native", "P01_EXE_ONEFILE"


if __name__ == "__main__":
    unittest.main()
