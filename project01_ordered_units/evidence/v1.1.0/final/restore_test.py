"""Restore test of PROJECT-01 1.1.0 from a verified backup (ChatGPT, final evidence review §12).

    python project01_ordered_units/evidence/v1.1.0/final/restore_test.py <backup root> <label>

1. verify the permanent backup against the two trusted fingerprints;
2. restore its whole version folder into a NEW disposable folder (build/restore-<label>/);
3. verify the restored copy against the same fingerprints;
4. with dist/ renamed away (so nothing can use the original executable), run the 15 native acceptance
   tests (NativeOnedir, NativeOnedirTampering) on the restored executable, in a fresh process; the
   tampering tests change only their own disposable copies;
5. verify the restored copy again; put dist/ back and verify it;
6. verify the permanent backup again.
Results: backups/restore_<label>.csv and backups/restore_<label>_tests.txt (relative paths only).
The backup root is given on the command line and never recorded.
"""

import csv
import importlib.util
import os
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
MANIFEST_SHA = "e0436267d18a65c08d91924d8b5219e74323520669220dbc4e0eb15023bb5427"
INDEX_SHA = "e5b42e216c46bb73ed148ea770332d6101663e150a8da03a0546107aba17113a"
TESTS = ["project01_ordered_units.tests.test_runner_store.NativeOnedir",
         "project01_ordered_units.tests.test_runner_store.NativeOnedirTampering"]


def tool():
    spec = importlib.util.spec_from_file_location("backup_artifact",
                                                  ROOT / "project01_ordered_units/packaging/backup_artifact.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main(backup_root, label):
    K = tool()
    out_csv, out_log = HERE / "backups" / f"restore_{label}.csv", HERE / "backups" / f"restore_{label}_tests.txt"
    restored = ROOT / "build" / f"restore-{label}"
    for p in (out_csv, out_log, restored):
        if p.exists():
            sys.exit(f"{p.name} exists; nothing is overwritten (choose a new label)")
    rows = []

    def step(name, ok, detail):
        rows.append([len(rows) + 1, name, "pass" if ok else "FAIL", detail])
        print(rows[-1], flush=True)
        return ok

    def verified(root, name):
        ok, report = K.verify(root, "1.1.0", MANIFEST_SHA, INDEX_SHA)
        return step(name, ok, f"{report['artifact_files']} artifact files, findings {report['findings']}")

    if not verified(backup_root, "permanent backup verified before the restore"):
        return 1
    shutil.copytree(pathlib.Path(backup_root) / "project01" / "v1.1.0", restored / "project01" / "v1.1.0")
    if not verified(restored, "restored copy verified"):
        return 1

    dist, hidden = ROOT / "dist", ROOT / f"dist.hidden-for-restore-{label}"
    os.rename(dist, hidden)
    try:
        step("dist/ renamed away during the tests", not dist.exists(), "the original executable is not reachable")
        env = dict(os.environ, P01_EXE_ARTIFACT=str(restored / "project01" / "v1.1.0"))
        env.pop("P01_EXE_ONEFILE", None)
        proc = subprocess.run([sys.executable, "-B", "-m", "unittest", "-v", *TESTS], cwd=ROOT, env=env,
                              capture_output=True, text=True, timeout=1200)
        text = proc.stdout + proc.stderr
        for p, tag in ((ROOT, "<repo>"), (pathlib.Path.home(), "<home>"), (pathlib.Path(backup_root), "<backup>")):
            text = text.replace(str(p), tag)
        out_log.write_text(text, encoding="utf-8", newline="\n")
        ran = next((line for line in text.splitlines() if line.startswith("Ran ")), "")
        ok_count = sum(1 for line in text.splitlines() if line.endswith("... ok"))
        step("15 native acceptance tests on the restored executable", proc.returncode == 0 and ok_count == 15
             and "skipped" not in text, f"exit {proc.returncode}; {ran}; {ok_count} ok")
    finally:
        os.rename(hidden, dist)
    verified(restored, "restored copy verified again after the tests")
    from machine_runner import ApprovedArtifact, verify_artifact  # noqa: E402
    findings, _ = verify_artifact(ApprovedArtifact("P01", "1.1.0", "1.1.0", "project01/v1.1.0/manifest.json",
                                                   "project01/v1.1.0/project01_v1.1.0", MANIFEST_SHA), dist)
    step("dist/ put back and verified", not findings, f"findings {[f.kind for f in findings]}")
    verified(backup_root, "permanent backup verified again after the restore test")

    with open(out_csv, "x", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["step", "check", "result", "detail"])
        w.writerows(rows)
    return 0 if all(r[2] == "pass" for r in rows) else 1


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    sys.exit(main(sys.argv[1], sys.argv[2]))
