"""Build the single review archive CHATGPT_REVIEW.zip with CSV tables.

Order of work (review-4 safeguard):
  1. run every listed component's tests (tests may touch files);
  2. take ONE snapshot of the exact bytes to archive;
  3. build ARCHIVE_INDEX.csv from those bytes;
  4. write those same bytes into a temporary zip;
  5. verify every indexed size and SHA-256 against the temporary zip, and
     that it holds nothing else, before it replaces the previous archive.

Tables at the archive root:
  ARCHIVE_INDEX.csv  path, component, kind, bytes, sha256,
                     change_since_last_archive (new/changed/unchanged/removed),
                     modified_during_tests (yes/no)
  TEST_RESULTS.csv   component, test_id, outcome, seconds, message;
                     failing subtests get their own rows

Untrusted text cells starting with = + - @, tab or CR get an apostrophe
prefix to reduce spreadsheet-formula risk (not a guarantee for every
spreadsheet program). The script exits 1 if any test fails; the archive is
still built so the failure can be reviewed.

Run from the repository root:
    python tools/make_review_archive.py machine_exchange project01_ordered_units tools [--extra FILE ...]
"""

import csv
import hashlib
import io
import pathlib
import sys
import time
import unittest
import zipfile

ARCHIVE = pathlib.Path("CHATGPT_REVIEW.zip")
EXTRA_FILES = ("README.md", ".gitignore")
TABLES = ("ARCHIVE_INDEX.csv", "TEST_RESULTS.csv")


def cell(value):
    text = str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def kind_of(path):
    parts = pathlib.PurePosixPath(path).parts
    if "evidence" in parts:
        return "evidence"
    if "tests" in parts:
        return "test"
    if path.endswith(".md"):
        return "documentation"
    if path.endswith(".py"):
        return "source"
    return "other"


