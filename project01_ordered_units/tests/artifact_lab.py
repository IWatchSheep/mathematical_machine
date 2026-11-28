"""Artifacts of PROJECT-01 1.1.0 for the INFRA-02 runner, in a throw-away folder.

Two kinds, run by the same tests (test_runner_store.py):

- **source launcher** (always available, also on Linux): an artifact folder holding one entry script
  that imports the package from this repository and calls ``cli.main``. Its artifact version is
  ``SOURCE_LAB_VERSION`` = 0.0.0, which marks a test artifact, never an accepted one. Its manifest
  covers only the entry script, not the source it imports (a stated limit of source launchers);
- **native executable**: a copy of a built PyInstaller artifact (``dist/project01/v<x>/``: the
  folder ``project01_v<x>/`` and its ``manifest.json`` beside it), given by the environment variable
  ``P01_EXE_ARTIFACT`` (onedir) or ``P01_EXE_ONEFILE`` (onefile). It is copied first, so tampering
  tests never touch the accepted artifact.

The call manifest is built here, and its digest supplied to the runner as trusted configuration.
"""

import os
import pathlib
import shutil

from machine_exchange import sha256_hex
from machine_runner import (ApprovedArtifact, Runner, build_artifact_manifest, build_call_manifest,
                            load_call_manifest, parse_artifact_manifest)

ROOT = pathlib.Path(__file__).resolve().parents[2]
SOURCE_LAB_VERSION = "0.0.0"
COMPONENT = "P01"
ENTRY = '''import sys
sys.path.insert(0, @ROOT@)
from project01_ordered_units.cli import main
sys.exit(main(sys.argv[1:], artifact_version="@VERSION@"))
'''


class Lab:
    def __init__(self, root, kind="source", exe_env=None):
        self.root = pathlib.Path(root)
        self.kind = kind
        self.exe_env = exe_env
        self.artifacts = self.root / "artifacts"
        self.runs = self.root / "runs"
        self.runner = None
        self.approved = None
        self.version = None
        self.folder = None          # the artifact folder inside artifacts/
        self.manifest_path = None

    def build(self):
        if self.kind == "source":
            self.version = SOURCE_LAB_VERSION
            base = f"dist/project01/v{self.version}"
            folder = self.artifacts / base / f"project01_v{self.version}"
            folder.mkdir(parents=True)
            (folder / "p01_entry.py").write_text(
                ENTRY.replace("@ROOT@", repr(str(ROOT))).replace("@VERSION@", self.version), encoding="utf-8")
            manifest = build_artifact_manifest(
                folder, component=COMPONENT, interface_version="1.1.0", artifact_version=self.version,
                entry="p01_entry.py", launcher="python",
                build={"source_commit": "working tree", "recipe": "project01_ordered_units/tests/artifact_lab.py",
                       "python_version": "the runner's interpreter", "packaging_tool": "none (source launcher)"})
            (self.artifacts / base / "manifest.json").write_bytes(manifest)
        else:
            source = pathlib.Path(os.environ[self.exe_env])
            manifest = (source / "manifest.json").read_bytes()
            m = parse_artifact_manifest(manifest)
            self.version = m["artifact_version"]
            base = f"dist/project01/v{self.version}"
            shutil.copytree(source, self.artifacts / base)
            folder = self.artifacts / base / f"project01_v{self.version}"
        self.folder = folder
        self.manifest_path = self.artifacts / base / "manifest.json"
        self.approved = ApprovedArtifact(COMPONENT, "1.1.0", self.version, f"{base}/manifest.json",
                                         f"{base}/project01_v{self.version}", sha256_hex(manifest))
        call = build_call_manifest("project01-tests", "1.0.0", [self.approved])
        (self.root / "call.json").write_bytes(call)
        self.runs.mkdir(parents=True)
        self.runner = Runner(load_call_manifest(self.root / "call.json", sha256_hex(call)), self.artifacts,
                             self.runs, timeout_seconds=120)
        return self

    def run(self, command, request, registry):
        """(result, invocation): one execution; the caller keeps the invocation as the expected identity."""
        invocation = self.runner.prepare(COMPONENT, request, command=command)
        result = self.runner.execute(invocation, request, input_registry=registry, output_registry=registry)
        return result, invocation
