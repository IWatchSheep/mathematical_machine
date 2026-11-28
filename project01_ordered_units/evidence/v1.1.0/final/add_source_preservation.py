"""Add the source-preservation records of the final PROJECT-01 1.1.0 executable (ChatGPT, final evidence
review §8 A, B; §9 antivirus). The executable is NOT rebuilt; existing records are not changed.

    python project01_ordered_units/evidence/v1.1.0/final/add_source_preservation.py <defender scan output>

Adds to records/ (as supporting records; refused if any target already exists):
- logs/source/<path>: the 34 build-source files, the exact bytes of the final build's snapshot (committed
  blobs plus the entry script), each checked against build_record.json and against the commit's blob;
  their combined fingerprint must be the recorded 7dc530da...;
- logs/recipe/build_exe.py: the build script at the commit (requirements-build.txt is already a record);
- logs/artifact_manifest.json: the original canonical manifest, which must hash to e0436267...;
- logs/project01_source.bundle: a git bundle of the source commit and its history; it is verified, cloned
  into a new empty folder, and the clone's HEAD and tree must be the source commit's;
- logs/defender_scan.txt: the Windows Defender custom scan of dist/project01/v1.1.0 with product versions;
- logs/source_preservation_check.csv: the result of every check above.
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
COMMIT = "62f729271449b883b868a411e0e3123ce14e69ad"
SOURCE_FP = "7dc530da8d85c1c87d37f35c6ab7b8de0807989278f2158abd103d1e27313059"
MANIFEST_SHA = "e0436267d18a65c08d91924d8b5219e74323520669220dbc4e0eb15023bb5427"
STAGE = ROOT / "build" / "stage" / "final-62f7292"
LOGS = HERE / "records" / "logs"
ENTRY_NAME, ENTRY_SOURCE = "p01_exe_entry.py", "project01_ordered_units/packaging/exe_entry.py"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args, cwd=ROOT, text=True):
    return subprocess.run(["git", "-c", "core.autocrlf=false", *args], cwd=cwd, capture_output=True, text=text,
                          check=True).stdout


def blob(path):
    return git("cat-file", "blob", f"{COMMIT}:{path}", text=False)


def main(defender_output):
    targets = [LOGS / "source", LOGS / "recipe", LOGS / "artifact_manifest.json", LOGS / "project01_source.bundle",
               LOGS / "defender_scan.txt", LOGS / "source_preservation_check.csv"]
    if any(t.exists() for t in targets):
        sys.exit("a source-preservation record exists already; evidence is never overwritten")
    rows = []
    record = json.loads((STAGE / "build_record.json").read_text(encoding="utf-8"))
    recorded = {f["path"]: f["sha256"] for f in record["source_files"]}

    # A. the 34 build-source files, from the final build's own snapshot
    for rel, digest in sorted(recorded.items()):
        data = (STAGE / "src" / rel).read_bytes()
        committed = blob(ENTRY_SOURCE if rel == ENTRY_NAME else rel)
        ok = sha(data) == digest and data == committed
        rows.append(["source-file", rel, digest, "equals build record and committed blob" if ok else "MISMATCH"])
        if not ok:
            sys.exit(f"{rel}: the snapshot bytes are not the recorded and committed ones")
        dest = LOGS / "source" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    copied = sorted((p.relative_to(LOGS / "source").as_posix(), sha(p.read_bytes()))
                    for p in (LOGS / "source").rglob("*") if p.is_file())
    combined = sha("".join(f"{p}:{h}\n" for p, h in copied).encode("ascii"))
    rows.append(["source-fingerprint", f"{len(copied)} files", combined,
                 "equals the recorded source fingerprint" if combined == SOURCE_FP else "MISMATCH"])
    if combined != SOURCE_FP or len(copied) != 34:
        sys.exit("the preserved source does not reproduce the recorded source fingerprint")
    (LOGS / "recipe").mkdir()
    script = blob("project01_ordered_units/packaging/build_exe.py")
    (LOGS / "recipe" / "build_exe.py").write_bytes(script)
    rows.append(["recipe", "build_exe.py", sha(script),
                 "equals build record" if sha(script) == record["recipe_files"][0]["sha256_at_source"] else "MISMATCH"])

    # B. the original canonical artifact manifest
    manifest = (ROOT / "dist" / "project01" / "v1.1.0" / "manifest.json").read_bytes()
    if sha(manifest) != MANIFEST_SHA:
        sys.exit("the dist manifest is not e0436267...")
    (LOGS / "artifact_manifest.json").write_bytes(manifest)
    rows.append(["artifact-manifest", "artifact_manifest.json", sha(manifest), "equals the final manifest digest"])

    # git bundle: the commit and its history, verified by an independent clone
    bundle = LOGS / "project01_source.bundle"
    branch = git("rev-parse", "main").strip()
    if branch != COMMIT:
        sys.exit(f"main is {branch}, not the source commit; the bundle must name exactly {COMMIT}")
    git("bundle", "create", str(bundle), "main")
    git("bundle", "verify", str(bundle))
    with tempfile.TemporaryDirectory(prefix="p01bundle-") as tmp:
        clone = pathlib.Path(tmp) / "clone"
        git("clone", "-q", "-b", "main", str(bundle), str(clone))     # the bundle names main only (run 21)
        head = git("rev-parse", "HEAD", cwd=clone).strip()
        tree = git("rev-parse", "HEAD^{tree}", cwd=clone).strip()
        count = git("rev-list", "--count", "HEAD", cwd=clone).strip()
        fsck = subprocess.run(["git", "fsck", "--full"], cwd=clone, capture_output=True, text=True).returncode
        clone_files = {rel: sha(git("cat-file", "blob", f"HEAD:{ENTRY_SOURCE if rel == ENTRY_NAME else rel}",
                                    cwd=clone, text=False)) for rel in recorded}
        shutil.rmtree(clone, onexc=lambda f, p, _: (pathlib.Path(p).chmod(0o666), f(p)))
    ok = head == COMMIT and tree == git("rev-parse", f"{COMMIT}^{{tree}}").strip() and fsck == 0 \
        and clone_files == recorded
    rows.append(["git-bundle", f"main, {count} commits", sha(bundle.read_bytes()),
                 f"verified; an independent clone has HEAD {head[:12]}, the commit's tree, git fsck exit {fsck}, "
                 f"and all 34 build-source files with the recorded hashes" if ok else "MISMATCH"])
    if not ok:
        sys.exit("the bundle does not reproduce the source commit")

    # antivirus (an ordinary scan; nothing disabled, no exclusion)
    scan = pathlib.Path(defender_output).read_text(encoding="utf-8")
    for p, tag in ((ROOT, "<repo>"), (pathlib.Path.home(), "<home>")):
        scan = scan.replace(str(p), tag)
    (LOGS / "defender_scan.txt").write_text(scan, encoding="utf-8", newline="\n")
    rows.append(["antivirus", "defender_scan.txt", sha(scan.encode("utf-8")),
                 "no threats" if "found no threats" in scan else "SEE THE LOG"])

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["check", "subject", "sha256", "result"])
    w.writerows(rows)
    (LOGS / "source_preservation_check.csv").write_text(buf.getvalue(), encoding="utf-8", newline="\n")
    print(buf.getvalue())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
