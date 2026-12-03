"""Assemble the proposed evidence records of the PROJECT-03 1.0.0 candidate executable.

    python project03_subdivisions_cycles/evidence/v1.0.0/proposed/make_release_records.py

This follows project02_uniform_fitting/evidence/v1.0.0/final/make_release_records.py.
It writes records/ beside this script and refuses if that folder already exists.
The executable is not rebuilt. The staged release is not copied to dist/.
The seven-record candidate index under evidence/v1.0.0/candidate/ is not modified.
The records index written here is proposed until independent review. It is not trusted.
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
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))

COMMIT = "fb3c0f5f7390c0636bb38df12268c6ec831336e0"
PARENT = "17d4418d0f5fd9f94fb847b4003fa72e4425d102"
LABEL = "p03-rev-fb3c0f5"
MANIFEST_SHA = "12eaf1e40232ede3fde049d21cb0274d72a0c847526501666c455a9908cba370"
SOURCE_FP = "cffc4d8190983a67b15d2f383a24bd4a9d568269dedad5c8e74b58293002d4c2"
EXE_SHA = "797c57d10a5a3321912615a4e3dd4d20d903aaf4c26942a80f769a749ee3ce9c"
APPROVED_PACKAGING_ARCHIVE = "2fe83415dd55d9bff9ed7e97dcc53d2ceb826bdca05a523c8eedd1d9a2f108d1"
CANDIDATE_INDEX = "90a5eaee7d0ca1f40351498fa0b001251e4dd71807a036f173e196162bdd9a8a"
SORTER_FROZEN = "e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7"
SORTER_MODULES = ["__init__", "bootstrap", "checker", "generator", "meta", "router", "sorter", "store",
                  "tagged", "tagger", "values"]
STAGE = ROOT / "build" / "stage" / LABEL
RELEASE = STAGE / "release" / "project03" / "v1.0.0"
ENTRY_NAME, ENTRY_SOURCE = "p03_exe_entry.py", "project03_subdivisions_cycles/packaging/exe_entry.py"
RECIPE = ("project03_subdivisions_cycles/packaging/build_exe.py",
          "project02_uniform_fitting/packaging/build_exe.py",
          "project01_ordered_units/packaging/build_exe.py",
          "project01_ordered_units/packaging/requirements-build.txt")
SOURCE_COUNT = 55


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
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return buf.getvalue().encode("utf-8")


def summary(log):
    text = log.read_text(encoding="utf-8", errors="replace")
    ran = int(re.search(r"^Ran (\d+) tests", text, re.M).group(1))
    status = re.search(r"^(OK|FAILED).*$", text, re.M).group(0)
    return ran, status


def wheel_check(req_text, pins):
    """Download the seven pinned wheels and compare their bytes with the pins. Nothing is installed."""
    with tempfile.TemporaryDirectory(prefix="p03wheels-") as tmp:
        proc = subprocess.run(
            [str(ROOT / "build" / "env-pyinstaller" / "Scripts" / "python.exe"), "-m", "pip", "download",
             "--require-hashes", "--only-binary=:all:", "--disable-pip-version-check",
             "-r", str(ROOT / RECIPE[-1]), "-d", tmp],
            capture_output=True, text=True)
        files = sorted(pathlib.Path(tmp).glob("*.whl"))
        rows = []
        for path in files:
            digest = sha(path.read_bytes())
            rows.append((path.name, digest))
        log = redact(proc.stdout + proc.stderr)
    got = {digest for _, digest in rows}
    wanted = {wheel for _, wheel in pins.values()}
    ok = proc.returncode == 0 and len(files) == len(pins) and got == wanted
    return ok, rows, log


def main():
    out = HERE / "records"
    if out.exists():
        sys.exit("records/ exists; evidence is never overwritten")
    candidate = HERE.parent / "candidate" / "records_index.json"
    if sha(candidate.read_bytes()) != CANDIDATE_INDEX:
        sys.exit("the preserved seven-record candidate index has changed")
    if git("rev-parse", "HEAD").strip() != COMMIT:
        sys.exit("HEAD is not the packaging commit")
    (out / "logs").mkdir(parents=True)
    record = json.loads((STAGE / "build_record.json").read_text(encoding="utf-8"))
    manifest_bytes = (RELEASE / "manifest.json").read_bytes()
    exe_bytes = (RELEASE / "project03_v1.0.0" / "project03_v1.0.0.exe").read_bytes()
    if sha(manifest_bytes) != MANIFEST_SHA or sha(exe_bytes) != EXE_SHA:
        sys.exit("the staged executable or manifest is not the recorded artifact")
    if record["source_fingerprint"] != SOURCE_FP or record["source"] != COMMIT:
        sys.exit("the build record is not this commit's artifact")
    if record["artifact"]["exe_sha256"] != EXE_SHA or len(record["source_files"]) != SOURCE_COUNT:
        sys.exit("the build record does not describe the 55-file source and this executable")

    lines = [
        "component: P03 (PROJECT-03 Common subdivisions and cycles)",
        "interface_version: 0.2.0",
        "artifact_version: 1.0.0",
        f"source_commit: {COMMIT}",
        f"parent_commit: {PARENT}",
        f"commit_tree: {git('rev-parse', COMMIT + '^{tree}').strip()}",
        f"commit_subject: {git('log', '-1', '--format=%s', COMMIT).strip()}",
        f"approved_packaging_review_archive_sha256: {APPROVED_PACKAGING_ARCHIVE}",
        f"source_snapshot_fingerprint: {SOURCE_FP} ({SOURCE_COUNT} files, committed blobs, entry included)",
        f"entry_sha256: {record['entry_sha256']}",
        f"artifact_manifest_sha256: {MANIFEST_SHA}",
        f"exe_sha256: {EXE_SHA}",
        f"candidate_seven_record_index_sha256: {CANDIDATE_INDEX} (preserved separately, not replaced)",
        "records_index: proposed, not trusted",
        "copied_to_dist: no",
        "published: no (local commits; pushing needs the Author's separate authorization)",
        "permanent_backups: not made (not authorized at this checkpoint)",
        "full_acceptance: not declared",
        "executable_rebuilt: no",
    ]
    (out / "source_commit.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    (out / "build_record.json").write_text(redact(json.dumps(record, indent=1, sort_keys=True)) + "\n",
                                           encoding="utf-8", newline="\n")

    req = blob(RECIPE[-1])
    (out / "requirements-build.txt").write_bytes(req)
    pins = {}
    for line in req.decode("utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            spec, wheel = line.split(" --hash=sha256:")
            name, version = spec.split("==")
            pins[name.lower()] = (version, wheel.strip())
    installed = record["build_env_packages"]
    wheels_ok, wheel_rows, wheel_log = wheel_check(req.decode("utf-8"), pins)
    if not wheels_ok:
        sys.exit("the downloaded wheels do not match the seven pins")
    (out / "logs" / "wheel_download.txt").write_text(wheel_log, encoding="utf-8", newline="\n")
    (out / "build_env_packages.csv").write_bytes(csv_bytes(
        ["package", "installed_version", "pinned_version", "pinned_wheel_sha256", "installed_version_equals_pin"],
        [[n, installed.get(n, ""), v, h, installed.get(n) == v] for n, (v, h) in sorted(pins.items())]
        + [["(interpreter)", record["build_python"], "CPython 3.15.2", "",
            record["build_python"].startswith("3.15.2 ")],
           ["(PyInstaller reported)", record["pyinstaller"], "6.22.3", "", record["pyinstaller"] == "6.22.3"],
           ["(wheel-hash check)", "downloaded wheels matched the seven pins",
            "not a byte audit of every installed file", "", "see limitations"]]))

    from machine_runner import ApprovedArtifact, parse_artifact_manifest, verify_artifact
    approved = ApprovedArtifact("P03", "0.2.0", "1.0.0", "manifest.json", "project03_v1.0.0", MANIFEST_SHA)
    findings, parsed = verify_artifact(approved, RELEASE)
    if findings or sha(exe_bytes) != EXE_SHA:
        sys.exit(f"the staged release does not verify: {findings}")
    artifact_bytes = sum(f["size"] for f in parsed["files"])
    native = summary(STAGE / "logs" / "run_native_staged.txt")
    rows = [
        ["build refusal checks: frozen sorter, accepted PROJECT-03 and PROJECT-02 cores, PROJECT-01 files equal "
         "d0cb00c, PROJECT-02 files equal 6ce4845, both containers, pinned environment, recipe equals the commit",
         "Grok", "Windows 11, build env CPython 3.15.2, PyInstaller 6.22.3", LABEL,
         "passed (the recorded build ran; this evidence does not rebuild it)", "build_record.json"],
        ["INFRA-02 verify_artifact of the staged release after the detailed native tests",
         "Grok", "Windows 11", f"build/stage/{LABEL}/release/project03/v1.0.0",
         f"{len(parsed['files'])} files, {artifact_bytes} bytes, {len(findings)} findings, executable unchanged",
         "logs/artifact_verify.csv"],
        ["source launcher and native executable: merge examples, shared-source provenance, problems CSV, "
         "tampering, and the packaging reuse tests",
         "Grok", "Windows 11 native, CPython 3.15.2", f"build/stage/{LABEL}/release/project03/v1.0.0",
         f"{native[1]}; run {native[0]}", "logs/run_native_staged.txt"],
        ["downloaded wheel hashes against requirements-build.txt",
         "Grok", "Windows 11, pip download --require-hashes", "seven pinned wheels",
         "all seven matched; this is not a byte audit of every installed file", "logs/wheel_download.txt"],
    ]
    (out / "verification_results.csv").write_bytes(csv_bytes(
        ["check", "executed_by", "environment", "subject", "result", "evidence"], rows))
    (out / "logs" / "artifact_verify.csv").write_bytes(csv_bytes(
        ["when", "location", "files", "bytes", "manifest_sha256", "exe_sha256", "findings"],
        [["after detailed native tests", "staged release", len(parsed["files"]), artifact_bytes,
          MANIFEST_SHA, EXE_SHA, len(findings)]]))

    files = {f["path"]: f["sha256"] for f in record["source_files"]}
    cli = blob("project03_subdivisions_cycles/cli.py").decode("utf-8")
    trusted = {"project03_rules.json": re.search(r'RULES_SHA256 = "([0-9a-f]{64})"', cli).group(1),
               "project03_reference.json": re.search(r'REFERENCE_SHA256 = "([0-9a-f]{64})"', cli).group(1)}
    (out / "container_fingerprints.csv").write_bytes(csv_bytes(
        ["file", "sha256_in_snapshot", "trusted_sha256_in_cli", "match"],
        [[f"project03_subdivisions_cycles/container/{n}", files[f"project03_subdivisions_cycles/container/{n}"], t,
          files[f"project03_subdivisions_cycles/container/{n}"] == t] for n, t in trusted.items()]))

    mods = [(f"{m}.py", files[f"machine_sorter/{m}.py"]) for m in SORTER_MODULES]
    combined = sha("".join(f"{n}:{h}\n" for n, h in mods).encode("ascii"))
    if combined != SORTER_FROZEN:
        sys.exit("the snapshot sorter is not the frozen sorter")
    (out / "sorter_fingerprint.csv").write_bytes(csv_bytes(
        ["module", "sha256_in_snapshot"],
        mods + [["(combined)", combined], ["(frozen)", SORTER_FROZEN], ["(match)", combined == SORTER_FROZEN]]))

    (out / "logs" / "run_native_staged.txt").write_text(
        redact((STAGE / "logs" / "run_native_staged.txt").read_text(encoding="utf-8")),
        encoding="utf-8", newline="\n")
    (out / "logs" / "pyinstaller_log.txt").write_text(
        redact((STAGE / "pyinstaller_log.txt").read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    manifest = parse_artifact_manifest(manifest_bytes)
    (out / "logs" / "artifact_files.csv").write_bytes(csv_bytes(
        ["path", "size", "sha256"], [[f["path"], f["size"], f["sha256"]] for f in manifest["files"]]))
    (out / "logs" / "artifact_manifest.json").write_bytes(manifest_bytes)
    (out / "logs" / "wheel_files.csv").write_bytes(csv_bytes(
        ["filename", "sha256"], wheel_rows))

    recorded = {f["path"]: f["sha256"] for f in record["source_files"]}
    check_rows = []
    for rel, digest in sorted(recorded.items()):
        data = (STAGE / "src" / rel).read_bytes()
        committed = blob(ENTRY_SOURCE if rel == ENTRY_NAME else rel)
        if sha(data) != digest or data != committed:
            sys.exit(f"{rel}: the snapshot bytes are not the recorded and committed ones")
        dest = out / "logs" / "source" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        check_rows.append(["source-file", rel, digest, "equals build record and committed blob"])
    copied = sorted((p.relative_to(out / "logs" / "source").as_posix(), sha(p.read_bytes()))
                    for p in (out / "logs" / "source").rglob("*") if p.is_file())
    fingerprint = sha("".join(f"{p}:{h}\n" for p, h in copied).encode("ascii"))
    if fingerprint != SOURCE_FP or len(copied) != SOURCE_COUNT:
        sys.exit("the preserved source does not reproduce the recorded source fingerprint")
    check_rows.append(["source-fingerprint", f"{SOURCE_COUNT} files", fingerprint,
                       "equals the recorded source fingerprint"])

    for rel in RECIPE:
        data = blob(rel)
        dest = out / "logs" / "recipe" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        expected = next(r["sha256_at_source"] for r in record["recipe_files"] if r["path"] == rel)
        if sha(data) != expected:
            sys.exit(f"{rel} does not match the build record")
        check_rows.append(["recipe", rel, sha(data), "equals build record"])

    bundle = out / "logs" / "project03_source.bundle"
    git("bundle", "create", str(bundle), "main")
    git("bundle", "verify", str(bundle))
    with tempfile.TemporaryDirectory(prefix="p03bundle-") as tmp:
        clone = pathlib.Path(tmp) / "clone"
        git("clone", "-q", "-b", "main", str(bundle), str(clone))
        head = git("rev-parse", "HEAD", cwd=clone).strip()
        tree = git("rev-parse", "HEAD^{tree}", cwd=clone).strip()
        count = git("rev-list", "--count", "HEAD", cwd=clone).strip()
        fsck = subprocess.run(["git", "fsck", "--full"], cwd=clone, capture_output=True, text=True).returncode
        clone_files = {rel: sha(git("cat-file", "blob", f"HEAD:{ENTRY_SOURCE if rel == ENTRY_NAME else rel}",
                                    cwd=clone, text=False)) for rel in recorded}
        shutil.rmtree(clone, onexc=lambda f, p, _: (pathlib.Path(p).chmod(0o666), f(p)))
    if not (head == COMMIT and tree == git("rev-parse", f"{COMMIT}^{{tree}}").strip() and fsck == 0
            and clone_files == recorded):
        sys.exit("the bundle does not reproduce the source commit")
    check_rows.append(["git-bundle", f"main, {count} commits", sha(bundle.read_bytes()),
                       f"verified; clone HEAD {head}, fsck exit {fsck}, {SOURCE_COUNT} source files match"])

    limitations = """\
