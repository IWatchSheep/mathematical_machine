"""Restore test of PROJECT-09 1.0.0 from a verified external backup.

    python project09_common_representations/evidence/v1.0.0/final/restore_test.py <backup root> <label>

Follows PROJECT-01's accepted restoration procedure. PROJECT-09 has no supplemental investigation.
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
MANIFEST_SHA = "17d9536435cf36f96b59a2874bfeb0831ccdb48ac5bb1de78e908966565dfbee"
INDEX_SHA = "d87f2836d4a988bdb26a452a99d57aff60476b03120969e4e52eb5223242e503"
CANDIDATE_SHA = "1e3f8c9f412e214a5a0a45cdb4296a928c6f823a795c373ab2c5336d124e293b"
EXE_SHA = "b7af03c5686062a3bdc3529118305790175316fd67fce9366a624132d6fed731"
INDEX_PATH = HERE.parent / "proposed" / "records_index.json"
CANDIDATE_PATH = HERE.parent / "candidate" / "records_index.json"
TESTS = ["project09_common_representations.tests.test_executable.NativeOnedir",
         "project09_common_representations.tests.test_executable.NativeOnedirTampering"]
NATIVE_OK = 10
IDENTITY = ("test_an_unrelated_journey_is_refused",
            "test_a_different_lattice_key_is_refused",
            "test_a_different_lattice_document_is_refused",
            "test_the_witness_carries_both_skeleton_chains")


def tool():
    spec = importlib.util.spec_from_file_location(
        "p09_backup", ROOT / "project09_common_representations/packaging/backup_artifact.py")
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
    (restored / "project09").mkdir(parents=True)
    shutil.copytree(pathlib.Path(backup_root) / "project09" / "v1.0.0", restored / "project09" / "v1.0.0")
    if not verified(restored, "restored copy verified"):
        return 1

    dist, hidden = ROOT / "dist", ROOT / f"dist.hidden-for-restore-{label}"
    if hidden.exists():
        sys.exit("the temporary dist name already exists; nothing is renamed")
    os.rename(dist, hidden)
    try:
        step("dist/ renamed away during the tests", not dist.exists(), "the original executable is not reachable")
        env = dict(os.environ, P09_EXE_ARTIFACT=str(restored / "project09" / "v1.0.0"))
        env.pop("P01_EXE_ONEFILE", None)
        proc = subprocess.run([sys.executable, "-B", "-m", "unittest", "-v", *TESTS], cwd=ROOT, env=env,
                              capture_output=True, text=True, timeout=1200)
        text = redact(proc.stdout + proc.stderr, backup_root)
        if personal_hits(text.encode("utf-8")):
            sys.exit("the native log still contains personal information; it was not written")
        out_log.write_text(text, encoding="utf-8", newline="\n")
        ran = next((line for line in text.splitlines() if line.startswith("Ran ")), "")
        ok_count = sum(1 for line in text.splitlines() if line.endswith("... ok"))
        identity = all(any(name in line and "NativeOnedir." in line and line.endswith("... ok")
                           for line in text.splitlines()) for name in IDENTITY)
        step(f"{NATIVE_OK} native acceptance tests on the restored executable",
             proc.returncode == 0 and ok_count == NATIVE_OK and "skipped" not in text and identity,
             f"exit {proc.returncode}; {ran}; {ok_count} ok; four identity cases {identity}")
    finally:
        if hidden.exists() and not dist.exists():
            os.rename(hidden, dist)
    verified(restored, "restored copy verified again after the tests")
    from machine_runner import ApprovedArtifact, verify_artifact  # noqa: E402
    findings, _ = verify_artifact(
        ApprovedArtifact("P09", "0.2.0", "1.0.0", "project09/v1.0.0/manifest.json",
                         "project09/v1.0.0/project09_v1.0.0", MANIFEST_SHA), dist)
    exe = dist / "project09" / "v1.0.0" / "project09_v1.0.0" / "project09_v1.0.0.exe"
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
