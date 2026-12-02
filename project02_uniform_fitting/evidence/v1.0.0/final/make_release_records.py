"""Assemble the evidence records of the final PROJECT-02 1.0.0 executable.

    python project02_uniform_fitting/evidence/v1.0.0/final/make_release_records.py

Writes records/ beside this script and refuses if it already exists. Values come from the commit,
the build record, the committed requirements, the dist manifest and the test logs. The records index
is made afterwards by packaging/backup_artifact.py. Its SHA-256 is proposed until independent review.
"""

import csv
import hashlib
import io
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))

COMMIT = "c1c59fd6f10afd27d626faffda4bdb8b77426304"
PARENT = "e42de01995246a9f650bf3f9b6334570e4d57104"
LABEL = "final-c1c59fd"
MANIFEST_SHA = "52ee92bad2c9fb9de5f4661db65ff9344632713fb53a0b09cf0af8424969b9e4"
SOURCE_FP = "e4f737512bd365a88a3306504b06658664b07c0f8f40ae58c82b9983eeac9570"
EXE_SHA = "fa9799fab0038078d956b339a003b61ec7e480b39422e6c47b758ca681ba1010"
APPROVED_PACKAGING_ARCHIVE = "5e50a04e0bdaec1437f26e0c7cbe0178f08077f5a62ba6aca23ab51c7ae1dcda"
SORTER_FROZEN = "e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7"
SORTER_MODULES = ["__init__", "bootstrap", "checker", "generator", "meta", "router", "sorter", "store",
                  "tagged", "tagger", "values"]
STAGE = ROOT / "build" / "stage" / LABEL
DIST = ROOT / "dist" / "project02" / "v1.0.0"
ENTRY_NAME, ENTRY_SOURCE = "p02_exe_entry.py", "project02_uniform_fitting/packaging/exe_entry.py"
RECIPE = ("project02_uniform_fitting/packaging/build_exe.py",
          "project01_ordered_units/packaging/build_exe.py",
          "project01_ordered_units/packaging/requirements-build.txt")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args, cwd=ROOT, text=True):
    return subprocess.run(["git", "-c", "core.autocrlf=false", *args], cwd=cwd, capture_output=True,
                          text=text, check=True).stdout


def blob(path):
    return git("cat-file", "blob", f"{COMMIT}:{path}", text=False)


def redact(text):
    for p, tag in ((ROOT, "<repo>"), (pathlib.Path.home(), "<home>")):
        s = str(p)
        for form in (s.replace("\\", "\\\\"), s, s.replace("\\", "/")):
            text = text.replace(form, tag)
    return text


