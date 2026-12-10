"""Candidate executable tests for P02, P04, P07, P08 and P09.

These are the native behavior tests. They are not a substitute for the historical
executable tests, and they do not import an accepted ``cli`` as the program under test.
Each class skips until its own ``P0N_CANDIDATE_EXE`` variable names a staged release
folder (the directory that contains ``manifest.json`` and the onedir folder).

``P0N_EXE_ARTIFACT`` stays the gate for the accepted artifacts. Setting it does not
select these tests, and these tests do not read or modify an accepted ``dist/`` tree.

Nothing in this module starts PyInstaller. While the variables are unset, no candidate
process is started. When a variable is set, the tests copy that folder and run it
through the accepted runner on the stored master-example inputs and the approved
negative fixtures. Fault cases mutate the copy only.
"""

import copy
import importlib
import json
import os
import pathlib
import re
import shutil
import tempfile
import textwrap
import unittest

from machine_exchange import sha256_hex
from machine_runner import (ApprovedArtifact, Runner, build_artifact_manifest, build_call_manifest,
                            load_call_manifest, parse_artifact_manifest)

ROOT = pathlib.Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "project10_integrated_coordinator" / "evidence" / "compatibility"

# Distinct from the historical P0N_EXE_ARTIFACT variables.
ENVIRONMENTS = {
    "P02": "P02_CANDIDATE_EXE",
    "P04": "P04_CANDIDATE_EXE",
    "P07": "P07_CANDIDATE_EXE",
    "P08": "P08_CANDIDATE_EXE",
    "P09": "P09_CANDIDATE_EXE",
}
MASTER = {
    "P02": ("fit-rows", "skeleton"),
    "P04": ("row1",),
    "P07": ("journey",),
    "P08": ("outcome", "catalogue"),
    "P09": ("project", "correspond"),
}
LOSS_WITNESSES = ("TW", "SH", "FS", "AT", "CP", "GR", "VL", "ALL")

_STAND_IN = textwrap.dedent("""\
    import pathlib
    import sys
    import time
    mode = pathlib.Path(__file__).with_name("mode.txt").read_text(encoding="ascii").strip()
    output = pathlib.Path(sys.argv[sys.argv.index("--output") + 1])
    if mode == "malformed":
        output.write_bytes(b"{")
        raise SystemExit(0)
    if mode == "crash":
        output.write_bytes(b'{"not":"trusted"}')
        raise SystemExit(9)
    if mode == "timeout":
        time.sleep(30)
        raise SystemExit(0)
    raise SystemExit(9)
    """)


def require_runs(name, component, command):
    """Stored records for one command. Absence is a failed acceptance test, not a skip."""
    runs = EVIDENCE / name / "runs"
    if not runs.is_dir():
        raise AssertionError(f"mandatory evidence run {name} is absent")
    found = []
    for folder in runs.iterdir():
        record_path = folder / "run_record.json"
        if not record_path.is_file():
            continue
        record = json.loads(record_path.read_text(encoding="utf-8"))["payload"]
        if record["component"] == component and record["command"] == command:
            found.append(folder)
    if not found:
        raise AssertionError(f"mandatory evidence {name} has no {component} {command} record")
    return found


def require_replay(component, evidence, commands):
    """Every listed command must have at least one stored record. An empty list fails."""
    if not commands:
        raise AssertionError(f"mandatory {component} replay has no commands")
    return [(command, require_runs(evidence, component, command)) for command in commands]


