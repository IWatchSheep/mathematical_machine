"""PROJECT-02 run by INFRA-02, stored and loaded by INFRA-03 (stage 2: the source launcher; stage 3 adds the
native executable through P02_EXE_ARTIFACT, skipped otherwise).

For each acceptance example: the exact request, the producing invocation, the expected result, STORE as an
output section and LOAD. Then wrong identities, invalid inputs, altered artifacts and altered sections.
"""

import os
import pathlib
import shutil
import tempfile
import unittest

from machine_exchange import encode_document, sha256_hex
from machine_runner import verify_artifact
from machine_sorter import SectionStore, StoreRefused

from project02_uniform_fitting import cli
from project02_uniform_fitting.tests import expected_cli as X
from project02_uniform_fitting.tests.artifact_lab import Lab

AP = cli.approved_container()
SCHEMA = AP.schemas[cli.RULESET]
REG = SCHEMA.registry
BUNDLES = {"fit-rows": "FitRowsResult", "fit-set": "FitSetResult", "skeleton": "SkeletonResult"}


class Cases:
    KIND, ENV = "source", None

    @classmethod
    def setUpClass(cls):
        if cls.ENV and not os.environ.get(cls.ENV):
            raise unittest.SkipTest(f"{cls.ENV} is not set: no built executable to test")
        cls.tmp = tempfile.mkdtemp(prefix=f"p02-{cls.KIND}-")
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

    def test_every_example_runs_ok_with_the_expected_result(self):
        for name, (command, _, expected) in X.CASES.items():
            with self.subTest(name):
                _, result, _ = self.runs[name]
                self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
                self.assertEqual(result.output.payload, expected)

    def test_request_invocation_and_provenance_agree(self):
        for name, (command, _, _) in X.CASES.items():
            with self.subTest(name):
                data, result, inv = self.runs[name]
                row = result.verified.row
                self.assertEqual((inv.component, inv.command, inv.input_sha256), ("P02", command, sha256_hex(data)))
                self.assertEqual((row.run_id, row.input_sha256, row.output_sha256),
                                 (inv.run_id, sha256_hex(data), sha256_hex(result.output_bytes)))
                p = result.output.provenance["producer"]
                self.assertEqual((p["component"], p["interface_version"], p["artifact_version"]),
                                 ("P02", "1.0.0", self.lab.version))

    def test_store_then_load_the_real_results(self):
        self.assertEqual(sorted(self.stored), sorted(X.CASES))
        for name, (command, _, expected) in X.CASES.items():
            with self.subTest(name):
                _, result, inv = self.runs[name]
                s = self.stored[name]
                self.assertEqual((s.ruleset_id, s.bundle, s.instance_id), ("project02.io", BUNDLES[command], inv.run_id))
                loaded = self.store.load(s.ruleset_id, s.bundle, s.instance_id, approved=AP)
                self.assertEqual(loaded.data, result.output_bytes)
                self.assertEqual(SCHEMA.decode(loaded.data, require_canonical=True).payload, expected)
                self.assertEqual((loaded.entry["component"], loaded.entry["command"]), ("P02", command))
        with self.assertRaises(StoreRefused) as cm:
            self.store.store_output(AP, self.lab.runner, *self.runs["X-SET"][1:])
        self.assertEqual(cm.exception.code, "section-exists")

    def test_wrong_identities(self):
        _, result, _ = self.runs["X-SKEL-GAP"]
        _, _, other = self.runs["X-SKEL-AR18"]
        fresh = SectionStore(pathlib.Path(self.tmp) / "identity")
        with self.assertRaises(StoreRefused) as cm:
            fresh.store_output(AP, self.lab.runner, result, other)
        self.assertEqual(cm.exception.code, "publication-refused")
        result, inv = self.lab.run("skeleton", SCHEMA.encode(X.CASES["X-SET"][1]), REG)
        self.assertEqual(result.status, "input-rejected")
        self.assertEqual(result.error["location"], "$.payload.type")

    def test_invalid_inputs(self):
        command, payload, *_, location, _ = X.REFUSALS["E1-group-index-gap"]
        canonical = encode_document(payload, REG, allowed=set(SCHEMA.bundles))   # canonical; only the program refuses
        result, _ = self.lab.run(command, canonical, REG)
        self.assertEqual((result.status, result.exit_code, result.error["location"]), ("input-rejected", 2, location))
        self.assertTrue(result.child_problems_csv.startswith(b"role,kind,line,column,path,text,message\nrejection,"))
        result, _ = self.lab.run("fit-set", X.raw(X.RAW_REFUSALS["E3-float"][0]), REG)
        self.assertEqual((result.status, result.exit_code), ("refused", None))          # the runner refuses a float

    def test_every_refusal_through_the_program(self):
        """Every schema-valid or program-level refusal of expected_cli.REFUSALS, run by this artifact: exit 2,
        input-rejected, the stated category and ORIGINAL location, and the program's own problems CSV."""
        for name, (command, payload, code, category, kind, location, why) in X.REFUSALS.items():
            with self.subTest(name, why=why):
                request = encode_document(payload, REG, allowed=set(SCHEMA.bundles))
                result, _ = self.lab.run(command, request, REG)
                if result.status == "refused":           # the runner's own input check refused it first
                    self.assertIsNone(result.exit_code)
                    continue
                self.assertEqual((result.status, result.exit_code), ("input-rejected", code))
                self.assertEqual((result.error["category"], result.error["kind"], result.error["location"]),
                                 (category, kind, location))
                self.assertTrue(result.child_problems_csv.startswith(b"role,kind,line,column,path,text,message\n"))

    def test_an_altered_section_is_refused_on_load(self):
        store = SectionStore(pathlib.Path(self.tmp) / "alter")
        _, result, inv = self.runs["X-FIT-M-G"]
        s = store.store_output(AP, self.lab.runner, result, inv)
        path = store.root / s.path
        path.write_bytes(path.read_bytes().replace(b'"width":"3/2"', b'"width":"3"', 1))
        with self.assertRaises(StoreRefused) as cm:
            store.load(s.ruleset_id, s.bundle, s.instance_id, approved=AP)
        self.assertEqual(cm.exception.code, "section-modified")


