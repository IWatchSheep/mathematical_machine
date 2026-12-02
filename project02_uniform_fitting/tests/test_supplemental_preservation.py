"""The supplemental investigation backup must be an independent copy.

Same rule as the accepted backup tool (P01-R4a): symbolic links, junctions and hard links are
refused on the original path. Each link case points at an identical copy, so only the link itself
can make verification fail. Creating a symbolic link needs a privilege this account may not hold;
those cases skip, and the junction cases cover directory links without that privilege.
"""

import importlib.util
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load_helper():
    spec = importlib.util.spec_from_file_location(
        "preserve_supplemental",
        ROOT / "project02_uniform_fitting/evidence/v1.0.0/final/preserve_supplemental.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


K = load_helper()


def kinds(report):
    return {row["kind"] for row in report["findings"]}


def make_file_symlink(test, target, link):
    try:
        os.symlink(target, link)
    except OSError as exc:
        test.skipTest(f"symbolic links are not permitted for this account here: {exc.strerror or exc}")


def make_dir_link(test, target, link):
    """A Windows junction, or a directory symbolic link on other systems."""
    try:
        if sys.platform == "win32":
            import _winapi
            _winapi.CreateJunction(str(target), str(link))
        else:
            os.symlink(target, link, target_is_directory=True)
    except OSError as exc:
        test.skipTest(f"cannot create a folder link here: {exc.strerror or exc}")


class SupplementalIndependence(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="p02-supp-")
        self.root = Path(self._tmp.name)
        self.backup = self.root / "backup"
        report = K.preserve(self.backup)
        self.assertTrue(report["verified"], report["findings"])
        self.folder = self.backup / "project02" / K.FOLDER
        self.investigation = self.folder / "runtime_investigation"
        self.index = self.folder / K.INDEX_NAME

    def tearDown(self):
        self._tmp.cleanup()

    def test_a_preserved_copy_verifies_and_is_independent(self):
        from machine_runner import is_link_like
        self.assertTrue(K.verify(self.backup)["verified"])
        for path in self.folder.rglob("*"):
            self.assertFalse(is_link_like(path), path)
            if path.is_file():
                self.assertEqual(os.lstat(path).st_nlink, 1, path)

    def test_a_modified_investigation_file_is_refused(self):
        target = self.investigation / "REPORT.md"
        target.write_bytes(target.read_bytes() + b"\n")
        report = K.verify(self.backup)
        self.assertFalse(report["verified"])
        self.assertEqual(kinds(report), {"investigation-modified"})

    def test_a_missing_investigation_file_is_refused(self):
        (self.investigation / "REPORT.md").unlink()
        report = K.verify(self.backup)
        self.assertFalse(report["verified"])
        self.assertEqual(kinds(report), {"investigation-missing"})

    def test_an_unexpected_investigation_file_is_refused(self):
        (self.investigation / "extra.txt").write_bytes(b"x")
        report = K.verify(self.backup)
        self.assertFalse(report["verified"])
        self.assertEqual(kinds(report), {"investigation-unexpected"})

    def test_a_linked_supplemental_directory_is_refused(self):
        other = self.root / "other"
        K.preserve(other)
        shutil.rmtree(self.folder)
        make_dir_link(self, other / "project02" / K.FOLDER, self.folder)
        report = K.verify(self.backup)
        self.assertFalse(report["verified"])
        self.assertEqual(kinds(report), {"linked-path"})

    def test_a_linked_investigation_directory_is_refused(self):
        outside = self.root / "outside"
        shutil.copytree(self.investigation, outside)
        shutil.rmtree(self.investigation)
        make_dir_link(self, outside, self.investigation)
        report = K.verify(self.backup)
        self.assertFalse(report["verified"])
        self.assertEqual(kinds(report), {"linked-path"})

    def test_a_linked_nested_directory_is_refused(self):
        outside = self.root / "nested-outside"
        outside.mkdir()
        (outside / "secret.txt").write_bytes(b"same-bytes-must-not-be-followed")
        make_dir_link(self, outside, self.investigation / "nested")
        report = K.verify(self.backup)
        self.assertFalse(report["verified"])
        self.assertEqual(kinds(report), {"investigation-link"})
        self.assertNotIn("secret.txt", " ".join(row["path"] for row in report["findings"]))

    def test_a_hard_linked_index_is_refused(self):
        outside = self.root / "index-copy.json"
        shutil.copyfile(self.index, outside)
        self.index.unlink()
        os.link(outside, self.index)
        report = K.verify(self.backup)
        self.assertFalse(report["verified"])
        self.assertEqual(kinds(report), {"supplemental-index-shared"})

    def test_a_hard_linked_investigation_file_is_refused(self):
        outside = self.root / "report-copy.md"
        source = self.investigation / "REPORT.md"
        shutil.copyfile(source, outside)
        source.unlink()
        os.link(outside, source)
        report = K.verify(self.backup)
        self.assertFalse(report["verified"])
        self.assertEqual(kinds(report), {"investigation-shared"})

    def test_a_linked_index_is_refused(self):
        self.index.unlink()
        make_file_symlink(self, K.INDEX_PATH, self.index)
        report = K.verify(self.backup)
        self.assertFalse(report["verified"])
        self.assertIn("linked-path", kinds(report))

    def test_a_linked_investigation_file_is_refused(self):
        source = self.investigation / "REPORT.md"
        outside = self.root / "report.md"
        shutil.copyfile(source, outside)
        source.unlink()
        make_file_symlink(self, outside, source)
        report = K.verify(self.backup)
        self.assertFalse(report["verified"])
        self.assertTrue({"investigation-link", "investigation-missing"} <= kinds(report))

    def test_a_supplemental_directory_symlink_is_refused(self):
        other = self.root / "other-sym"
        K.preserve(other)
        shutil.rmtree(self.folder)
        try:
            os.symlink(other / "project02" / K.FOLDER, self.folder, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"symbolic links are not permitted for this account here: {exc.strerror or exc}")
        report = K.verify(self.backup)
        self.assertFalse(report["verified"])
        self.assertEqual(kinds(report), {"linked-path"})


if __name__ == "__main__":
    unittest.main()
