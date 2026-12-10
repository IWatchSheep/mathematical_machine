"""Packaging entries for the candidate artifacts. These tests do not start PyInstaller."""

import hashlib
import importlib.util
import io
import os
import pathlib
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.candidate_packaging import (  # noqa: E402
    SPECS, Refused, assemble, build, committed_selection, isolated_recipe_checkout,
    read_committed_file, required_paths, source_commit_text, verify_executing_recipe)

_p10 = importlib.util.spec_from_file_location(
    "p10_packaging_gate", ROOT / "project10_integrated_coordinator/packaging/build_exe.py")
p10_build = importlib.util.module_from_spec(_p10)
_p10.loader.exec_module(p10_build)

ACCEPTED = {
    "project02_uniform_fitting/packaging/build_exe.py": "8381012c5d85c156cde540690325c044a50accbd2abecd9aa98be0f6d51c8776",
    "project02_uniform_fitting/packaging/exe_entry.py": "f11330ddc4e4f46ebf238789716485697f21a7acc352cb51dd0d41ba087c2ec7",
    "project04_row1_boundaries/packaging/build_exe.py": "6e2a31da58071613249f79a5c6f056a5c82959de296921cf00d63d265d431f5e",
    "project04_row1_boundaries/packaging/exe_entry.py": "ff18e874e62fa50478c3ec85499b29338584742cf40d3673cbdb830f42d95a5f",
    "project07_main_terminal_journeys/packaging/build_exe.py": "4caf50549d6e88aae56eb4522321d66e22d5c953ba54fe36b53883f03a75f6c0",
    "project07_main_terminal_journeys/packaging/exe_entry.py": "b57eab74bf2ad4ccdcc68e910760a7fdb0b9f2aedd4e3988add685abc17bac31",
    "project08_outcomes_logic/packaging/build_exe.py": "39ebf5979708b715ea6542fe523b6de532f3bd2144e5654ed96de0964e990686",
    "project08_outcomes_logic/packaging/exe_entry.py": "40dfb1357638099770d89a4ad40100ebfb789bd264bb81173166b4f6e39cd0a0",
    "project09_common_representations/packaging/build_exe.py": "9e6b0272f910e42ff963ef06927b362625e0deea46d20e2ce88559d5c2bd694b",
    "project09_common_representations/packaging/exe_entry.py": "b4d3ad4de736e5ad89613086456ee49e7b41f838d025c072c2b7bd383dd3d927",
    "project01_ordered_units/packaging/build_exe.py": "d646089dd38c0d11e5eedd1334a396f8b5577fd143a3ab5e20698c6a71a46764",
}
EXES = {
    "dist/project01/v1.1.0/project01_v1.1.0/project01_v1.1.0.exe":
        "d1e197682d49b27edb53131d48538bb0b266344ca98134233482d6fef07f476e",
    "dist/project02/v1.0.0/project02_v1.0.0/project02_v1.0.0.exe":
        "fa9799fab0038078d956b339a003b61ec7e480b39422e6c47b758ca681ba1010",
    "dist/project04/v1.0.0/project04_v1.0.0/project04_v1.0.0.exe":
        "dd82653ef54efc746e4348ad213141c658bd7d4ebe21b6eaeb5a28ec21356b9a",
    "dist/project09/v1.0.0/project09_v1.0.0/project09_v1.0.0.exe":
        "b7af03c5686062a3bdc3529118305790175316fd67fce9366a624132d6fed731",
}
# The commit that predates the candidate files. Tests name it directly so a later HEAD
# that contains those files cannot turn this refusal into a PyInstaller run.
INCOMPLETE_COMMIT = "77ddbcea9394914a9e86550c365bd88385c2ba6b"


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class AcceptedFiles(unittest.TestCase):
    def test_accepted_packaging_and_executables_are_unchanged(self):
        for rel, digest in {**ACCEPTED, **EXES}.items():
            self.assertEqual(sha(ROOT / rel), digest, rel)

    def test_project10_build_refuses_before_any_stage(self):
        stage = ROOT / "build" / "stage"
        before = set(stage.iterdir()) if stage.exists() else set()
        with self.assertRaises(p10_build.Refused) as caught:
            p10_build.main([])
        after = set(stage.iterdir()) if stage.exists() else set()
        self.assertEqual(before, after)
        self.assertEqual(p10_build.ARTIFACT_VERSION, "1.0.0")
        message = str(caught.exception)
        self.assertIn("1.0.0", message)
        self.assertIn("nine native component manifests", message)
        self.assertNotIn("Author-assigned", message)
        self.assertNotIn("unassigned", message)