class Tampering:
    KIND, ENV = "source", None

    def setUp(self):
        if self.ENV and not os.environ.get(self.ENV):
            self.skipTest(f"{self.ENV} is not set: no built executable to test")
        self._tmp = tempfile.TemporaryDirectory(prefix=f"p02-tamper-{self.KIND}-")
        self.lab = Lab(pathlib.Path(self._tmp.name) / "lab", self.KIND, self.ENV).build()
        self.data = SCHEMA.encode(X.CASES["X-SET"][1])

    def tearDown(self):
        self._tmp.cleanup()

    def files(self):
        return sorted(p for p in self.lab.folder.rglob("*") if p.is_file())

    def refused_with(self, kind):
        result, _ = self.lab.run("fit-set", self.data, REG)
        self.assertEqual((result.status, result.exit_code), ("refused", None))
        self.assertIn(kind, {f.kind for f in result.findings})

    def test_intact_artifact_runs(self):
        self.assertEqual(list(verify_artifact(self.lab.approved, self.lab.artifacts)[0]), [])
        self.assertEqual(self.lab.run("fit-set", self.data, REG)[0].status, "ok")

    def test_modified_file(self):
        target = self.files()[-1]
        data = bytearray(target.read_bytes())
        data[len(data) // 2] ^= 0x01
        target.write_bytes(bytes(data))
        self.refused_with("modified-file")

    def test_modified_library_with_the_exe_unchanged(self):
        libs = [p for p in self.files() if p.suffix.lower() in (".dll", ".pyd")]
        if not libs:
            self.skipTest("this artifact has no separate libraries (source launcher)")
        data = bytearray(libs[0].read_bytes())
        data[-1] ^= 0x01
        libs[0].write_bytes(bytes(data))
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
    KIND, ENV = "native", "P02_EXE_ARTIFACT"


class NativeOnedirTampering(Tampering, unittest.TestCase):
    KIND, ENV = "native", "P02_EXE_ARTIFACT"


if __name__ == "__main__":
    unittest.main()