The candidate artifact has 22 files. It was built once from commit fb3c0f5 and was not rebuilt for this evidence. Its executable and manifest fingerprints are the ones recorded at that build. It has not been copied to dist/.

The seven pinned wheel hashes were checked by downloading those wheels. That check does not re-hash every file installed in the build environment.

Native execution was performed on this Windows computer. It has not been repeated by ChatGPT.

The seven-record candidate index 90a5eaee7d0ca1f40351498fa0b001251e4dd71807a036f173e196162bdd9a8a remains beside this expanded collection and is not replaced. The records-index SHA-256 produced from these expanded records is proposed. It is not a trusted fingerprint.

Permanent backups were not made. PROJECT-03 stage 3 is not fully accepted. PROJECT-04 has not been started.
"""
    (out / "logs" / "limitations.txt").write_text(limitations, encoding="utf-8", newline="\n")
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["check", "subject", "sha256", "result"])
    writer.writerows(check_rows)
    (out / "logs" / "source_preservation_check.csv").write_text(buf.getvalue(), encoding="utf-8", newline="\n")

    from project03_subdivisions_cycles.packaging.backup_artifact import build_index
    index = build_index(RELEASE, out, MANIFEST_SHA)
    index_path = HERE / "records_index.json"
    index_path.write_bytes(index)
    if sha(candidate.read_bytes()) != CANDIDATE_INDEX:
        sys.exit("writing the proposed index changed the candidate index")
    print(f"records written: {sum(1 for p in out.rglob('*') if p.is_file())} files")
    print("source fingerprint", fingerprint)
    print("proposed records index", sha(index))
    return 0


if __name__ == "__main__":
    sys.exit(main())
