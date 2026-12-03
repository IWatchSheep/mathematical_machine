"""Assemble the candidate and proposed evidence of the PROJECT-09 1.0.0 executable.

    python project09_common_representations/evidence/v1.0.0/proposed/make_release_records.py --label <label>

The executable is not rebuilt. The staged release is not copied to dist/.
The seven-record candidate index is written first and then left unchanged.
Home-directory paths and the account name are removed from the text evidence.
That inspection happens before either records index is written.
The proposed index is not trusted. No permanent backup is made.
"""

import argparse
import csv
import hashlib
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))

STAGE2_ARCHIVE = "a653b50d069071b6493bb1105925dd0368fcab9c49e5dc8a18ee2eb1dc8f5af1"
SORTER_FROZEN = "e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7"
SORTER_MODULES = ["__init__", "bootstrap", "checker", "generator", "meta", "router", "sorter", "store",
                  "tagged", "tagger", "values"]
ENTRY_NAME, ENTRY_SOURCE = "p09_exe_entry.py", "project09_common_representations/packaging/exe_entry.py"
RECIPE = ("project09_common_representations/packaging/build_exe.py",
          "project08_outcomes_logic/packaging/build_exe.py",
          "project07_main_terminal_journeys/packaging/build_exe.py",
          "project06_divisibility/packaging/build_exe.py",
          "project05_trajectories/packaging/build_exe.py",
          "project04_row1_boundaries/packaging/build_exe.py",
          "project03_subdivisions_cycles/packaging/build_exe.py",
          "project02_uniform_fitting/packaging/build_exe.py",
          "project01_ordered_units/packaging/build_exe.py",
          "project01_ordered_units/packaging/requirements-build.txt")
