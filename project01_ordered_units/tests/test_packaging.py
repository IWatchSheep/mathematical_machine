"""PROJECT-01 1.1.0 packaging tools: the build snapshot (finding P01-R2) and the backup tool.

The snapshot tests use a throw-away git repository (new folder each run), never this repository's
history: a commit is made there, then the working tree is changed, and the selected-commit snapshot
must still hold the committed entry script and recipe.
"""

import importlib.util
import json
import os
import pathlib
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

from machine_exchange import sha256_hex
from machine_runner import build_artifact_manifest, is_link_like

ROOT = pathlib.Path(__file__).resolve().parents[2]


def load(name):
    spec = importlib.util.spec_from_file_location(f"p01_{name}", ROOT / "project01_ordered_units" / "packaging" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


B = load("build_exe")
K = load("backup_artifact")


def _rmtree(path):
    def writable(func, p, _):
        os.chmod(p, stat.S_IWRITE)
        func(p)
    shutil.rmtree(path, onexc=writable)       # git makes its object files read-only on Windows


def git(repo, *args):
    return subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "user.name=test",
                           "-c", "user.email=test@example.invalid", *args],
                          cwd=repo, capture_output=True, text=True, check=True).stdout.strip()


@unittest.skipIf(shutil.which("git") is None, "git is not installed")
class Snapshot(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="p01snap-"))
        self.repo = self.tmp / "repo"
        files = {f"{pkg}/__init__.py": f"# {pkg}\n" for pkg in B.PACKAGES}
        files.update({B.ENTRY_SOURCE: "ENTRY = 'committed'\n",
                      B.RECIPE_FILES[0]: "# build script, committed\n",
                      B.RECIPE_FILES[1]: "pyinstaller==6.22.3 --hash=sha256:00\n",
                      "project01_ordered_units/tests/test_x.py": "# excluded\n"})
        for rel, text in files.items():
            (self.repo / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / rel).write_bytes(text.encode("ascii"))
        git(self.repo, "init", "-q")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "snapshot test")
        self.commit = B.resolve("HEAD", self.repo)

    def tearDown(self):
        _rmtree(self.tmp)

    def take(self, name, source):
        src = self.tmp / name
        src.mkdir()
        B.snapshot(src, source, self.repo)
        return src, dict(B.source_identity(src)[0]), B.source_identity(src)[1]

    def test_the_entry_is_part_of_the_snapshot_and_its_fingerprint(self):
        src, files, fingerprint = self.take("a", self.commit)
        self.assertIn(B.ENTRY_NAME, files)
        self.assertEqual((src / B.ENTRY_NAME).read_bytes(), b"ENTRY = 'committed'\n")
        self.assertNotIn("project01_ordered_units/tests/test_x.py", files)
        self.assertNotIn(B.ENTRY_SOURCE, files)              # packaging/ itself is not bundled
        (src / B.ENTRY_NAME).write_bytes(b"ENTRY = 'other'\n")
        self.assertNotEqual(B.source_identity(src)[1], fingerprint)

    def test_a_changed_working_tree_entry_does_not_reach_a_commit_snapshot(self):
        (self.repo / B.ENTRY_SOURCE).write_bytes(b"ENTRY = 'changed in the working tree'\n")
        commit_src, commit_files, commit_fp = self.take("commit", self.commit)
        tree_src, tree_files, tree_fp = self.take("tree", "worktree")
        self.assertEqual((commit_src / B.ENTRY_NAME).read_bytes(), b"ENTRY = 'committed'\n")
        self.assertEqual((tree_src / B.ENTRY_NAME).read_bytes(), b"ENTRY = 'changed in the working tree'\n")
        self.assertNotEqual(commit_fp, tree_fp)
        self.assertEqual({k: v for k, v in commit_files.items() if k != B.ENTRY_NAME},
                         {k: v for k, v in tree_files.items() if k != B.ENTRY_NAME})

    def test_a_commit_build_refuses_a_changed_recipe(self):
        rows = B.recipe_identity(self.commit, self.repo)
        self.assertTrue(all(r["sha256_at_source"] == r["sha256_running"] for r in rows))
        for rel in B.RECIPE_FILES:
            with self.subTest(rel):
                original = (self.repo / rel).read_bytes()
                (self.repo / rel).write_bytes(original + b"# changed\n")
                with self.assertRaises(B.Refused):
                    B.recipe_identity(self.commit, self.repo)
                rows = B.recipe_identity("worktree", self.repo)          # a working-tree build records it
                self.assertTrue(all(r["sha256_at_source"] == r["sha256_running"] for r in rows))
                (self.repo / rel).write_bytes(original)

    @unittest.skipUnless((ROOT / ".git").exists(), "not a git checkout (for example an extracted review archive)")
    def test_this_repository_head_gives_the_stored_bytes(self):
        """P01-R3: a commit snapshot holds the bytes Git stores (not archive-converted ones): the frozen
        sorter's fingerprint, and the INFRA-01 file whose working tree is CRLF on Windows."""
        files = B.committed_files(B.resolve("HEAD", ROOT), ROOT)
        mods = [(f"{m}.py", B.sha(files[f"machine_sorter/{m}.py"])) for m in B.SORTER_MODULES]
        self.assertEqual(B.sha("".join(f"{n}:{h}\n" for n, h in mods).encode("ascii")), B.SORTER_FROZEN)
        blob = subprocess.run(["git", "cat-file", "blob", "HEAD:machine_exchange/document.py"], cwd=ROOT,
                              capture_output=True, check=True).stdout
        self.assertEqual(files["machine_exchange/document.py"], blob)
        self.assertNotIn(b"\r\n", files["machine_exchange/document.py"])

    def test_pins_are_read_from_the_requirements(self):
        text = (ROOT / B.RECIPE_FILES[1]).read_text(encoding="utf-8")
        self.assertEqual(B.pinned_packages(text), {
            "pyinstaller": "6.22.3", "altgraph": "0.17.5", "packaging": "26.4", "pefile": "2024.8.26",
            "pyinstaller-hooks-contrib": "2026.10", "pywin32-ctypes": "0.2.3", "setuptools": "84.2.1"})

    def test_the_real_entry_is_the_reviewed_one(self):
        self.assertEqual((ROOT / B.ENTRY_SOURCE).read_text(encoding="utf-8").count("main(sys.argv[1:], "
                                                                                    "artifact_version=ARTIFACT_VERSION)"), 1)


