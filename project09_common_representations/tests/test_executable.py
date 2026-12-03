"""PROJECT-09 through INFRA-02: the source launcher, and the native executable when P09_EXE_ARTIFACT is set.

The native class covers the three identity corrections: the journey named by the episode, one lattice for
w1 and offsets including a different lattice document, and both skeleton Chain sources on the witness.
"""

import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

from machine_exchange import sha256_hex
from machine_runner import verify_artifact

from project09_common_representations import cli
from project09_common_representations.tests.artifact_lab import Lab
from project09_common_representations.tests.test_cli import _loss_pair, _master, _text, wire

AP = cli.approved_container()
SCHEMA = AP.schemas[cli.RULESET]
REG = SCHEMA.registry


def document(payload):
    return SCHEMA.encode(payload)


class Cases:
    KIND, ENV = "source", None

    @classmethod
    def setUpClass(cls):
        if cls.ENV and not os.environ.get(cls.ENV):
            raise unittest.SkipTest(f"{cls.ENV} is not set: no built executable to test")
        cls.tmp = tempfile.mkdtemp(prefix=f"p09-{cls.KIND}-")
        cls.lab = Lab(pathlib.Path(cls.tmp) / "lab", cls.KIND, cls.ENV).build()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def _direct(self, payload, name, command):
        """Schema-invalid input never reaches a child through the runner, so call the artifact itself."""

        folder = pathlib.Path(self.tmp) / name
        folder.mkdir()
        source, output = folder / "in.json", folder / "out.json"
        source.write_bytes(wire(payload))
        if self.KIND == "source":
            code = cli.main([command, "--input", str(source), "--output", str(output)])
        else:
            exe = self.lab.folder / "project09_v1.0.0.exe"
            code = subprocess.run([str(exe), command, "--input", str(source), "--output", str(output)],
                                  capture_output=True, check=False).returncode
        report = pathlib.Path(str(output) + ".problems.csv").read_bytes()
        return code, output.read_bytes(), report

    def test_the_corrected_loss_fixture_runs(self):
        result, _ = self.lab.run("losses", document(_loss_pair()), REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        rows = {row["property"]: row["status"] for row in result.output.payload["losses"]}
        self.assertEqual(rows["w1"], "preserved")
        self.assertEqual(rows["valence"], "forgotten")
        producer = result.output.provenance["producer"]
        self.assertEqual((producer["component"], producer["interface_version"], producer["artifact_version"]),
                         ("P09", "0.2.0", self.lab.version))

    def test_the_witness_carries_both_skeleton_chains(self):
        result, _ = self.lab.run("project", document(_master()), REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        chains = [ref["source_key"][0]["text"] for ref in result.output.payload["sources"]
                  if ref["derived_table"] == "Witness" and ref["source_table"] == "Chain"]
        self.assertEqual(set(chains), {"M-skeleton", "twin-skeleton"})

    def test_an_unrelated_journey_is_refused(self):
        payload = _loss_pair()
        journey = payload["journeys"][0]
        journey["journey_id"] = "other"
        ref = next(item for item in payload["sources"] if item["ref_id"] == "E1-journey")
        ref["derived_key"][1]["text"] = "other"
        ref["source_key"][0]["text"] = "other"
        code, document_bytes, report = self._direct(payload, "other-journey", "losses")
        self.assertEqual(code, 2)
        self.assertIn(b"not the episode's journey", document_bytes)
        self.assertIn(b"P09.E1", document_bytes)
        self.assertIn(b"P09.E1", report)
        self.assertNotIn(b"LossesResult", document_bytes)

    def test_a_different_lattice_key_is_refused(self):
        payload = _loss_pair()
        offsets = next(item for item in payload["sources"] if item["ref_id"] == "E1-offsets")
        offsets["source_key"] = [_text("lattice_id", "other-lattice")]
        code, document_bytes, report = self._direct(payload, "other-lattice", "losses")
        self.assertEqual(code, 2)
        self.assertIn(b"same lattice", document_bytes)
        self.assertIn(b"P09.E1", document_bytes)
        self.assertIn(b"P09.E1", report)
        self.assertNotIn(b"LossesResult", document_bytes)

    def test_a_different_lattice_document_is_refused(self):
        payload = _loss_pair()
        offsets = next(item for item in payload["sources"] if item["ref_id"] == "E1-offsets")
        offsets["source_document_sha256"] = "ff" * 32
        code, document_bytes, report = self._direct(payload, "lattice-document", "losses")
        self.assertEqual(code, 2)
        self.assertIn(b"same lattice", document_bytes)
        self.assertIn(b"P09.E1", document_bytes)
        self.assertIn(b"P09.E1", report)
        self.assertNotIn(b"LossesResult", document_bytes)


class Tampering:
    KIND, ENV = "source", None

    def setUp(self):
        if self.ENV and not os.environ.get(self.ENV):
            self.skipTest(f"{self.ENV} is not set: no built executable to test")
        self._tmp = tempfile.TemporaryDirectory(prefix=f"p09-tamper-{self.KIND}-")
        self.lab = Lab(pathlib.Path(self._tmp.name) / "lab", self.KIND, self.ENV).build()
        self.data = document(_loss_pair())

    def tearDown(self):
        self._tmp.cleanup()

    def files(self):
        return sorted(p for p in self.lab.folder.rglob("*") if p.is_file())

    def refused_with(self, kind):
        result, _ = self.lab.run("losses", self.data, REG)
        self.assertEqual((result.status, result.exit_code), ("refused", None))
        self.assertIn(kind, {f.kind for f in result.findings})

    def test_intact_artifact_runs(self):
        self.assertEqual(list(verify_artifact(self.lab.approved, self.lab.artifacts)[0]), [])
        self.assertEqual(self.lab.run("losses", self.data, REG)[0].status, "ok")

    def test_modified_file(self):
        target = self.files()[-1]
        data = bytearray(target.read_bytes())
        data[len(data) // 2] ^= 0x01
        target.write_bytes(bytes(data))
        self.refused_with("modified-file")

    def test_missing_file(self):
        self.files()[0].unlink()
        self.refused_with("missing-file")

    def test_unexpected_file(self):
        (self.lab.folder / "extra.dll").write_bytes(b"not part of the artifact")
        self.refused_with("unexpected-file")

    def test_altered_manifest(self):
        path = self.lab.manifest_path
        path.write_bytes(path.read_bytes().replace(b'"artifact_version":"', b'"artifact_version":"9', 1))
        self.refused_with("manifest-digest-mismatch")


class SourceLauncher(Cases, unittest.TestCase):
    pass


class SourceLauncherTampering(Tampering, unittest.TestCase):
    pass


class NativeOnedir(Cases, unittest.TestCase):
    KIND, ENV = "native", "P09_EXE_ARTIFACT"


class NativeOnedirTampering(Tampering, unittest.TestCase):
    KIND, ENV = "native", "P09_EXE_ARTIFACT"


class SourceProvenance(unittest.TestCase):
    def test_the_package_reports_artifact_version_source(self):
        tmp = tempfile.TemporaryDirectory(prefix="p09-prov-")
        self.addCleanup(tmp.cleanup)
        folder = pathlib.Path(tmp.name)
        source = folder / "in.json"
        output = folder / "out.json"
        source.write_bytes(wire(_loss_pair()))
        self.assertEqual(cli.main(["losses", "--input", str(source), "--output", str(output)]), 0)
        decoded = SCHEMA.decode(output.read_bytes(), require_canonical=True)
        self.assertEqual(decoded.provenance["producer"]["artifact_version"], "source")
        self.assertEqual(sha256_hex(source.read_bytes()), decoded.provenance["inputs"][0]["sha256"])


if __name__ == "__main__":
    unittest.main()