PROTECTED = {
    "dist/project01/v1.1.0/manifest.json": "e0436267d18a65c08d91924d8b5219e74323520669220dbc4e0eb15023bb5427",
    "dist/project01/v1.1.0/project01_v1.1.0/project01_v1.1.0.exe":
        "d1e197682d49b27edb53131d48538bb0b266344ca98134233482d6fef07f476e",
    "dist/project02/v1.0.0/manifest.json": "52ee92bad2c9fb9de5f4661db65ff9344632713fb53a0b09cf0af8424969b9e4",
    "dist/project02/v1.0.0/project02_v1.0.0/project02_v1.0.0.exe":
        "fa9799fab0038078d956b339a003b61ec7e480b39422e6c47b758ca681ba1010",
    "dist/project03/v1.0.0/manifest.json": "12eaf1e40232ede3fde049d21cb0274d72a0c847526501666c455a9908cba370",
    "dist/project03/v1.0.0/project03_v1.0.0/project03_v1.0.0.exe":
        "797c57d10a5a3321912615a4e3dd4d20d903aaf4c26942a80f769a749ee3ce9c",
    "dist/project04/v1.0.0/manifest.json": "8ba70042a5af29a33b00ad13ceac350f3f3b47197cbc2dea569561af80f75891",
    "dist/project04/v1.0.0/project04_v1.0.0/project04_v1.0.0.exe":
        "dd82653ef54efc746e4348ad213141c658bd7d4ebe21b6eaeb5a28ec21356b9a",
    "project01_ordered_units/evidence/v1.1.0/final/records_index.json":
        "e5b42e216c46bb73ed148ea770332d6101663e150a8da03a0546107aba17113a",
    "project02_uniform_fitting/evidence/v1.0.0/final/records_index.json":
        "e1da95da7bfcfdf86c5696be3ed6f7e2a6f029beb7f72da0bf260bcbbebb5992",
    "project03_subdivisions_cycles/evidence/v1.0.0/candidate/records_index.json":
        "90a5eaee7d0ca1f40351498fa0b001251e4dd71807a036f173e196162bdd9a8a",
    "project03_subdivisions_cycles/evidence/v1.0.0/proposed/records_index.json":
        "97f8f76dea7926e5ae3630fab2e65e78b4da31499a8652c16173c20110c2f8ff",
    "project04_row1_boundaries/evidence/v1.0.0/candidate/records_index.json":
        "a25da3663581da9a265574c76e98b8baafa07885f71ec2cb16c9930d7b96f894",
    "project04_row1_boundaries/evidence/v1.0.0/proposed/records_index.json":
        "045c2e097a2e8725788cf3c73b3904e1a888fcdee66a3096e7158a593e64f16d",
    "dist/project05/v1.0.0/manifest.json": "eb71a1d9ac48b5cabde5112b453144d4da07bd5f0c1e4cbc7a5c8d9431818826",
    "dist/project05/v1.0.0/project05_v1.0.0/project05_v1.0.0.exe":
        "0e6050dd125a1aee2d9110d9932dd4739f35113388343b61abf5b612fac3ea8d",
    "project05_trajectories/evidence/v1.0.0/candidate/records_index.json":
        "dcbd246846967397313a02bc5d23a4de9c4a746dbaae73cb16a1ff9b0d9a68fd",
    "project05_trajectories/evidence/v1.0.0/proposed/records_index.json":
        "73f5d14137d49aebafdad4686adf41a8b38af3363f8df9f7f02079125cc2c5f0",
    "dist/project06/v1.0.0/manifest.json": "06f105df19a8a221fad4aa10b5caea5bf3184827e8267ef1519b3eaec857c189",
    "dist/project06/v1.0.0/project06_v1.0.0/project06_v1.0.0.exe":
        "10f3725089b598fa23dd9d23d4ae750adc33684e8b797a1a4b9a5a7b2149cc87",
    "project06_divisibility/evidence/v1.0.0/candidate/records_index.json":
        "dfa6392f3cd3a926ec3c35813cdcb8a661a7e2ab8cd00c2c778feb0364587b26",
    "project06_divisibility/evidence/v1.0.0/proposed/records_index.json":
        "c0ddfc37612f00fff4f8066ddf346dffee4ab6c09256a36fd07f932c03f1ef5a",
    "dist/project07/v1.0.0/manifest.json": "13017c1cd993a21dc5b0211f027fa0f66def6c0da78c7924b3cd57a3e9f82028",
    "dist/project07/v1.0.0/project07_v1.0.0/project07_v1.0.0.exe":
        "57f22adb19ca75615a1d17f2a1acbb470b322c20ef52da73d01987a6b02df6be",
    "project07_main_terminal_journeys/evidence/v1.0.0/candidate/records_index.json":
        "3193b9a697cf109c1f273d3dff6d592a4982b28ee36be828edb6030bc22fbf36",
    "project07_main_terminal_journeys/evidence/v1.0.0/proposed/records_index.json":
        "f84445162db07536f0612fd9474ae1ec6efc50522f50d5b9af3e30bb6858d122",
    "dist/project08/v1.0.0/manifest.json": "f1b8cc29c57ec75fea67ede13f4cb70d0ec412a1a3610f7ae48975fb28c36ce7",
    "dist/project08/v1.0.0/project08_v1.0.0/project08_v1.0.0.exe":
        "9c899560734a267ae5611c41613067a284d33413e5dfc8e8552ec74b7ce49399",
    "project08_outcomes_logic/evidence/v1.0.0/candidate/records_index.json":
        "abbd1441ba6c2fe67bdf29b146abd81d3dd874834ff9cb673dc50798cb699141",
    "project08_outcomes_logic/evidence/v1.0.0/proposed/records_index.json":
        "d59eb16abb6c172aa3c36ce29050ef716aa1706f63201f6c07e367e7b7d5a9b7",
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args, cwd=ROOT, text=True):
    return subprocess.run(["git", "-c", "core.autocrlf=false", *args], cwd=cwd, capture_output=True,
                          text=text, check=True).stdout


def blob(commit, path):
    return git("cat-file", "blob", f"{commit}:{path}", text=False)


def redact(text):
    """Replace repository, temporary, and home paths, then any remaining account name."""

    home = pathlib.Path.home()
    targets = [(str(ROOT), "<repo>")]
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
    """Labels of personal information still present. The matched text is not returned."""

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


def scan_tree(root):
    bad = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        found = personal_hits(path.read_bytes())
        if found:
            bad.append((path.relative_to(root).as_posix(), found))
    return bad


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


