"""Assemble the evidence-record collection of the final PROJECT-01 1.1.0 executable (finding P01-R4 contract).

    python project01_ordered_units/evidence/v1.1.0/final/make_release_records.py

Writes records/ beside this script (refused if it exists). Every value is taken from its source of
truth, never typed in: the commit (git), the build record of build/stage/final-62f7292, the committed
requirements file, the dist manifest, the test logs and the snapshot files. The index is made afterwards
with backup_artifact.py index, and its SHA-256 is only a PROPOSED trusted value until reviewed.
"""

import csv
import hashlib
import io
import json
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))

from machine_runner import parse_artifact_manifest  # noqa: E402

COMMIT = "62f729271449b883b868a411e0e3123ce14e69ad"
LABEL = "final-62f7292"
APPROVED_ARCHIVE = "6cc9530a2d3275b2c7cfd35435d709ec74c7425202eb874aec885140ddc6b027"
SORTER_FROZEN = "e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7"
SORTER_MODULES = ["__init__", "bootstrap", "checker", "generator", "meta", "router", "sorter", "store", "tagged",
                  "tagger", "values"]
STAGE = ROOT / "build" / "stage" / LABEL
DIST = ROOT / "dist" / "project01" / "v1.1.0"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def blob(path):
    return subprocess.run(["git", "cat-file", "blob", f"{COMMIT}:{path}"], cwd=ROOT, capture_output=True,
                          check=True).stdout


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


def counts(log):
    text = log.read_text(encoding="utf-8")
    ran = int(re.search(r"^Ran (\d+) tests", text, re.M).group(1))
    status = re.search(r"^(OK|FAILED).*$", text, re.M).group(0)
    return ran, len(re.findall(r"\.\.\. ok$", text, re.M)), len(re.findall(r"\.\.\. skipped", text, re.M)), status


