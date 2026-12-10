"""Reliability check for PROJECT-01 (README §B: runtime reliability concern).

Runs the full test suite and an exhaustive result fingerprint (N = 1..12)
in fresh interpreter processes. The check fails on any crash, test failure,
malformed fingerprint, fingerprint differing between runs, or fingerprint
differing from the independently established reference.

Run from the repository root:
    python -m project01_ordered_units.reliability_check [runs]

runs must be a positive integer (default 5). One run is reported as a single
successful run only; consistency evidence needs at least two runs.
"""

import os
import platform
import re
import subprocess
import sys

# Established independently: Claude on Windows (CPython 3.15.2: venv, system
# and free-threaded builds) and ChatGPT on Linux (CPython 3.13.5).
# It is valid only for FINGERPRINT_CODE exactly as written below; any change
# to that code requires a new, independently reviewed reference.
REFERENCE_FINGERPRINT = "f62d9083be9d3d64626b3e42b57dda72587d4dfada3771ca0d71a930b1c3099d"

DEFAULT_RUNS = 5

FINGERPRINT_CODE = r"""
import hashlib
from project01_ordered_units import *
h = hashlib.sha256()
for n in range(1, 13):
    cut_sets = list(all_cut_sets(n))
    for k in cut_sets:
        c = cuts_to_composition(n, k)
        h.update(repr((n, k, c, composition_to_cuts(c), equal_block_length(n, k))).encode())
    for a in cut_sets[:64]:
        for b in cut_sets[:64]:
            h.update(repr((refines(n, a, b), join(n, a, b), meet(n, a, b))).encode())
    h.update(repr((count_partitions(n), count_equal_partitions(n), divisors(n))).encode())
print(h.hexdigest())
"""

_SHA256_HEX = re.compile(r"[0-9a-f]{64}")


def parse_runs(argv):
    """Return the run count from argv (list of args after the program name).

    Raises ValueError for a missing-but-malformed, non-integer, zero or
    negative count, or for extra arguments.
    """
    if not argv:
        return DEFAULT_RUNS
    if len(argv) > 1:
        raise ValueError(f"expected at most one argument, got {len(argv)}")
    text = argv[0].strip()
    if not re.fullmatch(r"[+-]?\d+", text):
        raise ValueError(f"run count must be an integer, got {argv[0]!r}")
    runs = int(text)
    if runs < 1:
        raise ValueError(f"run count must be at least 1, got {runs}")
    return runs


def is_sha256_hex(text):
    """True iff text is exactly 64 lowercase hexadecimal characters."""
    return isinstance(text, str) and _SHA256_HEX.fullmatch(text) is not None


def _run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main(argv=None):
    try:
        runs = parse_runs(sys.argv[1:] if argv is None else argv)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    py = sys.executable
    # Only the file name is printed, so logs carry no private local paths.
    in_venv = sys.prefix != sys.base_prefix
    print(f"interpreter: {os.path.basename(py)}  (virtual environment: {in_venv})")
    print(f"python:      {sys.version.split()[0]}  ({platform.python_implementation()})")
    print(f"platform:    {platform.platform()}")
    print(f"runs:        {runs}")
    print(f"reference:   {REFERENCE_FINGERPRINT}\n")

    digests, ok = [], True
    for i in range(1, runs + 1):
        tests = _run([py, "-m", "unittest", "discover", "-s",
                      "project01_ordered_units/tests", "-t", "."])
        lines = tests.stderr.strip().splitlines()
        summary = f"{lines[-3]} / {lines[-1]}" if len(lines) >= 3 else "(no output)"
        fp = _run([py, "-c", FINGERPRINT_CODE])
        digest = fp.stdout.strip()
        well_formed = fp.returncode == 0 and is_sha256_hex(digest)
        matches_ref = well_formed and digest == REFERENCE_FINGERPRINT
        digests.append(digest if well_formed else None)
        print(f"run {i}: tests rc={tests.returncode} [{summary}]  "
              f"fingerprint {'well-formed' if well_formed else 'MALFORMED'}, "
              f"{'matches reference' if matches_ref else 'DOES NOT MATCH reference'}")
        if tests.returncode != 0 or not well_formed or not matches_ref:
            ok = False
            print(tests.stderr[-2000:], fp.stdout[-500:], fp.stderr[-2000:])

    consistent = None not in digests and len(set(digests)) == 1
    print()
    print(f"all fingerprints well-formed SHA-256: {None not in digests}")
    print(f"all fingerprints match reference:     "
          f"{all(d == REFERENCE_FINGERPRINT for d in digests)}")
    if runs >= 2:
        print(f"identical across {runs} runs:         {consistent}")
    ok = ok and consistent

    if not ok:
        print("RELIABILITY CHECK: FAIL")
        return 1
    if runs == 1:
        print("RELIABILITY CHECK: SINGLE RUN PASSED "
              "(matches reference; no repeated-run consistency evidence)")
    else:
        print(f"RELIABILITY CHECK: PASS ({runs} consistent runs, matching reference)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