class CandidateRelease:
    """A copy of one staged candidate release, addressed by the call manifest."""

    def __init__(self, root, component, spec):
        self.root = pathlib.Path(root)
        self.component = component
        self.spec = spec
        self.artifacts = self.root / "artifacts"
        self.runs = self.root / "runs"
        source = pathlib.Path(os.environ[ENVIRONMENTS[component]])
        manifest_bytes = (source / "manifest.json").read_bytes()
        parsed = parse_artifact_manifest(manifest_bytes)
        expected = (component, spec.interface, spec.version, "native")
        got = (parsed["component"], parsed["interface_version"], parsed["artifact_version"], parsed["launcher"])
        if got != expected:
            raise AssertionError(f"{ENVIRONMENTS[component]} manifest is {got}, expected {expected}")
        version = parsed["artifact_version"]
        base = f"dist/{spec.project}/v{version}"
        shutil.copytree(source, self.artifacts / base)
        self.folder = self.artifacts / base / f"{spec.project}_v{version}"
        self.manifest_path = self.artifacts / base / "manifest.json"
        self.manifest = parsed
        self.approved = ApprovedArtifact(
            component, spec.interface, version, f"{base}/manifest.json",
            f"{base}/{spec.project}_v{version}", sha256_hex(manifest_bytes))
        call = build_call_manifest(f"{component}-candidate-exe", "1.0.0", [self.approved])
        (self.root / "call.json").write_bytes(call)
        self.runs.mkdir(parents=True)
        self.runner = Runner(load_call_manifest(self.root / "call.json", sha256_hex(call)),
                             self.artifacts, self.runs, timeout_seconds=120)
        module = importlib.import_module(f"{spec.package}.{spec.candidate_module}")
        self.module = module
        self.schema = module.approved_container().fresh().schemas[module.RULESET]
        self.registry = self.schema.registry

    def run(self, command, data, timeout=None):
        return self.runner.run(self.component, data, input_registry=self.registry,
                               output_registry=self.registry, command=command, timeout_seconds=timeout)


def _spec(component):
    from tools.candidate_packaging import SPECS
    return SPECS[component]


class _Gated(unittest.TestCase):
    component = ""

    @classmethod
    def setUpClass(cls):
        env = ENVIRONMENTS[cls.component]
        if not os.environ.get(env):
            raise unittest.SkipTest(f"{env} is not set: the candidate executable is not built")
        cls._tmp = tempfile.TemporaryDirectory(prefix=f"{cls.component.lower()}-candidate-exe-")
        cls.lab = CandidateRelease(cls._tmp.name, cls.component, _spec(cls.component))

    @classmethod
    def tearDownClass(cls):
        holder = getattr(cls, "_tmp", None)
        if holder is not None:
            holder.cleanup()

    def encoded(self, payload):
        return self.lab.schema.encode(payload)

    def payload_from(self, evidence, command):
        folders = require_runs(evidence, self.component, command)
        self.assertEqual(len(folders), 1)
        return self.lab.schema.decode((folders[0] / "input.json").read_bytes(), require_canonical=True).payload

    def assert_rejected(self, command, payload, text):
        result = self.lab.run(command, self.encoded(payload))
        self.assertEqual((result.status, result.exit_code), ("input-rejected", 2), result.failures)
        self.assertIn(text, result.error["message"])
        return result


class _Behavior(_Gated):
    def test_master_requests_match_the_stored_payloads(self):
        spec = self.lab.spec
        for command, folders in require_replay(self.component, "R-M", MASTER[self.component]):
            for folder in folders:
                with self.subTest(command=command, run=folder.name):
                    data = (folder / "input.json").read_bytes()
                    expected = self.lab.schema.decode((folder / "output.json").read_bytes(),
                                                      require_canonical=True).payload
                    result = self.lab.run(command, data)
                    self.assertEqual((result.status, result.exit_code), ("ok", 0),
                                     (result.failures, result.stderr_tail))
                    self.assertEqual(result.output.payload, expected)
                    producer = result.output.provenance["producer"]
                    self.assertEqual((producer["component"], producer["interface_version"],
                                      producer["artifact_version"]),
                                     (self.component, spec.interface, spec.version))


class P02Behavior(_Behavior):
    component = "P02"

    def test_two_fixture_documents_on_one_row_are_refused(self):
        payload = self.payload_from("R-M", "fit-rows")
        ref = next(item for item in payload["sources"] if item["origin"] == "fixture")
        payload["sources"].append(dict(ref, ref_id=ref["ref_id"] + ".other", source_document_sha256="0" * 64))
        self.assert_rejected("fit-rows", payload, "different fixture documents")


