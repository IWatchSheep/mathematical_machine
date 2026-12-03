"""PROJECT-05 through INFRA-02: the source launcher, and the native executable when P05_EXE_ARTIFACT is set."""

import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest
from fractions import Fraction as F

from machine_exchange import sha256_hex
from machine_runner import verify_artifact

from project05_trajectories import cli
from project05_trajectories.tests.artifact_lab import Lab
from project05_trajectories.tests.test_cli import _source, census, curve, refine, trajectory, wire

AP = cli.approved_container()
SCHEMA = AP.schemas[cli.RULESET]
REG = SCHEMA.registry


def document(payload):
    return SCHEMA.encode(payload)


def _class(rows, curve_id, representation):
    return next(row["class"] for row in rows
                if row["curve_id"] == curve_id and row["representation"] == representation)


class Cases:
    KIND, ENV = "source", None

    @classmethod
    def setUpClass(cls):
        if cls.ENV and not os.environ.get(cls.ENV):
            raise unittest.SkipTest(f"{cls.ENV} is not set: no built executable to test")
        cls.tmp = tempfile.mkdtemp(prefix=f"p05-{cls.KIND}-")
        cls.lab = Lab(pathlib.Path(cls.tmp) / "lab", cls.KIND, cls.ENV).build()
        cls.master = document(trajectory(curve("M", 6, (2, 2, 2))))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_the_master_trajectory_runs(self):
        result, _ = self.lab.run("trajectory", self.master, REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        payload = result.output.payload
        heights = [row["height"] for row in payload["samples"]
                   if row["curve_id"] == "M" and row["representation"] == "polygon"]
        self.assertEqual(heights, [0, F(1, 6), F(1, 3), F(1, 2), F(2, 3), F(5, 6), 1])
        self.assertEqual(_class(payload["shapes"], "M", "polygon"), "affine")
        self.assertEqual(_class(payload["shapes"], "M", "staircase"), "mixed")
        producer = result.output.provenance["producer"]
        self.assertEqual((producer["component"], producer["interface_version"], producer["artifact_version"]),
                         ("P05", "0.2.0", self.lab.version))

    def test_refine_reports_the_staircase_change(self):
        result, _ = self.lab.run("refine", document(refine("M", 2, (1, 1), 2)), REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        row = result.output.payload["refined"][0]
        self.assertEqual(row["refined_curve_id"], "M.f2")
        self.assertTrue(row["polygon_class_same"])
        self.assertFalse(row["staircase_class_same"])

    def test_census_of_six(self):
        result, _ = self.lab.run("census", document(census(6)), REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        counts = [(row["class"], row["count"]) for row in result.output.payload["census"]]
        self.assertEqual(counts, [("affine", 4), ("concave", 7), ("convex", 7), ("mixed", 14)])

    def _direct(self, command, payload, name):
        """Schema-invalid input never reaches a child through the runner, so call the artifact itself."""

        folder = pathlib.Path(self.tmp) / name
        folder.mkdir()
        source, output = folder / "in.json", folder / "out.json"
        source.write_bytes(wire(payload))
        if self.KIND == "source":
            code = cli.main([command, "--input", str(source), "--output", str(output)])
        else:
            exe = self.lab.folder / "project05_v1.0.0.exe"
            code = subprocess.run([str(exe), command, "--input", str(source), "--output", str(output)],
                                  capture_output=True, check=False).returncode
        report = pathlib.Path(str(output) + ".problems.csv").read_bytes()
        return code, output.read_bytes(), report

    def test_an_empty_composition_names_p05_e1_and_keeps_the_sorter_sentence(self):
        code, document, report = self._direct("trajectory", trajectory(curve("M", 1, ())), "empty")
        self.assertEqual(code, 2)
        self.assertIn(b"P05.E1", document)
        self.assertIn(b"S.C.nonempty-list: the list must not be empty", document)
        self.assertIn(b"P05.E1", report)
        self.assertIn(b"S.C.nonempty-list: the list must not be empty", report)

    def test_a_zero_factor_names_p05_e1(self):
        code, document, report = self._direct("refine", refine("M", 2, (1, 1), 0), "factor")
        self.assertEqual(code, 2)
        self.assertIn(b"POS needs an integer >= 1", document)
        self.assertIn(b"P05.E1", document)
        self.assertIn(b"P05.E1", report)

    def test_a_sum_mismatch_names_p05_e1(self):
        result, _ = self.lab.run("trajectory", document(trajectory(curve("M", 5, (2, 2)))), REG)
        self.assertEqual(result.exit_code, 2)
        self.assertIn("P05.E1", result.error["message"])
        self.assertIn(b"P05.E1", result.child_problems_csv)

    def test_terminal_span_is_copied(self):
        payload = trajectory(curve("M", 6, (2, 2, 2)))
        payload["sources"] = [_source("term", "M")]
        result, _ = self.lab.run("trajectory", document(payload), REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        refs = result.output.payload["sources"]
        self.assertTrue(refs)
        self.assertTrue(all(ref["role"] == "terminal_span" for ref in refs))
        self.assertTrue(all(ref["source_document_sha256"] == "ab" * 32 for ref in refs))


class Tampering:
    KIND, ENV = "source", None

    def setUp(self):
        if self.ENV and not os.environ.get(self.ENV):
            self.skipTest(f"{self.ENV} is not set: no built executable to test")
        self._tmp = tempfile.TemporaryDirectory(prefix=f"p05-tamper-{self.KIND}-")
        self.lab = Lab(pathlib.Path(self._tmp.name) / "lab", self.KIND, self.ENV).build()
        self.data = document(trajectory(curve("M", 6, (2, 2, 2))))

    def tearDown(self):
        self._tmp.cleanup()

    def files(self):
        return sorted(p for p in self.lab.folder.rglob("*") if p.is_file())

    def refused_with(self, kind):
        result, _ = self.lab.run("trajectory", self.data, REG)
        self.assertEqual((result.status, result.exit_code), ("refused", None))
        self.assertIn(kind, {f.kind for f in result.findings})

    def test_intact_artifact_runs(self):
        self.assertEqual(list(verify_artifact(self.lab.approved, self.lab.artifacts)[0]), [])
        self.assertEqual(self.lab.run("trajectory", self.data, REG)[0].status, "ok")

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
    KIND, ENV = "native", "P05_EXE_ARTIFACT"


class NativeOnedirTampering(Tampering, unittest.TestCase):
    KIND, ENV = "native", "P05_EXE_ARTIFACT"


class SourceProvenance(unittest.TestCase):
    def test_the_package_reports_artifact_version_source(self):
        tmp = tempfile.TemporaryDirectory(prefix="p05-prov-")
        self.addCleanup(tmp.cleanup)
        folder = pathlib.Path(tmp.name)
        source = folder / "in.json"
        output = folder / "out.json"
        source.write_bytes(document(trajectory(curve("M", 2, (1, 1)))))
        self.assertEqual(cli.main(["trajectory", "--input", str(source), "--output", str(output)]), 0)
        decoded = SCHEMA.decode(output.read_bytes(), require_canonical=True)
        self.assertEqual(decoded.provenance["producer"]["artifact_version"], "source")
        self.assertEqual(sha256_hex(source.read_bytes()), decoded.provenance["inputs"][0]["sha256"])


if __name__ == "__main__":
    unittest.main()
