"""Back up and verify an ACCEPTED executable version with its complete evidence records
(README §F.2.6 E-A.5, E-E.4; the Author's backup authorization; finding P01-R4).

    python project01_ordered_units/packaging/backup_artifact.py index  --release <dist/project01/v1.1.0>
           --records <folder> --manifest-sha256 <trusted> --out <records_index.json>
    python project01_ordered_units/packaging/backup_artifact.py backup --release <dist/project01/v1.1.0>
           --records <folder> --index <records_index.json> --index-sha256 <trusted>
           --manifest-sha256 <trusted> --dest <backup root>
    python project01_ordered_units/packaging/backup_artifact.py verify --dest <backup root> --version 1.1.0
           --manifest-sha256 <trusted> --index-sha256 <trusted>

**The evidence-record contract** (REQUIRED_RECORDS): each release's records folder must hold these files,
non-empty, covering every category of the Author's authorization. Other files may be added; they are
indexed as `supporting`.

| category | required files |
|---|---|
| source-commit | source_commit.txt |
| build-record | build_record.json |
| build-environment | build_env_packages.csv, requirements-build.txt |
| verification-results | verification_results.csv |
| container-fingerprints | container_fingerprints.csv |
| sorter-fingerprint | sorter_fingerprint.csv |

**index** builds the canonical records index (machine_exchange canonical JSON): component, artifact version,
the artifact manifest's SHA-256, and every record file's path, category, size and SHA-256. It refuses an
incomplete or empty collection. Its own SHA-256 is the **trusted records-index fingerprint**: it is kept
outside every backup (in the completion record) and supplied to backup and verify, so a backup's own
copy of the index is never trusted by itself.

**backup** (into a new versioned folder `<backup root>/project01/v<version>/`; an existing one is refused):
checks the trusted manifest and index digests, the release (INFRA-02 `verify_artifact`) and the records
folder against the index, BEFORE copying; then copies the onedir folder, `manifest.json`,
`records_index.json` and `records/`, and verifies the copy.

**verify** checks a copy against the two trusted digests: the artifact (INFRA-02 `verify_artifact`: every
file, sizes, SHA-256, nothing unexpected, no links), the index's digest, the index's link to the manifest
and its completeness, and every record (present, size, SHA-256, nothing unexpected). Both backup copies
are checked against the same two digests.

**Independence (finding P01-R4a):** a backup must be a real copy. Links, junctions and other reparse points
are refused on their original paths, never followed: as the version folder's index or records folder
(INFRA-02 find_link, from the trusted backup root down), and as any record folder or file (INFRA-02
is_link_like). A hard-linked artifact file, manifest, index or record (two names, one set of bytes) is
refused as shared. This is about independent copies, not a security sandbox.

Paths come from the command line and are never written into the repository; reports hold only relative
paths and digests.
"""

import argparse
import hashlib
import json
import os
import pathlib
import shutil
import stat
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from machine_exchange import dumps_canonical, loads_strict  # noqa: E402
from machine_runner import (ApprovedArtifact, ManifestError, check_relative_path, find_link,  # noqa: E402
                            is_link_like, parse_artifact_manifest, verify_artifact)

COMPONENT, PROJECT = "P01", "project01"
INDEX_NAME = "records_index.json"
INDEX_FORMAT = "project01.records-index/1.0.0"
REQUIRED_RECORDS = {
    "source_commit.txt": "source-commit",
    "build_record.json": "build-record",
    "build_env_packages.csv": "build-environment",
    "requirements-build.txt": "build-environment",
    "verification_results.csv": "verification-results",
    "container_fingerprints.csv": "container-fingerprints",
    "sorter_fingerprint.csv": "sorter-fingerprint",
}
CATEGORIES = ("source-commit", "build-record", "build-environment", "verification-results",
              "container-fingerprints", "sorter-fingerprint")


class BackupRefused(Exception):
    pass


def sha(data):
    return hashlib.sha256(data).hexdigest()


