"""Mutation check of PROJECT-01 1.1.0's cli.py: does the test suite catch deliberate errors?

Each mutant changes exactly one place in cli.py (the text must occur exactly once). It is applied to a
COPY of the four packages in a new temporary folder, never to the repository, and the source tests
(test_cli and the source-launcher classes of test_runner_store) run there in a fresh process.
A mutant is caught if that run fails.

    python project01_ordered_units/evidence/v1.1.0/mutation_check.py <label>

writes mutation_<label>.csv beside this script (refusing to overwrite) and exits 1 if any survived.
"""

import csv
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = pathlib.Path(__file__).resolve().parent
TESTS = ["project01_ordered_units.tests.test_cli",
         "project01_ordered_units.tests.test_runner_store.SourceLauncher",
         "project01_ordered_units.tests.test_runner_store.SourceLauncherTampering"]

MUTANTS = [
    ("E7 limit off by one", "    if value > N_MAX:", "    if value >= N_MAX:"),
    ("E7 reported as InputError", "encode_error(UNSUPPORTED_INPUT, exc.message", "encode_error(INPUT_ERROR, exc.message"),
    ("block_length always present", '    if props["is_equal"]:\n        props["block_length"]',
     '    if True:\n        props["block_length"]'),
    ("block starts not advanced", "        start += length\n", "        start += 0\n"),
    ("block index from 1", '"block_index": index,', '"block_index": index + 1,'),
    ("block_count wrong", '"block_count": chain.block_count,', '"block_count": len(chain.cuts),'),
    ("refinement arguments swapped", '"a_refines_b": core.refines(n, a, b)', '"a_refines_b": core.refines(n, b, a)'),
    ("join computed as meet", '"cuts": list(core.join(n, a, b))', '"cuts": list(core.meet(n, a, b))'),
    ("meet computed as join", '"cuts": list(core.meet(n, a, b))', '"cuts": list(core.join(n, a, b))'),
    ("input chains altered in join-meet", '"n": n, "cuts": list(cuts)} for cid', '"n": n, "cuts": list(cuts)[1:]} for cid'),
    ("d | n test inverted", "        if n % d:", "        if not n % d:"),
    ("one divisor dropped", "        ds = core.divisors(n)", "        ds = core.divisors(n)[:-1]"),
    ("K_d of the wrong d", "(n, core.equal_partition_cuts(n, d))", "(n, core.equal_partition_cuts(n, n // d))"),
    ("partitions counted as tau", '"partitions": core.count_partitions(n)', '"partitions": core.count_equal_partitions(n)'),
    ("tau counted wrong", '"equal_partitions": core.count_equal_partitions(n)', '"equal_partitions": core.count_equal_partitions(n) + 0 * n + (n > 1)'),
    ("pair n check removed", "        if na != nb:", "        if False:"),
    # run 4 had here "empty describe accepted" on the old text and "chain and composition id collision
    # accepted" (code removed by E8). Since run 7 (after E8 and P01-R1):
    ("empty describe accepted", 'if ("chains" in payload) == ("compositions" in payload):', "if False:"),
    ("E8: both input forms accepted", 'if ("chains" in payload) == ("compositions" in payload):',
     'if "chains" not in payload and "compositions" not in payload:'),
    ("P01-R1: positions of the sorted payload", "operation(checked.payload, Positions(schema, doc.payload))",
     "operation(checked.payload, Positions(schema, checked.payload))"),
    ("P01-R1: generated-id location wrong", 'jid = _new_id(f"{pid}.join", taken, at.row("pairs", pid) + ".pair_id")',
     'jid = _new_id(f"{pid}.join", taken, at.row("pairs", pid) + ".pair")'),
    ("generated id collision accepted", "    if len(text) > 64 or text in taken:", "    if len(text) > 64:"),
    ("composition cuts altered", "        chains[row[\"chain_id\"]] = (n, cuts)", "        chains[row[\"chain_id\"]] = (n, cuts[1:])"),
    ("composition size not limited", "        _n(total, f\"{where}.parts\")", "        pass"),
    ("cut range not checked", "        cuts = core.validate_cuts(n, row[\"cuts\"])", "        cuts = tuple(row[\"cuts\"])"),
    ("request bundle not checked", '    if doc.payload["type"] != request_bundle:', "    if False:"),
    ("request SORT ignored", "    if not checked.accepted:", "    if False:"),
    ("SORT refusal is exit 1", "                     EXIT_INPUT, problems_to_csv(exc.problems))",
     "                     EXIT_INTERNAL, problems_to_csv(exc.problems))"),
    ("no problem report for SORT refusals", "EXIT_INPUT, problems_to_csv(exc.problems))", "EXIT_INPUT, None)"),
    # run 7: this text still named the line before P01-R1, so the mutant was not applied (recorded so)
    ("result not normalized", "    return normalize(schema, operation(checked.payload, Positions(schema, doc.payload)))",
     "    return operation(checked.payload, Positions(schema, doc.payload))"),
    ("self-check skipped", '    schema = approved.fresh().schemas[RULESET]\n    writer = WriterContext("invocation"',
     '    return\n    writer = WriterContext("invocation"'),
    ("provenance names another input", '[("input", sha256_hex(data))]', '[("input", sha256_hex(data + b" "))]'),
    ("source runs claim an exe version", 'def main(argv=None, *, artifact_version="source"):',
     'def main(argv=None, *, artifact_version="1.1.0"):'),
    ("usage error exit code", "        print(exc, file=sys.stderr)\n        return EXIT_INPUT",
     "        print(exc, file=sys.stderr)\n        return EXIT_INTERNAL"),
    ("altered container accepted", "trusted_digest=RULES_SHA256,", "trusted_digest=sha256_hex((folder / RULES_FILE).read_bytes()),"),
]


def copy_tree(dest):
    for pkg in ("machine_exchange", "machine_runner", "machine_sorter", "project01_ordered_units"):
        shutil.copytree(ROOT / pkg, dest / pkg, ignore=shutil.ignore_patterns("__pycache__", "v1.1.0"))


def main(label):
    out = OUT / f"mutation_{label}.csv"
    if out.exists():
        sys.exit(f"{out.name} exists; evidence is never overwritten")
    source = (ROOT / "project01_ordered_units" / "cli.py").read_text(encoding="utf-8")
    rows = []
    with tempfile.TemporaryDirectory(prefix="p01mut-") as tmp:
        base = pathlib.Path(tmp) / "base"
        copy_tree(base)
        baseline = subprocess.run([sys.executable, "-B", "-m", "unittest", *TESTS], cwd=base, capture_output=True,
                                  text=True, timeout=1200)
        if baseline.returncode != 0:
            sys.exit("the unmutated copy fails its tests:\n" + baseline.stderr[-3000:])
        for i, (name, old, new) in enumerate(MUTANTS, 1):
            if source.count(old) != 1:
                rows.append([i, name, "not-applied", f"text occurs {source.count(old)} times", ""])
                continue
            work = pathlib.Path(tmp) / f"m{i:02d}"
            copy_tree(work)
            (work / "project01_ordered_units" / "cli.py").write_text(source.replace(old, new), encoding="utf-8",
                                                                      newline="\n")
            t = time.monotonic()
            proc = subprocess.run([sys.executable, "-B", "-m", "unittest", *TESTS], cwd=work, capture_output=True,
                                  text=True, timeout=1200)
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