class Snapshots(unittest.TestCase):
    def test_each_candidate_snapshot_pins_the_published_bytes(self):
        for key, spec in SPECS.items():
            with self.subTest(key):
                directory = pathlib.Path(tempfile.mkdtemp(prefix=f"{key.lower()}-snap-"))
                try:
                    record = assemble(spec, directory)
                finally:
                    shutil.rmtree(directory, onexc=lambda f, p, _: (os_chmod(p), f(p)))
                self.assertTrue(record["candidate_present"])
                self.assertEqual(record["sorter_fingerprint"],
                                 "e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7")
                self.assertIn(spec.entry_name, record["paths"])
                self.assertNotIn(f"{spec.package}/packaging/exe_entry.py", record["paths"])
                if key != "P02":
                    self.assertNotIn("project02_uniform_fitting/cli_1_0_1.py", record["paths"])
                if key == "P04":
                    self.assertIn("project04_row1_boundaries/container/project04_rules_0.3.0.json", record["paths"])
                    self.assertNotIn("project04_row1_boundaries/container/make_container_0_3_0.py", record["paths"])
                if key == "P09":
                    self.assertIn("project09_common_representations/cli_1_1_0.py", record["paths"])
                    self.assertNotIn("project09_common_representations/container/make_container_0_3_0.py", record["paths"])

    def test_a_revision_missing_candidate_files_is_refused_without_staging(self):
        script = ROOT / "project02_uniform_fitting/packaging/build_exe_1_0_1.py"
        env = os.environ.copy()
        env["CANDIDATE_PACKAGING_NO_BUILD"] = "1"
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        command = [sys.executable, "-B", str(script), "--label", "not-run", "--source", INCOMPLETE_COMMIT]
        proc = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, env=env)
        text = proc.stderr + proc.stdout
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn(INCOMPLETE_COMMIT, text)
        self.assertIn("missing required candidate files", text)
        self.assertIn("project02_uniform_fitting/cli_1_0_1.py", text)
        self.assertNotIn("not allowed to start PyInstaller", text)
        self.assertNotIn("PyInstaller failed", text)
        self.assertNotIn("P01-R3", text)
        self.assertFalse((ROOT / "build" / "stage" / "not-run").exists())

    def test_the_no_build_brake_stops_before_a_stage_directory(self):
        import tools.candidate_packaging as packaging
        saved = packaging.committed_selection, packaging.verify_executing_recipe
        packaging.committed_selection = lambda spec, source, root=ROOT: (INCOMPLETE_COMMIT, {})
        packaging.verify_executing_recipe = lambda spec, source, root=ROOT, executing=None: ([], {})
        previous = os.environ.get("CANDIDATE_PACKAGING_NO_BUILD")
        os.environ["CANDIDATE_PACKAGING_NO_BUILD"] = "1"
        label = "brake-not-run-" + hashlib.sha256(os.urandom(8)).hexdigest()[:12]
        stage = ROOT / "build" / "stage" / label
        try:
            with self.assertRaises(Refused) as caught:
                build(SPECS["P02"], ["--label", label, "--source", INCOMPLETE_COMMIT])
            self.assertIn("not allowed to start PyInstaller", str(caught.exception))
            self.assertFalse(stage.exists())
        finally:
            packaging.committed_selection, packaging.verify_executing_recipe = saved
            if previous is None:
                os.environ.pop("CANDIDATE_PACKAGING_NO_BUILD", None)
            else:
                os.environ["CANDIDATE_PACKAGING_NO_BUILD"] = previous
            if stage.exists():
                shutil.rmtree(stage)

    def test_a_missing_revision_does_not_copy_the_worktree(self):
        directory = pathlib.Path(tempfile.mkdtemp(prefix="p02-incomplete-"))
        try:
            with self.assertRaises(Refused) as caught:
                assemble(SPECS["P02"], directory, source=INCOMPLETE_COMMIT)
            self.assertIn(INCOMPLETE_COMMIT, str(caught.exception))
            self.assertIn("project02_uniform_fitting/cli_1_0_1.py", str(caught.exception))
            self.assertFalse((directory / "project02_uniform_fitting" / "cli_1_0_1.py").exists())
        finally:
            shutil.rmtree(directory, onexc=lambda f, p, _: (os_chmod(p), f(p)))

    def test_worktree_build_is_not_an_authorized_final_build(self):
        with self.assertRaises(Refused) as caught:
            build(SPECS["P02"], ["--label", "dev-only", "--source", "worktree"])
        self.assertIn("not an authorized final executable build", str(caught.exception))
        self.assertFalse((ROOT / "build" / "stage" / "dev-only").exists())