def _approved(version, manifest_sha256, interface_version):
    base = f"{PROJECT}/v{version}"
    return ApprovedArtifact(COMPONENT, interface_version, version, f"{base}/manifest.json",
                            f"{base}/{PROJECT}_v{version}", manifest_sha256)


def _row(kind, path, detail=""):
    return {"kind": kind, "path": path, "detail": detail}


def _scan_records(records, prefix="records", *, shared_ok=False):
    """(files {relative path: path}, findings) of a records folder (finding P01-R4a).

    Every entry is examined on its ORIGINAL path with lstat (INFRA-02 is_link_like), never through what it
    points to: a symbolic link, Windows junction or other reparse point, as the folder itself, a
    subfolder or a file, is refused (record-link) and not used. Names must be safe relative paths
    (INFRA-02 check_relative_path). A file must be a regular file. A hard-linked file (more than one
    name for the same bytes) is not an independent copy: record-shared, unless shared_ok (the original
    records, which are copied, not referenced)."""
    records = pathlib.Path(records)
    files, rows, errors = {}, [], []
    if is_link_like(records):
        return {}, [_row("record-link", prefix, "the records folder is a link or junction")]
    if not records.is_dir():
        return {}, []
    for dirpath, dirnames, filenames in os.walk(records, followlinks=False, onerror=errors.append):
        here = pathlib.Path(dirpath)
        for name in sorted(dirnames):
            if is_link_like(here / name):
                rows.append(_row("record-link", f"{prefix}/{(here / name).relative_to(records).as_posix()}",
                                 "a folder link or junction"))
                dirnames.remove(name)
        for name in sorted(filenames):
            path = here / name
            rel = path.relative_to(records).as_posix()
            try:
                check_relative_path(rel, "record")
            except ManifestError as exc:
                rows.append(_row("record-unsafe-path", f"{prefix}/{rel}", str(exc)))
                continue
            if is_link_like(path):
                rows.append(_row("record-link", f"{prefix}/{rel}", "a link, not an independent copy"))
                continue
            st = os.lstat(path)
            if not stat.S_ISREG(st.st_mode):
                rows.append(_row("record-not-regular", f"{prefix}/{rel}"))
                continue
            if st.st_nlink > 1 and not shared_ok:
                rows.append(_row("record-shared", f"{prefix}/{rel}", f"hard-linked ({st.st_nlink} names)"))
            files[rel] = path
    rows += [_row("read-error", prefix, str(e)) for e in errors]
    return dict(sorted(files.items())), rows


def contract_problems(entries):
    """Findings if an index's record list does not satisfy the contract (independently of any folder)."""
    rows = []
    paths = {e["path"]: e for e in entries}
    for name, category in REQUIRED_RECORDS.items():
        e = paths.get(name)
        if e is None:
            rows.append({"kind": "required-record-missing", "path": f"records/{name}", "detail": category})
        elif e["category"] != category or e["size"] == 0:
            rows.append({"kind": "required-record-invalid", "path": f"records/{name}",
                         "detail": f"category {e['category']}, size {e['size']}"})
    for e in entries:
        if e["path"] not in REQUIRED_RECORDS and e["category"] != "supporting":
            rows.append({"kind": "required-record-invalid", "path": f"records/{e['path']}", "detail": e["category"]})
    missing = set(CATEGORIES) - {e["category"] for e in entries}
    for category in sorted(missing):
        rows.append({"kind": "category-missing", "path": "records", "detail": category})
    return rows


