"""Restore test of PROJECT-02 1.0.0 from a verified external backup.

    python project02_uniform_fitting/evidence/v1.0.0/final/restore_test.py <backup root> <label>

Follows PROJECT-01's accepted restoration procedure. The supplemental investigation is checked
separately; the frozen backup tool is not modified. The backup root is given on the command line
and is never recorded. Reports are written beside this script, outside the trusted records index.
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
MANIFEST_SHA = "52ee92bad2c9fb9de5f4661db65ff9344632713fb53a0b09cf0af8424969b9e4"
INDEX_SHA = "e1da95da7bfcfdf86c5696be3ed6f7e2a6f029beb7f72da0bf260bcbbebb5992"
EXE_SHA = "fa9799fab0038078d956b339a003b61ec7e480b39422e6c47b758ca681ba1010"
TESTS = ["project02_uniform_fitting.tests.test_runner_store.NativeOnedir",
         "project02_uniform_fitting.tests.test_runner_store.NativeOnedirTampering"]


def tool():
    spec = importlib.util.spec_from_file_location(
        "p02_backup", ROOT / "project02_uniform_fitting/packaging/backup_artifact.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def supplemental():
    spec = importlib.util.spec_from_file_location("p02_supplemental", HERE / "preserve_supplemental.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(backup_root, label):
    backup_tool, extra = tool(), supplemental()
    out_csv = HERE / "backups" / f"restore_{label}.csv"
    out_log = HERE / "backups" / f"restore_{label}_tests.txt"
    restored = ROOT / "build" / f"restore-{label}"
    for path in (out_csv, out_log, restored):
        if path.exists():
            sys.exit(f"{path.name} exists; nothing is overwritten (choose a new label)")
    (HERE / "backups").mkdir(exist_ok=True)
    rows = []

    def step(name, ok, detail):
        rows.append([len(rows) + 1, name, "pass" if ok else "FAIL", detail])
        print(rows[-1], flush=True)
        return ok

    def verified(root, name):
        ok, report = backup_tool.verify(root, "1.0.0", MANIFEST_SHA, INDEX_SHA)
        return step(name, ok, f"{report['artifact_files']} artifact files, findings {report['findings']}")

    def investigation(root, name):
        report = extra.verify(root)
        return step(name, report["verified"],
                    f"{report['investigation_files']} investigation files, findings {report['findings']}")

    if not verified(backup_root, "permanent backup verified before the restore"):
        return 1
    if not investigation(backup_root, "supplemental investigation verified before the restore"):
        return 1
    shutil.copytree(pathlib.Path(backup_root) / "project02" / "v1.0.0", restored / "project02" / "v1.0.0")
    shutil.copytree(pathlib.Path(backup_root) / "project02" / extra.FOLDER, restored / "project02" / extra.FOLDER)
    if not verified(restored, "restored release verified"):
        return 1
    if not investigation(restored, "restored investigation verified"):
        return 1

    dist, hidden = ROOT / "dist", ROOT / f"dist.hidden-for-restore-{label}"
    os.rename(dist, hidden)
    try:
        step("dist/ renamed away during the tests", not dist.exists(), "the original executable is not reachable")
        env = dict(os.environ, P02_EXE_ARTIFACT=str(restored / "project02" / "v1.0.0"))
        env.pop("P01_EXE_ONEFILE", None)
        proc = subprocess.run([sys.executable, "-B", "-m", "unittest", "-v", *TESTS], cwd=ROOT, env=env,
                              capture_output=True, text=True, timeout=1200)
        text = proc.stdout + proc.stderr
        for path, tag in ((ROOT, "<repo>"), (pathlib.Path.home(), "<home>"), (pathlib.Path(backup_root), "<backup>")):
            text = text.replace(str(path), tag)
        out_log.write_text(text, encoding="utf-8", newline="\n")
        ran = next((line for line in text.splitlines() if line.startswith("Ran ")), "")
        ok_count = sum(1 for line in text.splitlines() if line.endswith("... ok"))
        step("13 native acceptance tests on the restored executable",
             proc.returncode == 0 and ok_count == 13 and "skipped" not in text,
             f"exit {proc.returncode}; {ran}; {ok_count} ok")
    finally:
        if hidden.exists() and not dist.exists():
            os.rename(hidden, dist)
    verified(restored, "restored release verified again after the tests")
    investigation(restored, "restored investigation verified again after the tests")
    from machine_runner import ApprovedArtifact, verify_artifact  # noqa: E402
    findings, _ = verify_artifact(
        ApprovedArtifact("P02", "1.0.0", "1.0.0", "project02/v1.0.0/manifest.json",
                         "project02/v1.0.0/project02_v1.0.0", MANIFEST_SHA), dist)
    exe = dist / "project02" / "v1.0.0" / "project02_v1.0.0" / "project02_v1.0.0.exe"
    step("dist/ put back and verified", not findings and hashlib_exe(exe) == EXE_SHA,
         f"findings {[f.kind for f in findings]}")
    verified(backup_root, "permanent backup verified again after the restore test")
    investigation(backup_root, "supplemental investigation verified again after the restore test")
    records_index = HERE / "records_index.json"
    step("original records index unchanged", hashlib_file(records_index) == INDEX_SHA, "trusted index bytes")

    with open(out_csv, "x", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["step", "check", "result", "detail"])
        writer.writerows(rows)
    return 0 if all(row[2] == "pass" for row in rows) else 1


def hashlib_file(path):
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hashlib_exe(path):
    return hashlib_file(path)


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    sys.exit(main(sys.argv[1], sys.argv[2]))
