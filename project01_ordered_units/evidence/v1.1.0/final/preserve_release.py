"""Verify the final PROJECT-01 1.1.0 build after its tests and preserve it in dist/ (README §F.2.6 E-A.2, E-A.3).

    python project01_ordered_units/evidence/v1.1.0/final/preserve_release.py <label> <manifest sha256>

1. verify the staged release build/stage/<label>/release/project01/v1.1.0 with INFRA-02 verify_artifact
   against the manifest digest recorded at build time (given on the command line);
2. copy it to dist/project01/v1.1.0/ (refused if that version folder exists: an accepted version is never
   overwritten);
3. verify the dist copy the same way, and that no file in it is a link or has a second name (hard link);
4. write preserve_release.csv beside this script (refusing to overwrite it).
"""

import csv
import os
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from machine_runner import ApprovedArtifact, is_link_like, parse_artifact_manifest, verify_artifact  # noqa: E402

BASE = "project01/v1.1.0"


def check(root, digest):
    manifest = parse_artifact_manifest((root / BASE / "manifest.json").read_bytes())
    approved = ApprovedArtifact("P01", manifest["interface_version"], manifest["artifact_version"],
                                f"{BASE}/manifest.json", f"{BASE}/project01_v1.1.0", digest)
    findings, _ = verify_artifact(approved, root)
    return manifest, [(f.kind, f.path) for f in findings]


def main(label, digest):
    out = pathlib.Path(__file__).resolve().parent / "preserve_release.csv"
    if out.exists():
        sys.exit(f"{out.name} exists; evidence is never overwritten")
    staged = ROOT / "build" / "stage" / label / "release"
    dist = ROOT / "dist"
    rows = []
    manifest, findings = check(staged, digest)
    rows.append(["staged release after the tests", len(manifest["files"]), len(findings), findings])
    if findings:
        sys.exit(f"the staged release does not verify: {findings}")
    target = dist / BASE
    if target.exists():
        sys.exit(f"dist/{BASE} exists: an accepted version is never overwritten")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.mkdir()
    shutil.copytree(staged / BASE / "project01_v1.1.0", target / "project01_v1.1.0")
    shutil.copyfile(staged / BASE / "manifest.json", target / "manifest.json")
    manifest, findings = check(dist, digest)
    shared = [p.relative_to(target).as_posix() for p in target.rglob("*")
              if is_link_like(p) or (p.is_file() and os.lstat(p).st_nlink > 1)]
    rows.append([f"dist/{BASE}", len(manifest["files"]), len(findings) + len(shared), findings + shared])
    with open(out, "x", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["checked", "artifact_files", "findings", "details"])
        w.writerows(rows)
    print(out.read_text(encoding="utf-8"))
    return 0 if not findings and not shared else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
