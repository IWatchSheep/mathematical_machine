"""Restore test of PROJECT-03 1.0.0 from a verified external backup.

    python project03_subdivisions_cycles/evidence/v1.0.0/final/restore_test.py <backup root> <label>

Follows PROJECT-01's accepted restoration procedure. PROJECT-03 has no supplemental investigation.
The frozen backup tool is not modified. The backup root is given on the command line and is never
recorded. Reports are written beside this script, outside the trusted records index.
"""

import csv
import hashlib
import importlib.util
import os
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
MANIFEST_SHA = "12eaf1e40232ede3fde049d21cb0274d72a0c847526501666c455a9908cba370"
INDEX_SHA = "97f8f76dea7926e5ae3630fab2e65e78b4da31499a8652c16173c20110c2f8ff"
CANDIDATE_SHA = "90a5eaee7d0ca1f40351498fa0b001251e4dd71807a036f173e196162bdd9a8a"
EXE_SHA = "797c57d10a5a3321912615a4e3dd4d20d903aaf4c26942a80f769a749ee3ce9c"
INDEX_PATH = HERE.parent / "proposed" / "records_index.json"
CANDIDATE_PATH = HERE.parent / "candidate" / "records_index.json"
TESTS = ["project03_subdivisions_cycles.tests.test_executable.NativeOnedir",
         "project03_subdivisions_cycles.tests.test_executable.NativeOnedirTampering"]
NATIVE_OK = 8


def tool():
    spec = importlib.util.spec_from_file_location(
        "p03_backup", ROOT / "project03_subdivisions_cycles/packaging/backup_artifact.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def redact(text, backup_root):
    for path, tag in ((ROOT, "<repo>"), (pathlib.Path.home(), "<home>"), (pathlib.Path(backup_root), "<backup>")):
        forms = {str(path), str(path).replace("\\", "/"), str(path).replace("\\", "\\\\")}
        for form in forms:
            text = re.sub(re.escape(form), tag, text, flags=re.IGNORECASE)
    return text


def main(backup_root, label):
    backup_tool = tool()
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

    if not verified(backup_root, "permanent backup verified before the restore"):
        return 1
    shutil.copytree(pathlib.Path(backup_root) / "project03" / "v1.0.0", restored / "project03" / "v1.0.0")
    if not verified(restored, "restored copy verified"):
        return 1

    dist, hidden = ROOT / "dist", ROOT / f"dist.hidden-for-restore-{label}"
    os.rename(dist, hidden)
    try:
        step("dist/ renamed away during the tests", not dist.exists(), "the original executable is not reachable")
        env = dict(os.environ, P03_EXE_ARTIFACT=str(restored / "project03" / "v1.0.0"))
        env.pop("P01_EXE_ONEFILE", None)
        proc = subprocess.run([sys.executable, "-B", "-m", "unittest", "-v", *TESTS], cwd=ROOT, env=env,
                              capture_output=True, text=True, timeout=1200)
        text = redact(proc.stdout + proc.stderr, backup_root)
        out_log.write_text(text, encoding="utf-8", newline="\n")
        ran = next((line for line in text.splitlines() if line.startswith("Ran ")), "")
        ok_count = sum(1 for line in text.splitlines() if line.endswith("... ok"))
        step(f"{NATIVE_OK} native acceptance tests on the restored executable",
             proc.returncode == 0 and ok_count == NATIVE_OK and "skipped" not in text,
             f"exit {proc.returncode}; {ran}; {ok_count} ok")
    finally:
        if hidden.exists() and not dist.exists():
            os.rename(hidden, dist)
    verified(restored, "restored copy verified again after the tests")
    from machine_runner import ApprovedArtifact, verify_artifact  # noqa: E402
    findings, _ = verify_artifact(
        ApprovedArtifact("P03", "0.2.0", "1.0.0", "project03/v1.0.0/manifest.json",
                         "project03/v1.0.0/project03_v1.0.0", MANIFEST_SHA), dist)
    exe = dist / "project03" / "v1.0.0" / "project03_v1.0.0" / "project03_v1.0.0.exe"
    step("dist/ put back and verified", not findings and digest(exe) == EXE_SHA,
         f"findings {[f.kind for f in findings]}")
    verified(backup_root, "permanent backup verified again after the restore test")
    step("original trusted records index unchanged", digest(INDEX_PATH) == INDEX_SHA, "trusted index bytes")
    step("original candidate records index unchanged", digest(CANDIDATE_PATH) == CANDIDATE_SHA,
         "seven-record candidate index bytes")

    with open(out_csv, "x", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["step", "check", "result", "detail"])
        writer.writerows(rows)
    return 0 if all(row[2] == "pass" for row in rows) else 1


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    sys.exit(main(sys.argv[1], sys.argv[2]))