class P04Behavior(_Behavior):
    component = "P04"

    def test_the_row1_lattice_is_published_with_its_source(self):
        folders = require_runs("R-M", "P04", "row1")
        self.assertEqual(len(folders), 1)
        data = (folders[0] / "input.json").read_bytes()
        incoming = self.lab.schema.decode(data, require_canonical=True).payload
        result = self.lab.run("row1", data)
        self.assertEqual(result.status, "ok", result.failures)
        payload = result.output.payload
        self.assertEqual(payload["lattice"], incoming["lattice"])
        refs = [ref for ref in payload["sources"] if ref["derived_table"] == "Lattice"]
        self.assertEqual({(ref["role"], ref["source_table"], ref["origin"]) for ref in refs},
                         {("row1_lattice", "M1", "upstream"), ("piece", "Piece", "fixture")})


class P07Behavior(_Behavior):
    component = "P07"

    def test_two_fixture_documents_on_one_row_are_refused(self):
        payload = self.payload_from("R-M", "journey")
        ref = next(item for item in payload["sources"] if item["origin"] == "fixture")
        payload["sources"].append(dict(ref, ref_id=ref["ref_id"] + ".other", source_document_sha256="0" * 64))
        self.assert_rejected("journey", payload, "different fixture documents")


class P08Behavior(_Behavior):
    component = "P08"

    def _episode_curve_ref(self, payload, **change):
        curve = next(ref for ref in payload["sources"] if ref["derived_table"] == "Curve")
        episode = next(ref for ref in payload["sources"] if ref["derived_table"] == "Episode")
        ref = dict(copy.deepcopy(curve), ref_id="episode.terminal_curve", derived_table="Episode",
                   derived_key=episode["derived_key"])
        ref.update(change)
        return ref

    def test_without_the_episode_curve_ref_the_outcome_is_success(self):
        """D-3: artifact 1.0.1 computes when the request has no episode terminal_curve SourceRef."""
        payload = self.payload_from("R-M", "outcome")
        self.assertFalse([ref for ref in payload["sources"]
                          if ref["derived_table"] == "Episode" and ref["role"] == "terminal_curve"])
        result = self.lab.run("outcome", self.encoded(payload))
        self.assertEqual(result.status, "ok", result.failures)
        self.assertEqual(result.output.payload["outcome"][0]["outcome"], "success")
        self.assertEqual(result.output.provenance["producer"]["artifact_version"], "1.0.1")

    def test_a_mismatched_episode_curve_ref_is_refused(self):
        payload = self.payload_from("R-M", "outcome")
        key = [dict(part, text="elsewhere") if part["column"] == "curve_id" else part
               for part in self._episode_curve_ref(payload)["source_key"]]
        payload["sources"].append(self._episode_curve_ref(payload, source_key=key))
        self.assert_rejected("outcome", payload, "episode's terminal curve")

    def test_a_curve_without_its_source_ref_is_refused(self):
        payload = self.payload_from("R-M", "outcome")
        payload["sources"] = [ref for ref in payload["sources"] if ref["derived_table"] != "Curve"]
        self.assert_rejected("outcome", payload, "no SourceRef to one upstream curve")

    def test_two_fixture_documents_on_one_row_are_refused(self):
        payload = self.payload_from("R-M", "outcome")
        ref = next(item for item in payload["sources"] if item["origin"] == "fixture")
        payload["sources"].append(dict(ref, ref_id=ref["ref_id"] + ".other", source_document_sha256="0" * 64))
        self.assert_rejected("outcome", payload, "different fixture documents")


class P09Behavior(_Behavior):
    component = "P09"

    def test_losses_requests_match_the_stored_payloads(self):
        if not LOSS_WITNESSES:
            self.fail("mandatory PROJECT-09 loss witnesses are not listed")
        for witness, folders in ((witness, require_runs(f"R-{witness}", "P09", "losses"))
                                 for witness in LOSS_WITNESSES):
            for folder in folders:
                with self.subTest(witness=witness):
                    data = (folder / "input.json").read_bytes()
                    expected = self.lab.schema.decode((folder / "output.json").read_bytes(),
                                                      require_canonical=True).payload
                    result = self.lab.run("losses", data)
                    self.assertEqual((result.status, result.exit_code), ("ok", 0), result.failures)
                    self.assertEqual(result.output.payload, expected)
                    producer = result.output.provenance["producer"]
                    self.assertEqual(producer["artifact_version"], "1.1.0")
                    self.assertEqual(producer["interface_version"], "0.3.0")

    def test_a_staircase_or_foreign_height_is_refused(self):
        payload = self.payload_from("R-TW", "losses")
        payload["heights"] = [dict(row, curve_id="other") if row["k"] == 0 else row for row in payload["heights"]]
        result = self.lab.run("losses", self.encoded(payload))
        self.assertEqual(result.exit_code, 2, result.failures)
        self.assertIsNone(result.output)

    def test_a_row1_lattice_without_its_routed_ref_is_refused(self):
        payload = self.payload_from("R-TW", "losses")
        payload["sources"] = [ref for ref in payload["sources"] if ref["derived_table"] != "Row1Lattice"]
        result = self.lab.run("losses", self.encoded(payload))
        self.assertEqual(result.exit_code, 2, result.failures)
        self.assertIsNone(result.output)

    def test_heights_without_their_routed_refs_are_refused(self):
        payload = self.payload_from("R-TW", "losses")
        payload["sources"] = [ref for ref in payload["sources"] if ref["derived_table"] != "HeightSample"]
        result = self.lab.run("losses", self.encoded(payload))
        self.assertEqual(result.exit_code, 2, result.failures)
        self.assertIsNone(result.output)


