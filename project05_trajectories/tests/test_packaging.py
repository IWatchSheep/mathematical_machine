"""PROJECT-05 stage 3: the reuse of PROJECT-01's accepted build and backup procedures.

PROJECT-05's packaging scripts load PROJECT-01's frozen tools as separate module objects and give them
PROJECT-05's names. These tests check that the names are PROJECT-05's, that PROJECT-01's own module objects
keep PROJECT-01's names, and that the reused backup tool writes PROJECT-05's folders in a temporary directory
without touching an existing PROJECT-01 folder.
"""

import importlib.util
import json
import os
import pathlib
import shutil
import stat
import tempfile
import unittest

from machine_exchange import dumps_canonical, sha256_hex
from machine_runner import build_artifact_manifest

ROOT = pathlib.Path(__file__).resolve().parents[2]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BUILD = load("project05_trajectories/packaging/build_exe.py", "p05_build_under_test")
BACKUP = load("project05_trajectories/packaging/backup_artifact.py", "p05_backup_under_test")
P01_BUILD = load("project01_ordered_units/packaging/build_exe.py", "p01_build_plain")
P01_BACKUP = load("project01_ordered_units/packaging/backup_artifact.py", "p01_backup_plain")


class Reuse(unittest.TestCase):
    def test_project05_names(self):
        self.assertEqual(BUILD.B.PACKAGES[-1], "project05_trajectories")
        self.assertEqual(BUILD.B.ENTRY_SOURCE, "project05_trajectories/packaging/exe_entry.py")
        self.assertEqual(BUILD.B.RECIPE_FILES[0], "project05_trajectories/packaging/build_exe.py")
        self.assertEqual((BACKUP.K.COMPONENT, BACKUP.K.PROJECT, BACKUP.K.INDEX_FORMAT),
                         ("P05", "project05", "project05.records-index/1.0.0"))
        self.assertIs(BUILD.B.snapshot.__globals__, vars(BUILD.B))

    def test_project01_modules_keep_project01_names(self):
        self.assertEqual(P01_BUILD.PACKAGES[-1], "project01_ordered_units")
        self.assertEqual(P01_BUILD.ENTRY_SOURCE, "project01_ordered_units/packaging/exe_entry.py")
        self.assertEqual((P01_BACKUP.COMPONENT, P01_BACKUP.PROJECT, P01_BACKUP.INDEX_FORMAT),
                         ("P01", "project01", "project01.records-index/1.0.0"))

    def test_the_reused_files_are_project01s_accepted_bytes(self):
        for rel in ("project01_ordered_units/packaging/build_exe.py",
                    "project01_ordered_units/packaging/requirements-build.txt"):
            accepted = ROOT / "project01_ordered_units/evidence/v1.1.0/final/records"
            accepted = accepted / ("logs/recipe/build_exe.py" if rel.endswith(".py") else "requirements-build.txt")
            self.assertEqual((ROOT / rel).read_bytes(), accepted.read_bytes())

    def test_accepted_core_pins(self):
        for rel, digest in BUILD.CORE_STAGE1_FILES.items():
            self.assertEqual(sha256_hex((ROOT / rel).read_bytes()), digest)
        for rel, digest in BUILD.P04_CORE_FILES.items():
            self.assertEqual(sha256_hex((ROOT / rel).read_bytes()), digest)
        for rel, digest in BUILD.P03_CORE_FILES.items():
            self.assertEqual(sha256_hex((ROOT / rel).read_bytes()), digest)
        for rel, digest in BUILD.P02_CORE_FILES.items():
            self.assertEqual(sha256_hex((ROOT / rel).read_bytes()), digest)
        self.assertEqual(BUILD.CORE_STAGE1, "e3b1006e9f8a1a6666992b64d1d59a605af4beffdf634f0e5e5ec451454bb2d7")


class ReusedBackup(unittest.TestCase):
    RECORDS = {"source_commit.txt": "c\n", "build_record.json": "{}", "build_env_packages.csv": "p,v\n",
               "requirements-build.txt": "pyinstaller==6.22.3\n", "verification_results.csv": "r\n",
               "container_fingerprints.csv": "c\n", "sorter_fingerprint.csv": "s\n"}

    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="p05bak-"))
        self.release = self.tmp / "dist" / "project05" / "v1.0.0"
        folder = self.release / "project05_v1.0.0"
        (folder / "_internal").mkdir(parents=True)
        (folder / "project05_v1.0.0.exe").write_bytes(b"MZ")
        (folder / "_internal" / "python315.dll").write_bytes(b"lib")
        manifest = build_artifact_manifest(folder, component="P05", interface_version="0.2.0", artifact_version="1.0.0",
                                           entry="project05_v1.0.0.exe", launcher="native",
                                           build={"source_commit": "t", "recipe": "t", "python_version": "t",
                                                  "packaging_tool": "t"})
        (self.release / "manifest.json").write_bytes(manifest)
        self.digest = sha256_hex(manifest)
        self.records = self.tmp / "records"
        self.records.mkdir()
        for name, text in self.RECORDS.items():
            (self.records / name).write_text(text, encoding="utf-8")
        self.index = BACKUP.build_index(self.release, self.records, self.digest)
        self.index_sha = sha256_hex(self.index)

    def tearDown(self):
        shutil.rmtree(self.tmp, onexc=lambda f, p, _: (os.chmod(p, stat.S_IWRITE), f(p)))

    def test_backup_into_project05_folders(self):
        self.assertEqual(json.loads(self.index)["format"], "project05.records-index/1.0.0")
        dest = self.tmp / "backup"
        (dest / "project01" / "v1.1.0").mkdir(parents=True)
        (dest / "project01" / "v1.1.0" / "keep.txt").write_text("untouched", encoding="utf-8")
        ok, report = BACKUP.backup(self.release, self.records, self.index, self.index_sha, self.digest, dest)
        self.assertTrue(ok, report)
        self.assertTrue((dest / "project05" / "v1.0.0" / "project05_v1.0.0" / "project05_v1.0.0.exe").is_file())
        self.assertEqual((dest / "project01" / "v1.1.0" / "keep.txt").read_text(encoding="utf-8"), "untouched")
        self.assertTrue(BACKUP.verify(dest, "1.0.0", self.digest, self.index_sha)[0])

    def test_a_project01_index_is_refused(self):
        other = json.loads(self.index)
        other["format"] = "project01.records-index/1.0.0"
        data = dumps_canonical(other)
        with self.assertRaises(BACKUP.BackupRefused):
            BACKUP.backup(self.release, self.records, data, sha256_hex(data), self.digest, self.tmp / "b2")


if __name__ == "__main__":
    unittest.main()
