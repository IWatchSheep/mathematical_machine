"""PROJECT-04 through INFRA-02: the source launcher, and the native executable when P04_EXE_ARTIFACT is set."""

import os
import pathlib
import shutil
import tempfile
import unittest
from fractions import Fraction as F

from machine_exchange import sha256_hex
from machine_runner import verify_artifact

from project04_row1_boundaries import cli
from project04_row1_boundaries.tests.artifact_lab import Lab
from project04_row1_boundaries.tests.test_cli import ROW2_MARK, _source, request

AP = cli.approved_container()
SCHEMA = AP.schemas[cli.RULESET]
REG = SCHEMA.registry
_RATIONAL = {"width", "offset", "start", "end", "span_start", "span_end", "finish", "terminal_start",
             "terminal_end", "t"}


def _fractions(value):
    if isinstance(value, dict):
        return {key: (F(item) if key in _RATIONAL and isinstance(item, (int, F)) and not isinstance(item, bool)
                      else _fractions(item))
                for key, item in value.items()}
    if isinstance(value, list):
        return [_fractions(item) for item in value]
    return value


def document(payload):
    return SCHEMA.encode(_fractions(payload))


class Cases:
    KIND, ENV = "source", None

    @classmethod
    def setUpClass(cls):
        if cls.ENV and not os.environ.get(cls.ENV):
            raise unittest.SkipTest(f"{cls.ENV} is not set: no built executable to test")
        cls.tmp = tempfile.mkdtemp(prefix=f"p04-{cls.KIND}-")
        cls.lab = Lab(pathlib.Path(cls.tmp) / "lab", cls.KIND, cls.ENV).build()
        cls.master = document(request())

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_the_master_example_runs(self):
        result, _ = self.lab.run("row1", self.master, REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        payload = result.output.payload
        self.assertEqual(payload["row1"][0]["column_count"], 26)
        self.assertEqual(payload["terminal"][0]["n1"], 6)
        producer = result.output.provenance["producer"]
        self.assertEqual((producer["component"], producer["interface_version"], producer["artifact_version"]),
                         ("P04", "0.2.0", self.lab.version))

    def test_a_point_off_the_lattice_is_rejected_with_a_problems_csv(self):
        result, _ = self.lab.run("row1", document(request(span_start=F(1, 4))), REG)
        self.assertEqual((result.status, result.exit_code), ("input-rejected", 2))
        self.assertIn("P04.E1", result.error["message"])
        self.assertTrue(result.child_problems_csv.startswith(b"role,kind,line,column,path,text,message\n"))
        self.assertIn(b"P04.E1", result.child_problems_csv)

    def test_a_shared_source_is_kept_once(self):
        payload = request()
        payload["sources"] = [
            _source("lat", "Lattice", "lattice_id", "row1", "same", "origin"),
            _source("piece", "Piece", "piece_id", "M", "same", "origin",
                    source_table="Lattice", source_column="lattice_id"),
        ]
        result, _ = self.lab.run("row1", document(payload), REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        refs = [ref for ref in result.output.payload["sources"] if ref["derived_table"] == "Row1"]
        self.assertEqual(len(refs), 1)
        self.assertEqual(refs[0]["source_key"][0]["text"], "origin")

    def test_m_prime_under_s_refuses_the_coarse_lattice(self):
        result, _ = self.lab.run("row1", document(request(mode="S", row_a=ROW2_MARK)), REG)
        self.assertEqual(result.exit_code, 2)
        self.assertIn("w/n", result.error["message"])
        self.assertIn(b"P04.E1", result.child_problems_csv)


class Tampering:
    KIND, ENV = "source", None

    def setUp(self):
        if self.ENV and not os.environ.get(self.ENV):
            self.skipTest(f"{self.ENV} is not set: no built executable to test")
        self._tmp = tempfile.TemporaryDirectory(prefix=f"p04-tamper-{self.KIND}-")
        self.lab = Lab(pathlib.Path(self._tmp.name) / "lab", self.KIND, self.ENV).build()
        self.data = document(request())

    def tearDown(self):
        self._tmp.cleanup()

    def files(self):
        return sorted(p for p in self.lab.folder.rglob("*") if p.is_file())

    def refused_with(self, kind):
        result, _ = self.lab.run("row1", self.data, REG)
        self.assertEqual((result.status, result.exit_code), ("refused", None))
        self.assertIn(kind, {f.kind for f in result.findings})

    def test_intact_artifact_runs(self):
        self.assertEqual(list(verify_artifact(self.lab.approved, self.lab.artifacts)[0]), [])
        self.assertEqual(self.lab.run("row1", self.data, REG)[0].status, "ok")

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
    KIND, ENV = "native", "P04_EXE_ARTIFACT"


class NativeOnedirTampering(Tampering, unittest.TestCase):
    KIND, ENV = "native", "P04_EXE_ARTIFACT"


class SourceProvenance(unittest.TestCase):
    def test_the_package_reports_artifact_version_source(self):
        tmp = tempfile.TemporaryDirectory(prefix="p04-prov-")
        self.addCleanup(tmp.cleanup)
        folder = pathlib.Path(tmp.name)
        source = folder / "in.json"
        output = folder / "out.json"
        source.write_bytes(document(request()))
        self.assertEqual(cli.main(["row1", "--input", str(source), "--output", str(output)]), 0)
        decoded = SCHEMA.decode(output.read_bytes(), require_canonical=True)
        self.assertEqual(decoded.provenance["producer"]["artifact_version"], "source")
        self.assertEqual(sha256_hex(source.read_bytes()), decoded.provenance["inputs"][0]["sha256"])


if __name__ == "__main__":
    unittest.main()