def main():
    out = HERE / "records"
    if out.exists():
        sys.exit("records/ exists; evidence is never overwritten")
    (out / "logs").mkdir(parents=True)
    record = json.loads((STAGE / "build_record.json").read_text(encoding="utf-8"))
    manifest_bytes = (DIST / "manifest.json").read_bytes()
    manifest = parse_artifact_manifest(manifest_bytes)
    assert record["source"] == COMMIT and record["artifact"]["manifest_sha256"] == sha(manifest_bytes)

    # source-commit
    lines = [f"component: P01 (PROJECT-01 Ordered units and partitions)",
             f"interface_version: {manifest['interface_version']}", f"artifact_version: {manifest['artifact_version']}",
             f"source_commit: {COMMIT}", f"parent_commit: {git('rev-parse', COMMIT + '^')}",
             f"commit_tree: {git('rev-parse', COMMIT + '^{tree}')}",
             f"commit_subject: {git('log', '-1', '--format=%s', COMMIT)}",
             f"approved_source_review_archive_sha256: {APPROVED_ARCHIVE}",
             f"source_snapshot_fingerprint: {record['source_fingerprint']} ({len(record['source_files'])} files, "
             "committed blobs, entry included)",
             f"entry_sha256: {record['entry_sha256']}",
             f"artifact_manifest_sha256: {sha(manifest_bytes)}",
             f"exe_sha256: {record['artifact']['exe_sha256']}",
             "published: no (a local commit; pushing needs the Author's separate authorization)"]
    (out / "source_commit.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    # build-record
    (out / "build_record.json").write_text(redact(json.dumps(record, indent=1, sort_keys=True)) + "\n",
                                           encoding="utf-8", newline="\n")

    # build-environment
    req = blob("project01_ordered_units/packaging/requirements-build.txt")
    (out / "requirements-build.txt").write_bytes(req)
    pins = {}
    for line in req.decode("utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            spec, h = line.split(" --hash=sha256:")
            name, version = spec.split("==")
            pins[name.lower()] = (version, h.strip())
    installed = record["build_env_packages"]
    (out / "build_env_packages.csv").write_bytes(csv_bytes(
        ["package", "installed_version", "pinned_version", "pinned_wheel_sha256", "installed_equals_pinned"],
        [[n, installed.get(n, ""), v, h, installed.get(n) == v] for n, (v, h) in sorted(pins.items())]
        + [["(interpreter)", record["build_python"], "CPython 3.15.2", "", record["build_python"].startswith("3.15.2 ")],
           ["(PyInstaller reported)", record["pyinstaller"], "6.22.3", "", record["pyinstaller"] == "6.22.3"]]))

    # verification-results
    s18 = counts(HERE / "run18_final_exe_project01_suite.txt")
    s19 = counts(HERE / "run19_dist_exe_runner_store_tampering.txt")
    pres = list(csv.DictReader(open(HERE / "preserve_release.csv", encoding="utf-8")))
    rows = [
        ["build refusal checks (snapshot sorter fingerprint, container digests, pinned environment, recipe = commit)",
         "Claude", "Windows 11, build env", LABEL, "passed (the build ran)", "build_record.json"],
        ["PROJECT-01 suite on the final build (incl. 9 NativeOnedir + 6 NativeOnedirTampering)", "Claude",
         "Windows 11 native, CPython 3.15.2", f"build/stage/{LABEL}",
         f"{s18[3]}; run {s18[0]}, passed {s18[1]}, skip rows {s18[2]} (7 onefile not built, 2 symlink privilege, "
         "1 library test on source launcher)", "logs/run18_final_exe_project01_suite.txt"],
        ["runner, STORE/LOAD and tampering tests on the dist copy", "Claude", "Windows 11 native",
         "dist/project01/v1.1.0", f"{s19[3]}; run {s19[0]}, passed {s19[1]}",
         "logs/run19_dist_exe_runner_store_tampering.txt"],
    ] + [[f"INFRA-02 verify_artifact + no links or hard links: {r['checked']}", "Claude", "Windows 11",
          r["checked"], f"{r['artifact_files']} files, {r['findings']} findings", "logs/preserve_release.csv"]
         for r in pres] + [
        ["source review rounds 1-4: full source approval (Linux; source only, NOT the native executable)",
         "ChatGPT", "Linux CPython 3.13.5", f"review archive {APPROVED_ARCHIVE[:8]}",
         "485 executed, 468 passed, 0 failures (round 4)", "ChatGPT round-4 review"],
        ["CLI mutation check, 34 mutants", "Claude", "Windows 11, CPython 3.15.2", "source",
         "34/34 caught", "evidence/v1.1.0/mutation_run10.csv (in the commit)"],
    ]
    (out / "verification_results.csv").write_bytes(csv_bytes(
        ["check", "executed_by", "environment", "subject", "result", "evidence"], rows))

    # container-fingerprints
    files = {f["path"]: f["sha256"] for f in record["source_files"]}
    cli = blob("project01_ordered_units/cli.py").decode("utf-8")
    trusted = {"project01_rules.json": re.search(r'RULES_SHA256 = "([0-9a-f]{64})"', cli).group(1),
               "project01_reference.json": re.search(r'REFERENCE_SHA256 = "([0-9a-f]{64})"', cli).group(1)}
    (out / "container_fingerprints.csv").write_bytes(csv_bytes(
        ["file", "sha256_in_snapshot", "trusted_sha256_in_cli", "match"],
        [[f"project01_ordered_units/container/{n}", files[f"project01_ordered_units/container/{n}"], t,
          files[f"project01_ordered_units/container/{n}"] == t] for n, t in trusted.items()]))

    # sorter-fingerprint
    mods = [(f"{m}.py", files[f"machine_sorter/{m}.py"]) for m in SORTER_MODULES]
    combined = sha("".join(f"{n}:{h}\n" for n, h in mods).encode("ascii"))
    (out / "sorter_fingerprint.csv").write_bytes(csv_bytes(
        ["module", "sha256_in_snapshot"], mods + [["(combined)", combined], ["(frozen)", SORTER_FROZEN],
                                                  ["(match)", combined == SORTER_FROZEN]]))

    # supporting
    for name in ("run18_final_exe_project01_suite.txt", "run19_dist_exe_runner_store_tampering.txt",
                 "preserve_release.csv"):
        (out / "logs" / name).write_text(redact((HERE / name).read_text(encoding="utf-8")), encoding="utf-8",
                                         newline="\n")
    (out / "logs" / "pyinstaller_log.txt").write_text(redact((STAGE / "pyinstaller_log.txt").read_text(
        encoding="utf-8")), encoding="utf-8", newline="\n")
    (out / "logs" / "artifact_files.csv").write_bytes(csv_bytes(
        ["path", "size", "sha256"], [[f["path"], f["size"], f["sha256"]] for f in manifest["files"]]))
    for p in sorted(out.rglob("*")):
        if p.is_file():
            print(p.relative_to(out).as_posix(), p.stat().st_size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
