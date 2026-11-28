"""Fingerprints of the protected baseline of PROJECT-01 1.1.0 (README §F.0 step 4).

Protected, and never changed by 1.1.0:
- the frozen INFRA-03 sorter (its 11 modules; the algorithm of
  machine_sorter/tests/test_container_boundary.sorter_fingerprint);
- PROJECT-01's accepted core: core.py, __init__.py, demo.py, reliability_check.py and its tests
  (the 29 accepted mathematical tests are in tests/test_project01.py);
- INFRA-01 (machine_exchange) and INFRA-02 (machine_runner): every .py file, tests included.

Each group's identity is the SHA-256 of "name:sha256\\n" lines over its files, hashed from
**the bytes Git stores** (the committed blob at HEAD, read with `git show`). For each file the
CSV also gives the SHA-256 of the working-tree bytes and whether Git sees the working tree as
unchanged (`git diff --quiet HEAD`). On Windows with core.autocrlf some INFRA-01/02 files have
CRLF working-tree bytes, so their working-tree hash differs from the blob while Git reports no
change; the blob is the identity.

Usage (from the repository root):
    python project01_ordered_units/evidence/v1.1.0/baseline_fingerprints.py <label>
writes baseline_<label>.csv and baseline_<label>_groups.csv beside this script, refusing to
overwrite an existing file (failed or earlier runs are kept).
"""

import csv
import hashlib
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = pathlib.Path(__file__).resolve().parent

SORTER = ["__init__", "bootstrap", "checker", "generator", "meta", "router", "sorter", "store", "tagged",
          "tagger", "values"]
GROUPS = {
    "INFRA-03 sorter (frozen)": [f"machine_sorter/{m}.py" for m in SORTER],
    "PROJECT-01 accepted core and tests": [
        "project01_ordered_units/__init__.py", "project01_ordered_units/core.py",
        "project01_ordered_units/demo.py", "project01_ordered_units/reliability_check.py",
        "project01_ordered_units/tests/__init__.py", "project01_ordered_units/tests/test_project01.py",
        "project01_ordered_units/tests/test_reliability_check.py"],
}
SORTER_FROZEN = "e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7"


def tracked(prefix):
    out = subprocess.run(["git", "ls-files", prefix], cwd=ROOT, capture_output=True, text=True, check=True)
    return sorted(p for p in out.stdout.split() if p.endswith(".py"))


def blob(path):
    return subprocess.run(["git", "show", f"HEAD:{path}"], cwd=ROOT, capture_output=True, check=True).stdout


def unchanged(path):
    return subprocess.run(["git", "diff", "--quiet", "HEAD", "--", path], cwd=ROOT).returncode == 0


def combined(files):
    return hashlib.sha256("".join(f"{n}:{h}\n" for n, h in files).encode("ascii")).hexdigest()


def main(label):
    groups = dict(GROUPS)
    groups["INFRA-01 machine_exchange"] = tracked("machine_exchange")
    groups["INFRA-02 machine_runner"] = tracked("machine_runner")
    file_csv, group_csv = OUT / f"baseline_{label}.csv", OUT / f"baseline_{label}_groups.csv"
    for p in (file_csv, group_csv):
        if p.exists():
            sys.exit(f"{p.name} exists; evidence is never overwritten (choose another label)")
    file_rows, group_rows = [], []
    for group, paths in groups.items():
        hashes = []
        for path in paths:
            b = hashlib.sha256(blob(path)).hexdigest()
            w = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
            name = pathlib.PurePosixPath(path).name if group.startswith("INFRA-03") else path
            hashes.append((name, b))
            file_rows.append([group, path, b, w, b == w, unchanged(path)])
        whole = combined(hashes)
        group_rows.append([group, len(paths), whole,
                           (whole == SORTER_FROZEN) if group.startswith("INFRA-03") else "",
                           all(r[5] for r in file_rows if r[0] == group)])
    with open(file_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["group", "path", "blob_sha256", "worktree_sha256", "worktree_bytes_equal_blob",
                    "git_reports_unchanged"])
        w.writerows(file_rows)
    with open(group_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["group", "files", "combined_blob_sha256", "equals_frozen_sorter_fingerprint",
                    "all_files_unchanged"])
        w.writerows(group_rows)
    for row in group_rows:
        print(*row, sep="  ")
    return 0 if all(r[4] for r in group_rows) and group_rows[0][3] is True else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: baseline_fingerprints.py <label>")
    sys.exit(main(sys.argv[1]))
