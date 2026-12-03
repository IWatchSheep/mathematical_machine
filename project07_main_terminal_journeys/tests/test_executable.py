"""PROJECT-07 through INFRA-02: the source launcher, and the native executable when P07_EXE_ARTIFACT is set."""

import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

from machine_exchange import sha256_hex
from machine_runner import verify_artifact

from project07_main_terminal_journeys import cli
from project07_main_terminal_journeys.demo import master_request
from project07_main_terminal_journeys.tests.artifact_lab import Lab
from project07_main_terminal_journeys.tests.test_cli import (
    _part, _source, curve_row, knot_rows, request, span_row, terminal_row, wire)

AP = cli.approved_container()
SCHEMA = AP.schemas[cli.RULESET]
REG = SCHEMA.registry


def document(payload):
    return SCHEMA.encode(payload)


def master():
    spans, groups, terminal = master_request()
    return request(groups=groups, spans=tuple(span_row(span) for span in spans), terminal=terminal_row(terminal),
                   curve=curve_row(), knots=knot_rows())


class Cases:
    KIND, ENV = "source", None

    @classmethod
    def setUpClass(cls):
        if cls.ENV and not os.environ.get(cls.ENV):
            raise unittest.SkipTest(f"{cls.ENV} is not set: no built executable to test")
        cls.tmp = tempfile.mkdtemp(prefix=f"p07-{cls.KIND}-")
        cls.lab = Lab(pathlib.Path(cls.tmp) / "lab", cls.KIND, cls.ENV).build()
        cls.master = document(master())

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_the_master_journey_runs(self):
        result, _ = self.lab.run("journey", self.master, REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        payload = result.output.payload
        journey = payload["journey"][0]
        self.assertEqual(journey["status"], "main-journey")
        self.assertEqual(journey["last_index"], 6)
        self.assertEqual(journey["episode_status"], "produced")
        self.assertEqual((payload["episode"][0]["n2"], payload["episode"][0]["n3"], payload["episode"][0]["n1"]),
                         (8, 12, 6))
        self.assertEqual(payload["chains"][0]["cuts"], [8, 20])
        producer = result.output.provenance["producer"]
        self.assertEqual((producer["component"], producer["interface_version"], producer["artifact_version"]),
                         ("P07", "0.2.0", self.lab.version))

    def test_unsorted_consecutive_indices_keep_the_path(self):
        payload = master()
        payload["path"] = list(reversed(payload["path"]))
        result, _ = self.lab.run("journey", document(payload), REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        self.assertEqual(result.output.payload["journey"][0]["last_index"], 6)
        self.assertEqual(result.output.payload["episode"][0]["n2"], 8)

    def _direct(self, payload, name):
        """Schema-invalid input never reaches a child through the runner, so call the artifact itself."""

        folder = pathlib.Path(self.tmp) / name
        folder.mkdir()
        source, output = folder / "in.json", folder / "out.json"
        source.write_bytes(wire(payload))
        if self.KIND == "source":
            code = cli.main(["journey", "--input", str(source), "--output", str(output)])
        else:
            exe = self.lab.folder / "project07_v1.0.0.exe"
            code = subprocess.run([str(exe), "journey", "--input", str(source), "--output", str(output)],
                                  capture_output=True, check=False).returncode
        report = pathlib.Path(str(output) + ".problems.csv").read_bytes()
        return code, output.read_bytes(), report

    def test_a_gap_in_the_path_indices_names_p07_e1(self):
        payload = master()
        last = max(payload["path"], key=lambda row: row["step_index"])
        last["step_index"] = 99
        code, document_bytes, report = self._direct(payload, "gap")
        self.assertEqual(code, 2)
        self.assertIn(b"path index 99 is not consecutive index 6", document_bytes)
        self.assertIn(b"P07.E1", document_bytes)
        self.assertNotIn(b"JourneyResult", document_bytes)
        self.assertIn(b"P07.E1", report)

    def test_a_path_that_does_not_start_at_zero_names_p07_e1(self):
        payload = master()
        for row in payload["path"]:
            row["step_index"] += 1
        code, document_bytes, report = self._direct(payload, "start")
        self.assertEqual(code, 2)
        self.assertIn(b"path index 1 is not consecutive index 0", document_bytes)
        self.assertIn(b"P07.E1", document_bytes)
        self.assertIn(b"P07.E1", report)

    def test_inconsistent_knots_are_refused(self):
        payload = master()
        payload["knots"] = [dict(row) for row in payload["knots"]]
        payload["knots"][1]["column"] = 3
        code, document_bytes, report = self._direct(payload, "knots")
        self.assertEqual(code, 2)
        self.assertIn(b"supplied knots do not match", document_bytes)
        self.assertIn(b"P07.E1", document_bytes)
        self.assertNotIn(b"JourneyResult", document_bytes)
        self.assertIn(b"P07.E1", report)

    def test_a_bool_is_not_labeled_p07_e1(self):
        raw = wire(master()).replace(b'"step_index":0', b'"step_index":true', 1)
        folder = pathlib.Path(self.tmp) / "bool"
        folder.mkdir()
        source, output = folder / "in.json", folder / "out.json"
        source.write_bytes(raw)
        if self.KIND == "source":
            code = cli.main(["journey", "--input", str(source), "--output", str(output)])
        else:
            exe = self.lab.folder / "project07_v1.0.0.exe"
            code = subprocess.run([str(exe), "journey", "--input", str(source), "--output", str(output)],
                                  capture_output=True, check=False).returncode
        self.assertEqual(code, 2)
        document_bytes = output.read_bytes()
        self.assertNotIn(b"P07.E1", document_bytes)
        self.assertNotIn(b"P07.E1", pathlib.Path(str(output) + ".problems.csv").read_bytes())

    def test_a_group_span_source_reaches_the_episode_and_chain(self):
        payload = master()
        span_key = [_part("row_id", "row2"), _part("group_index", 0, "int")]
        step_key = [_part("step", 1, "int")]
        payload["sources"] = [
            _source("span", "GroupSpan", span_key, "group_span", "GroupSpan", span_key),
            _source("step", "StepGroup", step_key, "step_group", "StepGroup", step_key),
        ]
        result, _ = self.lab.run("journey", document(payload), REG)
        self.assertEqual(result.status, "ok", (result.findings, result.failures, result.stderr_tail))
        refs = result.output.payload["sources"]
        for table in ("Episode", "Chain"):
            found = {ref["source_table"] for ref in refs if ref["derived_table"] == table}
            self.assertEqual(found, {"GroupSpan", "StepGroup"})
        self.assertTrue(all(ref["source_document_sha256"] == "ab" * 32 for ref in refs))


class Tampering:
    KIND, ENV = "source", None

    def setUp(self):
        if self.ENV and not os.environ.get(self.ENV):
            self.skipTest(f"{self.ENV} is not set: no built executable to test")
        self._tmp = tempfile.TemporaryDirectory(prefix=f"p07-tamper-{self.KIND}-")
        self.lab = Lab(pathlib.Path(self._tmp.name) / "lab", self.KIND, self.ENV).build()
        self.data = document(master())

    def tearDown(self):
        self._tmp.cleanup()

    def files(self):
        return sorted(p for p in self.lab.folder.rglob("*") if p.is_file())

    def refused_with(self, kind):
        result, _ = self.lab.run("journey", self.data, REG)
        self.assertEqual((result.status, result.exit_code), ("refused", None))
        self.assertIn(kind, {f.kind for f in result.findings})

    def test_intact_artifact_runs(self):
        self.assertEqual(list(verify_artifact(self.lab.approved, self.lab.artifacts)[0]), [])
        self.assertEqual(self.lab.run("journey", self.data, REG)[0].status, "ok")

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
    KIND, ENV = "native", "P07_EXE_ARTIFACT"


class NativeOnedirTampering(Tampering, unittest.TestCase):
    KIND, ENV = "native", "P07_EXE_ARTIFACT"


class SourceProvenance(unittest.TestCase):
    def test_the_package_reports_artifact_version_source(self):
        tmp = tempfile.TemporaryDirectory(prefix="p07-prov-")
        self.addCleanup(tmp.cleanup)
        folder = pathlib.Path(tmp.name)
        source = folder / "in.json"
        output = folder / "out.json"
        source.write_bytes(wire(master()))
        self.assertEqual(cli.main(["journey", "--input", str(source), "--output", str(output)]), 0)
        decoded = SCHEMA.decode(output.read_bytes(), require_canonical=True)
        self.assertEqual(decoded.provenance["producer"]["artifact_version"], "source")
        self.assertEqual(sha256_hex(source.read_bytes()), decoded.provenance["inputs"][0]["sha256"])


if __name__ == "__main__":
    unittest.main()