class CommittedSelection(unittest.TestCase):
    def _repo(self, paths, omit=()):
        repo = pathlib.Path(tempfile.mkdtemp(prefix="p02-commit-"))
        subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
        written = {}
        for rel in paths:
            if rel in omit:
                continue
            target = repo / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            data = f"committed:{rel}\n".encode("ascii")
            target.write_bytes(data)
            written[rel] = data
        subprocess.run(["git", "add", "--", *written], cwd=repo, check=True, capture_output=True)
        env = os.environ.copy()
        env.update(GIT_AUTHOR_NAME="packaging-test", GIT_AUTHOR_EMAIL="packaging-test@example.invalid",
                   GIT_COMMITTER_NAME="packaging-test", GIT_COMMITTER_EMAIL="packaging-test@example.invalid")
        subprocess.run(["git", "-c", "commit.gpgsign=false", "commit", "-m", "pin"],
                       cwd=repo, check=True, capture_output=True, env=env)
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, check=True,
                                capture_output=True, text=True).stdout.strip()
        return repo, commit, written

    def test_selection_reads_the_commit_when_the_worktree_differs(self):
        paths = required_paths(SPECS["P02"])
        repo, commit, written = self._repo(paths)
        try:
            for rel in paths:
                (repo / rel).write_bytes(b"worktree-not-used\n")
            resolved, found = committed_selection(SPECS["P02"], "HEAD", root=repo)
            self.assertEqual(resolved, commit)
            self.assertEqual(found, written)
            self.assertEqual(read_committed_file(paths[0], commit, root=repo), written[paths[0]])
            self.assertNotEqual((repo / paths[0]).read_bytes(), found[paths[0]])
        finally:
            shutil.rmtree(repo, onexc=lambda f, p, _: (os_chmod(p), f(p)))

    def test_a_worktree_only_file_is_not_substituted(self):
        paths = required_paths(SPECS["P02"])
        missing = paths[0]
        repo, commit, _written = self._repo(paths, omit=(missing,))
        try:
            target = repo / missing
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b"worktree-only\n")
            with self.assertRaises(Refused) as caught:
                committed_selection(SPECS["P02"], commit, root=repo)
            self.assertIn(commit, str(caught.exception))
            self.assertIn(missing, str(caught.exception))
            self.assertNotIn("worktree-only", str(caught.exception))
        finally:
            shutil.rmtree(repo, onexc=lambda f, p, _: (os_chmod(p), f(p)))

    def test_source_commit_text_names_the_exact_commit(self):
        # A well-formed commit id. This check does not resolve HEAD.
        self.assertEqual(source_commit_text(INCOMPLETE_COMMIT, "abc"),
                         f"{INCOMPLETE_COMMIT}; source fingerprint abc")
        with self.assertRaises(Refused):
            source_commit_text("worktree", "abc")

    def test_executing_recipe_bytes_must_match_the_selected_commit(self):
        spec = SPECS["P02"]
        repo, commit, written = self._repo(required_paths(spec))
        dest = pathlib.Path(tempfile.mkdtemp(prefix="p02-recipe-"))
        try:
            for rel in spec.recipe_files:
                (repo / rel).write_bytes(b"dirty-recipe-not-the-commit\n")
            resolved, checked_out = isolated_recipe_checkout(spec, commit, dest, root=repo)
            self.assertEqual(resolved, commit)
            for rel in spec.recipe_files:
                self.assertEqual(checked_out[rel], written[rel])
                self.assertEqual((dest / rel).read_bytes(), written[rel])
                self.assertNotEqual((repo / rel).read_bytes(), written[rel])
            with self.assertRaises(Refused) as caught:
                verify_executing_recipe(spec, commit, root=repo,
                                        executing={rel: repo / rel for rel in spec.recipe_files})
            message = str(caught.exception)
            self.assertIn(commit, message)
            self.assertIn("a working-tree recipe cannot claim this committed source identity", message)
            rows, blobs = verify_executing_recipe(
                spec, commit, root=repo, executing={rel: dest / rel for rel in spec.recipe_files})
            self.assertEqual([row["path"] for row in rows], list(spec.recipe_files))
            self.assertEqual(blobs, {rel: written[rel] for rel in spec.recipe_files})
        finally:
            shutil.rmtree(repo, onexc=lambda f, p, _: (os_chmod(p), f(p)))
            shutil.rmtree(dest, onexc=lambda f, p, _: (os_chmod(p), f(p)))

    def test_candidate_executable_tests_skip_until_a_build_exists(self):
        from tools import candidate_executable_tests as cases
        saved = {name: os.environ.pop(name, None) for name in (
            "P02_CANDIDATE_EXE", "P04_CANDIDATE_EXE", "P07_CANDIDATE_EXE",
            "P08_CANDIDATE_EXE", "P09_CANDIDATE_EXE")}
        try:
            suite = unittest.defaultTestLoader.loadTestsFromModule(cases)
            result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
        finally:
            for name, value in saved.items():
                if value is not None:
                    os.environ[name] = value
        self.assertTrue(result.wasSuccessful(), (result.failures, result.errors))
        self.assertEqual(result.testsRun, 0)
        self.assertEqual(len(result.skipped), 10)
        self.assertTrue(all(name.endswith("_CANDIDATE_EXE") for name in cases.ENVIRONMENTS.values()))
        self.assertTrue(all(not name.endswith("_EXE_ARTIFACT") for name in cases.ENVIRONMENTS.values()))


