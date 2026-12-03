"""Restore test of PROJECT-06 1.0.0 from a verified external backup.

    python project06_divisibility/evidence/v1.0.0/final/restore_test.py <backup root> <label>

Follows PROJECT-01's accepted restoration procedure. PROJECT-06 has no supplemental investigation.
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
MANIFEST_SHA = "06f105df19a8a221fad4aa10b5caea5bf3184827e8267ef1519b3eaec857c189"
INDEX_SHA = "c0ddfc37612f00fff4f8066ddf346dffee4ab6c09256a36fd07f932c03f1ef5a"
CANDIDATE_SHA = "dfa6392f3cd3a926ec3c35813cdcb8a661a7e2ab8cd00c2c778feb0364587b26"
EXE_SHA = "10f3725089b598fa23dd9d23d4ae750adc33684e8b797a1a4b9a5a7b2149cc87"
INDEX_PATH = HERE.parent / "proposed" / "records_index.json"
CANDIDATE_PATH = HERE.parent / "candidate" / "records_index.json"
TESTS = ["project06_divisibility.tests.test_executable.NativeOnedir",
         "project06_divisibility.tests.test_executable.NativeOnedirTampering"]
NATIVE_OK = 12


def tool():
    spec = importlib.util.spec_from_file_location(
        "p06_backup", ROOT / "project06_divisibility/packaging/backup_artifact.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def redact(text, backup_root):
    home = pathlib.Path.home()
    targets = [(str(ROOT), "<repo>"), (str(pathlib.Path(backup_root)), "<backup>")]
    for env in ("TEMP", "TMP"):
        value = os.environ.get(env)
        if value:
            targets.append((value, "<temp>"))
    targets.append((str(home), "<home>"))
    for raw, tag in targets:
        forms = []
        for item in {raw, raw.replace("/", "\\"), raw.replace("\\", "/")}:
            forms.append(item)
            forms.append(item.replace("\\", "\\\\"))
        seen = []
        for form in forms:
            if form and all(form.lower() != old.lower() for old in seen):
                seen.append(form)
        for form in sorted(seen, key=len, reverse=True):
            text = re.sub(re.escape(form), tag, text, flags=re.IGNORECASE)
    return re.sub(re.escape(home.name), "<user>", text, flags=re.IGNORECASE)


def personal_hits(data):
    low = data.lower()
    home = pathlib.Path.home()
    found = []
    for form in (str(home), str(home).replace("\\", "/")):
        if form.lower().encode("utf-8") in low:
            found.append("home-path")
            break
    if home.name.lower().encode("utf-8") in low:
        found.append("account-name")
    return found


def main(backup_root, label):
    backup_tool = tool()
    out_csv = HERE / "backups" / f"restore_{label}.csv"
    out_log = HERE / "backups" / f"restore_{label}_tests.txt"
    restored = ROOT / "build" / f"restore-{label}"
    for path in (out_csv, out_log, restored):
        if path.exists():
            sys.exit(f"{path.name} exists; nothing is overwritten (choose a new label)")
    rows = []

    def step(name, ok, detail):
        rows.append([len(rows) + 1, name, "pass" if ok else "FAIL", detail])
        print(rows[-1], flush=True)
        return ok

    def verified(root, name):
        ok, report = backup_tool.verify(root, "1.0.0", MANIFEST_SHA, INDEX_SHA)
        return step(name, ok, f"{report['artifact_files']} artifact files, findings {len(report['findings'])}")

    if not verified(backup_root, "permanent backup verified before the restore"):
        return 1
    (restored / "project06").mkdir(parents=True)
    shutil.copytree(pathlib.Path(backup_root) / "project06" / "v1.0.0", restored / "project06" / "v1.0.0")
    if not verified(restored, "restored copy verified"):
        return 1

    dist, hidden = ROOT / "dist", ROOT / f"dist.hidden-for-restore-{label}"
    if hidden.exists():
        sys.exit("the temporary dist name already exists; nothing is renamed")
    os.rename(dist, hidden)
    try:
        step("dist/ renamed away during the tests", not dist.exists(), "the original executable is not reachable")
        env = dict(os.environ, P06_EXE_ARTIFACT=str(restored / "project06" / "v1.0.0"))
        env.pop("P01_EXE_ONEFILE", None)
        proc = subprocess.run([sys.executable, "-B", "-m", "unittest", "-v", *TESTS], cwd=ROOT, env=env,
                              capture_output=True, text=True, timeout=1200)
        text = redact(proc.stdout + proc.stderr, backup_root)
        if personal_hits(text.encode("utf-8")):
            sys.exit("the native log still contains personal information; it was not written")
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
        ApprovedArtifact("P06", "0.2.0", "1.0.0", "project06/v1.0.0/manifest.json",
                         "project06/v1.0.0/project06_v1.0.0", MANIFEST_SHA), dist)
    exe = dist / "project06" / "v1.0.0" / "project06_v1.0.0" / "project06_v1.0.0.exe"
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
    body = out_csv.read_bytes() + out_log.read_bytes()
    if personal_hits(body):
        sys.exit("a restore report contains personal information")
    return 0 if all(row[2] == "pass" for row in rows) else 1


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    sys.exit(main(sys.argv[1], sys.argv[2]))
