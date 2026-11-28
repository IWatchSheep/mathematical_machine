"""Negative controls for INFRA-03 S-1/S-2: each safeguard, removed on purpose, must be caught.

For each mutant, machine_exchange and machine_sorter are copied into a new
temporary folder, ONE line of machine_sorter is changed, and the full
machine_sorter test suite runs there in a separate process. A mutant is caught
when that suite fails. The unmodified copy must pass.

Mutants (generated from the source, so none can be forgotten):
- every place where the checker reports a finding (``f.add("Kn", "code", ...``)
  is silenced, one at a time;
- every check S.K1-S.K11 is removed from CHECKS, one at a time;
- seven bootstrap safeguards (S-1) and two checker mechanisms (the conformity gate label and
  the approved scope) are weakened, one at a time.

Run from the repository root:  python machine_sorter/evidence/mutation_check.py
Writes a CSV row per mutant to stdout's companion file mutation_results.csv when
--csv PATH is given.
"""

import concurrent.futures
import csv
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
SILENCE = "(lambda *a, **k: None)("

BOOTSTRAP_MUTANTS = [
    ("S-1 ColumnRule.unit optional", "bootstrap.py",
     '"column_type": _S, "list_item_type": _opt(_S), "unit": _S,\n        "presence": _S, "is_key"',
     '"column_type": _S, "list_item_type": _opt(_S), "unit": _opt(_S),\n        "presence": _S, "is_key"'),
    ("S-1 ColumnRule.position accepts text", "bootstrap.py",
     '"position": _I, "column_type": _S,', '"position": _S, "column_type": _S,'),
    ("S-1 Literal.rat not rational", "bootstrap.py",
     '"int": _opt(INTEGER), "rat": _opt(RATIONAL),', '"int": _opt(INTEGER), "rat": _opt(STRING),'),
    ("S-1 read_rules accepts any payload type", "bootstrap.py",
     "return decode_document(data, REGISTRY, allowed=RULES, require_canonical=require_canonical)",
     "return decode_document(data, REGISTRY, allowed=None, require_canonical=require_canonical)"),
    ("S-1 read_rules ignores require_canonical", "bootstrap.py",
     "return decode_document(data, REGISTRY, allowed=RULES, require_canonical=require_canonical)",
     "return decode_document(data, REGISTRY, allowed=RULES, require_canonical=False)"),
    ("S-1 ArchColumn.list_item_type not read", "bootstrap.py",
     '"architecture_id": _S, "column": _S, "column_type": _S, "list_item_type": _opt(_S), "unit": _S,',
     '"architecture_id": _S, "column": _S, "column_type": _S, "unit": _S,'),
    ("S-1 ColumnRule primary key loses 'column'", "bootstrap.py",
     '"ColumnRule": ("ruleset_id", "version", "table", "column"),', '"ColumnRule": ("ruleset_id", "version", "table"),'),
]


CHECKER_MUTANTS = [
    ("every finding labelled structure (no conformity gate)", "checker.py",
     'gate = "conformity" if (check, code) in CONFORMITY_CODES else "structure"', 'gate = "structure"'),
    ("approved scope ignored", "checker.py",
     'self.scope = {(r["component"], r["command"]): r for r in reference["scope"]}', 'self.scope = {}'),
]


def generated_mutants():
    lines = (ROOT / "machine_sorter" / "checker.py").read_text(encoding="utf-8").split("\n")
    mutants = []
    for number, line in enumerate(lines, 1):
        m = re.search(r'f\.add\("(K\d+)", "([a-z-]+)"', line)
        if m:
            mutants.append((f"silence {m.group(1)} {m.group(2)} (checker.py line {number})", "checker.py",
                            number, line.replace("f.add(", SILENCE, 1)))
        m = re.fullmatch(r'    \("(K\d+)", check_k\d+\),', line)
        if m:
            mutants.append((f"remove check {m.group(1)} from CHECKS", "checker.py", number, ""))
    return mutants


def run_suite(mutate):
    with tempfile.TemporaryDirectory(prefix="sorter-mutant-") as tmp:
        tmp = pathlib.Path(tmp)
        for pkg in ("machine_exchange", "machine_sorter"):
            shutil.copytree(ROOT / pkg, tmp / pkg, ignore=shutil.ignore_patterns("__pycache__", "evidence"))
        if mutate:
            mutate(tmp)
        proc = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "machine_sorter/tests",
                               "-t", "."], cwd=tmp, capture_output=True, text=True, timeout=600)
        return proc.returncode, (proc.stderr.strip().splitlines() or ["(no output)"])[-1]


def line_mutant(filename, number, new_line):
    def mutate(tmp):
        path = tmp / "machine_sorter" / filename
        lines = path.read_text(encoding="utf-8").split("\n")
        lines[number - 1] = new_line
        path.write_text("\n".join(lines), encoding="utf-8")
    return mutate


def text_mutant(filename, old, new):
    def mutate(tmp):
        path = tmp / "machine_sorter" / filename
        text = path.read_text(encoding="utf-8")
        if text.count(old) != 1:
            raise SystemExit(f"stale mutant pattern in {filename}: {old!r}")
        path.write_text(text.replace(old, new), encoding="utf-8")
    return mutate


def main():
    csv_path = sys.argv[sys.argv.index("--csv") + 1] if "--csv" in sys.argv else None
    code, last = run_suite(None)
    print(f"unmodified copy: {'passes' if code == 0 else 'FAILS'} ({last})")
    if code != 0:
        return 1
    jobs = [(name, line_mutant(f, n, new)) for name, f, n, new in generated_mutants()]
    jobs += [(name, text_mutant(f, old, new)) for name, f, old, new in BOOTSTRAP_MUTANTS + CHECKER_MUTANTS]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda job: (job[0],) + run_suite(job[1]), jobs))
    survived = [r for r in results if r[1] == 0]
    for name, code, last in results:
        print(f"{'caught  ' if code else 'SURVIVED'}  {name}  ->  {last}")
    print(f"\nmutants: {len(results)}; caught: {len(results) - len(survived)}; survived: {len(survived)}")
    if csv_path:
        with open(csv_path, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["mutant", "caught", "suite_last_line"])
            for name, code, last in results:
                w.writerow([name, "yes" if code else "no", last])
    return 1 if survived else 0


if __name__ == "__main__":
    sys.exit(main())