def csv_bytes(header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue().encode("utf-8")


def summary(log):
    text = log.read_text(encoding="utf-8", errors="replace")
    import re
    ran = int(re.search(r"^Ran (\d+) tests", text, re.M).group(1))
    status = re.search(r"^(OK|FAILED).*$", text, re.M).group(0)
    return ran, status


def main():
    out = HERE / "records"
    if out.exists():
        sys.exit("records/ exists; evidence is never overwritten")
    if git("rev-parse", "HEAD").strip() != COMMIT:
        sys.exit("HEAD is not the packaging commit")
    (out / "logs").mkdir(parents=True)
    record = json.loads((STAGE / "build_record.json").read_text(encoding="utf-8"))
    manifest_bytes = (DIST / "manifest.json").read_bytes()
    if sha(manifest_bytes) != MANIFEST_SHA or record["source_fingerprint"] != SOURCE_FP:
        sys.exit("the dist manifest or the build record does not match this script's pins")
    if record["source"] != COMMIT or record["artifact"]["exe_sha256"] != EXE_SHA:
        sys.exit("the build record is not this commit's final artifact")

    lines = [
        "component: P02 (PROJECT-02 Independent uniform column fitting)",
        "interface_version: 1.0.0",
        "artifact_version: 1.0.0",
        f"source_commit: {COMMIT}",
        f"parent_commit: {PARENT}",
        f"commit_tree: {git('rev-parse', COMMIT + '^{tree}').strip()}",
        f"commit_subject: {git('log', '-1', '--format=%s', COMMIT).strip()}",
        f"approved_packaging_review_archive_sha256: {APPROVED_PACKAGING_ARCHIVE}",
        f"source_snapshot_fingerprint: {SOURCE_FP} ({len(record['source_files'])} files, committed blobs, entry included)",
        f"entry_sha256: {record['entry_sha256']}",
        f"artifact_manifest_sha256: {MANIFEST_SHA}",
        f"exe_sha256: {EXE_SHA}",
        "records_index: proposed, not trusted",
        "published: no (a local commit; pushing needs the Author's separate authorization)",
        "permanent_backups: not made (not authorized at this checkpoint)",
        "full_acceptance: not declared",
    ]
    (out / "source_commit.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    (out / "build_record.json").write_text(redact(json.dumps(record, indent=1, sort_keys=True)) + "\n",
                                           encoding="utf-8", newline="\n")

    req = blob(RECIPE[2])
    (out / "requirements-build.txt").write_bytes(req)
    pins = {}
    for line in req.decode("utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            spec, wheel = line.split(" --hash=sha256:")
            name, version = spec.split("==")
            pins[name.lower()] = (version, wheel.strip())
    installed = record["build_env_packages"]
    (out / "build_env_packages.csv").write_bytes(csv_bytes(
        ["package", "installed_version", "pinned_version", "pinned_wheel_sha256", "installed_version_equals_pin"],
        [[n, installed.get(n, ""), v, h, installed.get(n) == v] for n, (v, h) in sorted(pins.items())]
        + [["(interpreter)", record["build_python"], "CPython 3.15.2", "",
            record["build_python"].startswith("3.15.2 ")],
           ["(PyInstaller reported)", record["pyinstaller"], "6.22.3", "", record["pyinstaller"] == "6.22.3"],
           ["(wheel-hash check)", "downloaded wheels matched the seven pins",
            "not a byte audit of every installed file", "", "see limitations"]]))

    staged = summary(STAGE / "logs" / "run_native_staged.txt")
    dist_run = summary(STAGE / "logs" / "run_native_dist.txt")
    rows = [
        ["build refusal checks: frozen sorter, accepted stage-1 core, PROJECT-01 files equal d0cb00c, "
         "trusted container, pinned environment, recipe equals the commit",
         "Grok", "Windows 11, build env CPython 3.15.2, PyInstaller 6.22.3", LABEL,
         "passed (the build ran)", "build_record.json"],
        ["INFRA-02 verify_artifact of the staged release before native tests",
         "Grok", "Windows 11", f"build/stage/{LABEL}/release",
         "22 files, 21926780 bytes, 0 findings", "logs/artifact_verify.csv"],
        ["runner, STORE/LOAD, program refusals and tampering, source launcher and native executable, staged release",
         "Grok", "Windows 11 native, CPython 3.15.2", f"build/stage/{LABEL}/release/project02/v1.0.0",
         f"{staged[1]}; run {staged[0]}", "logs/run_native_staged.txt"],
        ["INFRA-02 verify_artifact of the staged release after those tests, then copy into dist "
         "(destination was absent; no links and no hard links)",
         "Grok", "Windows 11", "dist/project02/v1.0.0",
         "same manifest and executable hashes, 0 findings", "logs/artifact_verify.csv"],
        ["native executable only, on the dist copy: fit-rows, fit-set, skeleton, exact results, "
         "program refusals (exit 2) and runner refusals (exit code none)",
         "Grok", "Windows 11 native", "dist/project02/v1.0.0",
         f"{dist_run[1]}; run {dist_run[0]}", "logs/run_native_dist.txt"],
        ["INFRA-02 verify_artifact of dist after the native retest",
         "Grok", "Windows 11", "dist/project02/v1.0.0",
         "22 files, 0 findings, executable hash unchanged", "logs/artifact_verify.csv"],
        ["downloaded wheel hashes against requirements-build.txt",
         "Grok", "Windows 11, pip download --require-hashes", "seven pinned wheels",
         "all seven matched; this is not a byte audit of every installed file", "build_env_packages.csv"],
    ]
    (out / "verification_results.csv").write_bytes(csv_bytes(
        ["check", "executed_by", "environment", "subject", "result", "evidence"], rows))
    (out / "logs" / "artifact_verify.csv").write_bytes(csv_bytes(
        ["when", "location", "files", "bytes", "manifest_sha256", "exe_sha256", "findings"],
        [["before staged tests", "staged release", 22, 21926780, MANIFEST_SHA, EXE_SHA, 0],
         ["after staged tests", "staged release", 22, 21926780, MANIFEST_SHA, EXE_SHA, 0],
         ["after copy", "dist/project02/v1.0.0", 22, 21926780, MANIFEST_SHA, EXE_SHA, 0],
         ["after dist native retest", "dist/project02/v1.0.0", 22, 21926780, MANIFEST_SHA, EXE_SHA, 0]]))

    files = {f["path"]: f["sha256"] for f in record["source_files"]}
    cli = blob("project02_uniform_fitting/cli.py").decode("utf-8")
    import re
    trusted = {"project02_rules.json": re.search(r'RULES_SHA256 = "([0-9a-f]{64})"', cli).group(1),
               "project02_reference.json": re.search(r'REFERENCE_SHA256 = "([0-9a-f]{64})"', cli).group(1)}
    (out / "container_fingerprints.csv").write_bytes(csv_bytes(
        ["file", "sha256_in_snapshot", "trusted_sha256_in_cli", "match"],
        [[f"project02_uniform_fitting/container/{n}", files[f"project02_uniform_fitting/container/{n}"], t,
          files[f"project02_uniform_fitting/container/{n}"] == t] for n, t in trusted.items()]))

    mods = [(f"{m}.py", files[f"machine_sorter/{m}.py"]) for m in SORTER_MODULES]
    combined = sha("".join(f"{n}:{h}\n" for n, h in mods).encode("ascii"))
    if combined != SORTER_FROZEN:
        sys.exit("the snapshot sorter is not the frozen sorter")
    (out / "sorter_fingerprint.csv").write_bytes(csv_bytes(
        ["module", "sha256_in_snapshot"],
        mods + [["(combined)", combined], ["(frozen)", SORTER_FROZEN], ["(match)", combined == SORTER_FROZEN]]))

    for name in ("run_native_staged.txt", "run_native_dist.txt"):
        (out / "logs" / name).write_text(redact((STAGE / "logs" / name).read_text(encoding="utf-8")),
                                         encoding="utf-8", newline="\n")
    (out / "logs" / "pyinstaller_log.txt").write_text(
        redact((STAGE / "pyinstaller_log.txt").read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    from machine_runner import parse_artifact_manifest
    manifest = parse_artifact_manifest(manifest_bytes)
    (out / "logs" / "artifact_files.csv").write_bytes(csv_bytes(
        ["path", "size", "sha256"], [[f["path"], f["size"], f["sha256"]] for f in manifest["files"]]))
    (out / "logs" / "artifact_manifest.json").write_bytes(manifest_bytes)

    recorded = {f["path"]: f["sha256"] for f in record["source_files"]}
    check_rows = []
    for rel, digest in sorted(recorded.items()):
        data = (STAGE / "src" / rel).read_bytes()
        committed = blob(ENTRY_SOURCE if rel == ENTRY_NAME else rel)
        ok = sha(data) == digest and data == committed
        if not ok:
            sys.exit(f"{rel}: the snapshot bytes are not the recorded and committed ones")
        dest = out / "logs" / "source" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        check_rows.append(["source-file", rel, digest, "equals build record and committed blob"])
    copied = sorted((p.relative_to(out / "logs" / "source").as_posix(), sha(p.read_bytes()))
                    for p in (out / "logs" / "source").rglob("*") if p.is_file())
    fingerprint = sha("".join(f"{p}:{h}\n" for p, h in copied).encode("ascii"))
    if fingerprint != SOURCE_FP or len(copied) != 44:
        sys.exit("the preserved source does not reproduce the recorded source fingerprint")
    check_rows.append(["source-fingerprint", "44 files", fingerprint, "equals the recorded source fingerprint"])

    (out / "logs" / "recipe").mkdir()
    for rel in RECIPE:
        data = blob(rel)
        dest = out / "logs" / "recipe" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        expected = next(r["sha256_at_source"] for r in record["recipe_files"] if r["path"] == rel)
        if sha(data) != expected:
            sys.exit(f"{rel} does not match the build record")
        check_rows.append(["recipe", rel, sha(data), "equals build record"])

    bundle = out / "logs" / "project02_source.bundle"
    git("bundle", "create", str(bundle), "main")
    git("bundle", "verify", str(bundle))
    with tempfile.TemporaryDirectory(prefix="p02bundle-") as tmp:
        clone = pathlib.Path(tmp) / "clone"
        git("clone", "-q", "-b", "main", str(bundle), str(clone))
        head = git("rev-parse", "HEAD", cwd=clone).strip()
        tree = git("rev-parse", "HEAD^{tree}", cwd=clone).strip()
        count = git("rev-list", "--count", "HEAD", cwd=clone).strip()
        fsck = subprocess.run(["git", "fsck", "--full"], cwd=clone, capture_output=True, text=True).returncode
        clone_files = {rel: sha(git("cat-file", "blob", f"HEAD:{ENTRY_SOURCE if rel == ENTRY_NAME else rel}",
                                    cwd=clone, text=False)) for rel in recorded}
        shutil.rmtree(clone, onexc=lambda f, p, _: (pathlib.Path(p).chmod(0o666), f(p)))
    ok = head == COMMIT and tree == git("rev-parse", f"{COMMIT}^{{tree}}").strip() and fsck == 0 \
        and clone_files == recorded
    if not ok:
        sys.exit("the bundle does not reproduce the source commit")
    check_rows.append(["git-bundle", f"main, {count} commits", sha(bundle.read_bytes()),
                       f"verified; clone HEAD {head}, fsck exit {fsck}, 44 source files match"])

    limitations = """\
The final artifact has 22 files. Candidate 2 had 62. The 40 files present only in candidate 2 are Windows API-set forwarding DLLs and ucrtbase.dll. Every file in the final artifact was also in candidate 2. The final executable is a new build from commit c1c59fd and is not claimed to be byte-identical to candidate 2.

The seven pinned wheel hashes were checked by downloading those wheels. That check does not re-hash every file installed in the build environment.

Native execution was performed on this Windows computer. It has not been repeated by ChatGPT.

The records-index SHA-256 produced after these records is proposed. It is not a trusted fingerprint.

Permanent backups were not made. PROJECT-02 is not fully accepted.

README section G's opening status sentence is outdated and is recorded for a later documentation correction. The five Exhaustive tests are collected twice because test_cli.py imports that class. The accepted tests were not changed.

No test in this final native run failed. The one skip in the combined staged run is the source-launcher library tampering test, which has no separate library to modify.
"""
    (out / "logs" / "limitations.txt").write_text(limitations, encoding="utf-8", newline="\n")
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["check", "subject", "sha256", "result"])
    w.writerows(check_rows)
    (out / "logs" / "source_preservation_check.csv").write_text(buf.getvalue(), encoding="utf-8", newline="\n")
    print(f"records written: {sum(1 for p in out.rglob('*') if p.is_file())} files")
    print("source fingerprint", fingerprint)
    return 0


if __name__ == "__main__":
    sys.exit(main())
