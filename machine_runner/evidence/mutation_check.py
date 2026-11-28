"""Negative controls for INFRA-02: each safeguard, removed on purpose, must be caught.

For each mutant, machine_exchange and machine_runner are copied into a new
temporary folder, ONE line of machine_runner is changed, and the full
machine_runner test suite runs there in a separate process. A mutant is
caught when that suite fails. The unmodified copy must pass.

Run from the repository root:  python machine_runner/evidence/mutation_check.py
"""

import pathlib
import shutil
import subprocess
import sys
import tempfile

MUTANTS = [
    ("integrity ignores unexpected files", "integrity.py",
     "        if path not in listed:\n",
     "        if False:\n"),
    ("integrity compares sizes only, not hashes", "integrity.py",
     "        if digest != entry[\"sha256\"]:\n",
     "        if False:\n"),
    ("call manifest digest not checked", "manifest.py",
     "    if actual != expected_sha256:\n",
     "    if False:\n"),
    ("no verification after the run", "runner.py",
     "        if after:\n",
     "        if False:\n"),
    ("provenance not checked", "runner.py",
     "            problems = self._provenance_problems(doc.provenance, approved, input_bytes)\n",
     "            problems = []\n"),
    ("one shared working directory (stale outputs possible)", "runner.py",
     "        workdir = pathlib.Path(tempfile.mkdtemp(prefix=f\"{invocation.component}-\", dir=self.runs_root))\n",
     "        workdir = self.runs_root / 'shared'; workdir.mkdir(exist_ok=True)\n"),
    ("stale files in the working directory ignored", "runner.py",
     "        if existing:  # a fresh directory is empty; anything here is stale and is never read\n",
     "        if False:\n"),
    ("publish accepts failed runs (status not compared)", "runner.py",
     "        add(\"status\", OK, getattr(result, \"status\", None) if is_result else None, \"the run did not succeed\")\n",
     "        add(\"status\", OK, OK, \"\")\n"),
    ("output after an abnormal exit is trusted", "runner.py",
     "        if code == EXIT_OK:\n",
     "        if code in (EXIT_OK, 3):\n"),
    # review 8
    ("R1: links in the original paths not checked", "integrity.py",
     "        if link is not None:\n",
     "        if False:\n"),
    ("R2: publish trusts the row without checking its seal", "runner.py",
     "        row_ok = isinstance(row, ResultRow) and row.intact()\n",
     "        row_ok = isinstance(row, ResultRow)\n"),
    ("R2: output bytes not compared with the sealed row", "runner.py",
     "                and sha256_hex(self.data) == row.output_sha256)\n",
     "                )\n"),
    ("R2/R9: seals never checked", "rows.py",
     "    return isinstance(row.seal, str) and hmac.compare_digest(row.seal, expected)\n",
     "    return True\n"),
    # review 9 (rows and columns)
    ("R9: run_id column not compared", "runner.py",
     "        for column in INVOCATION_COLUMNS:\n",
     "        for column in INVOCATION_COLUMNS[1:]:\n"),
    ("R9: expected invocation not checked", "runner.py",
     "        inv_ok = isinstance(expected, Invocation) and expected.intact()\n",
     "        inv_ok = True\n"),
    ("R9: runner ledger not consulted", "runner.py",
     "        recorded = row_ok and ledger is not None and hmac.compare_digest(ledger, row.seal)\n",
     "        recorded = row_ok\n"),
    ("R9: an invocation may run twice", "runner.py",
     "        if invocation.run_id in self._executed:\n",
     "        if False:\n"),
    ("R9: result object not compared with its row", "runner.py",
     "        for column in (\"run_id\", \"component\", \"interface_version\", \"artifact_version\"):\n",
     "        for column in ():\n"),
    ("R9: input bytes not checked against the invocation", "runner.py",
     "        if sha256_hex(input_bytes) != invocation.input_sha256:\n",
     "        if False:\n"),
    ("R3: predictable temporary name", "runner.py",
     "    fd, tmp_name = tempfile.mkstemp(prefix=f\".{path.name}.\", suffix=\".tmp\", dir=path.parent)\n",
     "    tmp_name = str(path) + '.tmp'; fd = os.open(tmp_name, os.O_WRONLY | os.O_CREAT | os.O_TRUNC)\n"),
    ("unreadable folders ignored", "manifest.py",
     "    if errors:  # an unreadable folder is never treated as verified\n",
     "    if False:\n"),
    ("output file type not checked", "runner.py",
     "            if not regular:\n",
     "            if False:\n"),
    ("zero timeout silently replaced by the default", "runner.py",
     "        timeout = self.timeout if timeout_seconds is None else _check_timeout(timeout_seconds)\n",
     "        timeout = timeout_seconds or self.timeout\n"),
    # Removing only the first line below is an EQUIVALENT mutant since review 9: freeze()
    # independently turns any "ok" without a sealed row into record-failed (run22 shows it
    # "not caught" for that reason). The control therefore removes both layers together.
    ("record failure still reported as success (both layers removed)", [
        ("runner.py", "            state.status = RECORD_FAILED\n", "            pass\n"),
        ("runner.py", "                values[\"status\"] = RECORD_FAILED\n", "                pass\n"),
    ]),
]


def run_suite(root):
    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "machine_runner/tests",
                           "-t", "."], cwd=root, capture_output=True, text=True, timeout=600)
    last = proc.stderr.strip().splitlines()[-1] if proc.stderr.strip() else "(no output)"
    return proc.returncode, last


def copy_packages(dest):
    for pkg in ("machine_exchange", "machine_runner"):
        shutil.copytree(pkg, dest / pkg, ignore=shutil.ignore_patterns("__pycache__", "evidence"))


def main():
    ok = True
    with tempfile.TemporaryDirectory() as d:
        base = pathlib.Path(d) / "unmodified"
        copy_packages(base)
        rc, last = run_suite(base)
        print(f"unmodified copy: rc={rc} [{last}] (expected pass)")
        ok = ok and rc == 0
        for i, mutant in enumerate(MUTANTS):
            # (name, file, old, new) or (name, [(file, old, new), ...]) for a multi-edit mutant
            name, edits = (mutant[0], [mutant[1:]]) if len(mutant) == 4 else (mutant[0], mutant[1])
            root = pathlib.Path(d) / f"mutant{i}"
            copy_packages(root)
            applied = True
            for filename, old, new in edits:
                target = root / "machine_runner" / filename
                text = target.read_text(encoding="utf-8")
                if text.count(old) != 1:
                    print(f"mutant '{name}': could not apply (pattern found {text.count(old)} times)")
                    applied = False
                    break
                target.write_text(text.replace(old, new), encoding="utf-8")
            if not applied:
                ok = False
                continue
            rc, last = run_suite(root)
            caught = rc != 0
            print(f"mutant '{name}': rc={rc} [{last}] -> {'CAUGHT' if caught else 'NOT CAUGHT'}")
            ok = ok and caught
    print("MUTATION CHECK:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