def list_files(components, extras=()):
    files = []
    for comp in components:
        root = pathlib.Path(comp)
        if not (root / "__init__.py").is_file():
            sys.exit(f"error: {comp} is not a package folder")
        files += sorted(p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    files += [pathlib.Path(p) for p in EXTRA_FILES if pathlib.Path(p).is_file()]
    for extra in extras:  # --extra FILE: a single reviewed document outside the packages
        path = pathlib.Path(extra)
        if path.is_absolute() or ".." in path.parts or not path.is_file():
            sys.exit(f"error: --extra {extra!r} must be an existing file given relative to the repository")
        if path not in files:
            files.append(path)
    return files


def digest_map(files):
    return {f.as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}


def previous_index():
    if not ARCHIVE.exists():
        return {}
    with zipfile.ZipFile(ARCHIVE) as z:
        return {n: hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n not in TABLES}


class _Recorder(unittest.TextTestResult):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.rows, self._start, self._failed_subtests = [], {}, 0

    def startTest(self, test):
        self._start[test.id()] = time.perf_counter()
        self._failed_subtests = 0
        super().startTest(test)

    def _row(self, test, outcome, message=""):
        secs = time.perf_counter() - self._start.get(test.id(), time.perf_counter())
        last = message.strip().splitlines()[-1] if message.strip() else ""
        self.rows.append([test.id(), outcome, f"{secs:.4f}", last])

    def addSuccess(self, test):
        super().addSuccess(test)
        if not self._failed_subtests:
            self._row(test, "pass")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._row(test, "fail", self._exc_info_to_string(err, test))

    def addError(self, test, err):
        super().addError(test, err)
        self._row(test, "error", self._exc_info_to_string(err, test))

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self._row(test, "skip", reason)

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err is not None:
            self._failed_subtests += 1
            kind = "fail" if issubclass(err[0], test.failureException) else "error"
            last = self._exc_info_to_string(err, test).strip().splitlines()[-1]
            self.rows.append([subtest.id(), f"subtest-{kind}", "", last])

    def stopTest(self, test):
        super().stopTest(test)
        if self._failed_subtests and not any(r[0] == test.id() for r in self.rows):
            self._row(test, "fail", f"{self._failed_subtests} failing subtest(s)")


def run_tests(component):
    suite = unittest.defaultTestLoader.discover(f"{component}/tests", top_level_dir=".")
    runner = unittest.TextTestRunner(stream=io.StringIO(), resultclass=_Recorder, verbosity=0)
    result = runner.run(suite)
    return [[component] + row for row in result.rows], result.wasSuccessful()


def to_csv(header, rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header)
    writer.writerows([[cell(v) for v in row] for row in rows])
    return buf.getvalue().encode("utf-8")


def parse_args(argv):
    """<component> ... [--extra FILE ...]: components are package folders; extras are files."""
    components, extras, i = [], [], 0
    while i < len(argv):
        if argv[i] == "--extra":
            if i + 1 >= len(argv):
                sys.exit("error: --extra needs a file name")
            extras.append(argv[i + 1])
            i += 2
        else:
            components.append(argv[i])
            i += 1
    return components, extras


def main(argv):
    components, extras = parse_args(argv)
    if not components:
        sys.exit("usage: python tools/make_review_archive.py <component> [<component> ...] [--extra FILE ...]")
    sys.path.insert(0, ".")
    before_tests = digest_map(list_files(components, extras))
    previous = previous_index()

    # 1. tests first
    test_rows, all_ok = [], True
    for comp in components:
        rows, ok = run_tests(comp)
        test_rows += rows
        all_ok = all_ok and ok

    # 2. one snapshot of the exact bytes to archive
    snapshot = {f.as_posix(): f.read_bytes() for f in list_files(components, extras)}

    # 3. index from the snapshot
    index_rows = []
    for name, data in snapshot.items():
        digest = hashlib.sha256(data).hexdigest()
        change = ("new" if name not in previous else
                  "unchanged" if previous[name] == digest else "changed")
        touched = "yes" if before_tests.get(name) != digest else "no"
        component = name.split("/")[0] if "/" in name else "(root)"
        index_rows.append([name, component, kind_of(name), len(data), digest, change, touched])
    for name in sorted(set(previous) - set(snapshot)):
        index_rows.append([name, name.split("/")[0] if "/" in name else "(root)",
                           kind_of(name), "", "", "removed", ""])
    tables = {
        "ARCHIVE_INDEX.csv": to_csv(["path", "component", "kind", "bytes", "sha256",
                                     "change_since_last_archive", "modified_during_tests"], index_rows),
        "TEST_RESULTS.csv": to_csv(["component", "test_id", "outcome", "seconds", "message"], test_rows),
    }

    # 4. write the same bytes
    tmp = ARCHIVE.with_name(ARCHIVE.name + ".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in snapshot.items():
            z.writestr(name, data)
        for name, data in tables.items():
            z.writestr(name, data)

    # 5. verify the temporary zip against the index before replacing anything
    with zipfile.ZipFile(tmp) as z:
        problems = []
        if z.testzip() is not None:
            problems.append("integrity check failed")
        names = set(z.namelist())
        expected = set(snapshot) | set(tables)
        if names != expected:
            problems.append(f"unexpected entries: {sorted(names ^ expected)}")
        for row in index_rows:
            if row[5] == "removed":
                continue
            data = z.read(row[0])
            if len(data) != row[3] or hashlib.sha256(data).hexdigest() != row[4]:
                problems.append(f"index mismatch for {row[0]}")
        for name, data in tables.items():
            if z.read(name) != data:
                problems.append(f"table mismatch for {name}")
    if problems:
        tmp.unlink()
        sys.exit("error: archive verification failed, previous archive kept: " + "; ".join(problems))
    tmp.replace(ARCHIVE)

    count = lambda rows, i: dict(sorted({r[i]: sum(1 for x in rows if x[i] == r[i]) for r in rows}.items()))
    print(f"{ARCHIVE}: {len(snapshot)} files + {len(tables)} CSV tables (verified against index)")
    print("files by change:", count(index_rows, 5))
    print("files modified during tests:", sum(1 for r in index_rows if r[6] == "yes"))
    print("tests by outcome:", count(test_rows, 2))
    print("archive SHA-256:", hashlib.sha256(ARCHIVE.read_bytes()).hexdigest())
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