class Backup(unittest.TestCase):
    """The backup tool on a small constructed artifact (the accepted executable does not exist yet).

    Expected outcomes are stated from the contract (P01-R4), not taken from the tool: a backup verifies only
    if the artifact matches the trusted manifest AND every required record is present, non-empty and
    exactly as listed in the index whose SHA-256 is trusted. Experiments A and B are ChatGPT's round-2 cases."""

    RECORDS = {"source_commit.txt": "0123abcd\n", "build_record.json": '{"source": "commit"}',
               "build_env_packages.csv": "package,version\npyinstaller,6.22.3\n",
               "requirements-build.txt": "pyinstaller==6.22.3\n",
               "verification_results.csv": "suite,passed\nP01,96\n",
               "container_fingerprints.csv": "file,sha256\nrules,cb315d04\n",
               "sorter_fingerprint.csv": "sorter,e24a99c1\n",
               "logs/run_exe_tests.txt": "OK\n"}

    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="p01bak-"))
        self.release = self.tmp / "dist" / "project01" / "v1.1.0"
        folder = self.release / "project01_v1.1.0"
        (folder / "_internal").mkdir(parents=True)
        (folder / "project01_v1.1.0.exe").write_bytes(b"MZ exe bytes")
        (folder / "_internal" / "python315.dll").write_bytes(b"library bytes")
        manifest = build_artifact_manifest(folder, component="P01", interface_version="1.1.0",
                                           artifact_version="1.1.0", entry="project01_v1.1.0.exe", launcher="native",
                                           build={"source_commit": "test", "recipe": "test", "python_version": "test",
                                                  "packaging_tool": "test"})
        (self.release / "manifest.json").write_bytes(manifest)
        self.digest = sha256_hex(manifest)
        self.records = self.tmp / "records"
        for rel, text in self.RECORDS.items():
            (self.records / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.records / rel).write_text(text, encoding="utf-8")
        self.index = K.build_index(self.release, self.records, self.digest)
        self.index_sha = sha256_hex(self.index)
        self.dest = self.tmp / "backup"

    def tearDown(self):
        _rmtree(self.tmp)

    def do_backup(self, dest=None):
        return K.backup(self.release, self.records, self.index, self.index_sha, self.digest, dest or self.dest)

    def check(self, dest=None):
        return K.verify(dest or self.dest, "1.1.0", self.digest, self.index_sha)

    def kinds(self, report):
        return {f["kind"] for f in report["findings"]}

    # ------------------------------------------------------------------ the contract and the index
    def test_the_index_lists_every_record_with_its_category(self):
        index = json.loads(self.index)
        self.assertEqual((index["component"], index["artifact_version"], index["manifest_sha256"]),
                         ("P01", "1.1.0", self.digest))
        self.assertEqual({e["path"]: e["category"] for e in index["records"]}, {
            "source_commit.txt": "source-commit", "build_record.json": "build-record",
            "build_env_packages.csv": "build-environment", "requirements-build.txt": "build-environment",
            "verification_results.csv": "verification-results",
            "container_fingerprints.csv": "container-fingerprints", "sorter_fingerprint.csv": "sorter-fingerprint",
            "logs/run_exe_tests.txt": "supporting"})
        self.assertEqual(K.build_index(self.release, self.records, self.digest), self.index)     # deterministic

    def test_experiment_a_an_empty_record_collection_is_refused(self):
        for p in list(self.records.rglob("*")):
            if p.is_file():
                p.unlink()
        with self.assertRaises(K.BackupRefused):
            K.build_index(self.release, self.records, self.digest)
        with self.assertRaises(K.BackupRefused):                  # the trusted index, but the records are gone
            self.do_backup()
        self.assertFalse(self.dest.exists())

    def test_each_required_record_is_needed(self):
        for name in K.REQUIRED_RECORDS:
            with self.subTest(name):
                path = self.records / name
                text = path.read_bytes()
                path.unlink()
                with self.assertRaises(K.BackupRefused):
                    K.build_index(self.release, self.records, self.digest)
                path.write_bytes(b"")                              # present but empty
                with self.assertRaises(K.BackupRefused):
                    K.build_index(self.release, self.records, self.digest)
                path.write_bytes(text)

    def test_an_index_of_another_release_is_refused(self):
        other = json.loads(self.index)
        other["manifest_sha256"] = "1" * 64
        data = __import__("machine_exchange").dumps_canonical(other)
        with self.assertRaises(K.BackupRefused):
            K.backup(self.release, self.records, data, sha256_hex(data), self.digest, self.dest)

    # ------------------------------------------------------------------ backup and verify
    def test_backup_then_verify(self):
        ok, report = self.do_backup()
        self.assertTrue(ok, report)
        target = self.dest / "project01" / "v1.1.0"
        self.assertEqual(sorted(p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()), sorted(
            ["backup_verification.json", "manifest.json", "records_index.json",
             "project01_v1.1.0/_internal/python315.dll", "project01_v1.1.0/project01_v1.1.0.exe"]
            + [f"records/{r}" for r in self.RECORDS]))
        self.assertEqual((target / "records_index.json").read_bytes(), self.index)
        self.assertTrue(self.check()[0])
        self.assertNotIn(str(self.tmp), (target / "backup_verification.json").read_text(encoding="utf-8"))

    def test_both_copies_against_the_same_trusted_digests(self):
        local, external = self.tmp / "local", self.tmp / "external"
        self.assertTrue(self.do_backup(local)[0])
        self.assertTrue(self.do_backup(external)[0])
        (external / "project01/v1.1.0/records/sorter_fingerprint.csv").write_text("sorter,x\n", encoding="utf-8")
        self.assertTrue(self.check(local)[0])
        ok, report = self.check(external)
        self.assertFalse(ok)
        self.assertEqual(self.kinds(report), {"record-modified"})

    def test_an_existing_version_is_never_overwritten(self):
        self.do_backup()
        before = (self.dest / "project01" / "v1.1.0" / "manifest.json").read_bytes()
        with self.assertRaises(K.BackupRefused):
            self.do_backup()
        self.assertEqual((self.dest / "project01" / "v1.1.0" / "manifest.json").read_bytes(), before)

    def test_untrusted_or_damaged_releases_are_not_copied(self):
        with self.assertRaises(K.BackupRefused):
            K.backup(self.release, self.records, self.index, self.index_sha, "0" * 64, self.dest)
        with self.assertRaises(K.BackupRefused):
            K.backup(self.release, self.records, self.index, "0" * 64, self.digest, self.dest)
        (self.release / "project01_v1.1.0" / "_internal" / "python315.dll").write_bytes(b"changed library")
        with self.assertRaises(K.BackupRefused):
            self.do_backup()
        self.assertFalse(self.dest.exists())

    def test_experiment_b_deleting_a_record_and_editing_the_local_index_is_found(self):
        self.do_backup()
        target = self.dest / "project01" / "v1.1.0"
        (target / "records/build_record.json").unlink()
        index = json.loads((target / "records_index.json").read_bytes())
        index["records"] = [e for e in index["records"] if e["path"] != "build_record.json"]
        (target / "records_index.json").write_bytes(__import__("machine_exchange").dumps_canonical(index))
        ok, report = self.check()
        self.assertFalse(ok)
        self.assertEqual(self.kinds(report), {"records-index-mismatch"})

    def test_damage_to_a_backup_is_found(self):
        """Each damage on a fresh copy, with exactly the expected finding kinds."""
        cases = [
            ("project01_v1.1.0/_internal/python315.dll", "modify", {"modified-file"}),
            ("project01_v1.1.0/project01_v1.1.0.exe", "delete", {"missing-file"}),
            ("project01_v1.1.0/extra.dll", "add", {"unexpected-file"}),
            ("records/container_fingerprints.csv", "modify", {"record-modified"}),
            ("records/build_record.json", "delete", {"record-missing"}),
            ("records/logs/run_exe_tests.txt", "delete", {"record-missing"}),
            ("records/notes.txt", "add", {"record-unexpected"}),
            ("records_index.json", "delete", {"records-index-missing"}),
            ("manifest.json", "delete", {"manifest-missing"}),
        ]
        for i, (rel, action, expected) in enumerate(cases):
            with self.subTest(rel=rel, action=action):
                dest = self.tmp / f"copy{i}"
                self.do_backup(dest)
                path = dest / "project01" / "v1.1.0" / rel
                if action == "modify":
                    path.write_bytes(path.read_bytes() + b"x")
                elif action == "delete":
                    path.unlink()
                else:
                    path.write_bytes(b"x")
                ok, report = self.check(dest)
                self.assertFalse(ok)
                self.assertTrue(expected <= self.kinds(report), (expected, report["findings"]))
                if rel != "manifest.json":
                    self.assertEqual(self.kinds(report), expected)
        self.assertFalse(K.verify(self.tmp / "copy0", "1.1.0", "0" * 64, self.index_sha)[0])
        self.assertFalse(K.verify(self.tmp / "copy0", "1.1.0", self.digest, "0" * 64)[0])


