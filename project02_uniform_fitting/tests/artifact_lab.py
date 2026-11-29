"""Artifacts of PROJECT-02 for the INFRA-02 runner, in a throw-away folder (as PROJECT-01's artifact_lab).

- source launcher (always): one entry script that imports the package from this repository and calls
  cli.main; artifact version 0.0.0 marks a test artifact, never an accepted one; its manifest covers only
  the entry script;
- native executable (stage 3): a copy of a built dist version folder given by P02_EXE_ARTIFACT.
"""

import os
import pathlib
import shutil

from machine_exchange import sha256_hex
from machine_runner import (ApprovedArtifact, Runner, build_artifact_manifest, build_call_manifest,
                            load_call_manifest, parse_artifact_manifest)

ROOT = pathlib.Path(__file__).resolve().parents[2]
SOURCE_LAB_VERSION = "0.0.0"
COMPONENT, PROJECT, INTERFACE = "P02", "project02", "1.0.0"
ENTRY = '''import sys
sys.path.insert(0, @ROOT@)
from project02_uniform_fitting.cli import main
sys.exit(main(sys.argv[1:], artifact_version="@VERSION@"))
'''


class Lab:
    def __init__(self, root, kind="source", exe_env=None):
        self.root, self.kind, self.exe_env = pathlib.Path(root), kind, exe_env
        self.artifacts, self.runs = self.root / "artifacts", self.root / "runs"
        self.runner = self.approved = self.version = self.folder = self.manifest_path = None

    def build(self):
        if self.kind == "source":
            self.version = SOURCE_LAB_VERSION
            base = f"dist/{PROJECT}/v{self.version}"
            folder = self.artifacts / base / f"{PROJECT}_v{self.version}"
            folder.mkdir(parents=True)
            (folder / "p02_entry.py").write_text(
                ENTRY.replace("@ROOT@", repr(str(ROOT))).replace("@VERSION@", self.version), encoding="utf-8")
            manifest = build_artifact_manifest(
                folder, component=COMPONENT, interface_version=INTERFACE, artifact_version=self.version,
                entry="p02_entry.py", launcher="python",
                build={"source_commit": "working tree", "recipe": "project02_uniform_fitting/tests/artifact_lab.py",
                       "python_version": "the runner's interpreter", "packaging_tool": "none (source launcher)"})
            (self.artifacts / base / "manifest.json").write_bytes(manifest)
        else:
            source = pathlib.Path(os.environ[self.exe_env])
            manifest = (source / "manifest.json").read_bytes()
            self.version = parse_artifact_manifest(manifest)["artifact_version"]
            base = f"dist/{PROJECT}/v{self.version}"
            shutil.copytree(source, self.artifacts / base)
            folder = self.artifacts / base / f"{PROJECT}_v{self.version}"
        self.folder, self.manifest_path = folder, self.artifacts / base / "manifest.json"
        self.approved = ApprovedArtifact(COMPONENT, INTERFACE, self.version, f"{base}/manifest.json",
                                         f"{base}/{PROJECT}_v{self.version}", sha256_hex(manifest))
        call = build_call_manifest("project02-tests", "1.0.0", [self.approved])
        (self.root / "call.json").write_bytes(call)
        self.runs.mkdir(parents=True)
        self.runner = Runner(load_call_manifest(self.root / "call.json", sha256_hex(call)), self.artifacts, self.runs,
                             timeout_seconds=120)
        return self

    def run(self, command, request, registry):
        invocation = self.runner.prepare(COMPONENT, request, command=command)
        return self.runner.execute(invocation, request, input_registry=registry, output_registry=registry), invocation
