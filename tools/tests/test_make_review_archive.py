"""Tests for tools/make_review_archive.py, each in a throwaway directory.

The tool runs as a subprocess with that directory as its working directory,
so the real repository and the real CHATGPT_REVIEW.zip are never touched.
"""

import csv
import hashlib
import io
import pathlib
import subprocess
import sys
import tempfile
import textwrap
import unittest
import zipfile

TOOL = pathlib.Path(__file__).resolve().parents[1] / "make_review_archive.py"


def make_component(root, test_source, files=None):
    comp = root / "fakecomp"
    (comp / "tests").mkdir(parents=True)
    (comp / "__init__.py").write_text("")
    (comp / "tests" / "__init__.py").write_text("")
    (comp / "tests" / "test_fake.py").write_text(textwrap.dedent(test_source))
    for name, content in (files or {}).items():
        (comp / name).write_text(content)
    (root / "README.md").write_text("readme")
    (root / ".gitignore").write_text("*.zip\n")


def run_tool(root):
    return subprocess.run([sys.executable, str(TOOL), "fakecomp"], cwd=root,
                          capture_output=True, text=True)


def tables(root):
    with zipfile.ZipFile(root / "CHATGPT_REVIEW.zip") as z:
        read = lambda n: list(csv.DictReader(io.StringIO(z.read(n).decode("utf-8"))))
        return read("ARCHIVE_INDEX.csv"), read("TEST_RESULTS.csv"), {n: z.read(n) for n in z.namelist()}


class TestArchiveTool(unittest.TestCase):
    def test_a_test_that_modifies_a_fixture_is_archived_consistently(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            make_component(root, """
                import pathlib, unittest
                class T(unittest.TestCase):
                    def test_touch(self):
                        pathlib.Path("fakecomp/fixture.txt").write_text("AFTER the test")
                """, files={"fixture.txt": "before the test"})
            result = run_tool(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            index, tests, entries = tables(root)
            for row in index:  # every indexed size and hash equals the archived bytes
                data = entries[row["path"]]
                self.assertEqual(int(row["bytes"]), len(data))
                self.assertEqual(row["sha256"], hashlib.sha256(data).hexdigest())
            self.assertEqual(entries["fakecomp/fixture.txt"], b"AFTER the test")
            fixture = [r for r in index if r["path"] == "fakecomp/fixture.txt"][0]
            self.assertEqual(fixture["modified_during_tests"], "yes")
            others = [r["modified_during_tests"] for r in index if r["path"] != "fakecomp/fixture.txt"]
            self.assertEqual(set(others), {"no"})

    def test_failures_are_reported_and_the_archive_still_built(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            make_component(root, """
                import unittest
                class T(unittest.TestCase):
                    def test_pass(self): pass
                    def test_fail(self): self.assertEqual(1, 2, "=SUM(A1), with a comma")
                    def test_error(self): raise KeyError("boom")
                    def test_sub(self):
                        for i in range(3):
                            with self.subTest(i=i): self.assertNotEqual(i, 1)
                """)
            result = run_tool(root)
            self.assertEqual(result.returncode, 1)
            _, tests, _ = tables(root)
            outcomes = sorted(r["outcome"] for r in tests)
            self.assertEqual(outcomes, ["error", "fail", "fail", "pass", "subtest-fail"])
            fail = [r for r in tests if r["test_id"].endswith("test_fail")][0]
            self.assertIn("=SUM(A1), with a comma", fail["message"])  # comma kept in one cell

    def test_spreadsheet_formula_neutralization(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            make_component(root, """
                import unittest
                class T(unittest.TestCase):
                    def test_x(self): self.fail("ignored")
                """)
            (root / "fakecomp" / "=evil.txt").write_text("x")
            run_tool(root)
            with zipfile.ZipFile(root / "CHATGPT_REVIEW.zip") as z:
                index_rows = list(csv.reader(io.StringIO(z.read("ARCHIVE_INDEX.csv").decode())))
                result_rows = list(csv.reader(io.StringIO(z.read("TEST_RESULTS.csv").decode())))
                self.assertIn("fakecomp/=evil.txt", z.namelist())  # the archive keeps the real name
            for row in index_rows[1:] + result_rows[1:]:
                for value in row:
                    self.assertNotIn(value[:1], ("=", "+", "-", "@"), row)

    def test_extra_file_is_archived_and_indexed(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            make_component(root, """
                import unittest
                class T(unittest.TestCase):
                    def test_ok(self): pass
                """)
            (root / "PLAN.md").write_text("a reviewed planning document")
            result = subprocess.run([sys.executable, str(TOOL), "fakecomp", "--extra", "PLAN.md"],
                                    cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            index, _, entries = tables(root)
            row = [r for r in index if r["path"] == "PLAN.md"][0]
            self.assertEqual(row["sha256"], hashlib.sha256(entries["PLAN.md"]).hexdigest())
            self.assertEqual(row["component"], "(root)")
            for bad in (["--extra"], ["--extra", "missing.md"], ["--extra", "../outside.md"]):
                with self.subTest(args=bad):
                    r = subprocess.run([sys.executable, str(TOOL), "fakecomp", *bad], cwd=root,
                                       capture_output=True, text=True)
                    self.assertNotEqual(r.returncode, 0)

    def test_changes_between_archives(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            make_component(root, """
                import unittest
                class T(unittest.TestCase):
                    def test_ok(self): pass
                """, files={"keep.txt": "same", "edit.txt": "v1", "gone.txt": "bye"})
            run_tool(root)
            (root / "fakecomp" / "edit.txt").write_text("v2")
            (root / "fakecomp" / "gone.txt").unlink()
            (root / "fakecomp" / "added.txt").write_text("hi")
            run_tool(root)
            index, _, _ = tables(root)
            change = {r["path"]: r["change_since_last_archive"] for r in index}
            self.assertEqual(change["fakecomp/keep.txt"], "unchanged")
            self.assertEqual(change["fakecomp/edit.txt"], "changed")
            self.assertEqual(change["fakecomp/added.txt"], "new")
            self.assertEqual(change["fakecomp/gone.txt"], "removed")


if __name__ == "__main__":
    unittest.main()