def build_index(release, records, manifest_sha256):
    """Canonical bytes of the records index for one release; BackupRefused if the collection is incomplete."""
    release = pathlib.Path(release)
    manifest_bytes = (release / "manifest.json").read_bytes()
    if sha(manifest_bytes) != manifest_sha256:
        raise BackupRefused("the release's manifest is not the trusted one (SHA-256 differs)")
    manifest = parse_artifact_manifest(manifest_bytes)
    files, problems = _scan_records(records, shared_ok=True)
    entries = [{"path": rel, "category": REQUIRED_RECORDS.get(rel, "supporting"), "size": os.lstat(p).st_size,
                "sha256": sha(p.read_bytes())} for rel, p in files.items()]
    problems += contract_problems(entries)
    if problems:
        raise BackupRefused(f"the record collection is incomplete: {[(f['kind'], f['path']) for f in problems]}")
    index = {"format": INDEX_FORMAT, "component": COMPONENT, "artifact_version": manifest["artifact_version"],
             "manifest_sha256": manifest_sha256, "records": entries}
    return dumps_canonical(index)


def _check_records(index, records, prefix="records", *, shared_ok=False):
    """Findings comparing a records folder with a (trusted) index; links are never followed."""
    present, rows = _scan_records(records, prefix, shared_ok=shared_ok)
    listed = {e["path"]: e for e in index["records"]}
    for rel, e in listed.items():
        p = present.get(rel)
        if p is None:
            rows.append({"kind": "record-missing", "path": f"{prefix}/{rel}", "detail": e["category"]})
        elif os.lstat(p).st_size != e["size"] or sha(p.read_bytes()) != e["sha256"]:
            rows.append({"kind": "record-modified", "path": f"{prefix}/{rel}", "detail": e["category"]})
    for rel in sorted(set(present) - set(listed)):
        rows.append({"kind": "record-unexpected", "path": f"{prefix}/{rel}", "detail": ""})
    return rows


def _trusted_index(data, index_sha256, manifest_sha256, version):
    """The parsed index if its bytes are the trusted ones and it is a complete index of this release."""
    if sha(data) != index_sha256:
        return None, [{"kind": "records-index-mismatch", "path": INDEX_NAME, "detail": "SHA-256 is not the trusted one"}]
    index = loads_strict(data)
    rows = []
    if (index.get("format"), index.get("component"), index.get("artifact_version"), index.get("manifest_sha256")) != (
            INDEX_FORMAT, COMPONENT, version, manifest_sha256):
        rows.append({"kind": "records-index-mismatch", "path": INDEX_NAME, "detail": "not the index of this release"})
    rows += contract_problems(index.get("records", []))
    return index, rows