def make_file_symlink(test, target, link):
    try:
        os.symlink(target, link)
    except OSError as exc:
        test.skipTest(f"symbolic links are not permitted for this account here: {exc.strerror or exc}")


def make_dir_junction(test, target, link):
    """A Windows junction (no special permission needed), or a directory symlink elsewhere."""
    try:
        if sys.platform == "win32":
            import _winapi
            _winapi.CreateJunction(str(target), str(link))
        else:
            os.symlink(target, link, target_is_directory=True)
    except OSError as exc:
        test.skipTest(f"cannot create a folder link here: {exc.strerror or exc}")


class Independence(unittest.TestCase):
    """P01-R4a: a backup must be an independent copy. Each case replaces a genuine backed-up item by a
    link to IDENTICAL bytes outside the backup, so only the link itself can be detected. Expected finding
    kinds are stated from the rule (links refused on their original paths; hard links refused as shared)."""

    RECORDS = Backup.RECORDS
    _lab_setup, tearDown = Backup.setUp, Backup.tearDown
    do_backup, check, kinds = Backup.do_backup, Backup.check, Backup.kinds

    def setUp(self):
        self._lab_setup()
        self.do_backup()
        self.target = self.dest / "project01" / "v1.1.0"
        self.outside = self.tmp / "outside"
        shutil.copytree(self.records, self.outside / "records")

    def expect(self, kinds):
        ok, report = self.check()
        self.assertFalse(ok)
        self.assertEqual(self.kinds(report), kinds, report["findings"])

    def test_a_genuine_backup_is_independent(self):
        for p in self.target.rglob("*"):
            self.assertFalse(is_link_like(p), p)
            if p.is_file():
                self.assertEqual(os.lstat(p).st_nlink, 1, p)
        self.assertTrue(self.check()[0])

    def test_chatgpt_experiment_a_record_replaced_by_a_symbolic_link(self):
        record = self.target / "records" / "build_record.json"
        record.unlink()
        make_file_symlink(self, self.records / "build_record.json", record)
        self.expect({"record-link", "record-missing"})

    def test_a_record_replaced_by_a_hard_link(self):
        record = self.target / "records" / "build_record.json"
        record.unlink()
        os.link(self.outside / "records" / "build_record.json", record)
        self.expect({"record-shared"})

    def test_a_record_folder_replaced_by_a_junction(self):
        shutil.rmtree(self.target / "records" / "logs")
        make_dir_junction(self, self.outside / "records" / "logs", self.target / "records" / "logs")
        self.expect({"record-link", "record-missing"})

    def test_the_records_folder_replaced_by_a_junction(self):
        shutil.rmtree(self.target / "records")
        make_dir_junction(self, self.outside / "records", self.target / "records")
        self.expect({"linked-path"})

    def test_the_index_replaced_by_a_hard_link(self):
        (self.outside / "records_index.json").write_bytes(self.index)
        (self.target / "records_index.json").unlink()
        os.link(self.outside / "records_index.json", self.target / "records_index.json")
        self.expect({"shared-file"})

    def test_the_index_replaced_by_a_symbolic_link(self):
        (self.outside / "records_index.json").write_bytes(self.index)
        (self.target / "records_index.json").unlink()
        make_file_symlink(self, self.outside / "records_index.json", self.target / "records_index.json")
        self.expect({"linked-path"})

    def test_an_artifact_library_replaced_by_a_hard_link(self):
        """INFRA-02 verify_artifact accepts identical bytes; the backup check refuses the shared file."""
        lib = self.target / "project01_v1.1.0" / "_internal" / "python315.dll"
        lib.unlink()
        os.link(self.release / "project01_v1.1.0" / "_internal" / "python315.dll", lib)
        self.expect({"shared-file"})

    def test_links_in_the_source_records_are_refused(self):
        logs = self.records / "logs"
        shutil.rmtree(logs)
        make_dir_junction(self, self.outside / "records" / "logs", logs)
        with self.assertRaises(K.BackupRefused):
            K.build_index(self.release, self.records, self.digest)
        with self.assertRaises(K.BackupRefused):
            self.do_backup(self.tmp / "second")
        self.assertFalse((self.tmp / "second").exists())


if __name__ == "__main__":
    unittest.main()
