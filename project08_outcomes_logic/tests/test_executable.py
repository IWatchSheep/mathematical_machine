"""PROJECT-08 through INFRA-02: the source launcher, and the native executable when P08_EXE_ARTIFACT is set.

The native class covers the three corrected source-identity refusals: a Shape source document that is not
the Curve document, an unrelated Shape key field, and a second distinct upstream Curve identity.
"""

import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

from machine_exchange import sha256_hex
from machine_runner import verify_artifact

from project08_outcomes_logic import cli
from project08_outcomes_logic.tests.artifact_lab import Lab
from project08_outcomes_logic.tests.test_cli import (
    _curve_key, _part, _source, catalogue, produced, wire)

AP = cli.approved_container()
SCHEMA = AP.schemas[cli.RULESET]
REG = SCHEMA.registry
RUN = "cd" * 16


def document(payload):
    return SCHEMA.encode(payload)


class Cases:
    KIND, ENV = "source", None

    @classmethod
    def setUpClass(cls):
        if cls.ENV and not os.environ.get(cls.ENV):
            raise unittest.SkipTest(f"{cls.ENV} is not set: no built executable to test")
        cls.tmp = tempfile.mkdtemp(prefix=f"p08-{cls.KIND}-")
        cls.lab = Lab(pathlib.Path(cls.tmp) / "lab", cls.KIND, cls.ENV).build()
        cls.master = document(produced())

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def _direct(self, payload, name, command="outcome"):
        """Schema-invalid input never reaches a child through the runner, so call the artifact itself."""

        folder = pathlib.Path(self.tmp) / name
        folder.mkdir()
        source, output = folder / "in.json", folder / "out.json"
        source.write_bytes(wire(payload))
        if self.KIND == "source":
            code = cli.main([command, "--input", str(source), "--output", str(output)])
        else:
            exe = self.lab.folder / "project08_v1.0.0.exe"
            code = subprocess.run([str(exe), command, "--input", str(source), "--output", str(output)],
                                  capture_output=True, check=False).returncode
        report = pathlib.Path(str(output) + ".problems.csv").read_bytes()
        return code, output.read_bytes(), report

    def test_the_master_outcome_runs(self):
        result, _ = self.lab.run("outcome", self.master, REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        row = result.output.payload["outcome"][0]
        self.assertEqual(row["evaluation"], "evaluated")
        self.assertEqual(row["outcome"], "success")
        self.assertEqual(row["shape"], "affine")
        self.assertIs(row["training_match"], True)
        producer = result.output.provenance["producer"]
        self.assertEqual((producer["component"], producer["interface_version"], producer["artifact_version"]),
                         ("P08", "0.2.0", self.lab.version))

    def test_the_catalogue_runs(self):
        result, _ = self.lab.run("catalogue", document(catalogue()), REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        shared = {row["attribute"] for row in result.output.payload["shared"]}
        self.assertEqual(shared, {"completed"})
        by_id = {row["implication_id"]: row for row in result.output.payload["implications"]}
        self.assertIs(by_id["success-implies-affine"]["valid"], False)
        self.assertIs(by_id["incomplete-implies-success"]["vacuous"], True)

    def test_identical_relationships_are_kept_once(self):
        result, _ = self.lab.run("outcome", self.master, REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        copied = [ref for ref in result.output.payload["sources"] if ref["role"] == "terminal_curve"]
        self.assertEqual(len(copied), 1)
        self.assertEqual(copied[0]["source_run"], RUN)

    def test_a_conflicting_source_run_is_refused(self):
        payload = produced()
        episode = next(ref for ref in payload["sources"] if ref["ref_id"] == "et")
        episode["source_run"] = "ef" * 16
        code, document_bytes, report = self._direct(payload, "conflict")
        self.assertEqual(code, 2)
        self.assertIn(b"source_run", document_bytes)
        self.assertIn(b"source_run", report)
        self.assertNotIn(b"OutcomeResult", document_bytes)

    def test_the_shape_source_must_use_the_curve_document(self):
        payload = produced()
        shape = next(ref for ref in payload["sources"] if ref["role"] == "terminal_shape")
        shape["source_document_sha256"] = "12" * 32
        code, document_bytes, report = self._direct(payload, "other-document")
        self.assertEqual(code, 2)
        self.assertIn(b"not the terminal curve's polygon", document_bytes)
        self.assertIn(b"P08.E1", document_bytes)
        self.assertIn(b"(P08.E1)", report)
        self.assertNotIn(b"OutcomeResult", document_bytes)

    def test_an_unrelated_shape_key_field_is_refused(self):
        payload = produced()
        shape = next(ref for ref in payload["sources"] if ref["role"] == "terminal_shape")
        shape["source_key"].append(_part("note", "extra"))
        code, document_bytes, report = self._direct(payload, "extra-key")
        self.assertEqual(code, 2)
        self.assertIn(b"not the terminal curve's polygon", document_bytes)
        self.assertIn(b"P08.E1", document_bytes)
        self.assertIn(b"(P08.E1)", report)
        self.assertNotIn(b"OutcomeResult", document_bytes)

    def test_a_second_upstream_curve_is_refused(self):
        payload = produced()
        second = _curve_key("second-curve")
        payload["sources"].extend((
            _source("c2", "Curve", [_part("curve_id", "terminal")], "terminal_curve", "Curve", second),
            _source("et2", "Episode", [_part("episode_id", "episode")], "terminal_curve", "Curve", second),
        ))
        code, document_bytes, report = self._direct(payload, "two-curves")
        self.assertEqual(code, 2)
        self.assertIn(b"one upstream identity", document_bytes)
        self.assertIn(b"P08.E1", document_bytes)
        self.assertIn(b"(P08.E1)", report)
        self.assertNotIn(b"OutcomeResult", document_bytes)

    def test_a_disagreeing_shape_is_not_replaced(self):
        code, document_bytes, report = self._direct(produced(shape_class="convex"), "wrong-shape")
        self.assertEqual(code, 2)
        self.assertIn(b"supplied polygon class", document_bytes)
        self.assertIn(b"P08.E1", document_bytes)
        self.assertIn(b"P08.E1", report)
        self.assertNotIn(b"OutcomeResult", document_bytes)
        self.assertNotIn(b"\"affine\"", document_bytes)

    def test_a_bool_is_not_labeled_p08_e1(self):
        raw = wire(produced()).replace(b'"reference_c":2', b'"reference_c":true', 1)
        folder = pathlib.Path(self.tmp) / "bool"
        folder.mkdir()
        source, output = folder / "in.json", folder / "out.json"
        source.write_bytes(raw)
        if self.KIND == "source":
            code = cli.main(["outcome", "--input", str(source), "--output", str(output)])
        else:
            exe = self.lab.folder / "project08_v1.0.0.exe"
            code = subprocess.run([str(exe), "outcome", "--input", str(source), "--output", str(output)],
                                  capture_output=True, check=False).returncode
        self.assertEqual(code, 2)
        document_bytes = output.read_bytes()
        self.assertNotIn(b"P08.E1", document_bytes)
        self.assertNotIn(b"P08.E1", pathlib.Path(str(output) + ".problems.csv").read_bytes())


class Tampering:
    KIND, ENV = "source", None

    def setUp(self):
        if self.ENV and not os.environ.get(self.ENV):
            self.skipTest(f"{self.ENV} is not set: no built executable to test")
        self._tmp = tempfile.TemporaryDirectory(prefix=f"p08-tamper-{self.KIND}-")
        self.lab = Lab(pathlib.Path(self._tmp.name) / "lab", self.KIND, self.ENV).build()
        self.data = document(produced())

    def tearDown(self):
        self._tmp.cleanup()

    def files(self):
        return sorted(p for p in self.lab.folder.rglob("*") if p.is_file())

    def refused_with(self, kind):
        result, _ = self.lab.run("outcome", self.data, REG)
        self.assertEqual((result.status, result.exit_code), ("refused", None))
        self.assertIn(kind, {f.kind for f in result.findings})

    def test_intact_artifact_runs(self):
        self.assertEqual(list(verify_artifact(self.lab.approved, self.lab.artifacts)[0]), [])
        self.assertEqual(self.lab.run("outcome", self.data, REG)[0].status, "ok")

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
    KIND, ENV = "native", "P08_EXE_ARTIFACT"


class NativeOnedirTampering(Tampering, unittest.TestCase):
    KIND, ENV = "native", "P08_EXE_ARTIFACT"


class SourceProvenance(unittest.TestCase):
    def test_the_package_reports_artifact_version_source(self):
        tmp = tempfile.TemporaryDirectory(prefix="p08-prov-")
        self.addCleanup(tmp.cleanup)
        folder = pathlib.Path(tmp.name)
        source = folder / "in.json"
        output = folder / "out.json"
        source.write_bytes(wire(produced()))
        self.assertEqual(cli.main(["outcome", "--input", str(source), "--output", str(output)]), 0)
        decoded = SCHEMA.decode(output.read_bytes(), require_canonical=True)
        self.assertEqual(decoded.provenance["producer"]["artifact_version"], "source")
        self.assertEqual(sha256_hex(source.read_bytes()), decoded.provenance["inputs"][0]["sha256"])


if __name__ == "__main__":
    unittest.main()