def verify(dest, version, manifest_sha256, index_sha256):
    """(ok, report): one backup copy against the trusted manifest and records-index digests."""
    target = pathlib.Path(dest) / PROJECT / f"v{version}"
    rows = []
    manifest_path = target / "manifest.json"
    files = None
    if manifest_path.is_file():
        manifest = parse_artifact_manifest(manifest_path.read_bytes()) if sha(manifest_path.read_bytes()) == \
            manifest_sha256 else None
        interface = manifest["interface_version"] if manifest else "0.0.0"
        files = len(manifest["files"]) if manifest else None
        findings, _ = verify_artifact(_approved(version, manifest_sha256, interface), dest)
        rows += [{"kind": f.kind, "path": f.path, "detail": f.detail} for f in findings]
        if manifest and not findings:                  # independence: no artifact file shares its bytes
            for f in manifest["files"]:
                if os.lstat(target / f"{PROJECT}_v{version}" / f["path"]).st_nlink > 1:
                    rows.append(_row("shared-file", f"{PROJECT}_v{version}/{f['path']}", "hard-linked"))
            if os.lstat(manifest_path).st_nlink > 1:
                rows.append(_row("shared-file", "manifest.json", "hard-linked"))
    else:
        rows.append({"kind": "manifest-missing", "path": "manifest.json", "detail": ""})
    base = f"{PROJECT}/v{version}"
    for rel in (f"{base}/{INDEX_NAME}", f"{base}/records"):       # original paths, before anything is read
        link = find_link(dest, rel)
        if link is not None:
            rows.append(_row("linked-path", link.split("/", 2)[-1], "a link or junction; refused"))
    index_path = target / INDEX_NAME
    if find_link(dest, f"{base}/{INDEX_NAME}") is None and index_path.is_file():
        if os.lstat(index_path).st_nlink > 1:
            rows.append(_row("shared-file", INDEX_NAME, "hard-linked"))
        index, problems = _trusted_index(index_path.read_bytes(), index_sha256, manifest_sha256, version)
        rows += problems
        if index is not None and find_link(dest, f"{base}/records") is None:
            rows += _check_records(index, target / "records")
    elif find_link(dest, f"{base}/{INDEX_NAME}") is None:
        rows.append({"kind": "records-index-missing", "path": INDEX_NAME, "detail": ""})
    report = {"component": COMPONENT, "artifact_version": version, "manifest_sha256": manifest_sha256,
              "records_index_sha256": index_sha256, "artifact_files": files, "findings": rows,
              "verified": not rows, "checked": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    return not rows, report


def backup(release, records, index_bytes, index_sha256, manifest_sha256, dest):
    """Check everything, copy into a new versioned folder, verify the copy. Returns (ok, report)."""
    release, records, dest = pathlib.Path(release), pathlib.Path(records), pathlib.Path(dest)
    manifest_bytes = (release / "manifest.json").read_bytes()
    if sha(manifest_bytes) != manifest_sha256:
        raise BackupRefused("the release's manifest is not the trusted one (SHA-256 differs); nothing copied")
    manifest = parse_artifact_manifest(manifest_bytes)
    version = manifest["artifact_version"]
    index, problems = _trusted_index(index_bytes, index_sha256, manifest_sha256, version)
    problems += _check_records(index, records, shared_ok=True) if index is not None else []
    if problems:
        raise BackupRefused(f"the records are not the trusted, complete collection "
                            f"({[(f['kind'], f['path']) for f in problems]}); nothing copied")
    source_findings, _ = verify_artifact(_approved(version, manifest_sha256, manifest["interface_version"]),
                                         release.parent.parent)
    if source_findings:
        raise BackupRefused(f"the release itself does not verify ({[f.kind for f in source_findings]}); nothing copied")
    target = dest / PROJECT / f"v{version}"
    if target.exists():
        raise BackupRefused(f"{PROJECT}/v{version} already exists in the backup; an accepted version is never "
                            "overwritten")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.mkdir()                                     # exclusive: fails if it was created meanwhile
    shutil.copytree(release / f"{PROJECT}_v{version}", target / f"{PROJECT}_v{version}")
    (target / "manifest.json").write_bytes(manifest_bytes)
    shutil.copytree(records, target / "records")
    (target / INDEX_NAME).write_bytes(index_bytes)
    ok, report = verify(dest, version, manifest_sha256, index_sha256)
    (target / "backup_verification.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    return ok, report


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="action", required=True)
    i = sub.add_parser("index")
    for name in ("--release", "--records", "--manifest-sha256", "--out"):
        i.add_argument(name, required=True)
    b = sub.add_parser("backup")
    for name in ("--release", "--records", "--index", "--index-sha256", "--manifest-sha256", "--dest"):
        b.add_argument(name, required=True)
    v = sub.add_parser("verify")
    for name in ("--dest", "--version", "--manifest-sha256", "--index-sha256"):
        v.add_argument(name, required=True)
    args = ap.parse_args(argv)
    try:
        if args.action == "index":
            data = build_index(args.release, args.records, args.manifest_sha256)
            out = pathlib.Path(args.out)
            with open(out, "xb") as fh:                # never overwrite an index
                fh.write(data)
            print(f"records index SHA-256 {sha(data)} ({len(data)} bytes): record it as trusted configuration")
            return 0
        if args.action == "backup":
            ok, report = backup(args.release, args.records, pathlib.Path(args.index).read_bytes(), args.index_sha256,
                                args.manifest_sha256, args.dest)
        else:
            ok, report = verify(args.dest, args.version, args.manifest_sha256, args.index_sha256)
    except BackupRefused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
