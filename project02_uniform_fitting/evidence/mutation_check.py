"""Mutation check of PROJECT-02's core.py: does the test suite catch deliberate errors?

Each mutant changes exactly one place in core.py (the text must occur exactly once). It is applied to a COPY
of the packages in a new temporary folder, never to the repository, and the PROJECT-02 tests run there in a
fresh process. A mutant is caught if that run fails. Mathematically equivalent changes are not listed
(for example gaps measured from the first point give the same gcd as consecutive gaps).

    python project02_uniform_fitting/evidence/mutation_check.py <label>

writes mutation_<label>.csv beside this script (refusing to overwrite) and exits 1 if any survived.
"""

import csv
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).resolve().parent

MUTANTS = [
    ("gcd replaced by min", "return Fraction(math.gcd(*(int(v * scale) for v in nonzero)), scale)",
     "return Fraction(min(abs(int(v * scale)) for v in nonzero), scale)"),
    ("offset not reduced mod width", "        return cls(point % width, width)", "        return cls(point, width)"),
    ("offset may equal width", "        if not 0 <= offset < width:", "        if not 0 <= offset <= width:"),
    ("index_of rounds", "return int(q) if q.denominator == 1 else OffGrid(Fraction(t), self)",
     "return int(q) if True else OffGrid(Fraction(t), self)"),
    ("index_of off by one", "return int(q) if q.denominator == 1 else OffGrid(Fraction(t), self)",
     "return int(q) + 1 if q.denominator == 1 else OffGrid(Fraction(t), self)"),
    ("zero-length sounds accepted", "        if not start < end:", "        if not start <= end:"),
    ("meeting groups refused", "            if left.end > right.start:", "            if left.end >= right.start:"),
    ("overlapping groups accepted", "            if left.end > right.start:", "            if False:"),
    ("G boundaries: span starts only", "points = {p for span in group_spans(row) for p in (span.start, span.end)}",
     "points = {p for span in group_spans(row) for p in (span.start,)}"),
    ("S boundaries from spans", "points = {p for group in row.groups for s in group for p in (s.start, s.end)}",
     "points = {p for span in group_spans(row) for p in (span.start, span.end)}"),
    ("singleton fitted", "    if len(points) < 2:\n        return None", "    if len(points) < 1:\n        return None"),
    ("repeated points accepted", "        if not a < b:", "        if not a <= b:"),
    ("set_id format", 'set_id = f"{row.row_id}.{mode.value}"', 'set_id = f"{row.row_id}-{mode.value}"'),
    ("GIVEN mode allowed for rows", "    elif mode is FitMode.S:", "    elif mode in (FitMode.S, FitMode.GIVEN):"),
    ("width_ratio ignores modes", "        if not isinstance(f, Fitted) or f.mode is not mode:",
     "        if not isinstance(f, Fitted):"),
    ("width_ratio across rows", "    if fit_g.row_id is None or fit_g.row_id != fit_s.row_id:", "    if False:"),
    ("bool accepted", "    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):",
     "    if not isinstance(value, (int, Fraction)):"),
    ("float accepted", "    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):",
     "    if isinstance(value, bool) or not isinstance(value, (int, Fraction, float)):"),
    ("skeleton base from the first end", "    base = lat.index_of(spans[0].start)", "    base = lat.index_of(spans[0].end)"),
    ("skeleton: every block a group", "        if k < len(spans) and spans[k].start == start:", "        if k < len(spans):"),
    ("skeleton: group cuts missing", "    cuts = sorted({lat.index_of(p) - base for s in spans for p in (s.start, s.end)} - {0, n})",
     "    cuts = sorted({lat.index_of(s.start) - base for s in spans} - {0, n})"),
    ("multiples replaced by gaps", "    return tuple((b - a, j - i) for a, b, i, j in zip(points, points[1:], idx, idx[1:]))",
     "    return tuple((b - a, b - a) for a, b, i, j in zip(points, points[1:], idx, idx[1:]))"),
    ("off-grid points accepted as indices", "        if isinstance(i, OffGrid):\n            raise ValueError",
     "        if False:\n            raise ValueError"),
    ("fit-set default mode G", "def fit_set(set_id, points, mode=FitMode.GIVEN):", "def fit_set(set_id, points, mode=FitMode.G):"),
    ("a row without groups accepted", "        if not groups:\n            raise", "        if False:\n            raise"),
    ("unconstrained reason changed", 'UNCONSTRAINED_REASON = "fewer than 2 boundary points"',
     'UNCONSTRAINED_REASON = "no coarsest width"'),
]


def copy_tree(dest):
    for pkg in ("project01_ordered_units", "project02_uniform_fitting"):
        shutil.copytree(ROOT / pkg, dest / pkg, ignore=shutil.ignore_patterns("__pycache__", "evidence", "packaging"))


def run(where):
    return subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "project02_uniform_fitting/tests",
                           "-t", "."], cwd=where, capture_output=True, text=True, timeout=600)


def main(label):
    out = OUT / f"mutation_{label}.csv"
    if out.exists():
        sys.exit(f"{out.name} exists; evidence is never overwritten")
    source = (ROOT / "project02_uniform_fitting" / "core.py").read_text(encoding="utf-8")
    rows = []
    with tempfile.TemporaryDirectory(prefix="p02mut-") as tmp:
        base = pathlib.Path(tmp) / "base"
        copy_tree(base)
        if run(base).returncode != 0:
            sys.exit("the unmutated copy fails its tests")
        for i, (name, old, new) in enumerate(MUTANTS, 1):
            if source.count(old) != 1:
                rows.append([i, name, "not-applied", f"text occurs {source.count(old)} times", ""])
                print(*rows[-1], sep="  ", flush=True)
                continue
            work = pathlib.Path(tmp) / f"m{i:02d}"
            copy_tree(work)
            (work / "project02_uniform_fitting" / "core.py").write_text(source.replace(old, new), encoding="utf-8",
                                                                        newline="\n")
            t = time.monotonic()
            proc = run(work)
            last = [line for line in proc.stderr.splitlines() if line.startswith(("FAILED", "OK"))]
            rows.append([i, name, "caught" if proc.returncode else "SURVIVED", last[-1] if last else "",
                         round(time.monotonic() - t, 1)])
            print(*rows[-1], sep="  ", flush=True)
            shutil.rmtree(work, ignore_errors=True)
    with open(out, "x", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["mutant", "description", "outcome", "test_summary", "seconds"])
        w.writerows(rows)
    caught = sum(r[2] == "caught" for r in rows)
    print(f"{caught}/{len(MUTANTS)} caught")
    return 0 if caught == len(MUTANTS) else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: mutation_check.py <label>")
    sys.exit(main(sys.argv[1]))