class MandatoryEvidence(unittest.TestCase):
    def test_master_examples_and_loss_witnesses_are_present(self):
        from tools.candidate_executable_tests import LOSS_WITNESSES, MASTER, require_replay, require_runs
        self.assertEqual(set(MASTER), {"P02", "P04", "P07", "P08", "P09"})
        self.assertEqual(LOSS_WITNESSES, ("TW", "SH", "FS", "AT", "CP", "GR", "VL", "ALL"))
        for component, commands in MASTER.items():
            found = require_replay(component, "R-M", commands)
            self.assertEqual([command for command, _folders in found], list(commands))
            for command, folders in found:
                self.assertTrue(folders, (component, command))
        for witness in LOSS_WITNESSES:
            self.assertTrue(require_runs(f"R-{witness}", "P09", "losses"), witness)

    def test_an_empty_or_missing_replay_fails(self):
        from tools.candidate_executable_tests import require_replay, require_runs
        with self.assertRaises(AssertionError) as empty:
            require_replay("P02", "R-M", ())
        self.assertIn("no commands", str(empty.exception))
        with self.assertRaises(AssertionError) as absent:
            require_runs("R-DOES-NOT-EXIST", "P02", "fit-rows")
        self.assertIn("absent", str(absent.exception))
        with self.assertRaises(AssertionError) as unmatched:
            require_runs("R-M", "P02", "not-a-recorded-command")
        self.assertIn("no P02 not-a-recorded-command record", str(unmatched.exception))


def os_chmod(path):
    import os
    os.chmod(path, stat.S_IWRITE)


if __name__ == "__main__":
    unittest.main()