def wheel_check(pins):
    with tempfile.TemporaryDirectory(prefix="p09wheels-") as tmp:
        proc = subprocess.run(
            [str(ROOT / "build" / "env-pyinstaller" / "Scripts" / "python.exe"), "-m", "pip", "download",
             "--require-hashes", "--only-binary=:all:", "--disable-pip-version-check",
             "-r", str(ROOT / RECIPE[-1]), "-d", tmp],
            capture_output=True, text=True)
        files = sorted(pathlib.Path(tmp).glob("*.whl"))
        rows = [(path.name, sha(path.read_bytes())) for path in files]
        log = redact(proc.stdout + proc.stderr)
    got = {digest for _, digest in rows}
    wanted = {wheel for _, wheel in pins.values()}
    ok = proc.returncode == 0 and len(files) == len(pins) and got == wanted
    return ok, rows, log


def require_clean(root, what):
    found = scan_tree(root)
    if found:
        sys.exit(f"personal information remains in {what}: {found}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    args = ap.parse_args(argv)
    stage = ROOT / "build" / "stage" / args.label
    release = stage / "release" / "project09" / "v1.0.0"
    record = json.loads((stage / "build_record.json").read_text(encoding="utf-8"))
    commit = record["source"]
    if git("rev-parse", "HEAD").strip() != commit:
        sys.exit("HEAD is not the commit this executable was built from")
    if (ROOT / "dist" / "project09").exists():
        sys.exit("dist/project09 exists; this stage does not copy the executable there")
    for rel, digest in PROTECTED.items():
        if sha((ROOT / rel).read_bytes()) != digest:
            sys.exit(f"protected file changed: {rel}")
    manifest_bytes = (release / "manifest.json").read_bytes()
    exe_bytes = (release / "project09_v1.0.0" / "project09_v1.0.0.exe").read_bytes()
    manifest_sha, exe_sha = sha(manifest_bytes), sha(exe_bytes)
    if record["artifact"]["manifest_sha256"] != manifest_sha or record["artifact"]["exe_sha256"] != exe_sha:
        sys.exit("the staged executable or manifest does not match the build record")
    native_log = stage / "logs" / "run_native_staged.txt"
    if not native_log.is_file():
        sys.exit("the detailed native log is missing")
    native_text = native_log.read_text(encoding="utf-8", errors="replace")
    for name in ("test_an_unrelated_journey_is_refused",
                 "test_a_different_lattice_key_is_refused",
                 "test_a_different_lattice_document_is_refused",
                 "test_the_witness_carries_both_skeleton_chains"):
        if native_text.count(name) < 2:
            sys.exit(f"the native log does not cover {name} on both the source launcher and the executable")
    parent = git("rev-parse", commit + "^").strip()
    native = summary(native_log)
    if not native[1].startswith("OK"):
        sys.exit(f"the native tests did not pass: {native[1]}")

    from machine_runner import ApprovedArtifact, parse_artifact_manifest, verify_artifact
    approved = ApprovedArtifact("P09", "0.2.0", "1.0.0", "manifest.json", "project09_v1.0.0", manifest_sha)
    findings, parsed = verify_artifact(approved, release)
    if findings:
        sys.exit(f"the staged release does not verify: {findings}")

    candidate_root = HERE.parent / "candidate"
    candidate_records = candidate_root / "records"
    proposed_records = HERE / "records"
    if candidate_records.exists() or proposed_records.exists():
        sys.exit("records already exist; evidence is never overwritten")
    candidate_records.mkdir(parents=True)
    lines = [
        f"source_commit: {commit}",
        f"parent_commit: {parent}",
        f"stage 2 accepted archive: {STAGE2_ARCHIVE}",
        f"built with --source {commit}",
        f"source fingerprint: {record['source_fingerprint']} ({len(record['source_files'])} files)",
        "not pushed",
        "candidate only; this records index is not trusted configuration",
        "not copied to dist; no permanent backup",
    ]
    (candidate_records / "source_commit.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    (candidate_records / "build_record.json").write_text(
        redact(json.dumps(record, indent=1, sort_keys=True)) + "\n", encoding="utf-8", newline="\n")
    (candidate_records / "requirements-build.txt").write_bytes(blob(commit, RECIPE[-1]))
    installed = record["build_env_packages"]
    req = blob(commit, RECIPE[-1]).decode("utf-8")
    pins = {}
    for line in req.splitlines():
        if line.strip() and not line.startswith("#"):
            spec, wheel = line.split(" --hash=sha256:")
            name, version = spec.split("==")
            pins[name.lower()] = (version, wheel.strip())
    (candidate_records / "build_env_packages.csv").write_bytes(csv_bytes(
        ["package", "installed_version", "pinned_version", "pinned_wheel_sha256", "installed_version_equals_pin"],
        [[n, installed.get(n, ""), v, h, installed.get(n) == v] for n, (v, h) in sorted(pins.items())]
        + [["(interpreter)", record["build_python"], "CPython 3.15.2", "",
            record["build_python"].startswith("3.15.2 ")],
           ["(PyInstaller reported)", record["pyinstaller"], "6.22.3", "", record["pyinstaller"] == "6.22.3"]]))
    files = {item["path"]: item["sha256"] for item in record["source_files"]}
    cli_text = blob(commit, "project09_common_representations/cli.py").decode("utf-8")
    trusted = {"project09_rules.json": re.search(r'RULES_SHA256 = "([0-9a-f]{64})"', cli_text).group(1),
               "project09_reference.json": re.search(r'REFERENCE_SHA256 = "([0-9a-f]{64})"', cli_text).group(1)}
    (candidate_records / "container_fingerprints.csv").write_bytes(csv_bytes(
        ["file", "sha256_in_snapshot", "trusted_sha256_in_cli", "match"],
        [[f"project09_common_representations/container/{n}", files[f"project09_common_representations/container/{n}"], t,
          files[f"project09_common_representations/container/{n}"] == t] for n, t in trusted.items()]))
    mods = [(f"{m}.py", files[f"machine_sorter/{m}.py"]) for m in SORTER_MODULES]
    combined = sha("".join(f"{n}:{h}\n" for n, h in mods).encode("ascii"))
    if combined != SORTER_FROZEN:
        sys.exit("the snapshot sorter is not the frozen sorter")
    (candidate_records / "sorter_fingerprint.csv").write_bytes(csv_bytes(
        ["module", "sha256_in_snapshot"],
        mods + [["(combined)", combined], ["(frozen)", SORTER_FROZEN], ["(match)", combined == SORTER_FROZEN]]))
    (candidate_records / "verification_results.csv").write_bytes(csv_bytes(
        ["check", "result"], [
            ["build from the packaging commit, pinned PyInstaller 6.22.3, CPython 3.15.2, refusals passed", "passed"],
            ["INFRA-02 verify_artifact of the staged release",
             f"{len(parsed['files'])} files, 0 findings"],
            ["source launcher and native executable tests", f"{native[1]}; run {native[0]}"],
            ["accepted PROJECT-01 executable", PROTECTED[
                "dist/project01/v1.1.0/project01_v1.1.0/project01_v1.1.0.exe"] + " unchanged"],
            ["accepted PROJECT-01 manifest", PROTECTED["dist/project01/v1.1.0/manifest.json"] + " unchanged"],
            ["accepted PROJECT-02 executable", PROTECTED[
                "dist/project02/v1.0.0/project02_v1.0.0/project02_v1.0.0.exe"] + " unchanged"],
            ["accepted PROJECT-02 manifest", PROTECTED["dist/project02/v1.0.0/manifest.json"] + " unchanged"],
            ["accepted PROJECT-02 records index", PROTECTED[
                "project02_uniform_fitting/evidence/v1.0.0/final/records_index.json"] + " unchanged"],
            ["accepted PROJECT-03 executable", PROTECTED[
                "dist/project03/v1.0.0/project03_v1.0.0/project03_v1.0.0.exe"] + " unchanged"],
            ["accepted PROJECT-03 manifest", PROTECTED["dist/project03/v1.0.0/manifest.json"] + " unchanged"],
            ["accepted PROJECT-03 records indexes", "candidate and proposed indexes unchanged"],
            ["accepted PROJECT-04 executable", PROTECTED[
                "dist/project04/v1.0.0/project04_v1.0.0/project04_v1.0.0.exe"] + " unchanged"],
            ["accepted PROJECT-04 manifest", PROTECTED["dist/project04/v1.0.0/manifest.json"] + " unchanged"],
            ["accepted PROJECT-04 records indexes", "candidate index and trusted proposed index unchanged"],
            ["accepted PROJECT-05 executable", PROTECTED[
                "dist/project05/v1.0.0/project05_v1.0.0/project05_v1.0.0.exe"] + " unchanged"],
            ["accepted PROJECT-05 manifest", PROTECTED["dist/project05/v1.0.0/manifest.json"] + " unchanged"],
            ["accepted PROJECT-05 records indexes", "candidate index and trusted proposed index unchanged"],
            ["accepted PROJECT-06 executable", PROTECTED[
                "dist/project06/v1.0.0/project06_v1.0.0/project06_v1.0.0.exe"] + " unchanged"],
            ["accepted PROJECT-06 manifest", PROTECTED["dist/project06/v1.0.0/manifest.json"] + " unchanged"],
            ["accepted PROJECT-06 records indexes", "candidate index and trusted proposed index unchanged"],
            ["accepted PROJECT-07 executable", PROTECTED[
                "dist/project07/v1.0.0/project07_v1.0.0/project07_v1.0.0.exe"] + " unchanged"],
            ["accepted PROJECT-07 manifest", PROTECTED["dist/project07/v1.0.0/manifest.json"] + " unchanged"],
            ["accepted PROJECT-07 records indexes", "candidate index and trusted proposed index unchanged"],
            ["accepted PROJECT-08 executable", PROTECTED[
                "dist/project08/v1.0.0/project08_v1.0.0/project08_v1.0.0.exe"] + " unchanged"],
            ["accepted PROJECT-08 manifest", PROTECTED["dist/project08/v1.0.0/manifest.json"] + " unchanged"],
            ["accepted PROJECT-08 records indexes", "candidate index and trusted proposed index unchanged"],
            ["copy into dist and permanent backup", "not done"],
            ["records index", "not trusted"],
        ]))
    require_clean(candidate_records, "the candidate records")
    from project09_common_representations.packaging.backup_artifact import build_index
    candidate_index = build_index(release, candidate_records, manifest_sha)
    if personal_hits(candidate_index):
        sys.exit("personal information remains in the candidate index")
    candidate_index_path = candidate_root / "records_index.json"
    candidate_index_path.write_bytes(candidate_index)
    candidate_sha = sha(candidate_index)
    (candidate_root / "CANDIDATE.txt").write_text(
        "This folder is review evidence for the PROJECT-09 1.0.0 candidate executable.\n"
        "The records index is not trusted configuration.\n"
        f"The executable remains at build/stage/{args.label}/release/project09/v1.0.0/.\n"
        "It has not been copied to dist/ and no permanent backup has been made.\n"
        f"manifest {manifest_sha}\n"
        f"executable {exe_sha}\n"
        f"records index {candidate_sha}\n",
        encoding="utf-8", newline="\n")
    if personal_hits((candidate_root / "CANDIDATE.txt").read_bytes()):
        sys.exit("personal information remains in CANDIDATE.txt")

    shutil.copytree(candidate_records, proposed_records)
    proposed_lines = lines + [
        f"commit_tree: {git('rev-parse', commit + '^{tree}').strip()}",
        f"commit_subject: {git('log', '-1', '--format=%s', commit).strip()}",
        f"entry_sha256: {record['entry_sha256']}",
        f"artifact_manifest_sha256: {manifest_sha}",
        f"exe_sha256: {exe_sha}",
        f"candidate_seven_record_index_sha256: {candidate_sha} (preserved separately, not replaced)",
        "records_index: proposed, not trusted",
        "copied_to_dist: no",
        "published: no (local commits; pushing needs the Author's separate authorization)",
        "permanent_backups: not made (not authorized at this checkpoint)",
        "full_acceptance: not declared",
        "executable_rebuilt: no",
        "personal_information: removed from the text evidence before this index was written",
    ]
    (proposed_records / "source_commit.txt").write_text("\n".join(proposed_lines) + "\n", encoding="utf-8", newline="\n")
    wheels_ok, wheel_rows, wheel_log = wheel_check(pins)
    if not wheels_ok or personal_hits(wheel_log.encode("utf-8")):
        sys.exit("the downloaded wheels do not match the pins, or the wheel log still has personal information")
    (proposed_records / "logs").mkdir()
    (proposed_records / "logs" / "wheel_download.txt").write_text(wheel_log, encoding="utf-8", newline="\n")
    (proposed_records / "logs" / "wheel_files.csv").write_bytes(csv_bytes(["filename", "sha256"], wheel_rows))
    (proposed_records / "logs" / "run_native_staged.txt").write_text(
        redact(native_log.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    (proposed_records / "logs" / "pyinstaller_log.txt").write_text(
        redact((stage / "pyinstaller_log.txt").read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    manifest = parse_artifact_manifest(manifest_bytes)
    (proposed_records / "logs" / "artifact_files.csv").write_bytes(csv_bytes(
        ["path", "size", "sha256"], [[item["path"], item["size"], item["sha256"]] for item in manifest["files"]]))
    (proposed_records / "logs" / "artifact_manifest.json").write_bytes(manifest_bytes)
    (proposed_records / "logs" / "artifact_verify.csv").write_bytes(csv_bytes(
        ["when", "location", "files", "bytes", "manifest_sha256", "exe_sha256", "findings"],
        [["after detailed native tests", "staged release", len(parsed["files"]),
          sum(item["size"] for item in parsed["files"]), manifest_sha, exe_sha, len(findings)]]))

    check_rows = []
    recorded = {item["path"]: item["sha256"] for item in record["source_files"]}
    for rel, digest in sorted(recorded.items()):
        data = (stage / "src" / rel).read_bytes()
        committed = blob(commit, ENTRY_SOURCE if rel == ENTRY_NAME else rel)
        if sha(data) != digest or data != committed:
            sys.exit(f"{rel}: the snapshot bytes are not the recorded and committed ones")
        dest = proposed_records / "logs" / "source" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        check_rows.append(["source-file", rel, digest, "equals build record and committed blob"])
    copied = sorted((path.relative_to(proposed_records / "logs" / "source").as_posix(), sha(path.read_bytes()))
                    for path in (proposed_records / "logs" / "source").rglob("*") if path.is_file())
    fingerprint = sha("".join(f"{path}:{digest}\n" for path, digest in copied).encode("ascii"))
    if fingerprint != record["source_fingerprint"] or len(copied) != len(recorded):
        sys.exit("the preserved source does not reproduce the recorded source fingerprint")
    check_rows.append(["source-fingerprint", f"{len(copied)} files", fingerprint,
                       "equals the recorded source fingerprint"])
    for rel in RECIPE:
        data = blob(commit, rel)
        dest = proposed_records / "logs" / "recipe" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        expected = next(item["sha256_at_source"] for item in record["recipe_files"] if item["path"] == rel)
        if sha(data) != expected:
            sys.exit(f"{rel} does not match the build record")
        check_rows.append(["recipe", rel, sha(data), "equals build record"])

    bundle = proposed_records / "logs" / "project09_source.bundle"
    git("bundle", "create", str(bundle), "main")
    git("bundle", "verify", str(bundle))
    with tempfile.TemporaryDirectory(prefix="p09bundle-") as tmp:
        clone = pathlib.Path(tmp) / "clone"
        git("clone", "-q", "-b", "main", str(bundle), str(clone))
        head = git("rev-parse", "HEAD", cwd=clone).strip()
        tree = git("rev-parse", "HEAD^{tree}", cwd=clone).strip()
        count = git("rev-list", "--count", "HEAD", cwd=clone).strip()
        fsck = subprocess.run(["git", "fsck", "--full"], cwd=clone, capture_output=True, text=True).returncode
        clone_files = {rel: sha(git("cat-file", "blob", f"HEAD:{ENTRY_SOURCE if rel == ENTRY_NAME else rel}",
                                    cwd=clone, text=False)) for rel in recorded}
        shutil.rmtree(clone, onexc=lambda function, path, _: (pathlib.Path(path).chmod(0o666), function(path)))
    if not (head == commit and tree == git("rev-parse", f"{commit}^{{tree}}").strip() and fsck == 0
            and clone_files == recorded):
        sys.exit("the bundle does not reproduce the source commit")
    check_rows.append(["git-bundle", f"main, {count} commits", sha(bundle.read_bytes()),
                       f"verified; clone HEAD {head}, fsck exit {fsck}, {len(recorded)} source files match"])
    limitations = f"""\
The candidate artifact has {len(parsed['files'])} files. It was built once from commit {commit} and was not rebuilt for this evidence. Its executable and manifest fingerprints are the ones recorded at that build. It has not been copied to dist/.

The seven pinned wheel hashes were checked by downloading those wheels. That check does not re-hash every file installed in the build environment.

Native execution was performed on this Windows computer. It has not been repeated by an independent reviewer.

Text evidence was searched for the account name and the home directory. Matches were replaced before either records index was written.

The seven-record candidate index {candidate_sha} remains beside this expanded collection and is not replaced. The records-index SHA-256 produced from these expanded records is proposed. It is not a trusted fingerprint.

Permanent backups were not made. PROJECT-09 stage 3 is not fully accepted. PROJECT-10 has not been started.
"""
    (proposed_records / "logs" / "limitations.txt").write_text(limitations, encoding="utf-8", newline="\n")
    (proposed_records / "logs" / "source_preservation_check.csv").write_bytes(csv_bytes(
        ["check", "subject", "sha256", "result"], check_rows))
    artifact_bytes = sum(item["size"] for item in parsed["files"])
    (proposed_records / "verification_results.csv").write_bytes(csv_bytes(
        ["check", "executed_by", "environment", "subject", "result", "evidence"], [
            ["build refusal checks and pinned environment; recipe equals the commit",
             "Grok", "Windows 11, build env CPython 3.15.2, PyInstaller 6.22.3", args.label,
             "passed (the recorded build ran; this evidence does not rebuild it)", "build_record.json"],
            ["INFRA-02 verify_artifact of the staged release after the detailed native tests",
             "Grok", "Windows 11", f"build/stage/{args.label}/release/project09/v1.0.0",
             f"{len(parsed['files'])} files, {artifact_bytes} bytes, {len(findings)} findings, executable unchanged",
             "logs/artifact_verify.csv"],
            ["source launcher and native executable tests",
             "Grok", "Windows 11 native, CPython 3.15.2", f"build/stage/{args.label}/release/project09/v1.0.0",
             f"{native[1]}; run {native[0]}", "logs/run_native_staged.txt"],
            ["downloaded wheel hashes against requirements-build.txt",
             "Grok", "Windows 11, pip download --require-hashes", "seven pinned wheels",
             "all seven matched; this is not a byte audit of every installed file", "logs/wheel_download.txt"],
            ["recoverable git bundle of the packaging commit",
             "Grok", "Windows 11, git bundle and git fsck --full", commit,
             f"clone HEAD matches, fsck exit 0, {len(recorded)} source files match", "logs/project09_source.bundle"],
        ]))
    require_clean(proposed_records, "the proposed records")
    if personal_hits(bundle.read_bytes()):
        sys.exit("personal information remains in the git bundle")
    proposed_index = build_index(release, proposed_records, manifest_sha)
    if personal_hits(proposed_index):
        sys.exit("personal information remains in the proposed index")
    index_path = HERE / "records_index.json"
    index_path.write_bytes(proposed_index)
    if sha(candidate_index_path.read_bytes()) != candidate_sha:
        sys.exit("writing the proposed index changed the candidate index")
    for rel, digest in PROTECTED.items():
        if sha((ROOT / rel).read_bytes()) != digest:
            sys.exit(f"protected file changed while writing evidence: {rel}")
    print(f"candidate records index {candidate_sha}")
    print(f"proposed records index {sha(proposed_index)}")
    print(f"proposed files {sum(1 for path in proposed_records.rglob('*') if path.is_file())}")
    print(f"manifest {manifest_sha}")
    print(f"executable {exe_sha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