class _Faults(_Gated):
    """E-F.2 faults against a fresh copy per test. The staged folder and every accepted dist tree stay untouched."""

    @classmethod
    def setUpClass(cls):
        env = ENVIRONMENTS[cls.component]
        if not os.environ.get(env):
            raise unittest.SkipTest(f"{env} is not set: the candidate executable is not built")

    def setUp(self):
        self._one = tempfile.TemporaryDirectory(prefix=f"{self.component.lower()}-candidate-fault-")
        self.lab = CandidateRelease(self._one.name, self.component, _spec(self.component))

    def tearDown(self):
        self._one.cleanup()

    def first_input(self):
        command = MASTER[self.component][0]
        folders = require_runs("R-M", self.component, command)
        return command, (folders[0] / "input.json").read_bytes()

    def test_a_modified_file_is_refused_before_execution(self):
        target = next(path for path in self.lab.folder.rglob("*") if path.is_file())
        data = bytearray(target.read_bytes())
        data[len(data) // 2] ^= 0x01
        target.write_bytes(bytes(data))
        command, payload = self.first_input()
        result = self.lab.run(command, payload)
        self.assertEqual((result.status, result.exit_code), ("refused", None))
        self.assertIn("modified-file", {item.kind for item in result.findings})
        self.assertIsNone(result.output)

    def test_a_missing_executable_is_refused_before_execution(self):
        entry = self.lab.folder / self.lab.manifest["entry"]
        entry.unlink()
        command, payload = self.first_input()
        result = self.lab.run(command, payload)
        self.assertEqual((result.status, result.exit_code), ("refused", None))
        self.assertIn("missing-file", {item.kind for item in result.findings})

    def test_an_unexpected_file_is_refused_before_execution(self):
        (self.lab.folder / "extra.dll").write_bytes(b"not part of the artifact")
        command, payload = self.first_input()
        result = self.lab.run(command, payload)
        self.assertEqual((result.status, result.exit_code), ("refused", None))
        self.assertIn("unexpected-file", {item.kind for item in result.findings})

    def test_an_altered_manifest_is_refused_before_execution(self):
        path = self.lab.manifest_path
        path.write_bytes(path.read_bytes().replace(b'"artifact_version":"', b'"artifact_version":"9', 1))
        command, payload = self.first_input()
        result = self.lab.run(command, payload)
        self.assertEqual((result.status, result.exit_code), ("refused", None))
        self.assertIn("manifest-digest-mismatch", {item.kind for item in result.findings})

    def test_an_incompatible_schema_version_is_not_executed(self):
        command, payload = self.first_input()
        mutated, count = re.subn(br'"schema_version":"[0-9]+\.[0-9]+\.[0-9]+"',
                                 b'"schema_version":"9.9.9"', payload, count=1)
        self.assertEqual(count, 1)
        result = self.lab.run(command, mutated)
        self.assertEqual((result.status, result.exit_code), ("refused", None))
        self.assertIn("not executed", result.failures[0])
        self.assertIsNone(result.output)

    def test_a_stale_output_file_is_not_read(self):
        import machine_runner.runner as runner_module
        command, payload = self.first_input()
        stale_dir = self.lab.runs / "stale"
        stale_dir.mkdir()
        stale = b"stale output from an earlier run"
        (stale_dir / "output.json").write_bytes(stale)
        original = runner_module.tempfile.mkdtemp
        runner_module.tempfile.mkdtemp = lambda **_kw: str(stale_dir)
        try:
            result = self.lab.run(command, payload)
        finally:
            runner_module.tempfile.mkdtemp = original
        self.assertEqual((result.status, result.exit_code), ("refused", None))
        self.assertIsNone(result.output)
        self.assertIn("not empty before the run", result.failures[0])
        self.assertEqual((stale_dir / "output.json").read_bytes(), stale)

    def _stand_in(self, mode):
        """A disposable copy whose entry is a fault stand-in. The staged executable is not modified."""
        folder = self.lab.root / f"stand-in-{mode}"
        folder.mkdir()
        (folder / "mode.txt").write_text(mode + "\n", encoding="ascii")
        (folder / "fault_entry.py").write_text(_STAND_IN, encoding="utf-8")
        spec = self.lab.spec
        manifest = build_artifact_manifest(
            folder, component=self.component, interface_version=spec.interface,
            artifact_version=spec.version, entry="fault_entry.py", launcher="python",
            build={"source_commit": "fault-injection copy; not a candidate executable",
                   "recipe": "tools/candidate_executable_tests.py",
                   "python_version": "the runner's interpreter",
                   "packaging_tool": "none (fault stand-in)"})
        base = self.lab.root / "stand-in-artifacts" / mode
        release = base / "dist" / spec.project / f"v{spec.version}"
        target = release / f"{spec.project}_v{spec.version}"
        shutil.copytree(folder, target)
        (release / "manifest.json").write_bytes(manifest)
        relative = f"dist/{spec.project}/v{spec.version}"
        approved = ApprovedArtifact(
            self.component, spec.interface, spec.version, f"{relative}/manifest.json",
            f"{relative}/{spec.project}_v{spec.version}", sha256_hex(manifest))
        call = build_call_manifest(f"{self.component}-fault-{mode}", "1.0.0", [approved])
        call_path = base / "call.json"
        call_path.write_bytes(call)
        runs = base / "runs"
        runs.mkdir(parents=True)
        return Runner(load_call_manifest(call_path, sha256_hex(call)), base, runs, timeout_seconds=120)

    def test_malformed_output_is_not_trusted(self):
        command, payload = self.first_input()
        result = self._stand_in("malformed").run(
            self.component, payload, input_registry=self.lab.registry, output_registry=self.lab.registry,
            command=command)
        self.assertEqual(result.exit_code, 0)
        self.assertNotEqual(result.status, "ok")
        self.assertIsNone(result.output)

    def test_a_timeout_trusts_no_output(self):
        command, payload = self.first_input()
        result = self._stand_in("timeout").run(
            self.component, payload, input_registry=self.lab.registry, output_registry=self.lab.registry,
            command=command, timeout_seconds=1)
        self.assertEqual(result.status, "timeout")
        self.assertIsNone(result.exit_code)
        self.assertIsNone(result.output)
        self.assertIn("not trusted", result.failures[0])

    def test_abnormal_termination_trusts_no_output(self):
        command, payload = self.first_input()
        result = self._stand_in("crash").run(
            self.component, payload, input_registry=self.lab.registry, output_registry=self.lab.registry,
            command=command)
        self.assertEqual(result.status, "crash")
        self.assertEqual(result.exit_code, 9)
        self.assertIsNone(result.output)
        self.assertIn("not trusted", result.failures[0])


class P02Faults(_Faults):
    component = "P02"


class P04Faults(_Faults):
    component = "P04"


class P07Faults(_Faults):
    component = "P07"


class P08Faults(_Faults):
    component = "P08"


class P09Faults(_Faults):
    component = "P09"


def load_tests(loader, _tests, _pattern):
    """Load only the five component classes. The shared bases are not separate suites."""
    suite = unittest.TestSuite()
    for cls in (P02Behavior, P02Faults, P04Behavior, P04Faults, P07Behavior, P07Faults,
                P08Behavior, P08Faults, P09Behavior, P09Faults):
        suite.addTests(loader.loadTestsFromTestCase(cls))
    return suite
