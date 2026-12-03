"""Run one suite, or all seven, and classify skips.

    python project03_subdivisions_cycles/evidence/v1.0.0/final/run_regression.py
    python project03_subdivisions_cycles/evidence/v1.0.0/final/run_regression.py <suite>

A skip recorded before the test starts is class-level. A skip after startTest is one test method.
This follows the PROJECT-02 regression script and adds project03_subdivisions_cycles.
"""

import json
import os
import sys
import time
import unittest

SUITES = ["machine_exchange", "machine_runner", "machine_sorter", "project01_ordered_units",
          "project02_uniform_fitting", "project03_subdivisions_cycles", "tools"]


class Classified(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.rows, self.started, self.t0 = [], set(), {}

    def startTest(self, test):
        self.started.add(test.id())
        self.t0[test.id()] = time.perf_counter()
        super().startTest(test)

    def _row(self, test, outcome, message=""):
        secs = time.perf_counter() - self.t0.get(test.id(), time.perf_counter())
        self.rows.append({"id": test.id(), "outcome": outcome, "seconds": round(secs, 4), "message": message})

    def addSuccess(self, test):
        super().addSuccess(test)
        self._row(test, "pass")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._row(test, "fail", self._exc_info_to_string(err, test).strip().splitlines()[-1])

    def addError(self, test, err):
        super().addError(test, err)
        self._row(test, "error", self._exc_info_to_string(err, test).strip().splitlines()[-1])

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        kind = "skip-method" if test.id() in self.started else "skip-class"
        self.rows.append({"id": test.id(), "outcome": kind, "seconds": 0, "message": str(reason)})


def run_suite(name):
    sys.path.insert(0, ".")
    started = time.perf_counter()
    suite = unittest.defaultTestLoader.discover(f"{name}/tests", top_level_dir=".")
    result = unittest.TextTestRunner(stream=open(os.devnull, "w"), resultclass=Classified, verbosity=0).run(suite)
    counts = {}
    for row in result.rows:
        counts[row["outcome"]] = counts.get(row["outcome"], 0) + 1
    classes = {}
    for row in result.rows:
        if row["outcome"] == "skip-class":
            classes.setdefault(row["message"], []).append(row["id"])
    ids = [row["id"] for row in result.rows]
    return {"suite": name, "testsRun": result.testsRun, "wasSuccessful": result.wasSuccessful(),
            "seconds": round(time.perf_counter() - started, 3), "counts": counts,
            "rows": len(result.rows), "unique_ids": len(set(ids)),
            "duplicate_ids": sorted({i for i in ids if ids.count(i) > 1}),
            "class_skips": {reason: len(names) for reason, names in classes.items()},
            "method_skips": [row for row in result.rows if row["outcome"] == "skip-method"],
            "failures": [row for row in result.rows if row["outcome"] in ("fail", "error")]}


if __name__ == "__main__":
    names = sys.argv[1:] or SUITES
    reports = [run_suite(name) for name in names]
    json.dump(reports, sys.stdout, indent=1)
    print()
    sys.exit(0 if all(report["wasSuccessful"] for report in reports) else 1)
