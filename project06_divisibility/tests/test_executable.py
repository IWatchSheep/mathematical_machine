"""PROJECT-06 through INFRA-02: the source launcher, and the native executable when P06_EXE_ARTIFACT is set."""

import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

from machine_exchange import sha256_hex
from machine_runner import verify_artifact

from project06_divisibility import cli
from project06_divisibility.tests.artifact_lab import Lab
from project06_divisibility.tests.test_cli import _source, integer_row, master, pair_row, request, wire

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
        cls.tmp = tempfile.mkdtemp(prefix=f"p06-{cls.KIND}-")
        cls.lab = Lab(pathlib.Path(cls.tmp) / "lab", cls.KIND, cls.ENV).build()
        cls.master = document(master())

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_the_master_arithmetic_runs(self):
        result, _ = self.lab.run("arithmetic", self.master, REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        payload = result.output.payload
        classes = {row["integer_id"]: row for row in payload["classes"]}
        self.assertEqual(classes["n1"]["class"], "composite")
        self.assertEqual((classes["n1"]["tau"], classes["n1"]["omega"], classes["n1"]["b"], classes["n1"]["squarefree"]),
                         (4, 2, 4, True))
        self.assertEqual((classes["ell"]["tau"], classes["ell"]["b"], classes["ell"]["squarefree"]), (6, 4, False))
        self.assertEqual(classes["n"]["class"], "prime")
        check = payload["pair_checks"][0]
        self.assertTrue(check["cycle_count_supplied"])
        self.assertEqual(check["product_integer_id"], "ell")
        self.assertTrue(check["is_coprime_pair_of_product"])
        producer = result.output.provenance["producer"]
        self.assertEqual((producer["component"], producer["interface_version"], producer["artifact_version"]),
                         ("P06", "0.2.0", self.lab.version))

    def test_one_has_no_prime_power(self):
        result, _ = self.lab.run("arithmetic", document(request((integer_row("unit", 1, "other"),))), REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        self.assertEqual(result.output.payload["classes"][0]["class"], "unit")
        self.assertEqual(result.output.payload["prime_powers"], [])

    def test_two_cycle_counts_omit_the_product_integer(self):
        payload = request(
            (integer_row("m", 4, "row-units"), integer_row("n", 3, "row-units"),
             integer_row("ell-a", 12, "cycle-count"), integer_row("ell-b", 12, "cycle-count")),
            (pair_row("row-pair", "m", "n"),),
        )
        result, _ = self.lab.run("arithmetic", document(payload), REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        check = result.output.payload["pair_checks"][0]
        self.assertFalse(check["cycle_count_supplied"])
        self.assertNotIn("product_integer_id", check)

    def _direct(self, payload, name):
        """Schema-invalid input never reaches a child through the runner, so call the artifact itself."""

        folder = pathlib.Path(self.tmp) / name
        folder.mkdir()
        source, output = folder / "in.json", folder / "out.json"
        source.write_bytes(wire(payload))
        if self.KIND == "source":
            code = cli.main(["arithmetic", "--input", str(source), "--output", str(output)])
        else:
            exe = self.lab.folder / "project06_v1.0.0.exe"
            code = subprocess.run([str(exe), "arithmetic", "--input", str(source), "--output", str(output)],
                                  capture_output=True, check=False).returncode
        report = pathlib.Path(str(output) + ".problems.csv").read_bytes()
        return code, output.read_bytes(), report

    def test_a_nonpositive_value_names_p06_e1_and_keeps_the_sorter_sentence(self):
        code, document_bytes, report = self._direct(request((integer_row("n1", 0, "terminal-count"),)), "zero")
        self.assertEqual(code, 2)
        self.assertIn(b"POS needs an integer >= 1", document_bytes)
        self.assertIn(b"P06.E1", document_bytes)
        self.assertIn(b"POS needs an integer >= 1", report)
        self.assertIn(b"P06.E1", report)

    def test_a_repeated_integer_id_names_p06_e1(self):
        payload = request((integer_row("n1", 6, "terminal-count"), integer_row("n1", 6, "terminal-count")))
        code, document_bytes, report = self._direct(payload, "same")
        self.assertEqual(code, 2)
        self.assertIn(b"duplicate", document_bytes)
        self.assertIn(b"P06.E1", document_bytes)
        self.assertIn(b"P06.E1", report)

    def test_a_bool_is_not_labeled_p06_e1(self):
        raw = wire(request((integer_row("n1", 6, "terminal-count"),))).replace(b'"value":6', b'"value":true', 1)
        folder = pathlib.Path(self.tmp) / "bool"
        folder.mkdir()
        source, output = folder / "in.json", folder / "out.json"
        source.write_bytes(raw)
        if self.KIND == "source":
            code = cli.main(["arithmetic", "--input", str(source), "--output", str(output)])
        else:
            exe = self.lab.folder / "project06_v1.0.0.exe"
            code = subprocess.run([str(exe), "arithmetic", "--input", str(source), "--output", str(output)],
                                  capture_output=True, check=False).returncode
        self.assertEqual(code, 2)
        document_bytes = output.read_bytes()
        self.assertNotIn(b"P06.E1", document_bytes)
        self.assertNotIn(b"P06.E1", pathlib.Path(str(output) + ".problems.csv").read_bytes())

    def test_the_selected_cycle_source_is_copied_onto_the_pair_check(self):
        payload = master()
        payload["sources"] = [
            _source("term", "n1", "terminal_span", "TerminalSpan", "span"),
            _source("cycle", "ell", "cycle", "M2", "cycle"),
            _source("width-m", "m", "row_units", "RowUnits", "m"),
            _source("width-n", "n", "row_units", "RowUnits", "n"),
        ]
        result, _ = self.lab.run("arithmetic", document(payload), REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        refs = result.output.payload["sources"]
        pair = [ref for ref in refs if ref["derived_table"] == "PairCheck"]
        self.assertEqual({ref["source_table"] for ref in pair}, {"RowUnits", "M2"})
        self.assertTrue(all(ref["source_document_sha256"] == "ab" * 32 for ref in refs))
        self.assertTrue(all(ref["derived_table"] != "PairCheck" or ref["source_table"] != "TerminalSpan" for ref in refs))


class Tampering:
    KIND, ENV = "source", None

    def setUp(self):
        if self.ENV and not os.environ.get(self.ENV):
            self.skipTest(f"{self.ENV} is not set: no built executable to test")
        self._tmp = tempfile.TemporaryDirectory(prefix=f"p06-tamper-{self.KIND}-")
        self.lab = Lab(pathlib.Path(self._tmp.name) / "lab", self.KIND, self.ENV).build()
        self.data = document(master())

    def tearDown(self):
        self._tmp.cleanup()

    def files(self):
        return sorted(p for p in self.lab.folder.rglob("*") if p.is_file())

    def refused_with(self, kind):
        result, _ = self.lab.run("arithmetic", self.data, REG)
        self.assertEqual((result.status, result.exit_code), ("refused", None))
        self.assertIn(kind, {f.kind for f in result.findings})

    def test_intact_artifact_runs(self):
        self.assertEqual(list(verify_artifact(self.lab.approved, self.lab.artifacts)[0]), [])
        self.assertEqual(self.lab.run("arithmetic", self.data, REG)[0].status, "ok")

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
    KIND, ENV = "native", "P06_EXE_ARTIFACT"


class NativeOnedirTampering(Tampering, unittest.TestCase):
    KIND, ENV = "native", "P06_EXE_ARTIFACT"


class SourceProvenance(unittest.TestCase):
    def test_the_package_reports_artifact_version_source(self):
        tmp = tempfile.TemporaryDirectory(prefix="p06-prov-")
        self.addCleanup(tmp.cleanup)
        folder = pathlib.Path(tmp.name)
        source = folder / "in.json"
        output = folder / "out.json"
        source.write_bytes(document(request((integer_row("n1", 6, "terminal-count"),))))
        self.assertEqual(cli.main(["arithmetic", "--input", str(source), "--output", str(output)]), 0)
        decoded = SCHEMA.decode(output.read_bytes(), require_canonical=True)
        self.assertEqual(decoded.provenance["producer"]["artifact_version"], "source")
        self.assertEqual(sha256_hex(source.read_bytes()), decoded.provenance["inputs"][0]["sha256"])


if __name__ == "__main__":
    unittest.main()
