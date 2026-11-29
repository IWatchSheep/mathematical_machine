"""Mutation check of PROJECT-02's cli.py (stage 2), the same method as mutation_check.py for core.py.

Each mutant changes one place in cli.py; it is applied to a COPY of the packages in a new temporary folder and
the PROJECT-02 CLI and source-launcher integration tests run there. A mutant is caught if that run fails.

    python project02_uniform_fitting/evidence/mutation_check_cli.py <label>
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
TESTS = ["project02_uniform_fitting.tests.test_cli",
         "project02_uniform_fitting.tests.test_runner_store.SourceLauncher",
         "project02_uniform_fitting.tests.test_runner_store.SourceLauncherTampering"]
PACKAGES = ("machine_exchange", "machine_runner", "machine_sorter", "project01_ordered_units", "project02_uniform_fitting")

MUTANTS = [
    ("index gaps accepted", "    if indices == expected:\n        return", "    if True:\n        return"),
    ("the culprit is the last sound", "    culprit = min((s for s in sounds if s[column] > missing),",
     "    culprit = max((s for s in sounds if s[column] > missing),"),
    # run 1 had here "a row without sounds accepted": it survived as EQUIVALENT (the core's RowData refuses a
    # row with no groups, at the same location), so the duplicate CLI check was removed.
    ("overlap reported at $.payload", '            raise _input_error(f"{exc} (P02.E1)", where) from None',
     '            raise _input_error(f"{exc} (P02.E1)", "$.payload") from None'),
    ("empty modes accepted", "    if not modes:", "    if False:"),
    ("repeated modes accepted", "    if len(set(modes)) != len(modes):", "    if False:"),
    ("identity length limit 65", "    if len(text) > 64:", "    if len(text) > 65:"),
    ("the wire mode replaced by GIVEN", '        mode = core.FitMode(s["mode"])', "        mode = core.FitMode.GIVEN"),
    ("fit-rows without row_id", "            _merge(result, _fit_rows(fitted.set_id, mode, core.boundaries(row, mode), fitted, row_id=rid))",
     "            _merge(result, _fit_rows(fitted.set_id, mode, core.boundaries(row, mode), fitted))"),
    ("native indices replaced by positions", "                              for i, k in enumerate(core.native_indices(points, lat))]",
     "                              for i, k in enumerate(range(len(points)))]"),
    ("multiple replaced by the gap", '"gap": g, "multiple": m}', '"gap": g, "multiple": 1}'),
    ("unconstrained without reason", '        fit.update(status="unconstrained", reason=fitted.reason)',
     '        fit.update(status="unconstrained")'),
    ("phase uniqueness not checked", '        if r["phase"] in seen:', "        if False:"),
    ("phases walked in key order", '    for r in sorted(payload["rows"], key=lambda r: _original(at, "rows", r["row_id"])):   # as written (C5)',
     '    for r in payload["rows"]:'),
    ("positions of the sorted payload", "    result = normalize(schema, operation(checked.payload, Positions(schema, doc.payload)))",
     "    result = normalize(schema, operation(checked.payload, Positions(schema, checked.payload)))"),
    ("SORT rejections not located", '                        path = f"$.payload.{f.name}[{j}]" + _column_suffix(r.column)',
     '                        path = "$.payload"'),
    ("column suffix dropped", '        return f".{names[0]}" if len(names) == 1 else ""', '        return ""'),
    ("result not normalized", "    result = normalize(schema, operation(checked.payload, Positions(schema, doc.payload)))",
     "    result = operation(checked.payload, Positions(schema, doc.payload))"),
    ("size limit not checked", "    if _too_large(result):", "    if False:"),
    ("self-check skipped", '    schema = approved.fresh().schemas[RULESET]\n    writer = WriterContext("invocation"',
     '    return\n    writer = WriterContext("invocation"'),
    ("gap blocks get a group index", '            if b.kind == "group":\n                block["group_index"]',
     '            if True:\n                block["group_index"]'),
    ("attributes not copied", '"sounds": [dict(s) for s in payload["sounds"]]',
     '"sounds": [{k: v for k, v in s.items() if k != "attribute"} for s in payload["sounds"]]'),
    ("request bundle not checked", '    if doc.payload["type"] != request_bundle:', "    if False:"),
    ("SORT refusal is exit 1", "                     EXIT_INPUT, problems_to_csv(exc.problems))",
     "                     EXIT_INTERNAL, problems_to_csv(exc.problems))"),
    ("error document located at $.payload", "encode_error(INPUT_ERROR, first.message, first.path, provenance, kind=KIND_SCHEMA)",
     'encode_error(INPUT_ERROR, first.message, "$.payload", provenance, kind=KIND_SCHEMA)'),
    ("altered container accepted", "trusted_digest=RULES_SHA256,", "trusted_digest=sha256_hex((folder / RULES_FILE).read_bytes()),"),
    ("source runs claim an exe version", 'def main(argv=None, *, artifact_version="source"):',
     'def main(argv=None, *, artifact_version="1.0.0"):'),
]


def copy_tree(dest):
    for pkg in PACKAGES:
        shutil.copytree(ROOT / pkg, dest / pkg, ignore=shutil.ignore_patterns("__pycache__", "evidence", "packaging"))


def run(where):
    return subprocess.run([sys.executable, "-B", "-m", "unittest", *TESTS], cwd=where, capture_output=True, text=True,
                          timeout=1200)


def main(label):
    out = OUT / f"mutation_cli_{label}.csv"
    if out.exists():
        sys.exit(f"{out.name} exists; evidence is never overwritten")
    source = (ROOT / "project02_uniform_fitting" / "cli.py").read_text(encoding="utf-8")
    rows = []
    with tempfile.TemporaryDirectory(prefix="p02climut-") as tmp:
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
            (work / "project02_uniform_fitting" / "cli.py").write_text(source.replace(old, new), encoding="utf-8",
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
        sys.exit("usage: mutation_check_cli.py <label>")
    sys.exit(main(sys.argv[1]))
